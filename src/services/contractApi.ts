import api from './http';

export type RiskLevel = 'HIGH' | 'MEDIUM' | 'LOW';

export interface RiskFlag {
  clause_number: string;
  clause_title: string;
  risk_level: RiskLevel;
  risk_description: string;
  relevant_uae_law: string;
  recommended_action: string;
}

export interface MissingClause {
  clause_type: string;
  why_required: string;
  applicable_law: string;
}

export interface ContractAnalysis {
  summary?: string;
  governing_law_analysis?: {
    stated_governing_law?: string | null;
    difc_jurisdiction_applicable?: boolean;
    conflict_detected?: boolean;
    conflict_detail?: string | null;
  };
  risk_flags?: RiskFlag[];
  missing_clauses?: MissingClause[];
  overall_risk_score?: number;
  overall_risk_label?: RiskLevel;
  review_summary?: string;
  error?: string;
  raw_response?: string;
}

export interface UploadReviewResponse {
  review_id: string;
  filename: string;
  storage_path?: string;
  analysis: ContractAnalysis;
  uae_sources_used: string[];
  error?: string;
}

export interface ReviewListItem {
  id: string;
  filename: string;
  overall_risk_score: number | null;
  overall_risk_label: RiskLevel | null;
  created_at: string;
}

export interface ReviewDetail {
  id: string;
  firm_id: string;
  filename: string;
  review_json: ContractAnalysis;
  overall_risk_score: number | null;
  overall_risk_label: RiskLevel | null;
  created_at: string;
  uae_sources_used?: string[];
}

export async function uploadContract(file: File): Promise<UploadReviewResponse> {
  const form = new FormData();
  form.append('file', file);
  const { data } = await api.post<UploadReviewResponse>('/api/contracts/upload', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
    timeout: 120000,
  });
  return data;
}

export async function listContractReviews(firmId: string): Promise<ReviewListItem[]> {
  const { data } = await api.get<ReviewListItem[]>(`/api/contracts/reviews/${firmId}`);
  return data;
}

export async function getContractReview(firmId: string, reviewId: string): Promise<ReviewDetail> {
  const { data } = await api.get<ReviewDetail>(`/api/contracts/reviews/${firmId}/${reviewId}`);
  return data;
}

export async function deleteContractReview(reviewId: string): Promise<void> {
  await api.delete(`/api/contracts/reviews/${reviewId}`);
}

export async function getContractStats(firmId: string): Promise<{
  reviewed_this_month: number;
  high_risk_this_month: number;
}> {
  const { data } = await api.get(`/api/contracts/stats/${firmId}`);
  return data;
}
