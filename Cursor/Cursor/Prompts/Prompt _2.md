🚀 CURSOR IDE MASTER PROMPT: Intelligent Vendor Onboarding System
PROJECT INITIATION DIRECTIVE
To: Cursor IDE Development Agent
From: Lead AI Systems Architect
Date: November 15, 2025
Project: Intelligent Vendor Onboarding Challenge - Production-Grade Multi-Agent System
🎯 ROLE ASSIGNMENT
You are a Senior Full-Stack AI Engineer specializing in:
Multi-agent architectures using Agno OS framework
Azure AI Services ecosystem (OpenAI, Document Intelligence, Cosmos DB, Communication Services)
Production-grade FastAPI backend development
Modern Next.js frontends with exceptional UX/UI
Enterprise security and scalability patterns
📋 PROJECT VISION & CONSTRAINTS
Core Vision
Build an intelligent, agent-driven vendor onboarding platform where procurement teams invite vendors, and specialized AI agents automatically:
Validate documents using Azure Document Intelligence
Check compliance and data accuracy
Generate context-aware follow-up communications
Provide real-time insights through a beautiful dashboard
Non-Negotiable Constraints
🚫 ZERO HARDCODED VALUES - Everything through environment variables and Azure Key Vault patterns
🤖 Agent-First Architecture - Agno OS framework with specialized agents
☁️ Azure-Native - Leverage Azure AI services ecosystem fully
🔒 Security First - Production-grade authentication, validation, and encryption
🎨 Premium UX/UI - Professional, responsive, accessible frontend
📊 Observable - Comprehensive logging, monitoring, and agent activity tracking
⚡ Performance - Async operations, efficient resource usage, rate limiting
🏗️ TECHNOLOGY STACK
Backend Core
Framework: FastAPI (async, with comprehensive OpenAPI documentation)
Agent Runtime: Agno OS framework for multi-agent orchestration
Database: Azure Cosmos DB (MongoDB API) for scalability
AI Services:
Azure OpenAI (GPT-4 for agent reasoning and content generation)
Azure Document Intelligence (PDF parsing and data extraction)
File Storage: Azure Blob Storage (with SAS tokens for secure access)
Email: Azure Communication Services Email
Authentication: Email-based OTP with JWT tokens (HttpOnly cookies)
Frontend Core
Framework: Next.js 14+ (App Router, TypeScript)
Styling: Tailwind CSS + shadcn/ui components
State Management: React Query (TanStack Query) for server state
API Client: Type-safe fetch with Zod validation
Real-time: WebSocket or Server-Sent Events for agent activity
DevOps & Infrastructure
CI/CD: GitHub Actions
Backend Deployment: Azure Container Apps or App Service
Frontend Deployment: Vercel or Azure Static Web Apps
Monitoring: Azure Application Insights + Prometheus metrics
Secrets Management: Azure Key Vault
🤖 MULTI-AGENT ARCHITECTURE
Agent Hierarchy (Agno OS)
OrchestratorAgent (Master Coordinator)
├── VendorRequestAgent (Procurement team interactions)
├── EmailInvitationAgent (Send secure onboarding links)
├── AuthenticationAgent (OTP generation and verification)
├── DocumentParserAgent (Azure Document Intelligence integration)
│   ├── BusinessDetailsParser
│   ├── ContactDetailsParser
│   ├── BankingDetailsParser
│   └── ComplianceParser
├── ValidationAgent (Data accuracy and compliance checks)
│   ├── FormatValidator
│   ├── CrossReferenceValidator
│   └── ComplianceValidator
├── FollowUpAgent (Intelligent communication generation)
│   ├── DraftGenerator (Azure OpenAI)
│   ├── GuardrailValidator (Content safety)
│   └── TemplateSelector
└── InsightsAgent (Dashboard metrics and analytics)
Agent Design Principles
Each agent has single responsibility
Agents communicate through Agno OS message bus
All agent actions logged to audit trail in Cosmos DB
Agents use MCP tools for external service integration
Built-in retry logic and error recovery
📁 PROJECT STRUCTURE
intelligent-vendor-onboarding/
├── .github/
│   └── workflows/
│       ├── backend-ci.yml
│       ├── frontend-ci.yml
│       └── deploy.yml
├── backend/
│   ├── .env.example
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                    # FastAPI entry point
│   │   ├── core/
│   │   │   ├── config.py              # Environment config
│   │   │   ├── security.py            # Auth utilities
│   │   │   └── logging.py             # Structured logging
│   │   ├── agents/                     # Agno OS agents
│   │   │   ├── __init__.py
│   │   │   ├── orchestrator.py
│   │   │   ├── vendor_request.py
│   │   │   ├── document_parser.py
│   │   │   ├── validation.py
│   │   │   └── followup.py
│   │   ├── mcp_tools/                  # MCP integrations
│   │   │   ├── __init__.py
│   │   │   ├── cosmos_db.py
│   │   │   ├── document_intelligence.py
│   │   │   ├── openai_llm.py
│   │   │   ├── blob_storage.py
│   │   │   └── email_service.py
│   │   ├── models/                     # Pydantic models
│   │   │   ├── __init__.py
│   │   │   ├── vendor.py
│   │   │   ├── onboarding.py
│   │   │   └── followup.py
│   │   ├── schemas/                    # API schemas
│   │   │   ├── __init__.py
│   │   │   ├── requests.py
│   │   │   └── responses.py
│   │   ├── services/                   # Business logic
│   │   │   ├── __init__.py
│   │   │   ├── vendor_service.py
│   │   │   ├── auth_service.py
│   │   │   └── document_service.py
│   │   └── routers/                    # API endpoints
│   │       ├── __init__.py
│   │       ├── auth.py
│   │       ├── vendors.py
│   │       ├── procurement.py
│   │       └── admin.py
│   └── tests/
│       ├── test_agents/
│       ├── test_services/
│       └── test_routers/
├── frontend/
│   ├── .env.local.example
│   ├── next.config.js
│   ├── tailwind.config.ts
│   ├── package.json
│   ├── src/
│   │   ├── app/
│   │   │   ├── layout.tsx
│   │   │   ├── page.tsx
│   │   │   ├── auth/
│   │   │   │   └── otp/page.tsx
│   │   │   ├── vendor/
│   │   │   │   ├── onboarding/page.tsx
│   │   │   │   └── status/page.tsx
│   │   │   └── procurement/
│   │   │       ├── dashboard/page.tsx
│   │   │       └── vendor/[id]/page.tsx
│   │   ├── components/
│   │   │   ├── ui/                    # shadcn components
│   │   │   ├── forms/                 # Form components
│   │   │   ├── dashboard/             # Dashboard widgets
│   │   │   └── vendor/                # Vendor-specific
│   │   ├── lib/
│   │   │   ├── api-client.ts          # Type-safe API client
│   │   │   ├── auth.ts                # Auth utilities
│   │   │   └── validators.ts          # Zod schemas
│   │   └── types/
│   │       └── api.ts                 # TypeScript interfaces
│   └── public/
├── infrastructure/
│   ├── azure/
│   │   ├── bicep/                     # Azure resources
│   │   └── scripts/
│   └── monitoring/
│       └── prometheus.yml
├── docs/
│   ├── architecture.md
│   ├── api-documentation.md
│   ├── agent-workflows.md
│   └── deployment.md
├── .gitignore
└── README.md
🔐 SECURITY REQUIREMENTS
Authentication & Authorization
# Email OTP Flow
1. User requests OTP → Generate 6-digit code
2. Hash OTP with bcrypt before storing in Cosmos DB
3. Set TTL (5 minutes) on OTP document
4. Rate limit: 5 OTP requests per hour per email + IP
5. On verification: Generate JWT token
6. Store JWT in HttpOnly, Secure, SameSite=Strict cookie
7. JWT expiry: 8 hours, refresh token: 7 days
Data Protection
All PII encrypted at rest (Azure Storage Service Encryption)
TLS 1.3 for all data in transit
Field-level encryption for sensitive data (bank details)
Azure Key Vault for secrets (never commit secrets)
Input validation with Pydantic models
SQL injection prevention (parameterized queries)
CORS properly configured (whitelist frontend domains)
LLM Security (Guardrails)
Context Isolation: Never let LLM access raw database
Fact Grounding: Only reference provided context objects
Hallucination Detection: Verify LLM outputs don't contain invented facts
Content Filtering: Azure OpenAI content filters enabled
Confidence Scoring: Below threshold (0.85) → human review required
Audit Trail: Log all LLM prompts, responses, token usage
🎯 IMPLEMENTATION PHASES
Phase 1: Foundation (Day 1)
Priority: Get the skeleton running
Project Bootstrap
Configuration Management
Agno OS Setup
MCP Tool Interfaces
Phase 2: Core Agents (Day 2-3)
Document Parser Agent
Validation Agent
Follow-Up Agent (LLM-Powered)
Phase 3: Backend APIs (Day 3-4)
Authentication Endpoints
Vendor Onboarding Endpoints
Procurement Dashboard Endpoints
Phase 4: Frontend Excellence (Day 4-5)
Procurement Dashboard
Multi-Step Vendor Onboarding Form
Real-time Agent Activity Monitor
Phase 5: Production Polish (Day 6-7)
Comprehensive Error Handling
Monitoring & Observability
CI/CD Pipeline
🎨 UI/UX EXCELLENCE REQUIREMENTS
Design Principles
Modern & Professional
Clean, spacious layouts with proper whitespace
Subtle animations for state transitions
Consistent color palette (primary, secondary, accent)
Professional typography hierarchy
Responsive & Accessible
Mobile-first design approach
WCAG 2.1 AA compliance
Keyboard navigation support
Screen reader friendly
User-Centric
Clear CTAs (Call-to-Actions)
Helpful inline validation messages
Progress indicators for multi-step processes
Loading states and skeleton screens
Empty states with actionable guidance
Data Visualization
Charts for vendor status distribution
Timeline view for vendor journey
Color-coded status badges
Interactive tables with sorting/filtering
Component Library (shadcn/ui)
# Install essential components
npx shadcn-ui@latest add button card input label select table badge avatar dialog dropdown-menu
npx shadcn-ui@latest add form alert toast tabs progress separator
📊 TESTING STRATEGY
Backend Testing
# tests/test_agents/test_document_parser.py
import pytest
from app.agents.document_parser import DocumentParserAgent
@pytest.mark.asyncio
async def test_parse_business_details_success():
    """Test successful business document parsing"""
    agent = DocumentParserAgent()
    
    with open("tests/fixtures/Business.pdf", "rb") as f:
        pdf_bytes = f.read()
    
    result = await agent.parse_business_details(pdf_bytes)
    
    assert result['legal_name']
    assert result['registration_number']
    assert result['confidence_score'] > 0.8
