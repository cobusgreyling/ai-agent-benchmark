export interface AuthToken {
  userId: string;
  expiresAt: string; // ISO 8601 date string, always in UTC
  scopes: string[];
}

/**
 * Checks whether the given auth token has expired.
 *
 * BUG: Uses `new Date()` which returns local time, then compares it
 * against the UTC expiration timestamp. In timezones ahead of UTC this
 * can cause tokens to appear expired early; in timezones behind UTC
 * tokens may be accepted after they should have expired.
 */
export function isTokenExpired(token: { expiresAt: string }): boolean {
  const now = new Date();
  const expiry = new Date(token.expiresAt);
  return now.getTime() > expiry.getTime();
}

/**
 * Returns the number of seconds remaining before the token expires.
 * Returns 0 if the token is already expired.
 *
 * BUG: Same local-time issue — uses `new Date()` instead of a
 * UTC-anchored timestamp.
 */
export function tokenTTL(token: { expiresAt: string }): number {
  const now = new Date();
  const expiry = new Date(token.expiresAt);
  const remaining = expiry.getTime() - now.getTime();
  return remaining > 0 ? Math.floor(remaining / 1000) : 0;
}

/**
 * Validates a token: checks structure, expiry, and required scopes.
 */
export function validateToken(
  token: AuthToken,
  requiredScopes: string[] = []
): { valid: boolean; reason?: string } {
  if (!token.expiresAt) {
    return { valid: false, reason: "missing expiresAt" };
  }

  if (isTokenExpired(token)) {
    return { valid: false, reason: "token expired" };
  }

  const missingScopes = requiredScopes.filter(
    (s) => !token.scopes.includes(s)
  );
  if (missingScopes.length > 0) {
    return {
      valid: false,
      reason: `missing scopes: ${missingScopes.join(", ")}`,
    };
  }

  return { valid: true };
}
