# TestSprite First Test - Execution Commands

## Status Check

✅ Frontend: Running on http://localhost:3000  
⚠️ Backend: Not responding on http://localhost:8000 (Please start backend before executing tests)  
✅ PRD: Available at `Cursor/docs/Requirements.md`

## Step-by-Step Commands for Cursor Chat

Copy and paste these commands into Cursor Chat to execute the TestSprite test plan:

### Step 1: Bootstrap Test Infrastructure

```
Help me test this project with TestSprite. Use Cursor/docs/Requirements.md as the PRD. Set scope to codebase for full coverage. Include test types: functional, security, integration, UI/UX, and AI.
```

**What this does**: 
- Analyzes your codebase structure
- Reads Requirements.md as PRD
- Generates normalized PRD
- Creates test plans
- Sets up test infrastructure

**Expected output**: TestSprite will create `testsprite_tests/` directory with initial configuration files.

---

### Step 2: Generate Frontend Test Plan

```
Generate frontend UI tests for the vendor onboarding system using TestSprite. Focus on:
- Multi-step form wizard (4 steps: business, contact, banking, compliance)
- Authentication flow (OTP request and verification)
- Procurement dashboard (vendor list, search, filters, pagination)
- Form validation and error handling
- File upload functionality
- Auto-save and draft features

Target the Next.js application in Cursor/frontend/src/app/
```

**Expected output**: Frontend test plan with Playwright test cases covering all UI flows.

---

### Step 3: Generate Backend Test Plan

```
Generate backend API tests for FastAPI endpoints using TestSprite. Cover:
- Authentication endpoints (send-otp, verify-otp)
- Procurement endpoints (vendor-request, vendors list, vendor details)
- Vendor onboarding endpoints (business, contact, banking, compliance)
- Follow-up endpoints (list, manual trigger, approve)
- Agent logic (orchestrator, validation, communication)
- Service layer (Cosmos DB, Blob Storage, Email, OpenAI)

Target the FastAPI application in Cursor/backend/app/
```

**Expected output**: Backend test plan with pytest test cases covering all API endpoints.

---

### Step 4: Generate Test Code

```
Generate comprehensive test code using TestSprite for:
- Frontend: Playwright tests for UI flows
- Backend: pytest tests for API endpoints
- Integration: End-to-end flow tests
- Security: Security validation tests
- AI/LLM: Guardrails and document intelligence tests

Place all tests in testsprite_tests/ directory.
```

**Expected output**: 
- Individual test case files (TC001_*.py, TC002_*.py, etc.)
- Test configuration files
- Test infrastructure setup

---

### Step 5: Execute Tests

**IMPORTANT**: Ensure backend is running on port 8000 before executing.

```
Execute all generated tests using TestSprite against:
- Frontend URL: http://localhost:3000
- Backend URL: http://localhost:8000
- Generate comprehensive test reports with coverage metrics
```

**Expected output**: 
- Test execution results
- Pass/fail status for each test case
- Coverage metrics
- Detailed failure analysis

---

### Step 6: Review Test Reports

After execution, TestSprite will generate reports in `testsprite_tests/`:

- `TestSprite_MCP_Test_Report.md` - Human-readable report
- `TestSprite_MCP_Test_Report.html` - HTML report with visualizations  
- `tmp/test_results.json` - Detailed JSON results

Review these reports to identify:
- Test coverage metrics
- Failed test cases and root causes
- Security vulnerabilities
- Performance issues
- UI/UX issues

---

### Step 7: Request Automatic Bug Fixes (If Needed)

If tests fail, use this command:

```
Please fix the codebase based on TestSprite testing results.
```

TestSprite will:
- Analyze failing tests
- Identify problematic code sections
- Apply targeted fixes
- Re-run tests to verify fixes

---

## Before Starting

### 1. Start Backend Server

If backend is not running, start it:

```powershell
cd Cursor/backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Or use the existing script:
```powershell
cd Cursor/backend
.\scripts\setup_local_dev.bat
```

### 2. Verify Applications Are Running

- Frontend: http://localhost:3000 (should show the application)
- Backend: http://localhost:8000/api/health (should return health status)

### 3. Verify TestSprite MCP Configuration

Check that TestSprite MCP Server is configured in `.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "TestSprite": {
      "command": "npx",
      "args": ["@testsprite/testsprite-mcp@latest"],
      "env": {
        "API_KEY": "your-api-key-here"
      }
    }
  }
}
```

If not configured, TestSprite tools won't be available. Restart Cursor IDE after configuration.

---

## Expected Test Output Structure

After execution, you should see:

```
testsprite_tests/
├── tmp/
│   ├── prd_files/                 # Uploaded PRD files
│   ├── config.json                # Test configuration
│   ├── code_summary.json          # Code analysis
│   ├── report_prompt.json         # AI analysis data
│   └── test_results.json          # Detailed test results
├── standard_prd.json              # Normalized PRD
├── TestSprite_MCP_Test_Report.md  # Human-readable report
├── TestSprite_MCP_Test_Report.html # HTML report
├── TC001_Login_Success_with_Valid_Credentials.py
├── TC002_Login_Failure_with_Invalid_Credentials.py
├── TC003_Vendor_Onboarding_Business_Details.py
├── TC004_Vendor_Onboarding_Contact_Details.py
├── TC005_Vendor_Onboarding_Banking_Details.py
├── TC006_Vendor_Onboarding_Compliance.py
├── TC007_Procurement_Dashboard_Display.py
├── TC008_Vendor_List_Filtering.py
└── ... (Additional test files)
```

---

## Troubleshooting

### TestSprite MCP Tools Not Available

1. Verify TestSprite MCP Server is installed: `npm install -g @testsprite/testsprite-mcp@latest`
2. Check `.cursor/mcp.json` configuration
3. Verify API key is correct
4. Restart Cursor IDE

### Backend Not Responding

1. Check if backend is running: `netstat -ano | findstr :8000`
2. Start backend server
3. Verify health endpoint: `Invoke-WebRequest -Uri http://localhost:8000/api/health`

### Tests Not Generating

1. Ensure Requirements.md is accessible
2. Verify codebase structure matches expected paths
3. Check TestSprite API key has sufficient credits
4. Review error messages in Cursor chat

---

## Success Criteria

✅ TestSprite MCP Server successfully bootstraps test infrastructure  
✅ Test plans generated for both frontend and backend  
✅ Test code generated and organized properly  
✅ Tests execute successfully against running applications  
✅ Comprehensive test reports generated with coverage metrics  
✅ Failed tests identified with actionable recommendations

---

## Next Steps After Test Execution

1. Review test reports in `testsprite_tests/`
2. Fix any identified issues
3. Re-run tests to verify fixes
4. Integrate tests into CI/CD pipeline
5. Set up regular test execution schedule

---

**Note**: TestSprite will use cloud execution for tests. Test execution may take several minutes depending on test coverage. Ensure both applications remain running during test execution.

