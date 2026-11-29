"""
Unit & Integration Tests for Stage M4 (`adas_app/io/`).

Tests:
  1. `CameraGrabberThread`: `IMAGE_SEQUENCE` (with `timestamps.txt`), `VIDEO_FILE` (`pause/resume`),
     `USB_CAMERA` `pause()` prohibition, and live dropout -> `CAMERA_RECONNECTING` -> `RUNNING_LIVE` recovery.
  2. `AudioAlertWorker`: Pure-NumPy 16-bit 44.1 kHz `.wav` synthesis, `FCW_CRITICAL > FCW_CAUTION > LDW_WARNING`
     priority preemption, exact cooldown enforcement (`0.80 s / 1.80 s / 2.50 s`), open-intersection LDW
     suppression, and hard auto-silence when `is_ego_stationary == True` or `camera_reconnecting == True`.
  3. `SessionRecorderWorker` & `save_instant_snapshot`: Asynchronous blackbox session export of all 5 required
     files + cryptographic `SHA256SUMS.txt` verification (Gate 9).
  4. `HardwareMonitor`: Host system RAM polling & NVIDIA Jetson Orin Nano `sysfs` thermal/GPU-load parsing.
"""

from __future__ import annotations

import csv
import json
import tempfile
import time
import wave
from pathlib import Path
from typing import List, Optional, Tuple

import cv2
import numpy as np
import pytest

from adas_app.core.adas_config_hud import DEFAULT_ADAS_YAML
from adas_app.core.contracts import (
    AppLifecycleState,
    FCWStatusRecord,
    FramePerceptionResult,
    LDWStatusRecord,
    RoadContextRecord,
    SourceConfig,
    TimingBreakdownRecord,
)
from adas_app.core.latest_frame_slot import LatestFrameSlot
from adas_app.io import (
    AudioAlertWorker,
    CameraGrabberThread,
    HardwareMonitor,
    REQUIRED_SESSION_FILES,
    SessionRecorderWorker,
    ensure_iso_alert_wav_assets,
    read_jetson_gpu_load_pct,
    read_jetson_thermal_temp_c,
    save_instant_snapshot,
    verify_session_bundle,
)


def _make_sample_result(
    frame_idx: int = 0,
    fcw_risk: str = "SAFE",
    ldw_alert: bool = False,
    is_stationary: bool = False,
    is_intersection: bool = False,
) -> FramePerceptionResult:
    return FramePerceptionResult(
        sequence="test_seq",
        frame_idx=frame_idx,
        frame_id=f"test_seq_{frame_idx:06d}",
        timestamp_s=round(frame_idx * 0.1, 4),
        fcw=FCWStatusRecord(
            alert=fcw_risk in ("CAUTION", "CRITICAL_BRAKE"),
            risk_level=fcw_risk,
            lead_track_id=1 if fcw_risk != "SAFE" else None,
            lead_distance_m=9.5 if fcw_risk != "SAFE" else None,
            lead_ttc_s=1.45 if fcw_risk == "CRITICAL_BRAKE" else (2.30 if fcw_risk == "CAUTION" else None),
        ),
        ldw=LDWStatusRecord(
            lateral_offset_meters=0.78 if ldw_alert else 0.05,
            alert=ldw_alert,
            status="WARNING_RIGHT" if ldw_alert else "SAFE",
        ),
        road_context=RoadContextRecord(
            is_ego_stationary=is_stationary,
            ego_motion_state="STATIONARY" if is_stationary else "MOVING",
            is_intersection_open=is_intersection,
            v_ego_mps=0.0 if is_stationary else 11.2,
        ),
        timing_ms=TimingBreakdownRecord(det=3.5, byt=1.1, dep=6.8, ttc=0.9, lan=8.4, fus=5.8, vo_cpu=4.9, total_ai=26.5, ui=1.4),
    )


