/**
 * Validates `x-gnanova-secret` on incoming webhook requests (headers object or Fetch Request).
 */
export function validateVAPIWebhook(
  req: { headers: { get(name: string): string | null } },
  secret: string
): boolean {
  if (!secret) return false;
  const header = req.headers.get('x-gnanova-secret') ?? req.headers.get('X-Gnanova-Secret');
  return Boolean(header && header === secret);
}
