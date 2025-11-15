# Azure DevOps Deployment Guide
## Intelligent Vendor Onboarding System

Complete step-by-step guide for deploying to Azure using Azure DevOps CI/CD pipelines.

---

## 📋 Prerequisites Checklist

Before starting, ensure you have:

- [ ] Azure Subscription with Contributor or Owner role
- [ ] Azure DevOps account (free tier available at https://dev.azure.com)
- [ ] Git installed locally
- [ ] Azure CLI installed (`az --version` to verify)
- [ ] All Azure resources created (see [DEPLOYMENT.md](./DEPLOYMENT.md))

---

## 🚀 Step 1: Set Up Azure DevOps Organization and Project

### 1.1 Create Organization (if needed)

1. Go to https://dev.azure.com
2. Sign in with your Microsoft account
3. If you don't have an organization:
   - Click "Create organization"
   - Choose a unique organization name
   - Select your region
   - Click "Continue"

### 1.2 Create Project

1. In your organization, click **"New project"**
2. Fill in the details:
   - **Project name**: `vendor-onboarding` (or your preferred name)
   - **Description**: "Intelligent Vendor Onboarding System"
   - **Visibility**: Private (recommended) or Public
   - **Version control**: Git
   - **Work items process**: Agile (or your preference)
3. Click **"Create"**

---

## 🔧 Step 2: Initialize Git Repository Locally

### 2.1 Check Current Git Status

```bash
# Navigate to your project root
cd C:\Users\rgunde\OneDrive\hack-2025\Cursor

# Check if git is already initialized
git status
```

### 2.2 Initialize Git (if not already done)

```bash
# Initialize git repository
git init

# Add all files
git add .

# Create initial commit
git commit -m "Initial commit: Vendor Onboarding System"
```

### 2.3 Configure Git (if not already done)

```bash
# Set your name and email
git config user.name "Your Name"
git config user.email "your.email@example.com"
```

---

## 🔗 Step 3: Connect to Azure DevOps Repository

### 3.1 Create Repository in Azure DevOps

1. In your Azure DevOps project, go to **Repos → Files**
2. If it's a new project, you'll see a page with repository setup instructions
3. Copy the repository URL (it will look like):
   ```
   https://dev.azure.com/YourOrg/YourProject/_git/YourProject
   ```

### 3.2 Add Remote and Push Code

```bash
# Add Azure DevOps as remote origin
git remote add origin https://dev.azure.com/YourOrg/YourProject/_git/YourProject

# Verify remote was added
git remote -v

# Push code to Azure DevOps
git branch -M main
git push -u origin main
```

**Note**: You may be prompted to authenticate:
- Use **Personal Access Token (PAT)** (recommended)
- Or use **Git Credential Manager**

### 3.3 Create Personal Access Token (if needed)

1. Click your profile icon (top right) → **User settings**
2. Click **Personal access tokens**
3. Click **+ New Token**
4. Configure:
   - **Name**: `Azure DevOps Deployment`
   - **Organization**: Select your organization
   - **Expiration**: Set appropriate expiration
   - **Scopes**: Check **Code (Read & Write)**
5. Click **Create**
6. **Copy the token** (you won't see it again!)
7. Use this token as your password when pushing

---

## 🏗️ Step 4: Create Service Connection to Azure

### 4.1 Create Azure Service Connection

1. In Azure DevOps, go to **Project Settings** (bottom left)
2. Under **Pipelines**, click **Service connections**
3. Click **+ New service connection**
4. Select **Azure Resource Manager**
5. Click **Next**
6. Choose **Workload Identity federation (automatic)** (recommended) or **Service principal (manual)**
7. Click **Next**
8. Configure:
   - **Subscription**: Select your Azure subscription
   - **Resource group**: Select or create `vendor-onboarding-rg`
   - **Service connection name**: `Azure-Service-Connection`
   - **Security**: Check **Grant access permission to all pipelines**
9. Click **Save**

---

## 🔨 Step 5: Create CI/CD Pipelines

### 5.1 Backend Pipeline

1. Go to **Pipelines → Pipelines**
2. Click **Create Pipeline**
3. Select **Azure Repos Git**
4. Select your repository
5. When prompted to choose a template, click **"Use the classic editor"** (or use YAML)
6. For YAML approach:
   - Select **"Starter pipeline"**
   - Replace the content with the backend pipeline from `azure-pipelines-backend.yml`
   - Click **Save**
   - Commit directly to `main` branch

**OR** use the existing `azure-pipelines.yml` file:

```bash
# The pipeline file is already in your repo
# Just commit and push it
git add azure-pipelines.yml
git commit -m "Add Azure DevOps pipeline"
git push origin main
```

Then:
1. Go to **Pipelines → Pipelines**
2. Click **New pipeline**
3. Select **Azure Repos Git**
4. Select your repository
5. Select **Existing Azure Pipelines YAML file**
6. Choose `azure-pipelines-backend.yml` (or `azure-pipelines.yml`)
7. Click **Continue** → **Run**

### 5.2 Frontend Pipeline

1. Follow the same steps as backend
2. Use `azure-pipelines-frontend.yml` file
3. Configure the pipeline to deploy to Azure Static Web Apps or Azure Container Apps

---

## ⚙️ Step 6: Configure Pipeline Variables

### 6.1 Add Pipeline Variables (Secrets)

1. Go to **Pipelines → Pipelines**
2. Click on your pipeline
3. Click **Edit** (or **...** → **Edit**)
4. Click **Variables** (top right)
5. Add the following variables (mark sensitive ones as **Secret**):

#### Backend Variables:

```
# Azure Resources
AZURE_WEBAPP_NAME = vendor-onboarding-api
AZURE_RESOURCE_GROUP = vendor-onboarding-rg
AZURE_SUBSCRIPTION_ID = <your-subscription-id>

# Environment Variables (mark as Secret)
COSMOS_ENDPOINT = <your-cosmos-endpoint>
COSMOS_KEY = <secret>
COSMOS_DATABASE = procurement
AZURE_OPENAI_ENDPOINT = <your-openai-endpoint>
AZURE_OPENAI_KEY = <secret>
AZURE_OPENAI_DEPLOYMENT_GPT4 = gpt-4o-mini
AZURE_DOC_INTEL_ENDPOINT = <your-doc-intel-endpoint>
AZURE_DOC_INTEL_KEY = <secret>
AZURE_STORAGE_CONNECTION_STRING = <secret>
SMTP_SERVER = mail.smtp2go.com
SMTP_PORT = 2525
SMTP_USERNAME = <secret>
SMTP_PASSWORD = <secret>
SMTP_FROM_EMAIL = noreply@yourdomain.com
JWT_SECRET_KEY = <secret>
FRONTEND_URL = https://your-frontend-url.azurestaticapps.net
BACKEND_URL = https://vendor-onboarding-api.azurewebsites.net
ENVIRONMENT = production
LOG_LEVEL = INFO
```

#### Frontend Variables:

```
AZURE_STATIC_WEB_APP_NAME = vendor-onboarding-frontend
AZURE_RESOURCE_GROUP = vendor-onboarding-rg
NEXT_PUBLIC_API_BASE_URL = https://vendor-onboarding-api.azurewebsites.net
```

### 6.2 Alternative: Use Variable Groups

For better organization:

1. Go to **Pipelines → Library**
2. Click **+ Variable group**
3. Name: `vendor-onboarding-prod`
4. Add all variables
5. In your pipeline YAML, reference it:
   ```yaml
   variables:
     - group: vendor-onboarding-prod
   ```

---

## 🚢 Step 7: Configure Deployment Environments

### 7.1 Create Environments

1. Go to **Pipelines → Environments**
2. Click **Create environment**
3. Name: `production`
4. Description: "Production environment for vendor onboarding"
5. Click **Create**

### 7.2 Add Approval Gates (Optional)

1. Click on the `production` environment
2. Click **...** → **Approvals and checks**
3. Add **Approvals**:
   - Add approvers
   - Set timeout
4. Click **Create**

---

## 🧪 Step 8: Test Your Pipeline

### 8.1 Trigger Pipeline Manually

1. Go to **Pipelines → Pipelines**
2. Click on your pipeline
3. Click **Run pipeline**
4. Select branch: `main`
5. Click **Run**
6. Monitor the pipeline execution

### 8.2 Trigger via Code Push

```bash
# Make a small change
echo "# Test pipeline" >> README.md

# Commit and push
git add README.md
git commit -m "Test pipeline trigger"
git push origin main
```

The pipeline should automatically trigger!

---

## 🔒 Step 9: Set Up Branch Policies (Recommended)

### 9.1 Configure Branch Policies

1. Go to **Repos → Branches**
2. Find `main` branch
3. Click **...** → **Branch policies**

### 9.2 Enable Policies

Enable these policies:

- ✅ **Require a minimum number of reviewers**: 1
- ✅ **Check for linked work items**: Required
- ✅ **Build validation**: 
   - Add your pipeline
   - Policy requirement: Required
   - Display name: "Run CI Pipeline"
- ✅ **Comment requirements**: None (or configure as needed)

### 9.3 Create Development Branch

```bash
# Create and push develop branch
git checkout -b develop
git push -u origin develop
```

---

## 📊 Step 10: Monitor and Troubleshoot

### 10.1 View Pipeline Runs

1. Go to **Pipelines → Pipelines**
2. Click on your pipeline
3. View all runs and their status

### 10.2 View Logs

1. Click on a pipeline run
2. Click on any stage/job to see detailed logs
3. Use filters to find specific errors

### 10.3 Common Issues

#### Issue: Pipeline fails with "Service connection not found"
**Solution**: 
- Go to Project Settings → Service connections
- Verify `Azure-Service-Connection` exists
- Check pipeline YAML uses correct connection name

#### Issue: Deployment fails with "Web App not found"
**Solution**:
- Verify Azure Web App exists: `az webapp list --resource-group vendor-onboarding-rg`
- Check app name matches pipeline variable

#### Issue: Environment variables not set
**Solution**:
- Verify all variables are added in Pipeline Variables
- Check variable names match exactly (case-sensitive)
- Ensure secrets are marked as "Secret"

#### Issue: Build fails with dependency errors
**Solution**:
- Check `requirements.txt` and `package.json` are up to date
- Verify Python/Node.js versions in pipeline match local

---

## 🎯 Step 11: Deploy Frontend

### Option A: Azure Static Web Apps (Recommended for Next.js)

1. Create Static Web App in Azure:
```bash
az staticwebapp create \
  --name vendor-onboarding-frontend \
  --resource-group vendor-onboarding-rg \
  --location eastus2 \
  --sku Free
```

2. Get deployment token:
```bash
az staticwebapp secrets list \
  --name vendor-onboarding-frontend \
  --resource-group vendor-onboarding-rg
```

3. Add token to Azure DevOps pipeline variables as `AZURE_STATIC_WEB_APP_DEPLOYMENT_TOKEN`

4. Use `azure-pipelines-frontend.yml` pipeline

### Option B: Azure Container Apps

1. Build and push Docker image to Azure Container Registry
2. Deploy to Container Apps
3. See `azure-pipelines-frontend-container.yml` for example

---

## ✅ Verification Checklist

After deployment, verify:

- [ ] Backend API is accessible: `https://vendor-onboarding-api.azurewebsites.net/api/health`
- [ ] Frontend is accessible: `https://your-frontend-url.azurestaticapps.net`
- [ ] API documentation loads: `https://vendor-onboarding-api.azurewebsites.net/docs`
- [ ] Database connections work (check logs)
- [ ] Email sending works (test OTP)
- [ ] File uploads work (test document upload)
- [ ] Authentication works (test login)

---

## 🔄 Continuous Deployment Flow

Once set up, your workflow will be:

1. **Developer** pushes code to `develop` branch
2. **Pipeline** runs tests automatically
3. **Pull Request** created to `main` branch
4. **Pipeline** runs on PR (build validation)
5. **PR Approved** and merged to `main`
6. **Pipeline** runs full CI/CD:
   - Run tests
   - Build application
   - Deploy to production
7. **Deployment** requires approval (if configured)
8. **Application** updated in production

---

## 📚 Additional Resources

- [Azure DevOps Documentation](https://docs.microsoft.com/azure/devops/)
- [Azure Pipelines YAML Schema](https://docs.microsoft.com/azure/devops/pipelines/yaml-schema)
- [Azure Web Apps Documentation](https://docs.microsoft.com/azure/app-service/)
- [Azure Static Web Apps](https://docs.microsoft.com/azure/static-web-apps/)

---

## 🆘 Getting Help

If you encounter issues:

1. Check pipeline logs for detailed error messages
2. Verify all Azure resources are created and accessible
3. Check service connection permissions
4. Verify environment variables are set correctly
5. Review [DEPLOYMENT.md](./DEPLOYMENT.md) for Azure resource setup
6. Check [TROUBLESHOOTING.md](./TROUBLESHOOTING.md) for common issues

---

**Last Updated**: January 2025  
**Maintained By**: TechTribe Team

