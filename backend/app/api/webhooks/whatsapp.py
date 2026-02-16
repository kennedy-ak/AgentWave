"""WhatsApp webhook endpoint for receiving messages."""
from fastapi import APIRouter, Request, Response, BackgroundTasks, HTTPException, status, Query, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Dict, Any
import json
import hmac
import hashlib
import logging

from app.database import get_db
from app.core.config import settings
from app.models.models import Customer, Conversation, Message, MessageSender, Business
from app.services.message_handler import process_incoming_message

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/webhooks", tags=["webhooks"])


def _verify_webhook_signature(body: bytes, signature_header: str) -> bool:
    """Verify the X-Hub-Signature-256 header from Meta."""
    if not settings.whatsapp_webhook_verify_token:
        return True  # Skip verification if no token configured (dev mode)

    if not signature_header:
        return False

    # Meta sends: sha256=<hex_digest>
    if not signature_header.startswith("sha256="):
        return False

    expected_signature = signature_header[7:]
    computed_signature = hmac.new(
        settings.whatsapp_webhook_verify_token.encode("utf-8"),
        body,
        hashlib.sha256
    ).hexdigest()

    return hmac.compare_digest(expected_signature, computed_signature)


@router.get("/whatsapp")
async def verify_whatsapp_webhook(
    mode: str = Query(alias="hub.mode"),
    token: str = Query(alias="hub.verify_token"),
    challenge: str = Query(alias="hub.challenge")
):
    """
    Verify webhook with Meta.

    Meta will send a GET request with these parameters to verify
    the webhook URL is valid.
    """
    if mode == "subscribe" and token == settings.whatsapp_webhook_verify_token:
        logger.info("Webhook verified successfully")
        return Response(content=challenge, status_code=200)
    else:
        logger.warning("Webhook verification failed")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Verification failed"
        )


@router.post("/whatsapp")
async def whatsapp_webhook(
    request: Request,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    """
    Receive incoming WhatsApp messages.

    This endpoint receives messages from Meta and processes them
    asynchronously. Returns 200 immediately to acknowledge receipt.
    """
    try:
        # Verify webhook signature from Meta
        body_bytes = await request.body()
        signature = request.headers.get("X-Hub-Signature-256", "")
        if not _verify_webhook_signature(body_bytes, signature):
            logger.warning("Invalid webhook signature")
            return {"status": "error"}

        # Parse payload
        payload = json.loads(body_bytes)

        # Log incoming webhook for debugging
        logger.debug("Received webhook payload")

        # Extract entry data
        entries = payload.get("entry", [])
        if not entries:
            return {"status": "ok"}

        for entry in entries:
            changes = entry.get("changes", [])
            for change in changes:
                # Process message changes
                if change.get("field") == "messages":
                    await _process_message_change(
                        change.get("value", {}),
                        background_tasks,
                        db
                    )

        return {"status": "ok"}

    except Exception as e:
        logger.error(f"Error processing webhook: {e}", exc_info=True)
        # Still return 200 to avoid Meta retrying indefinitely
        return {"status": "error"}


async def _process_message_change(
    value: Dict[str, Any],
    background_tasks: BackgroundTasks,
    db: AsyncSession
):
    """Process a message change from the webhook."""
    # Get business by phone number ID
    metadata = value.get("metadata", {})
    phone_number_id = metadata.get("phone_number_id")

    if not phone_number_id:
        logger.warning("No phone number ID in webhook metadata")
        return

    # Find business by WhatsApp phone number ID
    result = await db.execute(
        select(Business).where(Business.whatsapp_phone_number_id == phone_number_id)
    )
    business = result.scalar_one_or_none()

    if not business:
        logger.warning(f"No business found for phone number ID: {phone_number_id}")
        return

    # Extract messages
    messages = value.get("messages", [])
    if not messages:
        return

    for msg in messages:
        # Only process incoming messages
        if msg.get("type") != "text":
            logger.info(f"Skipping non-text message type: {msg.get('type')}")
            continue

        # Extract message data
        from_number = msg.get("from")
        message_id = msg.get("id")
        timestamp = msg.get("timestamp")
        text_data = msg.get("text", {})
        message_content = text_data.get("body", "")

        if not from_number or not message_content:
            logger.warning(f"Invalid message data: {msg}")
            continue

        # Find or create customer
        customer_result = await db.execute(
            select(Customer).where(
                Customer.phone_number == from_number,
                Customer.business_id == business.id
            )
        )
        customer = customer_result.scalar_one_or_none()

        if not customer:
            customer = Customer(
                phone_number=from_number,
                business_id=business.id,
                whatsapp_contact_id=from_number
            )
            db.add(customer)
            await db.flush()
            logger.info(f"Created new customer: {from_number}")

        # Find active conversation or create new one
        conv_result = await db.execute(
            select(Conversation).where(
                Conversation.customer_id == customer.id,
                Conversation.business_id == business.id,
                Conversation.status.in_(["active", "escalated"])
            ).order_by(Conversation.updated_at.desc()).limit(1)
        )
        conversation = conv_result.scalar_one_or_none()

        if not conversation:
            conversation = Conversation(
                customer_id=customer.id,
                business_id=business.id,
                status="active",
                ai_enabled=True
            )
            db.add(conversation)
            await db.flush()
            logger.info(f"Created new conversation for customer: {from_number}")

        # Store incoming message
        incoming_message = Message(
            conversation_id=conversation.id,
            content=message_content,
            sender=MessageSender.CUSTOMER,
            direction="inbound",
            whatsapp_message_id=message_id,
            media_type="text"
        )
        db.add(incoming_message)

        # Update conversation timestamp
        conversation.last_message_at = incoming_message.created_at

        await db.commit()
        await db.refresh(conversation)
        await db.refresh(customer)

        # Queue AI response processing
        background_tasks.add_task(
            process_incoming_message,
            conversation_id=conversation.id,
            customer_id=customer.id,
            message_content=message_content,
            business_id=business.id
        )

        logger.info(f"Message queued for processing: conversation={conversation.id}")
