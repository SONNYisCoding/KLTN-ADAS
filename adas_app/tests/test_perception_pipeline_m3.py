"""
Unit & End-to-End Integration Tests for Stage M3 (`adas_app/core/perception_pipeline.py` & `adas_app/main.py`).

Tests:
  1. `remap_cropped_depth_to_full_frame` (`Active Driving ROI Band` for `16:9` cameras) & `DepthTTCExtractor`
     temporal Kalman CV `2x2` closing-target trajectory (`SAFE -> CAUTION -> CRITICAL_BRAKE`).
  2. `ADASPerceptionPipeline` lock-free `ConfigSnapshot` hot-reload (`horizon_y_px`, `vehicle_width_m`)
     and `OnlineCameraCalibrator` (`Auto-FOE`) convergence to `100%` confidence.
  3. End-to-end live ONNX inference via `adas_app.main.run_headless_live_source` on contiguous real
     KITTI `Seq 0000` frames (`000034..000037`), verifying real multi-object 3D perception, `FrameRecord v1.0.0`
     JSONL output, HUD MP4 rendering, and geometric invariants (`H1` hood anchor & `H3a` synchronized clip).
"""

from __future__ import annotations

import json
import shutil
import tempfile
from pathlib import Path

import numpy as np
import pytest

import adas_app
from adas_app.core import (
    ADASConfigManager,
    ADASPerceptionPipeline,
    DepthTTCExtractor,
    FramePerceptionResult,
    remap_cropped_depth_to_full_frame,
)
from adas_app.core.adas_config_hud import DEFAULT_ADAS_YAML, yaml_to_adas_config_bridge
from adas_app.main import run_headless_live_source


def test_active_driving_roi_band_remapping_and_kalman_ttc() -> None:
    # 1. KITTI full-band (0..375) is a zero-copy identity
    d_kitti = np.full((154, 518), 16.5, dtype=np.float32)
    out_k = remap_cropped_depth_to_full_frame(d_kitti, 375, 1242, y_top=0, y_bottom=375)
    assert out_k.shape == (154, 518)
    assert np.allclose(out_k, 16.5)

    # 2. 1920x1080 cropped Active Driving ROI Band [260:880] remaps cleanly to full 16:9 aspect (291x518)
    d_band = np.linspace(45.0, 5.0, 154 * 518, dtype=np.float32).reshape(154, 518)
    out_1080p = remap_cropped_depth_to_full_frame(d_band, 1080, 1920, y_top=260, y_bottom=880)
    assert out_1080p.shape == (int(round(1080 * 518 / 1920)), 518)
    assert float(out_1080p[0, 259]) == 80.0  # Sky band above y_top=260
    assert 4.5 <= float(out_1080p[-1, 259]) <= 6.0  # Hood extension below y_bottom=880

    # 3. Temporal Kalman CV 2x2 TTC progression on an approaching vehicle (30m -> 9m at ~10 m/s closing speed)
    adas_cfg = yaml_to_adas_config_bridge(DEFAULT_ADAS_YAML)
    extractor = DepthTTCExtractor()
    risks = []
    dists = []
    for step in range(10):
        true_z = 26.0 - step * 2.0  # 26m down to 8m over 0.9s (v_rel ~ -20 m/s clamped by 6 m/s^2 accel bound)
        d_map = np.full((154, 518), true_z, dtype=np.float32)
        tracks = [
            {
                "track_id": 7,
                "class_id": 2,
                "class": "car",
                "bbox": [560, 185, 660, 265],
                "confidence": 0.92,
                "is_vehicle": True,
                "is_collision_target": True,
            }
        ]
        objs = extractor.extract_objects_3d(d_map, tracks, 1242, 375, timestamp_s=step * 0.1, adas_cfg=adas_cfg)
        assert len(objs) == 1
        dists.append(objs[0]["distance_m"])
        risks.append(objs[0]["risk_level"])

    assert dists[-1] < dists[0]
    assert "CAUTION" in risks or "CRITICAL_BRAKE" in risks


