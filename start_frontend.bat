@echo off
title SmartStudy AI - Frontend (React Vite)
echo ========================================================
echo  Starting SmartStudy AI Frontend (React + Vite)...
echo ========================================================
cd /d "%~dp0frontend"
npm run dev -- --host 127.0.0.1 --port 5173
pause
