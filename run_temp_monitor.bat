@echo off
rem Double-click this file. It asks for admin rights, sets everything up once, then starts the app.
net session >nul 2>&1
if %errorlevel% neq 0 (
    powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -ArgumentList '%*' -Verb RunAs"
    exit /b
)
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Creating Python environment...
    python -m venv .venv
)
if not exist ".venv\Scripts\python.exe" (
    py -3 -m venv .venv
)
if not exist ".venv\Scripts\python.exe" (
    echo Could not create the Python environment. Is Python installed?
    pause
    exit /b 1
)

".venv\Scripts\python.exe" -c "import clr" >nul 2>&1
if errorlevel 1 (
    echo Installing packages...
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 (
        echo Package install failed.
        pause
        exit /b 1
    )
)

if not exist "libs\LibreHardwareMonitorLib.dll" (
    echo Downloading LibreHardwareMonitor...
    powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0get_libs.ps1"
    if errorlevel 1 (
        echo Download failed. Download LibreHardwareMonitor manually and copy all its DLL files into the libs folder.
        pause
        exit /b 1
    )
)

".venv\Scripts\python.exe" main.py %*
if errorlevel 1 pause