def test_zero_restart_hot_reload_and_online_foe_calibration() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        ypath = Path(tmp) / "adas_test.yaml"
        mgr = ADASConfigManager(yaml_path=ypath, debounce_s=0.05)
        pipe = ADASPerceptionPipeline(config_manager=mgr, fusion_only=True)
        try:
            pipe.warmup(num_iterations=2)
            rng = np.random.default_rng(11)
            frame = rng.integers(40, 200, size=(375, 1242, 3), dtype=np.uint8)
            d_map = np.broadcast_to(np.linspace(60.0, 4.5, 154, dtype=np.float32)[:, None], (154, 518)).copy()

            res0 = pipe.fuse_perception_step(frame, "seq_hr", 0, 0.0, d_map, [], {})
            assert abs(res0.road_context.horizon_y_px - 172.854) < 1e-2

            # Hot-reload horizon_y_px and vehicle_width_m without restarting pipeline
            mgr.update_values(
                {"mounting_extrinsics": {"horizon_y_px": 182.5}, "vehicle_kinematics": {"vehicle_width_m": 2.05}}
            )
            res1 = pipe.fuse_perception_step(frame, "seq_hr", 1, 0.1, d_map, [], {})
            assert abs(res1.road_context.horizon_y_px - 182.5) < 1e-2
            assert abs(pipe.clothoid_engine.cfg.lane_width_m - (2.05 + 2.0 * 0.19)) < 1e-4

            # Verify OnlineCameraCalibrator convergence from synthetic radial expansion rays around (612, 178)
            pipe.start_foe_calibration(target_samples=12)
            foe_true = np.array([612.0, 178.0], dtype=np.float32)
            pts0 = np.array(
                [[300.0, 260.0], [450.0, 290.0], [780.0, 285.0], [920.0, 255.0], [500.0, 330.0], [730.0, 335.0],
                 [350.0, 310.0], [880.0, 315.0], [410.0, 250.0], [820.0, 248.0], [540.0, 275.0], [690.0, 278.0]],
                dtype=np.float32,
            )
            pts1 = pts0 + 0.12 * (pts0 - foe_true[None, :])
            for _ in range(12):
                fx, hy, conf = pipe.foe_calibrator.update_from_flow(pts0, pts1, v_ego_mps=12.0, omega_rad_s=0.0)
            assert conf == 100.0
            assert abs(fx - 612.0) < 1.5 and abs(hy - 178.0) < 1.5
        finally:
            pipe.close()
            mgr.close()


def test_live_end_to_end_kitti_cyclist_sequence_and_headless_cli() -> None:
    yolo_onnx = adas_app.ONNX_DIR / "yolov10s_custom_640.onnx"
    depth_onnx = adas_app.ONNX_DIR / "depth_anything_v2_vits_154x518.onnx"
    lane_onnx = adas_app.ONNX_DIR / "ufldv2_culane_r18_320x1600.onnx"
    kitti_seq0 = adas_app.APP_ROOT.parent.parent / "KLTN_ADAS_ARTIFACT" / "KITTI_Tracking_Local" / "training" / "image_02" / "0000"
    if not (yolo_onnx.is_file() and depth_onnx.is_file() and lane_onnx.is_file() and kitti_seq0.is_dir()):
        pytest.skip("Requires staged v5.4 ONNX models and local KITTI Seq 0000 frames")

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        seq_dir = tmp_path / "0000"
        seq_dir.mkdir(parents=True, exist_ok=True)
        # Copy 4 contiguous real KITTI frames containing the in-lane cyclist (000034..000037)
        for f_id in (34, 35, 36, 37):
            src = kitti_seq0 / f"{f_id:06d}.png"
            assert src.is_file()
            shutil.copy2(str(src), str(seq_dir / src.name))

        out_jsonl = tmp_path / "live_e2e_frames.jsonl"
        out_mp4 = tmp_path / "live_e2e_hud.mp4"
        rc = run_headless_live_source(
            source_path=seq_dir,
            config_path=adas_app.CONFIGS_DIR / "profiles" / "kitti_p2_calibrated.yaml",
            out_jsonl_path=out_jsonl,
            out_mp4_path=out_mp4,
            warmup_iters=1,
        )
        assert rc == 0
        assert out_jsonl.is_file() and out_mp4.is_file() and out_mp4.stat().st_size > 4096

        lines = [l for l in out_jsonl.read_text(encoding="utf-8").splitlines() if l.strip()]
        assert len(lines) == 4
        for line in lines:
            rec = FramePerceptionResult.from_json_dict(json.loads(line))
            assert len(rec.objects_3d) >= 2
            # H1: Hood anchor locked to c_u = 609.56 px
            assert abs(float(rec.five_lane.lane_c_px[-1][0]) - 609.5593) <= 1.0
            # H3a: Synchronized L/C/R y-clip
            assert abs(rec.five_lane.lane_l_px[0][1] - rec.five_lane.lane_r_px[0][1]) <= 2
