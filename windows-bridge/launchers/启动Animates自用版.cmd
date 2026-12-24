@echo off
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0work\start_mod.ps1"
set "launch_result=%errorlevel%"
if not "%launch_result%"=="0" (
    echo Startup verification failed. See work\mod_runtime logs.
    pause
)
exit /b %launch_result%


