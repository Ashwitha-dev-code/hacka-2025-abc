# Deployment Guide - Intelligent Vendor Onboarding System

## Prerequisites

- Azure Subscription with required permissions
- Azure CLI installed and configured
- Node.js 18+ and npm
- Python 3.11+ and pip
- Azure DevOps account (for CI/CD)
- Git repository

## Azure Resources Required

### 1. Azure Cosmos DB
```bash
# Create Cosmos DB account with MongoDB API
az cosmosdb create \
  --name techtribe-cosmosdb \
  --resource-group vendor-onboarding-rg \
  --kind MongoDB \
  --server-version 4.2 \
  --default-consistency-level Eventual \
  --locations regionName=eastus

# Create database
az cosmosdb mongodb database create \
  --account-name techtribe-cosmosdb \
  --resource-group vendor-onboarding-rg \
  --name procurement

# Create collections
collections=("Vendordetails" "OTPs" "Followups" "ValidationResults" "BankingDetails" "Businessdetails" "ComplianceCertifications" "ContactDetails")

for collection in "${collections[@]}"; do
  az cosmosdb mongodb collection create \
    --account-name techtribe-cosmosdb \
    --resource-group vendor-onboarding-rg \
    --database-name procurement \
    --name $collection
done
```

### 2. Azure OpenAI
```bash
# Create Azure OpenAI resource
az cognitiveservices account create \
  --name hackathon2025openaiendpoint \
  --resource-group vendor-onboarding-rg \
  --kind OpenAI \
  --sku S0 \
  --location eastus

# Deploy GPT-4o-mini model
az cognitiveservices account deployment create \
  --name hackathon2025openaiendpoint \
  --resource-group vendor-onboarding-rg \
  --deployment-name gpt-4o-mini \
  --model-name gpt-4o-mini \
  --model-version "2024-07-18" \
  --model-format OpenAI \
  --sku-name Standard
```

### 3. Azure Document Intelligence
```bash
# Create Document Intelligence resource
az cognitiveservices account create \
  --name hackathon2025documentintelligence \
  --resource-group vendor-onboarding-rg \
  --kind FormRecognizer \
  --sku S0 \
  --location eastus
```

### 4. Azure Blob Storage
```bash
# Create storage account
az storage account create \
  --name techtribesa \
  --resource-group vendor-onboarding-rg \
  --location eastus \
  --sku Standard_LRS

# Create containers
az storage container create \
  --name documentloading \
  --account-name techtribesa

az storage container create \
  --name vendor-reports \
  --account-name techtribesa
```

### 5. Azure Communication Services
```bash
# Create Communication Services resource
az communication create \
  --name techtribecommunicationservices \
  --resource-group vendor-onboarding-rg \
  --location global \
  --data-location UnitedStates

# Configure email domain (follow Azure portal steps)
```

### 6. Azure Web App
```bash
# Create App Service Plan
az appservice plan create \
  --name vendor-onboarding-plan \
  --resource-group vendor-onboarding-rg \
  --sku B1 \
  --is-linux

# Create Web App
az webapp create \
  --name vendor-onboarding-api \
  --resource-group vendor-onboarding-rg \
  --plan vendor-onboarding-plan \
  --runtime "PYTHON:3.11"

# Enable logging
az webapp log config \
  --name vendor-onboarding-api \
  --resource-group vendor-onboarding-rg \
  --application-logging filesystem \
  --detailed-error-messages true \
  --failed-request-tracing true \
  --level verbose
```

## Backend Deployment (Azure Web App)

### Method 1: Azure DevOps Pipeline (Recommended)

1. **Set up Azure DevOps Project**:
   - Create new project
   - Connect to GitHub repository
   - Create service connection to Azure subscription

2. **Configure Pipeline**:
   - Pipeline file already created: `azure-pipelines.yml`
   - Set up build triggers (main branch)
   - Configure environment variables in pipeline

3. **Configure App Settings**:
```bash
az webapp config appsettings set \
  --name vendor-onboarding-api \
  --resource-group vendor-onboarding-rg \
  --settings \
    ENVIRONMENT=production \
    LOG_LEVEL=INFO \
    COSMOS_ENDPOINT="<your-cosmos-endpoint>" \
    COSMOS_KEY="<your-cosmos-key>" \
    AZURE_OPENAI_ENDPOINT="<your-openai-endpoint>" \
    AZURE_OPENAI_KEY="<your-openai-key>" \
    ...
```

4. **Deploy**:
```bash
# Commit and push to main branch
git add .
git commit -m "Initial deployment"
git push origin main

# Azure DevOps pipeline will automatically:
# 1. Run tests
# 2. Build application
# 3. Deploy to Azure Web App
```

### Method 2: Manual Deployment (Quick Test)

```bash
cd backend

# Create deployment package
zip -r deploy.zip . -x "*.git*" -x "*__pycache__*" -x "venv/*"

# Deploy to Azure Web App
az webapp deployment source config-zip \
  --name vendor-onboarding-api \
  --resource-group vendor-onboarding-rg \
  --src deploy.zip

# Set startup command
az webapp config set \
  --name vendor-onboarding-api \
  --resource-group vendor-onboarding-rg \
  --startup-file "uvicorn app.main:app --host 0.0.0.0 --port 8000"

# Restart web app
az webapp restart \
  --name vendor-onboarding-api \
  --resource-group vendor-onboarding-rg
```