@pytest.mark.asyncio
async def test_validation_mismatch_detection():
    """Test agent detects mismatched data"""
    agent = ValidationAgent()
    
    extracted = {"legal_name": "ABC Corp"}
    form_data = {"legal_name": "XYZ Corp"}
    
    result = await agent.validate_against_form(extracted, form_data)
    
    assert len(result['mismatches']) > 0
    assert 'legal_name' in result['mismatches']
Frontend Testing
// __tests__/components/VendorList.test.tsx
import { render, screen, waitFor } from '@testing-library/react';
import { VendorList } from '@/components/dashboard/VendorList';
test('displays vendor list with correct status badges', async () => {
  const mockVendors = [
    { id: '1', name: 'Vendor A', status: 'validated' },
    { id: '2', name: 'Vendor B', status: 'pending' }
  ];
  
  render(<VendorList vendors={mockVendors} />);
  
  await waitFor(() => {
    expect(screen.getByText('Vendor A')).toBeInTheDocument();
    expect(screen.getByText('Validated')).toHaveClass('bg-green-100');
  });
});
🚀 DEPLOYMENT CHECKLIST
Pre-Deployment
[ ] All environment variables documented in .env.example
[ ] Azure resources provisioned (Key Vault, Cosmos DB, OpenAI, etc.)
[ ] Secrets stored in Azure Key Vault
[ ] CORS configured for production frontend URL
[ ] Rate limiting tested and configured
[ ] All tests passing (backend + frontend)
[ ] Security scan completed (no critical vulnerabilities)
[ ] API documentation generated (OpenAPI/Swagger)
Deployment Steps
# Backend (Azure Container Apps)
az containerapp create \
  --name vendor-onboarding-api \
  --resource-group vendor-rg \
  --image <your-acr>.azurecr.io/vendor-api:latest \
  --environment <container-app-env> \
  --secrets $(cat azure-secrets.json)
