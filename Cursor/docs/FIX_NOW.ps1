# Quick Fix Script for Configuration Issues
# Run this from project root directory

Write-Host "=================================="
Write-Host "Quick Fix: Configuration Setup"
Write-Host "=================================="

$projectRoot = Get-Location

# Fix 1: Backend .env
Write-Host "`n[1/3] Fixing backend .env file..."
if (Test-Path "env.md") {
    Copy-Item "env.md" "backend\.env" -Force
    Write-Host "✓ Copied env.md to backend/.env"
} else {
    Write-Host "✗ env.md not found in project root!"
    Write-Host "  Please ensure env.md exists"
    exit 1
}

# Fix 2: Frontend .env.local
Write-Host "`n[2/3] Fixing frontend .env.local file..."
$frontendEnv = @"
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
NEXT_PUBLIC_ENVIRONMENT=development
"@
$frontendEnv | Out-File -FilePath "frontend\.env.local" -Encoding UTF8 -Force
Write-Host "✓ Created frontend/.env.local"

# Fix 3: Verify configuration
Write-Host "`n[3/3] Verifying configuration..."

$backendEnvExists = Test-Path "backend\.env"
$frontendEnvExists = Test-Path "frontend\.env.local"

if ($backendEnvExists) {
    Write-Host "✓ backend/.env exists"
} else {
    Write-Host "✗ backend/.env missing!"
}

if ($frontendEnvExists) {
    Write-Host "✓ frontend/.env.local exists"
} else {
    Write-Host "✗ frontend/.env.local missing!"
}

if ($backendEnvExists -and $frontendEnvExists) {
    Write-Host "`n=================================="
    Write-Host "✅ Configuration Fixed!"
    Write-Host "==================================`n"
    
    Write-Host "Now run these commands in separate terminals:`n"
    Write-Host "Terminal 1 (Backend):"
    Write-Host "  cd backend"
    Write-Host "  .venv\Scripts\activate"
    Write-Host "  uvicorn app.main:app --reload`n"
    
    Write-Host "Terminal 2 (Frontend):"
    Write-Host "  cd frontend"
    Write-Host "  npm run dev`n"
    
    Write-Host "Then visit:"
    Write-Host "  Backend:  http://localhost:8000/docs"
    Write-Host "  Frontend: http://localhost:3000`n"
} else {
    Write-Host "`n=================================="
    Write-Host "⚠ Configuration Issues Found"
    Write-Host "==================================`n"
    Write-Host "Please check the errors above and fix manually."
}

