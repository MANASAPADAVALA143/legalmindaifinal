# Subscription & Billing System Setup Guide

## 🎯 Overview

This system implements a **dual-market subscription model**:
- **US Market**: Stripe integration ($497-$1,497/month)
- **India Market**: Razorpay integration (₹2,999-₹14,999/month)

## 📋 What Was Built

### Backend (FastAPI)

1. **Database Models** (`backend/app/models/domain.py`):
   - `SubscriptionPlan` - Plan definitions with pricing
   - `Subscription` - Active subscriptions per law firm
   - `Invoice` - Payment history

2. **API Endpoints** (`backend/app/api/routes/subscriptions.py`):
   - `GET /api/subscriptions/plans` - List all plans (filter by market)
   - `GET /api/subscriptions/current` - Get current subscription
   - `POST /api/subscriptions/checkout` - Create checkout session
   - `PATCH /api/subscriptions/current` - Update/cancel subscription
   - `GET /api/subscriptions/invoices` - List invoices

3. **Payment Services**:
   - `StripeService` (`backend/app/services/stripe_service.py`) - US payments
   - `RazorpayService` (`backend/app/services/razorpay_service.py`) - India payments

4. **Webhook Handlers** (`backend/app/api/routes/payments.py`):
   - `POST /api/payments/webhooks/stripe` - Stripe webhook
   - `POST /api/payments/webhooks/razorpay` - Razorpay webhook

### Frontend (React)

1. **Pricing Page** (`src/pages/Pricing.tsx`):
   - Market toggle (US/India)
   - Billing cycle toggle (Monthly/Yearly)
   - Plan cards with features
   - Checkout integration

2. **Billing Dashboard** (`src/components/BillingSection.tsx`):
   - Current plan display
   - Cancel/resume subscription
   - Invoice history
   - Payment method management

3. **API Service** (`src/services/subscriptionApi.ts`):
   - Typed API functions for subscriptions

## 🚀 Setup Instructions

### 1. Install Dependencies

```bash
cd backend
pip install stripe razorpay
```

### 2. Environment Variables

Add to `backend/.env`:

```env
# Stripe (US Market)
STRIPE_SECRET_KEY=sk_test_...
STRIPE_PUBLISHABLE_KEY=pk_test_...
STRIPE_WEBHOOK_SECRET=whsec_...

# Razorpay (India Market)
RAZORPAY_KEY_ID=rzp_test_...
RAZORPAY_KEY_SECRET=...
RAZORPAY_WEBHOOK_SECRET=...

# Frontend URLs
FRONTEND_URL=http://localhost:5173
FRONTEND_SUCCESS_URL=http://localhost:5173/dashboard/billing?success=true
FRONTEND_CANCEL_URL=http://localhost:5173/dashboard/billing?canceled=true
```

### 3. Database Migration

```bash
cd backend
alembic revision --autogenerate -m "Add subscription models"
alembic upgrade head
```

### 4. Seed Subscription Plans

```bash
cd backend
python scripts/seed_subscription_plans.py
```

### 5. Configure Stripe Products & Prices

