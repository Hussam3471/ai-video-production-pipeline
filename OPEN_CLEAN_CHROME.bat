@echo off
chcp 65001 >nul
title Flow Science Studio - Clean Extension-Free Chrome
if not exist "%~dp0config\local_env.json" (
    powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup_laptop.ps1"
) else (
    powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "$cfg = Get-Content -Raw -LiteralPath '%~dp0config\local_env.json' | ConvertFrom-Json; & $cfg.python_bin '%~dp0scripts\ensure_clean_chrome.py'"
)
