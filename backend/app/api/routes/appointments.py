from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from ...core.security import get_current_user
from ...db.session import get_db
from ...models.domain import Appointment
from ...schemas.auth import AuthenticatedUser
from ...schemas.common import AppointmentCreate, AppointmentRead


router = APIRouter(prefix="/appointments", tags=["appointments"])


@router.post("/book", response_model=AppointmentRead, summary="Book consultation")
async def book_appointment(
    payload: AppointmentCreate,
    db: AsyncSession = Depends(get_db),
    user: AuthenticatedUser = Depends(get_current_user),
) -> AppointmentRead:
    appt = Appointment(
        user_id=user.id,
        law_firm_id=payload.law_firm_id,
        client_name=payload.client_name,
        client_contact=payload.client_contact,
        scheduled_for=payload.scheduled_for,
        duration_minutes=payload.duration_minutes,
        notes=payload.notes,
        status="scheduled",
    )
    db.add(appt)
    await db.commit()
    await db.refresh(appt)
    return AppointmentRead.model_validate(appt)


@router.get("/", response_model=List[AppointmentRead], summary="List appointments")
async def list_appointments(
    db: AsyncSession = Depends(get_db),
    user: AuthenticatedUser = Depends(get_current_user),
) -> List[AppointmentRead]:
    result = await db.execute(select(Appointment).where(Appointment.user_id == user.id))
    appts = list(result.scalars())
    return [AppointmentRead.model_validate(a) for a in appts]

