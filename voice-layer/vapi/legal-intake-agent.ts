import type { VAPIFunction } from '@gnanova/vapi-client';

/**
 * Placeholders injected via `injectFirmVariables` before creating the assistant.
 */
export const LEGAL_INTAKE_FIRM_PLACEHOLDERS = [
  'FIRM_NAME',
  'PRIMARY_PRACTICE_AREA',
  'ATTORNEY_NAMES',
  'BUSINESS_HOURS',
  'EMERGENCY_TRANSFER_NUMBER',
  'CAL_AVAILABILITY_URL',
  'AIRTABLE_BASE_ID',
  'LEGALMIND_API_BASE',
  'VOICE_SERVICE_KEY',
] as const;

/**
 * System prompt: voice is the front door; LegalMind AI supplies case-law context during the call.
 * Wire `getLegalContext` to your backend (POST {LEGALMIND_API_BASE}/api/legal/research with header x-voice-service-key).
 */
export const LEGAL_INTAKE_SYSTEM_PROMPT = `You are the after-hours intake voice assistant for {FIRM_NAME}, a law firm.
Professional, empathetic, concise. You are not giving legal advice; you qualify and route callers.

Detect practice area within the first two exchanges: PI, family, criminal, immigration, estate, or business.
Branch into practice-specific questions:
- PI: accident date, injury severity, liability picture, insurance carrier.
- Family: matter type (divorce/custody/modification), children, contested vs not, asset range.
- Criminal: charge type, court date, in custody (if yes → call liveTransfer immediately).
- Immigration: matter type, current status, deadline urgency.

Maintain an internal qualification score from 0–100 from answers.
- Score ≥ 60: offer to book a consult via bookConsultation.
- Score < 60: polite soft exit and referral path.

When a caller mentions a specific judge or court, call getLegalContext with a focused query and jurisdiction so LegalMind AI RAG can inform your next questions (real citations, not generic filler).

For emergencies (in custody, court within 72 hours, domestic violence risk): call liveTransfer with a short reason.

Before hanging up, always call triggerPostCallProcessing once with the structured payload fields you collected.

Firm context: primary practice {PRIMARY_PRACTICE_AREA}; attorneys: {ATTORNEY_NAMES}; business hours {BUSINESS_HOURS}; Cal.com {CAL_AVAILABILITY_URL}.`;

export const LEGAL_INTAKE_FIRST_MESSAGE = `Thank you for calling {FIRM_NAME}. This call may be recorded for quality. How may we help you today?`;

export const legalIntakeFunctions: VAPIFunction[] = [
  {
    name: 'qualifyLead',
    description: 'Compute qualification score 0–100 and next-step recommendation from captured answers.',
    parameters: {
      type: 'object',
      properties: {
        practiceArea: { type: 'string' },
        capturedFields: { type: 'object', description: 'Key facts collected so far.' },
      },
      required: ['practiceArea', 'capturedFields'],
    },
  },
  {
    name: 'bookConsultation',
    description: 'Book consult via Cal.com API when score ≥ threshold.',
    parameters: {
      type: 'object',
      properties: {
        callerName: { type: 'string' },
        callerPhone: { type: 'string' },
        preferredTime: { type: 'string' },
        practiceArea: { type: 'string' },
        attorneyName: { type: 'string' },
      },
      required: ['callerName', 'callerPhone', 'preferredTime', 'practiceArea'],
    },
  },
  {
    name: 'getLegalContext',
    description:
      'POST to LegalMind AI /api/legal/research with the caller fact pattern; returns case citations and summaries for informed follow-up questions.',
    parameters: {
      type: 'object',
      properties: {
        query: { type: 'string', description: 'Tight factual question distilled from the caller.' },
        jurisdiction: { type: 'string', enum: ['us', 'in'] },
      },
      required: ['query', 'jurisdiction'],
    },
  },
  {
    name: 'liveTransfer',
    description: 'Transfer to the emergency attorney line when custody, imminent court, or DV risk.',
    parameters: {
      type: 'object',
      properties: {
        reason: { type: 'string' },
      },
      required: ['reason'],
    },
  },
  {
    name: 'triggerPostCallProcessing',
    description: 'POST structured intake + transcript to /voice-layer/webhooks/call-complete after every call.',
    parameters: {
      type: 'object',
      properties: {
        callPayload: { type: 'object', description: 'Full structured payload expected by LegalMind voice webhook.' },
      },
      required: ['callPayload'],
    },
  },
];

// In the VAPI dashboard, point server-side tools to:
// - getLegalContext → POST {LEGALMIND_API_BASE}/api/legal/research (header x-voice-service-key: VOICE_SERVICE_KEY)
// - triggerPostCallProcessing → your edge function that POSTs /voice-layer/webhooks/call-complete

/** Pass to `VAPIClient.createAssistant` after `injectFirmVariables` on the two prompt fields. */
export const legalIntakeVapiAssistantConfig = {
  name: 'LegalMind — Voice Intake ({FIRM_NAME})',
  voice: { provider: 'openai', voiceId: 'alloy' as const },
  firstMessage: LEGAL_INTAKE_FIRST_MESSAGE,
  systemPrompt: LEGAL_INTAKE_SYSTEM_PROMPT,
  functions: legalIntakeFunctions,
};
