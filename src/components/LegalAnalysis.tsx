import { useState } from 'react';
import { Scale, CheckCircle2, AlertTriangle, FileText, Download, ChevronDown, ChevronUp } from 'lucide-react';

export interface LegalAnalysis {
  query: string;
  conclusion: string;
  confidence: number;
  reasoning: string[];
  strategy: string[];
  risks: string[];
  citations: string[];
  raw_analysis?: string;
  jurisdiction: 'us' | 'in';
  database_source?: string;
  verified_cases?: boolean;
  citation_urls?: Record<string, string>;
}

interface LegalAnalysisProps {
  analysis: LegalAnalysis;
  loading?: boolean;
}

export const LegalAnalysisDisplay = ({ analysis, loading }: LegalAnalysisProps) => {
  const [expandedSteps, setExpandedSteps] = useState<Set<number>>(new Set([0]));
  const [showFullAnalysis, setShowFullAnalysis] = useState(false);

  const getConclusionEmoji = () => {
    const conclusion = analysis.conclusion.toLowerCase();
    if (conclusion.includes('strong') || conclusion.includes('मजबूत')) return '✅';
    if (conclusion.includes('weak') || conclusion.includes('कमजोर')) return '❌';
    if (conclusion.includes('mixed') || conclusion.includes('मिश्रित')) return '⚠️';
    return '⚖️';
  };

  const getConfidenceColor = (confidence: number) => {
    if (confidence >= 80) return 'text-green-600';
    if (confidence >= 60) return 'text-yellow-600';
    return 'text-red-600';
  };

  const getConfidenceBg = (confidence: number) => {
    if (confidence >= 80) return 'bg-green-50 border-green-200';
    if (confidence >= 60) return 'bg-yellow-50 border-yellow-200';
    return 'bg-red-50 border-red-200';
  };

  const toggleStep = (index: number) => {
    const newExpanded = new Set(expandedSteps);
    if (newExpanded.has(index)) {
      newExpanded.delete(index);
    } else {
      newExpanded.add(index);
    }
    setExpandedSteps(newExpanded);
  };

  const handleDownloadPDF = () => {
    // TODO: Implement PDF generation
    alert('PDF export coming soon!');
  };

  if (loading) {
    return (
      <div className="space-y-4">
        <div className="animate-pulse bg-slate-200 h-32 rounded-xl"></div>
        <div className="animate-pulse bg-slate-200 h-64 rounded-xl"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Database Source Badge */}
      {analysis.verified_cases && analysis.database_source && (
        <div className="bg-green-50 border border-green-200 rounded-lg p-3 flex items-center gap-2">
          <CheckCircle2 className="w-5 h-5 text-green-600" />
          <span className="text-sm font-semibold text-green-900">
            ✓ Verified from {analysis.database_source}
          </span>
          <span className="text-xs text-green-700">
            All citations are from verified legal databases
          </span>
        </div>
      )}

      {!analysis.verified_cases && (
        <div className="bg-amber-50 border border-amber-200 rounded-lg p-3 flex items-center gap-2">
          <AlertTriangle className="w-5 h-5 text-amber-600" />
          <span className="text-sm font-semibold text-amber-900">
            ⚠️ Unverified Sources
          </span>
          <span className="text-xs text-amber-700">
            Please verify all citations independently before use
          </span>
        </div>
      )}

      {/* Verdict Box */}
      <div className={`rounded-xl border-2 p-6 ${getConfidenceBg(analysis.confidence)}`}>
        <div className="flex items-start justify-between mb-4">
          <div className="flex items-center gap-3">
            <Scale className="w-8 h-8 text-slate-900" />
            <div>
              <h3 className="text-lg font-semibold text-slate-900">LEGAL ANALYSIS</h3>
              <p className="text-sm text-slate-600 capitalize">
                {analysis.jurisdiction === 'us' ? 'United States' : 'India'}
              </p>
            </div>
          </div>
          <div className="text-right">
            <div className={`text-3xl font-bold ${getConfidenceColor(analysis.confidence)}`}>
              {analysis.confidence}%
            </div>
            <div className="text-sm text-slate-600">Confidence</div>
          </div>
        </div>
        <div className="flex items-center gap-2">
          <span className="text-2xl">{getConclusionEmoji()}</span>
          <div className="text-xl font-semibold text-slate-900">{analysis.conclusion}</div>
        </div>
      </div>

      {/* Step-by-Step Reasoning */}
      {analysis.reasoning && analysis.reasoning.length > 0 && (
        <div className="bg-white rounded-xl shadow-md border border-slate-200 p-6">
          <h4 className="text-lg font-semibold text-slate-900 mb-4 flex items-center gap-2">
            <FileText className="w-5 h-5" />
            Legal Reasoning
          </h4>
          <div className="space-y-3">
            {analysis.reasoning.map((step, index) => (
              <div
                key={index}
                className="border border-slate-200 rounded-lg overflow-hidden"
              >
                <button
                  onClick={() => toggleStep(index)}
                  className="w-full flex items-center justify-between p-4 bg-slate-50 hover:bg-slate-100 transition-colors"
                >
                  <div className="flex items-center gap-3">
                    <div className="w-8 h-8 rounded-full bg-amber-400 text-slate-900 font-bold flex items-center justify-center">
                      {index + 1}
                    </div>
                    <span className="font-medium text-slate-900">
                      {step.split('\n')[0].substring(0, 80)}...
                    </span>
                  </div>
                  {expandedSteps.has(index) ? (
                    <ChevronUp className="w-5 h-5 text-slate-600" />
                  ) : (
                    <ChevronDown className="w-5 h-5 text-slate-600" />
                  )}
                </button>
                {expandedSteps.has(index) && (
                  <div className="p-4 bg-white">
                    <div className="text-slate-700 whitespace-pre-wrap leading-relaxed">
                      {step}
                    </div>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Strategy Recommendations */}
      {analysis.strategy && analysis.strategy.length > 0 && (
        <div className="bg-green-50 rounded-xl border-2 border-green-200 p-6">
          <h4 className="text-lg font-semibold text-green-900 mb-4 flex items-center gap-2">
            <CheckCircle2 className="w-5 h-5" />
            Recommended Strategy
          </h4>
          <ul className="space-y-2">
            {analysis.strategy.map((item, index) => (
              <li key={index} className="flex items-start gap-3">
                <CheckCircle2 className="w-5 h-5 text-green-600 flex-shrink-0 mt-0.5" />
                <span className="text-green-900">{item}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Key Risks */}
      {analysis.risks && analysis.risks.length > 0 && (
        <div className="bg-amber-50 rounded-xl border-2 border-amber-200 p-6">
          <h4 className="text-lg font-semibold text-amber-900 mb-4 flex items-center gap-2">
            <AlertTriangle className="w-5 h-5" />
            Key Risks
          </h4>
          <ul className="space-y-2">
            {analysis.risks.map((risk, index) => (
              <li key={index} className="flex items-start gap-3">
                <AlertTriangle className="w-5 h-5 text-amber-600 flex-shrink-0 mt-0.5" />
                <span className="text-amber-900">{risk}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Citations */}
      {analysis.citations && analysis.citations.length > 0 && (
        <div className="bg-slate-900 rounded-xl p-6 text-white">
          <h4 className="text-lg font-semibold mb-4 flex items-center gap-2">
            <FileText className="w-5 h-5" />
            Cited Cases
          </h4>
          <div className="space-y-3">
            {analysis.citations.map((citation, index) => {
              const verificationUrl = analysis.citation_urls?.[citation];
              return (
                <div key={index} className="flex items-start justify-between gap-3">
                  <div className="text-slate-300 font-mono text-sm flex-1">
                    [{index + 1}] {citation}
                  </div>
                  {verificationUrl && (
                    <a
                      href={verificationUrl}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-amber-400 hover:text-amber-300 text-xs font-semibold flex items-center gap-1 whitespace-nowrap"
                    >
                      Verify →
                    </a>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Disclaimer */}
      <div className="bg-slate-100 rounded-lg p-4 border border-slate-300">
        <p className="text-sm text-slate-700 text-center">
          <strong>⚠️ Important:</strong> {analysis.verified_cases 
            ? 'All citations are from verified legal databases. However, please independently verify any case before citing in legal proceedings. '
            : 'Please verify all citations independently before use in any legal proceeding. '
          }
          This analysis is for research purposes only. Always consult with a licensed attorney before taking legal action.
        </p>
      </div>

      {/* Actions */}
      <div className="flex gap-3">
        <button
          onClick={handleDownloadPDF}
          className="flex items-center gap-2 px-6 py-3 bg-slate-900 text-white rounded-lg font-semibold hover:bg-slate-800 transition-colors"
        >
          <Download className="w-5 h-5" />
          Download Full Analysis as PDF
        </button>
        {analysis.raw_analysis && (
          <button
            onClick={() => setShowFullAnalysis(!showFullAnalysis)}
            className="px-6 py-3 border border-slate-300 text-slate-700 rounded-lg font-semibold hover:bg-slate-50 transition-colors"
          >
            {showFullAnalysis ? 'Hide' : 'Show'} Full Analysis
          </button>
        )}
      </div>

      {/* Full Analysis (Raw) */}
      {showFullAnalysis && analysis.raw_analysis && (
        <div className="bg-white rounded-xl border border-slate-200 p-6">
          <h4 className="text-lg font-semibold text-slate-900 mb-4">Full Analysis</h4>
          <div className="prose max-w-none text-slate-700 whitespace-pre-wrap">
            {analysis.raw_analysis}
          </div>
        </div>
      )}
    </div>
  );
};
