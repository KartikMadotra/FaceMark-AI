@echo off
REM AI Attendance System - Quick Start Script for Windows

echo ============================================================
echo AI ATTENDANCE SYSTEM - QUICK START (WINDOWS)
echo ============================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Python is not installed!
    echo Please install Python 3.7 or higher from python.org
    pause
    exit /b 1
)

echo Python found
echo.

REM Install dependencies
echo Installing dependencies...
echo This may take a few minutes...
echo.

pip install flask flask-cors opencv-python face-recognition pandas pyttsx3 pillow numpy

if errorlevel 1 (
    echo.
    echo Failed to install dependencies
    echo Try manually: pip install -r requirements.txt
    pause
    exit /b 1
)

echo.
echo Dependencies installed successfully!
echo.
echo ============================================================
echo STARTING AI ATTENDANCE SYSTEM
echo ============================================================
echo.
echo The web server will start now...
echo After it starts, you can:
echo.
echo 1. Open browser: http://localhost:5000
echo 2. Start camera (in new command prompt): python camera_engine.py
echo.
echo Press Ctrl+C to stop the server
echo.
echo ============================================================
echo.

REM Wait a moment
timeout /t 2 /nobreak >nul

REM Start the server
python server.py

pause
