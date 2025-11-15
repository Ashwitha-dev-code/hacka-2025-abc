# Intelligent Vendor Onboarding System

AI-powered vendor onboarding platform with AGNO AgentOS, FastAPI backend, and Next.js frontend.

## Project Overview

This system streamlines vendor onboarding for procurement teams by:
- **Automated Document Validation**: Azure Document Intelligence extracts and validates PDF documents
- **Smart Follow-ups**: LLM-powered communication with guardrails to prevent hallucination
- **Real-time Tracking**: Complete visibility into vendor onboarding progress
- **Multi-Agent Architecture**: AGNO AgentOS orchestrates specialized agents for each task

## Architecture

```
┌─────────────────────────────────────────────────┐
│         Next.js 14 Frontend (TypeScript)        │
│    Procurement Dashboard | Vendor Portal        │
└────────────────────┬────────────────────────────┘
                     │ REST API
┌────────────────────▼────────────────────────────┐
│          FastAPI + AGNO AgentOS Backend         │
│  ┌───────────────────────────────────────────┐ │
│  │      OrchestratorAgent (Master)           │ │
│  └─────────┬─────────────────────────────────┘ │
│    ┌───────┼────────┬────────┬────────┐        │
│    ▼       ▼        ▼        ▼        ▼        │
│  Intake  Auth  DocIntel  Valid  Comm           │
└────────────────────┬────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────┐
│              Azure Services                      │
│  Cosmos DB | OpenAI | Doc Intelligence          │
│  Blob Storage | Communication Services          │
└─────────────────────────────────────────────────┘
```

## Technology Stack

### Backend
- **Framework**: FastAPI (async)
- **Agent Runtime**: AGNO AgentOS
- **Database**: Azure Cosmos DB (MongoDB API)
- **AI Services**: Azure OpenAI (GPT-4), Azure Document Intelligence
- **Storage**: Azure Blob Storage
- **Email**: Azure Communication Services
- **Auth**: Python PyJWT (built-in)

### Frontend
- **Framework**: Next.js 14 (App Router, TypeScript)
- **Styling**: Tailwind CSS + shadcn/ui
- **State**: TanStack Query (React Query)
- **Forms**: React Hook Form + Zod

### DevOps
- **CI/CD**: GitHub Actions → Azure DevOps
- **Deployment**: Azure Web App (backend), Vercel (frontend)

## Setup Instructions

### Prerequisites
- Python 3.11+
- Node.js 18+
- Azure subscription with required services provisioned

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env
# Edit .env with your Azure credentials

# Run development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at: `http://localhost:8000`
API Documentation: `http://localhost:8000/docs`

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Configure environment
cp .env.local.example .env.local
# Edit .env.local with backend URL

# Run development server
npm run dev
```

Frontend will be available at: `http://localhost:3000`

## Environment Variables

### Backend (.env)
See `backend/.env.example` for complete list. Key variables:
- `COSMOS_ENDPOINT`, `COSMOS_KEY` - Azure Cosmos DB
- `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_KEY` - Azure OpenAI
- `AZURE_DOC_INTEL_ENDPOINT`, `AZURE_DOC_INTEL_KEY` - Document Intelligence
- `AZURE_STORAGE_CONNECTION_STRING` - Blob Storage
- `AZURE_COMMUNICATION_CONNECTION_STRING` - Email service
- `JWT_SECRET_KEY` - JWT signing key

### Frontend (.env.local)
- `NEXT_PUBLIC_API_BASE_URL` - Backend API URL

## Key Features

### 1. Vendor Onboarding Request (Procurement)
- Create vendor request with basic details
- System automatically sends invitation email with secure link
- Track vendor status in real-time

### 2. Email-Based OTP Authentication
- Secure 6-digit OTP sent to vendor email
- Rate-limited (5 requests per hour)
- JWT tokens with HttpOnly cookies

### 3. Multi-Step Vendor Onboarding
4 progressive forms with PDF validation:
- Business Details + Business.pdf
- Contact Details + Contact.pdf
- Banking & Payment + Banking.pdf
- Compliance & Certifications + Compliance.pdf

Each form:
- Real-time validation
- Auto-save as draft
- AI document validation
- Confidence scoring
- Mismatch detection

### 4. Procurement Dashboard
- Comprehensive metrics (total vendors, pending validation, etc.)
- Vendor list with filters and search
- Status tracking
- Activity timeline
- Export to PDF

### 5. Automated Follow-ups
- LLM-powered email generation (Azure OpenAI)
- Guardrails to prevent hallucination
- Auto-send if confidence ≥85%
- Human review for low-confidence drafts
- Manual follow-up option

## AGNO Multi-Agent System

### Agents:
1. **OrchestratorAgent**: Master coordinator
2. **VendorIntakeAgent**: Request handling & invitations
3. **AuthenticationAgent**: OTP & JWT management
4. **DocumentIntelligenceAgent**: PDF parsing
5. **ValidationAgent**: Data cross-referencing
6. **CommunicationAgent**: LLM follow-ups
7. **InsightsAgent**: Dashboard metrics

## Testing

### Backend Tests
```bash
cd backend
pytest tests/ --cov=app --cov-report=html
```

### Frontend Tests
```bash
cd frontend
npm test
```

## Deployment

### Backend to Azure Web App
```bash
# Via Azure DevOps pipeline
# Trigger on push to main branch
```

### Frontend to Vercel
```bash
cd frontend
vercel --prod
```

## API Documentation

FastAPI auto-generates OpenAPI documentation:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Security Features

- **No Hardcoded Secrets**: All via .env and Azure Key Vault
- **Email OTP**: 6-digit codes, bcrypt hashed, 10-minute expiry
- **JWT Tokens**: HttpOnly, Secure, SameSite=Strict cookies
- **Rate Limiting**: 5 OTP requests per hour per email
- **Input Validation**: Pydantic (backend) + Zod (frontend)
- **LLM Guardrails**: Hallucination detection, confidence scoring
- **File Upload**: PDF only, 5MB max, type validation

## Demo Credentials

For testing purposes (development only):
- Procurement Email: `procurement@example.com`
- Test Vendor Email: `vendor@example.com`

## Project Structure

```
intelligent-vendor-onboarding/
├── backend/                 # FastAPI + AGNO backend
│   ├── app/
│   │   ├── agents/         # AGNO multi-agent system
│   │   ├── core/           # Config, security, logging
│   │   ├── models/         # Pydantic models
│   │   ├── routers/        # API endpoints
│   │   ├── services/       # Azure service wrappers
│   │   └── main.py
│   ├── tests/              # Pytest tests
│   └── requirements.txt
├── frontend/                # Next.js 14 frontend
│   ├── src/
│   │   ├── app/            # App Router pages
│   │   ├── components/     # React components
│   │   ├── lib/            # Utilities
│   │   └── types/          # TypeScript types
│   └── package.json
├── docs/                    # Documentation
│   ├── ARCHITECTURE.md
│   └── VIBE_CODING_LOG.md  # AI-assisted development log
└── README.md
```

## Hackathon Deliverables

1. ✅ Working prototype with all core features
2. ✅ VIBE_CODING_LOG.md documenting AI-assisted development
3. ✅ Comprehensive testing (unit + integration)
4. ✅ Deployed to Azure (backend) and Vercel (frontend)
5. ✅ Presentation deck with architecture and demos

## Contributing

This is a hackathon project. For questions or issues, contact the team.

## License

MIT License - Built for Evoke Technologies Hackathon 2025

---

**Built with ❤️ using Cursor AI and GitHub Copilot**

