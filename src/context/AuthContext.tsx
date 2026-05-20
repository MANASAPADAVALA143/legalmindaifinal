import { createContext, useContext, useEffect, useState, ReactNode } from 'react';
import type { User } from '../types/auth';
import api from '../services/http';

interface AuthContextValue {
  user: User | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
  register: (data: { email: string; password: string; firm_name: string; practice_areas: string[] }) => Promise<void>;
  refreshToken: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export const AuthProvider = ({ children }: { children: ReactNode }) => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const existing = localStorage.getItem('attorneyai_token');
    if (!existing) {
      setLoading(false);
      return;
    }
    api
      .get('/api/auth/me', { headers: { Authorization: `Bearer ${existing}` } })
      .then((res) => {
        setUser(res.data);
      })
      .finally(() => setLoading(false));
  }, []);

  const setAuth = (nextUser: User, access: string, refresh?: string) => {
    setUser(nextUser);
    localStorage.setItem('attorneyai_token', access);
    if (refresh) {
      localStorage.setItem('attorneyai_refresh', refresh);
    }
  };

  const login = async (email: string, password: string) => {
    const { data } = await api.post('/api/auth/login', { email, password });
    setAuth(data.user, data.access_token, data.refresh_token);
  };

  const register = async (payload: { email: string; password: string; firm_name: string; practice_areas: string[] }) => {
    const { data } = await api.post('/api/auth/register', payload);
    setAuth(data.user, data.access_token, data.refresh_token);
  };

  const refreshToken = async () => {
    const refresh = localStorage.getItem('attorneyai_refresh');
    if (!refresh) throw new Error('No refresh token');
    const { data } = await api.post('/api/auth/refresh', { refresh_token: refresh });
    setAuth(data.user, data.access_token, data.refresh_token);
  };

  const logout = async () => {
    const refresh = localStorage.getItem('attorneyai_refresh');
    if (refresh) {
      await api.post('/api/auth/logout', { refresh_token: refresh }).catch(() => undefined);
    }
    localStorage.removeItem('attorneyai_refresh');
    localStorage.removeItem('attorneyai_token');
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, logout, register, refreshToken }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error('useAuth must be used within AuthProvider');
  }
  return ctx;
};

