# start.ps1 - Launcher script for computer-mcp
$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Path $PSScriptRoot -Parent
Set-Location -Path $ProjectRoot

$VenvPython = "$ProjectRoot\venv\Scripts\python.exe"

if (-not (Test-Path $VenvPython)) {
    Write-Host "Virtual environment not found. Running installer first..." -ForegroundColor Yellow
    & "$PSScriptRoot\install.ps1"
}

Write-Host "Starting Computer MCP Server..." -ForegroundColor Green
& $VenvPython -m src.server
