"""Business API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.api.dependencies import get_current_user, get_current_business, require_admin
from app.models.models import User, Business
from app.schemas.schemas import BusinessUpdate, BusinessResponse

router = APIRouter(prefix="/business", tags=["business"])


@router.get("", response_model=BusinessResponse)
async def get_business(
    current_business: Business = Depends(get_current_business)
):
    """Get current business information."""
    return current_business


@router.patch("", response_model=BusinessResponse)
async def update_business(
    update_data: BusinessUpdate,
    current_user: User = Depends(require_admin),
    current_business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db)
):
    """Update business information and WhatsApp settings. Requires admin role."""
    # Update fields
    for field, value in update_data.model_dump(exclude_unset=True).items():
        setattr(current_business, field, value)

    await db.commit()
    await db.refresh(current_business)

    return current_business
