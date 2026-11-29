"""
Unit tests for `adas_app/core/contracts.py` and `adas_app/core/config_manager.py` (Stage M1).
"""

from __future__ import annotations

import json
import tempfile
import time
from pathlib import Path

import numpy as np
import pytest

import adas_app
from adas_app.core.adas_config_hud import ConfigurableHUDRenderer
from adas_app.core import (
    ADASConfigManager,
    AppLifecycleState,
    FCWStatusRecord,
    FiveLaneRecord,
    FramePerceptionResult,
    LDWStatusRecord,
    Object3DRecord,
    RawFramePacket,
    RoadContextRecord,
    SourceConfig,
    TimingBreakdownRecord,
    estimate_focal_px_from_hfov,
    is_valid_lifecycle_transition,
    validate_and_clamp_adas_yaml,
)


def test_lifecycle_fsm_transitions() -> None:
    assert is_valid_lifecycle_transition(AppLifecycleState.BOOT_CHECK, AppLifecycleState.ENGINE_BUILD_WARMUP)
    assert is_valid_lifecycle_transition(AppLifecycleState.ENGINE_BUILD_WARMUP, AppLifecycleState.IDLE_READY)
    assert is_valid_lifecycle_transition(AppLifecycleState.IDLE_READY, AppLifecycleState.RUNNING_LIVE)
    assert is_valid_lifecycle_transition(AppLifecycleState.RUNNING_LIVE, AppLifecycleState.CAMERA_RECONNECTING)
    assert is_valid_lifecycle_transition(AppLifecycleState.CAMERA_RECONNECTING, AppLifecycleState.RUNNING_LIVE)
    assert is_valid_lifecycle_transition(AppLifecycleState.RUNNING_LIVE, AppLifecycleState.CALIBRATING_FOE)
    assert is_valid_lifecycle_transition(AppLifecycleState.RUNNING_REPLAY, AppLifecycleState.PAUSED)
    # Disallowed transitions: PAUSE is forbidden in RUNNING_LIVE; nothing leaves GRACEFUL_SHUTDOWN
    assert not is_valid_lifecycle_transition(AppLifecycleState.RUNNING_LIVE, AppLifecycleState.PAUSED)
    assert not is_valid_lifecycle_transition(AppLifecycleState.GRACEFUL_SHUTDOWN, AppLifecycleState.IDLE_READY)


def test_source_config_and_jetson_gstreamer_builders() -> None:
    csi_cfg = SourceConfig(
        source_type="CSI_CAMERA",
        uri_or_index="0",
        capture_backend="GSTREAMER",
        req_width=1280,
        req_height=720,
        req_fps=30.0,
        flip_method=2,
    )
    gst_csi = csi_cfg.build_jetson_csi_gstreamer_pipeline()
    assert "nvarguscamerasrc sensor-id=0" in gst_csi
    assert "flip-method=2" in gst_csi
    assert "drop=1 max-buffers=1 sync=false" in gst_csi

    usb_cfg = SourceConfig(source_type="USB_CAMERA", uri_or_index="1", req_width=1920, req_height=1080, req_fps=30.0)
    gst_usb = usb_cfg.build_jetson_usb_mjpeg_gstreamer_pipeline()
    assert "v4l2src device=/dev/video1" in gst_usb
    assert "nvv4l2decoder mjpeg=1" in gst_usb

    with pytest.raises(ValueError):
        SourceConfig(source_type="INVALID_SRC")
    with pytest.raises(ValueError):
        SourceConfig(req_width=80, req_height=60)


def test_raw_frame_packet_enforces_contiguous_bgr_uint8() -> None:
    base = np.zeros((375, 1242, 3), dtype=np.uint8)
    non_contig = base[:, ::-1, :]
    assert not non_contig.flags["C_CONTIGUOUS"]
    pkt = RawFramePacket(frame_id=5, sequence_name="0001", timestamp_s=0.5, frame_bgr=non_contig)
    assert pkt.frame_bgr.flags["C_CONTIGUOUS"]
    assert pkt.frame_bgr.shape == (375, 1242, 3)

    with pytest.raises(ValueError):
        RawFramePacket(frame_id=0, sequence_name="bad", timestamp_s=0.0, frame_bgr=np.zeros((100, 100), dtype=np.uint8))


def test_frame_perception_result_v1_roundtrip_and_hud_render() -> None:
    obj = Object3DRecord(
        track_id=12,
        class_id=2,
        class_name="car",
        bbox=[542.0, 198.0, 698.0, 312.0],
        confidence=0.914,
        distance_m=14.25,
        lateral_x_m=0.08,
        relative_speed_mps=-6.40,
        ttc_s=2.23,
        looming_ttc_s=2.40,
        in_ego_lane=True,
        risk_level="CAUTION",
        alert_code="FCW_L1",
    )
    res = FramePerceptionResult(
        sequence="0000",
        frame_idx=30,
        frame_id="0000_000030",
        timestamp_s=3.0,
        dt_s=0.1,
        active_backend="tensorrt_fp16_mixed",
        objects_3d=[obj],
        five_lane=FiveLaneRecord(
            lane_l_px=[[488.0, 225.0], [382.0, 374.0]],
            lane_c_px=[[609.0, 225.0], [610.0, 374.0]],
            lane_r_px=[[730.0, 225.0], [838.0, 374.0]],
        ),
        fcw=FCWStatusRecord(alert=True, risk_level="CAUTION", alert_code="FCW_L1", lead_track_id=12, lead_distance_m=14.25, lead_ttc_s=2.23),
        ldw=LDWStatusRecord(lateral_offset_meters=0.045, alert=False, status="SAFE"),
        road_context=RoadContextRecord(v_ego_mps=11.42, horizon_y_px=172.85, foe_x_px=609.56),
        timing_ms=TimingBreakdownRecord(det=3.46, byt=1.25, dep=6.79, ttc=1.03, lan=8.74, fus=6.37, total_ai=27.24, ui=1.5),
    )

    json_str = json.dumps(res.to_json_dict())
    restored = FramePerceptionResult.from_json_dict(json.loads(json_str))
    assert restored.frame_id == "0000_000030"
    assert len(restored.objects_3d) == 1
    assert restored.objects_3d[0].distance_m == 14.25
    assert restored.fcw.risk_level == "CAUTION"

    # Verify direct compatibility with shared ConfigurableHUDRenderer (Invariant 1 & 4)
    canvas = np.zeros((375, 1242, 3), dtype=np.uint8)
    hud = ConfigurableHUDRenderer()
    rendered = hud.render(canvas, restored.to_json_dict(), active_case="CASE_4")
    assert rendered.shape == (375, 1242, 3)
    assert int(rendered.sum()) > 0


