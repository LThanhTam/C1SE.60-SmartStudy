@echo off
title SmartStudy AI Launcher
echo ========================================================
echo  Launching SmartStudy AI (Backend & Frontend)
echo ========================================================
if not exist "%~dp0venv\Scripts\python.exe" (
    if not exist "%~dp0..\computer-mcp\venv\Scripts\python.exe" (
        echo [NOTICE] First time running? It is recommended to run setup_env.bat first!
        echo.
    )
)
start "SmartStudy Backend" cmd /c "%~dp0start_backend.bat"
timeout /t 2 /nobreak >nul
start "SmartStudy Frontend" cmd /c "%~dp0start_frontend.bat"
timeout /t 2 /nobreak >nul
start http://127.0.0.1:5173/
echo All services launched!
