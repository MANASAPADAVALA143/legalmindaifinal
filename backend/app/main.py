from __future__ import annotations

import logging
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .core.config import settings
from .core.logging import configure_logging
from .core.rate_limiter import RateLimiterMiddleware
from .api.routes import (
    analytics,
    appointments,
    auth,
    cases,
    contracts,
    demo,
    documents,
    health,
    legal,
    payments,
    rag,
    subscriptions,
    vapi,
    voice_layer,
)


def create_app() -> FastAPI:
    """
    Application factory for the LegalMind AI backend.

    This uses an application factory to make testing and future scaling (e.g. multiple apps)
    easier and more explicit.
    """
    configure_logging()
    logger = logging.getLogger(__name__)

    app = FastAPI(
        title="LegalMind AI Backend",
        description=(
            "Production-ready FastAPI backend for LegalMind AI.\n\n"
            "Features:\n"
            "- JWT authentication\n"
            "- RAG pipeline with Pinecone + OpenAI\n"
            "- VAPI webhook integration\n"
            "- PostgreSQL + pgvector\n"
            "- Redis caching\n"
        ),
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    # CORS - Must be added BEFORE other middleware
    # Allow all localhost ports for development
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:5173",
            "http://localhost:5174",
            "http://localhost:3000",
            "http://127.0.0.1:5173",
            "http://127.0.0.1:5174",
            "http://127.0.0.1:3000",
            "https://gnanova.pro",
            "https://legalmindai.com",
        ] + [str(origin) for origin in settings.CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["*"],  # Allow all methods
        allow_headers=["*"],  # Allow all headers
        expose_headers=["*"],
    )

    # Rate limiting (simple in-memory/IP based, can be swapped with Redis)
    app.add_middleware(
        RateLimiterMiddleware,
        requests=settings.RATE_LIMIT_REQUESTS,
        window_seconds=settings.RATE_LIMIT_WINDOW_SECONDS,
        trusted_proxies=settings.TRUSTED_PROXIES,
    )

    # Routers
    app.include_router(health.router, prefix="/api")
    app.include_router(auth.router, prefix="/api")
    app.include_router(demo.router, prefix="/api")
    app.include_router(vapi.router, prefix="/api")
    app.include_router(legal.router, prefix="/api")
    app.include_router(rag.router, prefix="/api")
    app.include_router(documents.router, prefix="/api")
    app.include_router(contracts.router, prefix="/api")
    app.include_router(cases.router, prefix="/api")
    app.include_router(appointments.router, prefix="/api")
    app.include_router(analytics.router, prefix="/api")
    app.include_router(subscriptions.router, prefix="/api")
    app.include_router(payments.router, prefix="/api")
    app.include_router(voice_layer.router)

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        logger.warning("Validation error", extra={"path": request.url.path, "errors": exc.errors()})
        return JSONResponse(
            status_code=422,
            content={
                "detail": exc.errors(),
                "message": "Invalid request payload",
            },
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        logger.exception("Unhandled server error", extra={"path": request.url.path})
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error"},
        )

    logger.info("FastAPI application created")
    return app


app = create_app()

 