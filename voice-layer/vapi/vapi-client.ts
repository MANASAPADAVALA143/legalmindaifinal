/**
 * Re-export shared client for LegalMind voice deployments.
 * Configure `VAPI_API_KEY` and `VAPI_PHONE_NUMBER_ID` in your server or edge function env.
 */
export { default as VAPIClient, injectFirmVariables, validateVAPIWebhook } from '@gnanova/vapi-client';
export type { CallDetail, CallLog, VAPIFunction } from '@gnanova/vapi-client';
