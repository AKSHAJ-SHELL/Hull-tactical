# PowerShell script to start the FastAPI backend server
Write-Host "Starting AI Agent Backend Server..." -ForegroundColor Cyan
Write-Host ""

# Check if .env file exists
if (-not (Test-Path ".env")) {
    Write-Host "Warning: .env file not found. Creating from env.example..." -ForegroundColor Yellow
    if (Test-Path "env.example") {
        Copy-Item "env.example" ".env"
        Write-Host "Created .env file. Please update it with your API keys." -ForegroundColor Green
    } else {
        Write-Host "Error: env.example not found. Please create .env file manually." -ForegroundColor Red
        exit 1
    }
}

# Check if virtual environment exists
if (-not (Test-Path "venv")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Cyan
    python -m venv venv
}

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Cyan
& .\venv\Scripts\Activate.ps1

# Install/upgrade dependencies
Write-Host "Installing dependencies..." -ForegroundColor Cyan
pip install -q --upgrade pip setuptools wheel
pip install -q --upgrade -r requirements.txt

# Check if installation was successful
if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "ERROR: Dependencies failed to install!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Python 3.13 compatibility issue detected." -ForegroundColor Yellow
    Write-Host "Recommended solutions:" -ForegroundColor Yellow
    Write-Host "  1. Use Docker (recommended): .\start-backend-docker.ps1" -ForegroundColor Cyan
    Write-Host "  2. Use Python 3.11 or 3.12 instead of 3.13" -ForegroundColor Cyan
    Write-Host ""
    exit 1
}

Write-Host ""
Write-Host "Dependencies installed!" -ForegroundColor Green
Write-Host ""
Write-Host "Starting FastAPI server on http://localhost:8000" -ForegroundColor Cyan
Write-Host "API docs available at http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "Chat endpoint: http://localhost:8000/api/chat" -ForegroundColor Cyan
Write-Host ""
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""

# Start the server
uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
