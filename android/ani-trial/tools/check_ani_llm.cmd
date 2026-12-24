@echo off
setlocal
chcp 65001 >nul
set "PYTHONUTF8=1"
set "TEMP=G:\animates\work\download_tmp"
set "TMP=%TEMP%"
"G:\animates\work\bridge_env\Scripts\python.exe" -B "%~dp0阿妮LLM检测.py"
pause
