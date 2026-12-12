@echo off
setlocal
chcp 65001 >nul
title Project 04 - Electricity Forecasting
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0Run_Project.ps1"
set "PROJECT_EXIT_CODE=%ERRORLEVEL%"
echo.
if not "%PROJECT_EXIT_CODE%"=="0" echo The project stopped. Read the error above before closing this window.
pause
exit /b %PROJECT_EXIT_CODE%
