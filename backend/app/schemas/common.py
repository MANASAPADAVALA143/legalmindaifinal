from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, EmailStr, Field


class LawFirmBase(BaseModel):
    name: str
    website: Optional[str] = None
    address: Optional[str] = None
    practice_areas: Optional[List[str]] = None


class LawFirmCreate(LawFirmBase):
    pass


class LawFirmRead(LawFirmBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UserBase(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None


class UserCreate(UserBase):
    password: str = Field(min_length=8)
    law_firm_id: Optional[int] = None


class UserRead(UserBase):
    id: int
    is_active: bool
    is_superuser: bool
    law_firm_id: Optional[int]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AppointmentCreate(BaseModel):
    law_firm_id: int
    client_name: str
    client_contact: Optional[str] = None
    scheduled_for: datetime
    duration_minutes: int = 30
    notes: Optional[str] = None


class AppointmentRead(BaseModel):
    id: int
    law_firm_id: int
    user_id: Optional[int]
    client_name: str
    client_contact: Optional[str]
    scheduled_for: datetime
    duration_minutes: int
    status: str
    notes: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CaseSearchQuery(BaseModel):
    query: Optional[str] = None
    citation: Optional[str] = None
    practice_area: Optional[str] = None
    limit: int = Field(default=10, le=50)


class CaseRead(BaseModel):
    id: int
    citation: str
    title: str
    court: str
    decision_date: Optional[datetime]
    summary: Optional[str]
    practice_areas: Optional[List[str]]
    metadata: Optional[Dict[str, Any]]

    class Config:
        from_attributes = True


class DocumentUploadResponse(BaseModel):
    document_id: int
    filename: str
    content_type: str


class AnalyticsStats(BaseModel):
    total_cases_indexed: int
    total_lawyers: int
    avg_response_time_seconds: float
    accuracy_rate: float
    active_calls: int
    documents_indexed: int

