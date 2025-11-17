# TestSprite MCP Integration Guide

**Complete guide for generating comprehensive QA tests using TestSprite MCP Server**

---

## Quick Start: Generate All Tests

Copy and paste this command into **Cursor Chat**:

```
Help me test this Intelligent Vendor Onboarding System with TestSprite.

Bootstrap comprehensive QA automation tests using Cursor/docs/Requirements.md as the PRD.

Generate tests covering:

1. FRONTEND UI TESTS (Next.js):
   - Vendor onboarding multi-step wizard (app/vendor/onboard/[token]/page.tsx)
     * Step 1: Business Details form validation and submission
     * Step 2: Contact Information form validation and submission  
     * Step 3: Banking & Payment form validation and submission
     * Step 4: Compliance & Certifications form validation and submission
     * Progress bar navigation, auto-save, draft functionality, file uploads
   - Authentication flow (app/auth/login/page.tsx)
     * OTP request, OTP verification, token-based auth, error handling
   - Procurement dashboard (app/procurement/dashboard/page.tsx)
     * Vendor list, search, filters, pagination, metrics, PDF export
   - Vendor request form (app/procurement/request-vendor/page.tsx)
     * Form submission, email trigger, error handling

2. BACKEND API TESTS (FastAPI):
   - Authentication endpoints (routers/auth.py)
     * POST /api/auth/send-otp, POST /api/auth/verify-otp, rate limiting
   - Procurement endpoints (routers/procurement.py)
     * POST /api/procurement/vendor-request, GET /api/procurement/vendors, 
     * GET /api/procurement/vendors/{id}, DELETE, metrics, PDF export
   - Vendor onboarding endpoints (routers/vendor.py)
     * POST /api/vendor/onboard/{business|contact|banking|compliance}
     * GET /api/vendor/onboard/progress, draft save/load
   - Follow-up endpoints (routers/followups.py)
     * GET /api/followups, POST /api/followups/manual, approve draft
   - Agent logic tests (app/agents/)
     * OrchestratorAgent, ValidationAgent, CommunicationAgent, DocumentIntelligenceAgent
   - Service layer tests (app/services/)
     * CosmosService, BlobService, EmailService, OpenAIService, PDFService

3. INTEGRATION TESTS:
   - Complete vendor onboarding flow end-to-end
   - Cross-service integration (Cosmos DB, Blob Storage, Document Intelligence, Email, OpenAI)
   - Email workflow (invitation, follow-ups)
   - Document validation flow

4. SECURITY TESTS:
   - Authentication bypass attempts
   - JWT token validation and expiry
   - OTP rate limiting (5/hour)
   - SQL injection prevention
   - XSS prevention
   - File upload validation (PDF only, size limits)
   - Authorization checks
   - Data protection (encryption, secure storage)

5. AI/LLM TESTS:
   - LLM guardrails (hallucination detection, forbidden patterns)
   - Confidence scoring (auto-send threshold ≥85%)
   - Email generation quality (tone, context accuracy)
   - Document intelligence (PDF parsing, data extraction, cross-referencing)
   - Human review flagging

Set scope to "codebase" for full coverage. Use all test types: functional, security, integration, UI/UX, AI.

Place all generated tests in qa-tests/ directory with proper organization:
- qa-tests/frontend/ for UI tests
- qa-tests/backend/ for API tests  
- qa-tests/integration/ for E2E tests
- qa-tests/security/ for security tests
- qa-tests/ai/ for AI/LLM tests

Generate test configuration files, fixtures, and execution scripts.
```

---

## Step-by-Step Generation

### Step 1: Bootstrap Test Infrastructure

```
Help me bootstrap tests for this project with TestSprite.

Use Cursor/docs/Requirements.md as the PRD.
Set scope to "codebase" for full project coverage.
Include test types: functional, security, integration, UI/UX, AI.

Analyze the codebase structure:
- Backend: FastAPI in Cursor/backend/app/
- Frontend: Next.js in Cursor/frontend/src/app/
- Key flows: Vendor onboarding, authentication, procurement dashboard

Generate test plans and set up test infrastructure in qa-tests/ directory.
```

### Step 2: Generate Frontend Tests

```
Generate comprehensive frontend UI tests using TestSprite.

Target: Next.js application in Cursor/frontend/src/app/

Test pages:
1. app/vendor/onboard/[token]/page.tsx
   - Multi-step form wizard (4 steps)
   - Form validation for each step
   - File upload (PDF) handling
   - Auto-save and draft functionality
   - Progress bar navigation
   - Error message display
   - Success page navigation

2. app/auth/login/page.tsx
   - OTP request form
   - OTP verification form
   - Error handling (invalid OTP, expired OTP, rate limiting)
   - Redirect after authentication

3. app/procurement/dashboard/page.tsx
   - Vendor list display
   - Search functionality
   - Filter by status and category
   - Pagination controls
   - Metrics cards
   - Vendor row expansion
   - PDF export button
   - Toast notifications

4. app/procurement/request-vendor/page.tsx
   - Vendor request form submission
   - Email invitation trigger
   - Error handling
   - Success redirect

Use Playwright framework. Place tests in qa-tests/frontend/ui/
```

