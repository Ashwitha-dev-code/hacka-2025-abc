import { NextResponse } from 'next/server';
import type { NextRequest } from 'next/server';

/**
 * Middleware to protect procurement routes
 * Checks for authentication cookie and redirects to login if not authenticated
 */
export function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl;

  // Protect procurement routes
  if (pathname.startsWith('/procurement')) {
    const accessToken = request.cookies.get('access_token');

    // If no access token, redirect to admin login
    if (!accessToken) {
      const loginUrl = new URL('/auth/admin/login', request.url);
      return NextResponse.redirect(loginUrl);
    }

    // Token exists, allow request to proceed
    // Note: Token validity is checked on the backend and in the page component
    return NextResponse.next();
  }

  // Allow all other routes
  return NextResponse.next();
}

// Configure which routes this middleware runs on
export const config = {
  matcher: [
    /*
     * Match all request paths except for the ones starting with:
     * - api (API routes)
     * - _next/static (static files)
     * - _next/image (image optimization files)
     * - favicon.ico (favicon file)
     * - public files (public folder)
     */
    '/((?!api|_next/static|_next/image|favicon.ico|.*\\.(?:svg|png|jpg|jpeg|gif|webp)$).*)',
  ],
};

