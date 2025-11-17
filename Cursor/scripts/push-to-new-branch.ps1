# PowerShell script to push code to a new branch in Azure DevOps
# Branch: updated-dev

$ErrorActionPreference = "Stop"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Push to New Branch - updated-dev" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Repository URL
$repoUrl = "https://dev.azure.com/evoketechnologies/TechTribe/_git/TechTribe"
$branchName = "updated-dev"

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

# Step 1: Check Git status
Write-Host "Step 1: Checking Git status..." -ForegroundColor Yellow
$status = git status --porcelain
if ($status) {
    Write-Host "Found uncommitted changes:" -ForegroundColor Green
    git status --short
    Write-Host ""
} else {
    Write-Host "No uncommitted changes found." -ForegroundColor Green
}
Write-Host ""

# Step 2: Ensure remote is set
$remoteExists = git remote get-url origin -ErrorAction SilentlyContinue
if (-not $remoteExists) {
    Write-Host "Step 2: Adding remote 'origin'..." -ForegroundColor Yellow
    git remote add origin $repoUrl
    Write-Host "Remote added: $repoUrl" -ForegroundColor Green
} else {
    Write-Host "Step 2: Remote already configured: $remoteExists" -ForegroundColor Green
}
Write-Host ""

# Step 3: Add all changes
Write-Host "Step 3: Adding all changes..." -ForegroundColor Yellow
git add .
Write-Host "All changes added." -ForegroundColor Green
Write-Host ""

# Step 4: Create commit
Write-Host "Step 4: Creating commit..." -ForegroundColor Yellow
$commitMessage = Read-Host "Enter commit message (or press Enter for default)"
if ([string]::IsNullOrWhiteSpace($commitMessage)) {
    $commitMessage = "Updated codebase with latest changes"
}
git commit -m $commitMessage
Write-Host "Commit created: $commitMessage" -ForegroundColor Green
Write-Host ""

# Step 5: Check if branch exists locally
$branchExists = git branch --list $branchName
if ($branchExists) {
    Write-Host "Step 5: Branch '$branchName' already exists locally. Switching to it..." -ForegroundColor Yellow
    git checkout $branchName
} else {
    Write-Host "Step 5: Creating new branch '$branchName'..." -ForegroundColor Yellow
    git checkout -b $branchName
}
Write-Host "Now on branch: $branchName" -ForegroundColor Green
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
    Write-Host "Pushing branch '$branchName' to origin..." -ForegroundColor Yellow
    
    # Push and set upstream
    git push -u origin $branchName
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host ""
        Write-Host "========================================" -ForegroundColor Cyan
        Write-Host "SUCCESS! Code pushed to branch '$branchName'" -ForegroundColor Green
        Write-Host "========================================" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "Branch URL:" -ForegroundColor Yellow
        Write-Host "https://dev.azure.com/evoketechnologies/TechTribe/_git/TechTribe?version=GB$branchName" -ForegroundColor White
        Write-Host ""
        Write-Host "Next steps:" -ForegroundColor Yellow
        Write-Host "1. View branch: https://dev.azure.com/evoketechnologies/TechTribe/_git/TechTribe" -ForegroundColor White
        Write-Host "2. Create Pull Request to merge into master (if needed)" -ForegroundColor White
        Write-Host "3. Set up pipeline for this branch (optional)" -ForegroundColor White
        Write-Host ""
    } else {
        Write-Host ""
        Write-Host "Push failed. Common issues:" -ForegroundColor Red
        Write-Host "- Invalid credentials (check your PAT)" -ForegroundColor Yellow
        Write-Host "- Network connectivity issues" -ForegroundColor Yellow
        Write-Host "- Branch already exists remotely (use: git push -u origin $branchName --force)" -ForegroundColor Yellow
        Write-Host ""
        Write-Host "Try again or check the error message above." -ForegroundColor Yellow
    }
} else {
    Write-Host "Push cancelled. Run this script again when ready." -ForegroundColor Yellow
}

Write-Host ""

