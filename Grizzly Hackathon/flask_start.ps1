# PowerShell script to start the Flask Form Handler server
Write-Host "Starting Flask Form Handler Server..." -ForegroundColor Cyan
Write-Host ""

# Check if .env file exists
if (-not (Test-Path ".env")) {
    Write-Host "Warning: .env file not found. Creating from env.example..." -ForegroundColor Yellow
    if (Test-Path "env.example") {
        Copy-Item "env.example" ".env"
        Write-Host "Created .env file. Please update it with your configuration." -ForegroundColor Green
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

# Install Flask dependencies
Write-Host "Installing Flask dependencies..." -ForegroundColor Cyan
pip install -q --upgrade pip
pip install -q -r flask_requirements.txt

Write-Host ""
Write-Host "Dependencies installed!" -ForegroundColor Green
Write-Host ""
Write-Host "Starting Flask server on http://localhost:5000" -ForegroundColor Cyan
Write-Host "Backend URL: http://localhost:8000" -ForegroundColor Cyan
Write-Host ""
Write-Host "Available endpoints:" -ForegroundColor Cyan
Write-Host "  POST /api/configure/openai - Configure OpenAI API key" -ForegroundColor White
Write-Host "  GET  /api/configure/openai/status - Check OpenAI API key status" -ForegroundColor White
Write-Host "  POST /api/forms/tasks - Submit task form" -ForegroundColor White
Write-Host "  POST /api/forms/habits - Submit habit form" -ForegroundColor White
Write-Host "  POST /api/forms/schedule - Submit full schedule request" -ForegroundColor White
Write-Host "  GET  /health - Health check" -ForegroundColor White
Write-Host ""
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""

# Start the Flask server
python flask_app.py

