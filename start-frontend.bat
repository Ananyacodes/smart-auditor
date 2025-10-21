@echo off
REM Smart Auditor - Start React Frontend Only

echo Starting React Frontend on port 3000...
cd frontend

REM Check if node_modules exists
if not exist "node_modules\" (
    echo Installing dependencies...
    call npm install
)

call npm start
