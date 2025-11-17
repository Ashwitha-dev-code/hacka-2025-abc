# PowerShell script to help find the correct repository URL

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Find Correct Azure DevOps Repository URL" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Follow these steps to find your repository:" -ForegroundColor Yellow
Write-Host ""

Write-Host "1. Open your browser and go to:" -ForegroundColor Cyan
Write-Host "   https://dev.azure.com/evoketechnologies/TechTribe/_git" -ForegroundColor White
Write-Host ""

Write-Host "2. You'll see a list of repositories. Look for your repository." -ForegroundColor Yellow
Write-Host ""

Write-Host "3. Click on the repository name" -ForegroundColor Yellow
Write-Host ""

Write-Host "4. Click the 'Clone' button (top right)" -ForegroundColor Yellow
Write-Host ""

Write-Host "5. Copy the HTTPS URL (it will look like):" -ForegroundColor Yellow
Write-Host "   https://dev.azure.com/evoketechnologies/TechTribe/_git/[REPO_NAME]" -ForegroundColor White
Write-Host ""

Write-Host "6. Once you have the correct URL, run:" -ForegroundColor Yellow
Write-Host '   git remote set-url origin [PASTE_URL_HERE]' -ForegroundColor White
Write-Host ""

Write-Host "7. Then verify:" -ForegroundColor Yellow
Write-Host "   git remote -v" -ForegroundColor White
Write-Host ""

Write-Host "8. Test access:" -ForegroundColor Yellow
Write-Host "   git ls-remote origin" -ForegroundColor White
Write-Host ""

Write-Host "9. If that works, push:" -ForegroundColor Yellow
Write-Host "   git push -u origin updated-dev" -ForegroundColor White
Write-Host ""

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Common Repository Name Patterns" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "The repository might be named:" -ForegroundColor Yellow
Write-Host "  - vendor-onboarding" -ForegroundColor White
Write-Host "  - hack-2025" -ForegroundColor White
Write-Host "  - vendor-onboarding-system" -ForegroundColor White
Write-Host "  - techtribe-vendor-onboarding" -ForegroundColor White
Write-Host "  - Or something else entirely" -ForegroundColor White
Write-Host ""

Write-Host "Check the actual repository list in Azure DevOps!" -ForegroundColor Yellow
Write-Host ""

