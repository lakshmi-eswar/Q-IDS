#!/bin/bash

# Q-IDS Dashboard Setup Script for Linux/macOS
# This script sets up both frontend and backend

set -e  # Exit on any error

echo ""
echo "================================"
echo " Q-IDS Dashboard Setup"
echo "================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python 3 is not installed"
    echo "Please install Python 3.8+ and try again"
    exit 1
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "[ERROR] Node.js is not installed"
    echo "Please install Node.js 16+ from https://nodejs.org/"
    exit 1
fi

echo "[INFO] Python version:"
python3 --version

echo "[INFO] Node.js version:"
node --version

echo "[INFO] npm version:"
npm --version

echo ""
echo "[STEP 1] Installing Backend Dependencies"
echo ""

cd dashboard/backend
echo "[INFO] Installing Python packages..."
pip install -r requirements.txt || {
    echo "[ERROR] Failed to install backend dependencies"
    cd ../..
    exit 1
}
cd ../..

echo ""
echo "[STEP 2] Installing Frontend Dependencies"
echo ""

cd dashboard/frontend
echo "[INFO] Installing npm packages..."
npm install || {
    echo "[ERROR] Failed to install frontend dependencies"
    cd ../..
    exit 1
}
cd ../..

echo ""
echo "================================"
echo " Setup Complete!"
echo "================================"
echo ""
echo "[NEXT STEPS]"
echo ""
echo "1. Open Terminal 1 and run:"
echo "   cd dashboard/backend"
echo "   python3 main.py"
echo ""
echo "2. Open Terminal 2 and run:"
echo "   cd dashboard/frontend"
echo "   npm run dev"
echo ""
echo "3. Open browser to:"
echo "   http://localhost:3000"
echo ""
echo "[API DOCUMENTATION]"
echo "   http://localhost:8000/docs"
echo ""
echo "================================"
