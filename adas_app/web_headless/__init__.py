"""
`adas_app.web_headless` — Headless MJPEG & JSON Telemetry Stream Server for NVIDIA Jetson.
"""

from __future__ import annotations

from adas_app.web_headless.mjpeg_server import MJPEGStreamServer

__all__ = ["MJPEGStreamServer"]
