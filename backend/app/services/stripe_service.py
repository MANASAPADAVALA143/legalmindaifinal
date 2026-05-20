from __future__ import annotations

import logging
from typing import Any, Dict, Optional

import stripe
from app.core.config import settings

logger = logging.getLogger(__name__)

# Initialize Stripe
stripe.api_key = settings.STRIPE_SECRET_KEY


class StripeService:
    """Service for handling Stripe payment operations."""

    @staticmethod
    async def create_checkout_session(
        *,
        plan_id: int,
        law_firm_id: int,
        customer_email: str,
        price_id: str,
        billing_cycle: str = "monthly",
    ) -> Dict[str, Any]:
        """
        Create a Stripe Checkout Session for subscription.

        Args:
            plan_id: Internal plan ID
            law_firm_id: Law firm ID
            customer_email: Customer email
            price_id: Stripe Price ID
            billing_cycle: "monthly" or "yearly"

        Returns:
            Checkout session object
        """
        try:
            session = stripe.checkout.Session.create(
                customer_email=customer_email,
                payment_method_types=["card"],
                line_items=[
                    {
                        "price": price_id,
                        "quantity": 1,
                    }
                ],
                mode="subscription",
                success_url=f"{settings.FRONTEND_SUCCESS_URL}&session_id={{CHECKOUT_SESSION_ID}}",
                cancel_url=settings.FRONTEND_CANCEL_URL,
                metadata={
                    "plan_id": str(plan_id),
                    "law_firm_id": str(law_firm_id),
                    "billing_cycle": billing_cycle,
                },
                subscription_data={
                    "metadata": {
                        "plan_id": str(plan_id),
                        "law_firm_id": str(law_firm_id),
                    }
                },
            )
            return session
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error creating checkout session: {e}")
            raise

    @staticmethod
    async def get_subscription(subscription_id: str) -> Dict[str, Any]:
        """Retrieve a Stripe subscription."""
        try:
            return stripe.Subscription.retrieve(subscription_id)
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error retrieving subscription: {e}")
            raise

    @staticmethod
    async def cancel_subscription(
        subscription_id: str, cancel_at_period_end: bool = True
    ) -> Dict[str, Any]:
        """Cancel a Stripe subscription."""
        try:
            if cancel_at_period_end:
                return stripe.Subscription.modify(
                    subscription_id, cancel_at_period_end=True
                )
            else:
                return stripe.Subscription.delete(subscription_id)
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error canceling subscription: {e}")
            raise

    @staticmethod
    async def update_subscription(
        subscription_id: str, new_price_id: str
    ) -> Dict[str, Any]:
        """Update subscription to a new plan."""
        try:
            subscription = stripe.Subscription.retrieve(subscription_id)
            return stripe.Subscription.modify(
                subscription_id,
                items=[
                    {
                        "id": subscription["items"]["data"][0].id,
                        "price": new_price_id,
                    }
                ],
                proration_behavior="create_prorations",
            )
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error updating subscription: {e}")
            raise

    @staticmethod
    async def verify_webhook_signature(payload: bytes, signature: str) -> Dict[str, Any]:
        """Verify Stripe webhook signature."""
        try:
            return stripe.Webhook.construct_event(
                payload, signature, settings.STRIPE_WEBHOOK_SECRET
            )
        except ValueError as e:
            logger.error(f"Invalid payload: {e}")
            raise
        except stripe.error.SignatureVerificationError as e:
            logger.error(f"Invalid signature: {e}")
            raise
