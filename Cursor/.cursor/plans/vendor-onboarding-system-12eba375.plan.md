<!-- 12eba375-06e7-480b-bc0b-d6adc4c8f8fc 321896ec-57b7-41fc-a467-a60bd24a0c50 -->
# Intelligent Vendor Onboarding System - Development Plan

## Project Overview

Build a production-grade vendor onboarding platform where procurement teams invite vendors, and AI agents automatically validate documents, check compliance, and generate follow-up communications. The system will score **50% on AI-Assisted Development** for the hackathon.

## Technology Stack Confirmed

- **Backend**: FastAPI (async) + AGNO AgentOS
- **Frontend**: Next.js 14 (App Router, TypeScript)
- **Database**: Azure Cosmos DB (MongoDB API)
- **AI Services**: Azure OpenAI (GPT-4), Azure Document Intelligence
- **Storage**: Azure Blob Storage
- **Email**: Azure Communication Services
- **Auth**: Python PyJWT (built-in, no external services)
- **Deployment**: Azure Web App via Azure DevOps
- **Config**: .env file for all secrets

## Phase 1: Project Foundation & Setup (4-6 hours)

### 1.1 Repository & Project Structure

Create monorepo structure:

```
intelligent-vendor-onboarding/
├── backend/
│   ├── app/
│   │   ├── agents/ (AGNO agents)
│   │   ├── core/ (config, security, logging)
│   │   ├── models/ (Pydantic schemas)
│   │   ├── routers/ (API endpoints)
│   │   ├── services/ (Azure service wrappers)
│   │   └── main.py
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── app/ (Next.js pages)
│   │   ├── components/
│   │   ├── lib/ (API client, utils)
│   │   └── types/
│   ├── package.json
│   └── .env.local.example
├── docs/
│   ├── ARCHITECTURE.md
│   └── VIBE_CODING_LOG.md (CRITICAL for 50% score!)
├── .gitignore
└── README.md
```

### 1.2 Backend Dependencies

Install core packages:

- FastAPI, uvicorn, pydantic, pydantic-settings
- agno (AGNO AgentOS SDK)
- PyJWT, passlib[bcrypt], python-multipart
- azure-cosmos, azure-storage-blob, azure-ai-formrecognizer
- azure-communication-email, openai (Azure OpenAI SDK)
- python-dotenv, httpx

### 1.3 Frontend Dependencies

- next, react, typescript, tailwindcss
- @tanstack/react-query, axios, zod
- react-hook-form, @hookform/resolvers
- shadcn/ui components, lucide-react, recharts

### 1.4 Configuration Setup

Create `.env` file structure with all required keys:

- Azure Cosmos DB (endpoint, key, database name)
- Azure OpenAI (endpoint, key, deployment name)
- Azure Document Intelligence (endpoint, key)
- Azure Blob Storage (connection string, container)
- Azure Communication Services (connection string, sender email)
- JWT secret key, algorithm, expiry settings
- Frontend URL, backend URL

## Phase 2: Data Models & Schemas (3-4 hours)

### 2.1 Pydantic Models (from Appendix)

Implement ALL data structures from Requirements.md Appendix:

**Vendor Details Request Form** (`models/vendor_request.py`):

- vendor_name: str (required)
- vendor_email: EmailStr (required)
- contact_person: Optional[str]
- contact_number: Optional[str]
- vendor_category: Optional[str]
- remarks: Optional[str]

**Business Details Form** (`models/business_details.py`):

- legal_business_name: str (required, alphanumeric)
- business_registration_number: str (required, unique)
- business_type: Literal["Sole Proprietorship", "LLC", "Corporation", "Partnership"]
- year_established: int (1800 to current year)
- business_address: str (multi-line)
- number_of_employees: Optional[int] (positive)
- industry_sector: str (required)
- business_pdf: UploadFile (required)

**Contact Details Form** (`models/contact_details.py`):

- primary_contact_name: str (alphabets only)
- job_title: str
- email_address: EmailStr
- phone_number: str (valid phone format)
- secondary_contact_name: Optional[str]
- secondary_contact_email: Optional[EmailStr]
- website: Optional[HttpUrl]
- contact_pdf: UploadFile

**Banking & Payment Form** (`models/banking_details.py`):

