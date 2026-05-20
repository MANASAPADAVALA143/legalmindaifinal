from __future__ import annotations

from typing import Any, Dict, Optional

import hashlib
import hmac
import logging

from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.config import settings
from ...db.session import get_db
from ...services import vapi as vapi_tools
from ...services.vapi_service import vapi_client


logger = logging.getLogger(__name__)
router = APIRouter(prefix="/vapi", tags=["vapi"])


async def _trigger_n8n_workflow(payload: Dict[str, Any]) -> None:
  """
  Optionally forward events to n8n for automation workflows.
  """
  if not settings.N8N_WEBHOOK_URL:
      return
  try:
      import httpx

      async with httpx.AsyncClient(timeout=5.0) as client:
          await client.post(settings.N8N_WEBHOOK_URL, json=payload)
  except Exception:
      # Non-fatal
      pass


async def _publish_dashboard_event(event: Dict[str, Any]) -> None:
    """
    Placeholder for streaming events to a real-time dashboard.
    You can back this with Redis pub/sub, WebSockets, or a separate event bus.
    """
    # For now we only log; implement your preferred push mechanism here.
    return None


async def _handle_function_call(event: Dict[str, Any], db: AsyncSession) -> Dict[str, Any]:
    name: str = event.get("name") or event.get("toolName")  # type: ignore[assignment]
    arguments: Dict[str, Any] = event.get("arguments") or event.get("toolArguments") or {}

    if not name:
        raise HTTPException(status_code=400, detail="Missing function name")

    if name == "search_practice_areas":
        result = await vapi_tools.search_practice_areas(db=db, query=str(arguments.get("query", "")))
    elif name == "check_lawyer_availability":
        result = await vapi_tools.check_lawyer_availability(
            db=db,
            practice_area=str(arguments.get("practice_area", "")),
            date_range=str(arguments.get("date_range", "")),
        )
    elif name == "book_consultation":
        result = await vapi_tools.book_consultation(
            db=db,
            lawyer_id=int(arguments.get("lawyer_id")),
            datetime_iso=str(arguments.get("datetime")),
            client_name=str(arguments.get("client_name", "")),
            client_phone=str(arguments.get("client_phone", "")),
            case_type=str(arguments.get("case_type", "")),
        )
    elif name == "qualify_case":
        result = await vapi_tools.qualify_case(
            case_type=str(arguments.get("case_type", "")),
            details=dict(arguments.get("details") or {}),
        )
    elif name == "search_knowledge_base":
        result = await vapi_tools.search_knowledge_base(query=str(arguments.get("query", "")))
    else:
        raise HTTPException(status_code=400, detail=f"Unknown function: {name}")

    return {"tool": name, "result": result}


@router.post("/webhook", summary="VAPI call webhook")
async def vapi_webhook(
    request: Request,
    db: AsyncSession = Depends(get_db),
    x_vapi_signature: Optional[str] = Header(default=None, alias="x-vapi-signature"),
) -> Dict[str, Any]:
    """
    Receive VAPI call webhooks and handle assistant events + function calls.

    Expected generic event envelope (may vary based on VAPI configuration):
    {
      "event": "call-started|call-ended|assistant-request|function-call|transcript-update",
      "call": {...},
      "function": {"name": "...", "arguments": {...}} // for function-call
    }
    """
    body = await request.body()

    # Verify webhook signature (HMAC-SHA256 over raw body using shared secret)
    if settings.VAPI_WEBHOOK_SECRET:
        if not x_vapi_signature:
            logger.warning("Missing VAPI signature header")
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing VAPI signature")
        expected = hmac.new(
            settings.VAPI_WEBHOOK_SECRET.encode("utf-8"),
            body,
            hashlib.sha256,
        ).hexdigest()
        if not hmac.compare_digest(expected, x_vapi_signature):
            logger.warning("Invalid VAPI signature")
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid VAPI signature")

    payload = await request.json()
    event_type: str = payload.get("event") or payload.get("type")  # type: ignore[assignment]

    try:
        # Persist call metadata / transcript for all events that contain call info.
        if "call_id" in payload or "id" in payload:
            await vapi_tools.store_call_webhook(db=db, payload=payload)

        await _trigger_n8n_workflow(payload)
        await _publish_dashboard_event({"event": event_type, "payload": payload})

        if event_type in {"assistant-request", "function-call"}:
            fn_payload = payload.get("function") or payload.get("tool") or payload
            try:
                tool_result = await _handle_function_call(fn_payload, db)
                return {"status": "ok", "functionResult": tool_result}
            except Exception as exc:  # noqa: BLE001
                logger.exception("VAPI function-call handling failed")
                # Fallback response to allow assistant to escalate to human
                return {
                    "status": "error",
                    "escalate": True,
                    "message": "Sorry, I could not complete that action. Please transfer this caller to a human.",
                }

        if event_type in {"call-started", "call-ended", "transcript-update"}:
            return {"status": "ok"}

        # Default acknowledgement for unknown / future event types
        return {"status": "ignored", "event": event_type}
    except Exception:  # noqa: BLE001
        logger.exception("Unhandled error in VAPI webhook")
        # Return generic error but still 200 so VAPI can decide on fallback/escalation
        return {
            "status": "error",
            "escalate": True,
            "message": "Internal error while processing the call. Please route caller to a human.",
        }

