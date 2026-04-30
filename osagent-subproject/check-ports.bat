@echo off
chcp 65001 >nul
title Task Operations Port Checker

set BACKEND_PORT=8000
set FRONTEND_PORT=5173

echo Checking ports...
echo.

set BACKEND_USED=0
for /f "tokens=5" %%p in ('netstat -ano ^| findstr /r /c:":%BACKEND_PORT% .*LISTENING"') do (
  set BACKEND_USED=1
  echo [USED] Backend port %BACKEND_PORT% by PID %%p
)
if %BACKEND_USED%==0 echo [FREE] Backend port %BACKEND_PORT%

set FRONTEND_USED=0
for /f "tokens=5" %%p in ('netstat -ano ^| findstr /r /c:":%FRONTEND_PORT% .*LISTENING"') do (
  set FRONTEND_USED=1
  echo [USED] Frontend port %FRONTEND_PORT% by PID %%p
)
if %FRONTEND_USED%==0 echo [FREE] Frontend port %FRONTEND_PORT%

echo.
echo Done.
pause
