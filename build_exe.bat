@echo off
rem Run run_temp_monitor.bat once first so .venv and libs exist. Then double-click this to build the exe.
net session >nul 2>&1
if %errorlevel% neq 0 (
    powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
    exit /b
)
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Run run_temp_monitor.bat first.
    pause
    exit /b 1
)
if not exist "libs\LibreHardwareMonitorLib.dll" (
    echo Run run_temp_monitor.bat first so the libs folder is created.
    pause
    exit /b 1
)

".venv\Scripts\python.exe" -m pip install pyinstaller
".venv\Scripts\python.exe" -m PyInstaller --noconfirm --onefile --noconsole --uac-admin --name TempMonitor --add-data "libs;libs" --collect-all pythonnet --collect-all clr_loader main.py
if errorlevel 1 (
    echo Build failed.
    pause
    exit /b 1
)
echo.
echo Done. Your app is dist\TempMonitor.exe
pause
