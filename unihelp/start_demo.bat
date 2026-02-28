@echo off
echo Opening UniHelp Demo Pages...
echo.

REM Start backend in background
start "UniHelp Backend" cmd /c "cd /d %~dp0 && start_backend.bat"

REM Wait for backend to start
timeout /t 5 /nobreak >nul

REM Open browser windows
start "" "http://localhost:8000/docs"
start "" "%~dp0frontend\admin\index.html"
start "" "%~dp0frontend\widget\index.html"

echo.
echo UniHelp is starting...
echo - API Docs: http://localhost:8000/docs
echo - Admin Dashboard: frontend/admin/index.html
echo - Widget Demo: frontend/widget/index.html
echo.
echo Press any key to exit...
pause >nul
