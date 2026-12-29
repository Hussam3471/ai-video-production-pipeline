@echo off
chcp 65001 >nul
title Flow Science Studio
cd /d "%~dp0"

echo ====================================================================
echo   Flow Science Studio v4 - AI Video Production Pipeline
echo ====================================================================
echo.
if not exist "%~dp0config\local_env.json" (
  echo [First-time setup] Configuring this machine and launching the clean Studio Chrome...
  echo.
  call "%~dp0SETUP_LAPTOP.bat"
) else (
  echo Launching the clean, extension-free Studio Chrome...
  echo.
  call "%~dp0OPEN_CLEAN_CHROME.bat"
)
