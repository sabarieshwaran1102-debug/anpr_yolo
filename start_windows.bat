@echo off
echo Starting ANPR Backend...
start "ANPR Backend" cmd /k "cd /d %~dp0backend && python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload"
timeout /t 3 /nobreak >nul
echo Starting ANPR Frontend...
start "ANPR Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"
echo.
echo Backend:  http://localhost:8000
echo Frontend: http://localhost:3000
echo Docs:     http://localhost:8000/api/docs
pause