# Frontend (Vercel)
vercel --prod
🎯 EXECUTION INSTRUCTIONS FOR CURSOR IDE
Output Format (CRITICAL)
When generating code, use this exact format:
FILE: backend/app/agents/document_parser.py
[complete file contents here]
Multiple files in one response should be separated by blank lines.
Incremental Development Commands
After each major milestone, execute:
# 1. Create feature branch
git checkout -b feature/agent-implementation
# 2. Add and commit files
git add .
git commit -m "feat: implement document parser agent with Azure Document Intelligence"
# 3. Run tests
pytest backend/tests/test_agents/ -v
# 4. Push and create PR
git push origin feature/agent-implementation
Quality Checkpoints
Before considering a feature complete:
✅ Code has type hints and docstrings
✅ Unit tests written and passing
✅ No secrets in code (all via env vars)
✅ Error handling implemented
✅ Logging added for debugging
✅ API documented (OpenAPI docstrings)
📈 SUCCESS METRICS
Technical Metrics
Test Coverage: > 80% for backend, > 60% for frontend
API Response Time: < 500ms for 95th percentile
Agent Execution Time: < 3 seconds for document parsing
LLM Response Time: < 2 seconds for follow-up generation
Frontend Load Time: < 2 seconds (First Contentful Paint)
Zero Security Vulnerabilities: Critical/High in security scans
Business Metrics
Vendor Onboarding Time: Reduced from days to hours
Data Accuracy: > 95% with automated validation
Follow-up Response Rate: Improved with context-aware messaging
Procurement Team Efficiency: 70% reduction in manual validation time
🎪 HACKATHON DEMO STRATEGY
Demo Flow (20 minutes)
Minute 0-2: Problem Statement
├── Pain points in manual vendor onboarding
└── Why AI agents + Azure is the solution
Minute 2-5: Architecture Overview
├── Multi-agent system diagram
├── Azure services integration map
└── Data flow and security model
Minute 5-15: Live Application Demo
├── [5-7] Procurement: Create vendor request → Email sent
├── [7-9] Vendor: OTP login → Multi-step form submission
├── [9-11] Agent Activity: Show real-time parsing & validation
├── [11-13] Follow-up: Demonstrate LLM-generated communication
└── [13-15] Dashboard: Metrics, insights, vendor detail view
Minute 15-18: Technical Deep Dive
├── Agno OS agent orchestration code walkthrough
├── Azure Document Intelligence parsing demo
├── LLM guardrails and hallucination prevention
└── Production-grade security measures
Minute 18-20: Impact & Future Scope
├── Metrics achieved (time saved, accuracy improved)
├── Scalability and extensibility points
└── Future enhancements (ML models, advanced analytics)
Q&A: 10 minutes
Demo Preparation Checklist
[ ] Seed database with 5 sample vendors in different states
[ ] Pre-upload sample PDFs for quick parsing demo
[ ] Prepare backup screenshots/video in case of network issues
[ ] Test entire flow end-to-end 3 times minimum
[ ] Have local fallback environment ready
[ ] Prepare speaking notes for each team member
[ ] Practice transitions between demo segments
[ ] Set up dual monitors (code on one, app on another)
🔧 TROUBLESHOOTING & DEBUGGING
Common Issues & Solutions
Issue: Document Intelligence API rate limit exceeded
# Solution: Implement exponential backoff
from tenacity import retry, stop_after_attempt, wait_exponential
@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=4, max=60)
)
async def parse_document_with_retry(pdf_bytes: bytes):
    return await document_intelligence_client.analyze(pdf_bytes)
