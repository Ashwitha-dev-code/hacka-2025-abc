# Running Frontend Tests - Complete Guide

## Quick Start

### Option 1: Run All Frontend Tests (Recommended)
```powershell
# From testsprite_tests directory
pytest TC*.py -v --html=test-results/report.html --self-contained-html
```

### Option 2: Use the Test Runner Script
```powershell
# From testsprite_tests directory
python run_frontend_tests.py
```

### Option 3: Run Specific Test
```powershell
# Run a single test file
pytest TC001_Vendor_Request_Creation_by_Procurement_Team_FIXED.py -v

# Run multiple specific tests
pytest TC001_Vendor_Request_Creation_by_Procurement_Team_FIXED.py TC002_Vendor_Onboarding_Invitation_Link_and_Token_Verification.py -v
```

## Test Files Overview

### Frontend GUI Tests (Playwright)
- **TC001**: Vendor Request Creation by Procurement Team
- **TC002**: Vendor Onboarding Invitation Link and Token Verification
- **TC003**: OTP Sending Rate Limiting
- **TC004**: OTP Verification and JWT Token Issuance
- **TC005**: OTP Verification with Incorrect or Expired OTP
- **TC006**: Password Setting and Login
- **TC007**: Multi-step Vendor Onboarding Form Submission
- **TC008**: File Upload Validation - Type and Size
- **TC009**: Client-side Form Validation and Error Messages
- **TC010**: Document Parsing Data Extraction and Confidence
- **TC011**: Cross-form and Business Rule Validation
- **TC012**: AI Powered Follow-up Email Generation and Sending
- **TC013**: Vendor Submission Summary Viewing and Export
- **TC014**: Resend Verification Email Functionality
- **TC015**: Procurement Dashboard Vendor List and Filtering
- **TC016**: Vendor Data Export as PDF from Procurement Dashboard
- **TC017**: Comprehensive Validation API Execution
- **TC018**: Frontend Handling of Network and Authentication Errors
- **TC019**: JWT Cookies Secure Setting and Usage
- **TC020**: Health and Readiness Endpoint Checks
- **TC021**: CORS Policy Enforcement
- **TC022**: Follow-up Creation and Approval Workflow
- **TC023**: Chatbot Interface and AI Response

## Prerequisites

1. **Backend Server Running**
   ```powershell
   # In Cursor/backend directory
   python -m uvicorn app.main:app --reload --port 8001
   ```

2. **Frontend Server Running**
   ```powershell
   # In Cursor/frontend directory
   npm run dev
   ```

3. **Install Dependencies**
   ```powershell
   pip install pytest pytest-html playwright pytest-asyncio
   playwright install chromium
   ```

## Test Execution

### Run All Tests with HTML Report
```powershell
pytest TC*.py -v --html=test-results/report.html --self-contained-html --capture=no
```

### Run Tests with Video Recording (Already Enabled)
Videos are automatically saved to `test-results/videos/` directory.

### Run Tests with Screenshots on Failure
Screenshots are automatically saved to `test-results/screenshots/` directory on failures.

## Test Report

After running tests, open the HTML report:
```
test-results/report.html
```

The report includes:
- Test execution summary
- Pass/fail status for each test
- Duration for each test
- Error details and stack traces
- Links to videos and screenshots

## Troubleshooting

### Tests Fail with "Target page, context or browser has been closed"
- **Solution**: Tests have been fixed to use proper page references. Make sure you're running the latest version of test files.

### Tests Fail with "Connection refused"
- **Solution**: Ensure both backend (port 8001) and frontend (port 3000) servers are running.

### Tests Fail with "Element not found"
- **Solution**: Check that the frontend is fully loaded. Tests include proper wait strategies, but if issues persist, check browser console logs.

### Syntax Errors
- **Solution**: Run `python fix_indentation_errors.py` to fix any indentation issues.

## Test Coverage

All frontend test cases cover:
- ✅ Landing page navigation
- ✅ Procurement dashboard access
- ✅ Vendor request creation
- ✅ Vendor onboarding forms
- ✅ Authentication flows (OTP and password)
- ✅ File uploads
- ✅ Form validation
- ✅ Error handling
- ✅ API integration
- ✅ Chatbot interface

## Continuous Integration

To run tests in CI/CD:
```powershell
pytest TC*.py -v --html=test-results/report.html --self-contained-html --headless
```

## Notes

- All tests run in headless mode by default
- Video recording is enabled for all tests
- Tests use robust selectors with fallback strategies
- Console errors are captured and reported
- Screenshots are taken on failures