- bank_name: str
- account_holder_name: str (must match business name)
- account_number: str (8-18 digits)
- account_type: Literal["Checking", "Savings", "Business"]
- routing_swift_code: str (valid format)
- iban: Optional[str] (valid IBAN format)
- payment_terms: str
- currency: str
- banking_pdf: UploadFile

**Compliance & Certifications Form** (`models/compliance.py`):

- tax_identification_number: str
- business_license_number: str
- license_expiry_date: date (future date)
- insurance_provider: str
- insurance_policy_number: str
- insurance_expiry_date: date (future date)
- industry_certifications: Optional[str]
- compliance_pdf: UploadFile

### 2.2 Vendor Status Enum

Define all statuses from Requirements.md:

- REQUESTED
- INVITATION_SENT
- WAITING_FOR_VENDOR_RESPONSE
- WAITING_FOR_MISSING_DATA
- WAITING_FOR_VALIDATION
- VALIDATED
- DENIED
- DELETED

### 2.3 Database Collections Schema

Design Cosmos DB collections:

- **vendors**: Main vendor records with all form data
- **otps**: OTP storage with TTL (5 minutes)
- **followups**: Follow-up communication history
- **validation_results**: Document validation results with confidence scores

## Phase 3: Core Backend Services (4-5 hours)

### 3.1 Configuration Management (`core/config.py`)

- Load from .env using pydantic-settings
- Validate all required Azure service credentials
- Environment-based configuration (dev, staging, prod)

### 3.2 Security Module (`core/security.py`)

Implement Python native JWT:

- `create_access_token()` using PyJWT
- `verify_token()` with signature validation
- `hash_password()` using bcrypt
- `verify_password()` for OTP validation
- `generate_otp()`: 6-digit random code
- Rate limiting logic (5 OTP per hour per email)

### 3.3 Azure Service Wrappers (`services/`)

**Cosmos DB Service** (`cosmos_service.py`):

- Connection pooling
- CRUD operations with error handling
- Query methods with filters
- TTL document creation for OTPs

**Blob Storage Service** (`blob_service.py`):

- Upload PDF with unique blob name
- Generate SAS token for secure access
- Download blob for processing
- Delete blob on vendor deletion

**Document Intelligence Service** (`document_intelligence_service.py`):

- Parse Business.pdf → extract business details
- Parse Contact.pdf → extract contact info
- Parse Banking.pdf → extract banking info
- Parse Compliance.pdf → extract compliance data
- Return structured data + confidence scores

**Email Service** (`email_service.py`):

- Send invitation email with secure link
- Send OTP email
- Send follow-up emails (auto/manual)
- Email template rendering

**OpenAI Service** (`openai_service.py`):

- Call Azure OpenAI for follow-up generation
- Structured output (JSON mode)
- Token usage tracking
- Retry logic with exponential backoff

## Phase 4: AGNO Multi-Agent System (6-8 hours)

### 4.1 AGNO Setup (`agents/__init__.py`)

- Initialize AGNO runtime with Azure Cosmos storage
- Configure agent communication bus
- Set up agent registry

### 4.2 Agent Implementation

**OrchestratorAgent** (`orchestrator.py`):

- Master coordinator receiving API requests
- Delegates to specialized agents
- Manages workflow state transitions
- Handles error recovery and retries
- Logs all agent activities

**VendorIntakeAgent** (`vendor_intake.py`):

- Create vendor record in Cosmos DB
- Generate secure onboarding token (UUID + 48hr expiry)
- Trigger email invitation
- Update vendor status

**AuthenticationAgent** (`authentication.py`):

- Generate OTP (6 digits)
- Hash OTP with bcrypt + salt
- Store in Cosmos with 5-min TTL
- Verify OTP on submission
- Generate JWT tokens on success
- Rate limiting enforcement

**DocumentIntelligenceAgent** (`document_intel.py`):

- Receive blob URL and form data
- Call Azure Document Intelligence
- Extract structured data from PDF
- Calculate confidence scores per field
- Return validation-ready results

**ValidationAgent** (`validation.py`):

- Cross-reference PDF data vs form data
- Business rule validation (e.g., expiry dates)
- Field-by-field comparison with fuzzy matching
- Generate validation report with mismatches
- Confidence scoring (>85% = auto-pass)

**CommunicationAgent** (`communication.py`):

