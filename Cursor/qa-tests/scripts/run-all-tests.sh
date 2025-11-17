#!/bin/bash

# Comprehensive Test Execution Script
# Runs all QA test suites and generates reports

set -e

echo "=========================================="
echo "QA Automation Test Suite Execution"
echo "Intelligent Vendor Onboarding System"
echo "=========================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Create reports directory
mkdir -p qa-tests/reports

# Track test results
TOTAL_TESTS=0
PASSED_TESTS=0
FAILED_TESTS=0

# Function to run tests and capture results
run_test_suite() {
    local suite_name=$1
    local command=$2
    local output_file="qa-tests/reports/${suite_name}-results.txt"
    
    echo -e "${YELLOW}Running ${suite_name} tests...${NC}"
    
    if eval "$command" > "$output_file" 2>&1; then
        echo -e "${GREEN}✓ ${suite_name} tests passed${NC}"
        PASSED_TESTS=$((PASSED_TESTS + 1))
    else
        echo -e "${RED}✗ ${suite_name} tests failed${NC}"
        FAILED_TESTS=$((FAILED_TESTS + 1))
        echo "Check $output_file for details"
    fi
    
    TOTAL_TESTS=$((TOTAL_TESTS + 1))
    echo ""
}

# Check if backend is running
echo "Checking backend server..."
if ! curl -f http://localhost:8001/health > /dev/null 2>&1; then
    echo -e "${YELLOW}Warning: Backend server not running on port 8001${NC}"
    echo "Some tests may fail. Start backend with: cd backend && uvicorn app.main:app --reload"
    echo ""
fi

# Check if frontend is running
echo "Checking frontend server..."
if ! curl -f http://localhost:3000 > /dev/null 2>&1; then
    echo -e "${YELLOW}Warning: Frontend server not running on port 3000${NC}"
    echo "Some tests may fail. Start frontend with: cd frontend && npm run dev"
    echo ""
fi

echo "=========================================="
echo "Starting Test Execution"
echo "=========================================="
echo ""

# Backend API Tests
if [ -d "qa-tests/backend/api" ] && [ "$(ls -A qa-tests/backend/api)" ]; then
    run_test_suite "backend-api" "cd backend && pytest qa-tests/backend/api/ -v --tb=short"
fi

# Backend Agent Tests
if [ -d "qa-tests/backend/agents" ] && [ "$(ls -A qa-tests/backend/agents)" ]; then
    run_test_suite "backend-agents" "cd backend && pytest qa-tests/backend/agents/ -v --tb=short"
fi

# Backend Service Tests
if [ -d "qa-tests/backend/services" ] && [ "$(ls -A qa-tests/backend/services)" ]; then
    run_test_suite "backend-services" "cd backend && pytest qa-tests/backend/services/ -v --tb=short"
fi

# Integration Tests
if [ -d "qa-tests/integration" ] && [ "$(ls -A qa-tests/integration)" ]; then
    run_test_suite "integration" "cd backend && pytest qa-tests/integration/ -v --tb=short"
fi

# Security Tests
if [ -d "qa-tests/security" ] && [ "$(ls -A qa-tests/security)" ]; then
    run_test_suite "security" "cd backend && pytest qa-tests/security/ -v --tb=short"
fi

# AI/LLM Tests
if [ -d "qa-tests/ai" ] && [ "$(ls -A qa-tests/ai)" ]; then
    run_test_suite "ai" "cd backend && pytest qa-tests/ai/ -v --tb=short"
fi

# Frontend UI Tests
if [ -d "qa-tests/frontend" ] && [ "$(ls -A qa-tests/frontend)" ]; then
    echo -e "${YELLOW}Running frontend tests...${NC}"
    if cd frontend && npx playwright test ../qa-tests/frontend/ --reporter=html,json > ../qa-tests/reports/frontend-results.txt 2>&1; then
        echo -e "${GREEN}✓ Frontend tests passed${NC}"
        PASSED_TESTS=$((PASSED_TESTS + 1))
    else
        echo -e "${RED}✗ Frontend tests failed${NC}"
        FAILED_TESTS=$((FAILED_TESTS + 1))
        echo "Check qa-tests/reports/frontend-results.txt for details"
    fi
    cd ..
    TOTAL_TESTS=$((TOTAL_TESTS + 1))
    echo ""
fi

# Generate Summary Report
echo "=========================================="
echo "Test Execution Summary"
echo "=========================================="
echo "Total Test Suites: $TOTAL_TESTS"
echo -e "${GREEN}Passed: $PASSED_TESTS${NC}"
echo -e "${RED}Failed: $FAILED_TESTS${NC}"
echo ""

# Generate coverage report if pytest-cov is available
if command -v pytest &> /dev/null && python -c "import pytest_cov" 2>/dev/null; then
    echo "Generating coverage report..."
    cd backend
    pytest qa-tests/backend/ qa-tests/integration/ qa-tests/security/ qa-tests/ai/ \
        --cov=app --cov-report=html --cov-report=term \
        --cov-report=json:../qa-tests/reports/coverage.json \
        -q > ../qa-tests/reports/coverage.txt 2>&1 || true
    cd ..
    echo "Coverage report generated in qa-tests/reports/htmlcov/"
fi

# Final Status
if [ $FAILED_TESTS -eq 0 ]; then
    echo -e "${GREEN}=========================================="
    echo "All tests passed! ✓"
    echo "==========================================${NC}"
    exit 0
else
    echo -e "${RED}=========================================="
    echo "Some tests failed. Please review reports."
    echo "==========================================${NC}"
    exit 1
fi

