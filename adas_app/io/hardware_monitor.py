"""
`adas_app/io/hardware_monitor.py` — Cross-Platform GPU VRAM, Clock, Thermal & System RAM Monitor
================================================================================================
Implements Section 2 & Section 8.2 of `/KLTN-ADAS/reference/DAC_TA_UNG_DUNG_ADAS_WINDOWS_VA_NVIDIA_JETSON.md`:
  - NVIDIA Jetson (`Linux aarch64` / Orin Nano): reads thermal sensors directly from
    `/sys/devices/virtual/thermal/thermal_zone*/temp` (`GPU-therm` / `gpu-thermal` / `tj-thermal`)
    and GPU load from `/sys/devices/gpu.0/load` or `/sys/devices/platform/gpu.0/load`.
  - Windows / Linux NVIDIA dGPU: queries `pynvml` (if installed), `cudart` (`get_cuda_vram_usage_mb`),
    or `nvidia-smi` (`CREATE_NO_WINDOW` on Windows).
  - System RAM: reads `/proc/meminfo` on Linux or `GlobalMemoryStatusEx` via `ctypes` on Windows.
  - Zero mock metrics: returns `0.0` cleanly whenever a physical sensor is unavailable.
"""

from __future__ import annotations

import ctypes
from dataclasses import dataclass
import os
import platform
import shutil
import subprocess
import threading
import time
from pathlib import Path
from typing import List, Optional, Tuple

from adas_app.inference.trt_engine_builder import (
    detect_jetson_board_model,
    enumerate_dxgi_gpus,
    get_cuda_vram_usage_mb,
    preferred_dml_device_ids,
)

try:
    import pynvml as _pynvml
except ImportError:  # pragma: no cover
    _pynvml = None  # type: ignore


@dataclass(frozen=True)
class HardwareStatusSnapshot:
    timestamp_s: float = 0.0
    gpu_name: str = ""
    gpu_vram_used_mb: float = 0.0
    gpu_vram_total_mb: float = 0.0
    gpu_temp_c: float = 0.0
    gpu_clock_mhz: float = 0.0
    gpu_util_pct: float = 0.0
    sys_ram_used_mb: float = 0.0
    sys_ram_total_mb: float = 0.0
    is_jetson: bool = False


def read_jetson_thermal_temp_c(sysfs_root: Optional[Path] = None) -> float:
    """Read real GPU/SoC temperature (°C) from Linux/Jetson `/sys/devices/virtual/thermal/thermal_zone*`."""
    root = Path(sysfs_root) if sysfs_root is not None else Path("/sys/devices/virtual/thermal")
    if not root.is_dir():
        return 0.0

    preferred_Zone_tokens = ("gpu-therm", "gpu_therm", "gpu-thermal", "tj-thermal", "soc-thermal", "cpu-therm")
    readings: List[Tuple[int, float]] = []
    for zdir in sorted(root.glob("thermal_zone*")):
        temp_f = zdir / "temp"
        if not temp_f.is_file():
            continue
        try:
            raw_val = float(temp_f.read_text(encoding="utf-8", errors="ignore").strip())
        except Exception:
            continue
        # Linux/Jetson sysfs reports millidegrees Celsius (e.g. 54500 -> 54.5 C)
        temp_c = raw_val / 1000.0 if raw_val > 200.0 else raw_val
        if temp_c <= 0.0 or temp_c > 150.0:
            continue
        ztype = ""
        type_f = zdir / "type"
        if type_f.is_file():
            ztype = type_f.read_text(encoding="utf-8", errors="ignore").strip().lower()
        prio = 99
        for idx, tok in enumerate(preferred_Zone_tokens):
            if tok in ztype:
                prio = idx
                break
        readings.append((prio, round(temp_c, 1)))

    if not readings:
        return 0.0
    readings.sort(key=lambda item: (item[0], -item[1]))
    return readings[0][1]


def read_jetson_gpu_load_pct(sysfs_gpu_paths: Optional[List[Path]] = None) -> float:
    """Read NVIDIA Jetson integrated GPU utilization (`0..100%`) from `gpu.0/load` (scaled 0..1000)."""
    candidates = sysfs_gpu_paths or [
        Path("/sys/devices/gpu.0/load"),
        Path("/sys/devices/platform/gpu.0/load"),
        Path("/sys/devices/17000000.ga10b/load"),  # Orin GA10B iGPU
        Path("/sys/devices/platform/bus@0/17000000.gpu/load"),
    ]
    for p in candidates:
        if p.is_file():
            try:
                raw = float(p.read_text(encoding="utf-8", errors="ignore").strip())
                return round(min(100.0, max(0.0, raw / 10.0)), 1)
            except Exception:
                continue
    return 0.0


