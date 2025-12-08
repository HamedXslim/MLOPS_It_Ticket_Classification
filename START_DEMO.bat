@echo off
REM CallCenterAI - Quick Start Script
REM Double-click this file to start the API and web interface

echo ========================================
echo CallCenterAI - Starting Servers
echo ========================================
echo.

cd /d "%~dp0"

echo [1/2] Starting API server (port 8000)...
start /B python api.py
timeout /t 3 /nobreak >nul

echo [2/2] Starting web interface server (port 8001)...
start /B python -m http.server 8001
timeout /t 2 /nobreak >nul

echo.
echo ========================================
echo SUCCESS! Servers are running
echo ========================================
echo.
echo Web Interface: http://localhost:8001/web_interface.html
echo API Documentation: http://localhost:8000/docs
echo.
echo Press any key to open web interface in browser...
pause >nul

start http://localhost:8001/web_interface.html

echo.
echo Servers are running in background.
echo Close this window to stop servers.
echo.
pause