1. Go to [Stripe Dashboard](https://dashboard.stripe.com)
2. Create 3 Products:
   - **Starter** ($497/month, $4,970/year)
   - **Professional** ($997/month, $9,970/year)
   - **Enterprise** ($1,497/month, $14,970/year)
3. Copy the Price IDs (e.g., `price_1234567890`)
4. Update plans in database:

```python
# In database or via script
UPDATE subscription_plans SET stripe_price_id = 'price_...' WHERE slug = 'starter';
UPDATE subscription_plans SET stripe_price_id = 'price_...' WHERE slug = 'professional';
UPDATE subscription_plans SET stripe_price_id = 'price_...' WHERE slug = 'enterprise';
```

### 6. Configure Razorpay Plans

1. Go to [Razorpay Dashboard](https://dashboard.razorpay.com)
2. Create 3 Plans:
   - **Starter** (₹2,999/month, ₹29,990/year)
   - **Professional** (₹7,999/month, ₹79,990/year)
   - **Enterprise** (₹14,999/month, ₹149,990/year)
3. Copy the Plan IDs (e.g., `plan_ABC123`)
4. Update plans in database:

```python
UPDATE subscription_plans SET razorpay_plan_id = 'plan_...' WHERE slug = 'starter-in';
UPDATE subscription_plans SET razorpay_plan_id = 'plan_...' WHERE slug = 'professional-in';
UPDATE subscription_plans SET razorpay_plan_id = 'plan_...' WHERE slug = 'enterprise-in';
```

### 7. Configure Webhooks

#### Stripe Webhook:
1. Go to Stripe Dashboard → Webhooks
2. Add endpoint: `https://your-domain.com/api/payments/webhooks/stripe`
3. Select events:
   - `checkout.session.completed`
   - `invoice.payment_succeeded`
   - `customer.subscription.updated`
   - `customer.subscription.deleted`
4. Copy webhook secret → Add to `STRIPE_WEBHOOK_SECRET`

#### Razorpay Webhook:
1. Go to Razorpay Dashboard → Settings → Webhooks
2. Add URL: `https://your-domain.com/api/payments/webhooks/razorpay`
3. Select events:
   - `subscription.activated`
   - `payment.captured`
   - `subscription.cancelled`
4. Copy webhook secret → Add to `RAZORPAY_WEBHOOK_SECRET`

## 📊 Pricing Plans

### US Market (Stripe)
- **Starter**: $497/month ($4,970/year)
- **Professional**: $997/month ($9,970/year) ⭐ Most Popular
- **Enterprise**: $1,497/month ($14,970/year)

### India Market (Razorpay)
- **Starter**: ₹2,999/month (₹29,990/year)
- **Professional**: ₹7,999/month (₹79,990/year) ⭐ Most Popular
- **Enterprise**: ₹14,999/month (₹149,990/year)

## 🧪 Testing

### Test Stripe (US):
1. Use test card: `4242 4242 4242 4242`
2. Any future expiry date
3. Any CVC
4. Use Stripe test webhook events

### Test Razorpay (India):
1. Use test cards from Razorpay docs
2. Or use Razorpay test mode
3. Use Razorpay test webhook events

## 📝 API Usage Examples

### Get Plans:
```bash
GET /api/subscriptions/plans?market=us
```

### Create Checkout:
```bash
POST /api/subscriptions/checkout
{
  "plan_id": 1,
  "billing_cycle": "monthly",
  "market": "us"
}
```

### Cancel Subscription:
```bash
PATCH /api/subscriptions/current
{
  "cancel_at_period_end": true
}
```

## 🎨 Frontend Routes

- `/pricing` - Pricing page (public)
- `/dashboard` → Billing tab - Subscription management (protected)

## 🔒 Security Notes

- Webhook signatures are verified for both Stripe and Razorpay
- All prices stored in cents/paise (smallest currency unit)
- Subscription status tracked in database
- Cancellation handled gracefully (cancel_at_period_end)

## 📈 Revenue Potential

Based on your targets:
- **20 US clients** × $700 avg = **$14,000/month**
- **20 India clients** × ₹8,000 avg = **₹1.6L/month**
- **Total: ₹13.3L/month** 🚀

## 🐛 Troubleshooting

**Issue**: Checkout fails
- Check Stripe/Razorpay API keys are correct
- Verify price/plan IDs are set in database
- Check webhook URLs are accessible

**Issue**: Webhooks not working
- Verify webhook secret matches
- Check webhook URL is publicly accessible
- Review webhook logs in Stripe/Razorpay dashboards

**Issue**: Subscription not created after payment
- Check webhook handler logs
- Verify database connection
- Ensure webhook events are configured correctly

## 📚 Next Steps

1. ✅ Set up Stripe products and prices
2. ✅ Set up Razorpay plans
3. ✅ Configure webhooks
4. ✅ Test checkout flow
5. ✅ Test subscription cancellation
6. ✅ Add email notifications for subscription events
7. ✅ Add usage tracking (calls, documents)
8. ✅ Implement plan upgrade/downgrade logic
