from __future__ import annotations

import logging
from typing import Any, Dict, Optional

from fastapi import APIRouter, Depends, HTTPException

from ...core.security import get_current_user_optional
from ...schemas.auth import AuthenticatedUser
from ...services.voice_legal_research import run_legal_research

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/demo", tags=["demo"])


@router.post("/query", summary="Handle demo queries with rationalisation engine")
async def handle_demo_query(
    payload: Dict[str, Any],
    user: AuthenticatedUser | None = Depends(get_current_user_optional),
) -> Dict[str, Any]:
    """
    Enhanced demo endpoint with Legal Rationalisation Engine.

    Flow:
    1. Retrieve relevant cases using RAG
    2. Generate structured legal analysis using Claude
    3. Return conclusion, reasoning, strategy, risks, citations
    """
    query: str = str(payload.get("query", "")).strip()
    jurisdiction: str = str(payload.get("jurisdiction", "us")).lower()
    user_language: Optional[str] = payload.get("language")

    if not query:
        raise HTTPException(status_code=400, detail="Query is required")

    if jurisdiction not in ["us", "in"]:
        jurisdiction = "us"

    firm_namespace = f"firm-{user.id}" if user else "public"

    try:
        result = await run_legal_research(
            query=query,
            jurisdiction=jurisdiction,
            user_language=user_language,
            firm_namespace=firm_namespace,
            extra_context=None,
        )
        return {**result, "demo": True}
    except Exception as e:
        logger.error("Demo query error: %s", e, exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to process query: {str(e)}") from e
