@echo off
setlocal

set "ROOT=%~dp0"
set "BACKEND=%ROOT%backend"
set "FRONTEND=%ROOT%frontend"

echo =============================================
echo   CareerBoost AI - Starting App
echo =============================================

echo.
echo [1/2] Starting FastAPI Backend (port 8000)...
start "CareerBoost Backend" /d "%BACKEND%" cmd /k "set PYTHONIOENCODING=utf-8 && venv\Scripts\uvicorn main:app --host 0.0.0.0 --reload --port 8000"

timeout /t 3 /nobreak >nul

echo.
echo [2/2] Starting React Frontend (port 5173)...
start "CareerBoost Frontend" /d "%FRONTEND%" cmd /k "npm run dev"

timeout /t 3 /nobreak >nul

echo.
echo =============================================
echo   App is starting!
echo   Frontend: http://localhost:5173
echo   Backend:  http://localhost:8000
echo   API Docs: http://localhost:8000/docs
echo =============================================
echo.
echo Don't forget to add your Gemini API key in backend\.env!
pause
