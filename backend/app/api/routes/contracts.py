from __future__ import annotations

import os
import tempfile
from datetime import datetime, timezone
from typing import Any, Dict, List

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from ...core.security import get_current_user
from ...database import get_supabase, is_supabase_configured
from ...db.session import get_db
from ...models.domain import User
from ...schemas.auth import AuthenticatedUser
from ...services.contract_review import contract_review_service

router = APIRouter(prefix="/contracts", tags=["contracts"])

ALLOWED_EXTENSIONS = {".pdf", ".docx"}
MAX_FILE_BYTES = 20 * 1024 * 1024


async def _firm_id_for_user(db: AsyncSession, user: AuthenticatedUser) -> str:
    result = await db.execute(select(User).where(User.id == user.id))
    db_user = result.scalar_one_or_none()
    if not db_user or not db_user.law_firm_id:
        raise HTTPException(status_code=400, detail="User is not linked to a law firm")
    return str(db_user.law_firm_id)


@router.post("/upload", summary="Upload contract for UAE/DIFC law review")
async def upload_contract(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    user: AuthenticatedUser = Depends(get_current_user),
) -> Dict[str, Any]:
    if not is_supabase_configured():
        raise HTTPException(status_code=503, detail="Supabase is not configured")
    if not file.filename:
        raise HTTPException(status_code=400, detail="Filename is required")

    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Only PDF and DOCX files are allowed")

    contents = await file.read()
    if len(contents) > MAX_FILE_BYTES:
        raise HTTPException(status_code=400, detail="File exceeds 20MB limit")

    firm_id = await _firm_id_for_user(db, user)

    suffix = ext
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(contents)
        tmp_path = tmp.name

    try:
        result = contract_review_service.run_full_review(
            firm_id=firm_id,
            file_path=tmp_path,
            original_filename=file.filename,
        )
    finally:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass

    if result.get("error"):
        raise HTTPException(status_code=500, detail=result["error"])

    return result


@router.get("/reviews/{firm_id}", summary="List contract reviews for a firm")
async def list_reviews(
    firm_id: str,
    db: AsyncSession = Depends(get_db),
    user: AuthenticatedUser = Depends(get_current_user),
) -> List[Dict[str, Any]]:
    if not is_supabase_configured():
        raise HTTPException(status_code=503, detail="Supabase is not configured")

    user_firm_id = await _firm_id_for_user(db, user)
    if user_firm_id != firm_id:
        raise HTTPException(status_code=403, detail="Access denied")

    supabase = get_supabase()
    result = (
        supabase.table("contract_reviews")
        .select("id, filename, overall_risk_score, overall_risk_label, created_at")
        .eq("firm_id", firm_id)
        .order("created_at", desc=True)
        .limit(20)
        .execute()
    )
    return result.data or []


@router.get("/reviews/{firm_id}/{review_id}", summary="Get full contract review")
async def get_review(
    firm_id: str,
    review_id: str,
    db: AsyncSession = Depends(get_db),
    user: AuthenticatedUser = Depends(get_current_user),
) -> Dict[str, Any]:
    if not is_supabase_configured():
        raise HTTPException(status_code=503, detail="Supabase is not configured")

    user_firm_id = await _firm_id_for_user(db, user)
    if user_firm_id != firm_id:
        raise HTTPException(status_code=403, detail="Access denied")

    supabase = get_supabase()
    result = (
        supabase.table("contract_reviews")
        .select("*")
        .eq("id", review_id)
        .eq("firm_id", firm_id)
        .limit(1)
        .execute()
    )
    if not result.data:
        raise HTTPException(status_code=404, detail="Review not found")
    return result.data[0]


@router.delete("/reviews/{review_id}", summary="Delete a contract review")
async def delete_review(
    review_id: str,
    db: AsyncSession = Depends(get_db),
    user: AuthenticatedUser = Depends(get_current_user),
) -> Dict[str, bool]:
    if not is_supabase_configured():
        raise HTTPException(status_code=503, detail="Supabase is not configured")

    firm_id = await _firm_id_for_user(db, user)
    supabase = get_supabase()

    existing = (
        supabase.table("contract_reviews")
        .select("id")
        .eq("id", review_id)
        .eq("firm_id", firm_id)
        .limit(1)
        .execute()
    )
    if not existing.data:
        raise HTTPException(status_code=404, detail="Review not found")

    supabase.table("contract_reviews").delete().eq("id", review_id).execute()
    return {"success": True}


@router.get("/stats/{firm_id}", summary="Contract review stats for dashboard")
async def contract_stats(
    firm_id: str,
    db: AsyncSession = Depends(get_db),
    user: AuthenticatedUser = Depends(get_current_user),
) -> Dict[str, int]:
    if not is_supabase_configured():
        return {"reviewed_this_month": 0, "high_risk_this_month": 0}

    user_firm_id = await _firm_id_for_user(db, user)
    if user_firm_id != firm_id:
        raise HTTPException(status_code=403, detail="Access denied")

    now = datetime.now(timezone.utc)
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0).isoformat()

    supabase = get_supabase()
    rows = (
        supabase.table("contract_reviews")
        .select("overall_risk_label, created_at")
        .eq("firm_id", firm_id)
        .gte("created_at", month_start)
        .execute()
    )
    data = rows.data or []
    high = sum(1 for r in data if r.get("overall_risk_label") == "HIGH")
    return {"reviewed_this_month": len(data), "high_risk_this_month": high}
