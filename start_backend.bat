@echo off
title SmartStudy AI - Backend (FastAPI)
echo ========================================================
echo  Starting SmartStudy AI Backend Server (FastAPI)...
echo ========================================================
cd /d "%~dp0backend"
set "PYTHON_CMD=python"
if exist "%~dp0venv\Scripts\python.exe" (
    set "PYTHON_CMD=%~dp0venv\Scripts\python.exe"
) else if exist "%~dp0backend\venv\Scripts\python.exe" (
    set "PYTHON_CMD=%~dp0backend\venv\Scripts\python.exe"
) else if exist "%~dp0..\computer-mcp\venv\Scripts\python.exe" (
    set "PYTHON_CMD=%~dp0..\computer-mcp\venv\Scripts\python.exe"
)

echo Using Python: %PYTHON_CMD%
"%PYTHON_CMD%" -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Failed to start backend. Please run setup_env.bat first!
)
pause
