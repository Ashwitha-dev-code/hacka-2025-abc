# Complete Fix Script
# Fixes: Backend .env, Frontend .env.local, Frontend dependencies

Write-Host "=================================="
Write-Host "Complete System Fix"
Write-Host "=================================="

# Fix 1: Backend .env
Write-Host "`n[1/3] Creating backend/.env from env.md..."
if (Test-Path "env.md") {
    Copy-Item "env.md" "backend\.env" -Force
    Write-Host "✓ backend/.env created"
} else {
    Write-Host "✗ env.md not found!"
}

# Fix 2: Frontend .env.local
Write-Host "`n[2/3] Creating frontend/.env.local..."
@"
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
NEXT_PUBLIC_ENVIRONMENT=development
"@ | Out-File -FilePath "frontend\.env.local" -Encoding UTF8 -Force
Write-Host "✓ frontend/.env.local created"

# Fix 3: Install frontend dependencies
Write-Host "`n[3/3] Installing frontend dependencies..."
Set-Location frontend
npm install tailwindcss-animate --save-dev --silent
Write-Host "✓ tailwindcss-animate installed"
Set-Location ..

Write-Host "`n=================================="
Write-Host "✅ All Fixes Applied!"
Write-Host "==================================`n"

Write-Host "Now run in separate terminals:`n"
Write-Host "Terminal 1 (Backend):"
Write-Host "  cd backend"
Write-Host "  .venv\Scripts\activate"
Write-Host "  uvicorn app.main:app --reload`n"

Write-Host "Terminal 2 (Frontend):"
Write-Host "  cd frontend"
Write-Host "  npm run dev`n"

Write-Host "Then visit:"
Write-Host "  http://localhost:8000/docs  (API)"
Write-Host "  http://localhost:3000       (Frontend)`n"

