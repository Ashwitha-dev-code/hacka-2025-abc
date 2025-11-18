# Admin Authentication Setup

## Overview

This document explains how to configure admin email whitelist and how the admin authentication system works.

## Configuration

### Environment Variable

Add the following environment variable to your `.env` file in the backend directory:

```bash
ADMIN_EMAILS=admin@company.com,procurement@company.com,manager@company.com
```

**Format**: Comma-separated list of admin email addresses (case-insensitive)

**Example**:
```bash
ADMIN_EMAILS=admin@example.com,procurement@example.com,john.doe@example.com
```

### How It Works

1. **Admin Email Whitelist**: Admin emails are configured via the `ADMIN_EMAILS` environment variable
2. **User Type Detection**: The system checks admin whitelist FIRST before checking vendor records
3. **Authentication Flow**:
   - Admin users can use OTP authentication
   - Admin users are redirected to `/procurement/dashboard` after login
   - Admin users never have `vendor_id` in their JWT tokens
   - Admin users cannot access vendor onboarding forms

## User Flows

### Admin Login Flow

1. Admin visits home page → clicks "Admin Dashboard" or "Procurement Login"
2. Redirected to `/auth/login?returnUrl=/procurement/dashboard`
3. Enters email (from admin whitelist)
4. Chooses OTP authentication (password login not yet supported for admins)
5. After successful auth → Backend checks admin whitelist → Sets `user_type="procurement"`
6. Frontend receives `user_type="procurement"` → Redirects to `/procurement/dashboard`
7. Admin sees dashboard with all vendor details

### Vendor Login Flow (Unchanged)

1. Vendor receives email with token link: `/auth/login?token=<onboarding_token>`
2. Clicks link → Login page with token
3. Enters email → OTP verification
4. Backend checks vendor records → Sets `user_type="vendor"`, `vendor_id` present
5. Frontend receives `user_type="vendor"` → Redirects to `/vendor/onboard/<token>`
6. Vendor sees Business Details form

## Key Changes

### Backend Changes

1. **`Cursor/backend/app/core/config.py`**:
   - Added `ADMIN_EMAILS` setting
   - Added `is_admin_email()` helper function

2. **`Cursor/backend/app/agents/authentication.py`**:
   - Updated `verify_otp_and_generate_tokens()` to check admin whitelist first
   - Updated `verify_password_and_generate_tokens()` to prevent admin password login (admins use OTP)

3. **`Cursor/backend/app/routers/auth.py`**:
   - Updated `/send-otp` to ignore vendor tokens for admin users
   - Updated `/verify-otp` to ignore vendor tokens for admin users
   - Updated `/login-password` to ignore vendor tokens for admin users

### Frontend Changes

1. **`Cursor/frontend/src/app/auth/login/page.tsx`**:
   - Updated redirect logic: Procurement users ALWAYS go to dashboard (ignore tokens)
   - Procurement users redirect to `returnUrl` or `/procurement/dashboard`

2. **`Cursor/frontend/src/app/vendor/onboard/[token]/page.tsx`**:
   - Added check to redirect procurement users to dashboard
   - Prevents admins from accessing vendor onboarding forms

## Testing Checklist

- [ ] Admin email whitelist configured in `.env`
- [ ] Admin login with OTP redirects to dashboard
- [ ] Admin cannot access vendor onboarding form (redirected)
- [ ] Vendor login with token redirects to onboarding form
- [ ] Vendor without token cannot access dashboard
- [ ] Email not in whitelist and not vendor → treated as procurement (for now)
- [ ] Admin dashboard shows all vendor details correctly

## Notes

- **Password Login for Admins**: Currently not supported. Admins should use OTP authentication. Password login can be added later if needed.
- **Email Not in Whitelist**: If an email is not in the admin whitelist and not found in vendor records, it's treated as "procurement" by default. This allows flexibility but may need refinement based on your security requirements.

