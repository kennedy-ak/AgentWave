"""Main FastAPI application."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.core.config import settings
from app.database import init_db
from app.api import auth, webhooks, conversations, products, orders, refunds, knowledge, analytics, websocket, business


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    print("Starting AgentWave API...")
    print(f"Debug mode: {settings.debug}")

    # Initialize database tables (for development - use Alembic in production)
    if settings.debug:
        await init_db()
        print("Database tables initialized")

    yield

    # Shutdown
    print("Shutting down AgentWave API...")


# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    description="AI-powered WhatsApp customer service and sales platform",
    version="0.1.0",
    lifespan=lifespan,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.frontend_url,
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": settings.app_name,
        "version": "0.1.0"
    }


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Welcome to AgentWave API",
        "docs": "/docs",
        "health": "/health"
    }


# Include routers
app.include_router(auth.router, prefix="/api")
app.include_router(business.router, prefix="/api")
app.include_router(webhooks.router, prefix="/api")
app.include_router(conversations.router, prefix="/api")
app.include_router(products.router, prefix="/api")
app.include_router(orders.router, prefix="/api")
app.include_router(refunds.router, prefix="/api")
app.include_router(knowledge.router, prefix="/api")
app.include_router(analytics.router, prefix="/api")
app.include_router(websocket.router, prefix="/ws")