### Step 3: Generate Backend API Tests

```
Generate comprehensive backend API tests using TestSprite.

Target: FastAPI application in Cursor/backend/app/

Test all routers:

1. routers/auth.py
   - POST /api/auth/send-otp (rate limiting, OTP generation)
   - POST /api/auth/verify-otp (OTP verification, JWT generation)
   - Token refresh mechanism
   - Error cases (invalid OTP, expired OTP, rate limit)

2. routers/procurement.py
   - POST /api/procurement/vendor-request (create vendor, send email)
   - GET /api/procurement/vendors (list with filters, pagination, search)
   - GET /api/procurement/vendors/{id} (get vendor details)
   - DELETE /api/procurement/vendors/{id} (soft/hard delete)
   - GET /api/procurement/dashboard/metrics (dashboard insights)
   - GET /api/procurement/vendors/export/pdf (PDF export)

3. routers/vendor.py
   - POST /api/vendor/onboard/business (business details + PDF)
   - POST /api/vendor/onboard/contact (contact details + PDF)
   - POST /api/vendor/onboard/banking (banking details + PDF)
   - POST /api/vendor/onboard/compliance (compliance + PDF)
   - GET /api/vendor/onboard/progress (get completion percentage)
   - POST /api/vendor/onboard/draft/{section} (save draft)
   - GET /api/vendor/onboard/draft/{section} (load draft)

4. routers/followups.py
   - GET /api/followups (list follow-ups)
   - POST /api/followups/manual (trigger manual follow-up)
   - GET /api/followups/{id} (get follow-up details)
   - PUT /api/followups/{id}/approve (approve draft)

Also test:
- Agent logic in app/agents/ (orchestrator, validation, communication, document_intel)
- Service layer in app/services/ (cosmos, blob, email, openai, pdf)

Use pytest framework. Place tests in qa-tests/backend/
```

### Step 4: Generate Integration Tests

```
Generate end-to-end integration tests using TestSprite.

Test complete vendor onboarding workflow:

1. Procurement creates vendor request
   POST /api/procurement/vendor-request
   → Verify vendor created in Cosmos DB
   → Verify email invitation sent

2. Vendor receives email and clicks onboarding link
   → Navigate to /vendor/onboard/{token}
   → Verify page loads correctly

3. Vendor requests OTP
   POST /api/auth/send-otp
   → Verify OTP sent via email
   → Verify rate limiting

4. Vendor verifies OTP
   POST /api/auth/verify-otp
   → Verify JWT token generated
   → Verify redirect to onboarding form

5. Vendor submits Step 1: Business Details
   POST /api/vendor/onboard/business (with PDF)
   → Verify file uploaded to Blob Storage
   → Verify Document Intelligence parsing
   → Verify validation results

6. Vendor submits Step 2: Contact Information
   POST /api/vendor/onboard/contact (with PDF)
   → Verify submission and validation

7. Vendor submits Step 3: Banking Details
   POST /api/vendor/onboard/banking (with PDF)
   → Verify submission and validation

8. Vendor submits Step 4: Compliance Details
   POST /api/vendor/onboard/compliance (with PDF)
   → Verify submission and validation
   → Verify onboarding complete

9. System triggers follow-up if validation issues
   → Verify CommunicationAgent generates follow-up
   → Verify LLM guardrails applied
   → Verify email sent or saved as draft

10. Procurement reviews vendor
    GET /api/procurement/vendors/{id}
    → Verify all form data displayed
    → Verify validation results shown

11. Procurement approves/denies vendor
    → Verify status update
    → Verify notifications

Test cross-service integration:
- Azure Cosmos DB operations
- Azure Blob Storage file uploads
- Azure Document Intelligence PDF parsing
- Azure Communication Services email sending
- Azure OpenAI LLM calls

Use pytest framework. Place tests in qa-tests/integration/
```

### Step 5: Generate Security Tests

```
Generate comprehensive security tests using TestSprite.

Test areas:

1. Authentication Security
   - JWT token validation (valid, expired, invalid, tampered)
   - OTP rate limiting (5 requests/hour/email)
   - Token expiry handling
   - Unauthorized access attempts
   - Session management

2. Input Validation & Sanitization
   - SQL injection attempts in all input fields
   - XSS attempts in form inputs and API responses
   - File upload validation (PDF only, size limits, malicious files)
   - Email format validation
   - Phone number validation
   - Special characters handling

3. Authorization
   - Unauthorized access to protected endpoints
   - Vendor accessing other vendor's data
   - Procurement-only endpoint access
   - Token-based authorization checks

4. Data Protection
   - Sensitive data encryption
   - Secure file storage (SAS tokens)
   - Password/OTP hashing (bcrypt)
   - Secure cookie handling (HttpOnly, Secure flags)
   - Data exposure prevention

5. API Security
   - Rate limiting enforcement
   - CORS configuration
   - Request size limits
   - Malformed request handling

Use pytest framework. Place tests in qa-tests/security/
```

### Step 6: Generate AI/LLM Tests

