export type LeadStatus = 'HOT' | 'QUALIFIED' | 'BOOKED' | 'REFERRED' | 'NON-FIT' | string;

export type VoiceLeadRow = {
  id: string;
  call_sid?: string | null;
  firm_id?: string | null;
  caller_name?: string | null;
  caller_phone?: string | null;
  practice_area?: string | null;
  qualification_score?: number | null;
  lead_status?: string | null;
  structured_intake_data?: Record<string, unknown> | null;
  consult_booked?: boolean | null;
  consult_datetime?: string | null;
  case_research_brief?: string | null;
  judge_intelligence?: Record<string, unknown> | null;
  call_transcript?: string | null;
  call_duration_seconds?: number | null;
  recording_url?: string | null;
  call_recording_url?: string | null;
  is_after_hours?: boolean | null;
  documents_requested?: string[] | null;
  documents_received?: string[] | null;
  notes?: string | null;
  cal_com_link?: string | null;
  created_at?: string;
  processing_status?: string | null;
  n8n_processed?: boolean | null;
};

export type AppointmentRow = {
  id: string;
  firm_id?: string | null;
  law_firm_id?: number | null;
  client_name?: string | null;
  scheduled_for?: string | null;
  scheduled_at?: string | null;
  status?: string | null;
  duration_minutes?: number | null;
  notes?: string | null;
};
