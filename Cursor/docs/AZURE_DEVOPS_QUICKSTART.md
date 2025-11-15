# Azure DevOps Quick Start Guide

Get your Vendor Onboarding System deployed to Azure in 30 minutes!

## 🚀 Quick Start (5 Steps)

### Step 1: Create Azure Resources (10 minutes)

```powershell
# Login to Azure
az login

# Run the provisioning script
.\scripts\create-azure-resources.ps1 -ResourceGroupName "vendor-onboarding-rg" -Location "eastus"
```

**OR** on Linux/Mac:
```bash
az login
chmod +x scripts/create-azure-resources.sh
./scripts/create-azure-resources.sh vendor-onboarding-rg eastus
```

**Save the output values** - you'll need them for pipeline variables!

### Step 2: Set Up Azure DevOps (5 minutes)

1. Go to https://dev.azure.com
2. Create organization (if needed)
3. Create project: `vendor-onboarding`
4. Copy the repository URL

### Step 3: Connect Your Code (5 minutes)

```powershell
# Run the setup script
.\scripts\setup-azure-devops.ps1 -OrganizationName "your-org" -ProjectName "vendor-onboarding"
```

**OR** manually:
```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin https://dev.azure.com/your-org/vendor-onboarding/_git/vendor-onboarding
git push -u origin main
```

### Step 4: Configure Pipelines (5 minutes)

1. **Create Service Connection:**
   - Go to: Project Settings → Service connections
   - New service connection → Azure Resource Manager
   - Name: `Azure-Service-Connection`
   - Select your subscription and resource group

2. **Create Backend Pipeline:**
   - Pipelines → New pipeline
   - Azure Repos Git → Select repository
   - Existing Azure Pipelines YAML file
   - Choose: `azure-pipelines-backend.yml`

3. **Create Frontend Pipeline:**
   - Repeat above steps
   - Choose: `azure-pipelines-frontend.yml`

### Step 5: Add Pipeline Variables (5 minutes)

Go to each pipeline → Edit → Variables → New variable

**Backend Pipeline Variables:**
```
COSMOS_ENDPOINT = <from Step 1 output>
COSMOS_KEY = <from Step 1 output> (mark as Secret)
AZURE_OPENAI_ENDPOINT = <from Step 1 output>
AZURE_OPENAI_KEY = <from Step 1 output> (mark as Secret)
AZURE_DOC_INTEL_ENDPOINT = <from Step 1 output>
AZURE_DOC_INTEL_KEY = <from Step 1 output> (mark as Secret)
AZURE_STORAGE_CONNECTION_STRING = <from Step 1 output> (mark as Secret)
SMTP_USERNAME = <your-smtp-username> (mark as Secret)
SMTP_PASSWORD = <your-smtp-password> (mark as Secret)
SMTP_FROM_EMAIL = noreply@yourdomain.com
JWT_SECRET_KEY = <generate with: openssl rand -hex 32> (mark as Secret)
FRONTEND_URL = https://your-frontend-url.azurestaticapps.net
```

**Frontend Pipeline Variables:**
```
NEXT_PUBLIC_API_BASE_URL = https://vendor-onboarding-api.azurewebsites.net
AZURE_STATIC_WEB_APP_DEPLOYMENT_TOKEN = <get from Azure Portal>
```

## ✅ Verify Deployment

1. **Backend Health Check:**
   ```
   https://vendor-onboarding-api.azurewebsites.net/api/health
   ```

2. **API Documentation:**
   ```
   https://vendor-onboarding-api.azurewebsites.net/docs
   ```

3. **Frontend:**
   ```
   https://your-frontend-url.azurestaticapps.net
   ```

## 📚 Detailed Documentation

- **Full Deployment Guide:** [AZURE_DEVOPS_DEPLOYMENT.md](./AZURE_DEVOPS_DEPLOYMENT.md)
- **Azure Resource Setup:** [DEPLOYMENT.md](./DEPLOYMENT.md)
- **Troubleshooting:** [TROUBLESHOOTING.md](./TROUBLESHOOTING.md)

## 🆘 Common Issues

### Pipeline fails with "Service connection not found"
- Verify service connection name matches pipeline YAML: `Azure-Service-Connection`
- Check service connection has access to your subscription

### Deployment fails with "Web App not found"
- Verify Web App name matches: Check Azure Portal or run `az webapp list`
- Update pipeline variable `AZURE_WEBAPP_NAME` if different

### Environment variables not working
- Verify all variables are marked as "Secret" where needed
- Check variable names match exactly (case-sensitive)
- Ensure variables are added to the correct pipeline

## 🎯 Next Steps

1. Set up branch policies for code reviews
2. Configure deployment approvals
3. Set up monitoring and alerts
4. Configure custom domains
5. Set up staging environment

---

**Need Help?** See the full documentation in `Cursor/docs/AZURE_DEVOPS_DEPLOYMENT.md`

