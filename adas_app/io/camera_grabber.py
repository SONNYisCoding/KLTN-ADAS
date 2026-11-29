"""
`adas_app/io/camera_grabber.py` — Multi-Source Asynchronous Frame Grabber & Auto-Reconnect Worker
=================================================================================================
Implements Section 3.1, 3.2, 4.1.1, and 4.1.2 of:
`/KLTN-ADAS/reference/DAC_TA_UNG_DUNG_ADAS_WINDOWS_VA_NVIDIA_JETSON.md`

Supported sources (`SourceConfig.source_type`):
  - `USB_CAMERA`: Windows (`CAP_DSHOW` / `CAP_MSMF`, `BUFFERSIZE=1`, `MJPG`) & NVIDIA Jetson
    (`GStreamer` hardware MJPEG `nvv4l2decoder` with V4L2 fallback).
  - `CSI_CAMERA`: NVIDIA Jetson Orin Nano (`nvarguscamerasrc` NVMM hardware pipeline).
  - `VIDEO_FILE`: `.mp4` / `.avi` / `.mkv` with optional FPS pacing, looping, and `pause()/resume()`.
  - `IMAGE_SEQUENCE`: Flat image folder or multi-sequence KITTI folder (`0000/`, `0001/`, ...)
    with optional `timestamps.txt` support and `pause()/resume()`.

Live camera resilience (`Section 3.2`):
  - If a live camera fails to deliver frames for `> read_timeout_s` (`0.50 s`), transitions to
    `AppLifecycleState.CAMERA_RECONNECTING` and retries reopening every `reconnect_interval_s` (`1.0 s`)
    without crashing the host application.
"""

from __future__ import annotations

from collections import deque
import platform
import threading
import time
from pathlib import Path
from typing import Callable, Deque, List, Optional, Tuple

import cv2
import numpy as np

from adas_app.core.contracts import AppLifecycleState, RawFramePacket, SourceConfig
from adas_app.core.latest_frame_slot import LatestFrameSlot
from adas_app.inference.trt_engine_builder import detect_jetson_board_model


def _safe_imread_bgr(path: Path) -> Optional[np.ndarray]:
    img = cv2.imread(str(path))
    if img is not None:
        return img
    try:
        from PIL import Image

        with Image.open(path) as pim:
            rgb = np.array(pim.convert("RGB"), dtype=np.uint8)
        return cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
    except Exception:
        return None


def _discover_sequence_entries(root: Path) -> List[Tuple[str, int, Path, Optional[float]]]:
    """Return `(sequence_name, frame_num, image_path, optional_timestamp_s)` across flat or multi-seq folders."""
    exts = {".png", ".jpg", ".jpeg", ".bmp"}
    entries: List[Tuple[str, int, Path, Optional[float]]] = []

    def _load_timestamps(folder: Path) -> List[float]:
        for cand in (folder / "timestamps.txt", folder.parent / f"{folder.name}.txt"):
            if cand.is_file():
                vals = []
                for ln in cand.read_text(encoding="utf-8", errors="ignore").splitlines():
                    s = ln.strip()
                    if not s:
                        continue
                    try:
                        vals.append(float(s.split()[-1]))
                    except ValueError:
                        continue
                if vals:
                    return vals
        return []

    subdirs = sorted(d for d in root.iterdir() if d.is_dir())
    has_seq_subdirs = bool(subdirs) and any(
        any(f.suffix.lower() in exts for f in sd.iterdir() if f.is_file()) for sd in subdirs
    )
    if has_seq_subdirs:
        for sd in subdirs:
            files = sorted(f for f in sd.iterdir() if f.is_file() and f.suffix.lower() in exts)
            ts_list = _load_timestamps(sd)
            for idx, fp in enumerate(files):
                f_num = int(fp.stem) if fp.stem.isdigit() else idx
                ts_v = ts_list[idx] if idx < len(ts_list) else None
                entries.append((sd.name, f_num, fp, ts_v))
    else:
        files = sorted(f for f in root.iterdir() if f.is_file() and f.suffix.lower() in exts)
        ts_list = _load_timestamps(root)
        seq_name = root.name or "seq0"
        for idx, fp in enumerate(files):
            f_num = int(fp.stem) if fp.stem.isdigit() else idx
            ts_v = ts_list[idx] if idx < len(ts_list) else None
            entries.append((seq_name, f_num, fp, ts_v))
    return entries


