"""Pinecone RAG service for knowledge base queries."""
import logging
from typing import List, Optional, Dict, Any
from pinecone import Pinecone, ServerlessSpec

from app.core.config import settings

logger = logging.getLogger(__name__)


class PineconeClient:
    """Client for interacting with Pinecone vector database."""

    def __init__(self):
        self.client = None
        self.index = None
        self._initialized = False

    def _ensure_initialized(self):
        """Lazy initialization of Pinecone client."""
        if not self._initialized and settings.pinecone_api_key:
            try:
                self.client = Pinecone(api_key=settings.pinecone_api_key)
                self.index_name = settings.pinecone_index

                # Check if index exists
                existing_indexes = [index.name for index in self.client.list_indexes()]
                if self.index_name not in existing_indexes:
                    logger.warning(f"Pinecone index '{self.index_name}' does not exist")
                    # In production, create the index here
                else:
                    self.index = self.client.Index(self.index_name)
                    self._initialized = True
                    logger.info(f"Connected to Pinecone index: {self.index_name}")
            except Exception as e:
                logger.error(f"Failed to initialize Pinecone: {e}")

    async def search_knowledge_base(
        self,
        query_embedding: List[float],
        business_id: str,
        top_k: int = 5,
        category: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Search the knowledge base for similar content.

        Args:
            query_embedding: Embedding vector for the query
            business_id: Business ID for filtering
            top_k: Number of results to return
            category: Optional category filter

        Returns:
            List of matching knowledge base items with scores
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
                vector=query_embedding,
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

    async def upsert_knowledge_item(
        self,
        item_id: str,
        business_id: str,
        title: str,
        content: str,
        category: Optional[str] = None,
        embedding: Optional[List[float]] = None
    ) -> bool:
        """
        Upsert a knowledge base item to Pinecone.

        Args:
            item_id: Knowledge item ID
            business_id: Business ID
            title: Item title
            content: Item content
            category: Optional category
            embedding: Embedding vector (if None, will be generated)

        Returns:
            True if successful
        """
        self._ensure_initialized()

        if not self.index:
            logger.warning("Pinecone index not available")
            return False

        try:
            # If no embedding provided, we'd need to generate one
            # using OpenAI embeddings or similar
            if not embedding:
                logger.warning("No embedding provided, skipping upsert")
                return False

            # Prepare metadata
            metadata = {
                "business_id": business_id,
                "title": title,
                "content": content[:1000],  # Truncate for metadata limits
            }
            if category:
                metadata["category"] = category

            # Upsert to Pinecone
            self.index.upsert([
                {
                    "id": item_id,
                    "values": embedding,
                    "metadata": metadata
                }
            ])

            logger.info(f"Upserted knowledge item {item_id} to Pinecone")
            return True

        except Exception as e:
            logger.error(f"Error upserting to Pinecone: {e}")
            return False

    async def delete_knowledge_item(self, item_id: str) -> bool:
        """
        Delete a knowledge base item from Pinecone.

        Args:
            item_id: Knowledge item ID

        Returns:
            True if successful
        """
        self._ensure_initialized()

        if not self.index:
            return False

        try:
            self.index.delete(ids=[item_id])
            logger.info(f"Deleted knowledge item {item_id} from Pinecone")
            return True
        except Exception as e:
            logger.error(f"Error deleting from Pinecone: {e}")
            return False


# Global instance
pinecone_client = PineconeClient()


async def generate_embedding(text: str) -> List[float]:
    """
    Generate embedding for text using OpenAI.

    Args:
        text: Text to embed

    Returns:
        Embedding vector
    """
    try:
        from openai import AsyncOpenAI
        client = AsyncOpenAI(api_key=settings.openai_api_key)

        response = await client.embeddings.create(
            model="text-embedding-3-small",
            input=text
        )

        return response.data[0].embedding

    except Exception as e:
        logger.error(f"Error generating embedding: {e}")
        return []


async def search_relevant_knowledge(
    query: str,
    business_id: str,
    category: Optional[str] = None,
    top_k: int = 3
) -> List[Dict[str, Any]]:
    """
    Search for relevant knowledge base items.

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
    if not query_embedding:
        return []

    # Search Pinecone
    results = await pinecone_client.search_knowledge_base(
        query_embedding=query_embedding,
        business_id=business_id,
        top_k=top_k,
        category=category
    )

    return results
