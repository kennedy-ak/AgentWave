"""Conversations API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List, Optional

from app.database import get_db
from app.api.dependencies import get_current_user, get_current_business, require_agent_or_admin
from app.models.models import User, Business, Conversation, Customer, Message
from app.schemas.schemas import MessageSender
from app.schemas.schemas import (
    ConversationResponse,
    ConversationDetailResponse,
    ConversationUpdate,
    MessageResponse,
    MessageCreate,
)

router = APIRouter(prefix="/conversations", tags=["conversations"])


@router.get("", response_model=List[ConversationResponse])
async def list_conversations(
    status_filter: Optional[str] = None,
    search: Optional[str] = None,
    current_user: User = Depends(require_agent_or_admin),
    current_business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db)
):
    """List all conversations for the business."""
    query = (
        select(Conversation)
        .join(Customer)
        .where(Conversation.business_id == current_business.id)
    )

    if status_filter:
        query = query.where(Conversation.status == status_filter)

    if search:
        query = query.where(Customer.phone_number.contains(search))

    query = query.order_by(Conversation.updated_at.desc()).limit(100)

    result = await db.execute(query)
    conversations = result.scalars().all()

    # Load customers for response
    for conv in conversations:
        await db.refresh(conv, ["customer"])

    return conversations


@router.get("/{conversation_id}", response_model=ConversationDetailResponse)
async def get_conversation(
    conversation_id: str,
    current_user: User = Depends(require_agent_or_admin),
    current_business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db)
):
    """Get conversation details with messages."""
    result = await db.execute(
        select(Conversation)
        .where(
            Conversation.id == conversation_id,
            Conversation.business_id == current_business.id
        )
    )
    conversation = result.scalar_one_or_none()

    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )

    await db.refresh(conversation, ["customer", "messages"])

    return conversation


@router.get("/{conversation_id}/messages", response_model=List[MessageResponse])
async def get_conversation_messages(
    conversation_id: str,
    limit: int = 100,
    current_user: User = Depends(require_agent_or_admin),
    current_business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db)
):
    """Get messages for a conversation."""
    # Verify conversation belongs to business
    conv_result = await db.execute(
        select(Conversation).where(
            Conversation.id == conversation_id,
            Conversation.business_id == current_business.id
        )
    )
    conversation = conv_result.scalar_one_or_none()

    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )

    result = await db.execute(
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.desc())
        .limit(limit)
    )
    messages = result.scalars().all()

    return list(reversed(list(messages)))


@router.post("/{conversation_id}/messages", response_model=MessageResponse)
async def send_message(
    conversation_id: str,
    message_data: MessageCreate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(require_agent_or_admin),
    current_business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db)
):
    """Send a message to a conversation (human response)."""
    result = await db.execute(
        select(Conversation).where(
            Conversation.id == conversation_id,
            Conversation.business_id == current_business.id
        )
    )
    conversation = result.scalar_one_or_none()

    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )

    # Get customer phone number
    await db.refresh(conversation, ["customer"])
    customer = conversation.customer

    # Create message record
    message = Message(
        conversation_id=conversation_id,
        content=message_data.content,
        sender=MessageSender.HUMAN,
        sent_by_user_id=current_user.id,
        direction="outbound",
        media_type="text"
    )
    db.add(message)

    # Update conversation
    conversation.last_message_at = message.created_at
    if message_data.take_control:
        conversation.ai_enabled = False
        conversation.escalated_to_user_id = current_user.id

    await db.commit()
    await db.refresh(message)

    # Send via WhatsApp (background task)
    from app.services.whatsapp import whatsapp_client
    try:
        background_tasks.add_task(
            whatsapp_client.send_text_message,
            to=customer.phone_number,
            message=message_data.content
        )
    except Exception as e:
        pass  # Error handling would go here

    return message


@router.patch("/{conversation_id}", response_model=ConversationResponse)
async def update_conversation(
    conversation_id: str,
    update_data: ConversationUpdate,
    current_user: User = Depends(require_agent_or_admin),
    current_business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db)
):
    """Update conversation settings."""
    result = await db.execute(
        select(Conversation).where(
            Conversation.id == conversation_id,
            Conversation.business_id == current_business.id
        )
    )
    conversation = result.scalar_one_or_none()

    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )

    # Update fields
    if update_data.status is not None:
        conversation.status = update_data.status
    if update_data.ai_enabled is not None:
        conversation.ai_enabled = update_data.ai_enabled
    if update_data.agent_mode is not None:
        conversation.agent_mode = update_data.agent_mode

    await db.commit()
    await db.refresh(conversation)
    await db.refresh(conversation, ["customer"])

    return conversation
