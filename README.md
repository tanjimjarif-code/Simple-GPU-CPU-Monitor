# Simple GPU & CPU Monitor

A small Windows app that shows your CPU and GPU temperatures, with an optional always-on-top overlay.

- Green below 60 °C, amber 60-79 °C, red 80 °C and above
- Overlay mode: borderless, semi-transparent, always on top, draggable
- Works with AMD and NVIDIA GPUs

## Download (easiest)

1. Go to the [latest release](https://github.com/tanjimjarif-code/Simple-GPU-CPU-Monitor/releases/latest).
2. Download **TempMonitor.exe** and run it.
3. Click **Yes** on the administrator prompt. Admin rights are needed to read CPU sensors.

Windows SmartScreen or your antivirus may warn about the file because it is not code-signed and reads hardware sensors. If you prefer, build it from source (see below).

## Controls

- **Right-click** the window, or press **O**, to switch overlay mode on or off.
- **Drag** the window to move it while in overlay mode.

## CPU shows N/A or 0?

Some CPUs, especially recent AMD Ryzen chips, need a small sensor driver called **PawnIO** installed on Windows. Install it from [pawnio.eu](https://pawnio.eu), restart your PC, and run the app again. The app also writes a `sensor_dump.txt` file listing every sensor it can see, which helps with troubleshooting.

## Run from source

Requires Python 3 on Windows.

1. Download or clone this repository.
2. Double-click `run_temp_monitor.bat`. It asks for admin rights, creates a Python environment, installs dependencies, downloads LibreHardwareMonitor and starts the app.
3. To start directly in overlay mode, run it with `--overlay`.

## Build the exe yourself

After running `run_temp_monitor.bat` once, double-click `build_exe.bat`. The result is `dist\TempMonitor.exe`.

## Credits

Sensor readings come from [LibreHardwareMonitor](https://github.com/LibreHardwareMonitor/LibreHardwareMonitor), licensed under MPL 2.0.