## Frontend Deployment (Vercel)

### Step 1: Connect Repository to Vercel
1. Go to [vercel.com](https://vercel.com)
2. Click "Import Project"
3. Connect GitHub repository
4. Select `frontend/` directory as root

### Step 2: Configure Environment Variables
In Vercel project settings, add:
```
NEXT_PUBLIC_API_BASE_URL=https://vendor-onboarding-api.azurewebsites.net
NEXT_PUBLIC_ENVIRONMENT=production
```

### Step 3: Configure Build Settings
- Framework Preset: Next.js
- Root Directory: `frontend`
- Build Command: `npm run build`
- Output Directory: `.next`
- Install Command: `npm install`

### Step 4: Deploy
```bash
# Install Vercel CLI
npm i -g vercel

# Deploy from frontend directory
cd frontend
vercel --prod
```

## Post-Deployment Verification

### Backend Health Checks
```bash
# Basic health
curl https://vendor-onboarding-api.azurewebsites.net/api/health

# Readiness check (database connection)
curl https://vendor-onboarding-api.azurewebsites.net/api/health/ready

# API documentation
open https://vendor-onboarding-api.azurewebsites.net/docs
```

### Frontend Access
```bash
# Open deployed frontend
open https://your-app.vercel.app

# Test procurement portal
open https://your-app.vercel.app/procurement/dashboard

# Test vendor login
open https://your-app.vercel.app/auth/login
```

## Environment Variables Checklist

### Backend (.env in Azure Web App Settings)
- [ ] COSMOS_ENDPOINT
- [ ] COSMOS_KEY
- [ ] COSMOS_DATABASE
- [ ] All COSMOS_CONTAINER_* variables
- [ ] AZURE_OPENAI_ENDPOINT
- [ ] AZURE_OPENAI_KEY
- [ ] AZURE_OPENAI_DEPLOYMENT_GPT4
- [ ] AZURE_DOC_INTEL_ENDPOINT
- [ ] AZURE_DOC_INTEL_KEY
- [ ] AZURE_STORAGE_CONNECTION_STRING
- [ ] AZURE_COMMUNICATION_CONNECTION_STRING
- [ ] AZURE_COMMUNICATION_SENDER_EMAIL
- [ ] JWT_SECRET_KEY (generate with `openssl rand -hex 32`)
- [ ] FRONTEND_URL (Vercel URL)
- [ ] BACKEND_URL (Azure Web App URL)
- [ ] ENVIRONMENT=production

### Frontend (Vercel Environment Variables)
- [ ] NEXT_PUBLIC_API_BASE_URL (Azure Web App URL)

## Monitoring Setup

### Application Insights
```bash
# Create Application Insights
az monitor app-insights component create \
  --app vendor-onboarding-insights \
  --location eastus \
  --resource-group vendor-onboarding-rg

# Get instrumentation key
az monitor app-insights component show \
  --app vendor-onboarding-insights \
  --resource-group vendor-onboarding-rg \
  --query instrumentationKey -o tsv

# Add to Web App settings
az webapp config appsettings set \
  --name vendor-onboarding-api \
  --resource-group vendor-onboarding-rg \
  --settings APPINSIGHTS_INSTRUMENTATIONKEY="<key>"
```

## Troubleshooting

### Backend Not Starting
```bash
# Check logs
az webapp log tail \
  --name vendor-onboarding-api \
  --resource-group vendor-onboarding-rg

# Check app settings
az webapp config appsettings list \
  --name vendor-onboarding-api \
  --resource-group vendor-onboarding-rg
```

### Database Connection Issues
- Verify Cosmos DB firewall allows Azure services
- Check connection string format
- Test connection from local machine
- Verify container names match exactly

### Email Not Sending
- Verify Azure Communication Services domain is verified
- Check sender email is from verified domain
- Review email logs in Azure portal
- Test with different recipient email

## Rollback Procedure

### Backend Rollback
```bash
# List previous deployments
az webapp deployment list \
  --name vendor-onboarding-api \
  --resource-group vendor-onboarding-rg

# Rollback to previous version
az webapp deployment source delete \
  --name vendor-onboarding-api \
  --resource-group vendor-onboarding-rg \
  --slot production
```

### Frontend Rollback
```bash
# In Vercel dashboard:
# 1. Go to Deployments
# 2. Find previous working deployment
# 3. Click "Promote to Production"
```

## Performance Optimization

### Backend
- Enable Azure Web App Always On
- Configure auto-scaling rules
- Use Azure CDN for static assets
- Enable Application Insights profiling

### Frontend
- Use Vercel Edge Network for global CDN
- Enable image optimization
- Configure caching headers
- Use Next.js incremental static regeneration

## Security Checklist

- [ ] No secrets committed to Git
- [ ] HTTPS enforced for all endpoints
- [ ] CORS configured with specific origins
- [ ] Rate limiting enabled
- [ ] Input validation on all endpoints
- [ ] File upload size limits enforced
- [ ] JWT tokens in HttpOnly cookies
- [ ] Security headers configured
- [ ] Dependency security audit passed

---

**Deployment Status**: Ready for production  
**Last Updated**: November 2025  
**Maintained By**: TechTribe Team

