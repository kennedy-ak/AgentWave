"""Pydantic schemas for request/response validation."""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field
from enum import Enum


# Enums
class UserRole(str, Enum):
    ADMIN = "admin"
    AGENT = "agent"
    VIEWER = "viewer"


class ConversationStatus(str, Enum):
    ACTIVE = "active"
    RESOLVED = "resolved"
    ESCALATED = "escalated"


class MessageSender(str, Enum):
    CUSTOMER = "customer"
    AGENT = "agent"
    HUMAN = "human"


class OrderStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"


class RefundStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    PROCESSED = "processed"


# Auth Schemas
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    user_id: Optional[str] = None
    email: Optional[str] = None


class LoginRequest(BaseModel):
    username: EmailStr  # FastAPI OAuth2 form uses 'username' field
    password: str


class UserBase(BaseModel):
    email: EmailStr
    name: str
    role: UserRole = UserRole.AGENT


class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=128)
    business_id: Optional[str] = None


class UserUpdate(BaseModel):
    name: Optional[str] = None
    role: Optional[UserRole] = None
    is_active: Optional[bool] = None


class UserResponse(UserBase):
    id: str
    business_id: str
    is_active: bool
    last_login: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Business Schemas
class BusinessBase(BaseModel):
    name: str
    whatsapp_number: str


class BusinessCreate(BusinessBase):
    whatsapp_phone_number_id: Optional[str] = None
    whatsapp_access_token: Optional[str] = None


class BusinessUpdate(BaseModel):
    name: Optional[str] = None
    whatsapp_number: Optional[str] = None
    stripe_account_id: Optional[str] = None


class BusinessResponse(BusinessBase):
    id: str
    stripe_account_id: Optional[str] = None
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# Customer Schemas
class CustomerBase(BaseModel):
    phone_number: str
    name: Optional[str] = None
    email: Optional[EmailStr] = None


class CustomerCreate(CustomerBase):
    pass


class CustomerUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None


class CustomerResponse(CustomerBase):
    id: str
    business_id: str
    whatsapp_contact_id: Optional[str] = None
    last_contact: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Message Schemas
class MessageBase(BaseModel):
    content: str = Field(..., min_length=1, max_length=4096)


class MessageCreate(MessageBase):
    conversation_id: str


class MessageResponse(MessageBase):
    id: str
    conversation_id: str
    sender: MessageSender
    sent_by_user_id: Optional[str] = None
    direction: str
    media_type: Optional[str] = None
    media_url: Optional[str] = None
    metadata: Optional[dict] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Conversation Schemas
class ConversationBase(BaseModel):
    ai_enabled: bool = True
    agent_mode: Optional[str] = None


class ConversationCreate(BaseModel):
    customer_phone_number: str


class ConversationUpdate(BaseModel):
    status: Optional[ConversationStatus] = None
    ai_enabled: Optional[bool] = None
    agent_mode: Optional[str] = None


class ConversationResponse(ConversationBase):
    id: str
    customer: CustomerResponse
    business_id: str
    status: ConversationStatus
    escalated_to_user_id: Optional[str] = None
    escalation_reason: Optional[str] = None
    last_message_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ConversationDetailResponse(ConversationResponse):
    messages: List[MessageResponse] = []


# Product Schemas
class ProductBase(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    category: Optional[str] = None
    sku: Optional[str] = None
    stock: int = 0
    image_url: Optional[str] = None


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    category: Optional[str] = None
    sku: Optional[str] = None
    stock: Optional[int] = None
    image_url: Optional[str] = None
    is_active: Optional[bool] = None


class ProductResponse(ProductBase):
    id: str
    business_id: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Order Schemas
class OrderItemBase(BaseModel):
    product_id: str
    product_name: str
    quantity: int
    unit_price: float


class OrderItemCreate(OrderItemBase):
    """Schema for creating order items."""
    pass


class OrderItemResponse(OrderItemBase):
    id: str
    total_price: float

    class Config:
        from_attributes = True


class OrderBase(BaseModel):
    customer_id: str


class OrderCreate(BaseModel):
    items: List[OrderItemBase]
    shipping_address: Optional[str] = None
    notes: Optional[str] = None


class OrderUpdate(BaseModel):
    status: Optional[OrderStatus] = None
    shipping_address: Optional[str] = None
    notes: Optional[str] = None


class OrderResponse(BaseModel):
    id: str
    business_id: str
    customer_id: str
    total_amount: float
    status: OrderStatus
    currency: str
    shipping_address: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    items: List[OrderItemResponse] = []

    class Config:
        from_attributes = True


# Refund Schemas
class RefundBase(BaseModel):
    amount: float
    reason: Optional[str] = None


class RefundCreate(RefundBase):
    order_id: str


class RefundUpdate(BaseModel):
    reason: Optional[str] = None


class RefundResponse(RefundBase):
    id: str
    order_id: str
    status: RefundStatus
    stripe_refund_id: Optional[str] = None
    rejection_reason: Optional[str] = None
    created_at: datetime
    processed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Knowledge Base Schemas
class KnowledgeBaseItemBase(BaseModel):
    title: str
    content: str
    category: Optional[str] = None


class KnowledgeBaseItemCreate(KnowledgeBaseItemBase):
    pass


class KnowledgeBaseItemUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    category: Optional[str] = None


class KnowledgeBaseItemResponse(KnowledgeBaseItemBase):
    id: str
    business_id: str
    pinecone_id: Optional[str] = None
    is_active: bool
    synced_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# WhatsApp Webhook Schemas
class WhatsAppMessage(BaseModel):
    from_: str = Field(..., alias="from")
    id: str
    timestamp: str
    text: Optional[dict] = None
    type: str


class WhatsAppWebhookEntry(BaseModel):
    id: str
    changes: List[dict]


class WhatsAppWebhookPayload(BaseModel):
    object: str
    entry: List[WhatsAppWebhookEntry]


# Analytics Schemas
class AnalyticsMetrics(BaseModel):
    period: str
    total_conversations: int
    total_messages: int
    avg_response_time: float
    ai_accuracy_rate: float
    escalated_count: int
    sales_attribution: List[dict]
    conversation_volume: List[dict]


class SalesAttributionItem(BaseModel):
    product_id: str
    product_name: str
    conversions: int
    revenue: float


class ConversationVolumeItem(BaseModel):
    date: str
    count: int
