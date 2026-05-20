import { useCallback, useEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  AlertTriangle,
  ArrowLeft,
  FileText,
  Loader2,
  Scale,
  Upload,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import {
  getContractReview,
  listContractReviews,
  uploadContract,
  type ContractAnalysis,
  type ReviewListItem,
  type RiskLevel,
  type UploadReviewResponse,
} from '../services/contractApi';

type Tab = 'new' | 'history';
type ViewState = 'upload' | 'results';

const RISK_ORDER: Record<RiskLevel, number> = { HIGH: 0, MEDIUM: 1, LOW: 2 };

function riskBadgeClass(level: RiskLevel | null | undefined): string {
  if (level === 'HIGH') return 'bg-red-100 text-red-900 border-red-200';
  if (level === 'MEDIUM') return 'bg-amber-100 text-amber-950 border-amber-200';
  return 'bg-emerald-100 text-emerald-900 border-emerald-200';
}

function riskBarClass(level: RiskLevel): string {
  if (level === 'HIGH') return 'bg-red-500';
  if (level === 'MEDIUM') return 'bg-amber-500';
  return 'bg-emerald-500';
}

function formatDate(iso: string): string {
  return new Date(iso).toLocaleString(undefined, {
    dateStyle: 'medium',
    timeStyle: 'short',
  });
}

const ContractReview = () => {
  const { user } = useAuth();
  const firmId = user?.firm_id != null ? String(user.firm_id) : '';

  const [tab, setTab] = useState<Tab>('new');
  const [view, setView] = useState<ViewState>('upload');
  const [file, setFile] = useState<File | null>(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<UploadReviewResponse | null>(null);
  const [history, setHistory] = useState<ReviewListItem[]>([]);
  const [historyLoading, setHistoryLoading] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const loadHistory = useCallback(async () => {
    if (!firmId) return;
    setHistoryLoading(true);
    try {
      const rows = await listContractReviews(firmId);
      setHistory(rows);
    } catch {
      setHistory([]);
    } finally {
      setHistoryLoading(false);
    }
  }, [firmId]);

  useEffect(() => {
    if (tab === 'history') void loadHistory();
  }, [tab, loadHistory]);

  const onFile = (f: File | null) => {
    if (!f) return;
    const ext = f.name.toLowerCase();
    if (!ext.endsWith('.pdf') && !ext.endsWith('.docx')) {
      setError('Only PDF and DOCX files are supported.');
      return;
    }
    setError(null);
    setFile(f);
  };

  const handleAnalyze = async () => {
    if (!file) return;
    setAnalyzing(true);
    setError(null);
    try {
      const res = await uploadContract(file);
      if (res.error) {
        setError(res.error);
        return;
      }
      setResult(res);
      setView('results');
      void loadHistory();
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : 'Analysis failed. Please try again.');
    } finally {
      setAnalyzing(false);
    }
  };

  const handleViewPast = async (reviewId: string) => {
    if (!firmId) return;
    setAnalyzing(true);
    setError(null);
    try {
      const row = await getContractReview(firmId, reviewId);
      const analysis = row.review_json as ContractAnalysis;
      const sources = (analysis as ContractAnalysis & { uae_sources_used?: string[] }).uae_sources_used;
      setResult({
        review_id: row.id,
        filename: row.filename,
        analysis,
        uae_sources_used: sources ?? [],
      });
      setView('results');
      setTab('new');
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : 'Could not load review');
    } finally {
      setAnalyzing(false);
    }
  };

  const resetUpload = () => {
    setView('upload');
    setFile(null);
    setResult(null);
    setError(null);
  };

  const analysis = result?.analysis;
  const riskFlags = [...(analysis?.risk_flags ?? [])].sort(
    (a, b) => RISK_ORDER[a.risk_level] - RISK_ORDER[b.risk_level]
  );
  const gov = analysis?.governing_law_analysis;

  return (
    <div className="min-h-screen bg-slate-50">
      <header className="bg-[#0A2540] text-white px-6 py-5 shadow-lg print:hidden">
        <div className="max-w-5xl mx-auto flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <Scale className="w-8 h-8 text-amber-400" />
            <div>
              <h1 className="text-xl font-bold tracking-tight">Contract Review</h1>
              <p className="text-slate-300 text-sm">UAE &amp; DIFC law risk analysis</p>
            </div>
          </div>
          <Link
            to="/dashboard"
            className="flex items-center gap-2 text-sm text-slate-300 hover:text-white transition-colors"
          >
            <ArrowLeft className="w-4 h-4" />
            Dashboard
          </Link>
        </div>
      </header>

      <main className="max-w-5xl mx-auto px-4 py-8">
        <div className="flex gap-2 mb-8 print:hidden">
          <button
            type="button"
            onClick={() => setTab('new')}
            className={`px-4 py-2 rounded-lg text-sm font-semibold transition-colors ${
              tab === 'new' ? 'bg-[#0A2540] text-white' : 'bg-white text-slate-700 border border-slate-200'
            }`}
          >
            New Review
          </button>
          <button
            type="button"
            onClick={() => setTab('history')}
            className={`px-4 py-2 rounded-lg text-sm font-semibold transition-colors ${
              tab === 'history' ? 'bg-[#0A2540] text-white' : 'bg-white text-slate-700 border border-slate-200'
            }`}
          >
            Past Reviews
          </button>
        </div>

        {error && (
          <div className="mb-6 bg-red-50 border border-red-200 text-red-800 rounded-lg p-4 text-sm print:hidden">
            {error}
          </div>
        )}

        {tab === 'history' && view === 'upload' && (
          <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
            {historyLoading ? (
              <div className="p-12 flex justify-center text-slate-500">
                <Loader2 className="w-8 h-8 animate-spin" />
              </div>
            ) : history.length === 0 ? (
              <p className="p-8 text-slate-600 text-center">No past reviews yet.</p>
            ) : (
              <table className="w-full text-sm">
                <thead className="bg-slate-50 border-b border-slate-200">
                  <tr>
                    <th className="text-left px-4 py-3 font-semibold text-slate-700">Filename</th>
                    <th className="text-left px-4 py-3 font-semibold text-slate-700">Risk</th>
                    <th className="text-left px-4 py-3 font-semibold text-slate-700">Date</th>
                    <th className="px-4 py-3" />
                  </tr>
                </thead>
                <tbody>
                  {history.map((row) => (
                    <tr key={row.id} className="border-b border-slate-100 last:border-0">
                      <td className="px-4 py-3 text-slate-900">{row.filename}</td>
                      <td className="px-4 py-3">
                        {row.overall_risk_label ? (
                          <span
                            className={`inline-block px-2 py-0.5 rounded border text-xs font-semibold ${riskBadgeClass(row.overall_risk_label)}`}
                          >
                            {row.overall_risk_label}
                          </span>
                        ) : (
                          '—'
                        )}
                      </td>
                      <td className="px-4 py-3 text-slate-600">{formatDate(row.created_at)}</td>
                      <td className="px-4 py-3 text-right">
                        <button
                          type="button"
                          onClick={() => void handleViewPast(row.id)}
                          className="text-[#0A2540] font-semibold hover:underline"
                        >
                          View
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        )}

        {tab === 'new' && view === 'upload' && (
          <div className="bg-white rounded-xl border-2 border-dashed border-slate-300 p-12 text-center shadow-sm">
            <Upload className="w-12 h-12 text-slate-400 mx-auto mb-4" />
            <h2 className="text-2xl font-bold text-[#0A2540] mb-2">Upload Contract for UAE Law Review</h2>
            <p className="text-slate-600 mb-6 max-w-md mx-auto">
              PDF or DOCX up to 20MB. Analysis uses DIFC, ADGM, and UAE federal law from your indexed knowledge base.
            </p>
            <input
              ref={fileInputRef}
              type="file"
              accept=".pdf,.docx"
              className="hidden"
              onChange={(e) => onFile(e.target.files?.[0] ?? null)}
            />
            <button
              type="button"
              onClick={() => fileInputRef.current?.click()}
              className="px-6 py-3 bg-slate-100 text-[#0A2540] rounded-lg font-semibold hover:bg-slate-200 transition-colors mb-4"
            >
              Choose file
            </button>
            {file && (
              <div className="flex items-center justify-center gap-2 text-slate-800 mb-6">
                <FileText className="w-5 h-5" />
                <span className="font-medium">{file.name}</span>
              </div>
            )}
            <button
              type="button"
              disabled={!file || analyzing}
              onClick={() => void handleAnalyze()}
              className="px-8 py-3 bg-amber-400 text-slate-900 rounded-lg font-bold hover:bg-amber-300 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            >
              {analyzing ? (
                <span className="flex items-center justify-center gap-2">
                  <Loader2 className="w-5 h-5 animate-spin" />
                  Reviewing against UAE &amp; DIFC law…
                </span>
              ) : (
                'Analyze Contract'
              )}
            </button>
          </div>
        )}

        {view === 'results' && result && analysis && (
          <div id="contract-review-report">
            <div className="flex flex-wrap items-center justify-between gap-4 mb-8 print:mb-4">
              <div>
                <h2 className="text-2xl font-bold text-[#0A2540]">{result.filename}</h2>
                {result.review_id && (
                  <p className="text-xs text-slate-500 mt-1">Review ID: {result.review_id}</p>
                )}
              </div>
              <div className="flex items-center gap-3 print:hidden">
                {analysis.overall_risk_label && (
                  <span
                    className={`px-4 py-2 rounded-lg border font-bold text-lg ${riskBadgeClass(analysis.overall_risk_label)}`}
                  >
                    {analysis.overall_risk_label}
                    {analysis.overall_risk_score != null && (
                      <span className="ml-2 font-normal text-base">({analysis.overall_risk_score}/100)</span>
                    )}
                  </span>
                )}
                <button
                  type="button"
                  onClick={resetUpload}
                  className="px-4 py-2 border border-[#0A2540] text-[#0A2540] rounded-lg font-semibold hover:bg-[#0A2540] hover:text-white transition-colors"
                >
                  New Upload
                </button>
                <button
                  type="button"
                  onClick={() => window.print()}
                  className="px-4 py-2 bg-[#0A2540] text-white rounded-lg font-semibold"
                >
                  Download PDF Report
                </button>
              </div>
            </div>

            {analysis.summary && (
              <section className="mb-8">
                <h3 className="text-lg font-bold text-[#0A2540] mb-3">Executive Summary</h3>
                <div className="bg-slate-100 rounded-xl p-6 text-slate-800 leading-relaxed border border-slate-200">
                  {analysis.summary}
                </div>
              </section>
            )}

            {gov && (
              <section className="mb-8">
                <h3 className="text-lg font-bold text-[#0A2540] mb-3">Governing Law Analysis</h3>
                <div className="bg-white rounded-xl border border-slate-200 p-6 space-y-3 text-sm">
                  <p>
                    <span className="font-semibold text-slate-700">Stated governing law: </span>
                    {gov.stated_governing_law ?? 'Not specified'}
                  </p>
                  <p>
                    <span className="font-semibold text-slate-700">DIFC jurisdiction applicable: </span>
                    {gov.difc_jurisdiction_applicable ? 'Yes' : 'No'}
                  </p>
                  {gov.conflict_detected && (
                    <div className="flex gap-3 bg-red-50 border border-red-200 rounded-lg p-4 text-red-900">
                      <AlertTriangle className="w-5 h-5 shrink-0 mt-0.5" />
                      <div>
                        <p className="font-semibold">Conflict detected</p>
                        <p className="mt-1">{gov.conflict_detail}</p>
                      </div>
                    </div>
                  )}
                </div>
              </section>
            )}

            {riskFlags.length > 0 && (
              <section className="mb-8">
                <h3 className="text-lg font-bold text-[#0A2540] mb-4">Risk Flags</h3>
                <div className="space-y-4">
                  {riskFlags.map((flag, idx) => (
                    <div
                      key={`${flag.clause_number}-${idx}`}
                      className="bg-white rounded-xl border border-slate-200 overflow-hidden flex shadow-sm"
                    >
                      <div className={`w-1.5 shrink-0 ${riskBarClass(flag.risk_level)}`} />
                      <div className="p-5 flex-1">
                        <div className="flex flex-wrap items-center gap-2 mb-2">
                          <span className="font-bold text-[#0A2540]">
                            {flag.clause_number} — {flag.clause_title}
                          </span>
                          <span
                            className={`text-xs px-2 py-0.5 rounded border font-semibold ${riskBadgeClass(flag.risk_level)}`}
                          >
                            {flag.risk_level}
                          </span>
                        </div>
                        <p className="text-slate-700 mb-2">{flag.risk_description}</p>
                        <p className="text-sm italic text-slate-600 mb-2">UAE Law: {flag.relevant_uae_law}</p>
                        <p className="text-sm text-blue-800 font-medium">Action: {flag.recommended_action}</p>
                      </div>
                    </div>
                  ))}
                </div>
              </section>
            )}

            {(analysis.missing_clauses?.length ?? 0) > 0 && (
              <section className="mb-8">
                <h3 className="text-lg font-bold text-[#0A2540] mb-4">Missing Clauses</h3>
                <div className="space-y-3">
                  {analysis.missing_clauses!.map((mc, idx) => (
                    <div key={idx} className="border-2 border-orange-300 bg-orange-50 rounded-xl p-5">
                      <p className="font-bold text-orange-950">{mc.clause_type}</p>
                      <p className="text-slate-800 mt-2">{mc.why_required}</p>
                      <p className="text-sm text-slate-600 mt-2">Applicable law: {mc.applicable_law}</p>
                    </div>
                  ))}
                </div>
              </section>
            )}

            {analysis.review_summary && (
              <section className="mb-8">
                <h3 className="text-lg font-bold text-[#0A2540] mb-3">Review Summary</h3>
                <p className="text-slate-800 leading-relaxed">{analysis.review_summary}</p>
              </section>
            )}

            <footer className="text-sm text-slate-500 border-t border-slate-200 pt-6 mt-8">
              Reviewed against:{' '}
              {result.uae_sources_used?.length
                ? result.uae_sources_used.join(', ')
                : 'DIFC Court Rules, UAE Commercial Companies Law, ADGM Regulations'}
            </footer>
          </div>
        )}
      </main>
    </div>
  );
};

export default ContractReview;
