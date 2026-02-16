"""Refunds API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional

from app.database import get_db
from app.api.dependencies import get_current_user, get_current_business, require_agent_or_admin
from app.models.models import User, Business, Refund, Order
from app.schemas.schemas import RefundResponse, RefundStatus

router = APIRouter(prefix="/refunds", tags=["refunds"])


@router.get("", response_model=List[RefundResponse])
async def list_refunds(
    status_filter: Optional[str] = None,
    current_user: User = Depends(require_agent_or_admin),
    current_business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db)
):
    """List all refunds for the business."""
    query = (
        select(Refund)
        .join(Order)
        .where(Order.business_id == current_business.id)
    )

    if status_filter:
        query = query.where(Refund.status == status_filter)

    query = query.order_by(Refund.created_at.desc())

    result = await db.execute(query)
    refunds = result.scalars().all()

    return refunds


@router.post("/{refund_id}/approve", response_model=RefundResponse)
async def approve_refund(
    refund_id: str,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(require_agent_or_admin),
    current_business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db)
):
    """Approve a refund request."""
    result = await db.execute(
        select(Refund)
        .join(Order)
        .where(
            Refund.id == refund_id,
            Order.business_id == current_business.id
        )
    )
    refund = result.scalar_one_or_none()

    if not refund:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Refund not found"
        )

    if refund.status != RefundStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Refund is not pending"
        )

    # Update status
    refund.status = RefundStatus.APPROVED
    refund.processed_by_user_id = current_user.id

    await db.commit()
    await db.refresh(refund)

    # Process refund in background
    background_tasks.add_task(process_stripe_refund, refund_id)

    return refund


@router.post("/{refund_id}/reject", response_model=RefundResponse)
async def reject_refund(
    refund_id: str,
    reason: Optional[str] = None,
    current_user: User = Depends(require_agent_or_admin),
    current_business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db)
):
    """Reject a refund request."""
    result = await db.execute(
        select(Refund)
        .join(Order)
        .where(
            Refund.id == refund_id,
            Order.business_id == current_business.id
        )
    )
    refund = result.scalar_one_or_none()

    if not refund:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Refund not found"
        )

    if refund.status != RefundStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Refund is not pending"
        )

    # Update status
    refund.status = RefundStatus.REJECTED
    refund.processed_by_user_id = current_user.id
    refund.rejection_reason = reason

    await db.commit()
    await db.refresh(refund)

    return refund


async def process_stripe_refund(refund_id: str):
    """Process refund via Stripe (background task)."""
    # This would integrate with Stripe API
    # For now, it's a placeholder
    pass
