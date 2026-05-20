import { useCallback, useEffect, useMemo, useState } from 'react';
import { formatDistanceToNow } from 'date-fns';
import { Copy, Check, ChevronDown, ChevronRight } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import { supabase, isSupabaseConfigured } from '../../lib/supabaseClient';
import type { AppointmentRow, VoiceLeadRow } from '../../types/voiceIntake';
import api from '../../services/http';

function startOfToday(): Date {
  const d = new Date();
  d.setHours(0, 0, 0, 0);
  return d;
}

function isToday(iso: string | undefined | null): boolean {
  if (!iso) return false;
  const t = new Date(iso).getTime();
  return t >= startOfToday().getTime();
}

function practiceAreaBadgeClass(area: string | null | undefined): string {
  const a = (area || '').toLowerCase();
  if (a.includes('pi') || a.includes('personal')) return 'bg-blue-100 text-blue-900 border-blue-200';
  if (a.includes('family')) return 'bg-purple-100 text-purple-900 border-purple-200';
  if (a.includes('criminal')) return 'bg-red-100 text-red-900 border-red-200';
  if (a.includes('immigration')) return 'bg-amber-100 text-amber-950 border-amber-200';
  if (a.includes('estate')) return 'bg-slate-200 text-slate-800 border-slate-300';
  if (a.includes('non') || a.includes('non-fit')) return 'bg-slate-100 text-slate-500 border-slate-200';
  return 'bg-slate-100 text-slate-700 border-slate-200';
}

function scoreBadgeClass(score: number | null | undefined): string {
  if (score == null) return 'bg-slate-100 text-slate-600';
  if (score < 40) return 'bg-red-100 text-red-900';
  if (score < 70) return 'bg-amber-100 text-amber-950';
  return 'bg-emerald-100 text-emerald-900';
}

function intakeFieldRows(
  practice: string | null | undefined,
  data: Record<string, unknown> | null | undefined
): { label: string; value: string }[] {
  const d = data || {};
  const p = (practice || '').toLowerCase();
  const pick = (keys: string[], labels: string[]) =>
    keys.map((k, i) => ({
      label: labels[i] ?? k,
      value: d[k] != null && d[k] !== '' ? String(d[k]) : '—',
    }));

  if (p.includes('pi') || p.includes('personal'))
    return pick(
      ['accident_date', 'injury_severity', 'liability', 'insurance_carrier'],
      ['Accident date', 'Injury severity', 'Liability', 'Insurance carrier']
    );
  if (p.includes('family'))
    return pick(
      ['matter_type', 'children', 'contested', 'asset_range'],
      ['Matter type', 'Children', 'Contested', 'Asset range']
    );
  if (p.includes('criminal'))
    return pick(['charge_type', 'court_date', 'in_custody'], ['Charge type', 'Court date', 'In custody']);
  if (p.includes('immigration'))
    return pick(['matter_type', 'current_status', 'deadline'], ['Matter type', 'Current status', 'Deadline']);
  if (p.includes('estate'))
    return pick(['matter_type', 'estate_value_range'], ['Matter type', 'Estate value range']);
  return Object.entries(d).map(([k, v]) => ({
    label: k.replace(/_/g, ' '),
    value: v != null ? String(v) : '—',
  }));
}

function ScoreGauge({ score }: { score: number | null | undefined }) {
  const s = Math.min(100, Math.max(0, score ?? 0));
  const r = 36;
  const c = 2 * Math.PI * r;
  const dash = (s / 100) * c;
  return (
    <div className="relative h-24 w-24 shrink-0">
      <svg className="-rotate-90" viewBox="0 0 80 80">
        <circle cx="40" cy="40" r={r} fill="none" stroke="#e2e8f0" strokeWidth="8" />
        <circle
          cx="40"
          cy="40"
          r={r}
          fill="none"
          stroke={s < 40 ? '#f87171' : s < 70 ? '#fbbf24' : '#34d399'}
          strokeWidth="8"
          strokeDasharray={`${dash} ${c}`}
          strokeLinecap="round"
        />
      </svg>
      <div className="absolute inset-0 flex items-center justify-center text-lg font-bold text-slate-900">
        {score ?? '—'}
      </div>
    </div>
  );
}

