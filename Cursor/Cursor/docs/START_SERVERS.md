# 🚀 Start Servers - Fix Errors & Run System

## ⚡ Quick Fix & Start (5 minutes)

### Step 1: Fix Configuration Files
```powershell
# From project root - Run this PowerShell script
powershell -ExecutionPolicy Bypass -File FIX_NOW.ps1
```

This will:
- ✅ Copy `env.md` to `backend/.env`
- ✅ Create `frontend/.env.local`
- ✅ Verify both files exist

**OR** manually:
```powershell
# Manual fix
Copy-Item "env.md" "backend\.env" -Force
@"
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
NEXT_PUBLIC_ENVIRONMENT=development
"@ | Out-File -FilePath "frontend\.env.local" -Encoding UTF8 -Force
```

---

### Step 2: Start Backend

```powershell
# Open PowerShell Terminal 1
cd backend

# Activate virtual environment (if not already activated)
.venv\Scripts\activate

# Start server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Expected Output**:
```
INFO: Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO: Starting Intelligent Vendor Onboarding System
INFO: Environment: development
INFO: AGNO AgentOS initialized successfully
INFO: Application startup complete.
```

**Backend is ready at**: http://localhost:8000  
**API Docs**: http://localhost:8000/docs

---

### Step 3: Start Frontend

```powershell
# Open PowerShell Terminal 2 (NEW terminal)
cd frontend

# Install dependencies (if not done)
npm install

# Start development server
npm run dev
```

**Expected Output**:
```
▲ Next.js 14.2.33
- Local:        http://localhost:3000

✓ Ready in 2.5s
```

**Frontend is ready at**: http://localhost:3000

---

## ✅ Verify It Works

### Test 1: Backend Health
```powershell
# In PowerShell Terminal 3 (NEW terminal)
curl http://localhost:8000/api/health
```

**Expected**:
```json
{"status":"healthy","service":"vendor-onboarding-api","version":"1.0.0"}
```

✅ **If you see this, backend is working!**

### Test 2: Frontend Page
Open browser: http://localhost:3000

**Expected**: Landing page with two cards (Procurement Team & Vendor Portal)

✅ **If you see this, frontend is working!**

### Test 3: API Documentation
Open browser: http://localhost:8000/docs

**Expected**: Interactive Swagger UI showing all 18 API endpoints

✅ **If you see this, everything is perfect!**

---

## 🐛 If Errors Persist

### Error: "Field required" in backend

**Diagnosis**:
```powershell
# Check if .env exists in backend directory
Test-Path "backend\.env"
```

If `False`:
```powershell
Copy-Item "env.md" "backend\.env" -Force
```

**Verify .env content**:
```powershell
Get-Content "backend\.env" | Select-Object -First 5
```

Should show:
```
# === CRITICAL: NO HARDCODED VALUES ===

# Azure Cosmos DB
COSMOS_ENDPOINT=https://techtribe-cosmosdb.documents.azure.com:443/
...
```

---

### Error: "Invalid rewrite found" in frontend

**Diagnosis**:
```powershell
# Check if .env.local exists in frontend directory
Test-Path "frontend\.env.local"
```

If `False`:
```powershell
cd frontend
"NEXT_PUBLIC_API_BASE_URL=http://localhost:8000" | Out-File ".env.local" -Encoding UTF8
```

**Verify content**:
```powershell
Get-Content "frontend\.env.local"
```

Should show:
```
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

---

## 📋 Full Diagnostic Checklist

Run these commands to diagnose issues:

```powershell
# 1. Check Python version (need 3.11+)
python --version

# 2. Check if venv is activated
where python
# Should show path inside .venv directory

# 3. Check if .env files exist
Test-Path "backend\.env"      # Should be True
Test-Path "frontend\.env.local"  # Should be True

# 4. Check if dependencies installed
cd backend
pip list | Select-String "fastapi|agno|azure"

cd ../frontend
npm list --depth=0 | Select-String "next|react"

# 5. Check if ports are free
netstat -ano | Select-String "8000|3000"
# If ports are in use, use different ports
```

---

## 🎯 Once Both Servers Are Running

### Explore the System:

1. **Landing Page**: http://localhost:3000
   - Two portals: Procurement & Vendor

2. **API Documentation**: http://localhost:8000/docs
   - Try out endpoints directly in browser
   - See all request/response schemas

3. **Procurement Dashboard**: http://localhost:3000/procurement/dashboard
   - Will be empty initially
   - Try creating a vendor request

4. **Vendor Request Form**: http://localhost:3000/procurement/request-vendor
   - Fill in vendor details
   - Submit to send invitation

5. **Auth/Login**: http://localhost:3000/auth/login
   - Test OTP flow
   - Enter email, receive OTP, verify

---

## 🔧 Advanced Troubleshooting

### Backend won't start even with .env

**Check pydantic-settings version**:
```powershell
pip show pydantic-settings
```

If version mismatch:
```powershell
pip install pydantic-settings --upgrade
```

### Frontend Next.js errors

**Clear cache and reinstall**:
```powershell
cd frontend
Remove-Item -Recurse -Force node_modules, .next
npm install
npm run dev
```

### AGNO import errors

**Reinstall AGNO**:
```powershell
cd backend
pip uninstall agno
pip install agno
```

---

## 🎉 Success Indicators

When everything works correctly, you'll see:

### Backend Terminal:
```
✓ Settings loaded from .env
✓ Cosmos DB configured
✓ Azure OpenAI configured
✓ AGNO runtime initialized
✓ Application startup complete
✓ Uvicorn running on http://0.0.0.0:8000
```

### Frontend Terminal:
```
✓ Ready in 2-3s
✓ Local: http://localhost:3000
```

### Browser (http://localhost:3000):
- Clean landing page
- No console errors
- Navigation works

### Browser (http://localhost:8000/docs):
- Swagger UI loads
- All endpoints visible
- Can try them out

---

## 🚀 Your Next Actions

Once both servers run successfully:

1. **Explore API Docs**: http://localhost:8000/docs
   - Try the `/api/health` endpoint
   - Explore other endpoints

2. **Test Procurement Flow**:
   - Go to dashboard
   - Create vendor request
   - Check backend logs for email sending

3. **Test Vendor Flow**:
   - Request OTP
   - Verify OTP
   - Start onboarding

4. **Review Documentation**:
   - `README.md` - Overview
   - `docs/VIBE_CODING_LOG.md` - AI development evidence
   - `docs/ARCHITECTURE.md` - System design

5. **Prepare for Deployment**:
   - Follow `docs/DEPLOYMENT.md`
   - Deploy to Azure Web App
   - Deploy frontend to Vercel

---

## 📞 Still Stuck?

**Check these files**:
1. `TROUBLESHOOTING.md` - Detailed error fixes
2. `ERRORS_FIXED.md` - Specific errors resolved
3. `QUICKSTART.md` - Complete setup guide

**Run diagnostic**:
```powershell
# From project root
Get-ChildItem -Recurse -Include .env,.env.local | Select-Object FullName
```

Should show:
```
backend\.env
frontend\.env.local
```

If not, files are missing - run `FIX_NOW.ps1` again.

---

**TL;DR - Two Commands to Fix Everything**:
```powershell
Copy-Item "env.md" "backend\.env" -Force
"NEXT_PUBLIC_API_BASE_URL=http://localhost:8000" | Out-File "frontend\.env.local" -Encoding UTF8
```

Then start servers as shown above. ✅

**You've got this!** 🚀

