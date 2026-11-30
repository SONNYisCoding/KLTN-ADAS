"""
Stage M6 End-to-End Headless Smoke & 12-Gate Acceptance Verification (`test_app_headless_smoke.py`)
===================================================================================================
Verifies:
  1. Headless CLI execution (`adas_app.main.main(["--headless", ...])`) across all 4 HUD presets
     (`DRIVER_MINIMAL`, `ADAS_STANDARD`, `ENGINEERING_FULL`, `CUSTOM`) on real KITTI frames and
     real v5.4 `.onnx` models, plus live `.yaml` hot-reload of extrinsics & 11 HUD layer switches.
  2. `16:9` `1920x1080` `Active Driving ROI Band` (`usb_dashcam_1080p_sedan.yaml`, `hood_cutoff_y_px=880`)
     confirming zero KLT feature points leak onto the ego vehicle hood (`y >= 880`) and clean
     `[1, 3, 154, 518]` Depth remapping.
  3. Long-horizon `TTL = 3.0 s` bounded track memory (`TargetStackTracker` + `StandaloneByteTracker`),
     `PyInstaller --onedir` frozen `APP_ROOT` resolution, Jetson `LF` + no-PyPI-OpenCV guard, and
     Windows PowerShell AST parser validation on `deploy/*.ps1`.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Dict

import cv2
import numpy as np
import pytest
import yaml

import adas_app
from adas_app.core.adas_config_hud import ConfigurableHUDRenderer
from adas_app.core.config_manager import ADASConfigManager, VALID_HUD_PRESETS
from adas_app.core.contracts import RawFramePacket
from adas_app.core.perception_pipeline import ADASPerceptionPipeline, DepthTTCExtractor
from adas_app.inference.standalone_bytetrack import StandaloneByteTracker
from adas_app.main import main as adas_cli_main
from adas_app.ui.target_stack_tracker import TargetStackTracker


def _find_kitti_seq0000_dir() -> Path:
    cand = adas_app.APP_ROOT.parent.parent / "KLTN_ADAS_ARTIFACT" / "KITTI_Tracking_Local" / "training" / "image_02" / "0000"
    if not cand.is_dir():
        pytest.skip(f"Local KITTI Sequence 0000 directory not staged at {cand}")
    return cand


def test_headless_smoke_all_four_hud_presets_and_hot_reload(tmp_path: Path) -> None:
    seq0_dir = _find_kitti_seq0000_dir()
    sample_seq = tmp_path / "kitti_smoke_seq" / "0000"
    sample_seq.mkdir(parents=True, exist_ok=True)
    for fname in ("000034.png", "000035.png"):
        shutil.copy2(seq0_dir / fname, sample_seq / fname)

    preset_frames: Dict[str, np.ndarray] = {}
    presets = list(VALID_HUD_PRESETS)

    for preset in presets:
        out_jsonl = tmp_path / f"smoke_{preset}.jsonl"
        out_mp4 = tmp_path / f"smoke_{preset}.mp4"
        rc = adas_cli_main(
            [
                "--headless",
                "--source",
                str(sample_seq.parent),
                "--hud-preset",
                preset,
                "--warmup",
                "1",
                "--out-jsonl",
                str(out_jsonl),
                "--out-mp4",
                str(out_mp4),
            ]
        )
        assert rc == 0
        lines = [json.loads(line) for line in out_jsonl.read_text(encoding="utf-8").splitlines() if line.strip()]
        assert len(lines) == 2
        assert lines[0]["schema_version"] == "1.0.0"
        assert len(lines[0]["objects_3d"]) >= 1

        cap = cv2.VideoCapture(str(out_mp4))
        assert cap.isOpened()
        ok, frame_hud = cap.read()
        cap.release()
        assert ok and frame_hud is not None
        assert frame_hud.shape[:2] == (374, 1242)
        preset_frames[preset] = frame_hud

    # Verify visual differentiation across presets (ENGINEERING_FULL draws extra telemetry vs DRIVER_MINIMAL)
    diff_eng_min = float(
        np.mean(np.abs(preset_frames["ENGINEERING_FULL"].astype(np.int16) - preset_frames["DRIVER_MINIMAL"].astype(np.int16)))
    )
    assert diff_eng_min > 0.25

    # Verify hot-reload of Horizon Y, Hood Y, and all 11 HUD layer switches without syntax corruption
    hot_yaml = tmp_path / "hot_reload_config.yaml"
    shutil.copy2(adas_app.CONFIGS_DIR / "adas_default_config.yaml", hot_yaml)
    cfg_mgr = ADASConfigManager(yaml_path=hot_yaml, debounce_s=0.05)
    raw_bgr = cv2.imread(str(sample_seq / "000034.png"))
    rec_sample = json.loads((tmp_path / "smoke_ADAS_STANDARD.jsonl").read_text(encoding="utf-8").splitlines()[0])

    cfg_mgr.update_values({"mounting_extrinsics": {"horizon_y_px": 184.0, "hood_cutoff_y_px": 355}})
    hud_keys = [
        "show_corridor_fill",
        "show_lane_polylines",
        "show_in_lane_objects_dist",
        "show_out_of_lane_objects_dist",
        "show_target_list_column",
        "show_ttc_panel",
        "show_ldw_banner",
        "show_telemetry_header",
        "show_ego_kinematics_bar",
        "show_horizon_hood_guides",
        "show_klt_vo_points",
    ]
    for k in hud_keys:
        cfg_mgr.set_key(f"hud_display.layers.{k}", True)
    cfg_mgr.flush_now()

    snap = cfg_mgr.get_snapshot()
    assert snap.yaml_dict["mounting_extrinsics"]["horizon_y_px"] == pytest.approx(184.0)
    assert snap.yaml_dict["mounting_extrinsics"]["hood_cutoff_y_px"] == 355
    reloaded_disk = yaml.safe_load(hot_yaml.read_text(encoding="utf-8"))
    assert reloaded_disk["mounting_extrinsics"]["horizon_y_px"] == pytest.approx(184.0)
    assert reloaded_disk["hud_display"]["layers"]["show_horizon_hood_guides"] is True
    cfg_mgr.close()

    renderer = ConfigurableHUDRenderer(
        hud_cfg=snap.yaml_dict["hud_display"],
        ext_cfg=snap.yaml_dict["mounting_extrinsics"],
    )
    t0 = time.perf_counter()
    for _ in range(5):
        out_img = renderer.render(raw_bgr, rec_sample)
    mean_ui_ms = ((time.perf_counter() - t0) / 5.0) * 1000.0
    assert out_img.shape == raw_bgr.shape
    assert mean_ui_ms < 25.0


def test_16_by_9_1080p_active_driving_roi_band_no_hood_klt_leakage(tmp_path: Path) -> None:
    sedan_profile = adas_app.CONFIGS_DIR / "profiles" / "usb_dashcam_1080p_sedan.yaml"
    cfg_copy = tmp_path / "sedan_1080p.yaml"
    shutil.copy2(sedan_profile, cfg_copy)

    cfg_mgr = ADASConfigManager(yaml_path=cfg_copy)
    snap = cfg_mgr.get_snapshot()
    hood_y = int(snap.yaml_dict["mounting_extrinsics"]["hood_cutoff_y_px"])
    assert hood_y == 880

    # Construct two 1920x1080 frames: moving road texture in [280:875] + high-contrast static hood features in [890:1075]
    frames = []
    rng = np.random.default_rng(2026)
    road_tex = rng.integers(40, 210, size=(600, 1920, 3), dtype=np.uint8)
    for shift_px in (0, 6):
        img = np.full((1080, 1920, 3), 35, dtype=np.uint8)
        img[275:875, :] = np.roll(road_tex, shift=shift_px, axis=0)
        # Draw high-contrast checkerboard on the vehicle hood (y = 895..1070) to test KLT hood exclusion
        for x in range(100, 1820, 80):
            cv2.rectangle(img, (x, 900), (x + 40, 1050), (245, 245, 245), -1)
        frames.append(img)

    pipeline = ADASPerceptionPipeline(config_manager=cfg_mgr, fusion_only=False)
    try:
        pipeline.warmup(num_iterations=1)
        for idx, bgr in enumerate(frames):
            pkt = RawFramePacket(
                frame_id=idx,
                sequence_name="sedan_1080p",
                timestamp_s=round(idx * (1.0 / 30.0), 4),
                frame_bgr=bgr,
            )
            res = pipeline.process_frame(pkt)
            assert res.schema_version == "1.0.0"

        # Verify Clothoid VO KLT points were actively tracked AND zero points sampled from ego hood (y >= hood_cutoff_y_px)
        pts0 = pipeline.clothoid_engine.vo.last_bg_pts0
        assert pts0 is not None and len(pts0) >= 8, "Expected active KLT features to be tracked in Active Driving ROI Band"
        pts_xy = np.asarray(pts0, dtype=np.float32).reshape(-1, 2)
        assert float(np.max(pts_xy[:, 1])) < float(hood_y), (
            f"KLT feature leaked into vehicle hood: max_y={float(np.max(pts_xy[:, 1]))} >= hood_y={hood_y}"
        )
    finally:
        pipeline.close()


def test_long_horizon_ttl_memory_stability_and_deploy_artifacts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # 1. Acceptance Gate 11: Long-horizon TTL=3.0s memory cleanup (500 transient tracks over 50.0s)
    stack_tracker = TargetStackTracker()
    ttc_extractor = DepthTTCExtractor()
    byte_tracker = StandaloneByteTracker(track_buffer=30)
    snap_default = ADASConfigManager().get_snapshot()
    adas_cfg = snap_default.adas_config
    dummy_depth = np.full((154, 518), 18.0, dtype=np.float32)
    layers_cfg = {
        "show_right_target_stack": True,
        "show_in_lane_objects_dist": True,
        "show_out_of_lane_objects_dist": True,
        "target_stack_max_rows": 8,
    }
    for step in range(500):
        t_s = round(step * 0.10, 2)
        tid = step + 1
        x_off = float((step % 10) * 110)
        objs = ttc_extractor.extract_objects_3d(
            d_compact=dummy_depth,
            tracks=[
                {
                    "track_id": tid,
                    "class_id": 2,
                    "class": "car",
                    "confidence": 0.88,
                    "bbox": [40.0 + x_off, 195.0, 110.0 + x_off, 265.0],
                    "is_vehicle": True,
                    "is_collision_target": True,
                }
            ],
            img_w=1242,
            img_h=375,
            timestamp_s=t_s,
            adas_cfg=adas_cfg,
        )
        objs[0]["in_ego_corridor"] = (step % 3 == 0)
        stack_tracker.update(objs, timestamp_s=t_s, layers_cfg=layers_cfg)
        byte_tracker.update(
            [
                {
                    "class_id": 2,
                    "class": "car",
                    "bbox": [40.0 + x_off, 195.0, 110.0 + x_off, 265.0],
                    "confidence": 0.88,
                    "is_vehicle": True,
                    "is_collision_target": True,
                }
            ]
        )

    # With dt=0.10s and TTL=3.0s, state tables remain strictly bounded instead of growing to 500
    assert len(ttc_extractor.kalman_trackers) <= 35
    assert len(ttc_extractor.area_ema) <= 35
    assert len(stack_tracker._states) <= 12
    assert len(byte_tracker.lost_stracks) <= 35
    assert len(byte_tracker.removed_stracks) <= 64

    # 2. Verify PyInstaller --onedir frozen APP_ROOT resolution
    fake_bundle = tmp_path / "dist" / "KLTN_ADAS"
    (fake_bundle / "configs").mkdir(parents=True)
    monkeypatch.delenv("KLTN_ADAS_APP_ROOT", raising=False)
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(fake_bundle / "KLTN_ADAS.exe"))
    assert adas_app.resolve_app_root() == fake_bundle.resolve()

    # 3. Verify all deployment artifacts in adas_app/deploy/ & README.md
    deploy_dir = adas_app.APP_ROOT / "deploy"
    expected_files = [
        deploy_dir / "requirements_win_nvidia.txt",
        deploy_dir / "requirements_win_igpu.txt",
        deploy_dir / "requirements_jetson.txt",
        deploy_dir / "setup_windows.ps1",
        deploy_dir / "build_windows_exe.ps1",
        deploy_dir / "package_release.py",
        deploy_dir / "package_release.ps1",
        deploy_dir / "setup_jetson.sh",
        deploy_dir / "jetson_max_perf.sh",
        deploy_dir / "kltn-adas.service",
        adas_app.APP_ROOT / "README.md",
    ]
    drive_pat = re.compile(r"\b[cde]:[/\\]", re.IGNORECASE)
    for fp in expected_files:
        assert fp.is_file(), f"Missing expected Stage M6 file: {fp}"
        text = fp.read_text(encoding="utf-8")
        assert len(text.strip()) > 50
        assert not drive_pat.search(text), f"Hardcoded personal drive letter found in {fp.name}"

    # Verify Jetson scripts strictly preserve LF (\n) and never install PyPI opencv-python
    for sh_file in (deploy_dir / "setup_jetson.sh", deploy_dir / "jetson_max_perf.sh", deploy_dir / "kltn-adas.service"):
        assert b"\r\n" not in sh_file.read_bytes(), f"CRLF line endings found in {sh_file.name}"

    jetson_req_active = [
        ln.strip().lower()
        for ln in (deploy_dir / "requirements_jetson.txt").read_text(encoding="utf-8").splitlines()
        if ln.strip() and not ln.strip().startswith("#")
    ]
    assert not any("opencv" in ln for ln in jetson_req_active)
    assert "--system-site-packages" in (deploy_dir / "setup_jetson.sh").read_text(encoding="utf-8")

    # Validate Windows PowerShell scripts via official PowerShell AST parser if running on Windows
    if sys.platform == "win32":
        for ps1 in (deploy_dir / "setup_windows.ps1", deploy_dir / "build_windows_exe.ps1", deploy_dir / "package_release.ps1"):
            ps_cmd = (
                f"$tokens = $null; $errors = $null; "
                f"[void][System.Management.Automation.Language.Parser]::ParseFile('{ps1}', [ref]$tokens, [ref]$errors); "
                f"if ($errors.Count -gt 0) {{ Write-Error ($errors | Out-String); exit 1 }}"
            )
            proc = subprocess.run(
                ["powershell", "-NoProfile", "-NonInteractive", "-Command", ps_cmd],
                capture_output=True,
                text=True,
                timeout=15,
            )
            assert proc.returncode == 0, f"PowerShell syntax error in {ps1.name}: {proc.stderr}"


def test_multi_target_release_packager_jetson_and_windows_staging(tmp_path: Path) -> None:
    import tarfile

    from adas_app.deploy.package_release import build_jetson_bundle, stage_windows_external_bundle

    # 1. Build clean Jetson Orin Nano POSIX .tar.gz bundle (code + docs + configs, no 456MB weights for fast test)
    tar_path = build_jetson_bundle(out_releases_dir=tmp_path / "releases", include_models=False)
    assert tar_path.is_file() and tar_path.stat().st_size > 200_000

    with tarfile.open(tar_path, "r:gz") as tf:
        names = tf.getnames()
        prefix = f"KLTN_ADAS_v{adas_app.__version__}_jetson_aarch64/adas_app"
        assert f"{prefix}/main.py" in names
        assert f"{prefix}/docs/user_guide.md" in names
        assert f"{prefix}/docs/user_guide_vn.md" in names
        assert f"{prefix}/RELEASE_MANIFEST.json" in names
        # Ensure tests, caches, and Windows .ps1 scripts are excluded from Jetson archive
        assert not any("/tests/" in n or "__pycache__" in n or n.endswith(".ps1") for n in names)

        # Verify POSIX 0755 executable bits & pure LF line endings on setup_jetson.sh
        setup_info = tf.getmember(f"{prefix}/deploy/setup_jetson.sh")
        assert (setup_info.mode & 0o755) == 0o755
        raw_sh = tf.extractfile(setup_info).read()  # type: ignore[union-attr]
        assert b"\r\n" not in raw_sh
        assert b"KLTN-ADAS.desktop" in raw_sh

    # 2. Stage both Windows editions ('win-dml' vs 'win-rtx') and verify external layout + backend priority
    for target, expected_first_be in (("win-dml", "onnx_directml"), ("win-rtx", "tensorrt")):
        bdir = tmp_path / f"bundle_{target}"
        manifest = stage_windows_external_bundle(bdir, target=target, include_models=False)
        assert manifest["release_target"] == target
        assert (bdir / "Launch_Desktop.bat").is_file()
        assert (bdir / "Launch_Cockpit_Fullscreen.bat").is_file()
        assert (bdir / "Create_Desktop_Shortcuts.ps1").is_file()
        assert (bdir / "docs" / "user_guide.md").is_file()
        assert (bdir / "docs" / "user_guide_vn.md").is_file()

        staged_yaml = yaml.safe_load((bdir / "configs" / "adas_default_config.yaml").read_text(encoding="utf-8"))
        assert staged_yaml["inference_acceleration"]["backend_priority"][0] == expected_first_be

        if sys.platform == "win32":
            shortcut_ps1 = bdir / "Create_Desktop_Shortcuts.ps1"
            ps_cmd = (
                f"$tokens = $null; $errors = $null; "
                f"[void][System.Management.Automation.Language.Parser]::ParseFile('{shortcut_ps1}', [ref]$tokens, [ref]$errors); "
                f"if ($errors.Count -gt 0) {{ Write-Error ($errors | Out-String); exit 1 }}"
            )
            proc = subprocess.run(
                ["powershell", "-NoProfile", "-NonInteractive", "-Command", ps_cmd],
                capture_output=True,
                text=True,
                timeout=15,
            )
            assert proc.returncode == 0, f"PowerShell syntax error in generated shortcut script: {proc.stderr}"
