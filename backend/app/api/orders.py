"""Orders API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional

from app.database import get_db
from app.api.dependencies import get_current_user, get_current_business, require_agent_or_admin
from app.models.models import User, Business, Order, OrderItem
from app.schemas.schemas import (
    OrderCreate,
    OrderUpdate,
    OrderResponse,
    OrderItemCreate,
)

router = APIRouter(prefix="/orders", tags=["orders"])


@router.get("", response_model=List[OrderResponse])
async def list_orders(
    status_filter: Optional[str] = None,
    customer_id: Optional[str] = None,
    current_user: User = Depends(require_agent_or_admin),
    current_business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db)
):
    """List all orders for the business."""
    query = select(Order).where(Order.business_id == current_business.id)

    if status_filter:
        query = query.where(Order.status == status_filter)

    if customer_id:
        query = query.where(Order.customer_id == customer_id)

    query = query.order_by(Order.created_at.desc())

    result = await db.execute(query)
    orders = result.scalars().all()

    # Load items for each order
    for order in orders:
        await db.refresh(order, ["items"])

    return orders


@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: str,
    current_user: User = Depends(require_agent_or_admin),
    current_business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db)
):
    """Get an order by ID."""
    result = await db.execute(
        select(Order).where(
            Order.id == order_id,
            Order.business_id == current_business.id
        )
    )
    order = result.scalar_one_or_none()

    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )

    await db.refresh(order, ["items"])

    return order


@router.patch("/{order_id}", response_model=OrderResponse)
async def update_order_status(
    order_id: str,
    update_data: OrderUpdate,
    current_user: User = Depends(require_agent_or_admin),
    current_business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db)
):
    """Update order status or details."""
    result = await db.execute(
        select(Order).where(
            Order.id == order_id,
            Order.business_id == current_business.id
        )
    )
    order = result.scalar_one_or_none()

    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )

    # Update fields
    for field, value in update_data.model_dump(exclude_unset=True).items():
        setattr(order, field, value)

    await db.commit()
    await db.refresh(order)
    await db.refresh(order, ["items"])

    return order
