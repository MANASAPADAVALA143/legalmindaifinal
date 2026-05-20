from __future__ import annotations

from functools import lru_cache
from typing import List

from pydantic import AnyHttpUrl, Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Application
    APP_NAME: str = "LegalMind AI Backend"
    APP_ENV: str = Field(default="development", pattern="^(development|staging|production)$")
    APP_DEBUG: bool = False

    # Security
    JWT_SECRET_KEY: str = "CHANGE_ME_IN_PRODUCTION"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@db:5432/legalmind"

    # Redis
    REDIS_URL: str = "redis://redis:6379/0"

    # OpenAI
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL_COMPLETION: str = "gpt-4.1-mini"
    OPENAI_MODEL_EMBEDDING: str = "text-embedding-3-large"

    # Anthropic Claude (for Rationalisation Engine)
    ANTHROPIC_API_KEY: str = ""
    CLAUDE_MODEL: str = "claude-3-5-sonnet-20241022"
    CLAUDE_CONTRACT_MODEL: str = "claude-sonnet-4-20250514"

    # ChromaDB (UAE legal knowledge base)
    CHROMA_PERSIST_DIR: str = "data/chroma"

    # Legal Database APIs (for real case law)
    COURT_LISTENER_TOKEN: str = ""  # Free at courtlistener.com/api
    COURT_LISTENER_BASE: str = "https://www.courtlistener.com/api/rest/v4"  # Opinions API v4
    INDIAN_KANOON_API_KEY: str = ""  # Free at api.indiankanoon.org

    # Pinecone
    PINECONE_API_KEY: str = ""
    PINECONE_ENVIRONMENT: str = "gcp-starter"
    PINECONE_INDEX_NAME: str = "legalmind-rag"

    # VAPI
    VAPI_API_KEY: str = ""
    VAPI_WEBHOOK_SECRET: str = ""
    VAPI_BASE_URL: str = "https://api.vapi.ai"
    VAPI_ASSISTANT_ID: str = ""

    # Integrations
    N8N_WEBHOOK_URL: str = ""
    N8N_LEGAL_INTAKE_WEBHOOK_URL: str = ""
    N8N_WEBHOOK_SECRET: str = ""
    DASHBOARD_STREAM_URL: str = ""

    # Voice layer (VAPI → LegalMind)
    VOICE_LAYER_SERVICE_KEY: str = ""
    VOICE_WEBHOOK_SECRET: str = ""
    SUPABASE_URL: str = ""
    SUPABASE_SERVICE_ROLE_KEY: str = ""

    # Crypto / PII
    ENCRYPTION_KEY: str = ""

    # CORS
    CORS_ORIGINS: List[AnyHttpUrl] = Field(
        default_factory=lambda: [AnyHttpUrl("http://localhost:5173")]
    )

    # Rate limiting
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_WINDOW_SECONDS: int = 60
    TRUSTED_PROXIES: List[str] = Field(default_factory=list)

    # Stripe (US Market)
    STRIPE_SECRET_KEY: str = ""
    STRIPE_PUBLISHABLE_KEY: str = ""
    STRIPE_WEBHOOK_SECRET: str = ""

    # Razorpay (India Market)
    RAZORPAY_KEY_ID: str = ""
    RAZORPAY_KEY_SECRET: str = ""
    RAZORPAY_WEBHOOK_SECRET: str = ""

    # Frontend URLs
    FRONTEND_URL: str = "http://localhost:5173"
    FRONTEND_SUCCESS_URL: str = "http://localhost:5173/dashboard/billing?success=true"
    FRONTEND_CANCEL_URL: str = "http://localhost:5173/dashboard/billing?canceled=true"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

