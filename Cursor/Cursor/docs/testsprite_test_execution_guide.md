# TestSprite Test Execution Guide

## Current Status

✅ **Frontend**: Running on http://localhost:3000 (Status: 200)  
⚠️ **Backend**: Not responding on http://localhost:8000  
✅ **PRD Document**: Available at `Cursor/docs/Requirements.md`  
✅ **API Key**: Configured (as per TESTSPRITE_GUIDE.md)

## TestSprite MCP Server Configuration

According to your documentation, TestSprite MCP Server should be configured in `.cursor/mcp.json`. If TestSprite tools are not available, please verify:

1. TestSprite MCP Server is installed: `npm install -g @testsprite/testsprite-mcp@latest`
2. Configuration exists in `.cursor/mcp.json`:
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
3. Restart Cursor IDE after configuration changes

## Test Execution Steps

### Step 1: Bootstrap Test Infrastructure

In Cursor Chat, use the following command:

```
Help me test this project with TestSprite. Use Cursor/docs/Requirements.md as the PRD. Set scope to codebase for full coverage. Include test types: functional, security, integration, UI/UX, and AI.
```

**Expected TestSprite MCP Tool**: `testsprite_bootstrap_tests`

**Parameters**:
- PRD: `Cursor/docs/Requirements.md`
- Scope: `codebase`
- Test Types: `functional`, `security`, `integration`, `UI/UX`, `AI`

### Step 2: Generate Frontend Test Plan

```
Generate frontend UI tests for the vendor onboarding system. Focus on:
- Multi-step form wizard (4 steps: business, contact, banking, compliance)
- Authentication flow (OTP request and verification)
- Procurement dashboard (vendor list, search, filters, pagination)
- Form validation and error handling
- File upload functionality
- Auto-save and draft features
```

**Expected TestSprite MCP Tool**: `testsprite_generate_frontend_test_plan`

**Target**: Next.js application in `Cursor/frontend/src/app/`

### Step 3: Generate Backend Test Plan

```
Generate backend API tests for FastAPI endpoints. Cover:
- Authentication endpoints (send-otp, verify-otp)
- Procurement endpoints (vendor-request, vendors list, vendor details)
- Vendor onboarding endpoints (business, contact, banking, compliance)
- Follow-up endpoints (list, manual trigger, approve)
- Agent logic (orchestrator, validation, communication)
- Service layer (Cosmos DB, Blob Storage, Email, OpenAI)
```

**Expected TestSprite MCP Tool**: `testsprite_generate_backend_test_plan`

**Target**: FastAPI application in `Cursor/backend/app/`

### Step 4: Generate Test Code

```
Generate comprehensive test code for both frontend (Playwright) and backend (pytest) including integration tests, security tests, and AI/LLM validation tests.
```

**Expected TestSprite MCP Tool**: `testsprite_generate_tests`

### Step 5: Execute Tests

**Important**: Ensure backend is running on port 8000 before executing tests.

```
Execute all generated tests against:
- Frontend URL: http://localhost:3000
- Backend URL: http://localhost:8000
```

**Expected TestSprite MCP Tool**: `testsprite_execute_tests`

### Step 6: Review Test Reports

TestSprite will automatically generate reports in `testsprite_tests/` directory:
- `TestSprite_MCP_Test_Report.md` - Human-readable report
- `TestSprite_MCP_Test_Report.html` - HTML report with visualizations
- `tmp/test_results.json` - Detailed JSON results

## Project Structure for TestSprite

TestSprite will create the following structure:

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
├── TC001_*.py                     # Individual test case files
└── ... (Additional test files)
```

## Troubleshooting

### Backend Not Running

If backend is not responding on port 8000:

1. Check if backend is running on a different port
2. Start backend: `cd Cursor/backend && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`
3. Verify health endpoint: `http://localhost:8000/api/health`

### TestSprite MCP Tools Not Available

1. Verify TestSprite MCP Server is configured in `.cursor/mcp.json`
2. Check API key is correct
3. Restart Cursor IDE
4. Verify TestSprite MCP server is running: `npm list -g @testsprite/testsprite-mcp`

### Test Execution Failures

1. Ensure both applications are running
2. Check test reports in `testsprite_tests/reports/`
3. Review TestSprite healing recommendations
4. Verify test environment configuration

## Next Steps

1. **Fix Backend Connection**: Ensure backend is running on port 8000
2. **Verify TestSprite Configuration**: Check `.cursor/mcp.json` configuration
3. **Execute Bootstrap Command**: Use the chat command above to start test generation
4. **Review Generated Tests**: Check `testsprite_tests/` directory after execution
5. **Execute Tests**: Run tests against running applications
6. **Review Reports**: Analyze test results and fix any issues

## Support

- **TestSprite Documentation**: https://docs.testsprite.com
- **TestSprite Dashboard**: https://www.testsprite.com/dashboard
- **Support Email**: contact@testsprite.com

