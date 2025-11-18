# Quick Start Guide - Intelligent Vendor Onboarding

Get the system running in **under 15 minutes**.

## Prerequisites Check

```bash
# Check Python version (need 3.11+)
python --version

# Check Node.js version (need 18+)
node --version

# Check npm
npm --version
```

If any are missing, install them first.

## Step-by-Step Setup

### 1. Clone Repository
```bash
git clone <your-repo-url>
cd intelligent-vendor-onboarding
```

### 2. Backend Setup (5 minutes)

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
# The .env file already exists with your Azure credentials
# If not, create it from env.md in the project root

# Verify .env exists
ls .env

# Run backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend should start at: http://localhost:8000

Test it:
```bash
# In new terminal
curl http://localhost:8000/api/health
```

Expected response:
```json
{"status": "healthy", "service": "vendor-onboarding-api", "version": "1.0.0"}
```

### 3. Frontend Setup (5 minutes)

```bash
# In new terminal
cd frontend

# Install dependencies
npm install

# Create environment file
echo "NEXT_PUBLIC_API_BASE_URL=http://localhost:8000" > .env.local

# Run frontend
npm run dev
```

Frontend should start at: http://localhost:3000

### 4. Verify Setup (2 minutes)

Open browser and visit:
1. http://localhost:3000 - Should see landing page
2. http://localhost:8000/docs - Should see API documentation
3. http://localhost:3000/procurement/dashboard - Should see dashboard (will be empty)
4. http://localhost:3000/auth/login - Should see login page

## Quick Test Flow

### Test 1: Create Vendor Request

```bash
# Send API request
curl -X POST http://localhost:8000/api/procurement/vendor-request \
  -H "Content-Type: application/json" \
  -d '{
    "vendor_name": "Test Corp",
    "vendor_email": "test@example.com",
    "contact_person": "John Doe",
    "vendor_category": "IT Supplier"
  }'
```

Expected: Email invitation sent (check logs or email service)

### Test 2: Request OTP

```bash
curl -X POST http://localhost:8000/api/auth/send-otp \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com"
  }'
```

Expected: OTP sent to email (check logs for OTP code in development)

## Troubleshooting

### Backend won't start
- **Issue**: Module not found
- **Fix**: Ensure virtual environment is activated and dependencies installed
```bash
pip install -r requirements.txt
```

- **Issue**: Azure connection errors
- **Fix**: Verify .env file has correct Azure credentials
```bash
cat .env | grep COSMOS_ENDPOINT
```

### Frontend won't start
- **Issue**: Module not found
- **Fix**: Clear node_modules and reinstall
```bash
rm -rf node_modules package-lock.json
npm install
```

- **Issue**: API calls failing
- **Fix**: Ensure backend is running and NEXT_PUBLIC_API_BASE_URL is set
```bash
echo $NEXT_PUBLIC_API_BASE_URL
```

### Cosmos DB connection fails
- **Fix**: Check if Cosmos DB firewall allows your IP
```bash
az cosmosdb update \
  --name techtribe-cosmosdb \
  --resource-group vendor-onboarding-rg \
  --enable-public-network true
```

## Development Workflow

### Run Both Services Simultaneously

**Terminal 1 (Backend)**:
```bash
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
uvicorn app.main:app --reload --port 8000
```

**Terminal 2 (Frontend)**:
```bash
cd frontend
npm run dev
```

**Terminal 3 (Testing)**:
```bash
cd backend
pytest tests/ -v --cov=app
```

## Next Steps

Once everything is running:
1. ✅ Explore API docs at http://localhost:8000/docs
2. ✅ Create a test vendor request via UI
3. ✅ Test OTP login flow
4. ✅ Upload sample PDF and see validation
5. ✅ Check dashboard metrics

## Need Help?

- **API Documentation**: http://localhost:8000/docs
- **Project README**: See README.md for full details
- **Architecture**: See docs/ARCHITECTURE.md
- **Deployment**: See docs/DEPLOYMENT.md

---

**Setup Time**: ~15 minutes  
**Difficulty**: Easy  
**Status**: You're ready to develop!

