# 🚀 ULTIMATE CURSOR IDE MASTER PROMPT
## Intelligent Vendor Onboarding System with AGNO OS + Azure

---

## 📋 PROJECT DIRECTIVE

**TO:** Cursor IDE Development Agent with MCP Server Access  
**FROM:** Technical Architect  
**DATE:** November 15, 2025  
**PROJECT:** Build Smart - Intelligent Vendor Onboarding Challenge  
**EVALUATION DATES:** L1 - Nov 17 | L2 - Nov 18-19, 2025

---

## 🎯 MISSION CRITICAL CONTEXT

You are my **Lead Multi-Agent Systems Architect** specializing in:
- AGNO AgentOS orchestration
- Azure AI Services ecosystem
- Production-grade FastAPI backends
- Next.js 14 with exceptional UI/UX
- MCP (Model Context Protocol) integrations

**WINNING CRITERIA (TOTAL: 100 POINTS)**
- ✅ **50%** - Vibe Coding Excellence (AI-Assisted Development)
- ✅ **20%** - Functional Completeness & Live Demo
- ✅ **10%** - Technical Creativity & Problem-Solving
- ✅ **10%** - Solution Design & Build Quality
- ✅ **5%** - User Experience & Flow
- ✅ **5%** - Communication & Future Scope

---

## 🏗️ ARCHITECTURE FOUNDATION

### **Technology Stack (NON-NEGOTIABLE)**

**Backend Tier:**
- **Agent Runtime:** AGNO AgentOS (primary orchestration layer)
- **API Framework:** FastAPI with async/await patterns
- **Database:** Azure Cosmos DB (MongoDB API) for agent memory & app data
- **Document Processing:** Azure Document Intelligence (Form Recognizer)
- **AI/LLM:** Azure OpenAI (GPT-4o for reasoning, embeddings)
- **Authentication:** Email-based OTP + JWT tokens
- **Email Service:** Azure Communication Services
- **File Storage:** Azure Blob Storage (PDF documents)

**Frontend Tier:**
- **Framework:** Next.js 14 (App Router)
- **Language:** TypeScript (strict mode)
- **Styling:** Tailwind CSS + shadcn/ui components
- **State Management:** React Query / TanStack Query
- **Charts:** Recharts for dashboard visualizations
- **Forms:** React Hook Form + Zod validation

**DevOps & Infrastructure:**
- **CI/CD:** GitHub Actions
- **Monitoring:** Azure Application Insights
- **Secrets:** Azure Key Vault (NO hardcoded values)
- **Deployment:** Azure Container Apps (backend) + Vercel (frontend)

---

## 🤖 MULTI-AGENT ARCHITECTURE (AGNO OS)

### **Agent Hierarchy & Responsibilities**

```
┌─────────────────────────────────────────────────┐
│         ORCHESTRATOR AGENT (Master)             │
│  - Routes requests to specialized agents        │
│  - Manages workflow state & transitions         │
│  - Handles error recovery & retries             │
└─────────────────────────────────────────────────┘
                      │
        ┌─────────────┼─────────────┬─────────────┐
        ▼             ▼             ▼             ▼
┌─────────────┐ ┌──────────────┐ ┌────────────┐ ┌─────────────┐
│   VENDOR    │ │   DOCUMENT   │ │ VALIDATION │ │COMMUNICATION│
│  INTAKE     │ │ INTELLIGENCE │ │   AGENT    │ │   AGENT     │
│   AGENT     │ │    AGENT     │ │            │ │             │
└─────────────┘ └──────────────┘ └────────────┘ └─────────────┘
│               │                │              │
│ - Send OTP    │ - Parse PDFs   │ - Cross-ref  │ - Email      │
│ - Create link │ - Extract data │   fields     │   templates  │
│ - Track status│ - OCR fallback │ - Compliance │ - Follow-ups │
└───────────────┘ └──────────────┘ └────────────┘ └─────────────┘
```

### **MCP Tool Integration Points**

Your Cursor IDE has access to these MCP servers:

```javascript
// Document Processing
mcp://azure-doc-intelligence/analyze
  Input: { file_url: string, model: "prebuilt-document" }
  Output: { fields: {}, confidence: float, raw_text: string }

// Database Operations
mcp://cosmosdb/query
  Input: { container: string, query: object, partition_key?: string }
  Output: { items: [], continuation_token?: string }

mcp://cosmosdb/upsert
  Input: { container: string, item: object, partition_key: string }
  Output: { item: object, _etag: string }

// Email Communications
mcp://azure-communication/send-email
  Input: { to: string, template_id: string, data: object }
  Output: { message_id: string, status: "queued" | "sent" }

// AI/LLM Operations
mcp://azure-openai/chat
  Input: { 
    model: "gpt-4o", 
    messages: [],
    response_format?: { type: "json_object" },
    temperature?: float
  }
  Output: { content: string, tokens: {}, finish_reason: string }

// Blob Storage
mcp://azure-blob/upload
  Input: { container: string, blob_name: string, data: base64 }
  Output: { url: string, md5: string }
```

---

## 📐 PROJECT STRUCTURE (MONOREPO)

```
intelligent-vendor-onboarding/
├── .github/
│   └── workflows/
│       ├── backend-ci.yml          # Pytest, mypy, coverage
│       ├── frontend-ci.yml         # ESLint, TypeScript, build
│       └── deploy.yml              # Azure deployment
│
├── backend/
│   ├── .env.example                # ALL environment variables
│   ├── requirements.txt            # Python dependencies
│   ├── pyproject.toml              # Project metadata
│   ├── pytest.ini                  # Test configuration
│   │
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                 # FastAPI application entry
│   │   │
│   │   ├── core/
│   │   │   ├── config.py           # Settings (from env vars)
│   │   │   ├── security.py         # JWT, OTP, hashing
│   │   │   ├── dependencies.py     # FastAPI dependencies
│   │   │   └── logging_config.py   # Structured logging
│   │   │
│   │   ├── agents/                 # AGNO AgentOS agents
│   │   │   ├── __init__.py
│   │   │   ├── base_agent.py       # Abstract base class
│   │   │   ├── orchestrator.py     # Master orchestrator
│   │   │   ├── vendor_intake.py    # Vendor request handling
│   │   │   ├── document_intel.py   # PDF parsing & validation
│   │   │   ├── validator.py        # Business rule validation
│   │   │   └── communications.py   # Email & follow-ups
│   │   │
│   │   ├── workflows/              # Multi-agent workflows
│   │   │   ├── onboarding_flow.py  # End-to-end onboarding
│   │   │   ├── validation_flow.py  # Document validation
│   │   │   └── followup_flow.py    # Automated follow-ups
│   │   │
│   │   ├── models/                 # Pydantic & DB models
│   │   │   ├── vendor.py
│   │   │   ├── document.py
│   │   │   ├── followup.py
│   │   │   └── user.py
│   │   │
│   │   ├── schemas/                # API request/response
│   │   │   ├── vendor_request.py
│   │   │   ├── onboarding.py
│   │   │   └── auth.py
│   │   │
│   │   ├── services/               # Business logic
│   │   │   ├── cosmos_service.py   # Cosmos DB wrapper
│   │   │   ├── blob_service.py     # Azure Blob Storage
│   │   │   ├── email_service.py    # Azure Communication
│   │   │   ├── otp_service.py      # OTP generation/verify
│   │   │   └── pdf_parser.py       # Document Intelligence
│   │   │
│   │   ├── routers/                # API endpoints
│   │   │   ├── health.py           # Health checks
│   │   │   ├── auth.py             # OTP auth endpoints
│   │   │   ├── procurement.py      # Procurement dashboard
│   │   │   ├── vendor.py           # Vendor onboarding
│   │   │   └── admin.py            # Admin operations
│   │   │
│   │   └── utils/
│   │       ├── validators.py       # Custom validators
│   │       ├── exceptions.py       # Custom exceptions
│   │       └── helpers.py          # Utility functions
│   │
│   └── tests/
│       ├── unit/                   # Unit tests
│       ├── integration/            # Integration tests
│       └── conftest.py             # Pytest fixtures
│
├── frontend/
│   ├── .env.local.example
│   ├── package.json
│   ├── tsconfig.json
│   ├── tailwind.config.ts
│   ├── next.config.js
│   │
│   ├── src/
│   │   ├── app/                    # Next.js App Router
│   │   │   ├── layout.tsx
│   │   │   ├── page.tsx            # Landing page
│   │   │   │
│   │   │   ├── auth/
│   │   │   │   ├── login/
│   │   │   │   └── verify-otp/
│   │   │   │
│   │   │   ├── procurement/        # Procurement dashboard
│   │   │   │   ├── page.tsx
│   │   │   │   ├── request-vendor/
│   │   │   │   └── [vendorId]/     # Detailed vendor view
│   │   │   │
│   │   │   └── vendor/             # Vendor onboarding
│   │   │       ├── onboard/[token]/
│   │   │       └── success/
│   │   │
│   │   ├── components/             # Reusable components
│   │   │   ├── ui/                 # shadcn/ui components
│   │   │   ├── forms/              # Form components
│   │   │   │   ├── BusinessDetailsForm.tsx
│   │   │   │   ├── ContactDetailsForm.tsx
│   │   │   │   ├── BankingForm.tsx
│   │   │   │   └── ComplianceForm.tsx
│   │   │   ├── dashboard/
│   │   │   │   ├── VendorList.tsx
│   │   │   │   ├── MetricsCards.tsx
│   │   │   │   ├── ActivityTimeline.tsx
│   │   │   │   └── StatusBadge.tsx
│   │   │   └── common/
│   │   │       ├── FileUpload.tsx
│   │   │       ├── LoadingSpinner.tsx
│   │   │       └── ErrorBoundary.tsx
│   │   │
│   │   ├── lib/
│   │   │   ├── api-client.ts       # Axios instance
│   │   │   ├── auth.ts             # Auth utilities
│   │   │   └── utils.ts            # Helper functions
│   │   │
│   │   └── types/
│   │       ├── vendor.ts
│   │       ├── api.ts
│   │       └── index.ts
│   │
│   └── public/
│       └── sample-docs/            # Sample PDFs
│
├── infrastructure/
│   ├── azure/
│   │   ├── main.bicep              # Azure resources
│   │   └── parameters.json
│   └── scripts/
│       └── setup-env.sh
│
├── docs/
│   ├── ARCHITECTURE.md
│   ├── API_DOCUMENTATION.md
│   ├── AGENT_WORKFLOWS.md
│   └── DEPLOYMENT.md
│
├── .gitignore
├── README.md
└── VIBE_CODING_LOG.md              # AI-assisted development log
```

