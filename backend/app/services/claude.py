"""Claude AI client service."""
import logging
from typing import Optional, Dict, Any, List
from anthropic import Anthropic
from anthropic.types import Message

from app.core.config import settings

logger = logging.getLogger(__name__)


class ClaudeClient:
    """Client for interacting with Claude API."""

    def __init__(self):
        self.client = None
        self.default_model = "claude-3-5-sonnet-20241022"
        self.max_tokens = 1000
        self._init_client()

    def _init_client(self):
        """Initialize Anthropic client if API key is configured."""
        if settings.anthropic_api_key:
            try:
                self.client = Anthropic(api_key=settings.anthropic_api_key)
                logger.info("Claude client initialized")
            except Exception as e:
                logger.warning(f"Failed to initialize Claude client: {e}")

    async def generate_response(
        self,
        system_prompt: str,
        user_message: str,
        conversation_history: Optional[List[Dict[str, str]]] = None,
        max_tokens: Optional[int] = None,
        stream: bool = False
    ) -> Dict[str, Any]:
        """
        Generate a response using Claude.

        Args:
            system_prompt: System prompt for the conversation
            user_message: Current user message
            conversation_history: Previous messages in the conversation
            max_tokens: Maximum tokens to generate
            stream: Whether to stream the response

        Returns:
            Dict with content, metadata
        """
        if not self.client:
            logger.error("Claude client not initialized")
            return {
                "content": "I'm having trouble processing your request right now. Please try again.",
                "error": "Claude client not initialized"
            }

        try:
            # Build message history
            messages = []

            # Add conversation history
            if conversation_history:
                for msg in conversation_history[-10:]:  # Last 10 messages
                    role = msg.get("role", "user")
                    content = msg.get("content", "")
                    messages.append({"role": role, "content": content})

            # Add current message
            messages.append({"role": "user", "content": user_message})

            # Generate response
            if stream:
                # For streaming, we'd use the stream=True parameter
                # For MVP, we'll use non-streaming
                response = self.client.messages.create(
                    model=self.default_model,
                    system=system_prompt,
                    messages=messages,
                    max_tokens=max_tokens or self.max_tokens,
                )
            else:
                response = self.client.messages.create(
                    model=self.default_model,
                    system=system_prompt,
                    messages=messages,
                    max_tokens=max_tokens or self.max_tokens,
                )

            # Extract response content
            content = response.content[0].text if response.content else ""
            usage = response.usage if hasattr(response, 'usage') else None

            return {
                "content": content,
                "model": self.default_model,
                "usage": {
                    "input_tokens": usage.input_tokens if usage else 0,
                    "output_tokens": usage.output_tokens if usage else 0,
                } if usage else None,
                "id": response.id,
            }

        except Exception as e:
            logger.error(f"Error generating Claude response: {e}")
            return {
                "content": "I'm having trouble processing your request right now. Please try again.",
                "error": str(e)
            }

    async def analyze_message(
        self,
        message: str,
        context: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Analyze a message to extract intent and entities.

        This is a simplified version. In production, you'd use
        Claude's tool use for more structured extraction.

        Args:
            message: The message to analyze
            context: Additional context about the conversation

        Returns:
            Dict with intent, entities, and sentiment
        """
        system_prompt = """You are a message analyzer. Given a customer message, extract:
1. Intent: What the customer wants (e.g., "product_info", "buy", "refund", "complaint", "question")
2. Entities: Key information (products mentioned, quantities, prices, etc.)
3. Urgency: "low", "medium", or "high"
4. Sentiment: "positive", "neutral", or "negative"

Respond in JSON format:
{
  "intent": "...",
  "entities": {...},
  "urgency": "...",
  "sentiment": "..."
}"""

        response = await self.generate_response(
            system_prompt=system_prompt,
            user_message=message
        )

        # In production, parse the JSON response
        # For MVP, return basic analysis
        return {
            "intent": "question",
            "entities": {},
            "urgency": "low",
            "sentiment": "neutral",
            "raw_analysis": response.get("content", "")
        }

    def should_escalate(self, message: str, analysis: Dict[str, Any]) -> bool:
        """
        Determine if a conversation should be escalated to a human.

        Args:
            message: The customer's message
            analysis: Message analysis results

        Returns:
            True if escalation is needed
        """
        escalation_triggers = [
            "speak to human",
            "talk to person",
            "representative",
            "manager",
            "cancel my subscription",
            "lawyer",
            "legal action"
        ]

        message_lower = message.lower()

        # Check for explicit escalation requests
        if any(trigger in message_lower for trigger in escalation_triggers):
            return True

        # Check for high urgency
        if analysis.get("urgency") == "high":
            return True

        # Check for negative sentiment with urgency
        if analysis.get("sentiment") == "negative" and analysis.get("urgency") == "medium":
            return True

        return False


# Global instance
claude_client = ClaudeClient()
