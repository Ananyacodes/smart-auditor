@echo off
REM Smart Auditor - Start Spring Boot Backend Only

echo Starting Spring Boot Backend on port 8081...
cd backend-spring
call mvnw.cmd spring-boot:run
