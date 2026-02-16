"""Pinecone vector store service for RAG."""
import logging
from typing import List, Optional, Dict, Any
from pinecone import Pinecone, ServerlessSpec

from app.core.config import settings

logger = logging.getLogger(__name__)


class PineconeVectorStore:
    """Pinecone vector store for knowledge base."""

    def __init__(self):
        self.client = None
        self.index = None
        self.index_name = settings.pinecone_index or "agentwave"
        self._initialized = False

    def _ensure_initialized(self):
        """Lazy initialization of Pinecone client."""
        if not self._initialized and settings.pinecone_api_key:
            try:
                self.client = Pinecone(api_key=settings.pinecone_api_key)

                # Check if index exists
                existing_indexes = [index.name for index in self.client.list_indexes()]
                if self.index_name not in existing_indexes:
                    # Create index if it doesn't exist
                    logger.info(f"Creating Pinecone index: {self.index_name}")
                    self.client.create_index(
                        name=self.index_name,
                        dimension=384,  # Common embedding dimension
                        metric="cosine",
                        spec=ServerlessSpec(
                            cloud="aws",
                            region="us-east-1"
                        )
                    )

                self.index = self.client.Index(self.index_name)
                self._initialized = True
                logger.info(f"Connected to Pinecone index: {self.index_name}")
            except Exception as e:
                logger.error(f"Failed to initialize Pinecone: {e}")

    async def search(
        self,
        query_vector: List[float],
        business_id: str,
        top_k: int = 5,
        category: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Search Pinecone for similar vectors.

        Args:
            query_vector: Query embedding vector
            business_id: Business ID for filtering
            top_k: Number of results
            category: Optional category filter

        Returns:
            List of matching items with scores
        """
        self._ensure_initialized()

        if not self.index:
            logger.warning("Pinecone index not available")
            return []

        try:
            # Build filter
            filter_dict = {"business_id": business_id}
            if category:
                filter_dict["category"] = category

            # Query the index
            results = self.index.query(
                vector=query_vector,
                filter=filter_dict,
                top_k=top_k,
                include_metadata=True
            )

            # Format results
            matches = []
            for match in results.matches:
                matches.append({
                    "id": match.id,
                    "score": match.score,
                    "metadata": match.metadata
                })

            return matches

        except Exception as e:
            logger.error(f"Error searching Pinecone: {e}")
            return []

    async def upsert(
        self,
        item_id: str,
        vector: List[float],
        metadata: Dict[str, Any]
    ) -> bool:
        """
        Upsert a vector to Pinecone.

        Args:
            item_id: Knowledge item ID
            vector: Embedding vector
            metadata: Metadata to store

        Returns:
            True if successful
        """
        self._ensure_initialized()

        if not self.index:
            logger.warning("Pinecone index not available")
            return False

        try:
            self.index.upsert([
                {
                    "id": item_id,
                    "values": vector,
                    "metadata": metadata
                }
            ])
            logger.info(f"Upserted {item_id} to Pinecone")
            return True

        except Exception as e:
            logger.error(f"Error upserting to Pinecone: {e}")
            return False

    async def delete(self, item_id: str) -> bool:
        """Delete a vector from Pinecone."""
        self._ensure_initialized()

        if not self.index:
            return False

        try:
            self.index.delete(ids=[item_id])
            logger.info(f"Deleted {item_id} from Pinecone")
            return True
        except Exception as e:
            logger.error(f"Error deleting from Pinecone: {e}")
            return False


# Simple embedding using sentence-transformers style approach
# For production, you might want to use actual sentence-transformers or OpenAI embeddings
async def generate_embedding(text: str) -> List[float]:
    """
    Generate a simple embedding for text.
    For MVP, we use a simple hash-based approach that produces consistent results.
    In production, replace with:
    - from sentence_transformers import SentenceTransformer
    - model = SentenceTransformer('all-MiniLM-L6-v2')
    - return model.encode(text).tolist()

    Or use OpenAI embeddings:
    - from openai import OpenAI
    - client = OpenAI(api_key=settings.openai_api_key)
    - response = client.embeddings.create(input=text, model="text-embedding-3-small")
    - return response.data[0].embedding
    """
    # Simple hash-based embedding (384 dimensions to match common models)
    import hashlib
    import math

    text_lower = text.lower()
    words = text_lower.split()

    # Create a fixed-size vector
    dimensions = 384
    embedding = [0.0] * dimensions

    for i, word in enumerate(words):
        # Hash each word to get a value
        word_hash = int(hashlib.md5(word.encode()).hexdigest(), 16)

        # Distribute hash across multiple dimensions
        for j in range(32):  # 32 bits per hash
            bit = (word_hash >> j) & 1
            idx = (i * 32 + j) % dimensions
            embedding[idx] += 1.0 if bit else -1.0

    # Add position-based encoding
    for i in range(len(text)):
        char_val = ord(text[i]) / 255.0
        idx = i % dimensions
        embedding[idx] += char_val * 0.1

    # Add character n-gram features
    for i in range(len(text) - 1):
        bigram = text[i:i+2]
        bigram_hash = int(hashlib.md5(bigram.encode()).hexdigest(), 16)
        idx = bigram_hash % dimensions
        embedding[idx] += 0.5

    # Normalize the vector
    norm = math.sqrt(sum(x * x for x in embedding))
    if norm > 0:
        embedding = [x / norm for x in embedding]

    return embedding


async def search_relevant_knowledge(
    query: str,
    business_id: str,
    category: Optional[str] = None,
    top_k: int = 3
) -> List[Dict[str, Any]]:
    """
    Search for relevant knowledge base items using Pinecone.

    Args:
        query: Search query
        business_id: Business ID
        category: Optional category filter
        top_k: Number of results

    Returns:
        List of relevant knowledge items
    """
    # Generate embedding for query
    query_embedding = await generate_embedding(query)

    # Search Pinecone
    results = await pinecone_store.search(
        query_vector=query_embedding,
        business_id=business_id,
        top_k=top_k,
        category=category
    )

    return results


async def sync_knowledge_item(
    item_id: str,
    business_id: str,
    title: str,
    content: str,
    category: Optional[str] = None
) -> bool:
    """
    Sync a knowledge base item to Pinecone.

    Args:
        item_id: Knowledge item ID
        business_id: Business ID
        title: Item title
        content: Item content
        category: Optional category

    Returns:
        True if successful
    """
    # Generate embedding
    text_to_embed = f"{title}. {content}"
    embedding = await generate_embedding(text_to_embed)

    # Prepare metadata
    metadata = {
        "business_id": business_id,
        "title": title,
        "content": content[:1000],  # Pinecone metadata limit
    }
    if category:
        metadata["category"] = category

    # Upsert to Pinecone
    return await pinecone_store.upsert(item_id, embedding, metadata)


async def delete_knowledge_item(item_id: str) -> bool:
    """Delete a knowledge item from Pinecone."""
    return await pinecone_store.delete(item_id)


# Global Pinecone store instance
pinecone_store = PineconeVectorStore()
