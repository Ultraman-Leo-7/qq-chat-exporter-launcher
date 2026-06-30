@echo off
chcp 65001 >nul
set PYTHONUTF8=1
cd /d "%~dp0"

title QCE Launcher

where py >nul 2>nul
if %errorlevel%==0 (
    py -3 "%~dp0qce_auto_login.py"
    goto end
)

where python >nul 2>nul
if %errorlevel%==0 (
    python "%~dp0qce_auto_login.py"
    goto end
)

echo [ERROR] Python not found. Install Python and check "Add python.exe to PATH".
echo         Download: https://www.python.org/downloads/

:end
echo.
pause