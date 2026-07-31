@echo off
title Pipe Flow Engineering Tool
cd /d "%~dp0"
where python >nul 2>nul
if errorlevel 1 (
  echo Python is not installed or not available in PATH.
  echo Install Python 3.11 or newer from python.org and enable "Add Python to PATH".
  pause
  exit /b 1
)
python pipe_flow_tool.py
if errorlevel 1 pause