export default function VoiceIntakePage() {
  const { user } = useAuth();
  const firmId = user ? String(user.firm_id) : '';

  const [leads, setLeads] = useState<VoiceLeadRow[]>([]);
  const [appointments, setAppointments] = useState<AppointmentRow[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [selected, setSelected] = useState<VoiceLeadRow | null>(null);
  const [openResearch, setOpenResearch] = useState(false);
  const [openJudge, setOpenJudge] = useState(false);
  const [noteDraft, setNoteDraft] = useState('');
  const [busy, setBusy] = useState<string | null>(null);
  const [banner, setBanner] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);

  const calLink = import.meta.env.VITE_CAL_COM_LINK as string | undefined;

  const fetchLeads = useCallback(async () => {
    if (!supabase || !firmId) return;
    setError(null);
    const { data, error: e } = await supabase
      .from('leads')
      .select('*')
      .eq('firm_id', firmId)
      .order('created_at', { ascending: false })
      .limit(200);
    if (e) {
      setError(e.message);
      setLeads([]);
      return;
    }
    setLeads((data as VoiceLeadRow[]) ?? []);
  }, [firmId]);

  const fetchAppointments = useCallback(async () => {
    if (!supabase || !firmId) return;
    const day = startOfToday().toISOString();
    let rows: AppointmentRow[] | null = null;
    const q1 = await supabase.from('appointments').select('*').eq('firm_id', firmId).gte('scheduled_at', day);
    if (!q1.error && q1.data) rows = q1.data as AppointmentRow[];
    else {
      const q2 = await supabase
        .from('appointments')
        .select('*')
        .eq('law_firm_id', user?.firm_id ?? -1)
        .gte('scheduled_for', day);
      if (!q2.error && q2.data) rows = q2.data as AppointmentRow[];
    }
    setAppointments(rows ?? []);
  }, [firmId, user?.firm_id]);

  useEffect(() => {
    if (!isSupabaseConfigured() || !firmId) {
      setLoading(false);
      return;
    }
    setLoading(true);
    void Promise.all([fetchLeads(), fetchAppointments()]).finally(() => setLoading(false));
  }, [fetchLeads, fetchAppointments, firmId]);

  useEffect(() => {
    const client = supabase;
    if (!client || !firmId) return;
    const channel = client
      .channel(`leads-${firmId}`)
      .on(
        'postgres_changes',
        { event: '*', schema: 'public', table: 'leads', filter: `firm_id=eq.${firmId}` },
        () => {
          void fetchLeads();
        }
      )
      .subscribe();
    return () => {
      if (client) void client.removeChannel(channel);
    };
  }, [firmId, fetchLeads]);

  useEffect(() => {
    if (selected) {
      setNoteDraft(selected.notes ?? '');
    }
  }, [selected]);

  const todayLeads = useMemo(() => leads.filter((l) => isToday(l.created_at)), [leads]);

  const stats = useMemo(() => {
    const calls = todayLeads.length;
    const qualified = todayLeads.filter(
      (l) => (l.qualification_score ?? 0) >= 40 || String(l.lead_status).toUpperCase().includes('QUAL')
    ).length;
    const booked = todayLeads.filter((l) => l.consult_booked).length;
    const after = todayLeads.filter((l) => l.is_after_hours).length;
    return { calls, qualified, booked, after };
  }, [todayLeads]);

  const afterHoursBanner = stats.after > 0;

  const recordingUrl = selected
    ? (selected.call_recording_url ?? selected.recording_url ?? null)
    : null;

  const copyPhone = async () => {
    if (!selected?.caller_phone) return;
    await navigator.clipboard.writeText(selected.caller_phone);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const patchLead = async (patch: Partial<VoiceLeadRow>) => {
    if (!supabase || !selected?.id) return;
    setBusy('save');
    const { error: e } = await supabase.from('leads').update(patch).eq('id', selected.id);
    setBusy(null);
    if (e) {
      setBanner(`Error: ${e.message}`);
      return;
    }
    setBanner('Saved.');
    setTimeout(() => setBanner(null), 2500);
    await fetchLeads();
    setSelected((s) => (s && s.id === selected.id ? { ...s, ...patch } : s));
  };

  const onMarkReferred = () => void patchLead({ lead_status: 'REFERRED' });

  const onSaveNote = () => void patchLead({ notes: noteDraft });

  const onGenerateBrief = async () => {
    if (!selected) return;
    const data = selected.structured_intake_data ?? {};
    const judgeName = (data.judge_name as string) || (data.judge as string);
    const court = (data.court_name as string) || (data.court as string);
    if (!judgeName && !court) {
      setBanner('Add judge or court in intake data before generating judge intelligence.');
      setTimeout(() => setBanner(null), 4000);
      return;
    }
    setBusy('judge');
    try {
      const { data } = await api.post<Record<string, unknown>>('/api/legal/judge-profile', {
        judge_name: judgeName || court || 'Unknown',
        court: court || null,
        jurisdiction: 'us',
      });
      await patchLead({ judge_intelligence: data });
    } catch (e: unknown) {
      setBanner(e instanceof Error ? e.message : 'Judge profile request failed');
    } finally {
      setBusy(null);
    }
  };

  if (!isSupabaseConfigured()) {
    return (
      <div className="p-8 max-w-xl">
        <h1 className="text-2xl font-bold text-slate-900 mb-2">Voice Intake</h1>
        <p className="text-slate-600">
          Set <code className="bg-slate-100 px-1 rounded">VITE_SUPABASE_URL</code> and{' '}
          <code className="bg-slate-100 px-1 rounded">VITE_SUPABASE_ANON_KEY</code> in your Vite env to load live
          leads.
        </p>
      </div>
    );
  }

  return (
    <div className="p-4 md:p-6 lg:p-8">
      {banner && (
        <div className="mb-4 rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm text-slate-800 shadow-sm">
          {banner}
        </div>
      )}

      <div className="flex flex-col gap-6 lg:flex-row">
        <div className="min-w-0 flex-1 space-y-4">
          <div className="flex flex-wrap items-center gap-3">
            <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
              Voice Intake
              <span className="relative flex h-3 w-3">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75" />
                <span className="relative inline-flex rounded-full h-3 w-3 bg-emerald-500" />
              </span>
            </h1>
            <span className="text-slate-500 text-sm">{new Date().toLocaleDateString(undefined, { dateStyle: 'full' })}</span>
          </div>

          <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
            {[
              ['Calls today', stats.calls],
              ['Qualified', stats.qualified],
              ['Booked', stats.booked],
              ['After hours', stats.after],
            ].map(([label, val]) => (
              <div key={String(label)} className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
                <div className="text-xs text-slate-500 uppercase tracking-wide">{label}</div>
                <div className="text-2xl font-bold text-slate-900">{val}</div>
              </div>
            ))}
          </div>

          {afterHoursBanner && (
            <div className="rounded-lg border border-amber-300 bg-amber-50 px-4 py-3 text-amber-950 text-sm">
              {stats.after} after-hours calls captured today — leads your competitors may have missed.
            </div>
          )}

          {error && (
            <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-red-800 text-sm">{error}</div>
          )}

          <div className="rounded-xl border border-slate-200 bg-white shadow-sm overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-sm text-left">
                <thead className="bg-slate-100 text-slate-600 uppercase text-xs">
                  <tr>
                    <th className="px-4 py-3">Time</th>
                    <th className="px-4 py-3">Name</th>
                    <th className="px-4 py-3">Practice</th>
                    <th className="px-4 py-3">Score</th>
                    <th className="px-4 py-3">Status</th>
                    <th className="px-4 py-3 w-8" />
                  </tr>
                </thead>
                <tbody>
                  {loading ? (
                    Array.from({ length: 5 }).map((_, i) => (
                      <tr key={i} className="border-t border-slate-100">
                        <td colSpan={6} className="px-4 py-3">
                          <div className="h-4 bg-slate-100 rounded animate-pulse" />
                        </td>
                      </tr>
                    ))
                  ) : todayLeads.length === 0 ? (
                    <tr>
                      <td colSpan={6} className="px-4 py-10 text-center text-slate-500">
                        No calls yet today. Your VAPI assistant is active and waiting.
                      </td>
                    </tr>
                  ) : (
                    todayLeads.map((lead) => (
                      <tr
                        key={lead.id}
                        onClick={() => setSelected(lead)}
                        className={`border-t border-slate-100 cursor-pointer hover:bg-amber-50/50 ${
                          selected?.id === lead.id ? 'bg-amber-50' : ''
                        }`}
                      >
                        <td className="px-4 py-3 text-slate-600 whitespace-nowrap">
                          {lead.created_at
                            ? formatDistanceToNow(new Date(lead.created_at), { addSuffix: true })
                            : '—'}
                        </td>
                        <td className="px-4 py-3 font-medium text-slate-900">{lead.caller_name || '—'}</td>
                        <td className="px-4 py-3">
                          <span
                            className={`inline-flex px-2 py-0.5 rounded-full text-xs font-medium border ${practiceAreaBadgeClass(
                              lead.practice_area
                            )}`}
                          >
                            {lead.practice_area || '—'}
                          </span>
                        </td>
                        <td className="px-4 py-3">
                          <span
                            className={`inline-flex min-w-[2.5rem] justify-center px-2 py-0.5 rounded-full text-xs font-semibold ${scoreBadgeClass(
                              lead.qualification_score
                            )}`}
                          >
                            {lead.qualification_score ?? '—'}
                          </span>
                        </td>
                        <td className="px-4 py-3 font-medium text-slate-800">
                          {(lead.lead_status || '—').toString().toUpperCase()}
                        </td>
                        <td className="px-4 py-3 text-slate-400">›</td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          </div>
        </div>

        <div className="w-full lg:w-96 shrink-0 space-y-4">
          <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
            <h2 className="text-sm font-semibold text-slate-800 mb-3">Today&apos;s appointments</h2>
            {appointments.length === 0 ? (
              <p className="text-sm text-slate-500">No consultations scheduled today.</p>
            ) : (
              <ul className="space-y-2 text-sm">
                {appointments.map((a) => (
                  <li key={a.id} className="border border-slate-100 rounded-lg p-2">
                    <div className="font-medium text-slate-900">{a.client_name}</div>
                    <div className="text-slate-500 text-xs">
                      {new Date(a.scheduled_at ?? a.scheduled_for ?? '').toLocaleString()} · {a.status}
                    </div>
                  </li>
                ))}
              </ul>
            )}
          </div>

          <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm min-h-[280px]">
            {!selected ? (
              <p className="text-sm text-slate-500">Select a lead to view intake detail and LegalMind AI output.</p>
            ) : (
              <div className="space-y-4">
                <div className="flex gap-4">
                  <div className="min-w-0 flex-1">
                    <h2 className="text-xl font-bold text-slate-900 truncate">{selected.caller_name || 'Caller'}</h2>
                    <button
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation();
                        void copyPhone();
                      }}
                      className="text-sm text-amber-700 hover:underline flex items-center gap-1 mt-1"
                    >
                      {selected.caller_phone || '—'}
                      {copied ? <Check className="w-3 h-3" /> : <Copy className="w-3 h-3" />}
                    </button>
                  </div>
                  <ScoreGauge score={selected.qualification_score} />
                </div>

                <div className="flex flex-wrap gap-2 items-center">
                  <span
                    className={`text-xs px-2 py-0.5 rounded-full border font-medium ${practiceAreaBadgeClass(
                      selected.practice_area
                    )}`}
                  >
                    {selected.practice_area || 'Practice'}
                  </span>
                </div>

                <div>
                  <h3 className="text-xs font-semibold text-slate-500 uppercase mb-2">Intake</h3>
                  <dl className="grid grid-cols-1 gap-2 text-sm">
                    {intakeFieldRows(selected.practice_area, selected.structured_intake_data).map((row) => (
                      <div key={row.label} className="flex justify-between gap-2 border-b border-slate-100 pb-1">
                        <dt className="text-slate-500">{row.label}</dt>
                        <dd className="text-slate-900 font-medium text-right">{row.value}</dd>
                      </div>
                    ))}
                  </dl>
                </div>

                {selected.consult_booked && (
                  <div className="text-sm rounded-lg bg-emerald-50 border border-emerald-100 px-3 py-2 text-emerald-900">
                    Consult booked
                    {selected.consult_datetime ? ` · ${selected.consult_datetime}` : ''}
                  </div>
                )}

                {selected.case_research_brief && (
                  <div className="border border-slate-200 rounded-lg">
                    <button
                      type="button"
                      className="w-full flex items-center justify-between px-3 py-2 text-left text-sm font-semibold text-slate-800 bg-slate-50"
                      onClick={() => setOpenResearch((o) => !o)}
                    >
                      AI Case Research — LegalMind AI
                      {openResearch ? <ChevronDown className="w-4 h-4" /> : <ChevronRight className="w-4 h-4" />}
                    </button>
                    {openResearch && (
                      <pre className="text-xs text-slate-700 whitespace-pre-wrap p-3 max-h-64 overflow-y-auto font-sans leading-relaxed">
                        {selected.case_research_brief}
                      </pre>
                    )}
                  </div>
                )}

                {selected.judge_intelligence && Object.keys(selected.judge_intelligence).length > 0 && (
                  <div className="border border-slate-200 rounded-lg">
                    <button
                      type="button"
                      className="w-full flex items-center justify-between px-3 py-2 text-left text-sm font-semibold text-slate-800 bg-slate-50"
                      onClick={() => setOpenJudge((o) => !o)}
                    >
                      Judge Intelligence — LegalMind AI
                      {openJudge ? <ChevronDown className="w-4 h-4" /> : <ChevronRight className="w-4 h-4" />}
                    </button>
                    {openJudge && (
                      <pre className="text-xs text-slate-700 whitespace-pre-wrap p-3 max-h-64 overflow-y-auto font-sans leading-relaxed">
                        {JSON.stringify(selected.judge_intelligence, null, 2)}
                      </pre>
                    )}
                  </div>
                )}

                {recordingUrl && (
                  <div>
                    <h3 className="text-xs font-semibold text-slate-500 uppercase mb-1">Recording</h3>
                    <audio controls src={recordingUrl} className="w-full" />
                  </div>
                )}

                {Array.isArray(selected.documents_requested) && selected.documents_requested.length > 0 && (
                  <div>
                    <h3 className="text-xs font-semibold text-slate-500 uppercase mb-2">Document tracker</h3>
                    <ul className="space-y-1 text-sm">
                      {selected.documents_requested.map((doc) => (
                        <li key={doc} className="flex items-center gap-2">
                          <input
                            type="checkbox"
                            readOnly
                            checked={Boolean(selected.documents_received?.includes(doc))}
                            className="rounded border-slate-300"
                          />
                          <span>{doc}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                <div className="flex flex-col gap-2">
                  <button
                    type="button"
                    onClick={() => window.open(selected.cal_com_link || calLink || '#', '_blank', 'noopener,noreferrer')}
                    className="rounded-lg bg-amber-400 text-slate-900 font-semibold py-2 px-3 text-sm hover:bg-amber-300"
                  >
                    Book consult
                  </button>
                  <button
                    type="button"
                    disabled={busy === 'judge'}
                    onClick={() => void onGenerateBrief()}
                    className="rounded-lg border border-slate-300 py-2 px-3 text-sm font-medium text-slate-800 hover:bg-slate-50 disabled:opacity-50"
                  >
                    {busy === 'judge' ? 'Generating…' : 'Generate judge intelligence'}
                  </button>
                  <button
                    type="button"
                    onClick={() => void onMarkReferred()}
                    className="rounded-lg border border-slate-300 py-2 px-3 text-sm font-medium text-slate-800 hover:bg-slate-50"
                  >
                    Mark referred
                  </button>
                </div>

                <div>
                  <label className="text-xs font-semibold text-slate-500 uppercase">Add note</label>
                  <textarea
                    value={noteDraft}
                    onChange={(e) => setNoteDraft(e.target.value)}
                    rows={3}
                    className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                  />
                  <button
                    type="button"
                    disabled={busy === 'save'}
                    onClick={() => void onSaveNote()}
                    className="mt-2 rounded-lg bg-slate-900 text-white text-sm font-medium py-2 px-3 hover:bg-slate-800 disabled:opacity-50"
                  >
                    {busy === 'save' ? 'Saving…' : 'Save note'}
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
