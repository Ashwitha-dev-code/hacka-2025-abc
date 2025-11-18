# How to Run Tests Locally

## ✅ Configuration Complete

All test files have been updated to use **port 8001**:
- ✅ Frontend configuration: `next.config.js` → port 8001
- ✅ Backend test files: All 20 test files (TC001-TC020) → port 8001
- ✅ Chatbot component: Updated to port 8001

## 🚀 Running Backend API Tests

### Prerequisites
1. **Backend must be running on port 8001**
   ```bash
   cd Cursor/backend
   python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
   ```

2. **Install pytest and requests** (if not already installed)
   ```bash
   pip install pytest requests
   ```

### Run All Backend Tests
```bash
cd testsprite_tests
pytest TC*.py -v
```

### Run Specific Test
```bash
pytest TC001_health_check_endpoint_should_return_service_status_version_and_name.py -v
```

### Run Tests with Detailed Output
```bash
pytest TC*.py -v --tb=short
```

### Run Tests and Stop on First Failure
```bash
pytest TC*.py -v -x
```

## 🎨 Running Frontend Tests

### Prerequisites
1. **Frontend must be running on port 3000**
   ```bash
   cd Cursor/frontend
   npm run dev
   ```

2. **Backend must be running on port 8001** (for API calls)

### Using TestSprite (Requires Credits)
```bash
cd C:\Users\rgunde\OneDrive\hack-2025
node C:\Users\rgunde\AppData\Local\npm-cache\_npx\8ddf6bea01b2519d\node_modules\@testsprite\testsprite-mcp\dist\index.js generateCodeAndExecute
```

**Note:** TestSprite cloud execution requires credits. If you don't have credits, you can:
- Run backend tests directly with pytest (see above)
- Use Playwright directly for frontend tests

## 📋 Test Files Ready

### Backend API Tests (20 tests)
- TC001: Health check endpoint
- TC002: Readiness probe
- TC003: Send OTP with rate limiting
- TC004: Verify OTP and JWT tokens
- TC005: Set password
- TC006: Login with password
- TC007: Create vendor request
- TC008: Get vendors list
- TC009: Submit business details
- TC010: Submit compliance details
- TC011: Submit contact details
- TC012: Submit banking details
- TC013: Get vendor details
- TC014: Get procurement dashboard metrics
- TC015: List followups
- TC016: Get health agents status
- TC017: Chatbot chat response
- TC018: Get metrics performance
- TC019: Refresh token
- TC020: Logout

## 🔍 Verify Backend is Running

### Quick Health Check
```bash
# PowerShell
Invoke-WebRequest -Uri http://localhost:8001/api/health -UseBasicParsing

# Python
python -c "import requests; print(requests.get('http://localhost:8001/api/health').json())"
```

### Expected Response
```json
{
  "status": "healthy",
  "service": "intelligent-vendor-onboarding",
  "version": "1.0.0"
}
```

## 📊 Test Execution Summary

### Current Status
- ✅ All test files configured for port 8001
- ✅ Frontend configured for port 8001
- ✅ Ready for execution

### Next Steps
1. Ensure backend is running on port 8001
2. Install pytest: `pip install pytest requests`
3. Run tests: `pytest TC*.py -v`
4. Review results and fix any failures

## 🐛 Troubleshooting

### Issue: "No module named pytest"
**Solution:** Install pytest
```bash
pip install pytest requests
```

### Issue: Connection refused
**Solution:** Ensure backend is running
```bash
cd Cursor/backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

### Issue: Tests failing with 404
**Solution:** Verify endpoint exists in backend routes

### Issue: Tests timing out
**Solution:** Increase timeout in test files or check backend performance

## 📝 Notes

- All tests use `BASE_URL = "http://localhost:8001"`
- Tests have a default timeout of 30 seconds
- Some tests require authentication tokens (OTP flow)
- Form validation tests require frontend to be running

---

**Last Updated:** 2025-01-16  
**Port Configuration:** Backend 8001, Frontend 3000

