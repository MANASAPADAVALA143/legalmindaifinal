from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from ..core.crypto import encrypt_text
from ..models.domain import Appointment, CallLog, LawFirm
from .rag_service import rag_service


logger = logging.getLogger(__name__)


async def store_call_webhook(
    *, db: AsyncSession, payload: Dict[str, Any]
) -> CallLog:
    """
    Persist VAPI webhook payload (call transcript, metadata, etc.).
    """
    external_id = str(payload.get("call_id") or payload.get("id"))
    if not external_id:
        raise ValueError("call_id is required")

    result = await db.execute(select(CallLog).where(CallLog.external_id == external_id))
    call = result.scalar_one_or_none()
    if call is None:
        call = CallLog(external_id=external_id, status="received")

    call.direction = payload.get("direction", "inbound")
    # Encrypt transcript to protect PII at rest (if ENCRYPTION_KEY configured)
    transcript = payload.get("transcript_text")
    call.transcript = encrypt_text(transcript)
    call.metadata = payload
    call.started_at = _parse_dt(payload.get("started_at"))
    call.ended_at = _parse_dt(payload.get("ended_at"))

    db.add(call)
    await db.commit()
    await db.refresh(call)
    logger.info("Stored VAPI call webhook", extra={"external_id": external_id})
    return call


def _parse_dt(value: Any) -> Optional[datetime]:
    if not value:
        return None
    try:
        if isinstance(value, (int, float)):
            return datetime.fromtimestamp(float(value), tz=timezone.utc)
        return datetime.fromisoformat(str(value))
    except Exception:
        return None


async def search_practice_areas(*, db: AsyncSession, query: str) -> List[Dict[str, Any]]:
    """
    Tool: search_practice_areas

    Search what legal services the firm offers based on the caller's query.
    """
    result = await db.execute(select(LawFirm).limit(10))
    firms: List[LawFirm] = list(result.scalars())
    return [
        {
            "id": firm.id,
            "name": firm.name,
            "practice_areas": firm.practice_areas or [],
            # Placeholder values; you can extend the LawFirm model to support these explicitly.
            "lawyers": [],
            "success_rates": {},
        }
        for firm in firms
    ]


async def check_lawyer_availability(
    *, db: AsyncSession, practice_area: str, date_range: str
) -> Dict[str, Any]:
    """
    Tool: check_lawyer_availability

    Check which lawyers are available for consultation in a given practice area and date range.
    """
    # For now we return a stubbed structure; in production wire this into real schedules.
    result = await db.execute(select(LawFirm).limit(10))
    firms: List[LawFirm] = list(result.scalars())
    return {
        "practice_area": practice_area,
        "date_range": date_range,
        "availability": [
            {
                "law_firm_id": firm.id,
                "law_firm_name": firm.name,
                "lawyers": [],
                "slots": [],
            }
            for firm in firms
        ],
    }


async def book_consultation(
    *,
    db: AsyncSession,
    lawyer_id: int,
    datetime_iso: str,
    client_name: str,
    client_phone: str,
    case_type: str,
) -> Dict[str, Any]:
    """
    Tool: book_consultation

    Book a consultation appointment.
    """
    when = datetime.fromisoformat(datetime_iso)
    # In a real system, lawyer_id would map to a User or Lawyer table; here we leave it in metadata.
    appt = Appointment(
        client_name=client_name,
        client_contact=client_phone,
        scheduled_for=when,
        notes=f"Case type: {case_type}; lawyer_id={lawyer_id}",
        status="scheduled",
    )
    db.add(appt)
    await db.commit()
    await db.refresh(appt)
    return {
        "confirmation": True,
        "appointment_id": appt.id,
        "calendar_link": None,
    }


async def qualify_case(*, case_type: str, details: Dict[str, Any]) -> Dict[str, Any]:
    """
    Tool: qualify_case

    Determine if a case meets the firm's criteria based on structured details.
    """
    text = (details.get("summary") or "") + " " + " ".join(str(v) for v in details.values())
    text_lower = text.lower()
    high_keywords = ["supreme court", "high court", "constitutional", "merger", "acquisition"]
    medium_keywords = ["dispute", "contract", "employment", "family", "divorce"]

    qualified = any(k in text_lower for k in high_keywords + medium_keywords)
    priority = "low"
    if any(k in text_lower for k in high_keywords):
        priority = "high"
    elif any(k in text_lower for k in medium_keywords):
        priority = "medium"

    reasons = []
    if qualified:
        reasons.append("Matches one or more of the firm's practice focus keywords.")
    else:
        reasons.append("Does not clearly match the firm's focus areas based on the provided details.")

    return {
        "qualified": qualified,
        "priority": priority,
        "reasons": reasons,
    }


async def search_knowledge_base(*, query: str) -> Dict[str, Any]:
    """
    Tool: search_knowledge_base

    Use the RAG pipeline to search the firm's knowledge base.
    """
    # For VAPI, we can reuse a default namespace (e.g. public firm-level KB).
    result = await rag_service.answer_query(
        query=query,
        firm_namespace="public",
        k=5,
        metadata_filters=None,
    )
    return {
        "answer": result["answer"],
        "citations": result["citations"],
        "confidence_score": result["confidence"],
    }

