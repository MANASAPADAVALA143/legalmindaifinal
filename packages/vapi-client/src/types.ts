export type VAPIFunction = {
  name: string;
  description: string;
  parameters: Record<string, unknown>;
};

export type CallLog = {
  call_sid: string;
  duration: number | null;
  started_at: string | null;
  ended_at: string | null;
  transcript_url?: string | null;
  recording_url?: string | null;
};

export type CallDetail = CallLog & {
  full_transcript?: string;
  structured_data?: Record<string, unknown>;
  messages?: unknown[];
};

export type AssistantVoice = {
  provider: string;
  voiceId: string;
};

export type AssistantConfig = {
  name?: string;
  model?: Record<string, unknown>;
  voice?: AssistantVoice;
  firstMessage?: string;
  systemPrompt?: string;
};
