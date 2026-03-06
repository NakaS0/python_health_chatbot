@echo off
setlocal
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
  exit /b 1
)

"%PY_CMD%" app.py
exit /b %ERRORLEVEL%
