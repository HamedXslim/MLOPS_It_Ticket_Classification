@echo off
title CallCenterAI - Starting All Services
color 0A

echo.
echo ============================================
echo    CallCenterAI Multi-Service Launcher
echo ============================================
echo.

cd /d C:\Users\wsi\Desktop\Mlops

echo [1/4] Starting TF-IDF Service (port 8001)...
start "TF-IDF Service - Port 8001" cmd /k "python3.11.exe -m uvicorn api:app --host 0.0.0.0 --port 8001"
timeout /t 2 /nobreak >nul

echo [2/4] Starting Transformer Service (port 8002)...
start "Transformer Service - Port 8002" cmd /k "python3.11.exe -m uvicorn api:app --host 0.0.0.0 --port 8002"
timeout /t 2 /nobreak >nul

echo [3/4] Starting Agent Service (port 8003)...
start "Agent Service - Port 8003" cmd /k "cd src\agent && python3.11.exe agent_service.py"
timeout /t 2 /nobreak >nul

echo [4/4] Starting Main API + Web Interface (port 8000)...
start "Main API + Web Interface - Port 8000" cmd /k "python3.11.exe -m uvicorn api:app --host 0.0.0.0 --port 8000"

echo.
echo ============================================
echo  All services are starting...
echo ============================================
echo.
echo  Web Interface: http://localhost:8000
echo  API Docs: http://localhost:8000/docs
echo.
echo  4 windows opened - close them to stop services
echo ============================================
echo.
echo Opening browser in 8 seconds...
timeout /t 8 /nobreak >nul

start http://localhost:8000

echo.
echo Press any key to exit this launcher...
pause >nul
