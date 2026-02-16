"""Conversation orchestration service - handles AI responses and conversation flow."""
import logging
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.models import (
    Conversation, Customer, Business, Message, MessageSender,
    Product, KnowledgeBaseItem
)
from app.services.groq import groq_client
from app.services.prompts import build_context
from app.services.embeddings import search_relevant_knowledge
from app.services.whatsapp import whatsapp_client

logger = logging.getLogger(__name__)


async def handle_conversation_message(
    db: AsyncSession,
    conversation: Conversation,
    customer: Customer,
    business: Business,
    message_content: str
) -> bool:
    """
    Handle an incoming message and generate/send AI response.

    Args:
        db: Database session
        conversation: The conversation object
        customer: The customer object
        business: The business object
        message_content: The incoming message content

    Returns:
        True if response was sent successfully
    """
    try:
        # Get conversation history
        history_result = await db.execute(
            select(Message)
            .where(Message.conversation_id == conversation.id)
            .order_by(Message.created_at.desc())
            .limit(10)
        )
        history_messages = history_result.scalars().all()

        # Format for Claude
        conversation_history = [
            {
                "role": "user" if msg.sender == MessageSender.CUSTOMER else "assistant",
                "content": msg.content
            }
            for msg in reversed(list(history_messages))
        ]

        # Get products for context (if sales mode)
        products_info = None
        if conversation.agent_mode != "service":
            products_result = await db.execute(
                select(Product)
                .where(
                    Product.business_id == business.id,
                    Product.is_active == True
                )
                .limit(20)
            )
            products = products_result.scalars().all()

            if products:
                products_info = "\n".join([
                    f"- {p.name}: ${p.price:.2f}"
                    + (f" - {p.description}" if p.description else "")
                    for p in products
                ])

        # Get relevant knowledge base items
        knowledge_info = None
        try:
            kb_results = await search_relevant_knowledge(
                query=message_content,
                business_id=business.id,
                top_k=3
            )
            if kb_results:
                knowledge_items = [
                    f"• {r.get('metadata', {}).get('title', 'Info')}: "
                    f"{r.get('metadata', {}).get('content', '')[:200]}..."
                    for r in kb_results if r.get('score', 0) > 0.7
                ]
                if knowledge_items:
                    knowledge_info = "\n".join(knowledge_items)
        except Exception as e:
            logger.warning(f"Error searching knowledge base: {e}")

        # Build context and generate response
        system_prompt = build_context(
            business_name=business.name,
            conversation_history=conversation_history,
            products_info=products_info,
            knowledge_info=knowledge_info,
            agent_mode=conversation.agent_mode or "sales"
        )

        # Generate response
        response_data = await groq_client.generate_response(
            system_prompt=system_prompt,
            user_message=message_content,
            conversation_history=conversation_history
        )

        response_content = response_data.get("content", "")

        if not response_content:
            logger.warning(f"No response generated for conversation {conversation.id}")
            return False

        # Create and store the AI response message
        ai_message = Message(
            conversation_id=conversation.id,
            content=response_content,
            sender=MessageSender.AGENT,
            direction="outbound",
            media_type="text",
            metadata={
                "model": response_data.get("model"),
                "usage": response_data.get("usage")
            }
        )
        db.add(ai_message)

        # Update conversation timestamp
        conversation.last_message_at = ai_message.created_at

        await db.commit()
        await db.refresh(ai_message)

        # Send via WhatsApp
        try:
            await whatsapp_client.send_text_message(
                to=customer.phone_number,
                message=response_content
            )
            logger.info(f"AI response sent for conversation {conversation.id}")
            return True

        except Exception as e:
            logger.error(f"Error sending WhatsApp message: {e}")
            # Message was stored but send failed - could implement retry logic
            return False

    except Exception as e:
        logger.error(f"Error handling conversation message: {e}", exc_info=True)
        return False


async def set_agent_mode(
    db: AsyncSession,
    conversation: Conversation,
    mode: str
) -> Conversation:
    """
    Set the agent mode for a conversation (sales or service).

    Args:
        db: Database session
        conversation: The conversation object
        mode: 'sales' or 'service'

    Returns:
        Updated conversation
    """
    conversation.agent_mode = mode
    await db.commit()
    await db.refresh(conversation)
    return conversation


async def escalate_to_human(
    db: AsyncSession,
    conversation: Conversation,
    reason: str,
    user_id: str
) -> Conversation:
    """
    Escalate a conversation to a human agent.

    Args:
        db: Database session
        conversation: The conversation object
        reason: Reason for escalation
        user_id: ID of the user to escalate to

    Returns:
        Updated conversation
    """
    conversation.status = "escalated"
    conversation.ai_enabled = False
    conversation.escalated_to_user_id = user_id
    conversation.escalation_reason = reason

    await db.commit()
    await db.refresh(conversation)

    # Send notification to the user
    # This could be via WebSocket or other notification mechanism

    logger.info(f"Conversation {conversation.id} escalated to user {user_id}")

    return conversation
