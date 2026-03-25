@echo off
setlocal enabledelayedexpansion

echo ========================================
echo   Product Management System Launcher
echo ========================================
echo.

set BACKEND_PORT=9132
set FRONTEND_PORT=5174

echo [1/5] Checking and stopping old processes on ports...

for /f "tokens=5" %%a in ('netstat -ano ^| findstr :%BACKEND_PORT% ^| findstr LISTENING') do (
    echo Stopping old backend PID: %%a
    taskkill /F /PID %%a 2>nul
)

for /f "tokens=5" %%a in ('netstat -ano ^| findstr :%FRONTEND_PORT% ^| findstr LISTENING') do (
    echo Stopping old frontend PID: %%a
    taskkill /F /PID %%a 2>nul
)

timeout /t 2 /nobreak >nul

echo [2/5] Starting backend (127.0.0.1:%BACKEND_PORT%)...
cd /d "%~dp0backend"
start "Backend Server" cmd /c "venv\Scripts\python.exe start.py"

timeout /t 3 /nobreak >nul

echo [3/5] Starting frontend (localhost:%FRONTEND_PORT%)...
cd /d "%~dp0frontend"
start "Frontend Server" cmd /c "npm run dev"

timeout /t 5 /nobreak >nul

echo [4/5] Opening browser...
start http://localhost:%FRONTEND_PORT%

echo.
echo ========================================
echo   System Started!
echo   Backend: http://127.0.0.1:%BACKEND_PORT%
echo   Frontend: http://localhost:%FRONTEND_PORT%
echo ========================================
echo.
echo Press any key to exit this window...
pause >nul