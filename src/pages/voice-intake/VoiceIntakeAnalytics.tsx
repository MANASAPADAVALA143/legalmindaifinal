import { useCallback, useEffect, useMemo, useState } from 'react';
import { eachDayOfInterval, subDays, format, startOfDay } from 'date-fns';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { useAuth } from '../../context/AuthContext';
import { supabase, isSupabaseConfigured } from '../../lib/supabaseClient';
import type { VoiceLeadRow } from '../../types/voiceIntake';

const COLORS = ['#0ea5e9', '#a855f7', '#ef4444', '#f59e0b', '#64748b', '#22c55e'];

export default function VoiceIntakeAnalytics() {
  const { user } = useAuth();
  const firmId = user ? String(user.firm_id) : '';
  const [leads, setLeads] = useState<VoiceLeadRow[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchLeads = useCallback(async () => {
    if (!supabase || !firmId) return;
    const since = subDays(new Date(), 14).toISOString();
    const { data, error: e } = await supabase
      .from('leads')
      .select('*')
      .eq('firm_id', firmId)
      .gte('created_at', since);
    if (e) {
      setError(e.message);
      setLeads([]);
      return;
    }
    setLeads((data as VoiceLeadRow[]) ?? []);
  }, [firmId]);

  useEffect(() => {
    if (!isSupabaseConfigured() || !firmId) {
      setLoading(false);
      return;
    }
    setLoading(true);
    void fetchLeads().finally(() => setLoading(false));
  }, [fetchLeads, firmId]);

  const days = useMemo(
    () => eachDayOfInterval({ start: startOfDay(subDays(new Date(), 13)), end: startOfDay(new Date()) }),
    []
  );

  const callsPerDay = useMemo(() => {
    return days.map((d) => {
      const key = format(d, 'yyyy-MM-dd');
      const count = leads.filter((l) => l.created_at && format(new Date(l.created_at), 'yyyy-MM-dd') === key).length;
      return { date: format(d, 'MMM d'), calls: count };
    });
  }, [days, leads]);

  const qualRatePerDay = useMemo(() => {
    return days.map((d) => {
      const key = format(d, 'yyyy-MM-dd');
      const dayLeads = leads.filter((l) => l.created_at && format(new Date(l.created_at), 'yyyy-MM-dd') === key);
      const total = dayLeads.length;
      const qualified = dayLeads.filter((l) => (l.qualification_score ?? 0) >= 40).length;
      const rate = total ? Math.round((qualified / total) * 100) : 0;
      return { date: format(d, 'MMM d'), rate };
    });
  }, [days, leads]);

  const practiceBreakdown = useMemo(() => {
    const m = new Map<string, number>();
    for (const l of leads) {
      const k = (l.practice_area || 'Unknown').trim() || 'Unknown';
      m.set(k, (m.get(k) ?? 0) + 1);
    }
    return Array.from(m.entries()).map(([name, value]) => ({ name, value }));
  }, [leads]);

  const statusBreakdown = useMemo(() => {
    const m = new Map<string, number>();
    for (const l of leads) {
      const k = (l.lead_status || 'unknown').toString().toUpperCase();
      m.set(k, (m.get(k) ?? 0) + 1);
    }
    return Array.from(m.entries()).map(([name, count]) => ({ name, count }));
  }, [leads]);

  const monthTotals = useMemo(() => {
    const start = startOfDay(subDays(new Date(), 30));
    const monthLeads = leads.filter((l) => l.created_at && new Date(l.created_at) >= start);
    const total = monthLeads.length;
    const afterHours = monthLeads.filter((l) => l.is_after_hours).length;
    const qualified = monthLeads.filter((l) => (l.qualification_score ?? 0) >= 40).length;
    return { total, afterHours, qualified };
  }, [leads]);

  if (!isSupabaseConfigured()) {
    return (
      <div className="p-8">
        <p className="text-slate-600">Configure Supabase env vars to see analytics.</p>
      </div>
    );
  }

  return (
    <div className="p-4 md:p-8 space-y-8 max-w-6xl mx-auto">
      <h1 className="text-2xl font-bold text-slate-900">Voice intake analytics</h1>
      {error && <div className="text-sm text-red-600">{error}</div>}
      {loading ? (
        <div className="h-40 bg-slate-100 rounded-xl animate-pulse" />
      ) : (
        <>
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm h-80">
              <h2 className="text-sm font-semibold text-slate-700 mb-2">Calls per day (14d)</h2>
              <ResponsiveContainer width="100%" height="90%">
                <BarChart data={callsPerDay}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="date" tick={{ fontSize: 10 }} />
                  <YAxis allowDecimals={false} />
                  <Tooltip />
                  <Bar dataKey="calls" fill="#0ea5e9" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm h-80">
              <h2 className="text-sm font-semibold text-slate-700 mb-2">Qualification rate % (14d)</h2>
              <ResponsiveContainer width="100%" height="90%">
                <LineChart data={qualRatePerDay}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="date" tick={{ fontSize: 10 }} />
                  <YAxis domain={[0, 100]} />
                  <Tooltip />
                  <Line type="monotone" dataKey="rate" stroke="#f59e0b" strokeWidth={2} dot={false} />
                </LineChart>
              </ResponsiveContainer>
            </div>
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm h-80">
              <h2 className="text-sm font-semibold text-slate-700 mb-2">Practice area</h2>
              <ResponsiveContainer width="100%" height="90%">
                <PieChart>
                  <Pie
                    data={practiceBreakdown}
                    dataKey="value"
                    nameKey="name"
                    cx="50%"
                    cy="50%"
                    innerRadius={50}
                    outerRadius={80}
                    paddingAngle={2}
                  >
                    {practiceBreakdown.map((_, i) => (
                      <Cell key={i} fill={COLORS[i % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip />
                  <Legend />
                </PieChart>
              </ResponsiveContainer>
            </div>
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm h-80">
              <h2 className="text-sm font-semibold text-slate-700 mb-2">Lead status (14d)</h2>
              <ResponsiveContainer width="100%" height="90%">
                <BarChart data={statusBreakdown} layout="vertical">
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis type="number" allowDecimals={false} />
                  <YAxis dataKey="name" type="category" width={100} tick={{ fontSize: 10 }} />
                  <Tooltip />
                  <Bar dataKey="count" fill="#6366f1" radius={[0, 4, 4, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="rounded-xl border border-amber-200 bg-amber-50 p-6 text-slate-900 space-y-3">
            <h2 className="font-semibold text-lg">ROI snapshot (last 30 days)</h2>
            <p className="text-sm">
              This month: <strong>{monthTotals.afterHours}</strong> calls captured outside business hours. At an
              assumed average case value of <strong>$25,000</strong>, indicative pipeline from after-hours volume
              alone: <strong>${(monthTotals.afterHours * 25000).toLocaleString()}</strong>.
            </p>
            <p className="text-sm">
              Intake screening equivalent: <strong>{monthTotals.total}</strong> calls × $35/call ≈{' '}
              <strong>${(monthTotals.total * 35).toLocaleString()}</strong> in coordinator time replaced (illustrative).
            </p>
            <p className="text-xs text-slate-600">
              Qualified leads (score ≥ 40) in window: {monthTotals.qualified}. Figures are estimates for internal
              planning only.
            </p>
          </div>
        </>
      )}
    </div>
  );
}
