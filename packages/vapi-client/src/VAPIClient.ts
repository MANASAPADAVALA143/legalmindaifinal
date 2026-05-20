import type { AxiosInstance } from 'axios';
import axios from 'axios';
import type { AssistantConfig, CallDetail, CallLog, VAPIFunction } from './types';

const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));

export function injectFirmVariables(prompt: string, variables: Record<string, string>): string {
  let out = prompt;
  for (const [key, value] of Object.entries(variables)) {
    const token = key.startsWith('{') ? key : `{${key}}`;
    out = out.split(token).join(value);
  }
  return out;
}

export type CreateAssistantParams = {
  name: string;
  systemPrompt: string;
  firstMessage: string;
  voice: { provider: string; voiceId: string };
  functions: VAPIFunction[];
  firmVariables: Record<string, string>;
};

export default class VAPIClient {
  private readonly http: AxiosInstance;

  constructor(
    apiKey: string,
    private readonly phoneNumberId: string,
    baseUrl = 'https://api.vapi.ai'
  ) {
    this.http = axios.create({
      baseURL: baseUrl.replace(/\/$/, ''),
      timeout: 45_000,
      headers: {
        Authorization: `Bearer ${apiKey}`,
        'Content-Type': 'application/json',
      },
    });
  }

  private async withRetry<T>(fn: () => Promise<T>, retries = 3): Promise<T> {
    let last: unknown;
    for (let i = 0; i < retries; i++) {
      try {
        return await fn();
      } catch (e) {
        last = e;
        const status = axios.isAxiosError(e) ? e.response?.status : undefined;
        if (status && status >= 400 && status < 500 && status !== 429) break;
        await sleep(500 * 2 ** i);
      }
    }
    throw last instanceof Error ? last : new Error(String(last));
  }

  async createAssistant(config: CreateAssistantParams): Promise<{ assistantId: string }> {
    const model = {
      provider: 'openai',
      model: 'gpt-4.1',
      messages: [
        {
          role: 'system',
          content: injectFirmVariables(config.systemPrompt, config.firmVariables),
        },
      ],
      functions: config.functions.map((f) => ({
        name: f.name,
        description: f.description,
        parameters: f.parameters,
      })),
    };

    const body = {
      name: config.name,
      firstMessage: injectFirmVariables(config.firstMessage, config.firmVariables),
      model,
      voice: config.voice,
    };

    const res = await this.withRetry(() => this.http.post('/assistants', body));
    const id = (res.data as { id?: string }).id;
    if (!id) throw new Error('VAPI createAssistant: missing id in response');
    return { assistantId: id };
  }

  async updateAssistant(assistantId: string, updates: Partial<AssistantConfig>): Promise<void> {
    const patch: Record<string, unknown> = {};
    if (updates.systemPrompt !== undefined) {
      patch.model = {
        provider: 'openai',
        model: 'gpt-4.1',
        messages: [{ role: 'system', content: updates.systemPrompt }],
      };
    }
    if (updates.firstMessage !== undefined) patch.firstMessage = updates.firstMessage;
    if (updates.voice !== undefined) patch.voice = updates.voice;
    if (updates.name !== undefined) patch.name = updates.name;
    await this.withRetry(() => this.http.patch(`/assistants/${assistantId}`, patch));
  }

  async getCallLogs(
    assistantId: string,
    options: { dateFrom: string; dateTo?: string; limit?: number }
  ): Promise<CallLog[]> {
    const res = await this.withRetry(() =>
      this.http.get('/calls', {
        params: {
          assistantId,
          createdAtGt: options.dateFrom,
          createdAtLt: options.dateTo,
          limit: options.limit ?? 50,
        },
      })
    );
    const raw = (res.data as unknown[] | { data?: unknown[] }) ?? [];
    const list = Array.isArray(raw) ? raw : (raw as { data?: unknown[] }).data ?? [];
    return list.map((row) => this.mapCallRow(row));
  }

  async getCallDetails(callSid: string): Promise<CallDetail> {
    const res = await this.withRetry(() => this.http.get(`/calls/${callSid}`));
    return this.mapCallDetail(res.data);
  }

  async getRecordingUrl(callSid: string): Promise<string> {
    const d = await this.getCallDetails(callSid);
    if (!d.recording_url) throw new Error('No recording URL on call');
    return d.recording_url;
  }

  async makeOutboundCall(params: {
    toPhone: string;
    assistantId: string;
    assistantOverrides?: Partial<AssistantConfig>;
  }): Promise<{ callSid: string }> {
    const body: Record<string, unknown> = {
      assistantId: params.assistantId,
      customer: { number: params.toPhone },
      phoneNumberId: this.phoneNumberId,
    };
    if (params.assistantOverrides?.firstMessage) {
      body.assistantOverrides = { firstMessage: params.assistantOverrides.firstMessage };
    }
    const res = await this.withRetry(() => this.http.post('/call', body));
    const id = (res.data as { id?: string }).id;
    if (!id) throw new Error('VAPI makeOutboundCall: missing id');
    return { callSid: id };
  }

  async getAssistantStatus(assistantId: string): Promise<{ active: boolean; callsToday: number }> {
    const start = new Date();
    start.setHours(0, 0, 0, 0);
    const logs = await this.getCallLogs(assistantId, { dateFrom: start.toISOString(), limit: 100 });
    return { active: true, callsToday: logs.length };
  }

  private mapCallRow(row: unknown): CallLog {
    const r = row as Record<string, unknown>;
    const id = String(r.id ?? r.callSid ?? '');
    return {
      call_sid: id,
      duration: typeof r.duration === 'number' ? r.duration : null,
      started_at: r.startedAt ? String(r.startedAt) : null,
      ended_at: r.endedAt ? String(r.endedAt) : null,
      recording_url: r.recordingUrl ? String(r.recordingUrl) : null,
    };
  }

  private mapCallDetail(row: unknown): CallDetail {
    const base = this.mapCallRow(row);
    const r = row as Record<string, unknown>;
    const msgs = r.messages as unknown[] | undefined;
    const transcript =
      typeof r.transcript === 'string'
        ? r.transcript
        : Array.isArray(msgs)
          ? msgs.map((m) => JSON.stringify(m)).join('\n')
          : '';
    return {
      ...base,
      full_transcript: transcript,
      structured_data: (r.analysis as Record<string, unknown>) ?? undefined,
    };
  }
}
