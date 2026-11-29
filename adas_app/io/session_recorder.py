"""
`adas_app/io/session_recorder.py` — Asynchronous Blackbox Session Recorder & Instant Snapshot Exporter
======================================================================================================
Implements Section 4.2.2, Section 5.5 (`R` & `S` shortcuts), and Gate 9 of:
`/KLTN-ADAS/reference/DAC_TA_UNG_DUNG_ADAS_WINDOWS_VA_NVIDIA_JETSON.md`

Every completed `REC` session directory (`session_YYYYMMDD_HHMMSS/`) produces 5 deliverables + `SHA256SUMS.txt`:
  1. `hud_recording.mp4`             : HUD-composited video stream.
  2. `pipeline_replay_frames.jsonl`  : Canonical `FrameRecord v1.0.0` per frame.
  3. `per_frame_latency.csv`         : Per-frame latency breakdown + `ui_ms` + `gpu_vram_mb` + `gpu_temp_c`.
  4. `active_adas_config.yaml`       : Exact 6-block YAML snapshot active at recording start.
  5. `session_manifest.json`         : Run metadata, hardware profile, latency summary (`mean / p95`).
  +  `SHA256SUMS.txt`                : Cryptographic integrity manifest covering all 5 session files.
"""

from __future__ import annotations

import csv
from datetime import datetime, timezone
import json
import queue
import threading
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np

import adas_app
from adas_app.core.adas_config_hud import save_adas_yaml
from adas_app.core.contracts import FramePerceptionResult
from adas_app.inference.onnx_exporter import sha256_full
from adas_app.inference.trt_engine_builder import detect_host_hardware_profile


REQUIRED_SESSION_FILES: Tuple[str, ...] = (
    "hud_recording.mp4",
    "pipeline_replay_frames.jsonl",
    "per_frame_latency.csv",
    "active_adas_config.yaml",
    "session_manifest.json",
)


