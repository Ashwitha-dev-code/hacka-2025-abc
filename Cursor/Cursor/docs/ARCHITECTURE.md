# System Architecture - Intelligent Vendor Onboarding

## Overview

The Intelligent Vendor Onboarding System is built as a multi-tier, agent-driven architecture that leverages Azure AI services for automated document validation and LLM-powered communication.

## High-Level Architecture

```
┌────────────────────────────────────────────────────────────────┐
│                     PRESENTATION TIER                           │
│                                                                  │
│  ┌──────────────────────┐        ┌─────────────────────────┐  │
│  │ Procurement Portal    │        │  Vendor Onboarding      │  │
│  │ (Next.js Dashboard)   │        │  Portal (Next.js)       │  │
│  │                       │        │                          │  │
│  │ - Vendor requests     │        │ - Email OTP login       │  │
│  │ - Dashboard metrics   │        │ - 4-step wizard         │  │
│  │ - Validation review   │        │ - Document upload       │  │
│  │ - Follow-up approval  │        │ - Real-time validation  │  │
│  └──────────┬────────────┘        └───────────┬─────────────┘  │
│             │                                  │                │
└─────────────┼──────────────────────────────────┼────────────────┘
              │         REST API (JSON)          │
              │                                  │
┌─────────────▼──────────────────────────────────▼────────────────┐
│                     APPLICATION TIER                             │
│                   FastAPI + AGNO AgentOS                         │
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │            OrchestratorAgent (Master)                       │ │
│  │  - Routes requests to specialized agents                   │ │
│  │  - Manages workflow state transitions                      │ │
│  │  - Handles error recovery and retries                      │ │
│  └─────────────┬──────────────────────────────────────────────┘ │
│                │                                                 │
│    ┌───────────┼──────────┬──────────┬──────────┬─────────┐    │
│    ▼           ▼          ▼          ▼          ▼         ▼    │
│  ┌──────┐  ┌──────┐  ┌────────┐  ┌──────┐  ┌──────┐  ┌─────┐ │
│  │Vendor│  │ Auth │  │Document│  │Valid-│  │ Comm │  │Insig│ │
│  │Intake│  │Agent │  │ Intel  │  │ation │  │Agent │  │hts  │ │
│  └──────┘  └──────┘  └────────┘  └──────┘  └──────┘  └─────┘ │
│                                                                  │
└─────────────┬────────────────────────────────────────────────────┘
              │
┌─────────────▼──────────────────────────────────────────────────┐
│                    INFRASTRUCTURE TIER                          │
│                      Azure Services                             │
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐ │
│  │ Cosmos DB    │  │ Azure OpenAI │  │ Document             │ │
│  │ (MongoDB API)│  │ (GPT-4o)     │  │ Intelligence         │ │
│  │              │  │              │  │ (Form Recognizer)    │ │
│  │ - Vendors    │  │ - Follow-up  │  │ - PDF parsing        │ │
│  │ - OTPs (TTL) │  │   generation │  │ - Data extraction    │ │
│  │ - Follow-ups │  │ - Guardrails │  │ - Confidence scores  │ │
│  └──────────────┘  └──────────────┘  └──────────────────────┘ │
│                                                                  │
│  ┌──────────────┐  ┌──────────────────────────────────────────┐ │
│  │ Blob Storage │  │ Communication Services (Email)           │ │
│  │              │  │                                          │ │
│  │ - PDFs       │  │ - Invitation emails                      │ │
│  │ - Reports    │  │ - OTP emails                             │ │
│  │ - SAS tokens │  │ - Follow-up emails                       │ │
│  └──────────────┘  └──────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. Multi-Agent System (AGNO AgentOS)

#### OrchestratorAgent (Master Coordinator)
- **Responsibility**: Central nervous system of the application
- **Functions**:
  - Routes API requests to appropriate specialized agents
  - Manages workflow state machine
  - Coordinates multi-agent workflows
  - Handles error recovery and retries
  - Logs all agent activities for audit trail

#### VendorIntakeAgent
- **Responsibility**: Vendor onboarding initiation
- **Functions**:
  - Creates vendor records in Cosmos DB
  - Generates secure onboarding tokens (UUID + 48hr expiry)
  - Triggers invitation emails via CommunicationAgent
  - Validates onboarding tokens
  - Updates vendor status through lifecycle

#### AuthenticationAgent
- **Responsibility**: Security and authentication
- **Functions**:
  - Generates 6-digit OTPs (cryptographically secure)
  - Hashes OTPs with bcrypt before storage
  - Stores OTPs in Cosmos with TTL (auto-deletion after 10min)
  - Enforces rate limiting (5 OTP requests per hour per email)
  - Verifies OTPs with attempt tracking
  - Generates JWT tokens (access + refresh)
  - Manages token lifecycle

#### DocumentIntelligenceAgent
- **Responsibility**: PDF parsing and data extraction
- **Functions**:
  - Calls Azure Document Intelligence API
  - Extracts key-value pairs from PDFs
  - Maps extracted fields to form structures
  - Calculates per-field confidence scores
  - Handles OCR fallback for scanned documents
  - Returns structured data for validation

#### ValidationAgent
- **Responsibility**: Data accuracy and compliance
- **Functions**:
  - Cross-references form data vs extracted PDF data
  - Fuzzy string matching (using fuzzywuzzy)
  - Business rule validation:
    - Account holder must match business name
    - Expiry dates must be in future
    - Required fields completeness
  - Generates detailed validation reports
  - Flags issues for follow-up

#### CommunicationAgent
- **Responsibility**: Vendor communication
- **Functions**:
  - Identifies follow-up triggers (missing data, low confidence, delays)
  - Builds sanitized context (NO sensitive data)
  - Calls Azure OpenAI for email generation
  - Applies LLM guardrails:
    - System prompt constraints
    - Hallucination detection (regex patterns)
    - Confidence scoring
  - Auto-sends if confidence ≥85%
  - Creates drafts for human review if < 85%
  - Logs all LLM interactions with token usage

#### InsightsAgent
- **Responsibility**: Analytics and metrics
- **Functions**:
  - Calculates real-time dashboard metrics
  - Aggregates vendor counts by status
  - Computes average onboarding time
  - Generates 30-day trend data
  - Builds activity timelines per vendor
  - Caches metrics for performance

## Data Flow Diagrams

### Flow 1: Vendor Onboarding Request (Procurement)

```
Procurement User → POST /api/procurement/vendor-request
                          ↓
                  [FastAPI Router]
                          ↓
                  OrchestratorAgent
                          ↓
                  VendorIntakeAgent
                   ↓              ↓
            [Cosmos DB]      [Email Service]
            Create vendor    Send invitation
            Status: "requested"   ↓
                   ↓          Vendor receives email
            Status: "invitation_sent"
                          ↓
                  Return vendor_id to UI