def test_camera_grabber_image_seq_video_pause_and_live_reconnect() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        tdir = Path(tmp)
        seq_dir = tdir / "seq_imgs"
        seq_dir.mkdir()
        for i in range(5):
            img = np.full((240, 320, 3), 20 + i * 30, dtype=np.uint8)
            cv2.imwrite(str(seq_dir / f"{i:06d}.png"), img)
        (seq_dir / "timestamps.txt").write_text("0.00\n0.10\n0.22\n0.33\n0.45\n", encoding="utf-8")

        # 1. Image sequence fast replay with timestamps.txt
        slot_seq = LatestFrameSlot()
        states_seq: List[AppLifecycleState] = []
        grab_seq = CameraGrabberThread(
            SourceConfig(source_type="IMAGE_SEQUENCE", uri_or_index=str(seq_dir), req_width=320, req_height=240, realtime_playback=False),
            slot_seq,
            on_state_change=lambda st, _: states_seq.append(st),
        )
        grab_seq.start()
        grab_seq.join(timeout=3.0)
        assert grab_seq.frames_emitted == 5
        assert AppLifecycleState.RUNNING_REPLAY in states_seq
        assert states_seq[-1] == AppLifecycleState.IDLE_READY
        last_pkt = slot_seq.peek_last()
        assert last_pkt is not None and abs(last_pkt.timestamp_s - 0.45) < 1e-4

        # 2. Video file playback + PAUSE / RESUME
        mp4_p = tdir / "clip.mp4"
        vw = cv2.VideoWriter(str(mp4_p), cv2.VideoWriter_fourcc(*"mp4v"), 25.0, (320, 240))
        for i in range(8):
            vw.write(np.full((240, 320, 3), 40 + i * 15, dtype=np.uint8))
        vw.release()

        slot_vid = LatestFrameSlot()
        states_vid: List[AppLifecycleState] = []
        grab_vid = CameraGrabberThread(
            SourceConfig(source_type="VIDEO_FILE", uri_or_index=str(mp4_p), req_width=320, req_height=240, realtime_playback=True),
            slot_vid,
            on_state_change=lambda st, _: states_vid.append(st),
        )
        grab_vid.start()
        time.sleep(0.08)
        grab_vid.pause()
        assert grab_vid.is_paused is True
        cnt_paused = grab_vid.frames_emitted
        time.sleep(0.10)
        assert grab_vid.frames_emitted <= cnt_paused + 1
        grab_vid.resume()
        grab_vid.join(timeout=3.0)
        assert grab_vid.frames_emitted == 8
        assert AppLifecycleState.PAUSED in states_vid

        # 3. Live USB_CAMERA: PAUSE forbidden + automatic CAMERA_RECONNECTING recovery
        class _DropAndRecoverCam:
            def __init__(self, mode: str) -> None:
                self.mode = mode
                self.count = 0
                self.released = False

            def read(self) -> Tuple[bool, Optional[np.ndarray]]:
                self.count += 1
                if self.mode == "good_then_drop":
                    if self.count <= 3:
                        time.sleep(0.01)
                        return True, np.zeros((240, 320, 3), dtype=np.uint8)
                    time.sleep(0.02)
                    return False, None
                time.sleep(0.01)
                return True, np.full((240, 320, 3), 99, dtype=np.uint8)

            def release(self) -> None:
                self.released = True

        open_calls = {"n": 0}

        def _fake_factory(_cfg: SourceConfig) -> Optional[object]:
            open_calls["n"] += 1
            if open_calls["n"] == 1:
                return _DropAndRecoverCam("good_then_drop")
            if open_calls["n"] == 2:
                return None  # Still unplugged on first retry
            return _DropAndRecoverCam("recovered")

        slot_live = LatestFrameSlot()
        states_live: List[AppLifecycleState] = []
        grab_live = CameraGrabberThread(
            SourceConfig(source_type="USB_CAMERA", uri_or_index="0", req_width=320, req_height=240),
            slot_live,
            on_state_change=lambda st, _: states_live.append(st),
            read_timeout_s=0.08,
            reconnect_interval_s=0.08,
            capture_factory=_fake_factory,
        )
        with pytest.raises(ValueError, match="forbidden"):
            grab_live.pause()

        grab_live.start()
        deadline = time.perf_counter() + 2.5
        while time.perf_counter() < deadline:
            if states_live.count(AppLifecycleState.RUNNING_LIVE) >= 2:
                break
            time.sleep(0.03)
        grab_live.stop()
        grab_live.join(timeout=1.5)

        assert AppLifecycleState.CAMERA_RECONNECTING in states_live
        assert states_live[0] == AppLifecycleState.RUNNING_LIVE
        assert states_live[-1] == AppLifecycleState.RUNNING_LIVE


