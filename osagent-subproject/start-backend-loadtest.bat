@echo off
chcp 65001 >nul
title Task Operations Backend LoadTest

cd /d "%~dp0"
set BACKEND_PORT=8000
set BACKEND_WORKERS=4

for /f "tokens=5" %%p in ('netstat -ano ^| findstr /r /c:":%BACKEND_PORT% .*LISTENING"') do (
  echo [Backend] Port %BACKEND_PORT% is already in use by PID %%p.
  echo [Backend] Stop that process before load testing.
  pause
  exit /b 1
)

echo [Backend] Starting load-test mode on port %BACKEND_PORT% with %BACKEND_WORKERS% workers...
python -m uvicorn app.main:app --host 127.0.0.1 --port %BACKEND_PORT% --workers %BACKEND_WORKERS%

pause
