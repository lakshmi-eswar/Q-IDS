@echo off
REM Q-IDS Dashboard Setup Script for Windows
REM This script sets up both frontend and backend

echo.
echo ================================
echo  Q-IDS Dashboard Setup
echo ================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/
    exit /b 1
)

REM Check if Node.js is installed
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js is not installed or not in PATH
    echo Please install Node.js 16+ from https://nodejs.org/
    exit /b 1
)

echo [INFO] Python version:
python --version

echo [INFO] Node.js version:
node --version

echo [INFO] npm version:
npm --version

echo.
echo [STEP 1] Installing Backend Dependencies
echo.
cd dashboard\backend
echo [INFO] Installing Python packages...
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install backend dependencies
    cd ..\..
    exit /b 1
)
cd ..\..

echo.
echo [STEP 2] Installing Frontend Dependencies
echo.
cd dashboard\frontend
echo [INFO] Installing npm packages...
call npm install
if errorlevel 1 (
    echo [ERROR] Failed to install frontend dependencies
    cd ..\..
    exit /b 1
)
cd ..\..

echo.
echo ================================
echo  Setup Complete!
echo ================================
echo.
echo [NEXT STEPS]
echo.
echo 1. Open Terminal 1 and run:
echo    cd dashboard\backend
echo    python main.py
echo.
echo 2. Open Terminal 2 and run:
echo    cd dashboard\frontend
echo    npm run dev
echo.
echo 3. Open browser to:
echo    http://localhost:3000
echo.
echo [API DOCUMENTATION]
echo    http://localhost:8000/docs
echo.
echo [LOGS]
echo    Backend: http://localhost:8000
echo    Frontend: http://localhost:3000
echo.
echo ================================

pause
