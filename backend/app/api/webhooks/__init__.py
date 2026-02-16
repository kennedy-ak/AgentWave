"""Webhook API modules."""
from fastapi import APIRouter
from app.api.webhooks.whatsapp import router as whatsapp_router

router = APIRouter()
router.include_router(whatsapp_router)
