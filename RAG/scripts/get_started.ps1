# Bootstrap and verify the RAG system on Windows PowerShell.
# Usage (from the RAG folder):
#   .\scripts\get_started.ps1

$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)

Write-Host "=== RAG setup (Windows) ===" -ForegroundColor Cyan

if (-not (Test-Path ".\.env")) {
    Copy-Item ".\.env.example" ".\.env"
    Write-Host "Created .env from .env.example" -ForegroundColor Yellow
    Write-Host "Open .env and set GOOGLE_API_KEY=your_real_key" -ForegroundColor Yellow
    Write-Host "Then re-run: .\scripts\get_started.ps1" -ForegroundColor Yellow
    exit 1
}

if (-not (Test-Path ".\venv")) {
    Write-Host "Creating virtual environment..."
    python -m venv venv
}

Write-Host "Installing project (editable + dev extras)..."
.\venv\Scripts\python.exe -m pip install -U pip
.\venv\Scripts\pip.exe install -e ".[dev]"

Write-Host "Validating configuration..."
.\venv\Scripts\python.exe .\scripts\check_setup.py
if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}

Write-Host "Running end-to-end verification..."
.\venv\Scripts\python.exe .\scripts\smoke_test.py
if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}

Write-Host ""
Write-Host "Setup complete. Next commands:" -ForegroundColor Green
Write-Host "  .\venv\Scripts\streamlit.exe run ui\app.py"
Write-Host '  .\venv\Scripts\python.exe main.py "What is GST?"'