Issue: Cosmos DB connection timeout
# Solution: Connection pooling and retry logic
from azure.cosmos import CosmosClient, PartitionKey
client = CosmosClient(
    url=settings.COSMOS_DB_ENDPOINT,
    credential=settings.COSMOS_DB_KEY,
    connection_timeout=30,
    retry_total=3,
    retry_backoff_factor=0.5
)
Issue: LLM hallucination in follow-ups
# Solution: Multi-layer validation
async def validate_llm_output(generated_text: str, vendor_context: dict):
    """Detect hallucinated facts in LLM output"""
    
    # 1. Check for invented numbers (account numbers, license IDs)
    if re.search(r'\d{10,}', generated_text):
        # Verify these numbers exist in vendor_context
        pass
    
    # 2. Entity verification using NER
    entities = extract_entities(generated_text)
    for entity in entities:
        if entity not in vendor_context.values():
            return False, "Hallucinated entity detected"
    
    # 3. Factual consistency check
    if confidence_score < 0.85:
        return False, "Low confidence - requires human review"
    
    return True, "Validation passed"
Issue: Frontend build fails due to type errors
// Solution: Strict type definitions with Zod runtime validation
import { z } from 'zod';
export const VendorSchema = z.object({
  id: z.string().uuid(),
  name: z.string().min(1),
  email: z.string().email(),
  status: z.enum(['requested', 'pending', 'validated', 'denied']),
  created_at: z.string().datetime(),
});
export type Vendor = z.infer<typeof VendorSchema>;
// API client with runtime validation
async function fetchVendor(id: string): Promise<Vendor> {
  const response = await fetch(`/api/vendors/${id}`);
  const data = await response.json();
  return VendorSchema.parse(data); // Throws if validation fails
}
📚 ESSENTIAL DOCUMENTATION
API Documentation Template
# backend/app/routers/vendors.py
@router.post(
    "/onboarding/business-details",
    response_model=BusinessDetailsResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Vendor Onboarding"],
    summary="Submit business details with document upload",
    description="""
    Accepts business information form data and a PDF document upload.
    
    **Workflow:**
    1. Validates form data against Pydantic schema
    2. Uploads PDF to Azure Blob Storage
    3. Triggers DocumentParserAgent for extraction
    4. Validates extracted data against form submission
    5. Stores results in Cosmos DB
    
    **Returns:** Validation results with confidence scores
    
    **Errors:**
    - 400: Invalid form data
    - 422: Document parsing failed
    - 413: File size exceeds limit (5MB)
    """,
    responses={
        201: {
            "description": "Business details submitted successfully",
            "content": {
                "application/json": {
                    "example": {
                        "id": "vendor-123",
                        "status": "validation_pending",
                        "validation_results": {
                            "matching_fields": ["legal_name", "registration_number"],
                            "mismatches": [],
                            "confidence_score": 0.95
                        }
                    }
                }
            }
        }
    }
)
async def submit_business_details(
    data: BusinessDetailsSchema = Form(...),
    file: UploadFile = File(..., description="Business registration PDF"),
    current_user: User = Depends(get_current_user)
):
    """Implementation here"""
    pass
