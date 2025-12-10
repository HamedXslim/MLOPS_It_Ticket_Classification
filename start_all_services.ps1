#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Start all CallCenterAI services (TF-IDF, Transformer, Agent, API)
.DESCRIPTION
    This script starts all microservices in separate PowerShell windows
    - TF-IDF Service (port 8001)
    - Transformer Service (port 8002)
    - Agent Service (port 8003)
    - Main API with Web Interface (port 8000)
#>

Write-Host "`n============================================" -ForegroundColor Cyan
Write-Host "   CallCenterAI - Multi-Service Launcher" -ForegroundColor Green
Write-Host "============================================`n" -ForegroundColor Cyan

$workspaceDir = "C:\Users\wsi\Desktop\Mlops"
Set-Location $workspaceDir

# Check if services are already running
$ports = @(8000, 8001, 8002, 8003)
$runningPorts = @()

foreach ($port in $ports) {
    $connection = Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue
    if ($connection) {
        $runningPorts += $port
    }
}

if ($runningPorts.Count -gt 0) {
    Write-Host "⚠️  Warning: Some ports are already in use: $($runningPorts -join ', ')" -ForegroundColor Yellow
    $response = Read-Host "Do you want to stop existing services and restart? (Y/N)"
    if ($response -eq 'Y' -or $response -eq 'y') {
        Write-Host "`n🛑 Stopping existing services..." -ForegroundColor Yellow
        foreach ($port in $runningPorts) {
            $proc = Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue | 
                    Select-Object -ExpandProperty OwningProcess -Unique
            if ($proc -and $proc -ne 0) {
                Stop-Process -Id $proc -Force -ErrorAction SilentlyContinue
                Write-Host "   Stopped service on port $port" -ForegroundColor Gray
            }
        }
        Start-Sleep -Seconds 2
    } else {
        Write-Host "`n❌ Cancelled. Please stop running services manually first." -ForegroundColor Red
        exit
    }
}

Write-Host "`n🚀 Starting services...`n" -ForegroundColor Cyan

# Start TF-IDF Service (port 8001)
Write-Host "[1/4] Starting TF-IDF Service (port 8001)..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "cd '$workspaceDir'; Write-Host '⚡ TF-IDF + SVM Service' -ForegroundColor Green; Write-Host 'Port: 8001' -ForegroundColor Cyan; python3.11.exe -m uvicorn api:app --host 0.0.0.0 --port 8001 --reload"
) -WindowStyle Normal
Start-Sleep -Seconds 3

# Start Transformer Service (port 8002)
Write-Host "[2/4] Starting Transformer Service (port 8002)..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "cd '$workspaceDir'; Write-Host '🧠 Transformer Service' -ForegroundColor Green; Write-Host 'Port: 8002' -ForegroundColor Cyan; Write-Host 'This may take longer to load...' -ForegroundColor Gray; python3.11.exe -m uvicorn api:app --host 0.0.0.0 --port 8002 --reload"
) -WindowStyle Normal
Start-Sleep -Seconds 3

# Start Agent Service (port 8003)
Write-Host "[3/4] Starting Agent Service (port 8003)..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "cd '$workspaceDir/src/agent'; Write-Host '🤝 Agent Service' -ForegroundColor Green; Write-Host 'Port: 8003' -ForegroundColor Cyan; python3.11.exe agent_service.py"
) -WindowStyle Normal
Start-Sleep -Seconds 3

# Start Main API with Web Interface (port 8000)
Write-Host "[4/4] Starting Main API + Web Interface (port 8000)..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "cd '$workspaceDir'; Write-Host '🌐 Main API + Web Interface' -ForegroundColor Green; Write-Host 'Port: 8000' -ForegroundColor Cyan; Write-Host 'Access: http://localhost:8000' -ForegroundColor Yellow; python3.11.exe -m uvicorn api:app --host 0.0.0.0 --port 8000 --reload"
) -WindowStyle Normal

Write-Host "`n⏳ Waiting for all services to start..." -ForegroundColor Gray
Start-Sleep -Seconds 8

Write-Host "`n============================================" -ForegroundColor Cyan
Write-Host "✅ All services launched!" -ForegroundColor Green
Write-Host "============================================`n" -ForegroundColor Cyan

Write-Host "📊 Service Status:`n" -ForegroundColor Yellow

# Check which services are running
$services = @(
    @{Name="Main API + Web UI"; Port=8000; Emoji="🌐"},
    @{Name="TF-IDF Service"; Port=8001; Emoji="⚡"},
    @{Name="Transformer Service"; Port=8002; Emoji="🧠"},
    @{Name="Agent Service"; Port=8003; Emoji="🤝"}
)

foreach ($service in $services) {
    $connection = Get-NetTCPConnection -LocalPort $service.Port -ErrorAction SilentlyContinue
    if ($connection) {
        Write-Host "$($service.Emoji) $($service.Name) - RUNNING on port $($service.Port)" -ForegroundColor Green
    } else {
        Write-Host "❌ $($service.Name) - NOT RUNNING on port $($service.Port)" -ForegroundColor Red
    }
}

Write-Host "`n🌐 Access Points:" -ForegroundColor Yellow
Write-Host "   Web Interface: http://localhost:8000" -ForegroundColor Cyan
Write-Host "   API Docs: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "   TF-IDF API: http://localhost:8001/docs" -ForegroundColor Cyan
Write-Host "   Transformer API: http://localhost:8002/docs" -ForegroundColor Cyan
Write-Host "   Agent API: http://localhost:8003/health" -ForegroundColor Cyan

Write-Host "`nTip: Close the PowerShell windows to stop services" -ForegroundColor Gray
Write-Host "============================================`n" -ForegroundColor Cyan

# Test the main web interface
Write-Host "🧪 Testing web interface..." -ForegroundColor Yellow
Start-Sleep -Seconds 2
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/health" -UseBasicParsing -TimeoutSec 5
    if ($response.StatusCode -eq 200) {
        Write-Host "✅ Web interface is ready!" -ForegroundColor Green
        Write-Host "`n🎉 Open http://localhost:8000 in your browser!`n" -ForegroundColor Cyan
    }
} catch {
    Write-Host "⚠️  Main API might still be loading... check http://localhost:8000 in a moment" -ForegroundColor Yellow
}

Write-Host "Press any key to exit this launcher window..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey('NoEcho,IncludeKeyDown')