def read_system_ram_mb() -> Tuple[float, float]:
    """Return `(used_ram_mb, total_ram_mb)` on Windows or Linux."""
    os_name = platform.system().lower()
    if os_name == "windows":
        try:

            class _MEMORYSTATUSEX(ctypes.Structure):
                _fields_ = [
                    ("dwLength", ctypes.c_ulong),
                    ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong),
                    ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong),
                    ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("sullAvailExtendedVirtual", ctypes.c_ulonglong),
                ]

            stat = _MEMORYSTATUSEX()
            stat.dwLength = ctypes.sizeof(_MEMORYSTATUSEX)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat)):  # type: ignore[attr-defined]
                tot = stat.ullTotalPhys / (1024.0 * 1024.0)
                used = (stat.ullTotalPhys - stat.ullAvailPhys) / (1024.0 * 1024.0)
                return round(used, 1), round(tot, 1)
        except Exception:
            return 0.0, 0.0
    else:
        meminfo = Path("/proc/meminfo")
        if meminfo.is_file():
            try:
                kv = {}
                for ln in meminfo.read_text(encoding="utf-8", errors="ignore").splitlines():
                    parts = ln.split(":")
                    if len(parts) == 2:
                        num_s = parts[1].strip().split()[0]
                        kv[parts[0].strip()] = float(num_s)
                tot_kb = kv.get("MemTotal", 0.0)
                avail_kb = kv.get("MemAvailable", kv.get("MemFree", 0.0))
                if tot_kb > 0:
                    return round((tot_kb - avail_kb) / 1024.0, 1), round(tot_kb / 1024.0, 1)
            except Exception:
                pass
    return 0.0, 0.0


def _find_nvidia_smi_binary() -> Optional[str]:
    found = shutil.which("nvidia-smi")
    if found:
        return found
    if platform.system().lower() == "windows":
        for env_key, rel_parts in (
            ("SystemRoot", ("System32", "nvidia-smi.exe")),
            ("ProgramFiles", ("NVIDIA Corporation", "NVSMI", "nvidia-smi.exe")),
        ):
            base = os.environ.get(env_key)
            if base:
                cand = Path(base).joinpath(*rel_parts)
                if cand.is_file():
                    return str(cand)
        # Legacy Optimus / Windows Update DCH drivers place nvidia-smi.exe inside DriverStore\FileRepository\nv*
        sys_root = os.environ.get("SystemRoot")
        if sys_root:
            repo_dir = Path(sys_root) / "System32" / "DriverStore" / "FileRepository"
            if repo_dir.is_dir():
                try:
                    nv_smis = [
                        p
                        for d in repo_dir.glob("nv*")
                        if d.is_dir()
                        for p in (d / "nvidia-smi.exe",)
                        if p.is_file()
                    ]
                    if nv_smis:
                        nv_smis.sort(key=lambda p: p.stat().st_mtime, reverse=True)
                        return str(nv_smis[0])
                except Exception:
                    pass
    return None


