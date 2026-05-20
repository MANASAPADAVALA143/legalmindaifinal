from __future__ import annotations

from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ...core.security import get_current_user
from ...schemas.auth import AuthenticatedUser
from ...services.rag_service import rag_service


router = APIRouter(prefix="/rag", tags=["rag"])


class RAGSearchRequest(BaseModel):
    """Request model for RAG search."""
    query: str
    k: int = 5
    namespace: Optional[str] = None
    filters: Optional[Dict[str, Any]] = None


@router.post("/search", summary="Search legal knowledge base using RAG")
async def rag_search(
    payload: RAGSearchRequest,
    user: AuthenticatedUser = Depends(get_current_user),
) -> Dict[str, Any]:
    query: str = payload.query.strip()
    k: int = payload.k
    firm_namespace: str = payload.namespace or f"firm-{user.id}"
    filters = payload.filters or {}

    if not query:
        raise HTTPException(status_code=400, detail="Query is required")

    result = await rag_service.answer_query(
        query=query,
        firm_namespace=firm_namespace,
        k=k,
        metadata_filters=filters,
    )
    return {
        "query": query,
        **result,
    }

