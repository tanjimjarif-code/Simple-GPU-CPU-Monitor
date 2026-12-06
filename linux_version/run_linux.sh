#!/usr/bin/env bash
# Run the temperature monitor on Linux:  bash run_linux.sh   (add --overlay to start in overlay mode)
cd "$(dirname "$0")" || exit 1

if ! python3 -c "import tkinter" 2>/dev/null; then
    echo "Python's tkinter is missing. Install it first:"
    echo "  Debian/Ubuntu: sudo apt install python3-tk"
    echo "  Fedora:        sudo dnf install python3-tkinter"
    echo "  Arch:          sudo pacman -S tk"
    exit 1
fi

exec python3 main.py "$@"
