from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from ...core.security import get_current_user
from ...db.session import get_db
from ...models.domain import Invoice, LawFirm, Subscription, SubscriptionPlan
from ...schemas.auth import AuthenticatedUser
from ...schemas.subscription import (
    CheckoutSessionResponse,
    CreateCheckoutSessionRequest,
    InvoiceOut,
    SubscriptionOut,
    SubscriptionPlanOut,
    UpdateSubscriptionRequest,
)
from ...services.razorpay_service import RazorpayService
from ...services.stripe_service import StripeService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/subscriptions", tags=["subscriptions"])


@router.get("/plans", response_model=List[SubscriptionPlanOut], summary="List all subscription plans")
async def list_plans(
    market: Optional[str] = None,  # "us" or "in"
    db: AsyncSession = Depends(get_db),
) -> List[SubscriptionPlanOut]:
    """Get all available subscription plans, optionally filtered by market."""
    query = select(SubscriptionPlan).where(SubscriptionPlan.is_active == True)
    if market:
        query = query.where(SubscriptionPlan.market == market)

    result = await db.execute(query)
    plans = result.scalars().all()
    return [SubscriptionPlanOut.model_validate(p) for p in plans]


@router.get("/current", response_model=SubscriptionOut, summary="Get current subscription")
async def get_current_subscription(
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> SubscriptionOut:
    """Get the current active subscription for the user's law firm."""
    # Get user's law firm
    result = await db.execute(select(LawFirm).where(LawFirm.id == user.law_firm_id))
    law_firm = result.scalar_one_or_none()
    if not law_firm:
        raise HTTPException(status_code=404, detail="Law firm not found")

    # Get active subscription
    result = await db.execute(
        select(Subscription)
        .where(Subscription.law_firm_id == law_firm.id)
        .where(Subscription.status == "active")
        .order_by(Subscription.created_at.desc())
    )
    subscription = result.scalar_one_or_none()

    if not subscription:
        raise HTTPException(status_code=404, detail="No active subscription found")

    # Load plan
    await db.refresh(subscription, ["plan"])
    return SubscriptionOut.model_validate(subscription)


@router.post("/checkout", response_model=CheckoutSessionResponse, summary="Create checkout session")
async def create_checkout_session(
    payload: CreateCheckoutSessionRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> CheckoutSessionResponse:
    """Create a checkout session for subscription (Stripe or Razorpay)."""
    # Get plan
    result = await db.execute(select(SubscriptionPlan).where(SubscriptionPlan.id == payload.plan_id))
    plan = result.scalar_one_or_none()
    if not plan or not plan.is_active:
        raise HTTPException(status_code=404, detail="Plan not found")

    # Verify market matches
    if plan.market != payload.market:
        raise HTTPException(
            status_code=400, detail=f"Plan is for {plan.market} market, not {payload.market}"
        )

    # Get user's law firm
    result = await db.execute(select(LawFirm).where(LawFirm.id == user.law_firm_id))
    law_firm = result.scalar_one_or_none()
    if not law_firm:
        raise HTTPException(status_code=404, detail="Law firm not found")

    # Determine price ID based on billing cycle
    if payload.billing_cycle == "yearly" and plan.price_yearly:
        price_amount = plan.price_yearly
    else:
        price_amount = plan.price_monthly

    # Create checkout session based on market
    if payload.market == "us":
        if not plan.stripe_price_id:
            raise HTTPException(status_code=400, detail="Stripe price ID not configured for this plan")
        
        session = await StripeService.create_checkout_session(
            plan_id=plan.id,
            law_firm_id=law_firm.id,
            customer_email=user.email,
            price_id=plan.stripe_price_id,
            billing_cycle=payload.billing_cycle,
        )
        return CheckoutSessionResponse(
            checkout_url=session["url"],
            session_id=session["id"],
        )
    else:  # India market
        if not plan.razorpay_plan_id:
            raise HTTPException(status_code=400, detail="Razorpay plan ID not configured for this plan")
        
        subscription = await RazorpayService.create_subscription(
            plan_id=plan.id,
            law_firm_id=law_firm.id,
            customer_email=user.email,
            razorpay_plan_id=plan.razorpay_plan_id,
            billing_cycle=payload.billing_cycle,
        )
        return CheckoutSessionResponse(
            checkout_url=subscription["checkout_url"],
            session_id=subscription["id"],
        )


@router.patch("/current", response_model=SubscriptionOut, summary="Update subscription")
async def update_subscription(
    payload: UpdateSubscriptionRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> SubscriptionOut:
    """Update current subscription (change plan or cancel)."""
    # Get current subscription
    result = await db.execute(
        select(Subscription)
        .where(Subscription.law_firm_id == user.law_firm_id)
        .where(Subscription.status == "active")
    )
    subscription = result.scalar_one_or_none()
    if not subscription:
        raise HTTPException(status_code=404, detail="No active subscription found")

    # Update plan if requested
    if payload.plan_id:
        result = await db.execute(select(SubscriptionPlan).where(SubscriptionPlan.id == payload.plan_id))
        new_plan = result.scalar_one_or_none()
        if not new_plan:
            raise HTTPException(status_code=404, detail="Plan not found")

        # Update via payment provider
        if subscription.payment_provider == "stripe" and subscription.stripe_subscription_id:
            await StripeService.update_subscription(
                subscription.stripe_subscription_id, new_plan.stripe_price_id or ""
            )
        elif subscription.payment_provider == "razorpay" and subscription.razorpay_subscription_id:
            await RazorpayService.update_subscription(
                subscription.razorpay_subscription_id, new_plan.razorpay_plan_id or ""
            )

        subscription.plan_id = new_plan.id

    # Update cancel_at_period_end if requested
    if payload.cancel_at_period_end is not None:
        subscription.cancel_at_period_end = payload.cancel_at_period_end
        if payload.cancel_at_period_end:
            subscription.cancelled_at = datetime.utcnow()
        else:
            subscription.cancelled_at = None

        # Update via payment provider
        if subscription.payment_provider == "stripe" and subscription.stripe_subscription_id:
            await StripeService.cancel_subscription(
                subscription.stripe_subscription_id, cancel_at_period_end=payload.cancel_at_period_end
            )
        elif subscription.payment_provider == "razorpay" and subscription.razorpay_subscription_id:
            await RazorpayService.cancel_subscription(
                subscription.razorpay_subscription_id, cancel_at_period_end=payload.cancel_at_period_end
            )

    await db.commit()
    await db.refresh(subscription, ["plan"])
    return SubscriptionOut.model_validate(subscription)


@router.get("/invoices", response_model=List[InvoiceOut], summary="List invoices")
async def list_invoices(
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    limit: int = 50,
    offset: int = 0,
) -> List[InvoiceOut]:
    """Get invoices for the user's law firm."""
    result = await db.execute(
        select(Invoice)
        .where(Invoice.law_firm_id == user.law_firm_id)
        .order_by(Invoice.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    invoices = result.scalars().all()
    return [InvoiceOut.model_validate(inv) for inv in invoices]
