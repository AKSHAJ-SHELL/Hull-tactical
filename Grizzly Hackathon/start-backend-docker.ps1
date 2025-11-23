# Start AI Backend in Docker
Write-Host "Starting AI Backend in Docker..." -ForegroundColor Cyan

# Check if Docker is running
try {
    docker info | Out-Null
} catch {
    Write-Host "Docker is not running. Please start Docker Desktop." -ForegroundColor Red
    exit 1
}

# Check if .env file exists
if (-not (Test-Path .env)) {
    Write-Host ".env file not found. Creating from env.example..." -ForegroundColor Yellow
    if (Test-Path env.example) {
        Copy-Item env.example .env
        Write-Host "Created .env file. Please update it with your configuration." -ForegroundColor Green
    } else {
        Write-Host "env.example not found. Please create a .env file." -ForegroundColor Red
        exit 1
    }
}

# Stop existing containers if running
Write-Host "Stopping existing containers (if any)..." -ForegroundColor Yellow
docker-compose -f docker-compose.backend.yml down 2>$null

# Build and start the container
Write-Host "Building and starting AI Backend container..." -ForegroundColor Cyan
docker-compose -f docker-compose.backend.yml up -d --build

# Wait for health check
Write-Host "Waiting for backend to be healthy..." -ForegroundColor Yellow
$maxAttempts = 30
$attempt = 0
$healthy = $false

while ($attempt -lt $maxAttempts -and -not $healthy) {
    Start-Sleep -Seconds 2
    $attempt++
    
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:8000/health" -UseBasicParsing -TimeoutSec 2 -ErrorAction Stop
        if ($response.StatusCode -eq 200) {
            $healthy = $true
            Write-Host "Backend is healthy and running!" -ForegroundColor Green
            Write-Host "Backend URL: http://localhost:8000" -ForegroundColor Cyan
            Write-Host "API Docs: http://localhost:8000/docs" -ForegroundColor Cyan
        }
    } catch {
        Write-Host "." -NoNewline -ForegroundColor Gray
    }
}

if (-not $healthy) {
    Write-Host ""
    Write-Host "Backend may still be starting. Check logs with:" -ForegroundColor Yellow
    Write-Host "docker-compose -f docker-compose.backend.yml logs -f" -ForegroundColor Cyan
} else {
    Write-Host ""
    Write-Host "AI Backend is ready!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Useful commands:" -ForegroundColor Cyan
    Write-Host "  View logs:    docker-compose -f docker-compose.backend.yml logs -f" -ForegroundColor White
    Write-Host "  Stop backend: docker-compose -f docker-compose.backend.yml down" -ForegroundColor White
    Write-Host "  Restart:      docker-compose -f docker-compose.backend.yml restart" -ForegroundColor White
}
