# TestSprite MCP Server Usage Guide

This guide explains how to use TestSprite MCP Server to generate, execute, and maintain comprehensive QA tests for the Intelligent Vendor Onboarding System.

---

## Prerequisites

✅ TestSprite MCP Server is already configured in `.cursor/mcp.json`  
✅ API Key is set: `sk-user-NOAE-bGe2ob60QvuqujFH2tCpQfFtbhMrJME-xZ2T6h1X05415gbFRzhA8v0xJ42QEZZv08dk1CkWrNRfNW-OYUJ6np4mhcOSZMXwxwfEAAkXGSQ8qoQmYksBkSdqnwlAjk`

---

## TestSprite MCP Tools Available

### 1. Bootstrap Tests (`testsprite_bootstrap_tests`)

**Purpose**: Initialize test generation with PRD and project analysis

**Usage in Cursor Chat**:
```
Help me test this project with TestSprite. Use Requirements.md as the PRD and generate comprehensive tests covering frontend UI flows, backend API endpoints, integration tests, security tests, and AI/LLM validation tests.
```

**Parameters**:
- **PRD**: `Cursor/docs/Requirements.md`
- **Scope**: `codebase` (full project coverage)
- **Test Types**: `functional`, `security`, `integration`, `UI/UX`, `AI`

**What It Does**:
- Analyzes codebase structure
- Reads Requirements.md as PRD
- Generates normalized PRD
- Creates test plans
- Sets up test infrastructure

---

### 2. Generate Tests (`testsprite_generate_tests`)

**Purpose**: Generate test code for specific areas

**Usage Examples**:

**Frontend Tests**:
```
Generate frontend UI tests for the vendor onboarding system. Focus on:
- Multi-step form wizard (4 steps: business, contact, banking, compliance)
- Authentication flow (OTP request and verification)
- Procurement dashboard (vendor list, search, filters, pagination)
- Form validation and error handling
- File upload functionality
- Auto-save and draft features
```

**Backend Tests**:
```
Generate backend API tests for FastAPI endpoints. Cover:
- Authentication endpoints (send-otp, verify-otp)
- Procurement endpoints (vendor-request, vendors list, vendor details)
- Vendor onboarding endpoints (business, contact, banking, compliance)
- Follow-up endpoints (list, manual trigger, approve)
- Agent logic (orchestrator, validation, communication)
- Service layer (Cosmos DB, Blob Storage, Email, OpenAI)
```

**Integration Tests**:
```
Generate end-to-end integration tests for the complete vendor onboarding flow:
1. Procurement creates vendor request
2. Email invitation sent
3. Vendor receives email and clicks link
4. Vendor requests OTP
5. Vendor verifies OTP
6. Vendor submits all 4 form sections
7. Document validation occurs
8. Follow-up triggered if needed
9. Procurement reviews and approves
```

**Security Tests**:
```
Generate security tests covering:
- Authentication bypass attempts
- JWT token validation and expiry
- OTP rate limiting (5/hour)
- Input injection prevention (SQL injection, XSS)
- File upload validation (PDF only, size limits)
- Authorization checks
- Data protection (encryption, secure storage)
```

**AI/LLM Tests**:
```
Generate AI/LLM validation tests for:
- LLM guardrails (hallucination detection, forbidden patterns)
- Confidence scoring (auto-send threshold ≥85%)
- Email generation quality (tone, context accuracy)
- Document intelligence (PDF parsing, data extraction, cross-referencing)
- Human review flagging for low-confidence outputs
```

---

### 3. Execute Tests (`testsprite_execute_tests`)

**Purpose**: Run generated tests and generate reports

**Usage**:
```
Execute all tests in the qa-tests directory and generate comprehensive reports with coverage metrics.
```

**What It Does**:
- Executes all test suites
- Captures execution artifacts (screenshots, videos, logs)
- Generates test reports
- Provides coverage metrics
- Identifies failures and suggests fixes

---

### 4. Rerun Tests (`testsprite_rerun_tests`)

**Purpose**: Re-execute previously generated tests

**Usage**:
```
Rerun the vendor onboarding flow tests to verify fixes.
```

---

### 5. Regenerate Tests (`testsprite_regenerate_tests`)

**Purpose**: Regenerate tests after significant code changes

**Usage**:
```
Regenerate tests for the updated vendor onboarding form with new auto-save functionality.
```

---

## Step-by-Step Test Generation Workflow

### Step 1: Bootstrap Test Infrastructure

In Cursor Chat, say:
```
Help me test this project with TestSprite. Use Cursor/docs/Requirements.md as the PRD. Set scope to codebase for full coverage. Include test types: functional, security, integration, UI/UX, and AI.
```

### Step 2: Generate Frontend Tests

```
Generate comprehensive frontend UI tests using TestSprite. Target the Next.js application in Cursor/frontend/src/app/. Focus on:
- Vendor onboarding wizard (app/vendor/onboard/[token]/page.tsx)
- Authentication flow (app/auth/login/page.tsx)
- Procurement dashboard (app/procurement/dashboard/page.tsx)
- Vendor request form (app/procurement/request-vendor/page.tsx)
- Form validation, error handling, file uploads, and toast notifications
```

