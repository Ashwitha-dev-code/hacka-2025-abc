# Using TestSprite MCP Server for QA Automation

This document provides step-by-step instructions for using TestSprite MCP Server to generate comprehensive QA tests for the Intelligent Vendor Onboarding System.

---

## Quick Start

### Step 1: Bootstrap Tests

In Cursor Chat, use this command:

```
Help me test this Intelligent Vendor Onboarding System with TestSprite. 

Use Cursor/docs/Requirements.md as the PRD. Set scope to "codebase" for full project coverage. Include all test types: functional, security, integration, UI/UX, and AI.

Generate comprehensive tests covering:
- Frontend: Next.js application (vendor onboarding wizard, authentication, procurement dashboard)
- Backend: FastAPI endpoints (auth, procurement, vendor, followups) and agent logic
- Integration: Complete vendor onboarding flow end-to-end
- Security: Authentication, authorization, input validation, data protection
- AI/LLM: LLM guardrails, email generation, document intelligence

Place all generated tests in the qa-tests/ directory with proper organization.
```

---

## Detailed Test Generation Commands

### Frontend UI Tests

```
Generate comprehensive frontend UI tests using TestSprite for the Next.js application.

Target pages:
- app/vendor/onboard/[token]/page.tsx - Multi-step vendor onboarding wizard
- app/auth/login/page.tsx - OTP authentication flow
- app/procurement/dashboard/page.tsx - Procurement dashboard with vendor list
- app/procurement/request-vendor/page.tsx - Vendor request form

Test scenarios:
- Form validation (all 4 steps: business, contact, banking, compliance)
- File upload (PDF) handling
- Auto-save and draft functionality
- Progress bar navigation
- Error message display
- Toast notifications
- Search and filter functionality
- Pagination
- PDF export

Use Playwright framework. Place tests in qa-tests/frontend/ui/
```

### Backend API Tests

```
Generate comprehensive backend API tests using TestSprite for the FastAPI application.

Test all endpoints:
- routers/auth.py: send-otp, verify-otp, token refresh
- routers/procurement.py: vendor-request, vendors list, vendor details, delete, metrics, PDF export
- routers/vendor.py: business, contact, banking, compliance submissions, progress, draft save/load
- routers/followups.py: list, manual trigger, get details, approve draft

Also test:
- Agent logic in app/agents/ (orchestrator, validation, communication, document_intel)
- Service layer in app/services/ (cosmos, blob, email, openai, pdf)

Use pytest framework. Place tests in qa-tests/backend/
```

### Integration Tests

```
Generate end-to-end integration tests using TestSprite for the complete vendor onboarding workflow.

Test flow:
1. Procurement team creates vendor request via POST /api/procurement/vendor-request
2. System sends email invitation with secure onboarding link
3. Vendor receives email and clicks link (navigates to /vendor/onboard/{token})
4. Vendor requests OTP via POST /api/auth/send-otp
5. Vendor verifies OTP via POST /api/auth/verify-otp (receives JWT token)
6. Vendor submits Step 1: Business Details with PDF via POST /api/vendor/onboard/business
7. System validates document using Azure Document Intelligence
8. Vendor submits Step 2: Contact Information via POST /api/vendor/onboard/contact
9. Vendor submits Step 3: Banking Details via POST /api/vendor/onboard/banking
10. Vendor submits Step 4: Compliance Details via POST /api/vendor/onboard/compliance
11. System triggers follow-up if validation issues found
12. Procurement reviews vendor via GET /api/procurement/vendors/{id}
13. Procurement approves/denies vendor

Test cross-service integration:
- Azure Cosmos DB operations
- Azure Blob Storage file uploads
- Azure Document Intelligence PDF parsing
- Azure Communication Services email sending
- Azure OpenAI LLM calls

Use pytest framework. Place tests in qa-tests/integration/
```

### Security Tests

```
Generate comprehensive security tests using TestSprite.

Test areas:
- Authentication bypass attempts (invalid tokens, expired tokens)
- JWT token validation and expiry handling
- OTP rate limiting (5 requests per hour per email)
- SQL injection prevention in all input fields
- XSS prevention in form inputs and API responses
- File upload validation (PDF only, size limits, malicious files)
- Authorization checks (unauthorized access to endpoints)
- Input sanitization for all form fields
- Data protection (encryption, secure storage, SAS tokens)
- Secure cookie handling (HttpOnly, Secure flags)

Use pytest framework. Place tests in qa-tests/security/
```