---

## 🔐 SECURITY & CONFIGURATION REQUIREMENTS

### **Environment Variables Structure**

**Backend `.env.example`:**
```bash
# === CRITICAL: NO HARDCODED VALUES ===

# Azure Cosmos DB
COSMOS_ENDPOINT=https://{{YOUR_COSMOS}}.documents.azure.com:443/
COSMOS_KEY={{SECRET_COSMOS_KEY}}
COSMOS_DATABASE=vendor_onboarding
COSMOS_CONTAINER_VENDORS=vendors
COSMOS_CONTAINER_DOCUMENTS=documents
COSMOS_CONTAINER_FOLLOWUPS=followups
COSMOS_CONTAINER_OTPS=otps

# Azure OpenAI
AZURE_OPENAI_ENDPOINT=https://{{YOUR_OPENAI}}.openai.azure.com/
AZURE_OPENAI_KEY={{SECRET_OPENAI_KEY}}
AZURE_OPENAI_DEPLOYMENT_GPT4=gpt-4o
AZURE_OPENAI_API_VERSION=2024-08-01-preview

# Azure Document Intelligence
AZURE_DOC_INTEL_ENDPOINT=https://{{YOUR_REGION}}.api.cognitive.microsoft.com/
AZURE_DOC_INTEL_KEY={{SECRET_DOC_INTEL_KEY}}

# Azure Blob Storage
AZURE_STORAGE_CONNECTION_STRING={{SECRET_BLOB_CONNECTION}}
AZURE_STORAGE_CONTAINER_DOCUMENTS=vendor-documents

# Azure Communication Services (Email)
AZURE_COMMUNICATION_CONNECTION_STRING={{SECRET_ACS_CONNECTION}}
AZURE_COMMUNICATION_SENDER_EMAIL=noreply@{{YOUR_DOMAIN}}.com

# Application Security
JWT_SECRET_KEY={{SECRET_JWT_KEY}}
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=480
OTP_EXPIRY_MINUTES=10
OTP_LENGTH=6

# AGNO AgentOS
AGNO_RUNTIME_MODE=production
AGNO_LOG_LEVEL=INFO
AGNO_AGENT_TIMEOUT_SECONDS=120

# Rate Limiting
OTP_RATE_LIMIT_PER_EMAIL=5
OTP_RATE_LIMIT_WINDOW_HOURS=1

# LLM Guardrails
LLM_MAX_TOKENS=4000
LLM_TEMPERATURE=0.3
LLM_AUTO_SEND_CONFIDENCE_THRESHOLD=0.85
LLM_MONTHLY_TOKEN_LIMIT=1000000

# Application Settings
FRONTEND_URL=http://localhost:3000
BACKEND_URL=http://localhost:8000
ENVIRONMENT=development
LOG_LEVEL=DEBUG
```

**Frontend `.env.local.example`:**
```bash
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
NEXT_PUBLIC_ENVIRONMENT=development
```

### **Security Implementation Rules**

1. **NO HARDCODED SECRETS** - Immediate disqualification
2. **OTP Storage:** SHA-256 hashed with salt, TTL in Cosmos DB
3. **JWT Tokens:** Secure HttpOnly cookies, 8-hour expiry
4. **Rate Limiting:** 
   - 5 OTP requests per email per hour
   - 100 API requests per IP per minute
5. **Input Validation:** Pydantic models + custom validators
6. **CORS:** Whitelist frontend URL only
7. **File Uploads:** 
   - Max 5MB per file
   - Only PDF mime types
   - Virus scanning via Azure Defender (bonus)

---

## 🎯 CORE FUNCTIONAL REQUIREMENTS (FROM PROBLEM STATEMENT)

### **1. Vendor Onboarding Request (Procurement Team)**

**Endpoint:** `POST /api/procurement/vendor-request`

**Form Fields:**
- Vendor Name (required)
- Vendor Email (required, validated)
- Contact Person (optional)
- Contact Number (optional)
- Vendor Category (optional dropdown)
- Remarks (optional)

**Backend Logic:**
1. Validate input via Pydantic schema
2. Generate secure onboarding token (UUID + expiry)
3. Store vendor request in Cosmos DB (status: "Requested")
4. **Trigger VendorIntakeAgent:**
   - Compose email template
   - Send via Azure Communication Services
   - Email contains: `{FRONTEND_URL}/vendor/onboard/{token}`
5. Update vendor status to "Invitation Sent"
6. Return vendor ID to frontend

**Agent Workflow:**
```python
# AGNO AgentOS Pattern
@agno_agent(name="VendorIntakeAgent")
async def handle_vendor_request(vendor_data: dict) -> dict:
    """
    Orchestrates vendor invitation process
    """
    # Step 1: Persist to Cosmos via MCP
    vendor = await mcp_cosmosdb_upsert(
        container="vendors",
        item={
            "id": str(uuid4()),
            "status": "requested",
            "created_at": datetime.utcnow(),
            **vendor_data
        }
    )
    
    # Step 2: Generate secure token
    token = await generate_onboarding_token(vendor["id"])
    
    # Step 3: Send email via MCP
    email_result = await mcp_azure_communication_send(
        to=vendor["email"],
        template_id="vendor_invitation",
        data={
            "vendor_name": vendor["name"],
            "onboarding_link": f"{FRONTEND_URL}/vendor/onboard/{token}",
            "expiry_hours": 48
        }
    )
    
    # Step 4: Update status
    await mcp_cosmosdb_upsert(
        container="vendors",
        item={**vendor, "status": "invitation_sent"}
    )
    
    return {"vendor_id": vendor["id"], "status": "success"}
```

---

### **2. Vendor Onboarding Portal (Vendor Side)**

**Authentication Flow:**

**Step 2a: Email-based OTP Login**

`POST /api/auth/send-otp`
```json
{
  "email": "vendor@example.com",
  "token": "onboarding-token-from-email"
}
```

