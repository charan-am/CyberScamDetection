@echo off
rem AI CyberGuardian V3 - one-click local launcher.
rem
rem   run_v3.bat                 start Streamlit and open the browser
rem   run_v3.bat --with-api      also start the FastAPI service
rem   run_v3.bat --no-browser    do not open a browser
rem   run_v3.bat --port 8510     prefer a specific Streamlit port
rem   run_v3.bat --api-port 8010 prefer a specific API port
rem
rem The launcher picks free ports when none are given, waits until the servers
rem are genuinely healthy, and stops only the processes it started itself.

setlocal EnableExtensions
cd /d "%~dp0"
title AI CyberGuardian V3

if not exist "scripts\v3_launcher.py" (
  echo ERROR: scripts\v3_launcher.py was not found.
  echo Run this file from the repository root.
  echo.
  pause
  exit /b 1
)

set "PY_CMD="
if exist ".venv\Scripts\python.exe" set "PY_CMD=.venv\Scripts\python.exe"

if not defined PY_CMD (
  py -3.12 -c "import sys" >nul 2>&1
  if not errorlevel 1 set "PY_CMD=py -3.12"
)

if not defined PY_CMD (
  python -c "import sys" >nul 2>&1
  if not errorlevel 1 set "PY_CMD=python"
)

if not defined PY_CMD (
  echo ERROR: Python was not found.
  echo Install Python 3.12 and create the project environment:
  echo.
  echo   uv venv --python 3.12.16 .venv
  echo   .venv\Scripts\activate
  echo   uv pip install -r requirements.txt -r requirements-dev.txt
  echo   uv pip install -e .
  echo.
  pause
  exit /b 1
)

%PY_CMD% scripts\v3_launcher.py %*
set "LAUNCH_EXIT=%ERRORLEVEL%"

if not "%LAUNCH_EXIT%"=="0" (
  echo.
  echo The launcher exited with an error ^(code %LAUNCH_EXIT%^). Read the message above.
  echo.
  pause
)

endlocal & exit /b %LAUNCH_EXIT%
