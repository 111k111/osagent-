@echo off
chcp 65001 >nul
title Task Operations Frontend

set FRONTEND_PORT=5173

for /f "tokens=5" %%p in ('netstat -ano ^| findstr /r /c:":%FRONTEND_PORT% .*LISTENING"') do (
  echo [Frontend] Port %FRONTEND_PORT% is already in use by PID %%p.
  echo [Frontend] Please close the existing process or change FRONTEND_PORT in script.
  pause
  exit /b 1
)

start "Task Frontend" cmd /k "cd /d \"%~dp0frontend\" && npm.cmd install && npm.cmd run dev -- --host 127.0.0.1 --port %FRONTEND_PORT%"
start "" cmd /c "timeout /t 6 >nul && start http://127.0.0.1:%FRONTEND_PORT%"