def save_instant_snapshot(
    hud_frame_bgr: np.ndarray,
    result: FramePerceptionResult,
    recordings_dir: Optional[Path] = None,
) -> Tuple[Path, Path]:
    """Save an instant `.png` + `.json` frame snapshot (`S` keyboard shortcut, Section 5.5)."""
    base_dir = (Path(recordings_dir) if recordings_dir is not None else adas_app.RECORDINGS_DIR) / "snapshots"
    base_dir.mkdir(parents=True, exist_ok=True)
    ts_tag = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    stem = f"snap_{ts_tag}_f{int(result.frame_idx):06d}"
    png_path = base_dir / f"{stem}.png"
    json_path = base_dir / f"{stem}.json"

    cv2.imwrite(str(png_path), np.ascontiguousarray(hud_frame_bgr))
    tmp_j = json_path.with_suffix(".json.tmp")
    tmp_j.write_text(
        json.dumps(result.to_json_dict(include_raw_lanes=False), indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    tmp_j.replace(json_path)
    return png_path, json_path


def verify_session_bundle(session_dir: Path) -> Tuple[bool, List[str]]:
    """Verify all 5 required blackbox files + `SHA256SUMS.txt` integrity in `session_dir` (Gate 9)."""
    session_dir = Path(session_dir)
    errors: List[str] = []
    for fname in REQUIRED_SESSION_FILES:
        p = session_dir / fname
        if not p.is_file() or p.stat().st_size == 0:
            errors.append(f"Missing or empty deliverable: {fname}")

    sha_p = session_dir / "SHA256SUMS.txt"
    if not sha_p.is_file():
        errors.append("Missing SHA256SUMS.txt")
        return False, errors

    recorded_hashes: Dict[str, str] = {}
    for line in sha_p.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if not s:
            continue
        parts = s.split()
        if len(parts) >= 2:
            recorded_hashes[parts[-1].lstrip("*")] = parts[0].lower()

    for fname in REQUIRED_SESSION_FILES:
        if fname not in recorded_hashes:
            errors.append(f"SHA256SUMS.txt missing entry for {fname}")
            continue
        fpath = session_dir / fname
        if fpath.is_file():
            actual = sha256_full(fpath).lower()
            if actual != recorded_hashes[fname]:
                errors.append(f"SHA256 mismatch on {fname}")
    return (len(errors) == 0), errors


class SessionRecorderWorker:
    """Non-blocking background blackbox recorder (`MP4 + JSONL + CSV + YAML + Manifest + SHA256SUMS`)."""

    def __init__(
        self,
        recordings_root: Optional[Path] = None,
        max_queue_frames: int = 90,
    ) -> None:
        self.recordings_root = Path(recordings_root) if recordings_root is not None else adas_app.RECORDINGS_DIR
        self.max_queue_frames = max(8, int(max_queue_frames))
        self._lock = threading.Lock()
        self._is_recording = False
        self._session_dir: Optional[Path] = None
        self._queue: Optional["queue.Queue[Optional[Tuple[np.ndarray, Dict[str, Any]]]]"] = None
        self._worker: Optional[threading.Thread] = None
        self._frames_written = 0
        self._frames_dropped = 0
        self._fps_nominal = 30.0
        self._started_utc = ""
        self._active_yaml_copy: Dict[str, Any] = {}

    @property
    def is_recording(self) -> bool:
        return self._is_recording

    @property
    def current_session_dir(self) -> Optional[Path]:
        return self._session_dir

    @property
    def frames_written(self) -> int:
        return self._frames_written

    @property
    def frames_dropped(self) -> int:
        return self._frames_dropped

    def start_recording(
        self,
        active_yaml_dict: Dict[str, Any],
        fps_nominal: float = 30.0,
        session_name: Optional[str] = None,
    ) -> Path:
        with self._lock:
            if self._is_recording:
                assert self._session_dir is not None
                return self._session_dir

            now_local = datetime.now()
            self._started_utc = datetime.now(timezone.utc).isoformat()
            folder_name = session_name or f"session_{now_local.strftime('%Y%m%d_%H%M%S')}"
            sdir = self.recordings_root / folder_name
            suffix_idx = 1
            while sdir.exists():
                sdir = self.recordings_root / f"{folder_name}_{suffix_idx}"
                suffix_idx += 1
            sdir.mkdir(parents=True, exist_ok=True)

            self._session_dir = sdir
            self._fps_nominal = max(1.0, min(120.0, float(fps_nominal)))
            self._active_yaml_copy = json.loads(json.dumps(active_yaml_dict))
            save_adas_yaml(self._active_yaml_copy, sdir / "active_adas_config.yaml")

            self._frames_written = 0
            self._frames_dropped = 0
            self._queue = queue.Queue(maxsize=self.max_queue_frames)
            self._is_recording = True
            self._worker = threading.Thread(
                target=self._writer_loop,
                args=(sdir, self._queue, self._fps_nominal),
                name="SessionRecorderWorker",
                daemon=True,
            )
            self._worker.start()
            return sdir

    def enqueue_frame(self, hud_frame_bgr: np.ndarray, result: FramePerceptionResult) -> bool:
        """Non-blocking frame submission (`< 0.3 ms` copy). Drops frame only if disk queue is saturated."""
        if not self._is_recording or self._queue is None:
            return False
        frame_copy = np.array(hud_frame_bgr, dtype=np.uint8, copy=True)
        rec_dict = result.to_json_dict(include_raw_lanes=False)
        try:
            self._queue.put_nowait((frame_copy, rec_dict))
            return True
        except queue.Full:
            self._frames_dropped += 1
            return False

    def stop_recording(self) -> Optional[Path]:
        """Flush queued frames, close MP4/JSONL/CSV, and write `session_manifest.json` + `SHA256SUMS.txt`."""
        with self._lock:
            if not self._is_recording:
                return self._session_dir
            self._is_recording = False
            q = self._queue
            w = self._worker
            sdir = self._session_dir

        if q is not None:
            q.put(None)
        if w is not None:
            w.join(timeout=15.0)
        return sdir

    def _writer_loop(
        self,
        sdir: Path,
        q: "queue.Queue[Optional[Tuple[np.ndarray, Dict[str, Any]]]]",
        fps_nom: float,
    ) -> None:
        mp4_path = sdir / "hud_recording.mp4"
        jsonl_path = sdir / "pipeline_replay_frames.jsonl"
        csv_path = sdir / "per_frame_latency.csv"
        manifest_path = sdir / "session_manifest.json"
        sha_path = sdir / "SHA256SUMS.txt"

        writer: Optional[cv2.VideoWriter] = None
        total_ai_samples: List[float] = []
        active_backend_seen = "unknown"

        csv_headers = [
            "frame_idx",
            "sequence",
            "timestamp_s",
            "det_ms",
            "byt_ms",
            "dep_ms",
            "ttc_ms",
            "lan_ms",
            "fus_ms",
            "vo_cpu_ms",
            "total_ai_ms",
            "ui_ms",
            "gpu_vram_mb",
            "gpu_temp_c",
            "fcw_risk",
            "ldw_status",
        ]

        try:
            with open(jsonl_path, "w", encoding="utf-8") as jf, open(csv_path, "w", newline="", encoding="utf-8") as cf:
                cw = csv.writer(cf)
                cw.writerow(csv_headers)

                while True:
                    item = q.get()
                    if item is None:
                        break
                    hud_bgr, rec = item
                    h, w = hud_bgr.shape[:2]
                    if writer is None:
                        writer = cv2.VideoWriter(
                            str(mp4_path),
                            cv2.VideoWriter_fourcc(*"mp4v"),
                            fps_nom,
                            (w, h),
                        )
                    writer.write(hud_bgr)
                    jf.write(json.dumps(rec, ensure_ascii=False) + "\n")

                    tm = rec.get("timing_ms", {})
                    hw = rec.get("hardware_telemetry", {})
                    tot_ai = float(tm.get("total_ai", 0.0))
                    total_ai_samples.append(tot_ai)
                    active_backend_seen = str(rec.get("active_backend", active_backend_seen))

                    cw.writerow(
                        [
                            rec.get("frame_idx", 0),
                            rec.get("sequence", ""),
                            rec.get("timestamp_s", 0.0),
                            tm.get("det", 0.0),
                            tm.get("byt", 0.0),
                            tm.get("dep", 0.0),
                            tm.get("ttc", 0.0),
                            tm.get("lan", 0.0),
                            tm.get("fus", 0.0),
                            tm.get("vo_cpu", 0.0),
                            tot_ai,
                            tm.get("ui", 0.0),
                            hw.get("gpu_vram_mb", 0.0),
                            hw.get("gpu_temp_c", 0.0),
                            rec.get("fcw", {}).get("risk_level", "SAFE"),
                            rec.get("ldw", {}).get("status", "SAFE"),
                        ]
                    )
                    self._frames_written += 1
        finally:
            if writer is not None:
                writer.release()
            elif not mp4_path.is_file():
                # Ensure valid minimal MP4 exists even if REC was stopped after 0 frames
                blank = np.zeros((375, 1242, 3), dtype=np.uint8)
                vw = cv2.VideoWriter(str(mp4_path), cv2.VideoWriter_fourcc(*"mp4v"), fps_nom, (1242, 375))
                vw.write(blank)
                vw.release()

            mean_ai = round(float(np.mean(total_ai_samples)), 3) if total_ai_samples else 0.0
            p95_ai = round(float(np.percentile(total_ai_samples, 95)), 3) if total_ai_samples else 0.0
            manifest = {
                "schema_version": "1.0.0",
                "app_version": adas_app.__version__,
                "session_name": sdir.name,
                "started_utc": self._started_utc,
                "stopped_utc": datetime.now(timezone.utc).isoformat(),
                "frames_written": int(self._frames_written),
                "frames_dropped": int(self._frames_dropped),
                "fps_nominal": round(fps_nom, 2),
                "active_backend": active_backend_seen,
                "mean_total_ai_ms": mean_ai,
                "p95_total_ai_ms": p95_ai,
                "profile_name": str(self._active_yaml_copy.get("profile_name", "custom")),
                "hardware_profile": detect_host_hardware_profile(),
            }
            manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

            sha_lines = []
            for fname in REQUIRED_SESSION_FILES:
                fp = sdir / fname
                if fp.is_file():
                    sha_lines.append(f"{sha256_full(fp)}  {fname}")
            sha_path.write_text("\n".join(sha_lines) + "\n", encoding="utf-8")


__all__ = [
    "REQUIRED_SESSION_FILES",
    "SessionRecorderWorker",
    "save_instant_snapshot",
    "verify_session_bundle",
]
