export interface DemoCitation {
  caseName: string;
  citation?: string;
  excerpt?: string;
  confidence?: number;
}

export interface DemoQueryResponse {
  query: string;
  /**
   * Either a structured RAG answer or a simpler demo response string.
   */
  answer?: string;
  response?: string;
  /** Backend may return structured citations or plain strings. */
  citations?: (DemoCitation | string)[];
  responseTimeMs?: number;
  confidence?: number;
  demo?: boolean;
  // Rationalisation Engine fields
  conclusion?: string;
  reasoning?: string[];
  strategy?: string[];
  risks?: string[];
  raw_analysis?: string;
  jurisdiction?: 'us' | 'in';
  // Real Database Integration fields
  database_source?: string; // "CourtListener", "IndianKanoon", or "RAG (unverified)"
  verified_cases?: boolean;
  citation_urls?: Record<string, string>; // Map of citation to verification URL
}

export interface AnalyticsStats {
  total_cases_indexed: number;
  total_lawyers: number;
  avg_response_time_seconds: number;
  accuracy_rate: number;
  active_calls: number;
  documents_indexed: number;
}

export interface BookDemoRequest {
  name: string;
  email: string;
  lawFirm?: string;
  preferredTime?: string;
}

export interface BookDemoResponse {
  success: boolean;
  message: string;
}

export interface ApiErrorShape {
  status: number;
  message: string;
  details?: unknown;
}

