# PowerShell script to set up Azure DevOps deployment
# Run this script from the project root directory

param(
    [Parameter(Mandatory=$true)]
    [string]$OrganizationName,
    
    [Parameter(Mandatory=$true)]
    [string]$ProjectName,
    
    [Parameter(Mandatory=$false)]
    [string]$RepositoryUrl = ""
)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Azure DevOps Setup Script" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if git is installed
if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Write-Host "ERROR: Git is not installed. Please install Git first." -ForegroundColor Red
    exit 1
}

# Check if Azure CLI is installed
if (-not (Get-Command az -ErrorAction SilentlyContinue)) {
    Write-Host "WARNING: Azure CLI is not installed. Some features may not work." -ForegroundColor Yellow
    Write-Host "Install from: https://aka.ms/installazurecliwindows" -ForegroundColor Yellow
}

# Check if we're in a git repository
if (-not (Test-Path .git)) {
    Write-Host "Initializing Git repository..." -ForegroundColor Yellow
    git init
    Write-Host "Git repository initialized." -ForegroundColor Green
}

# Check if .gitignore exists
if (-not (Test-Path .gitignore)) {
    Write-Host "WARNING: .gitignore file not found. Creating one..." -ForegroundColor Yellow
    Copy-Item "Cursor\.gitignore" -Destination ".gitignore" -ErrorAction SilentlyContinue
}

# Add all files
Write-Host "Adding files to Git..." -ForegroundColor Yellow
git add .

# Check if there are changes to commit
$status = git status --porcelain
if ($status) {
    Write-Host "Creating initial commit..." -ForegroundColor Yellow
    git commit -m "Initial commit: Vendor Onboarding System"
    Write-Host "Initial commit created." -ForegroundColor Green
} else {
    Write-Host "No changes to commit." -ForegroundColor Green
}

# Set up remote repository
if ([string]::IsNullOrEmpty($RepositoryUrl)) {
    $RepositoryUrl = "https://dev.azure.com/$OrganizationName/$ProjectName/_git/$ProjectName"
}

Write-Host ""
Write-Host "Repository URL: $RepositoryUrl" -ForegroundColor Cyan
Write-Host ""

# Check if remote already exists
$remoteExists = git remote get-url origin -ErrorAction SilentlyContinue
if ($remoteExists) {
    Write-Host "Remote 'origin' already exists: $remoteExists" -ForegroundColor Yellow
    $update = Read-Host "Do you want to update it? (y/n)"
    if ($update -eq "y" -or $update -eq "Y") {
        git remote set-url origin $RepositoryUrl
        Write-Host "Remote updated." -ForegroundColor Green
    }
} else {
    git remote add origin $RepositoryUrl
    Write-Host "Remote 'origin' added." -ForegroundColor Green
}

# Create main branch if it doesn't exist
$currentBranch = git branch --show-current
if (-not $currentBranch) {
    Write-Host "Creating main branch..." -ForegroundColor Yellow
    git branch -M main
    Write-Host "Main branch created." -ForegroundColor Green
}

# Display next steps
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Next Steps:" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "1. Create Personal Access Token (PAT):" -ForegroundColor Yellow
Write-Host "   - Go to: https://dev.azure.com/$OrganizationName/_usersSettings/tokens" -ForegroundColor White
Write-Host "   - Click 'New Token'" -ForegroundColor White
Write-Host "   - Name: Azure DevOps Deployment" -ForegroundColor White
Write-Host "   - Scopes: Code (Read & Write)" -ForegroundColor White
Write-Host "   - Click 'Create' and COPY THE TOKEN" -ForegroundColor White
Write-Host ""
Write-Host "2. Push code to Azure DevOps:" -ForegroundColor Yellow
Write-Host "   git push -u origin main" -ForegroundColor White
Write-Host "   (Use your PAT as password when prompted)" -ForegroundColor White
Write-Host ""
Write-Host "3. Set up Service Connection:" -ForegroundColor Yellow
Write-Host "   - Go to: https://dev.azure.com/$OrganizationName/$ProjectName/_settings/adminservices" -ForegroundColor White
Write-Host "   - Click 'New service connection'" -ForegroundColor White
Write-Host "   - Select 'Azure Resource Manager'" -ForegroundColor White
Write-Host "   - Name: Azure-Service-Connection" -ForegroundColor White
Write-Host ""
Write-Host "4. Create Pipelines:" -ForegroundColor Yellow
Write-Host "   - Go to: https://dev.azure.com/$OrganizationName/$ProjectName/_build" -ForegroundColor White
Write-Host "   - Click 'New pipeline'" -ForegroundColor White
Write-Host "   - Select 'Azure Repos Git'" -ForegroundColor White
Write-Host "   - Choose your repository" -ForegroundColor White
Write-Host "   - Select 'Existing Azure Pipelines YAML file'" -ForegroundColor White
Write-Host "   - Choose: azure-pipelines-backend.yml" -ForegroundColor White
Write-Host ""
Write-Host "5. Configure Pipeline Variables:" -ForegroundColor Yellow
Write-Host "   - See: Cursor\docs\AZURE_DEVOPS_DEPLOYMENT.md" -ForegroundColor White
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Setup Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan

