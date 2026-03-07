@echo off
setlocal EnableExtensions
cd /d "%~dp0"

set "PY_CMD="
for %%P in (
  "%LocalAppData%\Programs\Python\Python312\python.exe"
  "%LocalAppData%\Programs\Python\Python311\python.exe"
  "%LocalAppData%\Programs\Python\Python310\python.exe"
  "%LocalAppData%\Programs\Python\Python39\python.exe"
) do (
  if not defined PY_CMD if exist %%~P set "PY_CMD=%%~P"
)

if not defined PY_CMD (
  for /d %%D in ("%LocalAppData%\Programs\Python\Python*") do (
    if not defined PY_CMD if exist "%%~fD\python.exe" set "PY_CMD=%%~fD\python.exe"
  )
)

if not defined PY_CMD (
  python --version >nul 2>nul
  if not errorlevel 1 set "PY_CMD=python"
)

if not defined PY_CMD (
  py --version >nul 2>nul
  if not errorlevel 1 set "PY_CMD=py"
)

if not defined PY_CMD (
  echo [ERROR] Neither python nor py was found in PATH.
  echo Install Python or add it to PATH, then run again.
  pause
  exit /b 1
)

if not exist "app.py" (
  echo [ERROR] app.py was not found.
  pause
  exit /b 1
)

set "VENV_DIR=.venv"
set "VENV_PY=%VENV_DIR%\Scripts\python.exe"

if not exist "%VENV_PY%" (
  echo [INFO] Creating virtual environment...
  "%PY_CMD%" -m venv "%VENV_DIR%"
  if errorlevel 1 (
    echo [ERROR] Failed to create virtual environment.
    pause
    exit /b 1
  )
)

if exist "requirements.txt" (
  echo [INFO] Installing dependencies...
  "%VENV_PY%" -m pip install -r requirements.txt
  if errorlevel 1 (
    echo [ERROR] Failed to install dependencies.
    pause
    exit /b 1
  )
)

if not exist ".env" if exist ".env.example" (
  echo [INFO] Creating .env from .env.example...
  copy /y ".env.example" ".env" >nul
)

set "APP_HOST=127.0.0.1"
set "APP_PORT=5000"

echo [INFO] Launching browser: http://%APP_HOST%:%APP_PORT%/
start "" "http://%APP_HOST%:%APP_PORT%/"

echo [INFO] Starting chatbot server...
"%VENV_PY%" app.py
set "EXIT_CODE=%ERRORLEVEL%"

if not "%EXIT_CODE%"=="0" (
  echo [ERROR] app.py exited with code %EXIT_CODE%.
  pause
)

exit /b %EXIT_CODE%
