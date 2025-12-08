# CallCenterAI MLOps Deployment Script
# PowerShell script for Windows deployment

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "CallCenterAI MLOps Deployment" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Function to check if Docker is running
function Test-DockerRunning {
    try {
        docker ps | Out-Null
        return $true
    }
    catch {
        return $false
    }
}

# Function to check if port is in use
function Test-PortInUse {
    param([int]$Port)
    $connection = Get-NetTCPConnection -LocalPort $Port -ErrorAction SilentlyContinue
    return $null -ne $connection
}

# Main deployment steps
Write-Host "[1/7] Checking prerequisites..." -ForegroundColor Yellow

if (-not (Test-DockerRunning)) {
    Write-Host "ERROR: Docker is not running. Please start Docker Desktop." -ForegroundColor Red
    exit 1
}
Write-Host "  Docker is running" -ForegroundColor Green

# Check required ports
$ports = @(8000, 8001, 8002, 8003, 5000, 9090, 3000)
$portsInUse = @()
foreach ($port in $ports) {
    if (Test-PortInUse -Port $port) {
        $portsInUse += $port
    }
}

if ($portsInUse.Count -gt 0) {
    Write-Host "WARNING: The following ports are in use: $($portsInUse -join ', ')" -ForegroundColor Yellow
    Write-Host "Do you want to continue anyway? (y/n)" -ForegroundColor Yellow
    $response = Read-Host
    if ($response -ne 'y') {
        Write-Host "Deployment cancelled." -ForegroundColor Red
        exit 1
    }
}

Write-Host ""
Write-Host "[2/7] Building Docker images..." -ForegroundColor Yellow
docker-compose build
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Docker build failed!" -ForegroundColor Red
    exit 1
}
Write-Host "  All images built successfully" -ForegroundColor Green

Write-Host ""
Write-Host "[3/7] Starting services..." -ForegroundColor Yellow
docker-compose up -d
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Failed to start services!" -ForegroundColor Red
    exit 1
}
Write-Host "  Services started" -ForegroundColor Green

Write-Host ""
Write-Host "[4/7] Waiting for services to initialize..." -ForegroundColor Yellow
Start-Sleep -Seconds 30
Write-Host "  Initialization complete" -ForegroundColor Green

Write-Host ""
Write-Host "[5/7] Checking service health..." -ForegroundColor Yellow

$services = @(
    @{Name="Agent"; Url="http://localhost:8003/health"},
    @{Name="API"; Url="http://localhost:8000/health"},
    @{Name="MLflow"; Url="http://localhost:5000/health"}
)

$allHealthy = $true
foreach ($service in $services) {
    try {
        $response = Invoke-RestMethod -Uri $service.Url -TimeoutSec 5 -ErrorAction Stop
        Write-Host "  $($service.Name): HEALTHY" -ForegroundColor Green
    }
    catch {
        Write-Host "  $($service.Name): UNHEALTHY" -ForegroundColor Red
        $allHealthy = $false
    }
}

Write-Host ""
Write-Host "[6/7] Testing prediction..." -ForegroundColor Yellow
try {
    $body = @{
        text = "My computer won't start"
        model = "tfidf"
    } | ConvertTo-Json

    $prediction = Invoke-RestMethod -Uri "http://localhost:8003/predict" -Method Post -Body $body -ContentType "application/json" -ErrorAction Stop
    Write-Host "  Prediction successful: $($prediction.prediction) ($([math]::Round($prediction.confidence * 100, 2))%)" -ForegroundColor Green
}
catch {
    Write-Host "  Prediction test failed: $($_.Exception.Message)" -ForegroundColor Red
    $allHealthy = $false
}

Write-Host ""
Write-Host "[7/7] Deployment summary" -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Cyan

if ($allHealthy) {
    Write-Host "Deployment Status: SUCCESS" -ForegroundColor Green
} else {
    Write-Host "Deployment Status: PARTIAL (some services unhealthy)" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Service URLs:" -ForegroundColor Cyan
Write-Host "  - Agent Service:  http://localhost:8003/docs" -ForegroundColor White
Write-Host "  - API Service:    http://localhost:8000/docs" -ForegroundColor White
Write-Host "  - TF-IDF:         http://localhost:8001/docs" -ForegroundColor White
Write-Host "  - Transformer:    http://localhost:8002/docs" -ForegroundColor White
Write-Host "  - MLflow:         http://localhost:5000" -ForegroundColor White
Write-Host "  - Prometheus:     http://localhost:9090" -ForegroundColor White
Write-Host "  - Grafana:        http://localhost:3000 (admin/admin)" -ForegroundColor White

Write-Host ""
Write-Host "Useful commands:" -ForegroundColor Cyan
Write-Host "  - View logs:      docker-compose logs -f" -ForegroundColor White
Write-Host "  - Stop services:  docker-compose down" -ForegroundColor White
Write-Host "  - Restart:        docker-compose restart" -ForegroundColor White
Write-Host "  - Status:         docker-compose ps" -ForegroundColor White

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Deployment complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
