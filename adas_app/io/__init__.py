"""
`adas_app.io` — Asynchronous Multi-Source Camera Grabber, ISO Audio Alert Worker, Blackbox Session Recorder & Hardware Monitor.
"""

from __future__ import annotations

from adas_app.io.audio_alert_worker import (
    ALERT_COOLDOWNS_S,
    AudioAlertWorker,
    ensure_iso_alert_wav_assets,
)
from adas_app.io.camera_grabber import CameraGrabberThread
from adas_app.io.hardware_monitor import (
    HardwareMonitor,
    HardwareStatusSnapshot,
    read_jetson_gpu_load_pct,
    read_jetson_thermal_temp_c,
    read_system_ram_mb,
)
from adas_app.io.session_recorder import (
    REQUIRED_SESSION_FILES,
    SessionRecorderWorker,
    save_instant_snapshot,
    verify_session_bundle,
)

__all__ = [
    "ALERT_COOLDOWNS_S",
    "AudioAlertWorker",
    "CameraGrabberThread",
    "HardwareMonitor",
    "HardwareStatusSnapshot",
    "REQUIRED_SESSION_FILES",
    "SessionRecorderWorker",
    "ensure_iso_alert_wav_assets",
    "read_jetson_gpu_load_pct",
    "read_jetson_thermal_temp_c",
    "read_system_ram_mb",
    "save_instant_snapshot",
    "verify_session_bundle",
]