class CameraGrabberThread(threading.Thread):
    """High-priority I/O thread writing `RawFramePacket` atomically into `LatestFrameSlot` (`maxsize=1`)."""

    def __init__(
        self,
        source_config: SourceConfig,
        frame_slot: LatestFrameSlot,
        on_state_change: Optional[Callable[[AppLifecycleState, str], None]] = None,
        read_timeout_s: float = 0.50,
        reconnect_interval_s: float = 1.00,
        capture_factory: Optional[Callable[[SourceConfig], Optional[object]]] = None,
    ) -> None:
        super().__init__(name="CameraGrabberThread", daemon=True)
        self.source_config = source_config
        self.frame_slot = frame_slot
        self.on_state_change = on_state_change
        self.read_timeout_s = max(0.05, float(read_timeout_s))
        self.reconnect_interval_s = max(0.05, float(reconnect_interval_s))
        self._capture_factory = capture_factory

        self._stop_event = threading.Event()
        self._resume_event = threading.Event()
        self._resume_event.set()
        self._is_paused = False
        self._is_reconnecting = False
        self._fps_timestamps: Deque[float] = deque(maxlen=32)
        self._actual_resolution: Tuple[int, int] = (source_config.req_width, source_config.req_height)
        self._frames_emitted: int = 0

    @property
    def is_live_camera(self) -> bool:
        return self.source_config.source_type in ("USB_CAMERA", "CSI_CAMERA")

    @property
    def is_paused(self) -> bool:
        return self._is_paused

    @property
    def is_reconnecting(self) -> bool:
        return self._is_reconnecting

    @property
    def actual_resolution(self) -> Tuple[int, int]:
        return self._actual_resolution

    @property
    def frames_emitted(self) -> int:
        return self._frames_emitted

    def pause(self) -> None:
        """Pause playback (`VIDEO_FILE` and `IMAGE_SEQUENCE` only; forbidden for live cameras per Section 3.2)."""
        if self.is_live_camera:
            raise ValueError("PAUSE is forbidden in RUNNING_LIVE mode (USB_CAMERA / CSI_CAMERA).")
        if not self._is_paused:
            self._is_paused = True
            self._resume_event.clear()
            self._emit_state(AppLifecycleState.PAUSED, "Playback paused")

    def resume(self) -> None:
        """Resume paused replay playback."""
        if self._is_paused:
            self._is_paused = False
            self._resume_event.set()
            self._emit_state(AppLifecycleState.RUNNING_REPLAY, "Playback resumed")

    def stop(self) -> None:
        """Signal the grabber thread to terminate cleanly and unblock any paused/waiting consumers."""
        self._stop_event.set()
        self._resume_event.set()
        self.frame_slot.close()

    def _emit_state(self, state: AppLifecycleState, message: str) -> None:
        if self.on_state_change is not None:
            try:
                self.on_state_change(state, message)
            except Exception:
                pass

    def _update_fps_estimate(self, now_s: float) -> float:
        self._fps_timestamps.append(now_s)
        if len(self._fps_timestamps) < 2:
            return float(self.source_config.req_fps)
        span = self._fps_timestamps[-1] - self._fps_timestamps[0]
        if span <= 1e-4:
            return float(self.source_config.req_fps)
        return round((len(self._fps_timestamps) - 1) / span, 2)

    def _open_hardware_capture(self) -> Optional[object]:
        if self._capture_factory is not None:
            return self._capture_factory(self.source_config)

        cfg = self.source_config
        os_name = platform.system().lower()
        is_jetson = detect_jetson_board_model() is not None

        if cfg.source_type == "CSI_CAMERA":
            gst_pipe = cfg.build_jetson_csi_gstreamer_pipeline()
            cap = cv2.VideoCapture(gst_pipe, cv2.CAP_GSTREAMER)
            return cap if cap.isOpened() else None

        if cfg.source_type == "USB_CAMERA":
            cam_idx: object = int(cfg.uri_or_index) if str(cfg.uri_or_index).isdigit() else cfg.uri_or_index
            if is_jetson and cfg.capture_backend in ("AUTO", "GSTREAMER"):
                gst_usb = cfg.build_jetson_usb_mjpeg_gstreamer_pipeline()
                cap_gst = cv2.VideoCapture(gst_usb, cv2.CAP_GSTREAMER)
                if cap_gst.isOpened():
                    return cap_gst

            backends: List[Optional[int]] = []
            if os_name == "windows":
                if cfg.capture_backend == "DSHOW":
                    backends = [cv2.CAP_DSHOW]
                elif cfg.capture_backend == "MSMF":
                    backends = [cv2.CAP_MSMF]
                else:
                    backends = [cv2.CAP_DSHOW, cv2.CAP_MSMF, None]
            elif cfg.capture_backend == "GSTREAMER":
                backends = [cv2.CAP_GSTREAMER]
            else:
                backends = [getattr(cv2, "CAP_V4L2", None), None]

            for api in backends:
                cap = cv2.VideoCapture(cam_idx) if api is None else cv2.VideoCapture(cam_idx, api)
                if cap is not None and cap.isOpened():
                    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                    cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
                    cap.set(cv2.CAP_PROP_FRAME_WIDTH, float(cfg.req_width))
                    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, float(cfg.req_height))
                    cap.set(cv2.CAP_PROP_FPS, float(cfg.req_fps))
                    return cap
                if cap is not None:
                    cap.release()
            return None

        if cfg.source_type == "VIDEO_FILE":
            vpath = Path(cfg.uri_or_index)
            if not vpath.is_file():
                return None
            cap = cv2.VideoCapture(str(vpath))
            return cap if cap.isOpened() else None

        return None

    def run(self) -> None:
        if self.source_config.source_type == "IMAGE_SEQUENCE":
            self._run_image_sequence()
        elif self.source_config.source_type == "VIDEO_FILE":
            self._run_video_file()
        else:
            self._run_live_camera()

    def _run_live_camera(self) -> None:
        seq_name = f"live_cam{self.source_config.uri_or_index}"
        cap = self._open_hardware_capture()
        last_good_s = time.perf_counter()

        if cap is not None:
            self._is_reconnecting = False
            self._emit_state(AppLifecycleState.RUNNING_LIVE, f"Connected to {seq_name}")
        else:
            self._is_reconnecting = True
            self._emit_state(
                AppLifecycleState.CAMERA_RECONNECTING,
                "CAMERA SIGNAL LOST — RECONNECTING...",
            )

        try:
            while not self._stop_event.is_set():
                if cap is None:
                    if self._stop_event.wait(self.reconnect_interval_s):
                        break
                    cap = self._open_hardware_capture()
                    if cap is not None:
                        last_good_s = time.perf_counter()
                        self._is_reconnecting = False
                        self._emit_state(AppLifecycleState.RUNNING_LIVE, f"Reconnected to {seq_name}")
                    continue

                ok, frame_bgr = cap.read()
                now_s = time.perf_counter()
                if ok and frame_bgr is not None and frame_bgr.size > 0:
                    last_good_s = now_s
                    if self._is_reconnecting:
                        self._is_reconnecting = False
                        self._emit_state(AppLifecycleState.RUNNING_LIVE, f"Recovered {seq_name}")
                    h, w = frame_bgr.shape[:2]
                    self._actual_resolution = (w, h)
                    fps_est = self._update_fps_estimate(now_s)
                    pkt = RawFramePacket(
                        frame_id=self._frames_emitted,
                        sequence_name=seq_name,
                        timestamp_s=now_s,
                        frame_bgr=frame_bgr,
                        source_fps_est=fps_est,
                    )
                    self.frame_slot.put(pkt)
                    self._frames_emitted += 1
                else:
                    if (now_s - last_good_s) >= self.read_timeout_s:
                        if not self._is_reconnecting:
                            self._is_reconnecting = True
                            self._emit_state(
                                AppLifecycleState.CAMERA_RECONNECTING,
                                "CAMERA SIGNAL LOST — RECONNECTING...",
                            )
                        try:
                            cap.release()
                        except Exception:
                            pass
                        cap = None
                    else:
                        time.sleep(0.005)
        finally:
            if cap is not None:
                try:
                    cap.release()
                except Exception:
                    pass

    def _run_video_file(self) -> None:
        vpath = Path(self.source_config.uri_or_index)
        cap = self._open_hardware_capture()
        if cap is None:
            self.frame_slot.mark_eof()
            self._emit_state(AppLifecycleState.IDLE_READY, f"Could not open video: {vpath}")
            return

        vid_fps = float(cap.get(cv2.CAP_PROP_FPS) or self.source_config.req_fps)
        if vid_fps <= 1.0 or vid_fps > 240.0:
            vid_fps = float(self.source_config.req_fps)
        frame_period_s = 1.0 / vid_fps
        seq_name = vpath.stem or "video_replay"
        self._emit_state(AppLifecycleState.RUNNING_REPLAY, f"Playing {vpath.name}")

        try:
            next_tick_s = time.perf_counter()
            while not self._stop_event.is_set():
                self._resume_event.wait()
                if self._stop_event.is_set():
                    break

                ok, frame_bgr = cap.read()
                if not ok or frame_bgr is None:
                    if self.source_config.loop_playback:
                        cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                        next_tick_s = time.perf_counter()
                        continue
                    self.frame_slot.mark_eof()
                    self._emit_state(AppLifecycleState.IDLE_READY, f"Finished video {vpath.name}")
                    break

                now_s = time.perf_counter()
                h, w = frame_bgr.shape[:2]
                self._actual_resolution = (w, h)
                fps_est = self._update_fps_estimate(now_s)
                pkt = RawFramePacket(
                    frame_id=self._frames_emitted,
                    sequence_name=seq_name,
                    timestamp_s=round(self._frames_emitted * frame_period_s, 4),
                    frame_bgr=frame_bgr,
                    source_fps_est=fps_est,
                )
                self.frame_slot.put(pkt)
                self._frames_emitted += 1

                if self.source_config.realtime_playback:
                    next_tick_s += frame_period_s
                    rem = next_tick_s - time.perf_counter()
                    if rem > 0.001:
                        self._stop_event.wait(rem)
                    elif rem < -0.25:
                        next_tick_s = time.perf_counter()
        finally:
            try:
                cap.release()
            except Exception:
                pass

    def _run_image_sequence(self) -> None:
        root = Path(self.source_config.uri_or_index)
        if not root.is_dir():
            self.frame_slot.mark_eof()
            self._emit_state(AppLifecycleState.IDLE_READY, f"Image folder not found: {root}")
            return

        entries = _discover_sequence_entries(root)
        if not entries:
            self.frame_slot.mark_eof()
            self._emit_state(AppLifecycleState.IDLE_READY, f"Zero images in folder: {root}")
            return

        frame_period_s = 1.0 / max(1.0, float(self.source_config.req_fps))
        self._emit_state(AppLifecycleState.RUNNING_REPLAY, f"Replaying {len(entries)} frames from {root.name}")

        while not self._stop_event.is_set():
            next_tick_s = time.perf_counter()
            cur_seq = None
            seq_local_idx = 0
            for seq_name, f_num, img_p, opt_ts in entries:
                self._resume_event.wait()
                if self._stop_event.is_set():
                    return
                if seq_name != cur_seq:
                    cur_seq = seq_name
                    seq_local_idx = 0

                bgr = _safe_imread_bgr(img_p)
                if bgr is None:
                    continue
                now_s = time.perf_counter()
                h, w = bgr.shape[:2]
                self._actual_resolution = (w, h)
                fps_est = self._update_fps_estimate(now_s)
                ts_val = float(opt_ts) if opt_ts is not None else round(seq_local_idx * frame_period_s, 4)

                pkt = RawFramePacket(
                    frame_id=f_num,
                    sequence_name=seq_name,
                    timestamp_s=ts_val,
                    frame_bgr=bgr,
                    source_fps_est=fps_est,
                )
                self.frame_slot.put(pkt)
                self._frames_emitted += 1
                seq_local_idx += 1

                if self.source_config.realtime_playback:
                    next_tick_s += frame_period_s
                    rem = next_tick_s - time.perf_counter()
                    if rem > 0.001:
                        self._stop_event.wait(rem)
                    elif rem < -0.25:
                        next_tick_s = time.perf_counter()

            if not self.source_config.loop_playback:
                self.frame_slot.mark_eof()
                self._emit_state(AppLifecycleState.IDLE_READY, f"Completed image sequence {root.name}")
                break


__all__ = ["CameraGrabberThread"]
