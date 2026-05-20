from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base, TimestampMixin


class LawFirm(TimestampMixin, Base):
    __tablename__ = "law_firms"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    website: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    address: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    practice_areas: Mapped[Optional[List[str]]] = mapped_column(JSONB, nullable=True)

    users: Mapped[List["User"]] = relationship(back_populates="law_firm")
    appointments: Mapped[List["Appointment"]] = relationship(back_populates="law_firm")


class User(TimestampMixin, Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_superuser: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    law_firm_id: Mapped[Optional[int]] = mapped_column(ForeignKey("law_firms.id"))

    law_firm: Mapped[Optional[LawFirm]] = relationship(back_populates="users")
    appointments: Mapped[List["Appointment"]] = relationship(back_populates="user")


class CallLog(TimestampMixin, Base):
    __tablename__ = "call_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    external_id: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    law_firm_id: Mapped[Optional[int]] = mapped_column(ForeignKey("law_firms.id"))
    user_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"))
    direction: Mapped[str] = mapped_column(String(32))  # inbound / outbound
    status: Mapped[str] = mapped_column(String(32))
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    ended_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    transcript: Mapped[Optional[str]] = mapped_column(Text)
    meta_data: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)


class Document(TimestampMixin, Base):
    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    owner_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"))
    law_firm_id: Mapped[Optional[int]] = mapped_column(ForeignKey("law_firms.id"))
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    content_type: Mapped[str] = mapped_column(String(128), nullable=False)
    storage_path: Mapped[str] = mapped_column(String(512), nullable=False)
    num_pages: Mapped[Optional[int]] = mapped_column(Integer)
    meta_data: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)


class Case(TimestampMixin, Base):
    __tablename__ = "cases"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    citation: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(512), index=True)
    court: Mapped[str] = mapped_column(String(255), default="Supreme Court of India")
    decision_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    summary: Mapped[Optional[str]] = mapped_column(Text)
    practice_areas: Mapped[Optional[List[str]]] = mapped_column(JSONB, nullable=True)
    meta_data: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)


class Appointment(TimestampMixin, Base):
    __tablename__ = "appointments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"))
    law_firm_id: Mapped[Optional[int]] = mapped_column(ForeignKey("law_firms.id"))
    client_name: Mapped[str] = mapped_column(String(255), nullable=False)
    client_contact: Mapped[Optional[str]] = mapped_column(String(255))
    scheduled_for: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    duration_minutes: Mapped[int] = mapped_column(Integer, default=30)
    status: Mapped[str] = mapped_column(String(32), default="scheduled")  # scheduled/completed/cancelled
    notes: Mapped[Optional[str]] = mapped_column(Text)

    user: Mapped[Optional[User]] = relationship(back_populates="appointments")
    law_firm: Mapped[Optional[LawFirm]] = relationship(back_populates="appointments")


class KnowledgeBase(TimestampMixin, Base):
    __tablename__ = "knowledge_base"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    source: Mapped[str] = mapped_column(String(255), nullable=False)  # e.g. 'document', 'case'
    source_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    title: Mapped[str] = mapped_column(String(512), nullable=False)
    chunk_id: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    meta_data: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)


class SubscriptionPlan(TimestampMixin, Base):
    __tablename__ = "subscription_plans"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)  # e.g. "Starter", "Professional"
    slug: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)  # USD or INR
    price_monthly: Mapped[int] = mapped_column(Integer, nullable=False)  # in cents/paise
    price_yearly: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)  # in cents/paise
    stripe_price_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)  # Stripe Price ID
    razorpay_plan_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)  # Razorpay Plan ID
    features: Mapped[Optional[List[str]]] = mapped_column(JSONB, nullable=True)  # List of features
    max_calls_per_month: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    max_documents: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    max_users: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_popular: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    market: Mapped[str] = mapped_column(String(10), nullable=False, default="us")  # "us" or "in"


class Subscription(TimestampMixin, Base):
    __tablename__ = "subscriptions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    law_firm_id: Mapped[int] = mapped_column(ForeignKey("law_firms.id"), nullable=False, index=True)
    plan_id: Mapped[int] = mapped_column(ForeignKey("subscription_plans.id"), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="active")  # active, cancelled, past_due, trialing
    current_period_start: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    current_period_end: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    cancel_at_period_end: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    cancelled_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    
    # Payment provider IDs
    stripe_subscription_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)
    razorpay_subscription_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)
    
    # Payment method
    payment_provider: Mapped[str] = mapped_column(String(20), nullable=False)  # "stripe" or "razorpay"
    payment_method_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    
    # Metadata
    meta_data: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)

    law_firm: Mapped["LawFirm"] = relationship("LawFirm")
    plan: Mapped["SubscriptionPlan"] = relationship("SubscriptionPlan")


class Invoice(TimestampMixin, Base):
    __tablename__ = "invoices"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    subscription_id: Mapped[int] = mapped_column(ForeignKey("subscriptions.id"), nullable=False, index=True)
    law_firm_id: Mapped[int] = mapped_column(ForeignKey("law_firms.id"), nullable=False, index=True)
    invoice_number: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    amount: Mapped[int] = mapped_column(Integer, nullable=False)  # in cents/paise
    currency: Mapped[str] = mapped_column(String(3), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False)  # paid, pending, failed, refunded
    due_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    paid_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    
    # Payment provider IDs
    stripe_invoice_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    razorpay_payment_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    
    # PDF/invoice file
    invoice_url: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    
    meta_data: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)

    subscription: Mapped["Subscription"] = relationship("Subscription")

