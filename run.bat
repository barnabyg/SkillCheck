@echo off
setlocal

set "VENV_ACTIVATE=%~dp0.venv\Scripts\activate.bat"

if not exist "%VENV_ACTIVATE%" (
  echo Virtual environment activation script not found: "%VENV_ACTIVATE%"
  exit /b 1
)

call "%VENV_ACTIVATE%"
if errorlevel 1 (
  echo Failed to activate virtual environment.
  exit /b 1
)

uvicorn app.main:app --reload