- Identify follow-up triggers (missing data, low confidence, delays)
- Build sanitized context object (NO sensitive data)
- Call Azure OpenAI with guard-railed prompt
- Hallucination detection (regex patterns for account numbers, etc.)
- Auto-send if confidence ≥85%, else draft for review
- Log all LLM interactions with token usage

**InsightsAgent** (`insights.py`):

- Calculate dashboard metrics (vendor counts by status)
- Compute average onboarding time
- Track pending follow-ups
- Generate trend data for charts

### 4.3 LLM Guardrails Implementation

System prompt for Azure OpenAI:

```
You are a professional procurement assistant. Generate polite follow-up emails.
CRITICAL RULES:
- NEVER invent bank account numbers, license numbers, or sensitive data
- ONLY reference facts from provided context
- If uncertain, write [NEEDS_HUMAN_REVIEW]
- Keep email under 150 words
Output JSON: {subject, body, confidence_score, requires_review}
```

Hallucination detection patterns:

- Account numbers: `\d{10,18}`
- IBAN-like: `\b[A-Z]{2}\d{2}[A-Z0-9]{1,30}\b`
- SWIFT-like: `\b[A-Z0-9]{8,11}\b`

## Phase 5: API Endpoints (5-6 hours)

### 5.1 Authentication Routes (`routers/auth.py`)

- `POST /api/auth/send-otp`: Request OTP (rate-limited)
- `POST /api/auth/verify-otp`: Verify OTP + issue JWT
- `POST /api/auth/refresh-token`: Refresh JWT
- `POST /api/auth/logout`: Invalidate token

### 5.2 Procurement Routes (`routers/procurement.py`)

- `POST /api/procurement/vendor-request`: Create vendor + send invitation
- `GET /api/procurement/vendors`: List all vendors (filters, search, pagination)
- `GET /api/procurement/vendors/{id}`: Detailed vendor view
- `PUT /api/procurement/vendors/{id}/validate`: Approve vendor
- `PUT /api/procurement/vendors/{id}/deny`: Reject vendor with reason
- `DELETE /api/procurement/vendors/{id}`: Soft/hard delete
- `GET /api/procurement/dashboard/metrics`: Dashboard insights
- `GET /api/procurement/vendors/{id}/export-pdf`: Export vendor report

### 5.3 Vendor Onboarding Routes (`routers/vendor.py`)

- `POST /api/vendor/onboard/business`: Submit Business Details + PDF
- `POST /api/vendor/onboard/contact`: Submit Contact Details + PDF
- `POST /api/vendor/onboard/banking`: Submit Banking Details + PDF
- `POST /api/vendor/onboard/compliance`: Submit Compliance + PDF
- `GET /api/vendor/onboard/progress`: Get completion percentage
- `GET /api/vendor/validation-results/{section}`: Get validation results

### 5.4 Follow-up Routes (`routers/followups.py`)

- `GET /api/followups`: List all follow-ups (for dashboard)
- `POST /api/followups/manual`: Trigger manual follow-up
- `GET /api/followups/{id}`: Get follow-up details
- `PUT /api/followups/{id}/approve`: Approve draft follow-up

Each endpoint workflow:

1. Validate request with Pydantic
2. Verify JWT token (except public endpoints)
3. Delegate to OrchestratorAgent
4. Return structured response with proper HTTP status

## Phase 6: Frontend Implementation (8-10 hours)

### 6.1 API Client Setup (`lib/api-client.ts`)

- Axios instance with base URL
- Request interceptor: Add JWT from cookie
- Response interceptor: Handle 401 (refresh token)
- Error handling with toast notifications

### 6.2 Authentication Pages

**OTP Login** (`app/auth/login/page.tsx`):

- Email input field
- "Send OTP" button with loading state
- Countdown timer (60s) before resend
- Error messages for rate limiting

**OTP Verification** (`app/auth/verify/page.tsx`):

- 6-digit OTP input (auto-focus next field)
- "Verify" button
- Resend OTP option
- Redirect to onboarding on success

### 6.3 Procurement Dashboard (`app/procurement/dashboard/page.tsx`)

**Metrics Cards** (shadcn/ui Card):

- Total Vendors
- Pending Validation
- Validated Vendors
- Average Onboarding Time
- Pending Follow-ups

