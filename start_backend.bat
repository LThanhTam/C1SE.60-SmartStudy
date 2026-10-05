@echo off
title SmartStudy AI - Backend (FastAPI)
echo ========================================================
echo  Starting SmartStudy AI Backend Server (FastAPI)...
echo ========================================================
cd /d "%~dp0backend"
"..\computer-mcp\venv\Scripts\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
pause
