# hackE-2025

Intelligent Vendor Onboarding System - AI-powered vendor onboarding platform with AGNO AgentOS, FastAPI backend, and Next.js frontend.

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- Azure subscription with required services

### Local Development

**Backend:**
```bash
cd Cursor/backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
# Configure .env file
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Frontend:**
```bash
cd Cursor/frontend
npm install
# Configure .env.local with NEXT_PUBLIC_API_BASE_URL
npm run dev
```

## Deployment

### Frontend (Vercel)
See [DEPLOYMENT.md](Cursor/docs/DEPLOYMENT.md) for detailed instructions.

### Backend (Render)
See [DEPLOYMENT.md](Cursor/docs/DEPLOYMENT.md) for detailed instructions.

## Project Structure

```
hackE-2025/
├── Cursor/
│   ├── backend/          # FastAPI + AGNO backend
│   ├── frontend/         # Next.js 14 frontend
│   └── docs/             # Documentation
└── README.md
```

## Documentation

Full documentation available in [Cursor/docs/](Cursor/docs/README.md)

## License

MIT License - Built for Evoke Technologies Hackathon 2025