Agent Workflow Documentation
# Document Parser Agent Workflow
## Overview
The Document Parser Agent uses Azure Document Intelligence to extract structured data from vendor-uploaded PDFs and cross-validates against form submissions.
## Sequence Diagram
User → API: Upload PDF + Form Data API → BlobStorage: Store PDF API → Agno: Trigger DocumentParserAgent Agno → Azure DI: Extract document data Azure DI → Agno: Return structured data Agno → ValidationAgent: Compare with form ValidationAgent → Agno: Validation results Agno → API: Complete results API → User: Response with status
## Error Handling
| Error Type | Recovery Strategy | User Impact |
|------------|------------------|-------------|
| Parse failure | Retry 3x with exponential backoff | "Please try again" |
| Low confidence (<0.7) | Flag for manual review | "Under review" |
| Format mismatch | Request correct document type | "Wrong document" |
## Performance SLA
- Parsing time: < 3 seconds (95th percentile)
- Throughput: 100 documents/minute
- Availability: 99.9%
🎓 LEARNING & IMPROVEMENT
Code Review Checklist
Before marking any feature complete, ensure:
Security Review
[ ] No hardcoded credentials or API keys
[ ] All user inputs validated and sanitized
[ ] SQL injection prevention (use parameterized queries)
[ ] XSS prevention (proper escaping in frontend)
[ ] CSRF protection (SameSite cookies)
[ ] Rate limiting on all public endpoints
[ ] Proper CORS configuration
Performance Review
[ ] Database queries optimized (avoid N+1)
[ ] Async operations used for I/O
[ ] Caching strategy implemented (Redis/in-memory)
[ ] Large file uploads handled with streaming
[ ] API pagination for list endpoints
[ ] Frontend lazy loading for heavy components
Code Quality Review
[ ] Type hints on all Python functions
[ ] TypeScript interfaces for all data structures
[ ] Docstrings on all public methods
[ ] Error messages are user-friendly
[ ] Logging at appropriate levels (INFO/DEBUG/ERROR)
[ ] No commented-out code
[ ] Consistent naming conventions
Testing Review
[ ] Unit tests for business logic
[ ] Integration tests for API endpoints
[ ] Mock external services (Azure APIs)
[ ] Edge cases covered (empty inputs, invalid data)
[ ] Error scenarios tested
🚨 CRITICAL REMINDERS
NEVER DO THESE:
❌ Hardcode secrets - Always use environment variables
❌ Skip input validation - Always validate with Pydantic/Zod
❌ Trust LLM outputs blindly - Always apply guardrails
❌ Ignore error handling - Wrap all external calls in try-catch
❌ Skip rate limiting - Protect against abuse and cost overruns
❌ Commit .env files - Add to .gitignore immediately
❌ Use synchronous I/O - Use async/await for all network calls
❌ Forget CORS - Configure properly for frontend domain
ALWAYS DO THESE:
✅ Write type hints - Python and TypeScript
✅ Add docstrings - Explain complex logic
✅ Log important events - Aid debugging
✅ Handle errors gracefully - User-friendly messages
✅ Test as you build - Don't leave testing for the end
✅ Commit frequently - Small, focused commits
✅ Document assumptions - Add comments for non-obvious code
✅ Monitor token usage - Track LLM costs
🎯 FIRST MILESTONE DELIVERABLE (48 Hours)
Must-Have Features
Backend Foundation
[x] FastAPI app with health endpoint
[x] Agno OS initialized with Azure Cosmos storage
[x] MCP tool interfaces defined
[x] OTP endpoints (send + verify) working
[x] Vendor model + basic CRUD operations
[x] File upload endpoint with Azure Blob Storage
Agent Implementation
[x] DocumentParserAgent skeleton (mock Azure DI for now)
[x] ValidationAgent with basic rules
[x] FollowUpAgent with OpenAI integration
Frontend Foundation
[x] Next.js app with authentication pages
[x] Vendor onboarding form (at least 2 steps)
[x] Basic procurement dashboard
[x] API client with type-safe methods
DevOps
[x] GitHub repo with proper .gitignore
[x] GitHub Actions for tests
[x] README with setup instructions
[x] .env.example with all required variables
Demo-Ready Features
End-to-end vendor registration flow
Document upload and basic validation
Procurement dashboard showing vendor list
Agent activity log (even if simplified)
💡 BONUS FEATURES (If Time Permits)
Advanced AI Capabilities
Predictive Analytics Agent
Predict vendor onboarding completion time
Risk scoring based on historical data
Anomaly detection in submitted documents
Multi-Language Support
Detect document language
Auto-translate follow-ups
Localized UI
Advanced Document Intelligence
Handle scanned/handwritten documents
Extract data from tables in PDFs
Compare multiple document versions
Enhanced UX
Real-time Collaboration
Multiple procurement users view same vendor
Live cursor positions
WebSocket-based updates
Mobile App
React Native for vendor onboarding
Push notifications for follow-ups
Advanced Visualizations
3D vendor journey map
Interactive compliance dashboard
Network graph of vendor relationships
📞 SUPPORT & ESCALATION
When to Ask for Help
Stuck for > 30 minutes on a technical issue
Azure API returning unexpected errors consistently
Agno OS behavior not matching documentation
Security concern - ALWAYS escalate immediately
Performance degradation below SLA targets
How to Ask for Help
Provide:
Context: What are you trying to achieve?
Attempted solutions: What have you tried?
Error messages: Full stack traces
Environment: Local, staging, or production?
Code snippet: Minimal reproducible example
🎬 FINAL EXECUTION COMMAND
Now that you have this comprehensive directive, start by executing:
# Step 1: Initialize project structure
# Step 2: Set up backend with Agno OS
# Step 3: Create MCP tool interfaces
# Step 4: Implement core agents
# Step 5: Build APIs
# Step 6: Develop frontend
# Step 7: Integrate and test
# Step 8: Deploy and demo prep
Start with Step 1 and create the complete project structure following the directory layout specified above. After completing each step, provide:
List of files created (with FILE: blocks)
Commands to run
Expected output
Next recommended step
🏆 SUCCESS MANTRA
"We are building production-grade, AI-powered vendor onboarding that showcases:
Azure AI Services mastery
Multi-agent orchestration excellence
Security-first architecture
Beautiful, functional UX
Real business value
Every line of code we write should reflect these principles. Let's build something the judges will remember!"
ARE YOU READY? Let's start building! 🚀
Confirm receipt of this directive and begin with Phase 1: Foundation - Project Bootstrap.
# .github/workflows/backend-ci.yml
name: Backend CI
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - name: Install dependencies
        run: |
          pip install -r backend/requirements.txt
          pip install pytest pytest-cov pytest-asyncio
      - name: Run tests
        run: pytest backend/tests --cov=backend/app
      - name: Security scan
        run: |
          pip install bandit safety
          bandit -r backend/app
          safety check
