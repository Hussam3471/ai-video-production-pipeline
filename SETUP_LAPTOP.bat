@echo off
chcp 65001 >nul
title Flow Science Studio - One-Click Machine Setup
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup_laptop.ps1"
echo.
pause
