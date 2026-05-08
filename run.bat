@echo off
setlocal
cd /d "%~dp0"
set "PYEXE=%~dp0.venv\Scripts\python.exe"
if exist "%PYEXE%" (
  "%PYEXE%" "%~dp0main.py" %*
) else (
  "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" "%~dp0main.py" %*
)
if errorlevel 1 (
  echo.
  echo Program exited with error.
  pause
)
