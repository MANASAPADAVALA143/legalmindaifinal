from __future__ import annotations

from typing import Any, Dict, Optional

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from ..deps_legal_access import LegalApiPrincipal, firm_namespace_for_legal, require_legal_api_access
from ...services.voice_legal_research import run_judge_profile, run_legal_research

router = APIRouter(prefix="/legal", tags=["legal"])


class LegalResearchRequest(BaseModel):
    query: str
    jurisdiction: str = Field(default="us", description="us or in")
    context: Optional[str] = None
    firm_id: Optional[str] = Field(
        default=None,
        description="When using x-voice-service-key, scopes RAG namespace to this firm id.",
    )
    language: Optional[str] = None


class JudgeProfileRequest(BaseModel):
    judge_name: str
    court: Optional[str] = None
    jurisdiction: str = "us"


@router.post("/research", summary="Legal RAG + rationalisation for apps and voice layer")
async def legal_research(
    payload: LegalResearchRequest,
    principal: LegalApiPrincipal = Depends(require_legal_api_access),
) -> Dict[str, Any]:
    ns = firm_namespace_for_legal(principal, payload.firm_id)
    return await run_legal_research(
        query=payload.query,
        jurisdiction=payload.jurisdiction,
        user_language=payload.language,
        firm_namespace=ns,
        extra_context=payload.context,
    )


@router.post("/judge-profile", summary="Judge-focused brief from retrieved opinions")
async def judge_profile(
    payload: JudgeProfileRequest,
    _: LegalApiPrincipal = Depends(require_legal_api_access),
) -> Dict[str, Any]:
    return await run_judge_profile(
        judge_name=payload.judge_name.strip(),
        court=payload.court.strip() if payload.court else None,
        jurisdiction=payload.jurisdiction,
    )
