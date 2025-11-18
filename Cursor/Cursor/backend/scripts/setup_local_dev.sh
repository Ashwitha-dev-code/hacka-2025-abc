#!/bin/bash

# Setup Script for Local Development
# Intelligent Vendor Onboarding System

set -e  # Exit on error

echo "=================================="
echo "Local Development Setup"
echo "Intelligent Vendor Onboarding"
echo "=================================="

# Check Python version
echo ""
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Found Python $python_version"

if ! python3 -c 'import sys; exit(0 if sys.version_info >= (3, 11) else 1)'; then
    echo "❌ Python 3.11+ required!"
    exit 1
fi

echo "✅ Python version OK"

# Create virtual environment
echo ""
echo "Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "ℹ️  Virtual environment already exists"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate || . venv/Scripts/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
python -m pip install --upgrade pip --quiet

# Install dependencies
echo ""
echo "Installing Python dependencies..."
pip install -r requirements.txt --quiet

echo "✅ Dependencies installed"

# Verify .env file
echo ""
echo "Checking environment configuration..."
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found!"
    echo "Copying from .env.example..."
    cp .env.example .env
    echo "⚠️  Please edit .env with your Azure credentials"
    exit 1
fi

echo "✅ .env file found"

# Test Azure connections
echo ""
echo "Testing Azure service connections..."
python scripts/test_azure_connections.py

if [ $? -eq 0 ]; then
    echo ""
    echo "=================================="
    echo "✅ Setup Complete!"
    echo "=================================="
    echo ""
    echo "To start the backend:"
    echo "  source venv/bin/activate  # or . venv/Scripts/activate on Windows"
    echo "  uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
    echo ""
    echo "Backend will be available at: http://localhost:8000"
    echo "API Documentation: http://localhost:8000/docs"
    echo ""
else
    echo ""
    echo "=================================="
    echo "⚠️  Setup Complete with Warnings"
    echo "=================================="
    echo ""
    echo "Some Azure services couldn't be reached."
    echo "Please verify your .env configuration."
    echo ""
    echo "You can still start the backend:"
    echo "  uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
    echo ""
fi

