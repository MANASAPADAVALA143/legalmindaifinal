import axios, { AxiosError, InternalAxiosRequestConfig } from 'axios';

type RetryableConfig = InternalAxiosRequestConfig & { _retry?: boolean };

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL ?? 'http://localhost:8000',
  withCredentials: true,
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('attorneyai_token');
  if (token) {
    config.headers = config.headers ?? {};
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

let isRefreshing = false;
let queue: Array<() => void> = [];

api.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const original = (error.config ?? {}) as RetryableConfig;
    if (error.response?.status === 401 && !original._retry) {
      original._retry = true;
      if (!isRefreshing) {
        isRefreshing = true;
        const refresh = localStorage.getItem('attorneyai_refresh');
        try {
          if (refresh) {
            const { data } = await axios.post(
              `${api.defaults.baseURL}/api/auth/refresh`,
              { refresh_token: refresh },
              { withCredentials: true }
            );
            localStorage.setItem('attorneyai_token', data.access_token);
            localStorage.setItem('attorneyai_refresh', data.refresh_token);
          } else {
            localStorage.removeItem('attorneyai_token');
            localStorage.removeItem('attorneyai_refresh');
          }
        } finally {
          isRefreshing = false;
          queue.forEach((cb) => cb());
          queue = [];
        }
      }

      return new Promise((resolve, reject) => {
        queue.push(() => {
          api(original).then(resolve).catch(reject);
        });
      });
    }
    return Promise.reject(error);
  }
);

export default api;

