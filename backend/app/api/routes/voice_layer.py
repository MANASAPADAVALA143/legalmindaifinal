from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

import httpx
from fastapi import APIRouter, Header, HTTPException, status
from pydantic import BaseModel, Field

from ...core.config import settings
from ...services.voice_legal_research import run_judge_profile, run_legal_research

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/voice-layer", tags=["voice-layer"])


class CallCompletePayload(BaseModel):
    call_sid: str
    firm_id: Optional[str] = None
    caller_name: Optional[str] = None
    caller_phone: Optional[str] = None
    practice_area: Optional[str] = None
    qualification_score: Optional[int] = None
    lead_status: Optional[str] = None
    structured_intake_data: Dict[str, Any] = Field(default_factory=dict)
    consult_booked: bool = False
    consult_datetime: Optional[str] = None
    call_transcript: str = ""
    call_duration_seconds: Optional[int] = None
    detected_jurisdiction: str = "us"
    recording_url: Optional[str] = None
    is_after_hours: Optional[bool] = None
    documents_requested: Optional[List[str]] = None
    documents_received: Optional[List[str]] = None


def _brief_markdown(research: Dict[str, Any]) -> str:
    parts = [
        f"## Conclusion\n{research.get('conclusion', '')}\n",
        "## Reasoning\n",
        *[f"- {r}\n" for r in research.get("reasoning") or []],
        "## Strategy\n",
        *[f"- {s}\n" for s in research.get("strategy") or []],
        "## Risks\n",
        *[f"- {x}\n" for x in research.get("risks") or []],
    ]
    return "".join(parts)


def _verify_webhook_secret(x_secret: str | None) -> None:
    expected = settings.VOICE_WEBHOOK_SECRET
    if not expected:
        logger.warning("VOICE_WEBHOOK_SECRET is not set; accepting call-complete without verification")
        return
    if not x_secret or x_secret != expected:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid webhook secret")


async def _supabase_insert_lead(row: Dict[str, Any]) -> Optional[str]:
    if not settings.SUPABASE_URL or not settings.SUPABASE_SERVICE_ROLE_KEY:
        logger.info("Supabase not configured; skipping lead upsert")
        return None
    url = f"{settings.SUPABASE_URL.rstrip('/')}/rest/v1/leads"
    headers = {
        "apikey": settings.SUPABASE_SERVICE_ROLE_KEY,
        "Authorization": f"Bearer {settings.SUPABASE_SERVICE_ROLE_KEY}",
        "Content-Type": "application/json",
        "Prefer": "return=representation",
    }
    async with httpx.AsyncClient(timeout=30.0) as client:
        r = await client.post(url, headers=headers, json=row)
        if r.status_code >= 400:
            logger.error("Supabase insert failed: %s %s", r.status_code, r.text)
            return None
        try:
            data = r.json()
            if isinstance(data, list) and data and isinstance(data[0], dict):
                rid = data[0].get("id")
                return str(rid) if rid is not None else None
        except Exception:
            logger.warning("Supabase insert OK but could not parse id from response")
    return None


async def _trigger_n8n(path_suffix: str, payload: Dict[str, Any]) -> None:
    if settings.N8N_LEGAL_INTAKE_WEBHOOK_URL:
        url = settings.N8N_LEGAL_INTAKE_WEBHOOK_URL.strip()
    else:
        base = (settings.N8N_WEBHOOK_URL or "").rstrip("/")
        if not base:
            return
        url = f"{base}{path_suffix}" if path_suffix.startswith("/") else f"{base}/{path_suffix}"
    headers: Dict[str, str] = {"Content-Type": "application/json"}
    if settings.N8N_WEBHOOK_SECRET:
        headers["x-gnanova-secret"] = settings.N8N_WEBHOOK_SECRET
    async with httpx.AsyncClient(timeout=30.0) as client:
        r = await client.post(url, headers=headers, json=payload)
        if r.status_code >= 400:
            logger.warning("n8n webhook returned %s: %s", r.status_code, r.text[:500])