**Backend:**
1. Verify token validity (not expired, not used)
2. Check rate limit (5 per hour per email)
3. Generate 6-digit OTP
4. Hash OTP with SHA-256 + salt
5. Store in Cosmos with 10-min TTL
6. Send OTP via Azure Communication Services
7. Return success (don't reveal if email exists)

`POST /api/auth/verify-otp`
```json
{
  "email": "vendor@example.com",
  "otp": "123456",
  "token": "onboarding-token"
}
```

**Backend:**
1. Retrieve hashed OTP from Cosmos
2. Verify hash matches
3. Check expiry
4. Generate JWT token
5. Set HttpOnly cookie
6. Return vendor data + onboarding progress

---

**Step 2b: Multi-Step Onboarding Form**

**4 Progressive Forms (with save-as-draft):**

**Form 1: Business Details**
`POST /api/vendor/onboard/business`

**Fields (from problem statement):**
```typescript
{
  legal_business_name: string;      // Required, alphanumeric
  business_registration_number: string; // Required, unique
  business_type: "Sole Proprietorship" | "LLC" | "Corporation" | "Partnership"; // Required
  year_established: number;         // Required, 1800-2025
  business_address: string;         // Required, multi-line
  number_of_employees: number;      // Optional, positive
  industry_sector: string;          // Required, dropdown
  business_pdf: File;               // Required, PDF only
}
```

**Backend Processing:**
1. Validate each field (Pydantic + custom validators)
2. Upload PDF to Azure Blob Storage (via MCP)
3. **Trigger DocumentIntelligenceAgent:**
   - Call Azure Document Intelligence
   - Extract structured data from PDF
   - Cross-reference with form data
   - Calculate confidence scores
4. Store form data + validation results in Cosmos
5. Update vendor status: "business_details_submitted"

**Agent Implementation:**
```python
@agno_agent(name="DocumentIntelligenceAgent")
async def parse_and_validate_document(
    file_url: str, 
    form_data: dict,
    document_type: str
) -> dict:
    """
    Parses PDF using Azure Document Intelligence
    and validates against user-submitted form data
    """
    # Step 1: Analyze document via MCP
    parsed_data = await mcp_azure_doc_intel_analyze(
        file_url=file_url,
        model="prebuilt-document"
    )
    
    # Step 2: Extract relevant fields based on document type
    extracted_fields = extract_business_fields(parsed_data)
    
    # Step 3: Cross-validation
    validation_results = []
    for field, value in form_data.items():
        if field in extracted_fields:
            match = fuzzy_match(value, extracted_fields[field])
            validation_results.append({
                "field": field,
                "matches": match["score"] > 0.85,
                "confidence": match["score"],
                "form_value": value,
                "document_value": extracted_fields[field]
            })
    
    # Step 4: Determine overall validation status
    overall_confidence = sum(r["confidence"] for r in validation_results) / len(validation_results)
    
    return {
        "validation_results": validation_results,
        "overall_confidence": overall_confidence,
        "status": "valid" if overall_confidence > 0.85 else "needs_review",
        "extracted_data": extracted_fields
    }
```

**Form 2: Contact Details**
`POST /api/vendor/onboard/contact`

(Similar structure - reference problem statement PDF page 5)

**Form 3: Banking & Payment**
`POST /api/vendor/onboard/banking`

**Critical Validations:**
- Account Holder Name must match Legal Business Name
- Account Number: 8-18 digits
- Routing/SWIFT: Valid format check
- IBAN: Optional, validate if provided

**Form 4: Compliance & Certifications**
`POST /api/vendor/onboard/compliance`

**Critical Validations:**
- License Expiry Date: Must be future date
- Insurance Expiry Date: Must be future date
- Tax ID: Valid format for jurisdiction

---

### **3. Procurement Dashboard**

**Key Metrics (Top Cards):**
```typescript
{
  total_vendors: number;
  pending_validation: number;
  validated_vendors: number;
  denied_vendors: number;
  avg_onboarding_time_days: number;
  pending_followups: number;
}
```

**Vendor Status Breakdown:**
- `requested` - Email sent, not opened
- `invitation_sent` - Email sent
- `otp_verified` - Vendor logged in
- `onboarding_in_progress` - Forms partially filled
- `waiting_for_validation` - All forms submitted
- `validated` - Approved by procurement
- `denied` - Rejected
- `deleted` - Soft/hard deleted

**Vendor List View:**
- Filterable by status, category, date range
- Searchable by name, email
- Sortable by creation date, status
- Pagination (20 per page)
- Export to PDF

**Visual Components:**
- Recharts bar chart: Vendors by status
- Recharts line chart: Onboarding trend (last 30 days)
- Activity timeline: Recent actions

---

### **4. Detailed Vendor View**

**Route:** `/procurement/{vendor_id}`

**Sections:**
1. **Vendor Summary Card**
   - Name, email, category, status badge
   - Creation date, last updated
   - Assigned procurement officer

2. **Onboarding Progress**
   - Stepper component showing form completion
   - Each step with validation status icon

3. **Document Validation Results**
   - Table showing each document
   - Confidence scores
   - Download original PDF
   - View extracted data side-by-side

4. **Communication Timeline**
   - All emails sent (invitation, OTPs, follow-ups)
   - Timestamps, read receipts
   - Follow-up actions

5. **Action Buttons**
   - Validate Vendor (approve)
   - Deny Vendor (with reason)
   - Request Clarification (manual follow-up)
   - Delete Vendor (soft/hard)
   - Export Vendor Report (PDF)

---

### **5. Automated Follow-up Management**

**Trigger Conditions (from problem statement):**

1. **Missing Data** - Form incomplete after 24 hours
2. **Incorrect Data** - Validation confidence < 85%
3. **Incorrect File** - Document parsing failed
4. **Delayed Response** - No action after 48 hours
5. **Pending Response** - Awaiting vendor reply

**FollowUpAgent Implementation:**

```python
@agno_agent(name="FollowUpAgent")
async def generate_followup_message(
    vendor: dict,
    issue_type: str,
    validation_results: dict
) -> dict:
    """
    Uses Azure OpenAI to generate context-aware follow-up emails
    with strict guardrails to prevent hallucination
    """
    
    # Step 1: Build strict context object
    context = {
        "vendor_name": vendor["name"],
        "issue_type": issue_type,
        "missing_fields": validation_results.get("missing_fields", []),
        "incorrect_fields": validation_results.get("incorrect_fields", []),
        "onboarding_progress": vendor["progress_percentage"]
    }
    
    # Step 2: Craft system prompt with guardrails
    system_prompt = """
You are a professional procurement assistant. Generate a polite follow-up email.

CRITICAL RULES:
- NEVER invent bank account numbers, license numbers, or any sensitive data
- ONLY reference facts from the provided context object
- If you cannot determine a fact, write [NEEDS_HUMAN_REVIEW]
- Maintain professional, friendly tone
- Keep email under 150 words

Output JSON format:
{
  "subject": "...",
  "body": "...",
  "confidence": 0.0-1.0,
  "requires_review": boolean
}
"""
    
    user_prompt = f"""
Generate a follow-up email for:
Issue Type: {issue_type}
Context: {json.dumps(context, indent=2)}
"""
    
    # Step 3: Call Azure OpenAI via MCP
    llm_response = await mcp_azure_openai_chat(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        response_format={"type": "json_object"},
        temperature=0.3,
        max_tokens=800
    )
    
    # Step 4: Parse and validate LLM output
    email_draft = json.loads(llm_response["content"])
    
    # Step 5: Hallucination detection
    if contains_forbidden_patterns(email_draft["body"]):
        email_draft["requires_review"] = True
        email_draft["confidence"] = 0.0
    
    # Step 6: Auto-send logic
    if email_draft["confidence"] >= 0.85 and not email_draft["requires_review"]:
        # Auto-send via Azure Communication Services
        await mcp_azure_communication_send(
            to=vendor["email"],
            template_id="followup_dynamic",
            data={
                "subject": email_draft["subject"],
                "body": email_draft["body"],
                "vendor_name": vendor["name"]
            }
        )
        status = "sent"
    else:
        # Store as draft for human review
        status = "draft_pending_review"
    
    # Step 7: Log to Cosmos
    await mcp_cosmosdb_upsert(
        container="followups",
        item={
            "id": str(uuid4()),
            "vendor_id": vendor["id"],
            "issue_type": issue_type,
            "email_draft": email_draft,
            "status": status,
            "created_at": datetime.utcnow(),
            "created_by": "FollowUpAgent",
            "token_usage": llm_response["tokens"]
        }
    )
    
    return {"status": status, "email": email_draft}

def contains_forbidden_patterns(text: str) -> bool:
    """Detect potential hallucinated sensitive data"""
    patterns = [
        r'\d{10,18}',  # Account numbers
        r'\b[A-Z]{2}\d{2}[A-Z0-9]{1,30}\b',  # IBAN-like
        r'\b[A-Z0-9]{8,11}\b',  # SWIFT-like
    ]
    return any(re.search(p, text) for p in patterns)
```

---

## 🎨 UI/UX EXCELLENCE REQUIREMENTS

### **Design Principles**
1. **Modern & Professional** - Clean, corporate aesthetic
2. **Responsive** - Mobile-first, works on all devices
3. **Accessible** - WCAG 2.1 AA compliant
4. **Fast** - < 2s initial load, optimistic UI updates
5. **Delightful** - Smooth animations, micro-interactions

### **Component Library: shadcn/ui**
```bash
npx shadcn-ui@latest init
npx shadcn-ui@latest add button card form input table badge dialog alert
```

### **Key UI Components to Build**

**1. Multi-Step Form with Progress**
```typescript
// Use react-hook-form + zod
<FormWizard
  steps={[
    { title: "Business", component: BusinessDetailsForm },
    { title: "Contact", component: ContactDetailsForm },
    { title: "Banking", component: BankingForm },
    { title: "Compliance", component: ComplianceForm }
  ]}
  onComplete={handleSubmit}
  autosave={true}
  progressIndicator="stepper"
/>
```

**2. Dashboard Metrics Cards**
```typescript
<MetricsGrid>
  <MetricCard
    title="Total Vendors"
    value={metrics.total_vendors}
    trend={+12}
    icon={<UsersIcon />}
    color="blue"
  />
  <MetricCard
    title="Pending Validation"
    value={metrics.pending_validation}
    trend={-3}
    icon={<ClockIcon />}
    color="yellow"
  />
  {/* ... more cards */}
</MetricsGrid>
```

**3. Real-time Activity Timeline**
```typescript
<ActivityTimeline>
  {activities.map(activity => (
    <TimelineItem
      key={activity.id}
      timestamp={activity.timestamp}
      actor={activity.actor}
      action={activity.action}
      icon={getActivityIcon(activity.type)}
      status={activity.status}
    />
  ))}
</ActivityTimeline>
```

**4. File Upload with Drag & Drop**
```typescript
<FileUploadZone
  accept=".pdf"
  maxSize={5 * 1024 * 1024} // 5MB
  onUpload={async (file) => {
    // Upload to Azure Blob via backend
    const result = await uploadDocument(file);
    return result;
  }}
  showPreview={true}
  validationStatus={validationResults}
/>
```

**5. Status Badge System**
```typescript
const statusConfig = {
  requested: { color: "gray", label: "Requested" },
  invitation_sent: { color: "blue", label: "Invitation Sent" },
  otp_verified: { color: "indigo", label: "Logged In" },
  onboarding_in_progress: { color: "yellow", label: "In Progress" },
  waiting_for_validation: { color: "orange", label: "Pending Review" },
  validated: { color: "green", label: "Validated" },
  denied: { color: "red", label: "Denied" },
  deleted: { color: "gray", label: "Deleted" }
};

<StatusBadge status={vendor.status} config={statusConfig} />
```

**6. Data Table with Filters**
```typescript
<DataTable
  columns={vendorColumns}
  data={vendors}
  filters={[
    { field: "status", type: "select", options: statusOptions },
    { field: "category", type: "select", options: categories },
    { field: "created_at", type: "daterange" }
  ]}
  search={{ fields: ["name", "email"], placeholder: "Search vendors..." }}
  pagination={{ pageSize: 20 }}
  exportable={{ format: "pdf", filename: "vendors-export" }}
/>
```

---

## 🧪 TESTING STRATEGY

### **Backend Testing (Pytest)**

**Unit Tests (Coverage Target: > 80%)**
```python
# tests/unit/test_otp_service.py
async def test_generate_otp_creates_6_digit_code():
    otp = await otp_service.generate_otp("test@example.com")
    assert len(otp) == 6
    assert otp.isdigit()

async def test_verify_otp_success():
    email = "test@example.com"
    otp = await otp_service.generate_otp(email)
    result = await otp_service.verify_otp(email, otp)
    assert result is True

async def test_verify_otp_expired():
    # Mock time to simulate expiry
    pass

async def test_rate_limit_enforced():
    email = "test@example.com"
    for _ in range(5):
        await otp_service.generate_otp(email)
    
    with pytest.raises(RateLimitExceeded):
        await otp_service.generate_otp(email)
```

**Integration Tests**
```python
# tests/integration/test_onboarding_flow.py
async def test_end_to_end_vendor_onboarding(test_client, mock_azure_services):
    # Step 1: Procurement creates vendor request
    response = await test_client.post(
        "/api/procurement/vendor-request",
        json={"vendor_name": "Test Corp", "vendor_email": "test@example.com"}
    )
    assert response.status_code == 201
    vendor_id = response.json()["vendor_id"]
    
    # Step 2: Verify email was sent
    assert mock_azure_services.email_sent_count == 1
    
    # Step 3: Vendor requests OTP
    response = await test_client.post(
        "/api/auth/send-otp",
        json={"email": "test@example.com", "token": "test-token"}
    )
    assert response.status_code == 200
    
    # Step 4: Verify OTP
    otp = mock_azure_services.get_last_otp()
    response = await test_client.post(
        "/api/auth/verify-otp",
        json={"email": "test@example.com", "otp": otp}
    )
    assert response.status_code == 200
    assert "access_token" in response.cookies
    
    # Step 5: Submit business details
    response = await test_client.post(
        "/api/vendor/onboard/business",
        headers={"Cookie": response.cookies["access_token"]},
        json={...},
        files={"business_pdf": mock_pdf_file}
    )
    assert response.status_code == 200
```

**Agent Testing**
```python
# tests/agents/test_document_intelligence_agent.py
async def test_document_agent_parses_pdf_correctly(mock_azure_doc_intel):
    agent = DocumentIntelligenceAgent()
    
    result = await agent.parse_and_validate_document(
        file_url="https://example.blob.core.windows.net/test.pdf",
        form_data={"legal_business_name": "Acme Corp"},
        document_type="business"
    )
    
    assert result["overall_confidence"] > 0.85
    assert result["validation_results"][0]["matches"] is True

async def test_followup_agent_prevents_hallucination(mock_azure_openai):
    agent = FollowUpAgent()
    
    # Mock LLM to return sensitive data
    mock_azure_openai.set_response({
        "content": '{"subject": "Test", "body": "Your account 1234567890...", "confidence": 0.9}'
    })
    
    result = await agent.generate_followup_message(
        vendor={"name": "Test", "email": "test@example.com"},
        issue_type="missing_data",
        validation_results={}
    )
    
    # Should be flagged for review
    assert result["status"] == "draft_pending_review"
```

### **Frontend Testing**

**Component Tests (React Testing Library)**
```typescript
// __tests__/components/BusinessDetailsForm.test.tsx
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';

describe('BusinessDetailsForm', () => {
  it('validates required fields', async () => {
    render(<BusinessDetailsForm onSubmit={jest.fn()} />);
    
    const submitButton = screen.getByRole('button', { name: /submit/i });
    fireEvent.click(submitButton);
    
    await waitFor(() => {
      expect(screen.getByText(/legal business name is required/i)).toBeInTheDocument();
    });
  });
  
  it('validates year established range', async () => {
    render(<BusinessDetailsForm onSubmit={jest.fn()} />);
    
    const yearInput = screen.getByLabelText(/year established/i);
    await userEvent.type(yearInput, '1700');
    
    await waitFor(() => {
      expect(screen.getByText(/year must be between 1800/i)).toBeInTheDocument();
    });
  });
  
  it('uploads file successfully', async () => {
    const mockOnSubmit = jest.fn();
    render(<BusinessDetailsForm onSubmit={mockOnSubmit} />);
    
    const file = new File(['pdf content'], 'business.pdf', { type: 'application/pdf' });
    const fileInput = screen.getByLabelText(/upload business document/i);
    
    await userEvent.upload(fileInput, file);
    
    expect(screen.getByText('business.pdf')).toBeInTheDocument();
  });
});
```

**E2E Tests (Playwright - Bonus)**
```typescript
// e2e/onboarding-flow.spec.ts
test('complete vendor onboarding flow', async ({ page }) => {
  // Procurement side
  await page.goto('/procurement');
  await page.click('text=Request New Vendor');
  await page.fill('input[name="vendor_name"]', 'Test Vendor Inc');
  await page.fill('input[name="vendor_email"]', 'vendor@test.com');
  await page.click('button:has-text("Send Invitation")');
  
  // Verify success message
  await expect(page.locator('text=Invitation sent')).toBeVisible();
  
  // Vendor side (simulate email link)
  const token = await getOnboardingTokenFromDb('vendor@test.com');
  await page.goto(`/vendor/onboard/${token}`);
  
  // OTP flow
  await page.fill('input[name="email"]', 'vendor@test.com');
  await page.click('button:has-text("Send OTP")');
  
  const otp = await getOtpFromDb('vendor@test.com');
  await page.fill('input[name="otp"]', otp);
  await page.click('button:has-text("Verify")');
  
  // Business details form
  await page.fill('input[name="legal_business_name"]', 'Test Vendor Inc');
  await page.fill('input[name="business_registration_number"]', 'BR123456');
  await page.selectOption('select[name="business_type"]', 'LLC');
  // ... fill remaining fields
  
  await page.setInputFiles('input[type="file"]', 'tests/fixtures/business.pdf');
  await page.click('button:has-text("Save & Continue")');
  
  // Verify progress
  await expect(page.locator('.step-indicator.active')).toHaveText('Contact Details');
});
```

---

## 🚀 DEPLOYMENT & DEVOPS

### **CI/CD Pipeline (GitHub Actions)**

**Backend CI (.github/workflows/backend-ci.yml):**
```yaml
name: Backend CI

on:
  push:
    branches: [main, develop]
    paths:
      - 'backend/**'
  pull_request:
    branches: [main, develop]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python 3.11
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: |
          cd backend
          pip install -r requirements.txt
          pip install pytest pytest-cov pytest-asyncio
      
      - name: Run linting
        run: |
          pip install flake8 mypy
          flake8 backend/app --max-line-length=100
          mypy backend/app --ignore-missing-imports
      
      - name: Run tests
        env:
          ENVIRONMENT: test
        run: |
          cd backend
          pytest tests/ --cov=app --cov-report=xml --cov-report=term
      
      - name: Upload coverage
        uses: codecov/codecov-action@v3
        with:
          file: ./backend/coverage.xml
```

**Frontend CI (.github/workflows/frontend-ci.yml):**
```yaml
name: Frontend CI

on:
  push:
    branches: [main, develop]
    paths:
      - 'frontend/**'
  pull_request:
    branches: [main, develop]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
      - uses: actions/checkout@v3
      
      - name: Setup Node.js
        uses: actions/setup-node@v3
        with:
          node-version: '18'
          cache: 'npm'
          cache-dependency-path: frontend/package-lock.json
      
      - name: Install dependencies
        run: |
          cd frontend
          npm ci
      
      - name: Run linting
        run: |
          cd frontend
          npm run lint
      
      - name: Type checking
        run: |
          cd frontend
          npm run type-check
      
      - name: Run tests
        run: |
          cd frontend
          npm run test
      
      - name: Build
        run: |
          cd frontend
          npm run build
```

### **Azure Deployment (Infrastructure as Code)**

**Bicep Template (infrastructure/azure/main.bicep):**
```bicep
@description('The location for all resources')
param location string = resourceGroup().location

@description('Environment name')
param environment string = 'dev'

// Cosmos DB
resource cosmosAccount 'Microsoft.DocumentDB/databaseAccounts@2023-04-15' = {
  name: 'cosmos-vendor-${environment}'
  location: location
  kind: 'MongoDB'
  properties: {
    databaseAccountOfferType: 'Standard'
    locations: [
      {
        locationName: location
        failoverPriority: 0
      }
    ]
    capabilities: [
      {
        name: 'EnableServerless'
      }
    ]
  }
}

// Azure OpenAI
resource openAiAccount 'Microsoft.CognitiveServices/accounts@2023-05-01' = {
  name: 'openai-vendor-${environment}'
  location: location
  sku: {
    name: 'S0'
  }
  kind: 'OpenAI'
  properties: {
    customSubDomainName: 'openai-vendor-${environment}'
  }
}

// Document Intelligence
resource documentIntelligence 'Microsoft.CognitiveServices/accounts@2023-05-01' = {
  name: 'docint-vendor-${environment}'
  location: location
  sku: {
    name: 'S0'
  }
  kind: 'FormRecognizer'
}

// Blob Storage
resource storageAccount 'Microsoft.Storage/storageAccounts@2023-01-01' = {
  name: 'stvendor${environment}'
  location: location
  sku: {
    name: 'Standard_LRS'
  }
  kind: 'StorageV2'
  properties: {
    supportsHttpsTrafficOnly: true
  }
}

// Container Apps Environment
resource containerAppEnv 'Microsoft.App/managedEnvironments@2023-05-01' = {
  name: 'env-vendor-${environment}'
  location: location
  properties: {
    appLogsConfiguration: {
      destination: 'log-analytics'
    }
  }
}

// Backend Container App
resource backendApp 'Microsoft.App/containerApps@2023-05-01' = {
  name: 'app-vendor-backend-${environment}'
  location: location
  properties: {
    managedEnvironmentId: containerAppEnv.id
    configuration: {
      ingress: {
        external: true
        targetPort: 8000
      }
      secrets: [
        {
          name: 'cosmos-connection-string'
          value: cosmosAccount.listConnectionStrings().connectionStrings[0].connectionString
        }
        {
          name: 'openai-api-key'
          value: openAiAccount.listKeys().key1
        }
      ]
    }
    template: {
      containers: [
        {
          name: 'backend'
          image: 'ghcr.io/yourorg/vendor-backend:latest'
          resources: {
            cpu: json('0.5')
            memory: '1Gi'
          }
          env: [
            {
              name: 'COSMOS_ENDPOINT'
              value: cosmosAccount.properties.documentEndpoint
            }
            {
              name: 'COSMOS_KEY'
              secretRef: 'cosmos-connection-string'
            }
          ]
        }
      ]
    }
  }
}

output cosmosEndpoint string = cosmosAccount.properties.documentEndpoint
output openAiEndpoint string = openAiAccount.properties.endpoint
output backendUrl string = backendApp.properties.configuration.ingress.fqdn
```

---

## 📊 MONITORING & OBSERVABILITY

### **Logging Strategy**

**Structured Logging (Python):**
```python
# app/core/logging_config.py
import logging
import json
from datetime import datetime

class StructuredLogger:
    def __init__(self, name: str):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.INFO)
    
    def info(self, message: str, **kwargs):
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": "INFO",
            "message": message,
            "context": kwargs
        }
        self.logger.info(json.dumps(log_entry))
    
    def error(self, message: str, error: Exception, **kwargs):
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": "ERROR",
            "message": message,
            "error_type": type(error).__name__,
            "error_message": str(error),
            "context": kwargs
        }
        self.logger.error(json.dumps(log_entry))

# Usage in agents
logger = StructuredLogger("DocumentIntelligenceAgent")
logger.info(
    "Document parsing completed",
    vendor_id=vendor_id,
    document_type="business",
    confidence=0.92,
    processing_time_ms=1234
)
```

### **Metrics Collection**

**Prometheus Metrics Endpoint:**
```python
from prometheus_client import Counter, Histogram, generate_latest

# Define metrics
otp_requests = Counter('otp_requests_total', 'Total OTP requests', ['status'])
document_parsing_duration = Histogram('document_parsing_seconds', 'Document parsing duration')
followup_generated = Counter('followups_generated_total', 'Followups generated', ['auto_sent'])

# In routers
@router.post("/auth/send-otp")
async def send_otp(request: OTPRequest):
    try:
        result = await otp_service.send_otp(request.email)
        otp_requests.labels(status='success').inc()
        return result
    except Exception as e:
        otp_requests.labels(status='error').inc()
        raise

# Metrics endpoint
@router.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type="text/plain")
```

---

## 🎓 VIBE CODING EXCELLENCE (50% OF SCORE!)

### **AI-Assisted Development Log**

**CRITICAL: Document EVERYTHING in VIBE_CODING_LOG.md**

```markdown
# Vibe Coding Log - Intelligent Vendor Onboarding

## Session 1: Project Bootstrap (2 hours)
**Date:** Nov 15, 2025

### Cursor AI Usage:
- **Task:** Generate complete monorepo structure
- **Prompt Used:** "Create FastAPI + Next.js monorepo with AGNO AgentOS..."
- **Lines Generated:** ~500 lines (project structure, config files)
- **Time Saved:** ~1.5 hours (vs manual setup)
- **Quality:** 95% - Minor tweaks to Tailwind config

### Copilot Usage:
- **Task:** Pydantic model generation from problem statement
- **Files:** `models/vendor.py`, `models/document.py`
- **Lines Generated:** ~200 lines
- **Accuracy:** 90% - Added custom validators manually

### Manual Intervention:
- Adjusted Cosmos DB connection pattern for AGNO
- Fine-tuned environment variable naming

---

## Session 2: AGNO Agent Implementation (3 hours)

### Cursor AI Usage:
- **Task:** "Implement DocumentIntelligenceAgent with Azure Doc Intel integration"
- **Approach:** Provided MCP tool signatures, asked for full implementation
- **Result:** Complete agent with error handling, retry logic, logging
- **Lines Generated:** ~350 lines
- **Time Saved:** ~2 hours

### Most Impressive AI Moment:
Cursor suggested using fuzzy string matching (fuzzywuzzy) for document 
validation - hadn't thought of that! Improved validation accuracy by 15%.

### Challenges Solved by AI:
- **Problem:** How to handle document parsing failures gracefully
- **Solution:** AI suggested retry with OCR fallback pattern
- **Implementation:** 
  ```python
  try:
      result = await azure_doc_intel.analyze(file_url)
  except DocumentParsingError:
      logger.warning("Primary parsing failed, trying OCR fallback")
      result = await azure_doc_intel.analyze(file_url, use_ocr=True)
  ```

---

## Session 3: LLM Guardrails for Follow-ups (2 hours)

### GitHub Copilot Chat:
- **Conversation:** "How do I prevent Azure OpenAI from hallucinating 
  bank account numbers in follow-up emails?"
- **AI Suggestion:** Use structured output + regex validation + confidence scoring
- **Implementation Quality:** Excellent - worked first time

### Code Generated:
```python
def contains_forbidden_patterns(text: str) -> bool:
    patterns = [r'\d{10,18}', r'\b[A-Z]{2}\d{2}[A-Z0-9]{1,30}\b']
    return any(re.search(p, text) for p in patterns)
```

### Human Review:
Added edge cases for international phone numbers, expanded pattern list

---

## Summary Statistics

| Metric | Value |
|--------|-------|
| Total Code Lines | 4,500 |
| AI-Generated Lines | 3,200 (71%) |
| Human-Written Lines | 1,300 (29%) |
| Time Saved | ~15 hours |
| AI Suggestions Accepted | 85% |
| Bugs Caught by AI | 12 |

### Top 3 AI Contributions:
1. **Agent Orchestration Pattern** - Cursor suggested elegant async workflow
2. **Validation Logic** - Copilot generated comprehensive field validators
3. **Error Handling** - AI added retry mechanisms I would have missed
```

---

## 🎯 EXECUTION INSTRUCTIONS FOR CURSOR IDE

### **Phase-by-Phase Implementation**

**PHASE 1: Foundation (Day 1 Morning - 3 hours)**

**Paste this into Cursor:**
```
TASK: Bootstrap Complete Project Structure

Execute the following:
1. Create monorepo with backend/ and frontend/ directories
2. Initialize FastAPI app with core structure (routers, models, services, agents)
3. Initialize Next.js 14 with TypeScript + Tailwind + App Router
4. Create .env.example files with ALL environment variables from the master prompt
5. Set up .gitignore for Python and Node.js
6. Create README.md with project overview and setup instructions
7. Install core dependencies:
   - Backend: fastapi, uvicorn, pydantic, azure-cosmos, azure-ai-formrecognizer, azure-openai, python-jose
   - Frontend: next, react, typescript, tailwindcss, @tanstack/react-query, react-hook-form, zod

DELIVERABLES:
- Complete folder structure matching the master prompt
- Runnable hello-world FastAPI endpoint
- Runnable Next.js homepage
- requirements.txt and package.json
- Docker-compose.yml for local development (optional)

CONSTRAINTS:
- NO hardcoded values
- Use async/await everywhere
- Type hints in Python, TypeScript in frontend
- Follow PEP 8 and Airbnb style guide

OUTPUT FORMAT:
Provide file blocks for each file created.
```

---

**PHASE 2: Backend Core (Day 1 Afternoon - 4 hours)**

**Paste this into Cursor:**
```
TASK: Implement Core Backend Services & Models

Build the following in order:

1. **Configuration Management** (app/core/config.py)
   - Use Pydantic Settings
   - Load all env vars from .env
   - Validate required configs on startup

2. **Database Service** (app/services/cosmos_service.py)
   - Azure Cosmos DB client initialization
   - CRUD operations: create, read, update, delete, query
   - Use MongoDB API patterns
   - Error handling with retries

3. **Pydantic Models** (app/models/)
   - Vendor model (all fields from problem statement)
   - Document model
   - FollowUp model
   - User model (for procurement team)
   - Include validators for: email, phone, dates, file types

4. **API Schemas** (app/schemas/)
   - Request/response schemas for all endpoints
   - Use Pydantic BaseModel
   - Add examples for OpenAPI docs

5. **Security Module** (app/core/security.py)
   - OTP generation (6 digits, random)
   - OTP hashing with SHA-256 + salt
   - JWT token creation/validation
   - Password hashing (for procurement users)

6. **Health Check Router** (app/routers/health.py)
   - GET /health - basic health
   - GET /health/ready - check Cosmos DB connection
   - GET /health/live - liveness probe

TEST REQUIREMENTS:
- Create pytest fixtures for mocked Azure services
- Write unit tests for each service function
- Aim for >80% coverage

CONTEXT:
Reference the MCP tool signatures from the master prompt for Azure service calls.
```

---

**PHASE 3: AGNO AgentOS Integration (Day 1 Evening - 3 hours)**

**Paste this into Cursor:**
```
TASK: Implement Multi-Agent System with AGNO AgentOS

Build the following agents:

1. **Base Agent Class** (app/agents/base_agent.py)
   - Abstract base with common methods
   - MCP tool wrapper functions
   - Logging and error handling
   - Agent state management

2. **Orchestrator Agent** (app/agents/orchestrator.py)
   - Routes requests to specialized agents
   - Manages workflow state transitions
   - Handles failures and retries
   - Logs all agent activities

3. **Vendor Intake Agent** (app/agents/vendor_intake.py)
   - Sends onboarding invitations
   - Generates secure tokens
   - Tracks vendor status
   - Uses MCP email tool

4. **Document Intelligence Agent** (app/agents/document_intel.py)
   - Calls Azure Document Intelligence via MCP
   - Parses PDF documents
   - Extracts structured data
   - Cross-validates with form data
   - Returns confidence scores

5. **Validation Agent** (app/agents/validator.py)
   - Validates business rules
   - Checks data consistency
   - Verifies compliance requirements
   - Flags issues for follow-up

6. **Follow-Up Agent** (app/agents/communications.py)
   - Generates context-aware follow-up emails using Azure OpenAI
   - Implements LLM guardrails (NO hallucination of sensitive data)
   - Auto-send logic based on confidence threshold
   - Stores drafts for human review

AGENT WORKFLOW EXAMPLE:
```python
# In orchestrator
async def handle_vendor_onboarding_request(self, request_data):
    # Step 1: Intake
    vendor = await self.vendor_intake_agent.create_vendor_request(request_data)
    
    # Step 2: Send invitation
    invitation = await self.vendor_intake_agent.send_invitation(vendor)
    
    # Step 3: Update status
    await self.cosmos_service.update_vendor_status(vendor.id, "invitation_sent")
    
    return vendor
```

TESTING:
- Mock all MCP tool calls
- Test each agent independently
- Test orchestrator workflows end-to-end

DELIVERABLE:
- All 6 agents implemented
- Agent registry/factory pattern
- Workflow definitions
- Unit tests for each agent
```

---

**PHASE 4: API Endpoints (Day 2 Morning - 4 hours)**

**Paste this into Cursor:**
```
TASK: Implement All API Endpoints

Build the following routers:

1. **Authentication Router** (app/routers/auth.py)
   - POST /auth/send-otp
   - POST /auth/verify-otp
   - POST /auth/refresh-token
   - POST /auth/logout
   - Include rate limiting (5 OTP per hour per email)

2. **Procurement Router** (app/routers/procurement.py)
   - POST /api/procurement/vendor-request
   - GET /api/procurement/vendors (with filters, search, pagination)
   - GET /api/procurement/vendors/{vendor_id}
   - PUT /api/procurement/vendors/{vendor_id}/validate
   - PUT /api/procurement/vendors/{vendor_id}/deny
   - DELETE /api/procurement/vendors/{vendor_id}
   - GET /api/procurement/dashboard/metrics
   - GET /api/procurement/vendors/{vendor_id}/export-pdf

3. **Vendor Onboarding Router** (app/routers/vendor.py)
   - POST /api/vendor/onboard/business
   - POST /api/vendor/onboard/contact
   - POST /api/vendor/onboard/banking
   - POST /api/vendor/onboard/compliance
   - GET /api/vendor/onboard/progress
   - POST /api/vendor/upload-document
   - GET /api/vendor/validation-results

4. **Follow-up Router** (app/routers/followups.py)
   - GET /api/followups (for procurement dashboard)
   - POST /api/followups/manual (manual follow-up)
   - GET /api/followups/{followup_id}
   - PUT /api/followups/{followup_id}/approve (approve draft)

REQUIREMENTS:
- All endpoints must have OpenAPI docstrings
- Include request/response examples
- Proper HTTP status codes (201, 400, 401, 403, 404, 500)
- Error handling with detailed messages
- JWT authentication where needed
- Input validation with Pydantic

EXAMPLE ENDPOINT:
```python
@router.post(
    "/vendor-request",
    response_model=VendorResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create new vendor onboarding request",
    description="Procurement team creates a new vendor request and triggers invitation email"
)
async def create_vendor_request(
    request: VendorRequestSchema,
    current_user: User = Depends(get_current_user),
    orchestrator: OrchestratorAgent = Depends(get_orchestrator)
):
    """
    Create vendor request and send invitation:
    - Validates vendor email
    - Generates secure onboarding token
    - Sends email invitation via Azure Communication Services
    - Returns vendor ID and status
    """
    try:
        vendor = await orchestrator.handle_vendor_onboarding_request(request.dict())
        return VendorResponse(**vendor)
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))
```

TESTING:
- Integration tests for each endpoint
- Test authentication flows
- Test validation errors
- Test file uploads
```

