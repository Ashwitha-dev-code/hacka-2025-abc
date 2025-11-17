# How to Start Backend Server Correctly

## ⚠️ Important: Run from Correct Directory

The backend server **MUST** be started from the `Cursor/backend` directory, not from `testsprite_tests`.

## ✅ Correct Way to Start Backend

### Option 1: From Project Root
```bash
cd Cursor/backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

### Option 2: Using Full Path
```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8001 --app-dir Cursor/backend
```

### Option 3: Using PowerShell (from project root)
```powershell
cd Cursor\backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

## ❌ Wrong Way (What You Did)

```bash
# DON'T DO THIS - You're in testsprite_tests directory
cd testsprite_tests
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
# Error: ModuleNotFoundError: No module named 'app'
```

## ✅ Verify Backend is Running

After starting the backend, verify it's working:

```bash
# PowerShell
Invoke-WebRequest -Uri http://localhost:8001/api/health -UseBasicParsing

# Python
python -c "import requests; print(requests.get('http://localhost:8001/api/health').json())"
```

**Expected Response:**
```json
{
  "status": "healthy",
  "service": "intelligent-vendor-onboarding",
  "version": "1.0.0"
}
```

## 📋 Quick Start Checklist

1. ✅ Navigate to backend directory: `cd Cursor/backend`
2. ✅ Activate virtual environment (if using one): `.venv\Scripts\activate` (Windows)
3. ✅ Start backend: `python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8001`
4. ✅ Verify health endpoint responds
5. ✅ Run tests from `testsprite_tests` directory

## 🔍 Troubleshooting

### Error: "No module named 'app'"
**Cause:** Running from wrong directory  
**Solution:** Make sure you're in `Cursor/backend` directory

### Error: "Address already in use"
**Cause:** Port 8001 is already in use  
**Solution:** 
- Find process using port 8001: `netstat -ano | findstr :8001`
- Kill the process or use a different port

### Error: "ModuleNotFoundError: No module named 'fastapi'"
**Cause:** Dependencies not installed  
**Solution:** 
```bash
cd Cursor/backend
pip install -r requirements.txt
```

---

**Remember:** Always start backend from `Cursor/backend` directory! 🚀

