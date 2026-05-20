"""
Seed subscription plans for US and India markets.

Run this script after setting up the database to create initial subscription plans.
"""
from __future__ import annotations

import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db_session
from app.models.domain import SubscriptionPlan


async def seed_plans() -> None:
    """Create initial subscription plans."""
    async for db in get_db_session():
        # Check if plans already exist
        from sqlalchemy.future import select
        result = await db.execute(select(SubscriptionPlan))
        existing = result.scalars().first()
        if existing:
            print("Subscription plans already exist. Skipping seed.")
            return

        # US Market Plans
        us_plans = [
            SubscriptionPlan(
                name="Starter",
                slug="starter",
                description="Perfect for solo attorneys getting started",
                currency="USD",
                price_monthly=49700,  # $497 in cents
                price_yearly=497000,  # $4,970 (2 months free)
                features=[
                    "500 AI calls/month",
                    "10 document uploads",
                    "1 user",
                    "Email support",
                    "Basic analytics",
                ],
                max_calls_per_month=500,
                max_documents=10,
                max_users=1,
                is_active=True,
                is_popular=False,
                market="us",
                # Note: Set stripe_price_id after creating prices in Stripe dashboard
                stripe_price_id=None,
            ),
            SubscriptionPlan(
                name="Professional",
                slug="professional",
                description="For small firms with growing needs",
                currency="USD",
                price_monthly=99700,  # $997 in cents
                price_yearly=997000,  # $9,970 (2 months free)
                features=[
                    "2,000 AI calls/month",
                    "50 document uploads",
                    "5 users",
                    "Priority support",
                    "Advanced analytics",
                    "CRM integration",
                ],
                max_calls_per_month=2000,
                max_documents=50,
                max_users=5,
                is_active=True,
                is_popular=True,
                market="us",
                stripe_price_id=None,
            ),
            SubscriptionPlan(
                name="Enterprise",
                slug="enterprise",
                description="For established firms with high volume",
                currency="USD",
                price_monthly=149700,  # $1,497 in cents
                price_yearly=1497000,  # $14,970 (2 months free)
                features=[
                    "Unlimited AI calls",
                    "Unlimited documents",
                    "Unlimited users",
                    "24/7 phone support",
                    "Custom integrations",
                    "Dedicated account manager",
                ],
                max_calls_per_month=None,
                max_documents=None,
                max_users=999,
                is_active=True,
                is_popular=False,
                market="us",
                stripe_price_id=None,
            ),
        ]

        # India Market Plans
        in_plans = [
            SubscriptionPlan(
                name="Starter",
                slug="starter-in",
                description="Perfect for solo advocates getting started",
                currency="INR",
                price_monthly=299900,  # ₹2,999 in paise
                price_yearly=2999000,  # ₹29,990 (2 months free)
                features=[
                    "500 AI calls/month",
                    "10 document uploads",
                    "1 user",
                    "Email support",
                    "Basic analytics",
                ],
                max_calls_per_month=500,
                max_documents=10,
                max_users=1,
                is_active=True,
                is_popular=False,
                market="in",
                razorpay_plan_id=None,
            ),
            SubscriptionPlan(
                name="Professional",
                slug="professional-in",
                description="For small firms with growing needs",
                currency="INR",
                price_monthly=799900,  # ₹7,999 in paise
                price_yearly=7999000,  # ₹79,990 (2 months free)
                features=[
                    "2,000 AI calls/month",
                    "50 document uploads",
                    "5 users",
                    "Priority support",
                    "Advanced analytics",
                    "CRM integration",
                ],
                max_calls_per_month=2000,
                max_documents=50,
                max_users=5,
                is_active=True,
                is_popular=True,
                market="in",
                razorpay_plan_id=None,
            ),
            SubscriptionPlan(
                name="Enterprise",
                slug="enterprise-in",
                description="For established firms with high volume",
                currency="INR",
                price_monthly=1499900,  # ₹14,999 in paise
                price_yearly=14999000,  # ₹149,990 (2 months free)
                features=[
                    "Unlimited AI calls",
                    "Unlimited documents",
                    "Unlimited users",
                    "24/7 phone support",
                    "Custom integrations",
                    "Dedicated account manager",
                ],
                max_calls_per_month=None,
                max_documents=None,
                max_users=999,
                is_active=True,
                is_popular=False,
                market="in",
                razorpay_plan_id=None,
            ),
        ]

        for plan in us_plans + in_plans:
            db.add(plan)

        await db.commit()
        print(f"✅ Created {len(us_plans + in_plans)} subscription plans")


if __name__ == "__main__":
    asyncio.run(seed_plans())
