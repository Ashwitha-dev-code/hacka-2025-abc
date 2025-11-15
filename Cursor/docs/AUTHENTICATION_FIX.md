# Authentication & Cookie Fix

## ✅ Issues Fixed

### 1. **Cookie Secure Flag Issue** ✅
**Problem**: Cookies were set with `secure=True`, which only works over HTTPS. Since we're running on localhost (HTTP), cookies weren't being set, causing authentication failures.

**Solution**: Updated cookie settings to be environment-aware:
- **Development**: `secure=False`, `samesite="lax"` (works with HTTP/localhost)
- **Production**: `secure=True`, `samesite="strict"` (secure for HTTPS)

**Files Changed**:
- `backend/app/routers/auth.py` - Updated cookie settings in:
  - `verify_otp()` endpoint
  - `refresh_access_token()` endpoint

## 🔍 Current Issues

### Issue 1: OTP Sending Failure
**Symptom**: "Failed to send OTP. Please try again." when trying to log in to procurement portal

**Possible Causes**:
1. **SMTP Configuration**: Email service might be failing
2. **Rate Limiting**: Too many OTP requests
3. **Email Service Error**: SMTP connection or authentication issue

**Debugging Steps**:
1. Check backend terminal logs for error messages when OTP is sent
2. Verify SMTP credentials in `.env` file
3. Check if email is being sent successfully

### Issue 2: Business Details Submission Failure
**Symptom**: Form submission fails when trying to save business details

**Root Cause**: User is not authenticated (no access_token cookie)

**Why**: The business details endpoint requires authentication via `get_current_vendor()` dependency, which checks for `access_token` cookie. Since cookies weren't being set (due to secure flag), authentication fails.

**Solution**: After fixing cookies, user needs to:
1. Log in via procurement portal (send OTP → verify OTP)
2. This will set the access_token cookie
3. Then business details submission will work

## 🚀 Required Actions

### Step 1: Restart Backend Server
**IMPORTANT**: Restart the backend server to apply cookie fixes:

```powershell
# In your backend terminal, press Ctrl+C to stop
# Then restart:
cd C:\Users\rgunde\OneDrive\hack-2025\Cursor\backend
.venv\Scripts\activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

### Step 2: Clear Browser Cookies
Clear existing cookies that might be invalid:

1. Open browser DevTools (F12)
2. Go to Application tab → Cookies → `http://localhost:3000`
3. Delete all cookies
4. Or use incognito/private browsing mode

### Step 3: Test OTP Flow

**For Procurement Portal Login**:
1. Go to `http://localhost:3000/auth/login`
2. Enter email: `rgunde@evoketechnologies.com`
3. Click "Send Verification Code"
4. Check backend terminal for any errors
5. Check email inbox for OTP

**If OTP Still Fails**:
- Check backend terminal logs for detailed error
- Verify SMTP settings in `.env`:
  - `SMTP_SERVER=mail.smtp2go.com`
  - `SMTP_PORT=2525`
  - `SMTP_USERNAME=Hackathon 4.0`
  - `SMTP_PASSWORD=cOPHv3N2WZP4FAmE`
  - `SMTP_FROM_EMAIL=gunderichardson@gmail.com`

### Step 4: Test Business Details Submission

**After Successful Login**:
1. Complete OTP verification (this sets cookies)
2. Navigate to vendor onboarding page
3. Fill in business details form
4. Upload PDF document
5. Click "Save & Continue"
6. Should now work with authentication cookies set

## 🔧 Troubleshooting

### OTP Not Sending

**Check Backend Logs**:
Look for error messages like:
- `Failed to send email to...`
- `SMTP authentication failed`
- `Connection refused`

**Common Fixes**:
1. **SMTP Credentials**: Verify `.env` has correct SMTP settings
2. **SMTP2GO Sender Verification**: Ensure `SMTP_FROM_EMAIL` is verified in SMTP2GO
3. **Rate Limiting**: Wait 1 hour if rate limit exceeded (5 requests/hour per email)

### Cookies Not Being Set

**Check Browser Console** (F12 → Console):
- Look for cookie-related warnings
- Check Application tab → Cookies → verify cookies exist after login

**If Cookies Still Not Set**:
1. Verify backend is running on port 8001
2. Check CORS headers in Network tab
3. Ensure `withCredentials: true` in API client (already configured)

### Business Details Still Failing

**Check Authentication**:
1. Open browser DevTools → Application → Cookies
2. Verify `access_token` cookie exists
3. If missing, re-authenticate (send OTP → verify OTP)

**Check Backend Logs**:
Look for:
- `Not authenticated` errors
- `Invalid or expired token` errors
- Cookie-related errors

## 📝 Testing Checklist

After restarting backend:

- [ ] Backend restarted successfully
- [ ] OTP can be sent (check email inbox)
- [ ] OTP verification sets cookies (check DevTools → Cookies)
- [ ] Business details form submission works
- [ ] No 401 Unauthorized errors in backend logs

## 🎯 Expected Behavior

**After Fix**:
1. **OTP Sending**: Should receive email with 6-digit code
2. **OTP Verification**: Should set `access_token` and `refresh_token` cookies
3. **Business Details**: Should submit successfully with authentication
4. **No More 401 Errors**: Authentication should work properly

## ⚠️ Important Notes

- **Cookies are now environment-aware**: Development uses `secure=False`, production uses `secure=True`
- **Clear browser cache**: Old cookies might interfere
- **Check backend logs**: Always check terminal for detailed error messages
- **SMTP Configuration**: Ensure SMTP2GO sender email is verified

