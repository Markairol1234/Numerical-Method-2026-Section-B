@echo off
setlocal
cd /d "%~dp0"

set "PYTHON=.venv\Scripts\python.exe"
if not exist "%PYTHON%" (
    python -m venv .venv
    if errorlevel 1 goto :local_runtime
)

rem Windows Application Control can block Qt DLLs when this project is under OneDrive.
rem Keep the source and generated outputs here, but fall back to a machine-local venv.
"%PYTHON%" -c "from PyQt6 import QtWidgets" >nul 2>&1
if not errorlevel 1 goto :install

:local_runtime
set "RUNTIME_ROOT=%LOCALAPPDATA%\Forth_Bridge_Project"
set "PYTHON=%RUNTIME_ROOT%\.venv\Scripts\python.exe"
if not exist "%PYTHON%" (
    if not exist "%RUNTIME_ROOT%" mkdir "%RUNTIME_ROOT%"
    python -m venv "%RUNTIME_ROOT%\.venv"
    if errorlevel 1 goto :error
)

:install
"%PYTHON%" -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 goto :error

"%PYTHON%" bridge_app.py %*
exit /b %errorlevel%

:error
echo Project setup or launch failed. Check the error above.
pause
exit /b 1