def test_schema_validation_clamping_and_iso_invariant() -> None:
    f_est = estimate_focal_px_from_hfov(1920, 78.0)
    assert 1100.0 <= f_est <= 1300.0

    bad_cfg = {
        "camera_hardware": {"img_w": 99999, "img_h": 100, "f_u_px": 50.0},
        "mounting_extrinsics": {"h_cam_m": 9.5, "x_cam_to_ego_m": -3.0, "horizon_y_px": 5.0, "hood_cutoff_y_px": 50},
        "vehicle_kinematics": {"vehicle_width_m": 0.5, "min_turn_radius_m": 1.0},
        # Violates fcw_ttc_critical_s < fcw_ttc_caution_s!
        "safety_iso_thresholds": {"fcw_ttc_caution_s": 2.00, "fcw_ttc_critical_s": 2.15, "ldw_offset_thresh_m": 5.0},
        "hud_display": {"preset_mode": "UNKNOWN_MODE", "layers": {"target_stack_max_rows": 99}},
        "inference_acceleration": {"precision_mode": "int4_broken"},
    }
    clean, notes = validate_and_clamp_adas_yaml(bad_cfg)
    assert len(notes) >= 10
    assert clean["camera_hardware"]["img_w"] == 3840
    assert clean["camera_hardware"]["img_h"] == 240
    assert clean["camera_hardware"]["f_u_px"] == 200.0
    assert clean["mounting_extrinsics"]["h_cam_m"] == 3.20
    assert clean["mounting_extrinsics"]["x_cam_to_ego_m"] == -0.80
    assert 0.15 * 240 <= clean["mounting_extrinsics"]["horizon_y_px"] <= 0.72 * 240
    assert clean["mounting_extrinsics"]["hood_cutoff_y_px"] >= int(round(0.60 * 240))
    assert clean["safety_iso_thresholds"]["fcw_ttc_critical_s"] < clean["safety_iso_thresholds"]["fcw_ttc_caution_s"]
    assert clean["hud_display"]["layers"]["target_stack_max_rows"] == 10
    assert clean["inference_acceleration"]["precision_mode"] == "fp16_mixed"


def test_all_three_builtin_profiles_load_without_clamping() -> None:
    profiles_dir = adas_app.CONFIGS_DIR / "profiles"
    for fname in ("kitti_p2_calibrated.yaml", "usb_dashcam_1080p_sedan.yaml", "jetson_csi_720p_suv.yaml"):
        p = profiles_dir / fname
        assert p.is_file(), f"Missing profile {p}"
        mgr = ADASConfigManager(yaml_path=p, debounce_s=0.05)
        assert mgr.last_validation_notes == [], f"Profile {fname} triggered unexpected clamps: {mgr.last_validation_notes}"
        mgr.close()


def test_debounced_atomic_save_and_reload_classification() -> None:
    with tempfile.TemporaryDirectory() as tmpdir:
        ypath = Path(tmpdir) / "live_adas_config.yaml"
        events = []
        mgr = ADASConfigManager(
            yaml_path=ypath,
            debounce_s=0.12,
            on_reload_callback=lambda snap, kind: events.append((snap.version, kind)),
        )

        # Simulate 25 rapid slider drags on horizon_y_px (Zero-Restart HOT_RELOAD)
        for offset in range(25):
            snap, kind, _ = mgr.set_key("mounting_extrinsics.horizon_y_px", 160.0 + offset * 0.5)
            assert kind == "HOT_RELOAD"
            assert mgr.get_snapshot().version == snap.version

        # Immediately after dragging, debounce window hasn't elapsed yet -> 0 disk writes!
        assert mgr.disk_write_count == 0

        # Wait for the 120ms debounce window to fire once
        time.sleep(0.24)
        assert mgr.disk_write_count == 1
        assert ypath.is_file()
        assert not ypath.with_suffix(".yaml.tmp").exists()

        # Changing camera resolution triggers Controlled PIPELINE_RELOAD
        _, kind_res, _ = mgr.update_values(
            {"camera_hardware": {"img_w": 1920, "img_h": 1080}, "mounting_extrinsics": {"hood_cutoff_y_px": 880, "horizon_y_px": 500.0}}
        )
        assert kind_res == "PIPELINE_RELOAD"

        # Switching HUD preset updates layers cleanly as HOT_RELOAD
        snap_min, kind_hud, _ = mgr.apply_hud_preset("DRIVER_MINIMAL")
        assert kind_hud == "HOT_RELOAD"
        assert snap_min.yaml_dict["hud_display"]["layers"]["show_in_lane_objects_dist"] is True
        assert snap_min.yaml_dict["hud_display"]["layers"]["show_out_of_lane_objects_dist"] is False

        mgr.close()
        assert mgr.disk_write_count == 2
        assert len(events) == 27