**Vendor List Table** (shadcn/ui DataTable):

- Columns: Name, Email, Category, Status, Created Date, Actions
- Status badges with color coding (from Requirements.md statuses)
- Search bar (name, email)
- Filters: Status dropdown, Category dropdown, Date range
- Pagination (20 per page)
- Sort by column (click header)

**Charts** (Recharts):

- Bar chart: Vendors by Status
- Line chart: Onboarding Trend (last 30 days)

**Actions**:

- "Request New Vendor" button → opens form modal
- Click row → navigate to detailed vendor view

### 6.4 Vendor Request Form (`app/procurement/request-vendor/page.tsx`)

Implement form with react-hook-form + Zod:

- Vendor Name (required)
- Vendor Email (required, email validation)
- Contact Person (optional)
- Contact Number (optional, phone format)
- Vendor Category (dropdown, optional)
- Remarks (textarea, optional)
- Submit button with loading spinner

### 6.5 Detailed Vendor View (`app/procurement/vendor/[id]/page.tsx`)

**Vendor Summary Card**:

- Name, email, category
- Status badge (dynamic color)
- Created date, last updated
- Assigned procurement officer

**Tabs** (shadcn/ui Tabs):

- Business Details
- Contact Details
- Banking & Payment
- Compliance & Certifications

Each tab shows:

- Form data in read-only fields
- PDF validation results (side-by-side comparison)
- Confidence scores with progress bars
- Mismatches highlighted in red
- Download original PDF button

**Activity Timeline** (vertical timeline component):

- All actions chronologically: invitation sent, OTP verified, forms submitted, follow-ups sent, status changes
- Timestamp, actor, action description
- Icon per action type

**Actions Panel**:

- Validate Vendor (green button) → confirm dialog
- Deny Vendor (red button) → modal with reason textarea
- Request Clarification (blue button) → manual follow-up form
- Delete Vendor (gray button) → confirm dialog with soft/hard delete option
- Export Report (outline button) → download PDF

### 6.6 Vendor Onboarding Portal (`app/vendor/onboard/[token]/page.tsx`)

**Multi-Step Wizard**:

- Progress stepper (4 steps): Business → Contact → Banking → Compliance
- Each step is a separate form component
- "Save as Draft" button (auto-save every 30s)
- "Back" and "Next" buttons
- Final step: "Submit for Review" button

**Form Components** (`components/forms/`):

**BusinessDetailsForm.tsx**:

- All fields from Business Details schema
- File upload zone (drag & drop, PDF only, max 5MB)
- Real-time validation with error messages
- Format examples for each field
- Submit → Upload PDF to backend → Show loading → Display validation results

**ContactDetailsForm.tsx**: Similar structure for contact fields + PDF upload

**BankingForm.tsx**: Banking fields + validation + PDF upload

- Account number: 8-18 digits validation
- IBAN: optional but validated if provided
- Account holder must match business name

**ComplianceForm.tsx**: Compliance fields + PDF upload

- Date pickers for expiry dates
- Validation: dates must be in future

Each form submission:

1. Validate with Zod
2. Upload file to `/api/vendor/onboard/{section}`
3. Show loading spinner with "Validating document..."
4. Display results: ✅ matches, ❌ mismatches, ⚠️ low confidence
5. Allow corrections if mismatches detected
6. Proceed to next step when validation passes

**Success Page** (`app/vendor/onboard/success/page.tsx`):

- Confirmation message
- Vendor ID for reference
- Expected timeline for review
- Contact information for questions

### 6.7 Reusable Components (`components/`)

**StatusBadge.tsx**: Color-coded badges for all vendor statuses (from Requirements.md)

**MetricsCard.tsx**: Dashboard metric display with icon, value, trend indicator

**FileUploadZone.tsx**: Drag-and-drop file upload with preview, validation

**DataTable.tsx**: Sortable, filterable, paginated table component

**ActivityTimeline.tsx**: Vertical timeline for communication history

**ValidationResults.tsx**: Side-by-side comparison of form vs PDF data

**LoadingSpinner.tsx**, **ErrorBoundary.tsx**, **Toast.tsx**: Utilities

## Phase 7: Testing & Quality Assurance (4-5 hours)

### 7.1 Backend Unit Tests (`tests/unit/`)

Test files for each component:

