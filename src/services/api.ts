import axios, { AxiosError } from 'axios';
import type {
  AnalyticsStats,
  ApiErrorShape,
  BookDemoRequest,
  BookDemoResponse,
  DemoQueryResponse,
} from '../types/api';

// Export API base URL for use in other services
export const API_BASE_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 15000,
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.request.use((config) => {
  // Attach auth token here in future if needed
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error: AxiosError) => {
    const apiError: ApiErrorShape = {
      status: error.response?.status ?? 0,
      message:
        (error.response?.data as { detail?: string })?.detail ??
        error.message ??
        'Unexpected error',
      details: error.response?.data,
    };
    console.error('API error', apiError);
    return Promise.reject(apiError);
  }
);

export async function demoQuery(
  query: string,
  jurisdiction: 'us' | 'in' = 'us'
): Promise<DemoQueryResponse> {
  const start = performance.now();
  const res = await api.post<DemoQueryResponse>('/api/demo/query', { query, jurisdiction });
  const end = performance.now();

  const payload = res.data ?? {};
  const responseTimeMs = payload.responseTimeMs ?? end - start;

  return {
    ...payload,
    query: payload.query ?? query,
    responseTimeMs,
  };
}

export async function getStats(): Promise<AnalyticsStats> {
  const res = await api.get<AnalyticsStats>('/api/analytics/stats');
  return res.data;
}

export async function bookDemo(payload: BookDemoRequest): Promise<BookDemoResponse> {
  // Placeholder: in the future you can wire this to a dedicated backend endpoint
  // or n8n workflow; for now we just resolve locally.
  // This keeps the function typed and ready for real integration.
  console.info('bookDemo called (stub)', payload);
  return {
    success: true,
    message: 'Thanks for your interest! We will contact you shortly to schedule a demo.',
  };
}

