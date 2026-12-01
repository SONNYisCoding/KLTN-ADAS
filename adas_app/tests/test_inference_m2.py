"""
Unit & Real-ONNX Integration Tests for Stage M2 (`adas_app/inference/`).

Tests:
  1. `StandaloneByteTracker`: Pareto `0.30` low-confidence dip survival, short occlusion recovery,
     multi-target non-swapping, `warmup_tracker()` & `reset()` clean state isolation.
  2. `onnx_exporter`: Zero-copy `inspect_onnx_io_contract`, `onnx_exceeds_trt_gemm_guard` (`91224 > 32768`),
     and `SHA256SUMS.txt` integrity round-trip.
  3. `trt_engine_builder`: Hardware profile probe & deterministic SM-locked `.engine` cache naming.
  4. `backend_router`: Letterbox & `Active Driving ROI Band` `16:9` preprocessing, `[1, 300, 6]`
     decoder + Fail-Fast `(1, 14, 8400)` guard, `Depth Numerical Parity Gate`, and real end-to-end
     ONNX inference across all 3 `v5.4` portable models (`YOLOv10s`, `DepthAnythingV2`, `UFLDv2`).
  5. Package isolation: `adas_app.inference` loads zero modules from `../scripts/`.
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import numpy as np
import pytest

import adas_app
from adas_app.inference import (
    StandaloneByteTracker,
    UnifiedInferenceBackend,
    build_engine_cache_path,
    compute_letterbox_params,
    compute_rect_input_hw,
    decode_yolov10_one2one_output,
    detect_host_hardware_profile,
    inspect_onnx_io_contract,
    onnx_exceeds_trt_gemm_guard,
    preprocess_imagenet_nchw,
    preprocess_yolo_letterbox_nchw,
    verify_depth_numerical_parity,
    verify_onnx_sha256sums,
    write_onnx_sha256sums,
)


def test_standalone_bytetrack_pareto_dip_occlusion_and_reset() -> None:
    trk = StandaloneByteTracker(
        track_high_thresh=0.50,
        track_low_thresh=0.30,
        new_track_thresh=0.60,
        track_buffer=30,
    )
    trk.warmup_tracker(num_steps=4)
    assert trk.frame_id == 0 and len(trk.tracked_stracks) == 0

    car_ids = []
    cyc_ids = []
    for f in range(36):
        dets = []
        # Lead car with a 4-frame low-confidence dip (0.34) and a 2-frame full occlusion
        if f not in (20, 21):
            conf_car = 0.34 if 10 <= f <= 13 else 0.88
            dets.append(
                {
                    "class_id": 2,
                    "class": "car",
                    "bbox": [520.0 + f * 2.0, 195.0, 640.0 + f * 2.0, 285.0],
                    "confidence": conf_car,
                    "is_vehicle": True,
                    "is_collision_target": True,
                }
            )
        # Adjacent cyclist moving independently
        dets.append(
            {
                "class_id": 7,
                "class": "bicycle",
                "bbox": [260.0 + f * 1.5, 205.0, 305.0 + f * 1.5, 295.0],
                "confidence": 0.79,
                "is_vehicle": False,
                "is_collision_target": True,
            }
        )
        active = trk.update(dets)
        for obj in active:
            if obj["class"] == "car":
                car_ids.append(obj["track_id"])
            elif obj["class"] == "bicycle":
                cyc_ids.append(obj["track_id"])

    # Zero ID switch across both low-confidence stage-2 association and 2-frame occlusion
    assert len(set(car_ids)) == 1 and car_ids[0] == 1
    assert len(set(cyc_ids)) == 1 and cyc_ids[0] == 2

    # Clean sequence isolation on reset()
    trk.reset()
    post_reset = trk.update(
        [{"class_id": 2, "class": "car", "bbox": [100.0, 120.0, 220.0, 210.0], "confidence": 0.91}]
    )
    assert len(post_reset) == 1 and post_reset[0]["track_id"] == 1


def test_preprocessing_and_yolov10_fail_fast_decoder() -> None:
    # 1. KITTI 1242x375 letterbox geometry
    frame_kitti = np.full((375, 1242, 3), 128, dtype=np.uint8)
    nchw_y, scale, pad_l, pad_t = preprocess_yolo_letterbox_nchw(frame_kitti, 640, 640)
    assert nchw_y.shape == (1, 3, 640, 640) and nchw_y.dtype == np.float32
    assert pad_l == 0 and pad_t == 223

    rh, rw = compute_rect_input_hw(375, 1242, 640, 32)
    assert (rh, rw) == (224, 640)

    # 2. 1920x1080 Active Driving ROI Band cropping for Depth (y in [260, 880] -> 168x518)
    frame_1080p = np.random.default_rng(7).integers(0, 255, size=(1080, 1920, 3), dtype=np.uint8)
    nchw_d = preprocess_imagenet_nchw(frame_1080p, (168, 518), y_top=260, y_bottom=880)
    assert nchw_d.shape == (1, 3, 168, 518) and nchw_d.dtype == np.float32
    assert np.isfinite(nchw_d).all()

    # 3. Valid [1, 300, 6] one2one tensor decoding
    valid_out = np.zeros((1, 300, 6), dtype=np.float32)
    valid_out[0, 0] = [280.0, 240.0, 360.0, 310.0, 0.84, 2.0]  # car (inside active band y in [223, 416])
    valid_out[0, 1] = [180.0, 245.0, 210.0, 305.0, 0.76, 7.0]  # bicycle (VRU)
    valid_out[0, 2] = [400.0, 235.0, 420.0, 265.0, 0.81, 8.0]  # traffic light (non-collision)
    valid_out[0, 3] = [400.0, 180.0, 420.0, 210.0, 0.90, 2.0]  # box purely in letterbox pad_top (< 223) -> rejected!
    dets = decode_yolov10_one2one_output(valid_out, 375, 1242, scale, pad_l, pad_t, conf_thresh=0.30)
    assert len(dets) == 3
    assert dets[0]["class"] == "car" and dets[0]["is_vehicle"] is True and dets[0]["is_collision_target"] is True
    assert dets[1]["class"] == "bicycle" and dets[1]["is_vehicle"] is False and dets[1]["is_collision_target"] is True
    assert dets[2]["class"] == "traffic light" and dets[2]["is_collision_target"] is False

    # 4. Fail-Fast RuntimeError on malformed one2many shape (1, 14, 8400) (v5.4 Rule 1)
    with pytest.raises(RuntimeError, match="one2one"):
        decode_yolov10_one2one_output(np.zeros((1, 14, 8400), dtype=np.float32), 375, 1242, scale, pad_l, pad_t, 0.25)


def test_depth_numerical_parity_gate_and_engine_cache_naming() -> None:
    ref = [np.linspace(1.5, 45.0, 154 * 518, dtype=np.float32).reshape(154, 518)]
    cand_pass = [ref[0] + 0.018]
    cand_drift = [ref[0] + 0.095]
    cand_nan = [ref[0].copy()]
    cand_nan[0][10, 10] = np.nan

    ok_p, st_p = verify_depth_numerical_parity(ref, cand_pass)
    ok_d, _ = verify_depth_numerical_parity(ref, cand_drift)
    ok_n, st_n = verify_depth_numerical_parity(ref, cand_nan)
    assert ok_p is True and st_p["mae_m"] <= 0.04 and st_p["has_nan"] == 0.0
    assert ok_d is False
    assert ok_n is False and st_n["has_nan"] == 1.0

    with tempfile.TemporaryDirectory() as tmp:
        dummy_onnx = Path(tmp) / "dummy_model.onnx"
        dummy_onnx.write_bytes(b"onnx_header_bytes_for_sha256_test")
        eng_p = build_engine_cache_path(Path(tmp), "depth_vits", "fp16_mixed", (154, 518), dummy_onnx)
        assert eng_p.name.startswith("depth_vits_fp16mixed_154x518_")
        assert eng_p.suffix == ".engine"


def test_hardware_probe_and_no_scripts_leakage() -> None:
    from adas_app.inference import preferred_dml_device_ids

    hw = detect_host_hardware_profile()
    assert hw["os"] in ("windows", "linux", "darwin")
    assert isinstance(hw["ort_providers"], list)
    assert isinstance(hw["dxgi_gpus"], list)
    assert isinstance(hw["dml_device_order"], list) and len(hw["dml_device_order"]) >= 1

    # Verify NVIDIA Optimus ranking: discrete GTX 950M at device_id=1 must precede Intel iGPU at device_id=0
    optimus_mock = [
        {"device_id": 0, "name": "Intel(R) HD Graphics 530", "vendor_id": "0x8086", "vram_total_mb": 128.0, "is_discrete": False},
        {"device_id": 1, "name": "NVIDIA GeForce GTX 950M", "vendor_id": "0x10de", "vram_total_mb": 2048.0, "is_discrete": True},
    ]
    assert preferred_dml_device_ids(optimus_mock) == [1, 0]

    # Ensure importing adas_app.inference never pulls modules from ../scripts/
    leaked = [
        name
        for name, mod in sys.modules.items()
        if getattr(mod, "__file__", None)
        and "scripts" in Path(mod.__file__).parts
        and Path(mod.__file__).resolve().is_relative_to(adas_app.APP_ROOT.parent)
    ]
    assert leaked == [], f"Unexpected dependency leak into scripts/: {leaked}"


def test_real_v54_onnx_models_inspection_checksum_and_inference() -> None:
    yolo_onnx = adas_app.ONNX_DIR / "yolov10s_custom_640.onnx"
    depth_onnx = adas_app.ONNX_DIR / "depth_anything_v2_vits_154x518.onnx"
    lane_onnx = adas_app.ONNX_DIR / "ufldv2_culane_r18_320x1600.onnx"
    if not (yolo_onnx.is_file() and depth_onnx.is_file() and lane_onnx.is_file()):
        pytest.skip("Portable v5.4 ONNX models are not staged in adas_app/models/exported_onnx/")

    # 1. Zero-copy metadata contract & Gemm OOM guard check
    m_yolo = inspect_onnx_io_contract(yolo_onnx)
    m_depth = inspect_onnx_io_contract(depth_onnx)
    m_lane = inspect_onnx_io_contract(lane_onnx)

    assert m_yolo["outputs"][0]["shape"] == [1, 300, 6]
    assert m_depth["inputs"][0]["shape"] == [1, 3, 154, 518]
    assert m_depth["outputs"][0]["shape"] == [1, 154, 518]
    assert m_lane["inputs"][0]["shape"] == [1, 3, 320, 1600]
    assert m_lane["outputs"][0]["shape"] == [1, 91224]

    exceed_y, _ = onnx_exceeds_trt_gemm_guard(yolo_onnx, max_gemm_dim=32768)
    exceed_d, _ = onnx_exceeds_trt_gemm_guard(depth_onnx, max_gemm_dim=32768)
    exceed_l, dim_l = onnx_exceeds_trt_gemm_guard(lane_onnx, max_gemm_dim=32768)
    assert exceed_y is False
    assert exceed_d is False
    assert exceed_l is True and dim_l == 91224

    # 2. SHA256SUMS integrity round-trip
    write_onnx_sha256sums(adas_app.ONNX_DIR)
    ok_sha, sha_errs = verify_onnx_sha256sums(adas_app.ONNX_DIR)
    assert ok_sha is True, f"SHA256 verification failed: {sha_errs}"

    # 3. Real forward pass through UnifiedInferenceBackend on synthetic road-like frame (Zero Mock)
    rng = np.random.default_rng(42)
    synth_bgr = rng.integers(30, 210, size=(375, 1242, 3), dtype=np.uint8)

    det_runner, det_tag = UnifiedInferenceBackend.build_app_runner(
        "yolov10s_custom", yolo_onnx, (640, 640), cache_dir=adas_app.ENGINE_CACHE_DIR
    )
    dep_runner, dep_tag = UnifiedInferenceBackend.build_app_runner(
        "depth_anything_v2_vits", depth_onnx, (154, 518), cache_dir=adas_app.ENGINE_CACHE_DIR
    )
    lan_runner, lan_tag = UnifiedInferenceBackend.build_app_runner(
        "ufldv2_culane_r18", lane_onnx, (320, 1600), cache_dir=adas_app.ENGINE_CACHE_DIR
    )
    assert det_tag in ("tensorrt_fp16_mixed", "onnx_cuda", "onnx_directml", "onnx_cpu")
    assert dep_tag in ("onnx_cuda", "tensorrt_fp32", "tensorrt_fp16_mixed", "onnx_directml", "onnx_cpu")
    assert lan_tag in ("onnx_cuda", "onnx_directml", "onnx_cpu")

    # Execute YOLOv10s + decode + ByteTrack
    in_yolo, sc, pl, pt = preprocess_yolo_letterbox_nchw(synth_bgr, 640, 640)
    out_yolo = det_runner.infer(in_yolo)
    assert out_yolo.shape == (1, 300, 6) and np.isfinite(out_yolo).all()
    dets = decode_yolov10_one2one_output(out_yolo, 375, 1242, sc, pl, pt, conf_thresh=0.25)
    tracker = StandaloneByteTracker()
    tracks = tracker.update(dets)
    assert isinstance(tracks, list)

    # Execute DepthAnythingV2 ViT-S
    in_dep = preprocess_imagenet_nchw(synth_bgr, (154, 518), y_top=0, y_bottom=375)
    out_dep = dep_runner.infer(in_dep)
    assert out_dep.shape == (1, 154, 518) and np.isfinite(out_dep).all()
    assert float(np.max(out_dep)) > 0.0

    # Execute StandaloneUFLDv2 R18
    in_lan = preprocess_imagenet_nchw(synth_bgr, (320, 1600), y_top=150, y_bottom=375)
    out_lan = lan_runner.infer(in_lan)
    assert out_lan.shape == (1, 91224) and np.isfinite(out_lan).all()
