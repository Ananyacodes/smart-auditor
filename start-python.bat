@echo off
REM Smart Auditor - Start Python Analysis Engine Only

echo Starting Python Analysis Engine on port 5000...
cd audit-engine

REM Check if venv exists
if not exist "venv\" (
    echo ERROR: Virtual environment not found!
    echo Please run setup.bat first
    pause
    exit /b 1
)

REM Activate virtual environment and start server
call venv\Scripts\activate.bat
python app.py
