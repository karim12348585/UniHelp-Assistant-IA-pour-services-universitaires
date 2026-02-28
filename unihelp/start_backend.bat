@echo off
echo ========================================
echo     UniHelp - AI University Assistant
echo ========================================
echo.

REM Navigate to backend directory
cd /d "%~dp0backend"

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Check if .env exists
if not exist ".env" (
    echo.
    echo WARNING: .env file not found!
    echo Please copy .env.example to .env and add your NVIDIA API key.
    echo.
    copy .env.example .env
)

echo.
echo Starting UniHelp Backend Server...
echo.
echo API Docs: http://localhost:8000/docs
echo Admin Dashboard: Open frontend/admin/index.html in browser
echo Widget Demo: Open frontend/widget/index.html in browser
echo.

python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
