from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from ...core.security import get_current_user
from ...db.session import get_db
from ...models.domain import Case
from ...schemas.auth import AuthenticatedUser
from ...schemas.common import CaseRead, CaseSearchQuery


router = APIRouter(prefix="/cases", tags=["cases"])


@router.get("/search", response_model=List[CaseRead], summary="Search cases by criteria")
async def search_cases(
    query: CaseSearchQuery = Depends(),
    db: AsyncSession = Depends(get_db),
    user: AuthenticatedUser = Depends(get_current_user),
) -> List[CaseRead]:
    stmt = select(Case)

    if query.citation:
        stmt = stmt.where(Case.citation.ilike(f"%{query.citation}%"))
    if query.query:
        q = f"%{query.query}%"
        stmt = stmt.where((Case.title.ilike(q)) | (Case.summary.ilike(q)))
    if query.practice_area:
        # Simple containment check for practice_areas JSONB
        stmt = stmt.where(Case.practice_areas.contains([query.practice_area]))  # type: ignore[arg-type]

    stmt = stmt.limit(query.limit)
    result = await db.execute(stmt)
    cases = list(result.scalars())
    return [CaseRead.model_validate(c) for c in cases]

