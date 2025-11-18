# Network Error Fix - Port Mismatch

## ✅ What Was Fixed

### **Port Mismatch Issue** ✅
- **Problem**: Frontend was trying to connect to `http://localhost:8000` but backend runs on port `8001`
- **Solution**: Updated `frontend/src/lib/api-client.ts` to use port `8001` as default

## 🔧 Changes Made

**File**: `frontend/src/lib/api-client.ts`
- Changed default API base URL from `http://localhost:8000` to `http://localhost:8001`
- Added comments explaining how to override with environment variable

## 🚀 Next Steps

1. **Restart your frontend development server**:
   ```bash
   # Stop current server (Ctrl+C)
   # Then restart:
   cd C:\Users\rgunde\OneDrive\hack-2025\Cursor\frontend
   npm run dev
   ```

2. **Verify backend is running on port 8001**:
   - Check your backend terminal - it should show: `Uvicorn running on http://0.0.0.0:8001`
   - Or visit: `http://localhost:8001/api/health/agno` (should return healthy status)

3. **Test vendor creation again**:
   - Go to "Request New Vendor" page
   - Fill in the form
   - Click "Send Invitation"
   - Should now work without "Network Error"

## 🔍 Optional: Environment Variable Override

If you want to use a different backend URL, create `frontend/.env.local`:

```env
NEXT_PUBLIC_API_BASE_URL=http://localhost:8001
```

Or if your backend runs on a different port:
```env
NEXT_PUBLIC_API_BASE_URL=http://localhost:YOUR_PORT
```

## ✅ Verification Checklist

- [ ] Frontend dev server restarted
- [ ] Backend running on port 8001
- [ ] AGNO health check returns healthy: `http://localhost:8001/api/health/agno`
- [ ] Vendor creation form works without "Network Error"
- [ ] Browser console (F12) shows no connection errors

## 🐛 If Still Not Working

1. **Check browser console** (F12 → Console):
   - Look for any CORS errors
   - Check for connection refused errors
   - Verify the API URL being called

2. **Check backend logs**:
   - Look for incoming requests
   - Check for CORS errors
   - Verify AGNO initialization

3. **Verify ports**:
   - Backend: `http://localhost:8001/api/health` should work
   - Frontend: Check Network tab in browser DevTools to see what URL is being called

4. **Check CORS**:
   - Backend CORS allows: `http://localhost:3000` (default frontend port)
   - If frontend runs on different port, update `FRONTEND_URL` in backend `.env`

