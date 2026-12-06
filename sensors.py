"""Reads CPU and GPU temperatures on Windows.

CPU: LibreHardwareMonitor DLL through pythonnet (needs admin rights).
GPU: NVIDIA via NVML (no admin needed), falls back to LibreHardwareMonitor.
"""
from __future__ import annotations

import os
import sys
from dataclasses import dataclass, field


@dataclass
class Readings:
    cpu: float | None = None
    gpu: float | None = None
    notes: list[str] = field(default_factory=list)


def _base_dir() -> str:
    # Works both in VS Code and later inside a PyInstaller exe
    return getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))


class SensorReader:
    def __init__(self) -> None:
        self.computer = None
        self.nvml = None
        self.nvml_handle = None
        self.notes: list[str] = []
        self._init_lhm()
        self._init_nvml()

    # ---------- setup ----------
    def _init_lhm(self) -> None:
        try:
            import clr  # provided by pythonnet

            libs = os.path.join(_base_dir(), "libs")
            dll = os.path.join(libs, "LibreHardwareMonitorLib.dll")
            if not os.path.exists(dll):
                raise FileNotFoundError(f"Missing {dll}")
            sys.path.append(libs)
            clr.AddReference("LibreHardwareMonitorLib")
            from LibreHardwareMonitor.Hardware import Computer

            self.computer = Computer()
            self.computer.IsCpuEnabled = True
            self.computer.IsGpuEnabled = True
            self.computer.Open()
            self._write_dump()
        except Exception as exc:  # noqa: BLE001
            self.computer = None
            self.notes.append(f"CPU sensor unavailable: {exc}")

    def _write_dump(self) -> None:
        """Writes every sensor LibreHardwareMonitor can see to sensor_dump.txt (for troubleshooting)."""
        lines: list[str] = []

        def walk(hw, depth: int = 0) -> None:
            hw.Update()
            lines.append("  " * depth + f"[{hw.HardwareType}] {hw.Name}")
            for s in hw.Sensors:
                lines.append("  " * (depth + 1) + f"{s.SensorType} | {s.Name} | {s.Value}")
            for sub in hw.SubHardware:
                walk(sub, depth + 1)

        try:
            for hw in self.computer.Hardware:
                walk(hw)
            with open(os.path.join(os.getcwd(), "sensor_dump.txt"), "w", encoding="utf-8") as f:
                f.write("\n".join(lines))
        except Exception:  # noqa: BLE001
            pass

    def _init_nvml(self) -> None:
        try:
            import pynvml

            pynvml.nvmlInit()
            self.nvml = pynvml
            self.nvml_handle = pynvml.nvmlDeviceGetHandleByIndex(0)
        except Exception:  # noqa: BLE001
            self.nvml = None  # no NVIDIA GPU or driver; LHM may still cover it

    # ---------- reading ----------
    def _lhm_temps(self) -> tuple[float | None, float | None]:
        cpu_vals: list[tuple[str, float]] = []
        gpu_vals: list[tuple[str, float]] = []
        if self.computer is None:
            return None, None

        def walk(hw) -> None:
            hw.Update()
            htype = str(hw.HardwareType)
            for s in hw.Sensors:
                if str(s.SensorType) != "Temperature" or s.Value is None or float(s.Value) <= 0:
                    continue
                if htype == "Cpu":
                    cpu_vals.append((str(s.Name), float(s.Value)))
                elif htype.startswith("Gpu"):
                    gpu_vals.append((str(s.Name), float(s.Value)))
            for sub in hw.SubHardware:
                walk(sub)

        for hw in self.computer.Hardware:
            walk(hw)

        cpu = None
        if cpu_vals:
            preferred = [v for n, v in cpu_vals
                         if "package" in n.lower() or "tctl" in n.lower() or "tdie" in n.lower()]
            cpu = preferred[0] if preferred else max(v for _, v in cpu_vals)
        gpu = None
        if gpu_vals:
            core = [v for n, v in gpu_vals if n.lower() == "gpu core"]
            gpu = core[0] if core else max(v for _, v in gpu_vals)
        return cpu, gpu

    def read(self) -> Readings:
        cpu, gpu = self._lhm_temps()
        if self.nvml is not None:
            try:
                gpu = float(self.nvml.nvmlDeviceGetTemperature(
                    self.nvml_handle, self.nvml.NVML_TEMPERATURE_GPU))
            except Exception:  # noqa: BLE001
                pass
        msg = "No CPU temperature from the sensor driver (see sensor_dump.txt)"
        if cpu is None and self.computer is not None and msg not in self.notes:
            self.notes.append(msg)
        return Readings(cpu=cpu, gpu=gpu, notes=self.notes)

    def close(self) -> None:
        if self.computer is not None:
            self.computer.Close()
        if self.nvml is not None:
            try:
                self.nvml.nvmlShutdown()
            except Exception:  # noqa: BLE001
                pass
