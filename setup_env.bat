@echo off
title SmartStudy AI - Setup Environment
echo ========================================================
echo   SmartStudy AI (SS-APLA) - Automated Setup Wizard
echo   Duy Tan University - CMU-SE 450 Capstone Project
echo ========================================================
echo.

cd /d "%~dp0"

echo [1/3] Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python not found on PATH! Please install Python 3.10+ and tick "Add Python to PATH".
    pause
    exit /b 1
)
python --version

echo.
echo [2/3] Setting up Python Virtual Environment (venv)...
if not exist "venv\" (
    python -m venv venv
    echo Created virtual environment in "%~dp0venv"
) else (
    echo Virtual environment already exists in "%~dp0venv"
)

call "%~dp0venv\Scripts\activate.bat"
echo Upgrading pip and installing backend dependencies...
python -m pip install --upgrade pip
pip install -r backend\requirements.txt

echo.
echo [3/3] Setting up Frontend dependencies (Node.js & npm)...
cd /d "%~dp0frontend"
call node -v >nul 2>&1
if %errorlevel% neq 0 (
    echo [WARNING] Node.js not found! Please install Node.js (v18+) to run the React client.
) else (
    call node -v
    echo Installing frontend packages via npm install...
    call npm install
)

cd /d "%~dp0"
echo.
echo ========================================================
echo   SETUP COMPLETED SUCCESSFULLY!
echo   You can now double-click "start_all.bat" to run the app.
echo ========================================================
pause