- `test_security.py`: JWT generation, OTP hashing, validation
- `test_services.py`: Azure service wrappers with mocked responses
- `test_agents/`: Each agent with mocked MCP calls
- `test_validators.py`: Business rule validation logic

Target: >80% coverage

### 7.2 Backend Integration Tests (`tests/integration/`)

- `test_auth_flow.py`: Complete OTP flow end-to-end
- `test_onboarding_flow.py`: Full vendor onboarding workflow
- `test_document_validation.py`: PDF upload + AI validation
- `test_followup_flow.py`: Auto follow-up generation

Use pytest fixtures for test database and mocked Azure services

### 7.3 Frontend Component Tests (`__tests__/`)

- Form validation tests
- User interaction tests (button clicks, form submission)
- Loading state tests
- Error state tests

### 7.4 Security Testing

- Input sanitization tests (SQL injection, XSS)
- JWT token expiry and refresh tests
- Rate limiting tests (OTP requests)
- File upload size and type validation

### 7.5 AI Testing

- LLM guardrail tests (hallucination detection)
- Confidence scoring accuracy
- Follow-up email tone and relevance
- Context boundaries enforcement

## Phase 8: Azure DevOps Deployment (3-4 hours)

### 8.1 Azure Resources Setup

Provision via Azure Portal:

- Azure Cosmos DB (MongoDB API, serverless)
- Azure OpenAI (GPT-4o deployment)
- Azure Document Intelligence (S0 tier)
- Azure Blob Storage (Standard, LRS)
- Azure Communication Services
- Azure Web App (Python 3.11, Linux)

### 8.2 Azure DevOps Pipeline (`azure-pipelines.yml`)

```yaml
trigger:
  - main

stages:
  - stage: Test
    jobs:
      - job: BackendTests
        steps:
          - task: UsePythonVersion@0
          - script: pip install -r requirements.txt
          - script: pytest tests/ --cov
          
      - job: FrontendTests
        steps:
          - task: NodeTool@0
          - script: npm ci
          - script: npm test

  - stage: Deploy
    jobs:
      - job: DeployBackend
        steps:
          - task: AzureWebApp@1
            inputs:
              azureSubscription: 'YOUR_SUBSCRIPTION'
              appName: 'vendor-onboarding-api'
              package: '$(System.DefaultWorkingDirectory)'
```

### 8.3 Environment Variables

Configure in Azure Web App settings:

- All .env values as Application Settings
- Connection strings in Connection Strings section
- Enable Always On
- Set Python version to 3.11

### 8.4 Frontend Deployment

Deploy to Vercel:

- Connect GitHub repository
- Set environment variables
- Configure build command: `npm run build`
- Set output directory: `.next`

## Phase 9: Documentation & Deliverables (3-4 hours)

### 9.1 VIBE_CODING_LOG.md (CRITICAL - 50% of score!)

Document every AI-assisted session:

```markdown
## Session 1: Project Setup (2 hours)
**AI Tool**: Cursor IDE
**Task**: Generate complete project structure
**Prompt**: "Create FastAPI + Next.js monorepo with AGNO AgentOS..."
**Generated**: 50 files, 2000+ lines
**Time Saved**: ~3 hours
**Quality**: 95% - minor tweaks to config

## Session 2: Agent Implementation (3 hours)
**AI Tool**: GitHub Copilot
**Task**: Implement DocumentIntelligenceAgent
**Biggest Challenge**: Cross-validation logic with fuzzy matching
**AI Contribution**: Suggested using fuzzywuzzy library
**Result**: Improved accuracy by 15%
**Lines Generated**: ~400 lines
**Time Saved**: ~2 hours
```

Include:

- Total lines of code generated by AI
- Time saved estimates
- Accuracy/quality ratings
- Biggest challenge solved with AI
- Screenshots of AI interactions

### 9.2 Architecture Diagram

Create diagram showing:

- User flows (procurement vs vendor)
- Backend components (FastAPI, AGNO agents)
- Azure services integration
- Data flow arrows
- Security boundaries

### 9.3 README.md

Include:

- Project overview
- Architecture summary
- Setup instructions (local + deployment)
- Environment variables list
- API documentation link
- Testing instructions
- Demo credentials

### 9.4 API Documentation

