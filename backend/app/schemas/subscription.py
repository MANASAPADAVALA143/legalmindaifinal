from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class SubscriptionPlanOut(BaseModel):
    id: int
    name: str
    slug: str
    description: Optional[str] = None
    currency: str
    price_monthly: int  # in cents/paise
    price_yearly: Optional[int] = None
    features: Optional[List[str]] = None
    max_calls_per_month: Optional[int] = None
    max_documents: Optional[int] = None
    max_users: int
    is_active: bool
    is_popular: bool
    market: str  # "us" or "in"

    class Config:
        from_attributes = True


class SubscriptionOut(BaseModel):
    id: int
    law_firm_id: int
    plan_id: int
    status: str
    current_period_start: datetime
    current_period_end: datetime
    cancel_at_period_end: bool
    cancelled_at: Optional[datetime] = None
    payment_provider: str
    plan: SubscriptionPlanOut

    class Config:
        from_attributes = True


class InvoiceOut(BaseModel):
    id: int
    subscription_id: int
    law_firm_id: int
    invoice_number: str
    amount: int  # in cents/paise
    currency: str
    status: str
    due_date: Optional[datetime] = None
    paid_at: Optional[datetime] = None
    invoice_url: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class CreateCheckoutSessionRequest(BaseModel):
    plan_id: int
    billing_cycle: str = Field(default="monthly", pattern="^(monthly|yearly)$")
    market: str = Field(default="us", pattern="^(us|in)$")  # Determines Stripe vs Razorpay


class UpdateSubscriptionRequest(BaseModel):
    plan_id: Optional[int] = None
    cancel_at_period_end: Optional[bool] = None


class CheckoutSessionResponse(BaseModel):
    checkout_url: str
    session_id: str
