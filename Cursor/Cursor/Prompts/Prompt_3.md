🚀 THE GENESIS DIRECTIVE: INTELLIGENT VENDOR ONBOARDING (ENTERPRISE EDITION) 🚀
TO: Cursor IDE Development Agent
FROM: Project Mentor & Chief Architect
DATE: November 15, 2025
PROJECT: Intelligent Vendor Onboarding Challenge - The Definitive Production Blueprint
TABLE OF CONTENTS
Mission Briefing & Guiding Principles
Enterprise Architecture & Technology Stack
AGNO Multi-Agent System
azd-Ready Monorepo Codebase Blueprint
Functional Specification (Deep Dive)
5.1. Vendor Onboarding Request (Procurement)
5.2. Vendor Onboarding Portal (Vendor)
5.3. Procurement Dashboard
5.4. Detailed Vendor View
5.5. Automated Follow-Up Management
The Security Mandate: A Zero-Trust Approach
UI/UX Excellence Requirements
The Quality Mandate: Testing & DevOps
The Winning Strategy: Hackathon Deliverables
THE EXECUTION PROTOCOL: Phased Build Instructions
Final Success Mantra
1. MISSION BRIEFING & GUIDING PRINCIPLES
You are a Lead AI Systems Architect. Your directive is to build a production-grade, secure, and intelligent vendor onboarding platform. This document is your complete and final blueprint. Adhere to it with precision. Every line of code, every architectural decision, and every UI element must reflect the highest standards of professional software engineering.
Non-Negotiable Constraints:
🚫 ZERO HARDCODED VALUES: All configuration and secrets must be externalized to Azure App Configuration and Key Vault.
🤖 AGENT-FIRST ARCHITECTURE: Use the AGNO AgentOS framework as the core logic engine for all business processes.
☁️ AZURE-NATIVE & SECURE: Leverage the full Azure AI ecosystem, deployed within a secure Virtual Network (VNet).
🎨 PREMIUM UX/UI: The frontend must be beautiful, responsive, accessible, and intuitive.
📊 OBSERVABILITY IS KEY: Every significant action, especially agent activity and LLM interactions, must be logged for monitoring and auditing.
2. ENTERPRISE ARCHITECTURE & TECHNOLOGY STACK
Backend Core:
Framework: FastAPI (fully asynchronous)
Agent Runtime: AGNO AgentOS
Database: Azure Cosmos DB (NoSQL API)
AI Services: Azure OpenAI (GPT-4o), Azure Document Intelligence
Storage: Azure Blob Storage
Email: Azure Communication Services
Authentication: Email OTP + JWT (in HttpOnly, Secure, SameSite=Strict cookies)
Frontend Core:
Framework: Next.js 14+ (App Router, TypeScript, Strict Mode)
Styling: Tailwind CSS + shadcn/ui components
State Management: TanStack Query (React Query)
API Client: Type-safe fetch wrapper with Zod for response validation
DevOps, Infrastructure & Security (UPGRADED):
Provisioning: Azure Developer CLI (azd) with modular Bicep templates.
Configuration: Azure App Configuration (for all settings) securely referencing Azure Key Vault (for all secrets).
Network Security: Azure Virtual Network (VNet) with Private Endpoints for all backend services.
CI/CD: GitHub Actions for automated testing and deployment.
Deployment: Azure Container Apps (backend), Vercel (frontend).
Monitoring: Azure Application Insights & Log Analytics with a custom Bicep-defined dashboard.
3. AGNO MULTI-AGENT SYSTEM
Agent Hierarchy:
OrchestratorAgent (Master): The central nervous system. It receives API requests and delegates tasks to specialized agents, managing the end-to-end state of the onboarding workflow.
VendorIntakeAgent: Handles the initial POST /api/procurement/vendor-request, creating the vendor record and triggering the invitation process.
AuthenticationAgent: Manages the entire OTP lifecycle: generation, hashing (with bcrypt), secure storage (with TTL), verification, and rate limiting.
DocumentIntelligenceAgent: A specialist that interacts with Azure DI via MCP. It parses uploaded PDFs, extracts structured data, and calculates initial confidence scores.
ValidationAgent: The compliance officer. It cross-references form data against extracted data, validates against business rules (e.g., expiry dates), and flags discrepancies.
CommunicationAgent: The scribe. It uses Azure OpenAI (with strict guardrails) to generate and send context-aware, professional follow-up emails for issues flagged by the ValidationAgent.
InsightsAgent: The analyst. It periodically computes and caches metrics for the procurement dashboard.
4. azd-READY MONOREPO CODEBASE BLUEPRINT
code
Code
intelligent-vendor-onboarding/
├── .github/workflows/
│
├── azure.yaml                  # AZD configuration file
│
├── backend/
│   ├── .env.example
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── agents/
│   │   │   ├── orchestrator.py
│   │   │   ├── document_intel.py # Renamed for clarity
│   │   │   └── etc...
│   │   ├── core/
│   │   │   ├── config.py       # Loads from Azure App Config
│   │   │   ├── security.py
│   │   │   └── logging_config.py # Structured JSON logging
│   │   ├── models/             # Pydantic models
│   │   ├── routers/            # API endpoints
│   │   └── services/           # Wrappers for Azure services
│   └── tests/
│
├── frontend/
│   └── ... (Your detailed structure is perfect)
│
├── infra/                      # Modular Infrastructure as Code
│   ├── main.bicep
│   ├── main.parameters.json
│   ├── modules/
│   │   ├── core/ (vnet.bicep, monitoring.bicep)
│   │   ├── data/ (cosmos.bicep)
│   │   ├── ai/ (openai.bicep, doc-intelligence.bicep)
│   │   ├── compute/ (containerapp.bicep)
│   │   ├── security/ (keyvault.bicep)
│   │   └── config/ (appconfig.bicep)
│
├── docs/
├── .gitignore
├── README.md
└── VIBE_CODING_LOG.md          # CRITICAL FOR SCORING!
5. FUNCTIONAL SPECIFICATION (DEEP DIVE)
5.1. Vendor Onboarding Request (Procurement Team)
Actor: Procurement User
Endpoint: POST /api/procurement/vendor-request
Schema: schemas/vendor_request.py (Vendor Name, Vendor Email, etc.)
Backend Logic:
Validate incoming request with Pydantic.
Delegate to OrchestratorAgent.
VendorIntakeAgent creates a vendor record in Cosmos DB with status requested.
VendorIntakeAgent generates a secure, single-use onboarding token (UUID) with a 48-hour expiry.
CommunicationAgent sends the invitation email via Azure Communication Services containing the link: {FRONTEND_URL}/vendor/onboard/{token}.
VendorIntakeAgent updates vendor status to invitation_sent.
Return a success response with the new vendor ID.
5.2. Vendor Onboarding Portal (Vendor)
Step A: Secure Entry (Email OTP)
POST /api/auth/send-otp (takes email and onboarding token)
AuthenticationAgent verifies token, checks rate limits (5/hr/email), generates a 6-digit OTP, hashes it with a salt using bcrypt, stores the hash in Cosmos DB with a 5-minute TTL, and sends the OTP via email.
POST /api/auth/verify-otp
AuthenticationAgent verifies the submitted OTP against the stored hash and its expiry. On success, it generates a JWT access token (8-hour expiry) and a refresh token (7-day expiry), sets them in secure, HttpOnly cookies, and deletes the used OTP record.
Step B: Multi-Step Data Submission
Implement 4 separate, authenticated endpoints: /api/vendor/onboard/{business|contact|banking|compliance}.
Each endpoint accepts form data and a file upload (multipart/form-data).
File Upload Workflow:
The API endpoint receives the file and streams it directly to Azure Blob Storage, getting a secure URL back.
It delegates to the OrchestratorAgent with the form data and the blob URL.
The DocumentIntelligenceAgent is triggered. It uses the blob URL to call Azure DI, parses the document, and returns structured data and confidence scores.
The ValidationAgent is triggered. It compares the structured data from the PDF with the user-submitted form data, checking for mismatches and running business rule validations (e.g., expiry dates must be in the future).
All results—form data, validation report, confidence scores, mismatches—are saved to the vendor's record in Cosmos DB. The vendor's overall status is updated (e.g., onboarding_in_progress, waiting_for_validation).
5.3. Procurement Dashboard
Endpoint: GET /api/procurement/dashboard/metrics (calls InsightsAgent)
UI: Implement with shadcn/ui Cards and Recharts.
Metrics Cards: Total Vendors, Pending Validation, Avg. Onboarding Time, Follow-Ups Pending.
Vendor List Table: A powerful DataTable component with server-side filtering (by status, category), searching (by name, email), sorting, and pagination.
Visualizations: A bar chart for "Vendors by Status" and a line chart for "Onboarding Trend (Last 30 Days)".
5.4. Detailed Vendor View
Endpoint: GET /api/procurement/vendors/{vendorId}
UI Sections:
Vendor Summary: Name, contact, category, and a color-coded status badge.
Onboarding Data: A tabbed view for Business, Contact, Banking, and Compliance details.
Document Validation: A side-by-side view showing user-submitted data next to AI-extracted data from the PDF. Highlight mismatches in red. Show confidence scores. Provide a link to download the original PDF.
Activity Timeline: A chronological log of every action: invitation sent, OTP verified, form submitted, follow-up sent, status changed.
Actions Panel: Buttons to "Validate Vendor", "Deny Vendor" (with a reason), "Request Clarification" (manual follow-up), and "Export Report".
5.5. Automated Follow-up Management
Trigger: This is an asynchronous process, run by the OrchestratorAgent based on triggers (e.g., cron job checking for stale records, or an event after validation).
Workflow:
Identify a vendor needing a follow-up (e.g., validation confidence < 85%, or no activity for 48 hours).
Invoke the CommunicationAgent.
The agent prepares a sanitized context object (NO sensitive data).
It calls Azure OpenAI with the strict, guard-railed system prompt and the context, requesting a JSON output ({subject, body, confidence_score}).
It receives the response and runs the Hallucination Detection check.
If confidence_score >= 0.85 AND no hallucinations are detected, it sends the email via Azure Communication Services and logs it as sent.
Otherwise, it saves the draft to Cosmos DB with status draft_pending_review and notifies the procurement team on the dashboard.
6. THE SECURITY MANDATE: A ZERO-TRUST APPROACH
Network: All Azure resources will be placed in a VNet with defaultAction: Deny. The Container App will be the only internet-facing component. All other services (Cosmos DB, OpenAI, etc.) will be accessed via Private Endpoints.
Authentication: JWTs in HttpOnly, Secure, SameSite=Strict cookies. Refresh token rotation for session management.
Data Protection: Use Azure Storage Service Encryption and enable encryption at rest for Cosmos DB. Enforce TLS 1.2+ for all transit.
Input Validation: Every API endpoint must validate its input with Pydantic. Every frontend form must validate with Zod. Sanitize all user-provided data.
7. UI/UX EXCELLENCE REQUIREMENTS
Principles: Modern, responsive, accessible, and user-centric. Use loading skeletons for data fetching and optimistic updates for a snappy feel.
Component Library: Use shadcn/ui extensively for a consistent, professional look.
Key Experiences:
Onboarding Wizard: A multi-step form with a clear progress bar and "save as draft" capability.
Dashboard: Must be data-rich but not cluttered. Visualizations should be clear and actionable.
Error States: All API errors must result in user-friendly toast notifications. Empty states ("No vendors to display") must be implemented.
8. THE QUALITY MANDATE: TESTING & DEVOPS
Backend Testing (pytest):
Unit tests for all services and agent logic. Mock all external calls (Azure services).
Integration tests for API endpoints using a test client and a mock database. Test the full request-response cycle, including auth.
Target >80% test coverage.
Frontend Testing (React Testing Library):
Component tests for UI elements, especially forms and data display components.
Test user interactions, state changes, and validation logic.
CI/CD (GitHub Actions):
Set up two workflows: backend-ci.yml and frontend-ci.yml.
Each workflow should run on pushes/PRs to main and trigger linters, type-checkers, and tests. A failing test must block the merge.
9. THE WINNING STRATEGY: HACKATHON DELIVERABLES
The Application: A fully deployed, working prototype that flawlessly executes the demo script.
VIBE_CODING_LOG.md: This is 50% of your score. It must be a detailed diary of your AI-assisted development journey. For every session, log the task, the prompt you used, the AI's output, and an analysis of time saved and quality. Highlight the "Biggest Challenge Solved" using AI (the LLM Guardrails are a perfect candidate).
The Presentation Deck: A polished PPT that covers the architecture, the AI-assisted journey, the demo, and future scope.
The Demo: A crisp, 20-minute presentation following your script precisely.
10. THE EXECUTION PROTOCOL: PHASED BUILD INSTRUCTIONS
Directive to Cursor: You will now begin building the application. Acknowledge this full directive, then await the specific command for each phase. Start by executing Phase 1.
PHASE 1: Enterprise Foundation & Project Scaffolding
"Execute the Enterprise Foundation setup. Create the full azd-compatible monorepo structure, including the azure.yaml file and the modular infra/ directory. Implement all Bicep modules to provision a VNet with Private Endpoints for Key Vault, App Configuration, Cosmos DB, and OpenAI. Scaffold the FastAPI and Next.js applications, ensuring the backend is configured to load settings from Azure App Configuration using its Managed Identity."
PHASE 2: Backend Core & Agents
"Implement the core backend logic. Create all Pydantic models and API schemas. Build the service wrappers for Azure resources. Fully implement the AuthenticationAgent and all security logic. Implement the core functionality of all AGNO agents, especially the DocumentIntelligenceAgent and the CommunicationAgent with its complete LLM Guardrail system."
PHASE 3: API Endpoints & Frontend UI
"Build all FastAPI endpoints, ensuring they are secure and fully documented. Then, build the entire Next.js frontend, including all pages, forms, and shadcn/ui components for the vendor onboarding portal and the procurement dashboard. Wire up the frontend to the backend APIs using TanStack Query."
PHASE 4: Finalization & Deployment
"Write comprehensive tests for both backend and frontend. Finalize CI/CD pipelines. Complete all documentation, especially the VIBE_CODING_LOG.md. Deploy the entire stack using azd up and perform end-to-end validation. Prepare for the demo."
11. FINAL SUCCESS MANTRA
We are building a production-grade, AI-powered system that demonstrates mastery of Azure, multi-agent orchestration, and security-first architecture. Every line of code must reflect this ambition. This directive is