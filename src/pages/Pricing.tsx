import { useState } from 'react';
import { Check, Globe, DollarSign } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { createCheckoutSession } from '../services/subscriptionApi';

interface Plan {
  id: number;
  name: string;
  slug: string;
  description: string;
  price_monthly: number;
  price_yearly: number | null;
  currency: string;
  features: string[];
  max_calls_per_month: number | null;
  max_documents: number | null;
  max_users: number;
  is_popular: boolean;
  market: string;
}

const Pricing = () => {
  const [market, setMarket] = useState<'us' | 'in'>('us');
  const [billingCycle, setBillingCycle] = useState<'monthly' | 'yearly'>('monthly');
  const [loading, setLoading] = useState<string | null>(null);
  const { user } = useAuth();
  const navigate = useNavigate();

  // Mock plans - Replace with API call
  const usPlans: Plan[] = [
    {
      id: 1,
      name: 'Starter',
      slug: 'starter',
      description: 'Perfect for solo attorneys getting started',
      price_monthly: 49700, // $497 in cents
      price_yearly: 497000, // $4,970 (2 months free)
      currency: 'USD',
      features: [
        '500 AI calls/month',
        '10 document uploads',
        '1 user',
        'Email support',
        'Basic analytics',
      ],
      max_calls_per_month: 500,
      max_documents: 10,
      max_users: 1,
      is_popular: false,
      market: 'us',
    },
    {
      id: 2,
      name: 'Professional',
      slug: 'professional',
      description: 'For small firms with growing needs',
      price_monthly: 99700, // $997 in cents
      price_yearly: 997000, // $9,970 (2 months free)
      currency: 'USD',
      features: [
        '2,000 AI calls/month',
        '50 document uploads',
        '5 users',
        'Priority support',
        'Advanced analytics',
        'CRM integration',
      ],
      max_calls_per_month: 2000,
      max_documents: 50,
      max_users: 5,
      is_popular: true,
      market: 'us',
    },
    {
      id: 3,
      name: 'Enterprise',
      slug: 'enterprise',
      description: 'For established firms with high volume',
      price_monthly: 149700, // $1,497 in cents
      price_yearly: 1497000, // $14,970 (2 months free)
      currency: 'USD',
      features: [
        'Unlimited AI calls',
        'Unlimited documents',
        'Unlimited users',
        '24/7 phone support',
        'Custom integrations',
        'Dedicated account manager',
      ],
      max_calls_per_month: null,
      max_documents: null,
      max_users: 999,
      is_popular: false,
      market: 'us',
    },
  ];

  const inPlans: Plan[] = [
    {
      id: 4,
      name: 'Starter',
      slug: 'starter-in',
      description: 'Perfect for solo advocates getting started',
      price_monthly: 299900, // ₹2,999 in paise
      price_yearly: 2999000, // ₹29,990 (2 months free)
      currency: 'INR',
      features: [
        '500 AI calls/month',
        '10 document uploads',
        '1 user',
        'Email support',
        'Basic analytics',
      ],
      max_calls_per_month: 500,
      max_documents: 10,
      max_users: 1,
      is_popular: false,
      market: 'in',
    },
    {
      id: 5,
      name: 'Professional',
      slug: 'professional-in',
      description: 'For small firms with growing needs',
      price_monthly: 799900, // ₹7,999 in paise
      price_yearly: 7999000, // ₹79,990 (2 months free)
      currency: 'INR',
      features: [
        '2,000 AI calls/month',
        '50 document uploads',
        '5 users',
        'Priority support',
        'Advanced analytics',
        'CRM integration',
      ],
      max_calls_per_month: 2000,
      max_documents: 50,
      max_users: 5,
      is_popular: true,
      market: 'in',
    },
    {
      id: 6,
      name: 'Enterprise',
      slug: 'enterprise-in',
      description: 'For established firms with high volume',
      price_monthly: 1499900, // ₹14,999 in paise
      price_yearly: 14999000, // ₹149,990 (2 months free)
      currency: 'INR',
      features: [
        'Unlimited AI calls',
        'Unlimited documents',
        'Unlimited users',
        '24/7 phone support',
        'Custom integrations',
        'Dedicated account manager',
      ],
      max_calls_per_month: null,
      max_documents: null,
      max_users: 999,
      is_popular: false,
      market: 'in',
    },
  ];

  const plans = market === 'us' ? usPlans : inPlans;

  const formatPrice = (price: number, currency: string) => {
    const amount = currency === 'USD' ? price / 100 : price / 100;
    const symbol = currency === 'USD' ? '$' : '₹';
    return `${symbol}${amount.toLocaleString()}`;
  };

  const handleSubscribe = async (planId: number) => {
    if (!user) {
      navigate('/login?redirect=/pricing');
      return;
    }

    setLoading(planId.toString());
    try {
      const { checkout_url } = await createCheckoutSession({
        plan_id: planId,
        billing_cycle: billingCycle,
        market,
      });
      window.location.href = checkout_url;
    } catch (error) {
      console.error('Failed to create checkout session:', error);
      alert('Failed to start checkout. Please try again.');
    } finally {
      setLoading(null);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-50 to-white py-20">
      <div className="container mx-auto px-4">
        {/* Header */}
        <div className="text-center mb-16">
          <h1 className="text-5xl font-bold text-slate-900 mb-4">
            Simple, Transparent Pricing
          </h1>
          <p className="text-xl text-slate-600 max-w-2xl mx-auto">
            Choose the perfect plan for your practice. All plans include a 14-day free trial.
          </p>
        </div>

        {/* Market Toggle */}
        <div className="flex justify-center mb-8">
          <div className="inline-flex items-center gap-2 bg-white p-1 rounded-lg shadow-md border border-slate-200">
            <button
              onClick={() => setMarket('us')}
              className={`px-6 py-2 rounded-md font-medium transition-all ${
                market === 'us'
                  ? 'bg-amber-400 text-slate-900 shadow-sm'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              <DollarSign className="w-4 h-4 inline mr-2" />
              US Market
            </button>
            <button
              onClick={() => setMarket('in')}
              className={`px-6 py-2 rounded-md font-medium transition-all ${
                market === 'in'
                  ? 'bg-amber-400 text-slate-900 shadow-sm'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              <Globe className="w-4 h-4 inline mr-2" />
              India Market
            </button>
          </div>
        </div>

        {/* Billing Cycle Toggle */}
        <div className="flex justify-center mb-12">
          <div className="inline-flex items-center gap-2 bg-white p-1 rounded-lg shadow-md border border-slate-200">
            <button
              onClick={() => setBillingCycle('monthly')}
              className={`px-6 py-2 rounded-md font-medium transition-all ${
                billingCycle === 'monthly'
                  ? 'bg-slate-900 text-white'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              Monthly
            </button>
            <button
              onClick={() => setBillingCycle('yearly')}
              className={`px-6 py-2 rounded-md font-medium transition-all ${
                billingCycle === 'yearly'
                  ? 'bg-slate-900 text-white'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              Yearly
              <span className="ml-2 text-xs bg-green-100 text-green-700 px-2 py-0.5 rounded">
                Save 17%
              </span>
            </button>
          </div>
        </div>

        {/* Plans Grid */}
        <div className="grid md:grid-cols-3 gap-8 max-w-6xl mx-auto">
          {plans.map((plan) => {
            const price = billingCycle === 'yearly' && plan.price_yearly
              ? plan.price_yearly
              : plan.price_monthly;
            const monthlyEquivalent = billingCycle === 'yearly' && plan.price_yearly
              ? Math.round(plan.price_yearly / 12)
              : plan.price_monthly;

            return (
              <div
                key={plan.id}
                className={`relative bg-white rounded-2xl shadow-lg border-2 p-8 transition-all hover:shadow-xl ${
                  plan.is_popular
                    ? 'border-amber-400 scale-105'
                    : 'border-slate-200'
                }`}
              >
                {plan.is_popular && (
                  <div className="absolute -top-4 left-1/2 transform -translate-x-1/2">
                    <span className="bg-amber-400 text-slate-900 px-4 py-1 rounded-full text-sm font-semibold">
                      Most Popular
                    </span>
                  </div>
                )}

                <div className="text-center mb-8">
                  <h3 className="text-2xl font-bold text-slate-900 mb-2">{plan.name}</h3>
                  <p className="text-slate-600 text-sm mb-4">{plan.description}</p>
                  <div className="mb-2">
                    <span className="text-5xl font-bold text-slate-900">
                      {formatPrice(monthlyEquivalent, plan.currency)}
                    </span>
                    <span className="text-slate-600 ml-2">/month</span>
                  </div>
                  {billingCycle === 'yearly' && (
                    <p className="text-sm text-slate-500">
                      Billed {formatPrice(price, plan.currency)} annually
                    </p>
                  )}
                </div>

                <ul className="space-y-4 mb-8">
                  {plan.features.map((feature, idx) => (
                    <li key={idx} className="flex items-start gap-3">
                      <Check className="w-5 h-5 text-amber-400 flex-shrink-0 mt-0.5" />
                      <span className="text-slate-700">{feature}</span>
                    </li>
                  ))}
                </ul>

                <button
                  onClick={() => handleSubscribe(plan.id)}
                  disabled={loading === plan.id.toString()}
                  className={`w-full py-3 rounded-lg font-semibold transition-all ${
                    plan.is_popular
                      ? 'bg-amber-400 text-slate-900 hover:bg-amber-300'
                      : 'bg-slate-900 text-white hover:bg-slate-800'
                  } disabled:opacity-50 disabled:cursor-not-allowed`}
                >
                  {loading === plan.id.toString() ? 'Processing...' : 'Start Free Trial'}
                </button>
              </div>
            );
          })}
        </div>

        {/* FAQ */}
        <div className="mt-20 max-w-3xl mx-auto">
          <h2 className="text-3xl font-bold text-slate-900 mb-8 text-center">
            Frequently Asked Questions
          </h2>
          <div className="space-y-6">
            <div>
              <h3 className="font-semibold text-slate-900 mb-2">
                Can I change plans later?
              </h3>
              <p className="text-slate-600">
                Yes! You can upgrade or downgrade your plan at any time. Changes take effect immediately,
                and we'll prorate the difference.
              </p>
            </div>
            <div>
              <h3 className="font-semibold text-slate-900 mb-2">
                What payment methods do you accept?
              </h3>
              <p className="text-slate-600">
                US customers: Credit/debit cards via Stripe. India customers: Credit/debit cards, UPI,
                net banking, and wallets via Razorpay.
              </p>
            </div>
            <div>
              <h3 className="font-semibold text-slate-900 mb-2">
                Is there a setup fee?
              </h3>
              <p className="text-slate-600">
                No setup fees. Just choose your plan and start your 14-day free trial.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Pricing;
