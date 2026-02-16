"""Groq AI client service."""
import logging
from typing import Optional, Dict, Any, List
from groq import Groq

from app.core.config import settings

logger = logging.getLogger(__name__)


class GroqClient:
    """Client for interacting with Groq API."""

    def __init__(self):
        self.client = None
        self._init_client()

    def _init_client(self):
        """Initialize Groq client."""
        if settings.groq_api_key:
            try:
                self.client = Groq(api_key=settings.groq_api_key)
                logger.info("Groq client initialized")
            except Exception as e:
                logger.error(f"Failed to initialize Groq client: {e}")

    async def generate_response(
        self,
        system_prompt: str,
        user_message: str,
        conversation_history: Optional[List[Dict[str, str]]] = None,
        max_tokens: Optional[int] = None,
        temperature: float = 0.7,
    ) -> Dict[str, Any]:
        """
        Generate a response using Groq.

        Args:
            system_prompt: System prompt for the conversation
            user_message: Current user message
            conversation_history: Previous messages in the conversation
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature (0-1)

        Returns:
            Dict with content, metadata
        """
        if not self.client:
            logger.error("Groq client not initialized")
            return {
                "content": "I'm having trouble processing your request right now. Please try again.",
                "error": "Groq client not initialized"
            }

        try:
            # Build messages list
            messages = [{"role": "system", "content": system_prompt}]

            # Add conversation history
            if conversation_history:
                for msg in conversation_history[-10:]:  # Last 10 messages
                    messages.append({
                        "role": msg.get("role", "user"),
                        "content": msg.get("content", "")
                    })

            # Add current message
            messages.append({"role": "user", "content": user_message})

            # Generate response
            response = self.client.chat.completions.create(
                model=settings.groq_model,
                messages=messages,
                max_tokens=max_tokens or 1000,
                temperature=temperature,
            )

            # Extract response content
            content = response.choices[0].message.content if response.choices else ""

            return {
                "content": content,
                "model": response.model,
                "usage": {
                    "input_tokens": response.usage.prompt_tokens if response.usage else 0,
                    "output_tokens": response.usage.completion_tokens if response.usage else 0,
                    "total_tokens": response.usage.total_tokens if response.usage else 0,
                } if response.usage else None,
                "id": response.id,
            }

        except Exception as e:
            logger.error(f"Error generating Groq response: {e}")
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
        Analyze a message to extract intent and entities using Groq.

        Args:
            message: The message to analyze
            context: Additional context about the conversation

        Returns:
            Dict with intent, entities, and sentiment
        """
        system_prompt = """You are a message analyzer. Given a customer message, extract:
1. Intent: What the customer wants (e.g., "product_info", "buy", "refund", "complaint", "question", "greeting")
2. Entities: Key information (products mentioned, quantities, prices, etc.)
3. Urgency: "low", "medium", or "high"
4. Sentiment: "positive", "neutral", or "negative"

Respond in JSON format only, no extra text:
{
  "intent": "...",
  "entities": {...},
  "urgency": "...",
  "sentiment": "..."
}"""

        response = await self.generate_response(
            system_prompt=system_prompt,
            user_message=message,
            temperature=0.3  # Lower temperature for more structured output
        )

        # Try to parse JSON from the response
        import json
        try:
            # Extract JSON from response (in case there's extra text)
            content = response.get("content", "")
            # Find JSON object in the response
            start_idx = content.find("{")
            end_idx = content.rfind("}") + 1
            if start_idx >= 0 and end_idx > start_idx:
                json_str = content[start_idx:end_idx]
                parsed = json.loads(json_str)
                return {
                    "intent": parsed.get("intent", "question"),
                    "entities": parsed.get("entities", {}),
                    "urgency": parsed.get("urgency", "low"),
                    "sentiment": parsed.get("sentiment", "neutral"),
                    "raw_analysis": content
                }
        except (json.JSONDecodeError, KeyError) as e:
            logger.warning(f"Failed to parse analysis JSON: {e}")

        # Fallback to basic analysis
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
groq_client = GroqClient()
