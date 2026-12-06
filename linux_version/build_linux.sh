#!/usr/bin/env bash
# Build a single Linux executable:  bash build_linux.sh
# Run it on Linux (the result only works on Linux). Output: dist/TempMonitor
cd "$(dirname "$0")" || exit 1

if ! python3 -c "import tkinter" 2>/dev/null; then
    echo "Python's tkinter is missing (Debian/Ubuntu: sudo apt install python3-tk)."
    exit 1
fi

python3 -m venv .venv-build || { echo "Could not create a venv (Debian/Ubuntu: sudo apt install python3-venv)."; exit 1; }
.venv-build/bin/python -m pip install --upgrade pip pyinstaller || exit 1
.venv-build/bin/python -m PyInstaller --noconfirm --onefile --windowed --name TempMonitor main.py || exit 1

chmod +x dist/TempMonitor
echo
echo "Done. Your app is dist/TempMonitor"