### Step 3: Generate Backend Tests

```
Generate comprehensive backend API tests using TestSprite. Target the FastAPI application in Cursor/backend/app/. Cover all routers:
- routers/auth.py - Authentication endpoints
- routers/procurement.py - Procurement endpoints
- routers/vendor.py - Vendor onboarding endpoints
- routers/followups.py - Follow-up endpoints
Also test agent logic in app/agents/ and services in app/services/
```

### Step 4: Generate Integration Tests

```
Generate end-to-end integration tests using TestSprite. Cover the complete vendor onboarding workflow from procurement request creation through vendor submission and procurement approval.
```

### Step 5: Generate Security Tests

```
Generate security tests using TestSprite. Focus on authentication, authorization, input validation, and data protection mechanisms.
```

### Step 6: Generate AI/LLM Tests

```
Generate AI/LLM validation tests using TestSprite. Test LLM guardrails in agents/communication.py and services/openai_service.py, document intelligence in agents/document_intel.py, and validation accuracy.
```

### Step 7: Execute All Tests

```
Execute all generated tests in qa-tests/ directory and generate comprehensive test reports with coverage metrics, failure analysis, and healing recommendations.
```

---

## Test Output Locations

After TestSprite generates tests, they will be organized in:

- **Frontend Tests**: `qa-tests/frontend/`
- **Backend Tests**: `qa-tests/backend/`
- **Integration Tests**: `qa-tests/integration/`
- **Security Tests**: `qa-tests/security/`
- **AI Tests**: `qa-tests/ai/`
- **Test Reports**: `qa-tests/reports/`
- **Test Plans**: `qa-tests/reports/test-plans/`

---

## TestSprite Features

### Auto-Healing

TestSprite automatically fixes brittle tests:
- Updates selectors when UI changes
- Adjusts timing for slow-loading components
- Updates test data when schemas change
- Fixes environment configuration issues

### Comprehensive Coverage

TestSprite generates tests for:
- **Functional Testing**: Core business logic and workflows
- **Error Handling**: Exception handling and error recovery
- **Security Testing**: Vulnerability scanning and validation
- **Authorization & Authentication**: User permissions and access control
- **Boundary Testing**: Input validation and data limits
- **Edge Case Testing**: Unusual scenarios and corner cases
- **Response Content Testing**: Data validation and format verification
- **UI/UX Testing**: User interface interactions and flows

### Test Reports

TestSprite generates:
- **HTML Reports**: Visual test execution results
- **JSON Reports**: Machine-readable test results
- **Coverage Reports**: Code coverage metrics
- **Failure Analysis**: Detailed failure explanations
- **Healing Recommendations**: Suggestions for test improvements

---

## Troubleshooting

### TestSprite MCP Not Responding

1. Check `.cursor/mcp.json` has TestSprite configured
2. Verify API key is correct
3. Restart Cursor IDE
4. Check TestSprite MCP server logs

### Tests Not Generating

1. Ensure Requirements.md is accessible
2. Verify codebase structure is correct
3. Check TestSprite API key has sufficient credits
4. Review TestSprite MCP error messages

### Test Execution Failures

1. Review test reports in `qa-tests/reports/`
2. Check application is running (for integration tests)
3. Verify test environment configuration
4. Use TestSprite auto-healing to fix brittle tests

---

## Best Practices

1. **Start with Bootstrap**: Always bootstrap tests first to set up infrastructure
2. **Generate Incrementally**: Generate tests for one area at a time for better control
3. **Review Generated Tests**: Review and customize generated tests as needed
4. **Use Auto-Healing**: Let TestSprite fix brittle tests automatically
5. **Regular Regeneration**: Regenerate tests after significant code changes
6. **Monitor Coverage**: Aim for 90%+ test coverage
7. **CI/CD Integration**: Integrate tests into CI/CD pipeline

---

## Example TestSprite Commands

### Complete Test Generation

```
Help me test this Intelligent Vendor Onboarding System with TestSprite. 

1. Bootstrap tests using Cursor/docs/Requirements.md as PRD
2. Generate frontend tests for Next.js app (vendor onboarding wizard, authentication, procurement dashboard)
3. Generate backend tests for FastAPI endpoints (auth, procurement, vendor, followups)
4. Generate integration tests for complete vendor onboarding flow
5. Generate security tests for authentication, authorization, and input validation
6. Generate AI/LLM tests for guardrails and document intelligence
7. Execute all tests and generate comprehensive reports

Place all tests in qa-tests/ directory with proper organization.
```

---

## Support

- **TestSprite Documentation**: https://docs.testsprite.com
- **TestSprite Dashboard**: https://www.testsprite.com/dashboard
- **Support Email**: contact@testsprite.com

---

**Last Updated**: November 18, 2025

