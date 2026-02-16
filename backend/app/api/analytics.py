"""Analytics API endpoints."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, extract
from datetime import datetime, timedelta
from typing import Optional

from app.database import get_db
from app.api.dependencies import get_current_user, get_current_business, require_agent_or_admin
from app.models.models import User, Business, Conversation, Message, AnalyticsEvent
from app.schemas.schemas import AnalyticsMetrics, SalesAttributionItem, ConversationVolumeItem

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/metrics", response_model=AnalyticsMetrics)
async def get_analytics_metrics(
    period: str = Query("7d", description="Time period: 1d, 7d, 30d, 90d"),
    current_user: User = Depends(require_agent_or_admin),
    current_business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db)
):
    """Get analytics metrics for the business."""
    # Calculate date range
    periods = {
        "1d": timedelta(days=1),
        "7d": timedelta(days=7),
        "30d": timedelta(days=30),
        "90d": timedelta(days=90),
    }
    delta = periods.get(period, timedelta(days=7))
    start_date = datetime.utcnow() - delta

    # Total conversations
    conv_result = await db.execute(
        select(func.count(Conversation.id))
        .where(
            Conversation.business_id == current_business.id,
            Conversation.created_at >= start_date
        )
    )
    total_conversations = conv_result.scalar() or 0

    # Total messages
    msg_result = await db.execute(
        select(func.count(Message.id))
        .join(Conversation)
        .where(
            Conversation.business_id == current_business.id,
            Message.created_at >= start_date
        )
    )
    total_messages = msg_result.scalar() or 0

    # Escalated conversations
    esc_result = await db.execute(
        select(func.count(Conversation.id))
        .where(
            Conversation.business_id == current_business.id,
            Conversation.status == "escalated",
            Conversation.created_at >= start_date
        )
    )
    escalated_count = esc_result.scalar() or 0

    # Calculate average response time (placeholder - would need proper tracking)
    avg_response_time = 2.3  # seconds

    # AI accuracy rate (placeholder - would need feedback tracking)
    ai_accuracy_rate = 0.87  # 87%

    # Sales attribution (placeholder)
    sales_attribution = []

    # Conversation volume by day
    volume_result = await db.execute(
        select(
            func.date(Conversation.created_at).label("date"),
            func.count(Conversation.id).label("count")
        )
        .where(
            Conversation.business_id == current_business.id,
            Conversation.created_at >= start_date
        )
        .group_by(func.date(Conversation.created_at))
        .order_by(func.date(Conversation.created_at))
    )
    volume_data = volume_result.all()
    conversation_volume = [
        ConversationVolumeItem(date=str(row.date), count=row.count)
        for row in volume_data
    ]

    return AnalyticsMetrics(
        period=period,
        total_conversations=total_conversations,
        total_messages=total_messages,
        avg_response_time=avg_response_time,
        ai_accuracy_rate=ai_accuracy_rate,
        escalated_count=escalated_count,
        sales_attribution=sales_attribution,
        conversation_volume=conversation_volume
    )