```

### Flow 2: Vendor Document Submission

```
Vendor → POST /api/vendor/onboard/business + PDF
              ↓
        [JWT Auth Check]
              ↓
        Upload PDF to Blob Storage
              ↓
        Get SAS URL (temp access)
              ↓
     OrchestratorAgent.handle_document_submission()
              ↓
        ┌─────┴─────┐
        ▼           ▼
DocumentIntelAgent  ValidationAgent
Parse PDF           Wait for parsed data
Extract fields            ↓
Return data        Cross-reference form vs PDF
        │           Fuzzy match
        └─────┬─────┘
              ▼
      Validation complete
      Confidence: 91%
      Mismatches: 0
              ↓
      Store in Cosmos DB
              ↓
      If confidence < 85%
              ↓
      CommunicationAgent
      Generate follow-up
```

### Flow 3: LLM Follow-up Generation (with Guardrails)

```
Trigger (low confidence / missing data)
        ↓
CommunicationAgent.trigger_followup()
        ↓
Build sanitized context {vendor_name, issues[], missing_fields[]}
        ↓
Call Azure OpenAI
  System Prompt: "NEVER invent sensitive data..."
  User Prompt: "Vendor X has missing fields: [...]"
  Response Format: JSON
        ↓
Receive LLM response:
  {subject, body, confidence_score, requires_review}
        ↓
Apply Guardrails:
  1. Check for forbidden patterns (account numbers, etc.)
  2. Verify confidence_score
  3. Detect hallucinations
        ↓
    Decision Point:
    ┌──────────┴──────────┐
    ▼                     ▼
Confidence ≥85%      Confidence <85%
No hallucinations    OR hallucinations
    ↓                     ↓
Auto-send email       Save as draft
Update status         Status: draft_pending_review
    ↓                     ↓
