@echo off
REM Setup Script for Local Development (Windows)
REM Intelligent Vendor Onboarding System

echo ==================================
echo Local Development Setup (Windows)
echo Intelligent Vendor Onboarding
echo ==================================

REM Check Python version
echo.
echo Checking Python version...
python --version

REM Create virtual environment
echo.
echo Creating virtual environment...
if not exist "venv" (
    python -m venv venv
    echo Virtual environment created
) else (
    echo Virtual environment already exists
)

REM Activate virtual environment
echo.
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo.
echo Upgrading pip...
python -m pip install --upgrade pip --quiet

REM Install dependencies
echo.
echo Installing Python dependencies...
pip install -r requirements.txt --quiet

echo Dependencies installed

REM Verify .env file
echo.
echo Checking environment configuration...
if not exist ".env" (
    echo .env file not found!
    echo Copying from .env.example...
    copy .env.example .env
    echo Please edit .env with your Azure credentials
    pause
    exit /b 1
)

echo .env file found

REM Test Azure connections
echo.
echo Testing Azure service connections...
python scripts\test_azure_connections.py

echo.
echo ==================================
echo Setup Complete!
echo ==================================
echo.
echo To start the backend:
echo   venv\Scripts\activate.bat
echo   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
echo.
echo Backend will be available at: http://localhost:8000
echo API Documentation: http://localhost:8000/docs
echo.
pause

