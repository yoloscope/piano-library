@echo off
setlocal
cd /d "%~dp0"
where.exe pythonw.exe >nul 2>nul
if not errorlevel 1 (
    pythonw.exe -B -X utf8 "%~dp0tablet\connect.py"
    exit /b
)
where.exe py.exe >nul 2>nul
if not errorlevel 1 (
    py.exe -3 -B -X utf8 "%~dp0tablet\connect.py"
    if errorlevel 1 pause
    exit /b
)
echo Python 3 is required for this optional Wi-Fi feature.
echo You can also copy the .html file directly to your tablet.
pause

