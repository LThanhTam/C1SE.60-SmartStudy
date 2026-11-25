# install.ps1 - Installer & Setup script for computer-mcp
$ErrorActionPreference = "Stop"

Write-Host "==================================================" -ForegroundColor Cyan
Write-Host "     Windows Computer MCP Server Installer        " -ForegroundColor Cyan
Write-Host "==================================================" -ForegroundColor Cyan

# 1. Check Python installation
Write-Host "[1/5] Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version
    Write-Host "Found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Error "Python 3.10+ is required but not found in PATH."
    exit 1
}

# 2. Setup Virtual Environment
$ProjectRoot = Split-Path -Path $PSScriptRoot -Parent
Set-Location -Path $ProjectRoot

Write-Host "[2/5] Creating Python virtual environment in $ProjectRoot\venv..." -ForegroundColor Yellow
if (-not (Test-Path "$ProjectRoot\venv")) {
    python -m venv "$ProjectRoot\venv"
}

$VenvPython = "$ProjectRoot\venv\Scripts\python.exe"

# 3. Install Dependencies
Write-Host "[3/5] Upgrading pip & installing dependencies..." -ForegroundColor Yellow
& $VenvPython -m pip install --upgrade pip setuptools wheel
& $VenvPython -m pip install -e ".[dev]"

# 4. Copy Environment Template
Write-Host "[4/5] Checking .env configuration file..." -ForegroundColor Yellow
if (-not (Test-Path "$ProjectRoot\.env")) {
    Copy-Item "$ProjectRoot\.env.example" "$ProjectRoot\.env"
    Write-Host "Created .env from .env.example" -ForegroundColor Green
} else {
    Write-Host ".env already exists." -ForegroundColor Green
}

# 5. Run Verification Tests
Write-Host "[5/5] Running test suite..." -ForegroundColor Yellow
& $VenvPython -m pytest tests/ -q

Write-Host "==================================================" -ForegroundColor Green
Write-Host "   SUCCESS: Computer MCP Server is ready!         " -ForegroundColor Green
Write-Host "==================================================" -ForegroundColor Green
Write-Host "Start the server by running:" -ForegroundColor White
Write-Host "   .\scripts\start.ps1" -ForegroundColor Cyan
Write-Host "Local MCP Endpoint:" -ForegroundColor White
Write-Host "   http://127.0.0.1:3080/mcp" -ForegroundColor Cyan
