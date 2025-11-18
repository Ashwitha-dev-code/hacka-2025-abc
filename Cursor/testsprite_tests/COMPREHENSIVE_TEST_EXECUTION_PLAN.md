# Comprehensive Test Execution Plan

## Current Test Status

### Backend API Tests
- **Total Created**: 30 test cases (TC001-TC030)
- **Executed**: 10 tests (TC001-TC010)
- **Pending Execution**: 20 tests (TC011-TC030)
- **Pass Rate**: 10% (1/10 passed)

### Frontend GUI Tests
- **Status**: Not yet generated
- **Type**: Playwright tests needed
- **Coverage Needed**: UI interactions, form flows, navigation

## Endpoint Coverage Analysis

### ✅ Covered Endpoints (20+)
1. Health: `/api/health`, `/api/health/ready`, `/api/health/agents`, `/api/health/detailed`
2. Auth: `/api/auth/send-otp`, `/api/auth/verify-otp`, `/api/auth/set-password`, `/api/auth/login`, `/api/auth/refresh-token`, `/api/auth/logout`
3. Procurement: `/api/procurement/vendor-request`, `/api/procurement/vendors`, `/api/procurement/vendors/{id}`, `/api/procurement/dashboard`
4. Vendor: `/api/vendor/business`, `/api/vendor/contact`, `/api/vendor/banking`, `/api/vendor/compliance`, `/api/vendor/submission`, `/api/vendor/validate`
5. Follow-ups: `/api/followups`, `/api/followups/manual`, `/api/followups/{id}`, `/api/followups/{id}/approve`
6. Chatbot: `/api/chatbot/chat`
7. Metrics: `/api/metrics/performance`

### ❌ Missing Endpoint Tests (~21 endpoints)
- `/api/procurement/vendors/{id}/validate`
- `/api/procurement/vendors/{id}/export`
- `/api/procurement/vendors/{id}/activity`
- `/api/vendor/export`
- `/api/vendor/resend-verification`
- `/api/chatbot/chat/stream`
- `/api/chatbot/chat/sessions/{session_id}`
- `/api/chatbot/chat/health`
- `/api/metrics/llm-costs`
- `/api/metrics/memory-usage`
- `/api/metrics/aggregated`
- And more...

## Frontend GUI Test Requirements

### Critical GUI Tests Needed

#### 1. Vendor Onboarding Wizard (4 Steps)
- **Page**: `/vendor/onboard/[token]`
- **Tests**:
  - Step 1: Business Details form rendering
  - Step 2: Contact Information form rendering
  - Step 3: Banking & Payment form rendering
  - Step 4: Compliance & Certifications form rendering
  - Form navigation (Next/Back buttons)
  - Progress indicator updates
  - File upload (drag-drop and button)
  - Form validation error display
  - Auto-save functionality
  - Draft recovery
  - Form submission success

#### 2. Authentication Flow
- **Page**: `/auth/login`
- **Tests**:
  - Email input and OTP request
  - OTP input and verification
  - Password set flow
  - Password login flow
  - Error message display
  - Success redirect
  - Token handling

#### 3. Procurement Dashboard
- **Page**: `/procurement/dashboard`
- **Tests**:
  - Dashboard metrics display
  - Vendor list rendering
  - Search input functionality
  - Status filter dropdown
  - Category filter
  - Pagination controls
  - Vendor row click (detail view)
  - Export PDF button
  - Loading states

#### 4. Vendor Request Form
- **Page**: `/procurement/request-vendor`
- **Tests**:
  - Form field inputs
  - Form submission
  - Success message
  - Error handling

#### 5. Chatbot Interface
- **Page**: `/chatbot`
- **Tests**:
  - Chat input field
  - Send button
  - Message history display
  - Streaming response display

## Execution Strategy

### Phase 1: Execute All Backend Tests
1. Include TC011-TC030 in test execution
2. Fix backend endpoint issues
3. Re-run failed tests

### Phase 2: Generate GUI Tests
1. Generate Playwright tests for frontend
2. Cover all critical user flows
3. Test UI interactions and validations

### Phase 3: Execute GUI Tests
1. Run Playwright tests against frontend
2. Capture screenshots/videos
3. Generate GUI test report

### Phase 4: Comprehensive Report
1. Combine backend and GUI test results
2. Identify all issues
3. Prioritize fixes

## Test Files Structure

```
testsprite_tests/
├── TC001-TC010_*.py          # Original backend tests
├── TC011-TC030_*.py          # Additional backend tests
├── GUI_TC001_*.spec.ts       # GUI tests (to be generated)
├── testsprite_backend_test_plan.json
├── testsprite_frontend_test_plan.json
├── testsprite-mcp-test-report.md
└── tmp/
    ├── raw_report.md
    └── test_results.json
```

## Next Immediate Actions

1. ✅ Created additional backend test cases (TC011-TC020)
2. ⏳ Execute all backend tests including new ones
3. ⏳ Generate frontend GUI tests (Playwright)
4. ⏳ Execute GUI tests
5. ⏳ Generate comprehensive report

