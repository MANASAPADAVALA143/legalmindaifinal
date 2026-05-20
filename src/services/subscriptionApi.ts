import axios from 'axios';
import { API_BASE_URL } from './api';

export interface Plan {
  id: number;
  name: string;
  slug: string;
  description: string | null;
  currency: string;
  price_monthly: number;
  price_yearly: number | null;
  features: string[] | null;
  max_calls_per_month: number | null;
  max_documents: number | null;
  max_users: number;
  is_active: boolean;
  is_popular: boolean;
  market: string;
}

export interface Subscription {
  id: number;
  law_firm_id: number;
  plan_id: number;
  status: string;
  current_period_start: string;
  current_period_end: string;
  cancel_at_period_end: boolean;
  cancelled_at: string | null;
  payment_provider: string;
  plan: Plan;
}

export interface Invoice {
  id: number;
  subscription_id: number;
  law_firm_id: number;
  invoice_number: string;
  amount: number;
  currency: string;
  status: string;
  due_date: string | null;
  paid_at: string | null;
  invoice_url: string | null;
  created_at: string;
}

export interface CreateCheckoutSessionRequest {
  plan_id: number;
  billing_cycle?: 'monthly' | 'yearly';
  market?: 'us' | 'in';
}

export interface CheckoutSessionResponse {
  checkout_url: string;
  session_id: string;
}

export const getPlans = async (market?: 'us' | 'in'): Promise<Plan[]> => {
  const params = market ? { market } : {};
  const response = await axios.get<Plan[]>(`${API_BASE_URL}/subscriptions/plans`, { params });
  return response.data;
};

export const getCurrentSubscription = async (): Promise<Subscription> => {
  const response = await axios.get<Subscription>(`${API_BASE_URL}/subscriptions/current`);
  return response.data;
};

export const createCheckoutSession = async (
  data: CreateCheckoutSessionRequest
): Promise<CheckoutSessionResponse> => {
  const response = await axios.post<CheckoutSessionResponse>(
    `${API_BASE_URL}/subscriptions/checkout`,
    data
  );
  return response.data;
};

export const updateSubscription = async (data: {
  plan_id?: number;
  cancel_at_period_end?: boolean;
}): Promise<Subscription> => {
  const response = await axios.patch<Subscription>(`${API_BASE_URL}/subscriptions/current`, data);
  return response.data;
};

export const getInvoices = async (): Promise<Invoice[]> => {
  const response = await axios.get<Invoice[]>(`${API_BASE_URL}/subscriptions/invoices`);
  return response.data;
};
