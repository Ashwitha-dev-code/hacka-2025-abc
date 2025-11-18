# Comprehensive Test Execution Script (PowerShell)
# Runs all QA test suites and generates reports

$ErrorActionPreference = "Stop"

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "QA Automation Test Suite Execution" -ForegroundColor Cyan
Write-Host "Intelligent Vendor Onboarding System" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Create reports directory
New-Item -ItemType Directory -Force -Path "qa-tests\reports" | Out-Null

# Track test results
$script:TotalTests = 0
$script:PassedTests = 0
$script:FailedTests = 0

# Function to run tests and capture results
function Run-TestSuite {
    param(
        [string]$SuiteName,
        [string]$Command,
        [string]$WorkingDirectory = "."
    )
    
    Write-Host "Running $SuiteName tests..." -ForegroundColor Yellow
    $outputFile = "qa-tests\reports\$SuiteName-results.txt"
    
    Push-Location $WorkingDirectory
    try {
        Invoke-Expression $Command *> $outputFile
        if ($LASTEXITCODE -eq 0 -or $?) {
            Write-Host "✓ $SuiteName tests passed" -ForegroundColor Green
            $script:PassedTests++
        } else {
            Write-Host "✗ $SuiteName tests failed" -ForegroundColor Red
            Write-Host "Check $outputFile for details" -ForegroundColor Yellow
            $script:FailedTests++
        }
    } catch {
        Write-Host "✗ $SuiteName tests failed" -ForegroundColor Red
        Write-Host "Error: $_" -ForegroundColor Red
        $script:FailedTests++
    } finally {
        Pop-Location
    }
    
    $script:TotalTests++
    Write-Host ""
}

# Check if backend is running
Write-Host "Checking backend server..."
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8001/health" -TimeoutSec 2 -UseBasicParsing -ErrorAction Stop
    Write-Host "Backend server is running" -ForegroundColor Green
} catch {
    Write-Host "Warning: Backend server not running on port 8001" -ForegroundColor Yellow
    Write-Host "Some tests may fail. Start backend with: cd backend; uvicorn app.main:app --reload" -ForegroundColor Yellow
}
Write-Host ""

# Check if frontend is running
Write-Host "Checking frontend server..."
try {
    $response = Invoke-WebRequest -Uri "http://localhost:3000" -TimeoutSec 2 -UseBasicParsing -ErrorAction Stop
    Write-Host "Frontend server is running" -ForegroundColor Green
} catch {
    Write-Host "Warning: Frontend server not running on port 3000" -ForegroundColor Yellow
    Write-Host "Some tests may fail. Start frontend with: cd frontend; npm run dev" -ForegroundColor Yellow
}
Write-Host ""

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "Starting Test Execution" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Backend API Tests
if (Test-Path "qa-tests\backend\api" -PathType Container) {
    $files = Get-ChildItem "qa-tests\backend\api\*.py" -ErrorAction SilentlyContinue
    if ($files) {
        Run-TestSuite -SuiteName "backend-api" -Command "pytest qa-tests\backend\api\ -v --tb=short" -WorkingDirectory "backend"
    }
}

# Backend Agent Tests
if (Test-Path "qa-tests\backend\agents" -PathType Container) {
    $files = Get-ChildItem "qa-tests\backend\agents\*.py" -ErrorAction SilentlyContinue
    if ($files) {
        Run-TestSuite -SuiteName "backend-agents" -Command "pytest qa-tests\backend\agents\ -v --tb=short" -WorkingDirectory "backend"
    }
}

# Backend Service Tests
if (Test-Path "qa-tests\backend\services" -PathType Container) {
    $files = Get-ChildItem "qa-tests\backend\services\*.py" -ErrorAction SilentlyContinue
    if ($files) {
        Run-TestSuite -SuiteName "backend-services" -Command "pytest qa-tests\backend\services\ -v --tb=short" -WorkingDirectory "backend"
    }
}

# Integration Tests
if (Test-Path "qa-tests\integration" -PathType Container) {
    $files = Get-ChildItem "qa-tests\integration\*.py" -ErrorAction SilentlyContinue
    if ($files) {
        Run-TestSuite -SuiteName "integration" -Command "pytest qa-tests\integration\ -v --tb=short" -WorkingDirectory "backend"
    }
}

# Security Tests
if (Test-Path "qa-tests\security" -PathType Container) {
    $files = Get-ChildItem "qa-tests\security\*.py" -ErrorAction SilentlyContinue
    if ($files) {
        Run-TestSuite -SuiteName "security" -Command "pytest qa-tests\security\ -v --tb=short" -WorkingDirectory "backend"
    }
}

# AI/LLM Tests
if (Test-Path "qa-tests\ai" -PathType Container) {
    $files = Get-ChildItem "qa-tests\ai\*.py" -ErrorAction SilentlyContinue
    if ($files) {
        Run-TestSuite -SuiteName "ai" -Command "pytest qa-tests\ai\ -v --tb=short" -WorkingDirectory "backend"
    }
}

# Frontend UI Tests
if (Test-Path "qa-tests\frontend" -PathType Container) {
    Write-Host "Running frontend tests..." -ForegroundColor Yellow
    Push-Location "frontend"
    try {
        npx playwright test ..\qa-tests\frontend\ --reporter=html,json *> ..\qa-tests\reports\frontend-results.txt
        if ($LASTEXITCODE -eq 0) {
            Write-Host "✓ Frontend tests passed" -ForegroundColor Green
            $script:PassedTests++
        } else {
            Write-Host "✗ Frontend tests failed" -ForegroundColor Red
            Write-Host "Check qa-tests\reports\frontend-results.txt for details" -ForegroundColor Yellow
            $script:FailedTests++
        }
    } catch {
        Write-Host "✗ Frontend tests failed" -ForegroundColor Red
        Write-Host "Error: $_" -ForegroundColor Red
        $script:FailedTests++
    } finally {
        Pop-Location
    }
    $script:TotalTests++
    Write-Host ""
}

# Generate Summary Report
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "Test Execution Summary" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "Total Test Suites: $script:TotalTests"
Write-Host "Passed: $script:PassedTests" -ForegroundColor Green
Write-Host "Failed: $script:FailedTests" -ForegroundColor Red
Write-Host ""

# Generate coverage report if pytest-cov is available
if (Get-Command pytest -ErrorAction SilentlyContinue) {
    try {
        python -c "import pytest_cov" 2>$null
        if ($?) {
            Write-Host "Generating coverage report..."
            Push-Location "backend"
            pytest qa-tests\backend\ qa-tests\integration\ qa-tests\security\ qa-tests\ai\ `
                --cov=app --cov-report=html --cov-report=term `
                --cov-report=json:..\qa-tests\reports\coverage.json `
                -q *> ..\qa-tests\reports\coverage.txt
            Pop-Location
            Write-Host "Coverage report generated in qa-tests\reports\htmlcov\" -ForegroundColor Green
        }
    } catch {
        Write-Host "Coverage reporting skipped (pytest-cov not available)" -ForegroundColor Yellow
    }
}

# Final Status
if ($script:FailedTests -eq 0) {
    Write-Host '==========================================' -ForegroundColor Green
    Write-Host 'All tests passed! ✓' -ForegroundColor Green
    Write-Host '==========================================' -ForegroundColor Green
    exit 0
} else {
    Write-Host '==========================================' -ForegroundColor Red
    Write-Host 'Some tests failed. Please review reports.' -ForegroundColor Red
    Write-Host '==========================================' -ForegroundColor Red
    exit 1
}

