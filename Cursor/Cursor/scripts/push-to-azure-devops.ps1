# PowerShell script to push code to Azure DevOps
# Repository: https://dev.azure.com/evoketechnologies/TechTribe/_git/TechTribe
# Branch: master

$ErrorActionPreference = "Stop"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Push to Azure DevOps - TechTribe" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Repository URL
$repoUrl = "https://dev.azure.com/evoketechnologies/TechTribe/_git/TechTribe"
$branchName = "master"

# Check if git is installed
if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Write-Host "ERROR: Git is not installed. Please install Git first." -ForegroundColor Red
    exit 1
}

# Navigate to project root (Cursor directory)
$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $projectRoot

Write-Host "Current directory: $projectRoot" -ForegroundColor Yellow
Write-Host ""

# Step 1: Initialize Git (if not already initialized)
if (-not (Test-Path .git)) {
    Write-Host "Step 1: Initializing Git repository..." -ForegroundColor Yellow
    git init
    Write-Host "Git repository initialized." -ForegroundColor Green
} else {
    Write-Host "Step 1: Git repository already initialized." -ForegroundColor Green
}
Write-Host ""

# Step 2: Check if remote exists
$remoteExists = git remote get-url origin -ErrorAction SilentlyContinue
if ($remoteExists) {
    Write-Host "Step 2: Remote 'origin' already exists: $remoteExists" -ForegroundColor Yellow
    $update = Read-Host "Do you want to update it to the new URL? (y/n)"
    if ($update -eq "y" -or $update -eq "Y") {
        git remote set-url origin $repoUrl
        Write-Host "Remote updated to: $repoUrl" -ForegroundColor Green
    }
} else {
    Write-Host "Step 2: Adding remote 'origin'..." -ForegroundColor Yellow
    git remote add origin $repoUrl
    Write-Host "Remote added: $repoUrl" -ForegroundColor Green
}
Write-Host ""

# Step 3: Add all files
Write-Host "Step 3: Adding all files to Git..." -ForegroundColor Yellow
git add .
Write-Host "Files added." -ForegroundColor Green
Write-Host ""

# Step 4: Check if there are changes to commit
$status = git status --porcelain
if ($status) {
    Write-Host "Step 4: Creating commit..." -ForegroundColor Yellow
    $commitMessage = Read-Host "Enter commit message (or press Enter for default)"
    if ([string]::IsNullOrWhiteSpace($commitMessage)) {
        $commitMessage = "Initial commit: Vendor Onboarding System"
    }
    git commit -m $commitMessage
    Write-Host "Commit created: $commitMessage" -ForegroundColor Green
} else {
    Write-Host "Step 4: No changes to commit." -ForegroundColor Green
}
Write-Host ""

# Step 5: Check current branch and switch to master if needed
$currentBranch = git branch --show-current 2>$null
if (-not $currentBranch) {
    Write-Host "Step 5: Creating master branch..." -ForegroundColor Yellow
    git branch -M master
    Write-Host "Master branch created." -ForegroundColor Green
} elseif ($currentBranch -ne "master") {
    Write-Host "Step 5: Current branch is '$currentBranch'. Switching to master..." -ForegroundColor Yellow
    git checkout -b master 2>$null
    git branch -M master
    Write-Host "Switched to master branch." -ForegroundColor Green
} else {
    Write-Host "Step 5: Already on master branch." -ForegroundColor Green
}
Write-Host ""

# Step 6: Push to Azure DevOps
Write-Host "Step 6: Pushing to Azure DevOps..." -ForegroundColor Yellow
Write-Host ""
Write-Host "IMPORTANT: You will be prompted for credentials." -ForegroundColor Cyan
Write-Host "Use your Personal Access Token (PAT) as the password." -ForegroundColor Cyan
Write-Host ""
Write-Host "If you don't have a PAT, create one at:" -ForegroundColor Yellow
Write-Host "https://dev.azure.com/evoketechnologies/_usersSettings/tokens" -ForegroundColor White
Write-Host ""
Write-Host "PAT Scopes needed: Code (Read & Write)" -ForegroundColor Yellow
Write-Host ""

$push = Read-Host "Ready to push? (y/n)"
if ($push -eq "y" -or $push -eq "Y") {
    Write-Host ""
    Write-Host "Pushing to origin/master..." -ForegroundColor Yellow
    git push -u origin master
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host ""
        Write-Host "========================================" -ForegroundColor Cyan
        Write-Host "SUCCESS! Code pushed to Azure DevOps" -ForegroundColor Green
        Write-Host "========================================" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "Next steps:" -ForegroundColor Yellow
        Write-Host "1. Go to: https://dev.azure.com/evoketechnologies/TechTribe/_build" -ForegroundColor White
        Write-Host "2. Create a new pipeline" -ForegroundColor White
        Write-Host "3. Select 'Existing Azure Pipelines YAML file'" -ForegroundColor White
        Write-Host "4. Choose: azure-pipelines-backend.yml" -ForegroundColor White
        Write-Host ""
        Write-Host "See: docs/AZURE_DEVOPS_DEPLOYMENT.md for detailed setup" -ForegroundColor Cyan
    } else {
        Write-Host ""
        Write-Host "Push failed. Common issues:" -ForegroundColor Red
        Write-Host "- Invalid credentials (check your PAT)" -ForegroundColor Yellow
        Write-Host "- Network connectivity issues" -ForegroundColor Yellow
        Write-Host "- Branch protection rules" -ForegroundColor Yellow
        Write-Host ""
        Write-Host "Try again or check the error message above." -ForegroundColor Yellow
    }
} else {
    Write-Host "Push cancelled. Run this script again when ready." -ForegroundColor Yellow
}

Write-Host ""

