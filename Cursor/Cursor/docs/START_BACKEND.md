# 🚀 Start Backend Server - Quick Guide

## ⚠️ Current Issue
**Backend server is not running** - that's why you're getting "Network Error" in the frontend.

## ✅ Solution: Start the Backend Server

### Step 1: Open PowerShell Terminal
Open a **new PowerShell terminal** (keep your frontend terminal running).

### Step 2: Navigate to Backend Directory
```powershell
cd C:\Users\rgunde\OneDrive\hack-2025\Cursor\backend
```

### Step 3: Activate Virtual Environment
```powershell
.venv\Scripts\activate
```

**Expected**: You should see `(.venv)` at the beginning of your prompt.

### Step 4: Start Backend Server on Port 8001
```powershell
uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

**Expected Output**:
```
INFO:     Uvicorn running on http://0.0.0.0:8001 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Starting Intelligent Vendor Onboarding System
INFO:     Environment: development
INFO:     AGNO AgentOS initialized successfully
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8001 (Press CTRL+C to quit)
```

## ✅ Verify Backend is Running

### Test 1: Health Check
In a **new PowerShell terminal**, run:
```powershell
curl http://localhost:8001/api/health
```

**Expected Response**:
```json
{"status":"healthy","service":"vendor-onboarding-api","version":"1.0.0"}
```

### Test 2: AGNO Health Check
```powershell
curl http://localhost:8001/api/health/agno
```

**Expected Response**:
```json
{
  "status": "healthy",
  "agno_runtime": "initialized",
  "orchestrator": "available",
  "vendor_intake": "available",
  "message": "All AGNO agents are initialized and ready"
}
```

## 🎯 After Backend Starts

1. **Keep the backend terminal open** - don't close it!
2. **Go back to your frontend** - it should now be able to connect
3. **Try creating a vendor request again** - the "Network Error" should be gone

## 📝 Important Notes

- **Backend runs on port 8001** (as configured in frontend)
- **Frontend runs on port 3000** (default Next.js port)
- **Keep both terminals open** while developing
- **Press Ctrl+C** in the backend terminal to stop the server

## 🔧 Troubleshooting

### Issue: "Port 8001 already in use"
**Solution**: Kill the process using port 8001:
```powershell
# Find process using port 8001
netstat -ano | findstr :8001

# Kill the process (replace PID with the number from above)
taskkill /PID <PID> /F
```

### Issue: "Module not found" errors
**Solution**: Install dependencies:
```powershell
cd backend
.venv\Scripts\activate
pip install -r requirements.txt
```

### Issue: "AGNO runtime not initialized"
**Solution**: Check your `.env` file has all required Azure Cosmos DB settings:
- `COSMOS_ENDPOINT`
- `COSMOS_KEY`
- `COSMOS_DATABASE`

## ✅ Success Checklist

After starting the backend:
- [ ] Backend terminal shows "Uvicorn running on http://0.0.0.0:8001"
- [ ] Health check returns `{"status":"healthy"}`
- [ ] AGNO health check shows agents are initialized
- [ ] Frontend can now create vendor requests without "Network Error"

