@echo off
cd /d "%~dp0"
if exist ".runtime\python\Scripts\python.exe" (
  ".runtime\python\Scripts\python.exe" installer\play.py
) else (
  call Install.cmd
)
