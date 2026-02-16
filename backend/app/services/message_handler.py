"""Message processing service for handling incoming messages."""
import logging
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select
from typing import Optional

from app.core.config import settings
from app.models.models import Conversation, Customer, Message, MessageSender, Business
from app.services.conversation_handler import handle_conversation_message

logger = logging.getLogger(__name__)


# Create a separate database session for background tasks
async_engine = create_async_engine(settings.database_url, echo=False)
AsyncSessionLocal = sessionmaker(
    async_engine, class_=AsyncSession, expire_on_commit=False
)


async def process_incoming_message(
    conversation_id: str,
    customer_id: str,
    message_content: str,
    business_id: str
):
    """
    Process an incoming message and generate AI response.

    This function runs in the background to avoid blocking
    the webhook response.

    Args:
        conversation_id: ID of the conversation
        customer_id: ID of the customer
        message_content: The message text content
        business_id: ID of the business
    """
    async with AsyncSessionLocal() as db:
        try:
            logger.info(f"Processing message for conversation {conversation_id}")

            # Get conversation with customer data
            result = await db.execute(
                select(Conversation).where(Conversation.id == conversation_id)
            )
            conversation = result.scalar_one_or_none()

            if not conversation:
                logger.error(f"Conversation not found: {conversation_id}")
                return

            # Get customer
            customer_result = await db.execute(
                select(Customer).where(Customer.id == customer_id)
            )
            customer = customer_result.scalar_one_or_none()

            if not customer:
                logger.error(f"Customer not found: {customer_id}")
                return

            # Check if AI is enabled for this conversation
            if not conversation.ai_enabled:
                logger.info(f"AI disabled for conversation {conversation_id}, skipping auto-response")
                return

            # Get business for agent configuration
            business_result = await db.execute(
                select(Business).where(Business.id == business_id)
            )
            business = business_result.scalar_one_or_none()

            if not business:
                logger.error(f"Business not found: {business_id}")
                return

            # Handle the conversation and generate response
            response = await handle_conversation_message(
                db=db,
                conversation=conversation,
                customer=customer,
                business=business,
                message_content=message_content
            )

            if response:
                logger.info(f"AI response sent for conversation {conversation_id}")
            else:
                logger.info(f"No response generated for conversation {conversation_id}")

        except Exception as e:
            logger.error(f"Error processing message: {e}", exc_info=True)
        finally:
            await db.close()
