@echo off
REM Smart Auditor - Start All Services
REM This script starts all three services in separate windows

echo ========================================
echo Smart Auditor - Starting All Services
echo ========================================
echo.

REM Check if setup was run
if not exist "audit-engine\venv\" (
    echo ERROR: Virtual environment not found!
    echo Please run setup.bat first
    pause
    exit /b 1
)

echo Starting services in separate windows...
echo.

REM Start Python Analysis Engine
echo [1/3] Starting Python Analysis Engine on port 5000...
start "Smart Auditor - Python Analysis Engine" cmd /k "cd audit-engine && venv\Scripts\activate && python app.py"
timeout /t 3 /nobreak >nul

REM Start Spring Boot Backend
echo [2/3] Starting Spring Boot Backend on port 8081...
start "Smart Auditor - Spring Boot Backend" cmd /k "cd backend-spring && mvnw.cmd spring-boot:run"
timeout /t 3 /nobreak >nul

REM Start React Frontend
echo [3/3] Starting React Frontend on port 3000...
start "Smart Auditor - React Frontend" cmd /k "cd frontend && npm start"

echo.
echo ========================================
echo All services are starting...
echo ========================================
echo.
echo Services:
echo   - Python Analysis Engine: http://localhost:5000
echo   - Spring Boot Backend:    http://localhost:8081
echo   - React Frontend:         http://localhost:3000
echo.
echo Wait 20-30 seconds for all services to start, then open:
echo   http://localhost:3000
echo.
echo To stop all services, close all the command windows.
echo.
pause
