@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  echo Python 3 is required. Install official Python using winget?
  choice /C YN /M "Install Python"
  if errorlevel 2 exit /b 1
  winget install --exact --id Python.Python.3.14 --source winget
  echo Reopen Install.cmd after Python installation finishes.
  pause
  exit /b 0
)
py -3 installer\play.py
if errorlevel 1 pause
