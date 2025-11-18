# PowerShell script to troubleshoot and fix Azure DevOps push issues

$ErrorActionPreference = "Stop"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Azure DevOps Push Troubleshooting" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check current remote
Write-Host "Current remote configuration:" -ForegroundColor Yellow
git remote -v
Write-Host ""

# Check current branch
Write-Host "Current branch:" -ForegroundColor Yellow
git branch --show-current
Write-Host ""

# Test repository access
Write-Host "Testing repository access..." -ForegroundColor Yellow
Write-Host ""

# Option 1: Try to fetch (read-only test)
Write-Host "Option 1: Testing read access (fetch)..." -ForegroundColor Cyan
$fetchResult = git fetch origin 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Read access works!" -ForegroundColor Green
} else {
    Write-Host "✗ Read access failed:" -ForegroundColor Red
    Write-Host $fetchResult -ForegroundColor Yellow
}

Write-Host ""

# Option 2: List remote branches
Write-Host "Option 2: Listing remote branches..." -ForegroundColor Cyan
$branches = git ls-remote --heads origin 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Can see remote branches:" -ForegroundColor Green
    Write-Host $branches -ForegroundColor White
} else {
    Write-Host "✗ Cannot list remote branches:" -ForegroundColor Red
    Write-Host $branches -ForegroundColor Yellow
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Troubleshooting Steps" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "1. Verify Repository URL:" -ForegroundColor Yellow
Write-Host "   Current: https://dev.azure.com/evoketechnologies/TechTribe/_git/TechTribe" -ForegroundColor White
Write-Host "   Check if repository exists at:" -ForegroundColor White
Write-Host "   https://dev.azure.com/evoketechnologies/TechTribe/_git" -ForegroundColor Cyan
Write-Host ""

Write-Host "2. Check PAT Permissions:" -ForegroundColor Yellow
Write-Host "   - Go to: https://dev.azure.com/evoketechnologies/_usersSettings/tokens" -ForegroundColor White
Write-Host "   - Verify PAT has 'Code (Read & Write)' scope" -ForegroundColor White
Write-Host "   - Check PAT hasn't expired" -ForegroundColor White
Write-Host ""

Write-Host "3. Verify Repository Access:" -ForegroundColor Yellow
Write-Host "   - Go to: https://dev.azure.com/evoketechnologies/TechTribe/_settings/repositories" -ForegroundColor White
Write-Host "   - Verify you have 'Contribute' or 'Administrator' permissions" -ForegroundColor White
Write-Host ""

Write-Host "4. Try Alternative URL Format:" -ForegroundColor Yellow
Write-Host "   If repository name is different, try:" -ForegroundColor White
Write-Host "   git remote set-url origin https://dev.azure.com/evoketechnologies/TechTribe/_git/[ACTUAL_REPO_NAME]" -ForegroundColor Cyan
Write-Host ""

Write-Host "5. Use SSH Instead (if configured):" -ForegroundColor Yellow
Write-Host "   git remote set-url origin git@ssh.dev.azure.com:v3/evoketechnologies/TechTribe/[REPO_NAME]" -ForegroundColor Cyan
Write-Host ""

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Quick Fix Commands" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "To update remote URL (if repository name is different):" -ForegroundColor Yellow
Write-Host 'git remote set-url origin https://dev.azure.com/evoketechnologies/TechTribe/_git/[CORRECT_REPO_NAME]' -ForegroundColor White
Write-Host ""

Write-Host "To push with verbose output (see detailed error):" -ForegroundColor Yellow
Write-Host "git push -u origin updated-dev --verbose" -ForegroundColor White
Write-Host ""

Write-Host "To test authentication:" -ForegroundColor Yellow
Write-Host "git ls-remote origin" -ForegroundColor White
Write-Host ""

