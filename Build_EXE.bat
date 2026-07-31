@echo off
title Build Pipe Flow Engineering Tool EXE
cd /d "%~dp0"
where python >nul 2>nul
if errorlevel 1 (
  echo Python is not installed or not available in PATH.
  pause
  exit /b 1
)
python -m pip install --upgrade pyinstaller
python -m PyInstaller --noconfirm --clean --onefile --windowed --name PipeFlowEngineeringTool pipe_flow_tool.py
echo.
echo Build complete.
echo EXE location: %~dp0dist\PipeFlowEngineeringTool.exe
pause
