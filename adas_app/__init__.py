"""
KLTN-ADAS Live Application Package (`adas_app`)
===============================================
Self-contained, cross-platform real-time Only-Vision ADAS application for Windows x64
and NVIDIA Jetson (`Linux aarch64` / JetPack 6 Orin Nano).

All application configs, model folders, recordings, and authoritative shared core modules
(`adas_app/core/clothoid_depth_vo.py`, `adas_app/core/adas_config_hud.py`) live inside
`APP_ROOT` (`/KLTN-ADAS/adas_app/`) with zero external dependency on `../scripts` or
`../configs`.

When packaged via `PyInstaller --onedir` (`sys.frozen == True`), `resolve_app_root()`
automatically resolves to the directory containing `KLTN_ADAS.exe` so `configs/`,
`models/exported_onnx/`, `models/engine_cache/`, `recordings/`, and `assets/sounds/`
remain external and user-editable without rebuilding the executable.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Optional


def resolve_app_root(override_root: Optional[Path] = None) -> Path:
    """Resolve the self-contained application root across Python source and PyInstaller `--onedir`."""
    if override_root is not None:
        return Path(override_root).resolve()
    env_root = os.environ.get("KLTN_ADAS_APP_ROOT", "").strip()
    if env_root:
        return Path(env_root).resolve()
    if getattr(sys, "frozen", False) and getattr(sys, "executable", None):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


APP_ROOT: Path = resolve_app_root()
CONFIGS_DIR: Path = APP_ROOT / "configs"
MODELS_DIR: Path = APP_ROOT / "models"
ONNX_DIR: Path = MODELS_DIR / "exported_onnx"
ENGINE_CACHE_DIR: Path = MODELS_DIR / "engine_cache"
RECORDINGS_DIR: Path = APP_ROOT / "recordings"
ASSETS_DIR: Path = APP_ROOT / "assets"
SOUNDS_DIR: Path = ASSETS_DIR / "sounds"

__version__ = "1.0.0"
__all__ = [
    "APP_ROOT",
    "ASSETS_DIR",
    "CONFIGS_DIR",
    "ENGINE_CACHE_DIR",
    "MODELS_DIR",
    "ONNX_DIR",
    "RECORDINGS_DIR",
    "SOUNDS_DIR",
    "__version__",
    "resolve_app_root",
]
