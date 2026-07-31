
# Pipe Flow Engineering Tool for Windows

A standalone Windows desktop application for preliminary pipe-flow calculations and visualisation.

## Features

- Interactive Windows GUI built with Python Tkinter
- Animated tank–pump–valve–vessel flow diagram
- Pipe sizes from 1/2 inch to 80 inch
- Schedule selection
- Velocity, Reynolds number and flow-regime calculation
- Darcy–Weisbach pressure-loss calculation
- Pump head and power estimate
- Design assessment and warnings
- Full eight-phase piping project programme
- Save/open project files
- CSV export
- Optional Windows EXE packaging

## Run directly on Windows

1. Install Python 3.11 or newer.
2. Extract the ZIP.
3. Double-click `Run_PipeFlow_Tool.bat`.

No third-party Python package is required for normal use.

## Build a Windows EXE

1. Double-click `Build_EXE.bat`.
2. The script installs PyInstaller if required.
3. The executable will be created under:
   `dist\PipeFlowEngineeringTool.exe`

## Engineering disclaimer

This tool is intended for learning, conceptual design and preliminary screening.
Final engineering must use verified ASME dimensions, project specifications,
fluid-property data, NPSH analysis, transient/surge analysis, piping stress analysis,
material selection and the applicable piping code.
