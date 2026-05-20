from __future__ import annotations

from fastapi import APIRouter


router = APIRouter(tags=["health"])


@router.get("/health", summary="Health check")
async def health_check() -> dict:
    """
    Simple health check endpoint for uptime monitoring.
    """
    return {"status": "ok"}