### AI/LLM Tests

```
Generate AI/LLM validation tests using TestSprite.

Test LLM guardrails in agents/communication.py and services/openai_service.py:
- Hallucination detection (checking for made-up information)
- Forbidden pattern detection (inappropriate language, sensitive data)
- Confidence scoring (should be 0-1, auto-send threshold ≥85%)
- Auto-send vs draft decision logic
- Human review flagging for low-confidence outputs
- Email tone validation (polite, professional, clear)
- Context accuracy (email content matches validation issues)

Test document intelligence in agents/document_intel.py:
- PDF parsing accuracy
- Data extraction validation
- Cross-referencing with form data
- Confidence score validation
- Handling of corrupted/invalid PDFs

Use pytest framework. Place tests in qa-tests/ai/
```

---

## Executing Tests

### Execute All Tests

```
Execute all tests in qa-tests/ directory using TestSprite. Generate comprehensive reports with:
- Test execution results
- Coverage metrics
- Failure analysis
- Screenshots and videos for UI tests
- Healing recommendations for brittle tests

Place reports in qa-tests/reports/
```

### Execute Specific Test Suite

```
Execute only [frontend|backend|integration|security|ai] tests and generate reports.
```

---

## Regenerating Tests

After code changes, regenerate tests:

```
Regenerate tests for [specific area] after [description of changes]. Update test plans and test code to match current implementation.
```

---

## Test Maintenance

### Auto-Healing

TestSprite will automatically fix brittle tests:
- Updates selectors when UI changes
- Adjusts timing for slow-loading components
- Updates test data when schemas change

### Manual Review

Review TestSprite's healing recommendations:
```
Review healing recommendations for failed tests and apply safe fixes automatically. Propose manual fixes for complex changes.
```

---

## Expected Test Structure After Generation

After TestSprite generates tests, you should have:

```
qa-tests/
├── frontend/
│   ├── ui/
│   │   ├── vendor-onboarding.spec.ts
│   │   ├── authentication.spec.ts
│   │   ├── procurement-dashboard.spec.ts
│   │   └── vendor-request.spec.ts
│   ├── components/
│   │   ├── form-validation.spec.ts
│   │   └── toast-notifications.spec.ts
│   └── e2e/
│       └── complete-flow.spec.ts
├── backend/
│   ├── api/
│   │   ├── test_auth.py
│   │   ├── test_procurement.py
│   │   ├── test_vendor.py
│   │   └── test_followups.py
│   ├── agents/
│   │   ├── test_communication.py
│   │   ├── test_validation.py
│   │   └── test_document_intel.py
│   └── services/
│       ├── test_cosmos.py
│       └── test_email.py
├── integration/
│   ├── test_onboarding_flow.py
│   ├── test_email_workflow.py
│   └── test_document_validation.py
├── security/
│   ├── test_authentication.py
│   ├── test_authorization.py
│   ├── test_input_validation.py
│   └── test_data_protection.py
├── ai/
│   ├── test_llm_guardrails.py
│   ├── test_email_generation.py
│   └── test_document_parsing.py
└── reports/
    ├── test-plans/
    ├── html-report/
    ├── json-report/
    └── coverage/
```

---

## Troubleshooting

### TestSprite MCP Not Available

1. Check `.cursor/mcp.json` has TestSprite configured
2. Verify API key is correct
3. Restart Cursor IDE
4. Check TestSprite MCP server is running

### Tests Not Generating

1. Ensure Requirements.md is accessible at `Cursor/docs/Requirements.md`
2. Verify codebase structure matches expected paths
3. Check TestSprite API key has sufficient credits
4. Review error messages in Cursor chat

### Generated Tests Have Issues

1. Use TestSprite auto-healing to fix brittle tests
2. Review test plans in `qa-tests/reports/test-plans/`
3. Manually adjust tests if needed
4. Regenerate tests after fixing issues

---

## Next Steps

1. **Bootstrap tests** using the command above
2. **Review generated test plans** in `qa-tests/reports/test-plans/`
3. **Execute tests** to verify they work
4. **Fix any issues** using TestSprite auto-healing
5. **Integrate into CI/CD** using provided scripts

---

**Note**: TestSprite MCP Server will automatically choose appropriate testing frameworks (Playwright for frontend, pytest for backend) and generate comprehensive test code based on your codebase and PRD.

