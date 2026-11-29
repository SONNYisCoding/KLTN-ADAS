"""
`adas_app/web_headless/mjpeg_server.py` — Lightweight Headless MJPEG & Telemetry HTTP Server
============================================================================================
Implements Section 2 (`web_headless/mjpeg_server.py`) of:
`/KLTN-ADAS/reference/DAC_TA_UNG_DUNG_ADAS_WINDOWS_VA_NVIDIA_JETSON.md`

Built on Python's standard `http.server.ThreadingHTTPServer` (zero external web dependencies)
so headless NVIDIA Jetson Orin Nano deployments can stream live HUD video (`/stream.mjpg`)
and `FrameRecord v1.0.0` JSON telemetry (`/status.json`) over Wi-Fi / Ethernet.
"""

from __future__ import annotations

from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import threading
import time
from typing import Any, Dict, Optional, Tuple

import cv2
import numpy as np


_DASHBOARD_HTML = """<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8"/>
<title>KLTN-ADAS Headless Telemetry</title>
<style>
  body { background:#0F141C; color:#F1F5F9; font-family:sans-serif; margin:0; padding:16px; text-align:center; }
  h2 { color:#38BDF8; margin:4px 0 12px 0; }
  img { max-width:96vw; max-height:80vh; border:2px solid #2A3648; border-radius:8px; background:#18202C; }
  pre { max-width:960px; margin:12px auto; padding:10px; background:#18202C; border:1px solid #2A3648; border-radius:6px; text-align:left; font-size:12px; overflow-x:auto; }
</style>
</head>
<body>
  <h2>KLTN-ADAS — Luồng Quan Sát Trực Tuyến (Headless Jetson / Windows)</h2>
  <img src="/stream.mjpg" alt="Live ADAS MJPEG Stream"/>
  <pre id="st">Đang kết nối telemetry...</pre>
  <script>
    setInterval(async () => {
      try {
        const r = await fetch('/status.json');
        const d = await r.json();
        document.getElementById('st').textContent = JSON.stringify(d.summary || d, null, 2);
      } catch (e) {}
    }, 500);
  </script>
</body>
</html>
"""


class MJPEGStreamServer:
    """Thread-safe non-blocking MJPEG (`/stream.mjpg`) + JSON (`/status.json`) server."""

    def __init__(self, host: str = "127.0.0.1", port: int = 8080, jpeg_quality: int = 82) -> None:
        self.host = str(host)
        self.req_port = int(port)
        self.jpeg_quality = max(40, min(95, int(jpeg_quality)))
        self._cond = threading.Condition(threading.Lock())
        self._latest_jpeg: Optional[bytes] = None
        self._frame_seq: int = 0
        self._latest_status: Dict[str, Any] = {"status": "IDLE", "frame_seq": 0}
        self._closed = False
        self._httpd: Optional[ThreadingHTTPServer] = None
        self._thread: Optional[threading.Thread] = None

    @property
    def server_address(self) -> Tuple[str, int]:
        if self._httpd is not None:
            addr = self._httpd.server_address
            return str(addr[0]), int(addr[1])
        return self.host, self.req_port

    def publish_frame(self, hud_bgr: np.ndarray, status_dict: Optional[Dict[str, Any]] = None) -> None:
        ok, enc = cv2.imencode(".jpg", hud_bgr, [int(cv2.IMWRITE_JPEG_QUALITY), self.jpeg_quality])
        if not ok:
            return
        jpg_bytes = enc.tobytes()
        with self._cond:
            self._latest_jpeg = jpg_bytes
            self._frame_seq += 1
            if status_dict is not None:
                self._latest_status = {
                    "frame_seq": self._frame_seq,
                    "timestamp_s": round(time.time(), 3),
                    "summary": {
                        "frame_id": status_dict.get("frame_id"),
                        "fcw": status_dict.get("fcw"),
                        "ldw": status_dict.get("ldw"),
                        "timing_ms": status_dict.get("timing_ms"),
                    },
                }
            self._cond.notify_all()

    def wait_next_jpeg(self, last_seq: int, timeout_s: float = 0.50) -> Tuple[Optional[bytes], int]:
        with self._cond:
            if self._frame_seq == last_seq and not self._closed:
                self._cond.wait(timeout=timeout_s)
            return self._latest_jpeg, self._frame_seq

    def get_status_bytes(self) -> bytes:
        with self._cond:
            return json.dumps(self._latest_status, ensure_ascii=False).encode("utf-8")

    def start(self) -> Tuple[str, int]:
        outer = self

        class _Handler(BaseHTTPRequestHandler):
            def log_message(self, _format: str, *_args: object) -> None:
                return  # Silence per-frame console spam

            def do_GET(self) -> None:  # noqa: N802
                path = self.path.split("?", 1)[0]
                if path in ("/", "/index.html"):
                    body = _DASHBOARD_HTML.encode("utf-8")
                    self.send_response(HTTPStatus.OK)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                    return

                if path == "/status.json":
                    body = outer.get_status_bytes()
                    self.send_response(HTTPStatus.OK)
                    self.send_header("Content-Type", "application/json; charset=utf-8")
                    self.send_header("Cache-Control", "no-cache")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                    return

                if path == "/stream.mjpg":
                    self.send_response(HTTPStatus.OK)
                    self.send_header("Age", "0")
                    self.send_header("Cache-Control", "no-cache, private")
                    self.send_header("Pragma", "no-cache")
                    self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=frame")
                    self.end_headers()
                    seq = 0
                    try:
                        while not outer._closed:
                            jpg, seq_new = outer.wait_next_jpeg(seq, timeout_s=0.40)
                            if outer._closed:
                                break
                            if jpg is None or seq_new == seq:
                                continue
                            seq = seq_new
                            header = (
                                b"--frame\r\nContent-Type: image/jpeg\r\nContent-Length: "
                                + str(len(jpg)).encode("ascii")
                                + b"\r\n\r\n"
                            )
                            self.wfile.write(header)
                            self.wfile.write(jpg)
                            self.wfile.write(b"\r\n")
                            self.wfile.flush()
                    except (BrokenPipeError, ConnectionResetError, OSError):
                        return
                    return

                self.send_error(HTTPStatus.NOT_FOUND, "Not Found")

        self._closed = False
        self._httpd = ThreadingHTTPServer((self.host, self.req_port), _Handler)
        self._httpd.daemon_threads = True
        self._thread = threading.Thread(target=self._httpd.serve_forever, name="MJPEGStreamServer", daemon=True)
        self._thread.start()
        return self.server_address

    def stop(self) -> None:
        with self._cond:
            self._closed = True
            self._cond.notify_all()
        if self._httpd is not None:
            self._httpd.shutdown()
            self._httpd.server_close()
            self._httpd = None
        if self._thread is not None:
            self._thread.join(timeout=1.5)
            self._thread = None


__all__ = ["MJPEGStreamServer"]
