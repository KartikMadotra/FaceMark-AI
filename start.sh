#!/bin/bash

# AI Attendance System - Quick Start Script
# This script will install dependencies and start the system

echo "============================================================"
echo "🎓 AI ATTENDANCE SYSTEM - QUICK START"
echo "============================================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed!"
    echo "Please install Python 3.7 or higher first."
    exit 1
fi

echo "✅ Python found: $(python3 --version)"
echo ""

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is not installed!"
    echo "Please install pip first."
    exit 1
fi

echo "✅ pip found"
echo ""

# Install dependencies
echo "📦 Installing dependencies..."
echo "This may take a few minutes..."
echo ""

pip3 install flask flask-cors opencv-python face-recognition pandas pyttsx3 pillow numpy

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Dependencies installed successfully!"
else
    echo ""
    echo "❌ Failed to install dependencies"
    echo "Try manually: pip3 install -r requirements.txt"
    exit 1
fi

echo ""
echo "============================================================"
echo "🚀 STARTING AI ATTENDANCE SYSTEM"
echo "============================================================"
echo ""
echo "The web server will start now..."
echo "After it starts, you can:"
echo ""
echo "1. Open browser: http://localhost:5000"
echo "2. Start camera (in new terminal): python3 camera_engine.py"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""
echo "============================================================"
echo ""

# Wait a moment
sleep 2

# Start the server
python3 server.py