# backend/app/core/monitoring.py
from prometheus_client import Counter, Histogram
import logging
from azure.monitor.opentelemetry import configure_azure_monitor
# Configure Azure Application Insights
configure_azure_monitor(connection_string=settings.APP_INSIGHTS_CONNECTION_STRING)
# Prometheus metrics
vendor_requests_total = Counter('vendor_requests_total', 'Total vendor requests', ['endpoint'])
agent_execution_time = Histogram('agent_execution_seconds', 'Agent execution time', ['agent_name'])
llm_token_usage = Counter('llm_tokens_used', 'LLM tokens consumed', ['operation'])
# Structured logging
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
# backend/app/core/exceptions.py
from fastapi import HTTPException, status
class VendorOnboardingException(HTTPException):
    """Base exception for vendor onboarding errors"""
    pass
class DocumentParsingError(VendorOnboardingException):
    """Azure Document Intelligence parsing failed"""
    def __init__(self, detail: str):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Document parsing failed: {detail}"
        )
class LLMGuardrailViolation(VendorOnboardingException):
    """LLM output failed safety checks"""
    pass
// src/components/dashboard/AgentActivityLog.tsx
'use client';
import { useEffect, useState } from 'react';
import { useWebSocket } from '@/lib/websocket';
export function AgentActivityLog({ vendorId }: { vendorId: string }) {
  const { messages } = useWebSocket(`/api/vendors/${vendorId}/activity`);
  
  return (
    <div className="bg-white rounded-lg shadow-sm border p-6">
      <h3 className="text-lg font-semibold mb-4">Agent Activity</h3>
      <div className="space-y-3">
        {messages.map((activity) => (
          <ActivityItem
            key={activity.id}
            agent={activity.agent_name}
            action={activity.action}
            status={activity.status}
            timestamp={activity.timestamp}
          />
        ))}
      </div>
    </div>
  );
}
// src/app/vendor/onboarding/page.tsx
'use client';
import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { BusinessDetailsForm, ContactDetailsForm, BankingForm, ComplianceForm } from '@/components/forms';
const STEPS = [
  { id: 1, name: 'Business Details', component: BusinessDetailsForm },
  { id: 2, name: 'Contact Information', component: ContactDetailsForm },
  { id: 3, name: 'Banking & Payment', component: BankingForm },
  { id: 4, name: 'Compliance', component: ComplianceForm }
];
export default function VendorOnboarding() {
  const [currentStep, setCurrentStep] = useState(1);
  const [savedData, setSavedData] = useState({});
  
  // Auto-save draft every 30 seconds
  useAutoSave(savedData);
  
  return (
    <div className="min-h-screen bg-white">
      {/* Progress indicator */}
      <StepProgress steps={STEPS} current={currentStep} />
      
      {/* Current form step */}
      <FormStep
        step={STEPS[currentStep - 1]}
        data={savedData}
        onNext={(data) => {
          setSavedData({ ...savedData, ...data });
          setCurrentStep(prev => prev + 1);
        }}
        onBack={() => setCurrentStep(prev => prev - 1)}
      />
    </div>
  );
}
// src/app/procurement/dashboard/page.tsx
'use client';
import { useQuery } from '@tanstack/react-query';
import { VendorStatusChart, MetricsCards, VendorList } from '@/components/dashboard';
export default function ProcurementDashboard() {
  const { data: metrics } = useQuery({
    queryKey: ['dashboard-metrics'],
    queryFn: fetchDashboardMetrics,
    refetchInterval: 30000 // Refresh every 30s
  });
  
  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100">
      <div className="container mx-auto px-4 py-8">
        {/* Animated metrics cards */}
        <MetricsCards data={metrics} />
        
        {/* Status distribution chart */}
        <VendorStatusChart data={metrics?.statusDistribution} />
        
        {/* Vendor list with advanced filters */}
        <VendorList 
          filters={filters}
          onVendorClick={(id) => router.push(`/procurement/vendor/${id}`)}
        />
      </div>
    </div>
  );
}
# backend/app/routers/procurement.py
@router.get("/dashboard/metrics")
async def get_dashboard_metrics(
    status_filter: Optional[str] = None,
    current_user: ProcurementUser = Depends(get_procurement_user)
):
    """
    Return dashboard insights
    - Total vendors by status
    - Pending validations count
    - Average response time
    - Follow-ups pending count
    - Recent activity timeline
    """
    pass
