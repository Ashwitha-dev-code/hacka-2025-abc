# Troubleshooting Guide - Quick Fixes

## Issue 1: Backend - .env File Not Found ❌

### Error Message:
```
pydantic_core._pydantic_core.ValidationError: 9 validation errors for Settings
COSMOS_ENDPOINT
  Field required [type=missing, input_value={}, input_type=dict]
```

### Root Cause:
The `.env` file exists at the project root (`env.md`), but the backend is looking for it in the `backend/` directory.

### Fix (Choose One):

#### Option A: Copy .env to backend directory (RECOMMENDED)
```powershell
# In PowerShell from project root
Copy-Item ".\env.md" ".\backend\.env"
```

OR manually:
1. Open `env.md` in the project root
2. Copy all contents
3. Create new file: `backend/.env`
4. Paste contents
5. Save

#### Option B: Create .env from env.md content

I already created `backend/.env` with the correct content, but it might be blocked. Let me create a simpler approach:

**Windows PowerShell Commands**:
```powershell
# Navigate to backend directory
cd backend

# Check if .env exists
if (!(Test-Path ".env")) {
    Write-Host ".env file not found! Creating from project root..."
    Copy-Item "../env.md" ".env"
}

# Verify .env file
Get-Content .env | Select-Object -First 5
```

### Verify Fix:
```powershell
cd backend
uvicorn app.main:app --reload
```

Expected: Backend should start successfully on http://0.0.0.0:8000

---

## Issue 2: Frontend - API URL Undefined ❌

### Error Message:
```
`destination` does not start with `/`, `http://`, or `https://` for route {"source":"/api/:path*","destination":"undefined/api/:path*"}
```

### Root Cause:
Missing `.env.local` file in frontend directory.

### Fix:

**Windows PowerShell Commands**:
```powershell
# Navigate to frontend directory
cd frontend

# Create .env.local file
@"
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
NEXT_PUBLIC_ENVIRONMENT=development
"@ | Out-File -FilePath ".env.local" -Encoding UTF8

# Verify file created
Get-Content .env.local
```

### Verify Fix:
```powershell
cd frontend
npm run dev
```

Expected: Frontend should start successfully on http://localhost:3000

---

## Issue 3: npm start command not working

### Error:
```
'next' is not recognized as an internal or external command
```

### Fix:
Use `npm run dev` instead of `npm start`:

```powershell
cd frontend
npm install  # If not already done
npm run dev  # Use this, not npm start
```

---

## Complete Setup Fix (Run This)

### Windows PowerShell Script:

```powershell
# From project root directory

# 1. Fix backend .env
Write-Host "Fixing backend .env file..."
if (Test-Path "env.md") {
    Copy-Item "env.md" "backend\.env" -Force
    Write-Host "✓ backend/.env created from env.md"
} else {
    Write-Host "⚠ env.md not found in project root"
}

# 2. Fix frontend .env.local
Write-Host "Fixing frontend .env.local file..."
@"
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
NEXT_PUBLIC_ENVIRONMENT=development
"@ | Out-File -FilePath "frontend\.env.local" -Encoding UTF8 -Force
Write-Host "✓ frontend/.env.local created"

# 3. Verify files
Write-Host "`nVerifying configuration files..."
if (Test-Path "backend\.env") {
    Write-Host "✓ backend/.env exists"
} else {
    Write-Host "✗ backend/.env missing!"
}

if (Test-Path "frontend\.env.local") {
    Write-Host "✓ frontend/.env.local exists"
} else {
    Write-Host "✗ frontend/.env.local missing!"
}

Write-Host "`n✅ Configuration fixed! Now try:"
Write-Host "   cd backend && uvicorn app.main:app --reload"
Write-Host "   cd frontend && npm run dev"
```

Save this as `fix-config.ps1` and run:
```powershell
powershell -ExecutionPolicy Bypass -File fix-config.ps1
```

---

## Quick Manual Fix (2 minutes)

### Step 1: Backend .env
```powershell
# Copy from project root to backend
cd "C:\Users\speram\OneDrive - Evoke Technologies Private Limited\Hackathon 2025\Cursor"
Copy-Item "env.md" "backend\.env"
```

### Step 2: Frontend .env.local
```powershell
# Create frontend .env.local
cd frontend
echo NEXT_PUBLIC_API_BASE_URL=http://localhost:8000 > .env.local
echo NEXT_PUBLIC_ENVIRONMENT=development >> .env.local
```

### Step 3: Run Servers
```powershell
# Terminal 1: Backend
cd backend
uvicorn app.main:app --reload

# Terminal 2: Frontend
cd frontend
npm run dev
```

---

## Expected Output After Fix

### Backend (http://localhost:8000):
```
INFO:     Will watch for changes in these directories: ['C:\\...\\backend']
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [12345] using WatchFiles
INFO:     Started server process [12346]
INFO:     Waiting for application startup.
INFO:     Starting Intelligent Vendor Onboarding System
INFO:     Environment: development
INFO:     Backend URL: http://localhost:8000
INFO:     Frontend URL: http://localhost:3000
INFO:     AGNO AgentOS initialized successfully
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

### Frontend (http://localhost:3000):
```
▲ Next.js 14.2.33
- Local:        http://localhost:3000

✓ Ready in 2.5s
```

---

## Testing After Fix

### 1. Test Backend Health
```powershell
# Open PowerShell
curl http://localhost:8000/api/health
```

Expected response:
```json
{"status":"healthy","service":"vendor-onboarding-api","version":"1.0.0"}
```

### 2. Test Frontend
Open browser: http://localhost:3000

Should see landing page with two portals.

### 3. Test API Documentation
Open browser: http://localhost:8000/docs

Should see interactive Swagger UI.

---

## Still Not Working?

### Check .env file location:
```powershell
# Should exist in backend directory
Test-Path "backend\.env"
# Should return: True

# Show first few lines
Get-Content "backend\.env" | Select-Object -First 5
```

Expected output:
```
# === CRITICAL: NO HARDCODED VALUES ===

# Azure Cosmos DB
COSMOS_ENDPOINT=https://techtribe-cosmosdb.documents.azure.com:443/
COSMOS_KEY=EYOnYKqgZQoRADhMw47gJktoF...
```

### Check frontend .env.local:
```powershell
Test-Path "frontend\.env.local"
# Should return: True

Get-Content "frontend\.env.local"
```

Expected output:
```
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
NEXT_PUBLIC_ENVIRONMENT=development
```

---

## Alternative: Run Without .env Validation

If you just want to test the structure works, temporarily disable validation:

**backend/app/core/config.py** - Line 84:
```python
# Comment out the settings initialization
# settings = Settings()

# Add this instead:
import os
if os.path.exists(".env"):
    settings = Settings()
else:
    # Use defaults for testing
    class MockSettings:
        JWT_SECRET_KEY = "test-secret-key"
        # ... add other defaults
    settings = MockSettings()
```

**Not recommended for production!** Only for quick testing.

---

## Contact Support

If issues persist:
1. Check that `env.md` exists in project root
2. Verify it contains all Azure credentials
3. Ensure virtual environment is activated
4. Try deleting and recreating virtual environment

**Quick fix command**:
```powershell
# From project root
Copy-Item "env.md" "backend\.env" -Force
echo "NEXT_PUBLIC_API_BASE_URL=http://localhost:8000" | Out-File -FilePath "frontend\.env.local" -Encoding UTF8
```

Then restart both servers.