@router.post("/webhooks/call-complete", summary="Post-call pipeline: research, judge profile, CRM hooks")
async def voice_call_complete(
    body: CallCompletePayload,
    x_gnanova_secret: str | None = Header(None, alias="x-gnanova-secret"),
) -> Dict[str, Any]:
    _verify_webhook_secret(x_gnanova_secret)

    transcript = body.call_transcript.strip()
    if not transcript:
        raise HTTPException(status_code=400, detail="call_transcript is required")

    firm_ns = f"firm-{body.firm_id}" if body.firm_id else "public"
    ctx = (
        f"Practice area: {body.practice_area or 'unknown'}. "
        f"This is a phone intake transcript for case preparation (not legal advice to the model user)."
    )

    try:
        research = await run_legal_research(
            query=transcript[:120_000],
            jurisdiction=body.detected_jurisdiction or "us",
            firm_namespace=firm_ns,
            extra_context=ctx,
        )
    except Exception as exc:
        logger.exception("Voice webhook legal research failed", extra={"call_sid": body.call_sid})
        research = {
            "query": transcript[:500],
            "conclusion": "Automated case research could not be completed.",
            "confidence": 0,
            "reasoning": [
                "Configure CourtListener token, Pinecone/OpenAI for RAG, and Anthropic for full rationalisation.",
                f"Error: {exc}",
            ],
            "strategy": ["Review the transcript manually and run research from the LegalMind dashboard."],
            "risks": ["No AI-generated precedents attached to this lead."],
            "citations": [],
            "jurisdiction": body.detected_jurisdiction or "us",
            "database_source": "error",
            "demo": False,
        }
    case_brief = _brief_markdown(research)

    judge_payload: Dict[str, Any] | None = None
    data = body.structured_intake_data or {}
    judge_name = data.get("judge_name") or data.get("judge")
    court_name = data.get("court_name") or data.get("court")
    if judge_name or court_name:
        try:
            judge_payload = await run_judge_profile(
                judge_name=str(judge_name or court_name or "Unknown"),
                court=str(court_name) if court_name else None,
                jurisdiction=body.detected_jurisdiction or "us",
            )
        except Exception as exc:
            logger.exception("Voice webhook judge profile failed", extra={"call_sid": body.call_sid})
            judge_payload = {
                "judge_name": str(judge_name or court_name),
                "court": court_name,
                "personality_profile": "Judge intelligence could not be generated.",
                "tone_preferences": [],
                "past_ruling_patterns": [],
                "error": str(exc),
            }

    lead_row: Dict[str, Any] = {
        "call_sid": body.call_sid,
        "firm_id": body.firm_id,
        "caller_name": body.caller_name,
        "caller_phone": body.caller_phone,
        "practice_area": body.practice_area,
        "qualification_score": body.qualification_score,
        "lead_status": body.lead_status,
        "structured_intake_data": body.structured_intake_data,
        "consult_booked": body.consult_booked,
        "consult_datetime": body.consult_datetime,
        "case_research_brief": case_brief,
        "judge_intelligence": judge_payload,
        "call_transcript": transcript[:50_000],
        "call_duration_seconds": body.call_duration_seconds,
        "recording_url": body.recording_url,
        "call_recording_url": body.recording_url,
        "is_after_hours": body.is_after_hours,
        "processing_status": "complete",
        "processed_at": datetime.now(timezone.utc).isoformat(),
    }
    if body.documents_requested is not None:
        lead_row["documents_requested"] = body.documents_requested
    if body.documents_received is not None:
        lead_row["documents_received"] = body.documents_received

    supabase_lead_id = await _supabase_insert_lead(lead_row)

    n8n_body = {
        **lead_row,
        "legalmind_research": research,
        "supabase_lead_id": supabase_lead_id,
        "documents_requested": body.documents_requested or [],
    }
    await _trigger_n8n("/legal-intake-complete", n8n_body)

    return {
        "ok": True,
        "call_sid": body.call_sid,
        "case_research_brief": case_brief,
        "judge_intelligence": judge_payload,
    }
