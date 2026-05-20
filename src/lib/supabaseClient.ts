import { createClient, type SupabaseClient } from '@supabase/supabase-js';

const url = import.meta.env.VITE_SUPABASE_URL as string | undefined;
const anonKey = import.meta.env.VITE_SUPABASE_ANON_KEY as string | undefined;

/**
 * Browser Supabase client (anon key). Configure RLS on `leads` / `appointments` for the firm.
 * If env vars are missing, consumers should show a setup message instead of calling.
 */
export const supabase: SupabaseClient | null =
  url && anonKey ? createClient(url, anonKey, { auth: { persistSession: true } }) : null;

export function isSupabaseConfigured(): boolean {
  return Boolean(supabase);
}