---

**PHASE 5: Frontend Implementation (Day 2 Afternoon - 5 hours)**

**Paste this into Cursor:**
```
TASK: Build Complete Frontend with Exceptional UI/UX

Implement the following:

1. **API Client Setup** (lib/api-client.ts)
   - Axios instance with base URL
   - Request/response interceptors
   - JWT token handling
   - Error handling

2. **Authentication Pages**
   - /auth/login - Email input + "Send OTP" button
   - /auth/verify-otp - OTP input (6 digits) + verify button
   - Include loading states, error messages
   - Redirect after successful auth

3. **Procurement Dashboard** (/app/procurement/page.tsx)
   - Top metrics cards (total vendors, pending, validated, etc.)
   - Vendor list table with:
     * Status badges
     * Search bar
     * Filters (status, category, date range)
     * Pagination
     * Sort by column
   - "Request New Vendor" button
   - Export to PDF button

4. **Vendor Request Form** (/app/procurement/request-vendor/page.tsx)
   - Form fields: vendor name, email, contact person, phone, category, remarks
   - Real-time validation with react-hook-form + zod
   - Submit button with loading state
   - Success notification + redirect to dashboard

5. **Detailed Vendor View** (/app/procurement/[vendorId]/page.tsx)
   - Vendor summary card (name, email, status, dates)
   - Onboarding progress stepper (4 steps)
   - Document validation results table
   - Communication timeline component
   - Action buttons: Validate, Deny, Request Clarification, Delete, Export PDF

6. **Vendor Onboarding Portal** (/app/vendor/onboard/[token]/page.tsx)
   - Multi-step wizard with progress bar
   - 4 forms (Business, Contact, Banking, Compliance)
   - Auto-save functionality
   - File upload with drag & drop
   - Real-time validation
   - Success page after completion

7. **Reusable Components** (components/)
   - StatusBadge - Color-coded status indicators
   - MetricsCard - Dashboard metric display
   - FileUploadZone - Drag & drop file upload
   - DataTable - Sortable, filterable table
   - ActivityTimeline - Communication history
   - LoadingSpinner - Loading states
   - ErrorBoundary - Error handling

UI/UX REQUIREMENTS:
- Use shadcn/ui components (Button, Card, Form, Input, Table, Badge, Dialog, Alert)
- Tailwind CSS for styling
- Responsive design (mobile-first)
- Smooth transitions and animations
- Loading skeletons for data fetching
- Toast notifications for success/error messages
- Accessible (ARIA labels, keyboard navigation)

EXAMPLE COMPONENT:
```typescript
// components/dashboard/MetricsCard.tsx
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { TrendingUp, TrendingDown } from 'lucide-react';

