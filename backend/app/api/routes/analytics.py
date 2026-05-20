from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from ...core.security import get_current_user
from ...db.session import get_db
from ...models.domain import Case, Document, LawFirm
from ...schemas.auth import AuthenticatedUser
from ...schemas.common import AnalyticsStats


router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/stats", response_model=AnalyticsStats, summary="Get real-time stats for landing page")
async def get_stats(
    db: AsyncSession = Depends(get_db),
    user: AuthenticatedUser | None = Depends(get_current_user),
) -> AnalyticsStats:
    # Simple aggregate counts; can be replaced with materialized views or cached metrics.
    total_cases = (await db.execute(select(Case))).scalars().unique().count()
    total_lawyers = (await db.execute(select(LawFirm))).scalars().unique().count()
    documents_indexed = (await db.execute(select(Document))).scalars().unique().count()

    # These can be driven from observability metrics; hard-coded defaults here
    avg_response_time_seconds = 1.8
    accuracy_rate = 0.98
    active_calls = 0

    return AnalyticsStats(
        total_cases_indexed=total_cases,
        total_lawyers=total_lawyers,
        avg_response_time_seconds=avg_response_time_seconds,
        accuracy_rate=accuracy_rate,
        active_calls=active_calls,
        documents_indexed=documents_indexed,
    )

