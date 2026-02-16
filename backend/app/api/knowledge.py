"""Knowledge base API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional

from app.database import get_db
from app.api.dependencies import get_current_user, get_current_business, require_agent_or_admin
from app.models.models import User, Business, KnowledgeBaseItem
from app.schemas.schemas import (
    KnowledgeBaseItemCreate,
    KnowledgeBaseItemUpdate,
    KnowledgeBaseItemResponse,
)
from app.services.embeddings import sync_knowledge_item, delete_knowledge_item as delete_kb_embedding

router = APIRouter(prefix="/knowledge", tags=["knowledge"])


@router.get("", response_model=List[KnowledgeBaseItemResponse])
async def list_knowledge_items(
    category: Optional[str] = None,
    current_user: User = Depends(require_agent_or_admin),
    current_business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db)
):
    """List all knowledge base items for the business."""
    query = select(KnowledgeBaseItem).where(
        KnowledgeBaseItem.business_id == current_business.id,
        KnowledgeBaseItem.is_active == True
    )

    if category:
        query = query.where(KnowledgeBaseItem.category == category)

    query = query.order_by(KnowledgeBaseItem.title)

    result = await db.execute(query)
    items = result.scalars().all()

    return items


@router.get("/{item_id}", response_model=KnowledgeBaseItemResponse)
async def get_knowledge_item(
    item_id: str,
    current_user: User = Depends(require_agent_or_admin),
    current_business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db)
):
    """Get a knowledge base item by ID."""
    result = await db.execute(
        select(KnowledgeBaseItem).where(
            KnowledgeBaseItem.id == item_id,
            KnowledgeBaseItem.business_id == current_business.id
        )
    )
    item = result.scalar_one_or_none()

    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Knowledge base item not found"
        )

    return item


@router.post("", response_model=KnowledgeBaseItemResponse, status_code=status.HTTP_201_CREATED)
async def create_knowledge_item(
    item_data: KnowledgeBaseItemCreate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(require_agent_or_admin),
    current_business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db)
):
    """Create a new knowledge base item."""
    item = KnowledgeBaseItem(
        **item_data.model_dump(),
        business_id=current_business.id
    )
    db.add(item)
    await db.commit()
    await db.refresh(item)

    # Sync to vector store in background
    background_tasks.add_task(sync_kb_item, item.id, item.business_id, item.title, item.content, item.category)

    return item


@router.put("/{item_id}", response_model=KnowledgeBaseItemResponse)
async def update_knowledge_item(
    item_id: str,
    update_data: KnowledgeBaseItemUpdate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(require_agent_or_admin),
    current_business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db)
):
    """Update a knowledge base item."""
    result = await db.execute(
        select(KnowledgeBaseItem).where(
            KnowledgeBaseItem.id == item_id,
            KnowledgeBaseItem.business_id == current_business.id
        )
    )
    item = result.scalar_one_or_none()

    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Knowledge base item not found"
        )

    # Update fields
    for field, value in update_data.model_dump(exclude_unset=True).items():
        setattr(item, field, value)

    await db.commit()
    await db.refresh(item)

    # Re-sync to vector store
    background_tasks.add_task(sync_kb_item, item.id, item.business_id, item.title, item.content, item.category)

    return item


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_knowledge_item(
    item_id: str,
    current_user: User = Depends(require_agent_or_admin),
    current_business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db)
):
    """Delete a knowledge base item (soft delete)."""
    result = await db.execute(
        select(KnowledgeBaseItem).where(
            KnowledgeBaseItem.id == item_id,
            KnowledgeBaseItem.business_id == current_business.id
        )
    )
    item = result.scalar_one_or_none()

    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Knowledge base item not found"
        )

    item.is_active = False
    await db.commit()

    return None


@router.post("/{item_id}/sync", response_model=KnowledgeBaseItemResponse)
async def sync_knowledge_item(
    item_id: str,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(require_agent_or_admin),
    current_business: Business = Depends(get_current_business),
    db: AsyncSession = Depends(get_db)
):
    """Manually trigger sync to Pinecone."""
    result = await db.execute(
        select(KnowledgeBaseItem).where(
            KnowledgeBaseItem.id == item_id,
            KnowledgeBaseItem.business_id == current_business.id
        )
    )
    item = result.scalar_one_or_none()

    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Knowledge base item not found"
        )

    background_tasks.add_task(sync_kb_item, item.id, item.business_id, item.title, item.content, item.category)

    return item


async def sync_kb_item(item_id: str, business_id: str, title: str, content: str, category: Optional[str]):
    """Sync knowledge item to vector store (background task)."""
    await sync_knowledge_item(item_id, business_id, title, content, category)
