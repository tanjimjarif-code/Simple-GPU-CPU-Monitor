"""Reads CPU and GPU temperatures on Linux.

CPU and AMD/Nouveau GPU: kernel hwmon files in /sys/class/hwmon (no root needed).
NVIDIA GPU: NVML (pip package nvidia-ml-py, optional) or the nvidia-smi command.
"""
from __future__ import annotations

import glob
import os
import shutil
import subprocess
from dataclasses import dataclass, field

HWMON = "/sys/class/hwmon"


@dataclass
class Readings:
    cpu: float | None = None
    gpu: float | None = None
    notes: list[str] = field(default_factory=list)


CPU_CHIPS = ["k10temp", "zenpower", "coretemp", "cpu_thermal", "acpitz"]
CPU_PREFER = ["tctl", "tdie", "package"]
GPU_CHIPS = ["amdgpu", "radeon", "nouveau"]
GPU_PREFER = ["edge"]


def _read_text(path: str) -> str | None:
    try:
        with open(path, encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return None


def _hwmon_temps() -> dict[str, list[tuple[str, float]]]:
    chips: dict[str, list[tuple[str, float]]] = {}
    for d in sorted(glob.glob(os.path.join(HWMON, "hwmon*"))):
        name = _read_text(os.path.join(d, "name")) or os.path.basename(d)
        for f in sorted(glob.glob(os.path.join(d, "temp*_input"))):
            raw = _read_text(f)
            if raw is None:
                continue
            try:
                value = int(raw) / 1000.0  # kernel reports millidegrees C
            except ValueError:
                continue
            if value <= 0:
                continue
            label = _read_text(f.replace("_input", "_label")) or os.path.basename(f)
            chips.setdefault(name, []).append((label, value))
    return chips


def _pick(chips: dict[str, list[tuple[str, float]]],
          names: list[str], prefer: list[str]) -> float | None:
    for name in names:
        vals = chips.get(name)
        if not vals:
            continue
        for key in prefer:
            for label, value in vals:
                if key in label.lower():
                    return value
        return max(v for _, v in vals)
    return None


class SensorReader:
    def __init__(self) -> None:
        self.notes: list[str] = []
        self.nvml = None
        self.nvml_handle = None
        self.nvidia_smi = shutil.which("nvidia-smi")
        if not os.path.isdir(HWMON):
            self.notes.append("/sys/class/hwmon not found: no sensor access on this system")
        try:
            import pynvml

            pynvml.nvmlInit()
            self.nvml = pynvml
            self.nvml_handle = pynvml.nvmlDeviceGetHandleByIndex(0)
        except Exception:  # noqa: BLE001
            self.nvml = None  # optional: only for NVIDIA cards

    def _nvidia_temp(self) -> float | None:
        if self.nvml is not None:
            try:
                return float(self.nvml.nvmlDeviceGetTemperature(
                    self.nvml_handle, self.nvml.NVML_TEMPERATURE_GPU))
            except Exception:  # noqa: BLE001
                return None
        if self.nvidia_smi:
            try:
                out = subprocess.run(
                    [self.nvidia_smi, "--query-gpu=temperature.gpu",
                     "--format=csv,noheader,nounits"],
                    capture_output=True, text=True, timeout=2, check=True)
                return float(out.stdout.strip().splitlines()[0])
            except Exception:  # noqa: BLE001
                return None
        return None

    def read(self) -> Readings:
        chips = _hwmon_temps()
        cpu = _pick(chips, CPU_CHIPS, CPU_PREFER)
        gpu = _pick(chips, GPU_CHIPS, GPU_PREFER)
        if gpu is None:
            gpu = self._nvidia_temp()

        msg = "No CPU temperature found. Load your CPU sensor module (k10temp / coretemp)."
        if cpu is None and os.path.isdir(HWMON) and msg not in self.notes:
            self.notes.append(msg)
        return Readings(cpu=cpu, gpu=gpu, notes=self.notes)

    def close(self) -> None:
        if self.nvml is not None:
            try:
                self.nvml.nvmlShutdown()
            except Exception:  # noqa: BLE001
                pass
