@echo off
title SmartStudy AI - Frontend (React Vite)
echo ========================================================
echo  Starting SmartStudy AI Frontend (React + Vite)...
echo ========================================================
cd /d "%~dp0frontend"
if not exist "node_modules\" (
    echo [INFO] node_modules not found. Installing packages...
    call npm install
)
npm run dev -- --host 127.0.0.1 --port 5173
if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Failed to start frontend. Please ensure Node.js is installed!
)
pause