class HardwareMonitor:
    """Low-overhead background hardware telemetry poller (`< 0.01 ms` lock-free snapshot reads)."""

    def __init__(self, poll_interval_s: float = 1.0) -> None:
        self.poll_interval_s = max(0.20, float(poll_interval_s))
        self._jetson_model = detect_jetson_board_model()
        self._nvidia_smi = _find_nvidia_smi_binary()
        self._nvml_handle: object = None
        self._init_nvml()
        self._dxgi_primary_name: str = ""
        self._dxgi_primary_vram_mb: float = 0.0
        dxgi_gpus = enumerate_dxgi_gpus()
        if dxgi_gpus:
            dml_order = preferred_dml_device_ids(dxgi_gpus)
            best_id = dml_order[0] if dml_order else int(dxgi_gpus[0]["device_id"])
            best_gpu = next((g for g in dxgi_gpus if int(g["device_id"]) == best_id), dxgi_gpus[0])
            self._dxgi_primary_name = str(best_gpu.get("name", ""))
            self._dxgi_primary_vram_mb = float(best_gpu.get("vram_total_mb", 0.0))

        self._stop_event = threading.Event()
        self._latest: HardwareStatusSnapshot = self.sample_once()
        self._worker: Optional[threading.Thread] = None

    def _init_nvml(self) -> None:
        if _pynvml is not None:
            try:
                _pynvml.nvmlInit()
                self._nvml_handle = _pynvml.nvmlDeviceGetHandleByIndex(0)
            except Exception:
                self._nvml_handle = None

    def start(self) -> None:
        if self._worker is None or not self._worker.is_alive():
            self._stop_event.clear()
            self._worker = threading.Thread(target=self._poll_loop, name="HardwareMonitor", daemon=True)
            self._worker.start()

    def stop(self) -> None:
        self._stop_event.set()
        if self._worker is not None:
            self._worker.join(timeout=1.5)
            self._worker = None

    def get_latest_telemetry(self) -> HardwareStatusSnapshot:
        """Lock-free atomic reference read (`< 0.01 ms`)."""
        return self._latest

    def sample_once(self) -> HardwareStatusSnapshot:
        now_s = time.perf_counter()
        ram_used, ram_tot = read_system_ram_mb()
        vram_used, vram_tot = get_cuda_vram_usage_mb()
        gpu_name = self._jetson_model or ""
        temp_c = 0.0
        clk_mhz = 0.0
        util_pct = 0.0

        if self._jetson_model is not None:
            temp_c = read_jetson_thermal_temp_c()
            util_pct = read_jetson_gpu_load_pct()
            if vram_tot <= 0.0:
                # Unified memory architecture on Jetson Orin Nano
                vram_used, vram_tot = ram_used, ram_tot
        elif self._nvml_handle is not None and _pynvml is not None:
            try:
                raw_name = _pynvml.nvmlDeviceGetName(self._nvml_handle)
                gpu_name = raw_name.decode("utf-8", errors="ignore") if isinstance(raw_name, bytes) else str(raw_name)
                mem = _pynvml.nvmlDeviceGetMemoryInfo(self._nvml_handle)
                vram_used = round(mem.used / (1024.0 * 1024.0), 1)
                vram_tot = round(mem.total / (1024.0 * 1024.0), 1)
                temp_c = float(_pynvml.nvmlDeviceGetTemperature(self._nvml_handle, _pynvml.NVML_TEMPERATURE_GPU))
                clk_mhz = float(_pynvml.nvmlDeviceGetClockInfo(self._nvml_handle, _pynvml.NVML_CLOCK_GRAPHICS))
                util = _pynvml.nvmlDeviceGetUtilizationRates(self._nvml_handle)
                util_pct = float(util.gpu)
            except Exception:
                pass
        elif self._nvidia_smi is not None:
            try:
                creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
                proc = subprocess.run(
                    [
                        self._nvidia_smi,
                        "--query-gpu=name,memory.used,memory.total,temperature.gpu,clocks.current.graphics,utilization.gpu",
                        "--format=csv,noheader,nounits",
                    ],
                    capture_output=True,
                    text=True,
                    timeout=1.2,
                    creationflags=creation_flags,
                )
                if proc.returncode == 0 and proc.stdout.strip():
                    first_line = proc.stdout.strip().splitlines()[0]
                    cols = [c.strip() for c in first_line.split(",")]
                    if len(cols) >= 6:
                        gpu_name = cols[0]
                        vram_used = float(cols[1]) if cols[1].replace(".", "", 1).isdigit() else vram_used
                        vram_tot = float(cols[2]) if cols[2].replace(".", "", 1).isdigit() else vram_tot
                        temp_c = float(cols[3]) if cols[3].replace(".", "", 1).isdigit() else 0.0
                        clk_mhz = float(cols[4]) if cols[4].replace(".", "", 1).isdigit() else 0.0
                        util_pct = float(cols[5]) if cols[5].replace(".", "", 1).isdigit() else 0.0
            except Exception:
                pass

        if not gpu_name and self._dxgi_primary_name:
            gpu_name = self._dxgi_primary_name
        if vram_tot <= 0.0 and self._dxgi_primary_vram_mb > 0.0:
            vram_tot = self._dxgi_primary_vram_mb

        snap = HardwareStatusSnapshot(
            timestamp_s=now_s,
            gpu_name=gpu_name,
            gpu_vram_used_mb=round(vram_used, 1),
            gpu_vram_total_mb=round(vram_tot, 1),
            gpu_temp_c=round(temp_c, 1),
            gpu_clock_mhz=round(clk_mhz, 1),
            gpu_util_pct=round(util_pct, 1),
            sys_ram_used_mb=ram_used,
            sys_ram_total_mb=ram_tot,
            is_jetson=self._jetson_model is not None,
        )
        self._latest = snap
        return snap

    def _poll_loop(self) -> None:
        while not self._stop_event.is_set():
            self.sample_once()
            if self._stop_event.wait(self.poll_interval_s):
                break


__all__ = [
    "HardwareMonitor",
    "HardwareStatusSnapshot",
    "read_jetson_gpu_load_pct",
    "read_jetson_thermal_temp_c",
    "read_system_ram_mb",
]
