@echo off
REM Smart Auditor - Setup Script
REM This script sets up the Python virtual environment and installs dependencies

echo ========================================
echo Smart Auditor - Setup Script
echo ========================================
echo.

echo Step 1: Setting up Python virtual environment...
cd audit-engine

REM Check if venv exists
if exist "venv\" (
    echo Virtual environment already exists.
) else (
    echo Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo ERROR: Failed to create virtual environment
        echo Please ensure Python 3.11+ is installed
        pause
        exit /b 1
    )
    echo Virtual environment created successfully!
)

echo.
echo Step 2: Installing Python dependencies...
call venv\Scripts\activate.bat
pip install quart>=0.19.0 redis>=5.0.0 requests>=2.31.0
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo Step 3: Installing Node.js dependencies for frontend...
cd ..\frontend
call npm install
if errorlevel 1 (
    echo WARNING: Frontend dependencies installation failed
    echo You may need to run 'npm install' manually in the frontend folder
)

cd ..

echo.
echo ========================================
echo Setup completed successfully!
echo ========================================
echo.
echo To start the application, run: start-all.bat
echo.
pause
