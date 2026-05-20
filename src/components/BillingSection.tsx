import { useState, useEffect, useCallback } from 'react';
import axios from 'axios';
import { CreditCard, Download, Calendar, Check } from 'lucide-react';
import {
  getCurrentSubscription,
  getInvoices,
  updateSubscription,
  type Subscription,
  type Invoice,
} from '../services/subscriptionApi';
import { useNavigate } from 'react-router-dom';

export const BillingSection = () => {
  const [subscription, setSubscription] = useState<Subscription | null>(null);
  const [invoices, setInvoices] = useState<Invoice[]>([]);
  const [loading, setLoading] = useState(true);
  const [cancelling, setCancelling] = useState(false);
  const navigate = useNavigate();

  const loadData = useCallback(async () => {
    try {
      const [sub, invs] = await Promise.all([getCurrentSubscription(), getInvoices()]);
      setSubscription(sub);
      setInvoices(invs);
    } catch (error: unknown) {
      if (axios.isAxiosError(error) && error.response?.status === 404) {
        navigate('/pricing');
      }
    } finally {
      setLoading(false);
    }
  }, [navigate]);

  useEffect(() => {
    void loadData();
  }, [loadData]);

  const handleCancel = async () => {
    if (!subscription || !confirm('Are you sure you want to cancel your subscription?')) return;

    setCancelling(true);
    try {
      await updateSubscription({ cancel_at_period_end: true });
      await loadData();
    } catch {
      alert('Failed to cancel subscription. Please try again.');
    } finally {
      setCancelling(false);
    }
  };

  const handleResume = async () => {
    if (!subscription) return;

    setCancelling(true);
    try {
      await updateSubscription({ cancel_at_period_end: false });
      await loadData();
    } catch {
      alert('Failed to resume subscription. Please try again.');
    } finally {
      setCancelling(false);
    }
  };

  const formatPrice = (amount: number, currency: string) => {
    const value = currency === 'USD' ? amount / 100 : amount / 100;
    const symbol = currency === 'USD' ? '$' : '₹';
    return `${symbol}${value.toLocaleString()}`;
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
    });
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-amber-400"></div>
      </div>
    );
  }

  if (!subscription) {
    return (
      <div className="text-center py-12">
        <p className="text-slate-600 mb-4">No active subscription</p>
        <button
          onClick={() => navigate('/pricing')}
          className="px-6 py-2 bg-amber-400 text-slate-900 rounded-lg font-semibold hover:bg-amber-300"
        >
          Choose a Plan
        </button>
      </div>
    );
  }

  const plan = subscription.plan;
  const isCancelled = subscription.cancel_at_period_end;

  return (
    <div className="space-y-6">
      {/* Current Plan Card */}
      <div className="bg-white rounded-xl shadow-md p-6 border border-slate-200">
        <div className="flex items-start justify-between mb-4">
          <div>
            <h3 className="text-2xl font-bold text-slate-900 mb-2">{plan.name} Plan</h3>
            <p className="text-slate-600">{plan.description || 'Your current subscription plan'}</p>
          </div>
          <div className="text-right">
            <div className="text-3xl font-bold text-slate-900">
              {formatPrice(plan.price_monthly, plan.currency)}
            </div>
            <div className="text-sm text-slate-600">per month</div>
          </div>
        </div>

        <div className="flex items-center gap-2 mb-4">
          <div
            className={`px-3 py-1 rounded-full text-sm font-medium ${
              subscription.status === 'active'
                ? 'bg-green-100 text-green-700'
                : 'bg-yellow-100 text-yellow-700'
            }`}
          >
            {subscription.status.charAt(0).toUpperCase() + subscription.status.slice(1)}
          </div>
          {isCancelled && (
            <span className="text-sm text-slate-600">
              Cancels on {formatDate(subscription.current_period_end)}
            </span>
          )}
        </div>

        <div className="flex gap-3">
          <button
            onClick={() => navigate('/pricing')}
            className="px-4 py-2 bg-slate-900 text-white rounded-lg font-medium hover:bg-slate-800"
          >
            Change Plan
          </button>
          {isCancelled ? (
            <button
              onClick={handleResume}
              disabled={cancelling}
              className="px-4 py-2 bg-green-600 text-white rounded-lg font-medium hover:bg-green-700 disabled:opacity-50"
            >
              Resume Subscription
            </button>
          ) : (
            <button
              onClick={handleCancel}
              disabled={cancelling}
              className="px-4 py-2 border border-red-300 text-red-600 rounded-lg font-medium hover:bg-red-50 disabled:opacity-50"
            >
              Cancel Subscription
            </button>
          )}
        </div>
      </div>

      {/* Plan Features */}
      <div className="bg-white rounded-xl shadow-md p-6 border border-slate-200">
        <h4 className="font-semibold text-slate-900 mb-4">Plan Features</h4>
        <div className="grid md:grid-cols-2 gap-3">
          {plan.features?.map((feature, idx) => (
            <div key={idx} className="flex items-center gap-2">
              <Check className="w-5 h-5 text-green-500 flex-shrink-0" />
              <span className="text-slate-700">{feature}</span>
            </div>
          ))}
        </div>
      </div>

      {/* Billing Period */}
      <div className="bg-white rounded-xl shadow-md p-6 border border-slate-200">
        <h4 className="font-semibold text-slate-900 mb-4 flex items-center gap-2">
          <Calendar className="w-5 h-5" />
          Billing Period
        </h4>
        <div className="grid md:grid-cols-2 gap-4">
          <div>
            <div className="text-sm text-slate-600 mb-1">Current Period Start</div>
            <div className="font-medium text-slate-900">{formatDate(subscription.current_period_start)}</div>
          </div>
          <div>
            <div className="text-sm text-slate-600 mb-1">Current Period End</div>
            <div className="font-medium text-slate-900">{formatDate(subscription.current_period_end)}</div>
          </div>
        </div>
      </div>

      {/* Payment Method */}
      <div className="bg-white rounded-xl shadow-md p-6 border border-slate-200">
        <h4 className="font-semibold text-slate-900 mb-4 flex items-center gap-2">
          <CreditCard className="w-5 h-5" />
          Payment Method
        </h4>
        <div className="flex items-center justify-between">
          <div>
            <div className="font-medium text-slate-900 capitalize">
              {subscription.payment_provider === 'stripe' ? 'Stripe' : 'Razorpay'}
            </div>
            <div className="text-sm text-slate-600">Card ending in ••••</div>
          </div>
          <button className="text-amber-600 hover:text-amber-700 font-medium text-sm">
            Update
          </button>
        </div>
      </div>

      {/* Invoices */}
      <div className="bg-white rounded-xl shadow-md p-6 border border-slate-200">
        <h4 className="font-semibold text-slate-900 mb-4">Recent Invoices</h4>
        {invoices.length === 0 ? (
          <p className="text-slate-600">No invoices yet</p>
        ) : (
          <div className="space-y-3">
            {invoices.map((invoice) => (
              <div
                key={invoice.id}
                className="flex items-center justify-between p-4 bg-slate-50 rounded-lg"
              >
                <div>
                  <div className="font-medium text-slate-900">{invoice.invoice_number}</div>
                  <div className="text-sm text-slate-600">
                    {formatDate(invoice.created_at)} • {formatPrice(invoice.amount, invoice.currency)}
                  </div>
                </div>
                <div className="flex items-center gap-3">
                  <span
                    className={`px-3 py-1 rounded-full text-sm font-medium ${
                      invoice.status === 'paid'
                        ? 'bg-green-100 text-green-700'
                        : invoice.status === 'pending'
                        ? 'bg-yellow-100 text-yellow-700'
                        : 'bg-red-100 text-red-700'
                    }`}
                  >
                    {invoice.status.charAt(0).toUpperCase() + invoice.status.slice(1)}
                  </span>
                  {invoice.invoice_url && (
                    <a
                      href={invoice.invoice_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="p-2 text-slate-600 hover:text-slate-900"
                    >
                      <Download className="w-5 h-5" />
                    </a>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