Store in Cosmos       Notify procurement
Log token usage       Human review required
```

## Security Architecture

### Authentication Flow

```
1. Vendor clicks invitation link → /vendor/onboard/{token}
2. Frontend validates token → POST /api/auth/send-otp
3. Backend verifies token exists and not expired
4. Generate OTP (6 digits, random)
5. Hash OTP with bcrypt + salt
6. Store in Cosmos with TTL (5 min auto-delete)
7. Send OTP via Azure Communication Services
8. Vendor enters OTP → POST /api/auth/verify-otp
9. Backend retrieves hashed OTP
10. Verify hash matches (bcrypt.verify)
11. Generate JWT access token (8hr expiry)
12. Generate JWT refresh token (7 day expiry)
13. Set tokens in HttpOnly, Secure, SameSite=Strict cookies
14. Delete used OTP from Cosmos
15. Return success + vendor info
```

### Security Layers

1. **Transport Security**: HTTPS/TLS 1.3 for all communication
2. **Authentication**: Email OTP + JWT tokens
3. **Rate Limiting**: 5 OTP requests per hour per email
4. **Input Validation**: Pydantic (backend) + Zod (frontend)
5. **File Upload Security**:
   - Type validation (PDF only)
   - Size limit (5MB)
   - Virus scanning (future enhancement)
6. **LLM Security**:
   - Guardrails to prevent hallucination
   - Confidence thresholds
   - Human review for uncertain outputs
7. **Data Protection**:
   - No secrets in code (all via .env)
   - Encrypted at rest (Azure Storage Encryption)
   - Access control per resource

## Technology Decisions

### Why AGNO AgentOS?
- **Specialized Agents**: Each agent has single responsibility
- **Scalability**: Agents can be distributed across workers
- **Observability**: Built-in logging and state management
- **Memory**: Azure Cosmos DB integration for agent sessions
- **Flexibility**: Easy to add new agents without changing existing code

### Why Azure Cosmos DB?
- **Global Distribution**: Low latency worldwide
- **Flexible Schema**: NoSQL for varying vendor data
- **TTL Support**: Automatic OTP deletion
- **Scalability**: Serverless option for cost efficiency
- **Consistency Models**: Strong consistency for critical operations

### Why Azure Document Intelligence?
- **Prebuilt Models**: No training required
- **High Accuracy**: 90%+ for structured documents
- **Key-Value Extraction**: Automatic field detection
- **Table Support**: Extract tabular data
- **Multi-Language**: Handles various document languages

### Why Azure OpenAI (vs OpenAI Direct)?
- **Data Residency**: Data stays in Azure region
- **Enterprise Security**: Azure AD integration
- **Compliance**: Meets regulatory requirements
- **Cost Management**: Better tracking and limits
- **Integration**: Native Azure SDK patterns

## Deployment Architecture

### Production Environment

```
┌──────────────────────────────────────────────────────┐
│                 Internet Users                        │
└─────────────────────┬────────────────────────────────┘
                      │
┌─────────────────────▼────────────────────────────────┐
│              Azure Front Door (CDN)                   │
│              - WAF protection                         │
│              - SSL termination                        │
└─────────────────────┬────────────────────────────────┘
                      │
        ┌─────────────┴──────────────┐
        ▼                            ▼
┌──────────────┐            ┌──────────────────┐
│ Vercel       │            │ Azure Web App    │
│ (Frontend)   │            │ (Backend)        │
│ - Next.js    │            │ - FastAPI        │
│ - Static     │            │ - AGNO Agents    │
│ - Edge cache │            │ - Python 3.11    │
└──────────────┘            └────────┬─────────┘
                                     │
                    ┌────────────────┼────────────┐
                    ▼                ▼            ▼
              ┌──────────┐    ┌──────────┐  ┌──────────┐
              │ Cosmos   │    │ Blob     │  │ OpenAI   │
              │ DB       │    │ Storage  │  │ + Doc    │
              └──────────┘    └──────────┘  │ Intel    │
                                            └──────────┘