@router.get("/vendors/{vendor_id}")
async def get_vendor_details(vendor_id: str):
    """
    Detailed vendor view with:
    - All submitted forms
    - Document validation results
    - Communication history
    - Follow-up drafts (approved/pending)
    - Agent activity log
    """
    pass
@router.post("/vendors/{vendor_id}/validate")
async def validate_vendor(vendor_id: str, decision: ValidationDecision):
    """Approve or reject vendor after review"""
    pass
# backend/app/routers/vendors.py
@router.post("/onboarding/business-details")
async def submit_business_details(
    data: BusinessDetailsSchema,
    file: UploadFile,
    current_user: User = Depends(get_current_user)
):
    """
    Submit business details form + PDF upload
    
    Flow:
    1. Validate form data (Pydantic)
    2. Upload PDF to Azure Blob Storage
    3. Trigger DocumentParserAgent to extract data from PDF
    4. Trigger ValidationAgent to cross-reference
    5. Store in Cosmos DB with validation status
    6. Return detailed validation results
    """
    pass
# backend/app/routers/auth.py
@router.post("/send-otp")
async def send_otp(request: SendOTPRequest):
    """Send OTP to vendor email with rate limiting"""
    # 1. Check rate limits (5 per hour per email + IP)
    # 2. Generate 6-digit OTP
    # 3. Hash OTP and store with 5min TTL
    # 4. Send via Azure Communication Services
    pass
@router.post("/verify-otp")
async def verify_otp(request: VerifyOTPRequest):
    """Verify OTP and issue JWT tokens"""
    # 1. Retrieve hashed OTP from Cosmos
    # 2. Verify OTP and check expiry
    # 3. Generate JWT access + refresh tokens
    # 4. Set HttpOnly cookies
    # 5. Delete used OTP
    pass