```
Generate AI/LLM validation tests using TestSprite.

Test LLM guardrails in agents/communication.py and services/openai_service.py:

1. Hallucination Detection
   - Verify no made-up information in emails
   - Verify no references to non-existent data
   - Verify accuracy of extracted information

2. Forbidden Pattern Detection
   - Inappropriate language detection
   - Sensitive data leakage prevention
   - Unprofessional tone detection

3. Confidence Scoring
   - Verify confidence scores are 0-1 range
   - Verify auto-send threshold (≥85%)
   - Verify draft flagging for low confidence (<85%)

4. Email Generation Quality
   - Verify polite and professional tone
   - Verify context accuracy (matches validation issues)
   - Verify actionable content
   - Verify no hallucinations

5. Human Review Flagging
   - Verify low-confidence emails flagged
   - Verify hallucination-detected emails flagged
   - Verify forbidden-pattern emails flagged

Test document intelligence in agents/document_intel.py:

1. PDF Parsing Accuracy
   - Verify correct data extraction
   - Verify confidence scores
   - Handle corrupted/invalid PDFs

2. Cross-Referencing
   - Verify form data matches document data
   - Verify mismatch detection
   - Verify confidence scoring

Use pytest framework. Place tests in qa-tests/ai/
```

### Step 7: Execute All Tests

```
Execute all generated tests in qa-tests/ directory using TestSprite.

Generate comprehensive reports with:
- Test execution results (pass/fail)
- Coverage metrics (aim for 90%+)
- Failure analysis with screenshots/videos
- Healing recommendations for brittle tests
- Test plans and documentation

Place reports in qa-tests/reports/
```

---

## Test Execution Commands

### Run All Tests Locally

**Bash (Linux/Mac)**:
```bash
cd Cursor
./qa-tests/scripts/run-all-tests.sh
```

**PowerShell (Windows)**:
```powershell
cd Cursor
.\qa-tests\scripts\run-all-tests.ps1
```

### Run Specific Test Suite

**Frontend Only**:
```bash
cd Cursor/frontend
npx playwright test ../qa-tests/frontend/
```

**Backend Only**:
```bash
cd Cursor/backend
pytest qa-tests/backend/ -v
```

**Integration Only**:
```bash
cd Cursor/backend
pytest qa-tests/integration/ -v
```

**Security Only**:
```bash
cd Cursor/backend
pytest qa-tests/security/ -v
```

**AI/LLM Only**:
```bash
cd Cursor/backend
pytest qa-tests/ai/ -v
```

---

## Expected Test Coverage

After TestSprite generates tests, you should have:

### Frontend Tests (Playwright)
- **~20-30 test files** covering all UI flows
- **~100-150 test cases** for comprehensive coverage
- Screenshots and videos on failure
- Cross-browser testing (Chrome, Firefox, Safari)

### Backend Tests (pytest)
- **~15-20 test files** covering all endpoints
- **~80-100 test cases** for API coverage
- **~10-15 test files** for agent logic
- **~5-10 test files** for service layer
- Coverage reports with 90%+ target

### Integration Tests (pytest)
- **~5-10 test files** for E2E flows
- **~20-30 test cases** for complete workflows
- Cross-service integration validation

### Security Tests (pytest)
- **~5-8 test files** for security validation
- **~30-50 test cases** for vulnerability testing
- Penetration testing scenarios

### AI/LLM Tests (pytest)
- **~3-5 test files** for AI validation
- **~15-25 test cases** for LLM guardrails
- Document intelligence validation

**Total Expected**: **~200-300 test cases** covering all aspects

---

## Test Reports

After execution, TestSprite generates:

1. **HTML Reports**: `qa-tests/reports/html-report/index.html`
   - Visual test results
   - Screenshots and videos
   - Failure analysis

2. **JSON Reports**: `qa-tests/reports/json-report/results.json`
   - Machine-readable results
   - CI/CD integration

3. **Coverage Reports**: `qa-tests/reports/htmlcov/index.html`
   - Code coverage metrics
   - Coverage by module

4. **Test Plans**: `qa-tests/reports/test-plans/`
   - Normalized PRD
   - Test case documentation

---

## CI/CD Integration

Tests are ready for CI/CD integration:

**Azure DevOps** (already configured):
- See `azure-pipelines.yml`
- Tests run automatically on PR/push

**GitHub Actions** (to be added):
```yaml
name: QA Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Run QA Tests
        run: ./qa-tests/scripts/run-all-tests.sh
```

---

## Maintenance

### After Code Changes

1. **Run existing tests** to identify failures
2. **Use TestSprite auto-healing** to fix brittle tests
3. **Regenerate tests** for new features
4. **Review test reports** for coverage gaps

### Adding New Features

1. **Update Requirements.md** with new feature specs
2. **Use TestSprite to generate tests** for new feature
3. **Place in appropriate directory**
4. **Update test documentation**

---

## Support

- **TestSprite Documentation**: https://docs.testsprite.com
- **TestSprite Dashboard**: https://www.testsprite.com/dashboard
- **Support Email**: contact@testsprite.com

---

**Ready to generate comprehensive tests!**  
Copy the Quick Start command above and paste it into Cursor Chat to begin.