```

### Scalability Considerations

1. **Horizontal Scaling**: Azure Web App can scale to multiple instances
2. **Database**: Cosmos DB auto-scales based on RU/s
3. **Blob Storage**: Unlimited storage, geo-redundant
4. **Stateless Backend**: No server-side sessions (JWT in cookies)
5. **Caching**: Dashboard metrics cached for 30 seconds

## Data Model

### Cosmos DB Collections

#### Vendordetails Collection
```json
{
  "id": "vendor-uuid",
  "vendor_name": "ABC Corp",
  "vendor_email": "vendor@abc.com",
  "status": "waiting_for_validation",
  "created_at": "2025-11-15T10:30:00Z",
  
  "business_details": {...},
  "business_details_completed": true,
  
  "contact_details": {...},
  "contact_details_completed": true,
  
  "banking_details": {...},
  "banking_details_completed": true,
  
  "compliance_details": {...},
  "compliance_completed": true,
  
  "validation_results": {...},
  "overall_confidence_score": 0.92,
  
  "follow_ups_count": 2,
  "validated_at": null,
  "validated_by": null
}
```

#### OTPs Collection (with TTL)
```json
{
  "id": "vendor@example.com",
  "email": "vendor@example.com",
  "otp_hash": "$2b$12$...",
  "created_at": "2025-11-15T10:30:00Z",
  "expires_at": "2025-11-15T10:35:00Z",
  "attempts": 0,
  "max_attempts": 3,
  "used": false,
  "ttl": 300  // Auto-delete after 5 minutes
}
```

#### ValidationResults Collection
```json
{
  "id": "validation-uuid",
  "vendor_id": "vendor-uuid",
  "section": "business",
  "overall_confidence": 0.94,
  "matching_fields": ["legal_business_name", "business_registration_number"],
  "mismatches": [],
  "field_validations": [
    {
      "field": "legal_business_name",
      "form_value": "ABC Corp",
      "extracted_value": "ABC Corporation",
      "confidence": 0.95,
      "match_score": 0.88,
      "status": "match"
    }
  ],
  "created_at": "2025-11-15T10:35:00Z"
}
```

#### Followups Collection
```json
{
  "id": "followup-uuid",
  "vendor_id": "vendor-uuid",
  "type": "missing_data",
  "status": "sent",
  "subject": "Complete Your Business Details",
  "body": "Dear ABC Corp team, ...",
  "confidence_score": 0.91,
  "generated_by_llm": true,
  "llm_model": "gpt-4o-mini",
  "llm_token_usage": {"prompt": 150, "completion": 80},
  "hallucination_detected": false,
  "requires_review": false,
  "created_at": "2025-11-15T11:00:00Z",
  "sent_at": "2025-11-15T11:00:05Z"
}
```

## API Endpoints Summary

### Authentication
- `POST /api/auth/send-otp` - Request OTP
- `POST /api/auth/verify-otp` - Verify OTP + get JWT
- `POST /api/auth/refresh-token` - Refresh access token
- `POST /api/auth/logout` - Clear tokens

### Procurement
- `POST /api/procurement/vendor-request` - Create vendor + send invitation
- `GET /api/procurement/vendors` - List vendors (with filters)
- `GET /api/procurement/vendors/{id}` - Vendor details
- `PUT /api/procurement/vendors/{id}/validate` - Approve vendor
- `PUT /api/procurement/vendors/{id}/deny` - Reject vendor
- `DELETE /api/procurement/vendors/{id}` - Delete vendor
- `GET /api/procurement/dashboard/metrics` - Dashboard metrics

### Vendor Onboarding
- `POST /api/vendor/onboard/business` - Submit business details + PDF
- `POST /api/vendor/onboard/contact` - Submit contact details + PDF
- `POST /api/vendor/onboard/banking` - Submit banking details + PDF
- `POST /api/vendor/onboard/compliance` - Submit compliance + PDF
- `GET /api/vendor/onboard/progress` - Get completion status

### Follow-ups
- `GET /api/followups` - List all follow-ups
- `POST /api/followups/manual` - Trigger manual follow-up
- `GET /api/followups/{id}` - Get follow-up details
- `PUT /api/followups/{id}/approve` - Approve draft

## Performance Targets

- **API Response Time**: <500ms (95th percentile)
- **Document Parsing**: <3 seconds per PDF
- **LLM Generation**: <2 seconds per follow-up
- **Frontend Load Time**: <2 seconds (FCP)
- **Database Queries**: <100ms for single-item reads

## Monitoring & Observability

### Structured Logging
- JSON-formatted logs for Azure Application Insights
- Context-aware logging (vendor_id, agent_name, operation)
- Error tracking with stack traces
- Performance metrics

### Metrics Tracked
- OTP requests and success rate
- Document parsing duration and accuracy
- LLM token usage and costs
- Follow-up auto-send vs review rate
- API endpoint latency

### Alerts (Future)
- High error rate (>5% in 5 minutes)
- LLM hallucination detection spike
- Rate limit violations
- Database connection issues

## Design Principles

1. **Agent-First**: Business logic in specialized agents
2. **Async by Default**: All I/O operations non-blocking
3. **Fail-Fast**: Input validation at API boundary
4. **Idempotent Operations**: Safe to retry
5. **Observable**: Comprehensive logging
6. **Secure by Default**: No secrets in code, JWT in HttpOnly cookies
7. **Scalable**: Stateless design, horizontal scaling
8. **Testable**: Dependency injection, mockable services

## Future Enhancements

1. **Advanced Analytics**: ML models for prediction
2. **Real-time Updates**: WebSocket for live dashboard updates
3. **Mobile App**: React Native for vendors
4. **Multi-Language**: i18n support
5. **Blockchain Audit**: Immutable record of all actions
6. **Advanced AI**: GPT-4 Turbo for complex document analysis

---

**Version**: 1.0  
**Last Updated**: November 2025  
**Status**: Production-Ready Prototype

