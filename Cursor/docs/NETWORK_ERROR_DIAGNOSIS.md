# Network Error Diagnosis & Fix

## 🔍 Root Cause

**The backend server is not running!** Both ports 8000 and 8001 are not accessible, which is why you're getting a "Network Error" in the frontend.

## ✅ Solution

### Step 1: Start the Backend Server

Open a **new PowerShell terminal** and run:

```powershell
# Navigate to backend directory
cd C:\Users\rgunde\OneDrive\hack-2025\Cursor\backend

# Activate virtual environment
.venv\Scripts\activate

# Start the backend server on port 8001
uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

**Expected Output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8001 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Starting Intelligent Vendor Onboarding System
INFO:     AGNO AgentOS initialized successfully
INFO:     Application startup complete.
```

### Step 2: Verify Backend is Running

In a **new PowerShell terminal**, test the backend:

```powershell
# Test health endpoint
Invoke-WebRequest -Uri "http://localhost:8001/api/health" -UseBasicParsing

# Test AGNO health endpoint
Invoke-WebRequest -Uri "http://localhost:8001/api/health/agno" -UseBasicParsing
```

You should see JSON responses indicating the backend is healthy.

### Step 3: Restart Frontend (if needed)

If you haven't restarted the frontend after the port change:

1. **Stop** the frontend server (Ctrl+C in the frontend terminal)
2. **Restart** it:
   ```powershell
   cd C:\Users\rgunde\OneDrive\hack-2025\Cursor\frontend
   npm run dev
   ```

### Step 4: Test Vendor Creation

1. Open your browser: `http://localhost:3000`
2. Navigate to "Request New Vendor"
3. Fill in the form and click "Send Invitation"
4. The error should now show more details if there are any issues

## 🔧 Frontend Configuration

The frontend is configured to use `http://localhost:8001` by default (as set in `frontend/src/lib/api-client.ts`).

If you want to override this, create `frontend/.env.local`:

```ini
NEXT_PUBLIC_API_BASE_URL=http://localhost:8001
```

Then restart the frontend server.

## 📋 Checklist

- [ ] Backend server is running on port 8001
- [ ] Backend health endpoint responds: `http://localhost:8001/api/health`
- [ ] Frontend is running on port 3000
- [ ] Frontend can connect to backend (no "Network Error")

## 🐛 If Still Getting Network Error

1. **Check browser console** (F12 → Console tab) for detailed error messages
2. **Check backend terminal** for any error logs
3. **Verify ports**:
   - Backend: `http://localhost:8001`
   - Frontend: `http://localhost:3000`
4. **Check firewall** - Windows Firewall might be blocking the connection
5. **Try different browser** - Sometimes browser extensions can interfere

## 💡 Quick Test

Open these URLs in your browser to verify:

- ✅ Backend Health: http://localhost:8001/api/health
- ✅ Backend AGNO Health: http://localhost:8001/api/health/agno
- ✅ Backend API Docs: http://localhost:8001/docs
- ✅ Frontend: http://localhost:3000

If the backend URLs don't work, the backend isn't running. Start it using Step 1 above.