def test_audio_alert_worker_wav_synthesis_priority_cooldown_and_stationary_silence() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        sdir = Path(tmp) / "sounds"
        wavs = ensure_iso_alert_wav_assets(sdir)
        assert set(wavs.keys()) == {"FCW_CRITICAL", "FCW_CAUTION", "LDW_WARNING"}

        for key, wp in wavs.items():
            assert wp.is_file() and wp.stat().st_size > 4096
            with wave.open(str(wp), "rb") as wf:
                assert wf.getnchannels() == 1
                assert wf.getsampwidth() == 2
                assert wf.getframerate() == 44100
                samples = np.frombuffer(wf.readframes(wf.getnframes()), dtype="<i2")
                assert int(np.max(np.abs(samples))) > 8000, f"Silent WAV generated for {key}"

        played_events: List[str] = []
        worker = AudioAlertWorker(sounds_dir=sdir, enabled=True, player_override=lambda k, _p: played_events.append(k))
        try:
            # 1. Stationary lock: even CRITICAL_BRAKE must stay completely silent when ego is stationary!
            assert worker.evaluate_and_trigger(_make_sample_result(fcw_risk="CRITICAL_BRAKE", is_stationary=True), now_s=10.0) is None

            # 2. LDW suppressed at open intersection
            assert worker.evaluate_and_trigger(_make_sample_result(ldw_alert=True, is_intersection=True), now_s=10.2) is None

            # 3. Simultaneous CAUTION + LDW -> FCW_CAUTION wins (Priority 2 > Priority 3)
            ev1 = worker.evaluate_and_trigger(_make_sample_result(fcw_risk="CAUTION", ldw_alert=True), now_s=11.0)
            assert ev1 == "FCW_CAUTION"
            # Within 1.80s cooldown of FCW_CAUTION, neither FCW_CAUTION nor LDW_WARNING may fire
            assert worker.evaluate_and_trigger(_make_sample_result(fcw_risk="CAUTION"), now_s=12.0) is None
            assert worker.evaluate_and_trigger(_make_sample_result(ldw_alert=True), now_s=12.1) is None

            # 4. Escalation to FCW_CRITICAL preempts immediately even during FCW_CAUTION's cooldown!
            ev2 = worker.evaluate_and_trigger(_make_sample_result(fcw_risk="CRITICAL_BRAKE"), now_s=12.2)
            assert ev2 == "FCW_CRITICAL"
            assert worker.evaluate_and_trigger(_make_sample_result(fcw_risk="CRITICAL_BRAKE"), now_s=12.6) is None
            assert worker.evaluate_and_trigger(_make_sample_result(fcw_risk="CRITICAL_BRAKE"), now_s=13.05) == "FCW_CRITICAL"
            time.sleep(0.08)
            assert "FCW_CRITICAL" in played_events
            assert [ev for _, ev in worker.play_history] == ["FCW_CAUTION", "FCW_CRITICAL", "FCW_CRITICAL"]

            # 5. Camera reconnecting & mute lock
            worker.set_camera_reconnecting(True)
            assert worker.evaluate_and_trigger(_make_sample_result(fcw_risk="CRITICAL_BRAKE"), now_s=15.0) is None
            worker.set_camera_reconnecting(False)
            worker.set_enabled(False)
            assert worker.evaluate_and_trigger(_make_sample_result(fcw_risk="CRITICAL_BRAKE"), now_s=16.0) is None
        finally:
            worker.close()


def test_session_recorder_blackbox_5_files_sha256_and_instant_snapshot() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        rec_root = Path(tmp) / "recordings"
        recorder = SessionRecorderWorker(recordings_root=rec_root)
        sdir = recorder.start_recording(DEFAULT_ADAS_YAML, fps_nominal=20.0)
        assert recorder.is_recording is True

        for f_idx in range(6):
            hud_img = np.full((375, 1242, 3), 30 + f_idx * 10, dtype=np.uint8)
            res = _make_sample_result(frame_idx=f_idx, fcw_risk="CAUTION" if f_idx == 3 else "SAFE")
            assert recorder.enqueue_frame(hud_img, res) is True

        final_dir = recorder.stop_recording()
        assert final_dir == sdir
        assert recorder.is_recording is False
        assert recorder.frames_written == 6 and recorder.frames_dropped == 0

        ok_bundle, bundle_errs = verify_session_bundle(sdir)
        assert ok_bundle is True, f"Blackbox bundle failed verification: {bundle_errs}"
        for req_f in REQUIRED_SESSION_FILES:
            assert (sdir / req_f).is_file()

        with open(sdir / "per_frame_latency.csv", encoding="utf-8") as cf:
            rows = list(csv.DictReader(cf))
        assert len(rows) == 6
        assert rows[3]["fcw_risk"] == "CAUTION"

        manifest = json.loads((sdir / "session_manifest.json").read_text(encoding="utf-8"))
        assert manifest["frames_written"] == 6
        assert manifest["mean_total_ai_ms"] == 26.5

        # Instant snapshot shortcut (`S`)
        snap_png, snap_json = save_instant_snapshot(
            np.full((375, 1242, 3), 80, dtype=np.uint8),
            _make_sample_result(frame_idx=42),
            recordings_dir=rec_root,
        )
        assert snap_png.is_file() and snap_json.is_file()


def test_hardware_monitor_host_ram_and_jetson_sysfs_thermal_parsing() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        fake_sysfs = Path(tmp) / "thermal"
        z0 = fake_sysfs / "thermal_zone0"
        z1 = fake_sysfs / "thermal_zone1"
        z0.mkdir(parents=True)
        z1.mkdir(parents=True)
        (z0 / "type").write_text("CPU-therm\n", encoding="utf-8")
        (z0 / "temp").write_text("51200\n", encoding="utf-8")
        (z1 / "type").write_text("GPU-therm\n", encoding="utf-8")
        (z1 / "temp").write_text("56500\n", encoding="utf-8")

        assert read_jetson_thermal_temp_c(fake_sysfs) == 56.5

        load_file = Path(tmp) / "gpu_load"
        load_file.write_text("742\n", encoding="utf-8")
        assert read_jetson_gpu_load_pct([load_file]) == 74.2

    mon = HardwareMonitor(poll_interval_s=0.20)
    mon.start()
    try:
        time.sleep(0.25)
        snap = mon.get_latest_telemetry()
        assert snap.sys_ram_total_mb > 256.0
        assert 0.0 <= snap.sys_ram_used_mb <= snap.sys_ram_total_mb
    finally:
        mon.stop()
