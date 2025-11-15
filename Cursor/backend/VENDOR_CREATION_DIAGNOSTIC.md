# Vendor Creation Diagnostic Guide

## ✅ What Was Fixed

### 1. **Enhanced Error Messages** ✅
- **Frontend**: Now shows detailed error messages instead of generic "Failed to create vendor request"
- **Backend**: Better error logging with full tracebacks
- **Health Check**: Added `/api/health/agno` endpoint to check AGNO initialization status

### 2. **Improved Error Handling** ✅
- Frontend now logs full error details to console for debugging
- Backend lifespan function handles AGNO initialization failures gracefully
- Better error context for common issues (AGNO not initialized, server errors, etc.)

## 🔍 Diagnostic Steps

### Step 1: Check AGNO Health
Visit or call the AGNO health check endpoint:
```bash
curl http://localhost:8001/api/health/agno
```

**Expected Response (Healthy)**:
```json
{
  "status": "healthy",
  "agno_runtime": "initialized",
  "orchestrator": "available",
  "vendor_intake": "available",
  "message": "All AGNO agents are initialized and ready"
}
```

**If Unhealthy**:
```json
{
  "status": "unhealthy",
  "agno_runtime": "not_initialized",
  "error": "AGNO runtime not initialized",
  "message": "AGNO runtime failed to initialize. Check server logs for details."
}
```

### Step 2: Check Backend Logs
Look for these messages in your backend server logs:

**✅ Success**:
```
AGNO storage initialized with Azure Cosmos DB NoSQL (SQL API)
All AGNO agents initialized successfully with memory features
AGNO AgentOS initialized successfully
```

**❌ Failure**:
```
CRITICAL: Failed to initialize AGNO runtime: <error message>
The application will start, but vendor creation will fail until AGNO is initialized.
```

### Step 3: Check Browser Console
Open your browser's developer console (F12) and look for error messages when submitting the vendor form. The frontend now logs detailed error information.

## 🚨 Common Issues and Solutions

### Issue 1: "AGNO runtime not initialized"
**Symptoms**: 
- Health check shows `"agno_runtime": "not_initialized"`
- Frontend shows: "Backend initialization error: AGNO agents are not initialized"

**Solution**:
1. **Restart your backend server**:
   ```bash
   # Stop the current server (Ctrl+C)
   # Then restart:
   uvicorn app.main:app --reload --port 8001
   ```

2. **Check backend logs** for initialization errors:
   - Cosmos DB connection issues
   - Missing environment variables
   - Import errors

3. **Verify environment variables**:
   ```bash
   # Check that these are set in your .env file:
   COSMOS_ENDPOINT=...
   COSMOS_KEY=...
   COSMOS_DATABASE=...
   ```

### Issue 2: "Failed to create vendor request" (Generic Error)
**Symptoms**:
- Frontend shows generic error message
- No specific error details

**Solution**:
1. **Check browser console** (F12 → Console tab) for detailed error logs
2. **Check backend logs** for the full error traceback
3. **Verify the error message** - it should now show more details

### Issue 3: Test Script Works But Frontend Doesn't
**Symptoms**:
- `test_vendor_creation.py` succeeds
- Frontend form submission fails

**Solution**:
1. **Restart backend server** - The test script initializes AGNO runtime, but the FastAPI app might not have initialized it on startup
2. **Check if backend server was started before AGNO initialization code was added**
3. **Verify the backend server logs show AGNO initialization**

## 🎯 Next Steps

1. **Restart your backend server**:
   ```bash
   cd C:\Users\rgunde\OneDrive\hack-2025\Cursor\backend
   uvicorn app.main:app --reload --port 8001
   ```

2. **Check AGNO health**:
   - Visit: `http://localhost:8001/api/health/agno`
   - Or use curl: `curl http://localhost:8001/api/health/agno`

3. **Try creating a vendor again**:
   - Go to the "Request New Vendor" page
   - Fill in the form
   - Submit and check the error message (should now be more detailed)
   - Check browser console (F12) for full error details

4. **If still failing**:
   - Share the error message from the frontend
   - Share the backend logs showing the error
   - Share the output from `/api/health/agno`

## 📝 Testing Checklist

- [ ] Backend server starts without errors
- [ ] Backend logs show "AGNO AgentOS initialized successfully"
- [ ] `/api/health/agno` returns `"status": "healthy"`
- [ ] Frontend can successfully create a vendor
- [ ] Error messages are detailed and helpful (if errors occur)

## 🔧 Debug Commands

```bash
# Check AGNO health
curl http://localhost:8001/api/health/agno

# Check general health
curl http://localhost:8001/api/health

# Check readiness (database connection)
curl http://localhost:8001/api/health/ready

# Run test script
cd C:\Users\rgunde\OneDrive\hack-2025\Cursor\backend
.venv\Scripts\python.exe test_vendor_creation.py
```

