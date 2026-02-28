#!/bin/bash

echo "========================================"
echo "    UniHelp - AI University Assistant"
echo "========================================"
echo ""

# Navigate to backend directory
cd "$(dirname "$0")/backend"

# Activate virtual environment
source venv/bin/activate

# Check if .env exists
if [ ! -f ".env" ]; then
    echo ""
    echo "WARNING: .env file not found!"
    echo "Please copy .env.example to .env and add your NVIDIA API key."
    echo ""
    cp .env.example .env
fi

echo ""
echo "Starting UniHelp Backend Server..."
echo ""
echo "API Docs: http://localhost:8000/docs"
echo "Admin Dashboard: Open frontend/admin/index.html in browser"
echo "Widget Demo: Open frontend/widget/index.html in browser"
echo ""

python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