- OpenAPI/Swagger auto-generated from FastAPI
- Accessible at `/docs` endpoint
- All endpoints documented with examples

### 9.5 Presentation Deck (PPT)

Slides covering:

1. Title + Team
2. Problem Statement
3. Solution Overview
4. Architecture Diagram
5. AI-Assisted Development Highlights
6. Biggest Challenge Solved (LLM Guardrails)
7. AGNO Multi-Agent System
8. Document Intelligence Demo
9. Metrics & Impact (time saved, accuracy, etc.)
10. Security Measures
11. Demo Time
12. Future Scope

## Phase 10: Demo Preparation (2-3 hours)

### 10.1 Test Data Setup

Create 5 sample vendors in different states:

- 1 pending invitation
- 1 in progress (partial forms)
- 1 waiting for validation
- 1 validated
- 1 denied

Pre-upload sample PDFs for quick demo

### 10.2 Demo Script (20 minutes)

```
0-2 min: Problem statement + architecture
2-5 min: Procurement creates vendor request → email sent
5-8 min: Vendor OTP login → starts onboarding
8-11 min: Upload PDF → AI validation (show confidence scores)
11-13 min: Auto follow-up generation (show LLM guardrails)
13-15 min: Procurement dashboard (metrics, charts)
15-17 min: Detailed vendor view (validation results)
17-19 min: Code walkthrough (AGNO agents, guardrails)
19-20 min: Metrics & future scope
```

### 10.3 Backup Plan

- Local deployment ready as fallback
- Screen recording of full demo flow
- Screenshots of all key features
- Postman collection for API demo

### 10.4 Q&A Preparation

Prepare answers for:

- How do LLM guardrails work?
- How does AGNO orchestration work?
- What's the document validation accuracy?
- How do you handle rate limiting?
- What's the security model?
- How would you scale this?

## Success Metrics

- **Functional Completeness**: 100% of core flows working
- **Test Coverage**: >80% backend, >60% frontend
- **API Response Time**: <500ms (95th percentile)
- **Document Validation**: >90% accuracy
- **AI Contribution**: >70% of code AI-generated
- **VIBE_CODING_LOG**: Comprehensive evidence of AI usage

## Timeline Summary

- Phase 1-2: Day 1 (8 hours)
- Phase 3-4: Day 2 (10 hours)
- Phase 5-6: Day 3 (13 hours)
- Phase 7-8: Day 4 (7 hours)
- Phase 9-10: Day 5 (5 hours)

**Total**: ~43 hours (5-6 days with breaks)

## Critical Success Factors

1. ✅ VIBE_CODING_LOG.md maintained from day 1 (50% of score!)
2. ✅ All appendix data structures implemented exactly
3. ✅ PDF validation for ALL 4 form sections
4. ✅ AGNO AgentOS properly integrated
5. ✅ LLM guardrails prevent hallucination
6. ✅ Working demo with no breaks
7. ✅ Azure deployment fully operational
8. ✅ Clean, professional UI with shadcn/ui

### To-dos

- [ ] Phase 1: Project Foundation - Create monorepo structure, install dependencies, configure .env
- [ ] Phase 2: Data Models - Implement all Pydantic models from Requirements.md appendix (5 forms)
- [ ] Phase 3: Backend Services - Security (PyJWT), Azure wrappers (Cosmos, Blob, Document Intelligence, Email, OpenAI)
- [ ] Phase 4: AGNO Agents - Implement 7 agents (Orchestrator, VendorIntake, Auth, DocumentIntel, Validation, Communication, Insights)
- [ ] Phase 5: API Endpoints - Auth routes, Procurement routes, Vendor onboarding routes, Follow-up routes
- [ ] Phase 6: Frontend - Auth pages, Procurement dashboard, Vendor request form, Detailed vendor view, Onboarding portal with 4-step wizard
- [ ] Phase 7: Testing - Unit tests (>80% coverage), integration tests, security tests, AI guardrail tests
- [ ] Phase 8: Azure Deployment - Provision Azure resources, configure Azure DevOps pipeline, deploy to Web App
- [ ] Phase 9: Documentation - VIBE_CODING_LOG.md (CRITICAL), Architecture diagram, README, API docs, PPT presentation
- [ ] Phase 10: Demo Prep - Test data setup, demo script practice, backup plan, Q&A preparation