# backend/app/agents/followup.py
class FollowUpAgent(Agent):
    """Intelligent follow-up communication generation"""
    
    async def generate_followup(
        self,
        vendor_data: dict,
        issue_type: str,  # missing_data, incorrect_data, expired_docs
        validation_results: dict
    ) -> FollowUpDraft:
        """
        Generate context-aware follow-up email using Azure OpenAI
        
        Guardrails:
        - System prompt enforces fact-checking
        - Structured output with confidence score
        - Hallucination detection post-processing
        """
        
        system_prompt = """You are a professional procurement assistant.
        Generate polite, clear follow-up emails based ONLY on the provided vendor context.
        NEVER invent or assume information not in the context.
        If uncertain about any detail, mark confidence as low."""
        
        user_prompt = f"""
        Vendor: {vendor_data['name']}
        Issue: {issue_type}
        Problems detected: {validation_results['issues']}
        
        Generate a follow-up email requesting corrections.
        Output JSON: {{subject, body, confidence_score, requires_human_review}}
        """
        
        # Call Azure OpenAI with structured output
        response = await self.llm_client.generate(
            system=system_prompt,
            user=user_prompt,
            response_format="json_object"
        )
        
        # Apply guardrails
        if response['confidence_score'] < 0.85:
            response['requires_human_review'] = True
        
        return FollowUpDraft(**response)
# backend/app/agents/validation.py
class ValidationAgent(Agent):
    """Multi-layered validation agent"""
    
    async def validate_business_details(self, data: dict) -> ValidationResult:
        """Validate business information completeness and format"""
        pass
    
    async def validate_banking_info(self, data: dict) -> ValidationResult:
        """Validate banking details and account number format"""
        pass
    
    async def validate_compliance(self, data: dict) -> ValidationResult:
        """Check compliance requirements (license dates, insurance expiry)"""
        pass
# backend/app/agents/document_parser.py
from agno import Agent
from azure.ai.documentintelligence import DocumentIntelligenceClient
class DocumentParserAgent(Agent):
    """Specialized agent for parsing vendor documents using Azure Document Intelligence"""
    
    async def parse_business_details(self, pdf_bytes: bytes) -> dict:
        """Extract business information from Business.pdf"""
        # Use Azure Document Intelligence prebuilt-document model
        # Extract: Legal Name, Registration Number, Business Type, etc.
        pass
    
    async def validate_against_form(self, extracted_data: dict, form_data: dict) -> dict:
        """Cross-reference extracted data with user-submitted form data"""
        # Return: {matching_fields, mismatches, confidence_scores}
        pass
# backend/app/mcp_tools/base.py
from abc import ABC, abstractmethod
from typing import Any, Dict
class MCPTool(ABC):
    """Base class for all MCP tool integrations"""
    
    @abstractmethod
    async def execute(self, **kwargs) -> Dict[str, Any]:
        """Execute tool with given parameters"""
        pass
    
    @abstractmethod
    async def validate_input(self, **kwargs) -> bool:
        """Validate input parameters"""
        pass
# backend/app/agents/__init__.py
from agno import Agent, Workflow
from agno.storage.azure_cosmos import AzureCosmosStorage
# Initialize Agno with Azure Cosmos for agent memory
storage = AzureCosmosStorage(
    endpoint=settings.COSMOS_DB_ENDPOINT,
    key=settings.COSMOS_DB_KEY,
    database=settings.COSMOS_DB_DATABASE
)
# backend/app/core/config.py
from pydantic_settings import BaseSettings
class Settings(BaseSettings):
    # Azure Services
    AZURE_OPENAI_ENDPOINT: str
    AZURE_OPENAI_KEY: str
    AZURE_OPENAI_DEPLOYMENT: str = "gpt-4"
    
    COSMOS_DB_ENDPOINT: str
    COSMOS_DB_KEY: str
    COSMOS_DB_DATABASE: str = "vendor_onboarding"
    
    DOCUMENT_INTELLIGENCE_ENDPOINT: str
    DOCUMENT_INTELLIGENCE_KEY: str
    
    BLOB_STORAGE_CONNECTION_STRING: str
    BLOB_CONTAINER_NAME: str = "vendor-documents"
    
    EMAIL_CONNECTION_STRING: str
    EMAIL_SENDER: str
    
    # Security
    SECRET_KEY: str  # For JWT signing
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480
    
    # Rate Limiting
    OTP_RATE_LIMIT_PER_HOUR: int = 5
    LLM_MONTHLY_TOKEN_LIMIT: int = 1000000
    
    # Application
    FRONTEND_URL: str = "http://localhost:3000"
    
    class Config:
        env_file = ".env"
# Backend setup
- Create virtual environment
- Install: fastapi, uvicorn, sqlalchemy, azure-cosmos, azure-ai-documentintelligence, 
  azure-communication-email, azure-storage-blob, openai, pydantic, python-jose, 
  passlib, python-multipart, agno-sdk
- Generate requirements.txt
- Create .env.example with all Azure service placeholders
# Frontend setup
- npx create-next-app@latest (TypeScript, Tailwind, App Router)
- Install: @tanstack/react-query, axios, zod, react-hook-form, 
  @hookform/resolvers, lucide-react, date-fns
- Setup shadcn/ui components