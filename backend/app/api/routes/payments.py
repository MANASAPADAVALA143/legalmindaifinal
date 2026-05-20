from __future__ import annotations

import logging
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from ...core.config import settings
from ...db.session import get_db
from ...models.domain import Invoice, LawFirm, Subscription, SubscriptionPlan
from ...services.razorpay_service import RazorpayService
from ...services.stripe_service import StripeService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/payments", tags=["payments"])


@router.post("/webhooks/stripe", summary="Stripe webhook handler")
async def stripe_webhook(
    request: Request,
    db: AsyncSession = Depends(get_db),
    stripe_signature: str = Header(..., alias="stripe-signature"),
) -> dict:
    """Handle Stripe webhook events."""
    payload = await request.body()
    
    try:
        event = await StripeService.verify_webhook_signature(payload, stripe_signature)
    except Exception as e:
        logger.error(f"Stripe webhook verification failed: {e}")
        raise HTTPException(status_code=400, detail="Invalid signature")

    event_type = event["type"]
    data = event["data"]["object"]

    logger.info(f"Stripe webhook received: {event_type}")

    try:
        if event_type == "checkout.session.completed":
            # Subscription created
            subscription_id = data.get("subscription")
            metadata = data.get("metadata", {})
            plan_id = int(metadata.get("plan_id", 0))
            law_firm_id = int(metadata.get("law_firm_id", 0))

            if subscription_id and plan_id and law_firm_id:
                # Get Stripe subscription details
                stripe_sub = await StripeService.get_subscription(subscription_id)
                
                # Get plan
                result = await db.execute(select(SubscriptionPlan).where(SubscriptionPlan.id == plan_id))
                plan = result.scalar_one_or_none()
                if not plan:
                    logger.error(f"Plan {plan_id} not found")
                    return {"status": "error"}

                # Create subscription record
                subscription = Subscription(
                    law_firm_id=law_firm_id,
                    plan_id=plan_id,
                    status="active",
                    current_period_start=datetime.fromtimestamp(stripe_sub["current_period_start"]),
                    current_period_end=datetime.fromtimestamp(stripe_sub["current_period_end"]),
                    stripe_subscription_id=subscription_id,
                    payment_provider="stripe",
                )
                db.add(subscription)
                await db.commit()

        elif event_type == "invoice.payment_succeeded":
            # Invoice paid
            subscription_id = data.get("subscription")
            invoice_id = data.get("id")
            amount_paid = data.get("amount_paid", 0)

            if subscription_id:
                result = await db.execute(
                    select(Subscription).where(Subscription.stripe_subscription_id == subscription_id)
                )
                subscription = result.scalar_one_or_none()
                if subscription:
                    # Create invoice record
                    invoice = Invoice(
                        subscription_id=subscription.id,
                        law_firm_id=subscription.law_firm_id,
                        invoice_number=f"INV-{invoice_id[:8].upper()}",
                        amount=amount_paid,
                        currency="usd",
                        status="paid",
                        paid_at=datetime.utcnow(),
                        stripe_invoice_id=invoice_id,
                        invoice_url=data.get("hosted_invoice_url"),
                    )
                    db.add(invoice)
                    await db.commit()

        elif event_type == "customer.subscription.updated":
            # Subscription updated
            subscription_id = data.get("id")
            status_str = data.get("status", "active")

            result = await db.execute(
                select(Subscription).where(Subscription.stripe_subscription_id == subscription_id)
            )
            subscription = result.scalar_one_or_none()
            if subscription:
                subscription.status = status_str
                subscription.current_period_start = datetime.fromtimestamp(data.get("current_period_start", 0))
                subscription.current_period_end = datetime.fromtimestamp(data.get("current_period_end", 0))
                await db.commit()

        elif event_type == "customer.subscription.deleted":
            # Subscription cancelled
            subscription_id = data.get("id")
            result = await db.execute(
                select(Subscription).where(Subscription.stripe_subscription_id == subscription_id)
            )
            subscription = result.scalar_one_or_none()
            if subscription:
                subscription.status = "cancelled"
                subscription.cancelled_at = datetime.utcnow()
                await db.commit()

    except Exception as e:
        logger.error(f"Error processing Stripe webhook: {e}", exc_info=True)
        return {"status": "error", "message": str(e)}

    return {"status": "success"}


@router.post("/webhooks/razorpay", summary="Razorpay webhook handler")
async def razorpay_webhook(
    request: Request,
    db: AsyncSession = Depends(get_db),
    x_razorpay_signature: str = Header(..., alias="x-razorpay-signature"),
) -> dict:
    """Handle Razorpay webhook events."""
    payload = await request.body()
    
    if not await RazorpayService.verify_webhook_signature(payload, x_razorpay_signature):
        logger.error("Razorpay webhook verification failed")
        raise HTTPException(status_code=400, detail="Invalid signature")

    import json
    data = json.loads(payload.decode())

    event = data.get("event")
    payload_data = data.get("payload", {})

    logger.info(f"Razorpay webhook received: {event}")

    try:
        if event == "subscription.activated":
            # Subscription created
            subscription_data = payload_data.get("subscription", {})
            subscription_id = subscription_data.get("id")
            plan_id = subscription_data.get("plan_id")
            notes = subscription_data.get("notes", {})
            internal_plan_id = int(notes.get("plan_id", 0))
            law_firm_id = int(notes.get("law_firm_id", 0))

            if internal_plan_id and law_firm_id:
                # Get plan
                result = await db.execute(
                    select(SubscriptionPlan).where(SubscriptionPlan.id == internal_plan_id)
                )
                plan = result.scalar_one_or_none()
                if not plan:
                    logger.error(f"Plan {internal_plan_id} not found")
                    return {"status": "error"}

                # Create subscription record
                subscription = Subscription(
                    law_firm_id=law_firm_id,
                    plan_id=internal_plan_id,
                    status="active",
                    current_period_start=datetime.utcnow(),
                    current_period_end=datetime.utcnow() + timedelta(days=30),
                    razorpay_subscription_id=subscription_id,
                    payment_provider="razorpay",
                )
                db.add(subscription)
                await db.commit()

        elif event == "payment.captured":
            # Payment successful
            payment_data = payload_data.get("payment", {})
            subscription_id = payment_data.get("subscription_id")
            payment_id = payment_data.get("id")
            amount = payment_data.get("amount", 0)

            if subscription_id:
                result = await db.execute(
                    select(Subscription).where(Subscription.razorpay_subscription_id == subscription_id)
                )
                subscription = result.scalar_one_or_none()
                if subscription:
                    # Create invoice record
                    invoice = Invoice(
                        subscription_id=subscription.id,
                        law_firm_id=subscription.law_firm_id,
                        invoice_number=f"INV-{payment_id[:8].upper()}",
                        amount=amount,
                        currency="inr",
                        status="paid",
                        paid_at=datetime.utcnow(),
                        razorpay_payment_id=payment_id,
                    )
                    db.add(invoice)
                    await db.commit()

        elif event == "subscription.cancelled":
            # Subscription cancelled
            subscription_data = payload_data.get("subscription", {})
            subscription_id = subscription_data.get("id")

            result = await db.execute(
                select(Subscription).where(Subscription.razorpay_subscription_id == subscription_id)
            )
            subscription = result.scalar_one_or_none()
            if subscription:
                subscription.status = "cancelled"
                subscription.cancelled_at = datetime.utcnow()
                await db.commit()

    except Exception as e:
        logger.error(f"Error processing Razorpay webhook: {e}", exc_info=True)
        return {"status": "error", "message": str(e)}

    return {"status": "success"}
