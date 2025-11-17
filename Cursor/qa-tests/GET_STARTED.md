# Getting Started with QA Automation Tests

**Quick start guide for generating and running comprehensive QA tests**

---

## ✅ Setup Complete!

The QA testing infrastructure is ready. Now you need to use **TestSprite MCP Server** to generate the actual test code.

---

## 🚀 Step 1: Generate Tests with TestSprite

**Open Cursor Chat** and paste this command:

```
Help me test this Intelligent Vendor Onboarding System with TestSprite.

Bootstrap comprehensive QA automation tests using Cursor/docs/Requirements.md as the PRD.

Generate tests covering:

1. FRONTEND UI TESTS (Next.js):
   - Vendor onboarding multi-step wizard (app/vendor/onboard/[token]/page.tsx)
   - Authentication flow (app/auth/login/page.tsx)
   - Procurement dashboard (app/procurement/dashboard/page.tsx)
   - Vendor request form (app/procurement/request-vendor/page.tsx)

2. BACKEND API TESTS (FastAPI):
   - Authentication endpoints (routers/auth.py)
   - Procurement endpoints (routers/procurement.py)
   - Vendor onboarding endpoints (routers/vendor.py)
   - Follow-up endpoints (routers/followups.py)
   - Agent logic (app/agents/)
   - Service layer (app/services/)

3. INTEGRATION TESTS:
   - Complete vendor onboarding flow end-to-end
   - Cross-service integration

4. SECURITY TESTS:
   - Authentication, authorization, input validation, data protection

5. AI/LLM TESTS:
   - LLM guardrails, email generation, document intelligence

Set scope to "codebase" for full coverage. Place all tests in qa-tests/ directory.
```

**TestSprite will automatically:**
- Analyze your codebase
- Read Requirements.md as PRD
- Generate comprehensive test plans
- Create executable test code
- Set up test fixtures and configuration

---

## 📁 Folder Structure

After TestSprite generates tests, you'll have:

```
qa-tests/
├── frontend/          # UI tests (Playwright)
├── backend/           # API tests (pytest)
├── integration/       # E2E tests
├── security/          # Security tests
├── ai/                # AI/LLM tests
├── fixtures/          # Test data (already created)
├── config/            # Test configs (already created)
├── scripts/           # Execution scripts (already created)
└── reports/           # Test reports (generated after execution)
```

---

## 🧪 Step 2: Run Tests

### Prerequisites

1. **Backend running**: `cd backend && uvicorn app.main:app --reload`
2. **Frontend running**: `cd frontend && npm run dev`

### Run All Tests

**Windows (PowerShell)**:
```powershell
cd Cursor
.\qa-tests\scripts\run-all-tests.ps1
```

**Linux/Mac (Bash)**:
```bash
cd Cursor
./qa-tests/scripts/run-all-tests.sh
```

### Run Specific Test Suite

**Frontend**:
```bash
cd frontend
npx playwright test ../qa-tests/frontend/
```

**Backend**:
```bash
cd backend
pytest qa-tests/backend/ -v
```

**Integration**:
```bash
cd backend
pytest qa-tests/integration/ -v
```

---

## 📊 Step 3: View Reports

After test execution, reports are in `qa-tests/reports/`:

- **HTML Report**: `reports/html-report/index.html`
- **Coverage Report**: `reports/htmlcov/index.html`
- **Playwright Report**: `reports/playwright-report/index.html`

---

## 📚 Documentation

- **README.md** - Overview and test structure
- **TESTSPRITE_GUIDE.md** - TestSprite MCP usage guide
- **TESTSPRITE_USAGE.md** - Detailed usage instructions
- **TESTSPRITE_INTEGRATION.md** - Complete integration guide

---

## 🎯 Next Steps

1. ✅ **Folder structure created** - Done!
2. ✅ **Configuration files created** - Done!
3. ✅ **Test scripts created** - Done!
4. ⏳ **Generate tests with TestSprite** - **DO THIS NOW!**
5. ⏳ **Execute tests** - After generation
6. ⏳ **Review reports** - After execution

---

## 💡 Tips

- **TestSprite MCP** is already configured in `.cursor/mcp.json`
- Use the **Quick Start command** above to generate all tests at once
- TestSprite will **auto-heal** brittle tests automatically
- Review **test plans** in `qa-tests/reports/test-plans/` after generation

---

**Ready to generate tests!** Copy the command above and paste it into Cursor Chat.

