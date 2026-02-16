"""Application configuration using pydantic-settings."""
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra="ignore"
    )

    # Database
    database_url: str = ""

    # API Keys
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    anthropic_api_key: str = ""
    openai_api_key: str = ""

    # WhatsApp
    whatsapp_phone_number_id: str = ""
    whatsapp_access_token: str = ""
    whatsapp_webhook_verify_token: str = ""

    # Pinecone
    pinecone_api_key: str = ""
    pinecone_index: str = "agentwave"

    # Stripe
    stripe_secret_key: str = ""
    stripe_webhook_secret: str = ""

    # Application
    secret_key: str = ""
    frontend_url: str = "http://localhost:3000"
    backend_url: str = "http://localhost:8000"
    app_name: str = "AgentWave"
    debug: bool = True

    # JWT
    access_token_expire_minutes: int = 60 * 24 * 7  # 1 week
    algorithm: str = "HS256"


settings = Settings()
