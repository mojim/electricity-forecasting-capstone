@echo off
setlocal
chcp 65001 >nul
title Project 04 - Live Progress
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0Run_Project.ps1" -StatusOnly
echo.
pause
