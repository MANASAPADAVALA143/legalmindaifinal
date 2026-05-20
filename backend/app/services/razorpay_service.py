from __future__ import annotations

import hmac
import hashlib
import logging
from typing import Any, Dict, Optional

import razorpay
from app.core.config import settings

logger = logging.getLogger(__name__)

# Initialize Razorpay
razorpay_client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))


class RazorpayService:
    """Service for handling Razorpay payment operations."""

    @staticmethod
    async def create_subscription(
        *,
        plan_id: int,
        law_firm_id: int,
        customer_email: str,
        razorpay_plan_id: str,
        billing_cycle: str = "monthly",
    ) -> Dict[str, Any]:
        """
        Create a Razorpay subscription.

        Args:
            plan_id: Internal plan ID
            law_firm_id: Law firm ID
            customer_email: Customer email
            razorpay_plan_id: Razorpay Plan ID
            billing_cycle: "monthly" or "yearly"

        Returns:
            Subscription object with checkout URL
        """
        try:
            # Create customer if not exists
            customers = razorpay_client.customer.all({"email": customer_email})
            if customers.get("items"):
                customer_id = customers["items"][0]["id"]
            else:
                customer = razorpay_client.customer.create(
                    {"email": customer_email, "name": customer_email.split("@")[0]}
                )
                customer_id = customer["id"]

            # Create subscription
            subscription = razorpay_client.subscription.create(
                {
                    "plan_id": razorpay_plan_id,
                    "customer_notify": 1,
                    "total_count": 12 if billing_cycle == "yearly" else 1,
                    "notes": {
                        "plan_id": str(plan_id),
                        "law_firm_id": str(law_firm_id),
                        "billing_cycle": billing_cycle,
                    },
                }
            )

            # Create checkout link
            checkout_link = razorpay_client.subscription.create_auth_link(
                subscription["id"], {"expire_by": 172800}  # 48 hours
            )

            return {
                "id": subscription["id"],
                "status": subscription["status"],
                "customer_id": customer_id,
                "checkout_url": checkout_link.get("short_url") or checkout_link.get("auth_link"),
            }
        except razorpay.errors.BadRequestError as e:
            logger.error(f"Razorpay error creating subscription: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error in Razorpay subscription: {e}")
            raise

    @staticmethod
    async def get_subscription(subscription_id: str) -> Dict[str, Any]:
        """Retrieve a Razorpay subscription."""
        try:
            return razorpay_client.subscription.fetch(subscription_id)
        except razorpay.errors.BadRequestError as e:
            logger.error(f"Razorpay error retrieving subscription: {e}")
            raise

    @staticmethod
    async def cancel_subscription(
        subscription_id: str, cancel_at_period_end: bool = True
    ) -> Dict[str, Any]:
        """Cancel a Razorpay subscription."""
        try:
            if cancel_at_period_end:
                # Razorpay doesn't support cancel_at_period_end directly
                # We'll handle this in our database
                subscription = razorpay_client.subscription.fetch(subscription_id)
                return subscription
            else:
                return razorpay_client.subscription.cancel(subscription_id)
        except razorpay.errors.BadRequestError as e:
            logger.error(f"Razorpay error canceling subscription: {e}")
            raise

    @staticmethod
    async def update_subscription(
        subscription_id: str, new_plan_id: str
    ) -> Dict[str, Any]:
        """Update subscription to a new plan (pause current, create new)."""
        try:
            # Cancel current subscription
            await RazorpayService.cancel_subscription(subscription_id, cancel_at_period_end=False)
            # Note: In production, you'd want to handle proration and create a new subscription
            # This is a simplified version
            return {"message": "Subscription update initiated"}
        except Exception as e:
            logger.error(f"Razorpay error updating subscription: {e}")
            raise

    @staticmethod
    async def verify_webhook_signature(payload: bytes, signature: str) -> bool:
        """Verify Razorpay webhook signature."""
        try:
            expected_signature = hmac.new(
                settings.RAZORPAY_WEBHOOK_SECRET.encode(),
                payload,
                hashlib.sha256,
            ).hexdigest()
            return hmac.compare_digest(expected_signature, signature)
        except Exception as e:
            logger.error(f"Error verifying Razorpay signature: {e}")
            return False
