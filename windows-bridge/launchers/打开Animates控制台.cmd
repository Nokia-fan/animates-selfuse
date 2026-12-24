@echo off
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0work\start_console.ps1"
if errorlevel 1 pause
