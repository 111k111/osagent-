@echo off
chcp 65001 >nul
title Task Operations Backend

cd /d "%~dp0"
set BACKEND_PORT=8000

for /f "tokens=5" %%p in ('netstat -ano ^| findstr /r /c:":%BACKEND_PORT% .*LISTENING"') do (
  echo [Backend] Port %BACKEND_PORT% is already in use by PID %%p.
  echo [Backend] Please close the existing process or change BACKEND_PORT in script.
  pause
  exit /b 1
)

start "Task Backend" cmd /k "cd /d \"%~dp0\" && python -m pip install -r requirements.txt && python -m uvicorn app.main:app --host 127.0.0.1 --port %BACKEND_PORT% --reload"
start "" cmd /c "timeout /t 4 >nul && start http://127.0.0.1:%BACKEND_PORT%/docs"
