# Azure DevOps Setup Scripts

This directory contains scripts to help set up Azure DevOps deployment for the Vendor Onboarding System.

## Scripts

### 1. `setup-azure-devops.ps1` / `setup-azure-devops.sh`

Initializes Git repository and connects it to Azure DevOps.

**Usage (PowerShell):**
```powershell
.\scripts\setup-azure-devops.ps1 -OrganizationName "myorg" -ProjectName "vendor-onboarding"
```

**Usage (Bash):**
```bash
chmod +x scripts/setup-azure-devops.sh
./scripts/setup-azure-devops.sh myorg vendor-onboarding
```

**What it does:**
- Initializes Git repository (if not already initialized)
- Adds all files to Git
- Creates initial commit
- Sets up remote connection to Azure DevOps
- Provides next steps for completing setup

### 2. `create-azure-resources.ps1` / `create-azure-resources.sh`

Creates all required Azure resources for the application.

**Prerequisites:**
- Azure CLI installed and configured
- Logged in to Azure (`az login`)

**Usage (PowerShell):**
```powershell
.\scripts\create-azure-resources.ps1 -ResourceGroupName "vendor-onboarding-rg" -Location "eastus"
```

**Usage (Bash):**
```bash
chmod +x scripts/create-azure-resources.sh
./scripts/create-azure-resources.sh vendor-onboarding-rg eastus
```

**What it creates:**
- Resource Group
- Azure Cosmos DB (MongoDB API)
- Azure Storage Account with containers
- Azure OpenAI resource
- Azure Document Intelligence resource
- Azure App Service Plan
- Azure Web App (for backend)
- Azure Static Web App (for frontend)

**Output:**
The script will output all connection strings and keys needed for pipeline variables.

## Quick Start

### Windows (PowerShell)

```powershell
# 1. Login to Azure
az login

# 2. Create Azure resources
.\scripts\create-azure-resources.ps1 -ResourceGroupName "vendor-onboarding-rg" -Location "eastus"

# 3. Set up Azure DevOps connection
.\scripts\setup-azure-devops.ps1 -OrganizationName "your-org" -ProjectName "vendor-onboarding"

# 4. Push code (after creating PAT)
git push -u origin main
```

### Linux/Mac (Bash)

```bash
# 1. Login to Azure
az login

# 2. Make scripts executable
chmod +x scripts/*.sh

# 3. Create Azure resources
./scripts/create-azure-resources.sh vendor-onboarding-rg eastus

# 4. Set up Azure DevOps connection
./scripts/setup-azure-devops.sh your-org vendor-onboarding

# 5. Push code (after creating PAT)
git push -u origin main
```

## Next Steps

After running these scripts:

1. **Create Personal Access Token** in Azure DevOps
2. **Push code** to Azure DevOps repository
3. **Create Service Connection** in Azure DevOps
4. **Set up Pipelines** using the YAML files
5. **Configure Pipeline Variables** with the values from the resource creation script

See `Cursor/docs/AZURE_DEVOPS_DEPLOYMENT.md` for detailed instructions.