interface MetricsCardProps {
  title: string;
  value: number;
  trend?: number;
  icon: React.ReactNode;
  color?: 'blue' | 'green' | 'yellow' | 'red';
}

export function MetricsCard({ title, value, trend, icon, color = 'blue' }: MetricsCardProps) {
  const colorClasses = {
    blue: 'bg-blue-50 text-blue-600',
    green: 'bg-green-50 text-green-600',
    yellow: 'bg-yellow-50 text-yellow-600',
    red: 'bg-red-50 text-red-600',
  };

  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between pb-2">
        <CardTitle className="text-sm font-medium text-gray-600">
          {title}
        </CardTitle>
        <div className={`p-2 rounded-lg ${colorClasses[color]}`}>
          {icon}
        </div>
      </CardHeader>
      <CardContent>
        <div className="text-2xl font-bold">{value.toLocaleString()}</div>
        {trend !== undefined && (
          <div className={`flex items-center text-sm ${trend >= 0 ? 'text-green-600' : 'text-red-600'}`}>
            {trend >= 0 ? <TrendingUp className="w-4 h-4 mr-1" /> : <TrendingDown className="w-4 h-4 mr-1" />}
            <span>{Math.abs(trend)}% from last month</span>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
```

STATE MANAGEMENT:
- Use TanStack Query (React Query) for server state
- Use React Context for auth state
- Local state with useState for UI state

DATA FETCHING EXAMPLE:
```typescript
// hooks/useVendors.ts
import { useQuery } from '@tanstack/react-query';
import { apiClient } from '@/lib/api-client';

export function useVendors(filters?: VendorFilters) {
  return useQuery({
    queryKey: ['vendors', filters],
    queryFn: async () => {
      const response = await apiClient.get('/api/procurement/vendors', {
        params: filters
      });
      return response.data;
    },
    staleTime: 30000, // 30 seconds
  });
}

export function useVendorById(vendorId: string) {
  return useQuery({
    queryKey: ['vendor', vendorId],
    queryFn: async () => {
      const response = await apiClient.get(`/api/procurement/vendors/${vendorId}`);
      return response.data;
    },
    enabled: !!vendorId,
  });
}
```

TESTING:
- Component tests with React Testing Library
- Test user interactions (form submission, file upload)
- Test loading and error states
- Snapshot tests for UI components
```

---

## 🏆 BONUS CHALLENGES (Extra Points!)

### **1. AI-Assisted Code Review**

**Paste this into Cursor:**
```
TASK: Generate Comprehensive Code Review Report

Use Cursor/Copilot to analyze the entire codebase and generate a report:

1. **Code Coverage Analysis**
   - Run pytest with coverage
   - Identify untested code paths
   - Generate coverage report

2. **Code Quality Metrics**
   - Cyclomatic complexity
   - Code duplication
   - Function length analysis
   - Type hint coverage

3. **Security Scan**
   - Identify potential SQL injection points
   - Check for hardcoded secrets (should be NONE)
   - Validate input sanitization
   - Check authentication on all protected routes

4. **Code Smells Detection**
   - Long functions (> 60 lines)
   - Deeply nested conditions
   - Unused imports
   - Magic numbers

5. **Best Practices Violations**
   - Missing docstrings
   - Inconsistent naming conventions
   - Missing error handling
   - Improper async/await usage

OUTPUT:
Generate a markdown report: CODE_REVIEW_REPORT.md

Include:
- Executive summary
- Detailed findings by category
- Recommendations
- Before/after code examples
```

---

### **2. LLM Guardrails Documentation**

**Create file: docs/LLM_GUARDRAILS.md**

```markdown
# LLM Guardrails Implementation

## Overview
This document describes the safety mechanisms implemented to prevent Azure OpenAI from generating harmful or hallucinated content in follow-up emails.

## Guardrails Architecture

### 1. Input Validation
**Purpose:** Ensure only verified data reaches the LLM

**Implementation:**
```python
def sanitize_context(vendor_data: dict) -> dict:
    """Remove sensitive fields and validate data structure"""
    allowed_fields = ["name", "email", "status", "missing_fields", "incorrect_fields"]
    return {k: v for k, v in vendor_data.items() if k in allowed_fields}
```

### 2. System Prompt Constraints
**Purpose:** Instruct the LLM on boundaries

**System Prompt:**
```
You are a professional procurement assistant. Generate polite follow-up emails.

CRITICAL RULES:
- NEVER invent bank account numbers, license numbers, or any sensitive data
- ONLY reference facts from the provided context object
- If you cannot determine a fact, write [NEEDS_HUMAN_REVIEW]
- Do NOT include specific numbers unless they appear in context
- Maintain professional, friendly tone
- Keep email under 150 words

Output must be JSON: {"subject": "...", "body": "...", "confidence": 0.0-1.0}
```

### 3. Output Validation
**Purpose:** Detect hallucinated content post-generation

**Forbidden Pattern Detection:**
```python
def contains_forbidden_patterns(text: str) -> bool:
    patterns = [
        r'\d{10,18}',                      # Account numbers
        r'\b[A-Z]{2}\d{2}[A-Z0-9]{1,30}\b', # IBAN-like
        r'\b[A-Z0-9]{8,11}\b',             # SWIFT-like
        r'\b\d{3}-\d{2}-\d{4}\b',          # SSN-like
        r'\b[A-Z]{2}\d{6,}\b',             # License numbers
    ]
    for pattern in patterns:
        if re.search(pattern, text):
            return True
    return False
```

### 4. Confidence Scoring
**Purpose:** Gate auto-send based on LLM certainty

**Logic:**
- Confidence ≥ 0.85 AND no forbidden patterns → Auto-send
- Confidence < 0.85 OR forbidden patterns detected → Human review required

### 5. Human-in-the-Loop
**Purpose:** Final safety check for low-confidence emails

**Implementation:**
- All drafts stored in Cosmos DB with status: `draft_pending_review`
- Procurement dashboard shows pending drafts
- Approve/Edit/Reject workflow

### 6. Audit Trail
**Purpose:** Track all LLM interactions for debugging

**Logged Data:**
```python
{
    "followup_id": "uuid",
    "vendor_id": "uuid",
    "llm_model": "gpt-4o",
    "input_prompt": "...",
    "output": "...",
    "token_usage": {"prompt": 150, "completion": 200},
    "confidence": 0.92,
    "auto_sent": true,
    "created_at": "2025-11-15T10:30:00Z"
}
```

## Testing Guardrails

### Test Case 1: Hallucination Detection
```python
async def test_detects_hallucinated_account_number():
    agent = FollowUpAgent()
    
    # Mock LLM to return hallucinated data
    mock_llm_response = {
        "content": '{"subject": "Test", "body": "Please verify account 1234567890123...", "confidence": 0.9}'
    }
    
    result = await agent.generate_followup_message(
        vendor=test_vendor,
        issue_type="missing_data",
        validation_results={}
    )
    
    assert result["status"] == "draft_pending_review"
    assert "hallucination_detected" in result["flags"]
```

### Test Case 2: Low Confidence Handling
```python
async def test_low_confidence_requires_review():
    # Mock LLM to return low confidence
    mock_llm_response = {
        "content": '{"subject": "Test", "body": "...", "confidence": 0.7}'
    }
    
    result = await agent.generate_followup_message(...)
    
    assert result["status"] == "draft_pending_review"
    assert result["confidence"] < 0.85
```

## Monitoring & Alerts

**Metrics Tracked:**
- Hallucination detection rate
- Average confidence scores
- Auto-send vs human review ratio
- False positive rate

**Alerts:**
- Alert if hallucination detection > 5% of emails
- Alert if average confidence drops below 0.8
- Alert if token usage exceeds monthly limit
```

---

### **3. Vendor Health Visualization Dashboard**

**Paste this into Cursor:**
```
TASK: Create Advanced Vendor Health Dashboard

Build a new page: /app/procurement/analytics/page.tsx

Features:
1. **Vendor Health Score**
   - Calculate based on:
     * Onboarding completion speed
     * Document validation accuracy
     * Response time to follow-ups
     * Compliance status
   - Display as gauge chart (0-100)

2. **Onboarding Funnel Visualization**
   - Show drop-off rates at each stage
   - Use Recharts funnel chart
   - Highlight bottlenecks

3. **Response Time Analysis**
   - Average time from invitation to completion
   - Grouped by vendor category
   - Bar chart comparison

4. **Document Validation Trends**
   - Line chart showing validation accuracy over time
   - Success rate by document type

5. **Predictive Analytics** (Bonus - AI)
   - Use Azure ML or simple regression
   - Predict likely completion time for pending vendors
   - Risk score for vendors with repeated issues

IMPLEMENTATION:
```typescript
// components/analytics/VendorHealthDashboard.tsx
import { LineChart, Line, BarChart, Bar, FunnelChart, Funnel, XAxis, YAxis, Tooltip, Legend } from 'recharts';

export function VendorHealthDashboard() {
  const { data: analytics } = useAnalytics();

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <VendorHealthScore score={analytics.avgHealthScore} />
        <OnboardingMetrics data={analytics.metrics} />
        <RiskIndicators data={analytics.risks} />
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Onboarding Funnel</CardTitle>
        </CardHeader>
        <CardContent>
          <FunnelChart width={600} height={400}>
            <Funnel dataKey="value" data={analytics.funnel} />
            <Tooltip />
          </FunnelChart>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Document Validation Accuracy</CardTitle>
        </CardHeader>
        <CardContent>
          <LineChart width={800} height={300} data={analytics.validationTrend}>
            <XAxis dataKey="date" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Line type="monotone" dataKey="accuracy" stroke="#8884d8" />
          </LineChart>
        </CardContent>
      </Card>
    </div>
  );
}
```

BACKEND ENDPOINT:
```python
@router.get("/analytics/vendor-health")
async def get_vendor_health_analytics():
    """
    Calculate vendor health metrics and trends
    """
    vendors = await cosmos_service.query_vendors({})
    
    # Calculate health scores
    health_scores = []
    for vendor in vendors:
        score = calculate_health_score(vendor)
        health_scores.append(score)
    
    # Onboarding funnel
    funnel = {
        "invited": count_by_status("invitation_sent"),
        "logged_in": count_by_status("otp_verified"),
        "started": count_by_status("onboarding_in_progress"),
        "completed": count_by_status("waiting_for_validation"),
        "validated": count_by_status("validated")
    }
    
    return {
        "avgHealthScore": sum(health_scores) / len(health_scores),
        "funnel": funnel,
        "validationTrend": get_validation_trend_last_30_days(),
        "metrics": calculate_aggregate_metrics()
    }
```
```

---

## 📋 FINAL PRE-DEMO CHECKLIST

### **48 Hours Before Demo (Nov 16)**

```
TASK: Demo Preparation & Polish

Execute the following:

1. **End-to-End Testing**
   - [ ] Test complete procurement flow (create request → send invitation)
   - [ ] Test complete vendor flow (receive email → OTP → fill forms → submit)
   - [ ] Test document upload and validation
   - [ ] Test follow-up generation (both auto-send and manual)
   - [ ] Test dashboard metrics and filters
   - [ ] Test export to PDF functionality

2. **Demo Script Creation**
   - [ ] Write step-by-step demo script (what to click, what to say)
   - [ ] Prepare 2-3 test vendors with realistic data
   - [ ] Pre-upload sample documents
   - [ ] Have backup plan for each critical feature

3. **Performance Optimization**
   - [ ] Add loading states to all async operations
   - [ ] Optimize large queries (add pagination, caching)
   - [ ] Compress frontend bundle size
   - [ ] Test on slow network (3G simulation)

4. **Visual Polish**
   - [ ] Ensure consistent spacing and alignment
   - [ ] Add smooth transitions (hover effects, page transitions)
   - [ ] Fix any UI bugs (overlapping text, broken layouts)
   - [ ] Add empty states ("No vendors yet" messages)
   - [ ] Test dark mode (if implemented)

5. **Documentation**
   - [ ] Update README.md with setup instructions
   - [ ] Document environment variables
   - [ ] Create API documentation
   - [ ] Write architecture overview
   - [ ] Complete VIBE_CODING_LOG.md

6. **Presentation Deck**
   - [ ] Create PPT with architecture diagram
   - [ ] Add slides for biggest challenge solved
   - [ ] Add metrics (lines of code, time saved, AI contribution)
   - [ ] Prepare future scope slide
   - [ ] Add screenshots of key features

7. **Code Cleanup**
   - [ ] Remove console.log statements
   - [ ] Remove commented-out code
   - [ ] Fix all linting errors
   - [ ] Add missing docstrings
   - [ ] Format all code (black, prettier)

8. **Deployment Verification**
   - [ ] Deploy backend to Azure/Render
   - [ ] Deploy frontend to Vercel
   - [ ] Test deployed version end-to-end
   - [ ] Set up monitoring/logging
   - [ ] Create backup deployment
```

---

## 🎤 PRESENTATION STRUCTURE (20 minutes)

### **Slide Deck Outline**

**Slide 1: Title**
- Project Name: "Intelligent Vendor Onboarding System"
- Team Name & Members
- Hackathon Date

**Slide 2: Problem Statement**
- Current vendor onboarding challenges
- Manual processes, delays, compliance issues
- Target metrics (time savings, error reduction)

**Slide 3: Solution Overview**
- Multi-agent AI system powered by AGNO AgentOS
- Azure AI Services integration
- Automated document validation & follow-ups

**Slide 4: Architecture Diagram**
```
┌─────────────────────────────────────────────────────────┐
│                    Frontend (Next.js)                    │
│   Procurement Dashboard | Vendor Onboarding Portal      │
└────────────────────┬────────────────────────────────────┘
                     │ REST API
┌────────────────────▼────────────────────────────────────┐
│              Backend (FastAPI + AGNO OS)                 │
│  ┌─────────────────────────────────────────────────┐   │
│  │         Orchestrator Agent (Master)              │   │
│  └─────────────────────┬────────────────────────────┘   │
│           ┌────────────┼────────────┬─────────────┐     │
│           ▼            ▼            ▼             ▼     │
│    ┌──────────┐  ┌──────────┐  ┌─────────┐  ┌─────┐   │
│    │ Vendor   │  │Document  │  │Validator│  │Comms│   │
│    │ Intake   │  │  Intel   │  │ Agent   │  │Agent│   │
│    └──────────┘  └──────────┘  └─────────┘  └─────┘   │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│                  Azure Services                          │
│  Cosmos DB | OpenAI | Doc Intelligence | Blob | Email   │
└─────────────────────────────────────────────────────────┘
```

**Slide 5: AI-Assisted Development Highlight**
- "Biggest Challenge: Implementing LLM Guardrails"
- Problem: Prevent Azure OpenAI from hallucinating sensitive data
- Solution: Multi-layer validation (system prompts + regex + confidence scoring)
- Result: 0% hallucination rate in testing, 85% auto-send rate

**Slide 6: AGNO AgentOS Integration**
- Agent specialization strategy
- MCP tool usage for Azure services
- Workflow orchestration patterns
- Code snippet showing agent implementation

**Slide 7: Document Intelligence Showcase**
- PDF parsing with Azure Document Intelligence
- Cross-validation with form data
- Confidence scoring visualization
- Before/after comparison

**Slide 8: Metrics & Impact**
```
┌─────────────────────────────────────────────┐
│         Development Metrics                  │
├─────────────────────────────────────────────┤
│ Total Code Lines:        4,500              │
│ AI-Generated:            3,200 (71%)        │
│ Time Saved:              ~15 hours          │
│ Test Coverage:           85%                │
│ Deployment Time:         < 5 minutes        │
└─────────────────────────────────────────────┘

┌─────────────────────────────────────────────┐
│         Business Impact                      │
├─────────────────────────────────────────────┤
│ Onboarding Time:         3 days → 4 hours   │
│ Manual Validation:       100% → 15%         │
│ Document Accuracy:       92% confidence     │
│ Follow-up Automation:    85% auto-sent      │
└─────────────────────────────────────────────┘
```

**Slide 9: Security & Compliance**
- No hardcoded secrets (Azure Key Vault)
- OTP authentication with rate limiting
- JWT tokens with HttpOnly cookies
- Input validation at every layer
- LLM guardrails implementation

**Slide 10: Future Enhancements**
- Advanced analytics & predictive scoring
- Mobile app for vendors
- Integration with ERP systems (SAP, Oracle)
- Multi-language support
- Blockchain for audit trail
- Advanced fraud detection with Azure ML

**Slide 11: Demo Time**
- "Let's see it in action!"

---

## 🎬 DEMO SCRIPT (10 minutes)

### **Act 1: Procurement Side (3 minutes)**

**Narrator:** "I'm Sarah, a procurement officer at Acme Corp. We need to onboard a new IT vendor."

**Actions:**
1. Open procurement dashboard
   - **Show:** Metrics cards, vendor list
   - **Say:** "Here's our central dashboard with real-time metrics"

2. Click "Request New Vendor"
   - **Fill:** Name: "TechVendor Solutions", Email: "vendor@techvendor.com"
   - **Say:** "I'll quickly fill in the vendor details"
   - **Click:** Submit

3. Show success notification
   - **Say:** "The system has automatically sent an invitation email with a secure link"

4. Show vendor appearing in dashboard
   - **Say:** "Notice the status is 'Invitation Sent' and it's being tracked in real-time"

---

### **Act 2: Vendor Side (4 minutes)**

**Narrator:** "Now I'm John from TechVendor Solutions. I just received the invitation email."

**Actions:**
1. Open vendor onboarding portal (from email link)
   - **Show:** Clean, professional onboarding page
   - **Say:** "The portal is mobile-friendly and guides me through the process"

2. Enter email for OTP
   - **Say:** "For security, I need to verify my email with a one-time password"
   - Enter OTP (pre-generated)
   - **Show:** Successful verification

3. Multi-step form - Business Details
   - **Fill:** Legal name, registration number, business type, etc.
   - **Upload:** Business.pdf
   - **Say:** "As I upload the document, Azure Document Intelligence is parsing it in real-time"
   - **Show:** Loading indicator → Validation results
   - **Say:** "Look! It automatically validated that my form data matches the document with 94% confidence"

4. Continue to next form (fast-forward)
   - **Say:** "I'll quickly complete the remaining sections"
   - **Show:** Progress indicator updating
   - **Click:** Submit final form

5. Show success page
   - **Say:** "Done! The procurement team is now notified"

---

### **Act 3: AI Magic - Follow-ups (2 minutes)**

**Narrator:** "Let's see the AI agents in action."

**Actions:**
1. Switch back to procurement dashboard
   - **Show:** Vendor status updated to "Waiting for Validation"
   - Click on vendor to see detailed view

2. Show document validation results
   - **Say:** "Here's the AI-powered validation report"
   - **Show:** Confidence scores, extracted data, comparison table

3. Show activity timeline
   - **Say:** "Every action is logged automatically"

4. Trigger a follow-up (demo scenario: missing data)
   - **Say:** "If there were issues, the AI would generate a contextual follow-up email"
   - **Show:** Follow-up draft generated by Azure OpenAI
   - **Say:** "Notice it's polite, specific, and references only the actual missing fields"
   - **Show:** Confidence score 0.92 → Auto-sent

5. Show follow-up in timeline
   - **Say:** "The email was automatically sent, and we can track when the vendor responds"

---

### **Act 4: Analytics & Export (1 minute)**

**Actions:**
1. Navigate to analytics dashboard (if implemented)
   - **Show:** Charts, funnel, trends
   - **Say:** "Leadership can track onboarding health across all vendors"

2. Click "Export to PDF"
   - **Show:** Generated PDF report
   - **Say:** "All vendor data can be exported for compliance audits"

**Closing:** "This system reduces onboarding time from days to hours, automates 85% of follow-ups, and ensures compliance through AI-powered document validation. All built in 48 hours using AI-assisted development!"

---

## 🚨 CRITICAL SUCCESS FACTORS

### **What Judges Are Looking For:**

1. **Vibe Coding Evidence (50 points)**
   - MUST show Cursor/Copilot logs
   - MUST demonstrate significant AI contribution
   - MUST explain how AI accelerated development
   - **Pro Tip:** Record your screen while coding with AI assistance

2. **Working Prototype (20 points)**
   - MUST be fully functional (no mocked features)
   - MUST handle errors gracefully
   - MUST work end-to-end without breaking

3. **Technical Creativity (10 points)**
   - AGNO AgentOS multi-agent system = innovative
   - Azure Document Intelligence integration = advanced
   - LLM guardrails = thoughtful problem-solving

4. **Solution Quality (10 points)**
   - Clean code, proper testing, security measures
   - Scalable architecture, good practices

5. **UX/Communication (10 points)**
   - Professional UI, smooth demo, clear explanations

### **Common Pitfalls to Avoid:**

❌ **Hardcoded secrets** → Instant disqualification
❌ **Broken demo** → Lost credibility
❌ **No AI evidence** → Low vibe coding score
❌ **Ugly UI** → Poor first impression
❌ **Ignoring problem statement** → Deviation penalty

✅ **Do This Instead:**
- Triple-check no secrets in code
- Test demo flow 5+ times
- Screenshot every AI interaction
- Polish UI until it looks professional
- Follow problem statement exactly

---

## 🎯 FINAL EXECUTION COMMAND

**Copy this ENTIRE prompt template and paste it into Cursor IDE**

Then follow up with phase-specific prompts as you build:
1. Foundation → Core Backend → AGNO Agents → API Endpoints → Frontend → Testing → Demo Prep

**Remember:**
- Document EVERY AI interaction in VIBE_CODING_LOG.md
- Commit frequently with descriptive messages
- Test after every major feature
- Keep the problem statement open and reference it constantly

---

## 🏆 WINNING MINDSET

You're not just building an app. You're demonstrating:
- **Mastery of AI-assisted development**
- **Production-grade engineering skills**
- **Azure ecosystem expertise**
- **Multi-agent system design**
- **Attention to detail and user experience**

**The judges will ask:**
- "How did AI help you?"
- "What was the hardest challenge?"
- "How did you ensure security?"
- "What would you do differently?"

**Be ready with specific examples and metrics.**

---

## 📞 SUPPORT & TROUBLESHOOTING

If you encounter issues, ask Cursor:

```
"I'm facing [SPECIFIC ISSUE]. Here's the error: [ERROR MESSAGE]. 
Context: [WHAT YOU WERE DOING]. 
Please provide a solution following our project patterns and constraints."
```

**Common Issues & Solutions:**

**Issue:** Cosmos DB connection fails
**Solution:** Check connection string format, ensure network allows Azure access

**Issue:** Azure OpenAI rate limiting
**Solution:** Implement exponential backoff, use rate limiting middleware

**Issue:** File upload fails
**Solution:** Check CORS settings, max file size, blob storage permissions

**Issue:** OTP not received
**Solution:** Verify Azure Communication Services config, check spam folder

---

## 🎉 GOOD LUCK!

You have everything you need to build an award-winning solution. 

**Key Success Formula:**
```
Production-Grade Code + AGNO AgentOS + Azure AI + Beautiful UI + AI-Assisted Development Evidence = 🏆
```

Now execute with confidence! 💪

---

**END OF MASTER PROMPT TEMPLATE**
**Version:** 1.0
**Last Updated:** November 15, 2025
**Optimized for:** Cursor IDE with MCP Server Access