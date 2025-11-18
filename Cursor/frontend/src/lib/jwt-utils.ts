/**
 * JWT Token Utilities
 * Helper functions for decoding and reading JWT tokens
 */

export interface JWTPayload {
  sub: string;
  email: string;
  vendor_id?: string | null;
  user_type?: string;
  exp?: number;
  iat?: number;
}

/**
 * Decode JWT token without verification
 * Note: This only decodes the payload, it does NOT verify the signature
 * For client-side use only to read token data
 */
export function decodeJWT(token: string): JWTPayload | null {
  try {
    const parts = token.split('.');
    if (parts.length !== 3) {
      return null;
    }

    // Decode base64url encoded payload
    const payload = parts[1];
    const decoded = atob(payload.replace(/-/g, '+').replace(/_/g, '/'));
    return JSON.parse(decoded) as JWTPayload;
  } catch (error) {
    console.error('Failed to decode JWT:', error);
    return null;
  }
}

/**
 * Get JWT token from cookies
 */
export function getTokenFromCookies(): string | null {
  if (typeof document === 'undefined') {
    return null;
  }

  const cookies = document.cookie.split(';');
  for (const cookie of cookies) {
    const [name, value] = cookie.trim().split('=');
    if (name === 'access_token') {
      return decodeURIComponent(value);
    }
  }
  return null;
}

/**
 * Check if user is authenticated
 */
export function isAuthenticated(): boolean {
  const token = getTokenFromCookies();
  if (!token) {
    return false;
  }

  const payload = decodeJWT(token);
  if (!payload) {
    return false;
  }

  // Check if token is expired
  if (payload.exp) {
    const now = Math.floor(Date.now() / 1000);
    if (payload.exp < now) {
      return false;
    }
  }

  return true;
}

/**
 * Get user type from token
 */
export function getUserType(): 'vendor' | 'procurement' | null {
  const token = getTokenFromCookies();
  if (!token) {
    return null;
  }

  const payload = decodeJWT(token);
  if (!payload) {
    return null;
  }

  // Check user_type field, or infer from vendor_id
  if (payload.user_type === 'vendor' || payload.user_type === 'procurement') {
    return payload.user_type;
  }

  // Fallback: infer from vendor_id
  if (payload.vendor_id) {
    return 'vendor';
  }

  return 'procurement';
}

/**
 * Get vendor ID from token
 */
export function getVendorId(): string | null {
  const token = getTokenFromCookies();
  if (!token) {
    return null;
  }

  const payload = decodeJWT(token);
  if (!payload) {
    return null;
  }

  return payload.vendor_id || null;
}

