# test_mcp.ps1 - End-to-End Integration Test Runner
$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Path $PSScriptRoot -Parent
Set-Location -Path $ProjectRoot

$VenvPython = "$ProjectRoot\venv\Scripts\python.exe"

Write-Host "==================================================" -ForegroundColor Cyan
Write-Host "   Running Computer MCP End-to-End Test Suite    " -ForegroundColor Cyan
Write-Host "==================================================" -ForegroundColor Cyan

# Step 1: Run Pytest suite
Write-Host "[1/3] Executing unit & module tests..." -ForegroundColor Yellow
& $VenvPython -m pytest tests/ -v
if ($LASTEXITCODE -ne 0) {
    Write-Error "Pytest suite failed."
    exit 1
}

# Step 2: Test Server Startup & Health Endpoint
Write-Host "[2/3] Launching background MCP server for E2E tests..." -ForegroundColor Yellow
$ServerProcess = Start-Process -FilePath $VenvPython -ArgumentList "-m src.server" -PassThru -NoNewWindow

Start-Sleep -Seconds 3

try {
    Write-Host "Testing GET http://127.0.0.1:3080/health ..." -ForegroundColor Yellow
    $HealthRes = Invoke-RestMethod -Uri "http://127.0.0.1:3080/health" -Method Get
    if ($HealthRes.status -eq "ok") {
        Write-Host "Health check PASSED: Server version $($HealthRes.version)" -ForegroundColor Green
    } else {
        throw "Health check returned invalid response: $HealthRes"
    }
} finally {
    if ($ServerProcess -and -not $ServerProcess.HasExited) {
        Write-Host "Stopping test MCP server..." -ForegroundColor Yellow
        Stop-Process -Id $ServerProcess.Id -Force
    }
}

# Step 3: Direct API Tool Verification script
Write-Host "[3/3] Executing direct tool workflow assertions..." -ForegroundColor Yellow
& $VenvPython scripts/test_e2e_workflow.py
if ($LASTEXITCODE -ne 0) {
    Write-Error "Direct tool workflow assertions failed."
    exit 1
}

Write-Host ""
Write-Host "==================================================" -ForegroundColor Green
Write-Host "              ALL MCP TESTS PASSED                " -ForegroundColor Green
Write-Host "==================================================" -ForegroundColor Green
