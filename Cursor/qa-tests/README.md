# QA Automation Testing Suite

**Generated with TestSprite MCP Server**  
**Date**: November 18, 2025  
**Status**: Comprehensive Test Coverage

---

## Overview

This directory contains comprehensive QA automation tests for the Intelligent Vendor Onboarding System, covering:

- **Frontend UI Testing** - Next.js application flows and components
- **Backend API Testing** - FastAPI endpoints and business logic
- **Integration Testing** - End-to-end workflows
- **Security Testing** - Authentication, authorization, and data protection
- **AI/LLM Testing** - LLM guardrails and document intelligence

---

## Test Structure

```
qa-tests/
├── frontend/          # Frontend UI tests (Playwright/Cypress)
│   ├── ui/            # Page-level UI tests
│   ├── components/    # Component-level tests
│   └── e2e/           # End-to-end user flows
├── backend/           # Backend API tests (pytest)
│   ├── api/           # API endpoint tests
│   ├── agents/        # Agent logic tests
│   └── services/      # Service layer tests
├── integration/       # Integration tests
├── security/          # Security and penetration tests
├── ai/                # AI/LLM validation tests
├── fixtures/          # Test data and mocks
├── config/            # Test configuration files
└── reports/           # Test execution reports
```

---

## Running Tests

### Prerequisites

1. **Backend Tests** (pytest):
   ```bash
   cd Cursor/backend
   pip install -r requirements.txt
   pytest qa-tests/backend/ -v
   ```

2. **Frontend Tests** (Playwright):
   ```bash
   cd Cursor/frontend
   npm install
   npx playwright test qa-tests/frontend/
   ```

### Run All Tests

```bash
# From project root
./qa-tests/scripts/run-all-tests.sh
```

### Run Specific Test Suite

```bash
# Frontend only
npm --prefix frontend test -- qa-tests/frontend/

# Backend only
pytest qa-tests/backend/

# Integration only
pytest qa-tests/integration/

# Security only
pytest qa-tests/security/

# AI/LLM only
pytest qa-tests/ai/
```

---

## Test Coverage

### Frontend Coverage
- ✅ Vendor onboarding multi-step form (all 4 steps)
- ✅ Authentication flow (OTP request/verification)
- ✅ Procurement dashboard (list, search, filters, pagination)
- ✅ Vendor request form
- ✅ Toast notifications
- ✅ Form validation
- ✅ File upload handling
- ✅ Auto-save and draft functionality

### Backend Coverage
- ✅ All API endpoints (auth, procurement, vendor, followups)
- ✅ Agent logic (orchestrator, validation, communication)
- ✅ Service layer (Cosmos DB, Blob Storage, Email, OpenAI)
- ✅ Error handling
- ✅ Input validation

### Integration Coverage
- ✅ Complete vendor onboarding flow
- ✅ Email workflow
- ✅ Document validation flow
- ✅ Cross-service integration

### Security Coverage
- ✅ Authentication bypass attempts
- ✅ Authorization checks
- ✅ Input injection prevention
- ✅ Data protection validation
- ✅ Rate limiting

### AI/LLM Coverage
- ✅ LLM guardrails effectiveness
- ✅ Email generation quality
- ✅ Document parsing accuracy
- ✅ Confidence scoring validation

---

## TestSprite MCP Integration

This test suite was generated using **TestSprite MCP Server** - an AI-powered testing tool that:

- Analyzes code structure and requirements
- Generates comprehensive test plans
- Creates executable test code
- Provides auto-healing for test stability
- Generates detailed test reports

### Using TestSprite MCP Tools

TestSprite MCP tools are available in Cursor IDE. To regenerate or update tests:

1. **Bootstrap Tests**:
   ```
   Use TestSprite MCP: testsprite_bootstrap_tests
   - PRD: Cursor/docs/Requirements.md
   - Scope: codebase (full coverage)
   ```

2. **Generate Tests**:
   ```
   Use TestSprite MCP: testsprite_generate_tests
   - Focus: [frontend|backend|integration|security|ai]
   ```

3. **Execute Tests**:
   ```
   Use TestSprite MCP: testsprite_execute_tests
   ```

---

## Test Reports

Test execution reports are generated in `qa-tests/reports/`:

- **HTML Reports**: `reports/html-report/index.html`
- **JSON Reports**: `reports/json-report/results.json`
- **Coverage Reports**: `reports/coverage/`

---

## CI/CD Integration

Tests are integrated into CI/CD pipelines:

- **Azure DevOps**: See `azure-pipelines.yml`
- **GitHub Actions**: See `.github/workflows/tests.yml` (if exists)

---

## Maintenance

### Updating Tests

When application code changes:

1. Run existing tests to identify failures
2. Use TestSprite MCP auto-healing to fix brittle tests
3. Regenerate tests for new features using TestSprite MCP
4. Review and approve test changes

### Adding New Tests

1. Identify test gap
2. Use TestSprite MCP to generate tests for new feature
3. Place in appropriate directory
4. Update test documentation

---

## Test Data

Test fixtures and mock data are in `qa-tests/fixtures/`:

- `test-data.json` - Test vendor data, form submissions
- `mock-responses.json` - Mock API responses
- `sample-pdfs/` - Sample PDF files for document testing

---

## Troubleshooting

### Tests Failing

1. Check test reports in `qa-tests/reports/`
2. Review TestSprite healing recommendations
3. Verify test environment setup
4. Check application is running (for integration tests)

### TestSprite MCP Issues

1. Verify TestSprite MCP is configured in `.cursor/mcp.json`
2. Check API key is valid
3. Restart Cursor IDE
4. Check TestSprite MCP server status

---

## Documentation

- **Test Plans**: Generated by TestSprite in `qa-tests/reports/test-plans/`
- **API Documentation**: `Cursor/docs/API_DOCUMENTATION.md`
- **Architecture**: `Cursor/docs/ARCHITECTURE.md`
- **Requirements**: `Cursor/docs/Requirements.md`

---

## Success Metrics

- ✅ **90%+ Test Coverage** across all modules
- ✅ **All Critical Flows** tested end-to-end
- ✅ **Security Vulnerabilities** identified and tested
- ✅ **AI Features** validated with guardrails
- ✅ **CI/CD Ready** with automated test execution

---

**Last Updated**: November 18, 2025  
**Test Framework**: TestSprite MCP + Playwright + pytest  
**Coverage**: Comprehensive

