"""
KLTN-ADAS Live Application Package (`adas_app`)
===============================================
Self-contained, cross-platform real-time Only-Vision ADAS application for Windows x64
and NVIDIA Jetson (`Linux aarch64` / JetPack 6 Orin Nano).

All application configs, model folders, recordings, and authoritative shared core modules
(`adas_app/core/clothoid_depth_vo.py`, `adas_app/core/adas_config_hud.py`) live inside
`APP_ROOT` (`/KLTN-ADAS/adas_app/`) with zero external dependency on `../scripts` or
`../configs`.
"""

from __future__ import annotations

from pathlib import Path

APP_ROOT: Path = Path(__file__).resolve().parent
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
    "MODELS_DIR",
    "ONNX_DIR",
    "ENGINE_CACHE_DIR",
    "RECORDINGS_DIR",
    "SOUNDS_DIR",
    "__version__",
]
