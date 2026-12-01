#!/usr/bin/env python3
"""
`adas_app/main.py` — KLTN-ADAS Cross-Platform Application Entry Point (GUI & `--headless` CLI)
==============================================================================================
Supports:
  1. `--headless --source <image_dir_or_video_file>`:
     Runs 100% of frames from `<source>` (zero heuristic slicing) through `ADASPerceptionPipeline`
     (`YOLOv10s + StandaloneByteTracker + DepthAnythingV2 + StandaloneUFLDv2 + Clothoid v5.1`)
     and writes `pipeline_replay_frames.jsonl` (+ optional rendered HUD video `--out-mp4`).
  2. `--headless --verify-kitti-replay`:
     Executes the Stage-M3 `ADASPerceptionPipeline` fusion engine across all 834 KITTI frames
     (`0000 / 0001 / 0002`) and writes `pipeline_replay_frames.jsonl` for differential verification
     against `offline_replay_benchmark.py`.
  3. Default GUI mode (wired to `PySide6` `MainWindow` in Stage M5).
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import List, Optional, Tuple, Union

import cv2
import numpy as np

# Ensure parent repo root is importable when executed directly as `python adas_app/main.py`
_PARENT_DIR = str(Path(__file__).resolve().parent.parent)
if _PARENT_DIR not in sys.path:
    sys.path.insert(0, _PARENT_DIR)

import adas_app  # noqa: E402
from adas_app.core.adas_config_hud import ConfigurableHUDRenderer  # noqa: E402
from adas_app.core.config_manager import ADASConfigManager  # noqa: E402
from adas_app.core.contracts import RawFramePacket  # noqa: E402
from adas_app.core.perception_pipeline import ADASPerceptionPipeline  # noqa: E402


def _safe_imread_bgr(path: Path) -> np.ndarray:
    img = cv2.imread(str(path))
    if img is not None:
        return img
    from PIL import Image

    with Image.open(path) as pim:
        rgb = np.array(pim.convert("RGB"), dtype=np.uint8)
    return cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)


def _discover_image_frames(root: Path) -> List[Tuple[str, int, Path]]:
    """Discover 100% of image frames in either a flat folder or multi-sequence subfolders (`0000/`, `0001/`, ...)."""
    exts = {".png", ".jpg", ".jpeg", ".bmp"}
    items: List[Tuple[str, int, Path]] = []
    subdirs = sorted(d for d in root.iterdir() if d.is_dir())
    if subdirs and any(any(f.suffix.lower() in exts for f in sd.iterdir() if f.is_file()) for sd in subdirs):
        for sd in subdirs:
            seq_files = sorted(f for f in sd.iterdir() if f.is_file() and f.suffix.lower() in exts)
            for idx, fp in enumerate(seq_files):
                f_num = int(fp.stem) if fp.stem.isdigit() else idx
                items.append((sd.name, f_num, fp))
    else:
        flat_files = sorted(f for f in root.iterdir() if f.is_file() and f.suffix.lower() in exts)
        seq_name = root.name or "seq0"
        for idx, fp in enumerate(flat_files):
            f_num = int(fp.stem) if fp.stem.isdigit() else idx
            items.append((seq_name, f_num, fp))
    return items


def run_headless_live_source(
    source_path: Union[Path, str],
    config_path: Optional[Path],
    out_jsonl_path: Path,
    out_mp4_path: Optional[Path] = None,
    warmup_iters: Optional[int] = None,
    mjpeg_host: str = "127.0.0.1",
    mjpeg_port: int = 0,
    hud_preset: str = "",
) -> int:
    cfg_mgr = ADASConfigManager(
        yaml_path=config_path or (adas_app.CONFIGS_DIR / "adas_default_config.yaml"),
    )
    if hud_preset:
        cfg_mgr.apply_hud_preset(hud_preset.strip().upper(), persist=False)
    pipeline = ADASPerceptionPipeline(config_manager=cfg_mgr, fusion_only=False)
    mjpeg_srv = None
    if int(mjpeg_port) > 0:
        from adas_app.web_headless import MJPEGStreamServer

        mjpeg_srv = MJPEGStreamServer(host=mjpeg_host, port=int(mjpeg_port))
        host_b, port_b = mjpeg_srv.start()
        print(f"[ADAS Headless MJPEG] Streaming at http://{host_b}:{port_b}/stream.mjpg")
    try:
        pipeline.warmup(num_iterations=warmup_iters)
        snap = cfg_mgr.get_snapshot()
        last_hud_ver = snap.version
        fps_nom = float(snap.yaml_dict["camera_hardware"].get("fps_nominal", 10.0))
        dt_nom = 1.0 / max(1.0, fps_nom)
        hud_renderer = ConfigurableHUDRenderer(
            hud_cfg=snap.yaml_dict.get("hud_display"),
            ext_cfg=snap.yaml_dict.get("mounting_extrinsics"),
        )

        out_jsonl_path.parent.mkdir(parents=True, exist_ok=True)
        writer: Optional[cv2.VideoWriter] = None
        total_processed = 0
        total_det_objs = 0
        t0_wall = time.perf_counter()

        def _handle_hud_outputs(bgr_img: np.ndarray, rec_d: dict, fps_v: float) -> None:
            nonlocal writer, last_hud_ver
            if out_mp4_path is None and mjpeg_srv is None:
                return
            snap_cur = cfg_mgr.get_snapshot()
            if snap_cur.version != last_hud_ver:
                hud_renderer.update_config(
                    hud_cfg=snap_cur.yaml_dict.get("hud_display"),
                    ext_cfg=snap_cur.yaml_dict.get("mounting_extrinsics"),
                )
                last_hud_ver = snap_cur.version
            hud_img = hud_renderer.render(bgr_img, rec_d)
            if out_mp4_path is not None:
                h_ev = hud_img.shape[0] & ~1
                w_ev = hud_img.shape[1] & ~1
                mp4_frame = np.ascontiguousarray(hud_img[:h_ev, :w_ev])
                if writer is None:
                    out_mp4_path.parent.mkdir(parents=True, exist_ok=True)
                    writer = cv2.VideoWriter(
                        str(out_mp4_path),
                        cv2.VideoWriter_fourcc(*"mp4v"),
                        fps_v,
                        (w_ev, h_ev),
                    )
                writer.write(mp4_frame)
            if mjpeg_srv is not None:
                mjpeg_srv.publish_frame(hud_img, status_dict=rec_d)

        source_trimmed = str(source_path).strip()
        source_p = Path(source_trimmed)
        is_live_cam = source_trimmed.isdigit() or source_trimmed.lower().startswith("csi://")

        with open(out_jsonl_path, "w", encoding="utf-8") as jf:
            if not is_live_cam and source_p.is_dir():
                frames = _discover_image_frames(source_p)
                if not frames:
                    raise RuntimeError(f"[Headless FAIL-FAST] Zero image files found in {source_p}")
                cur_seq = None
                seq_step = 0
                for seq_name, f_num, img_p in frames:
                    if seq_name != cur_seq:
                        cur_seq = seq_name
                        seq_step = 0
                    bgr = _safe_imread_bgr(img_p)
                    pkt = RawFramePacket(
                        frame_id=f_num,
                        sequence_name=seq_name,
                        timestamp_s=round(seq_step * dt_nom, 4),
                        frame_bgr=bgr,
                    )
                    res = pipeline.process_frame(pkt)
                    rec_dict = res.to_json_dict(include_raw_lanes=True)
                    jf.write(json.dumps(rec_dict, ensure_ascii=False) + "\n")
                    total_processed += 1
                    total_det_objs += len(res.objects_3d)
                    seq_step += 1
                    _handle_hud_outputs(bgr, rec_dict, fps_nom)
            elif is_live_cam or source_p.is_file():
                if is_live_cam:
                    if source_trimmed.lower().startswith("csi://"):
                        from adas_app.core.contracts import SourceConfig, SourceType

                        csi_id = int(source_trimmed.split("://", 1)[1] or "0")
                        cam_hw = snap.yaml_dict["camera_hardware"]
                        sc = SourceConfig(
                            source_type=SourceType.CSI_CAMERA,
                            csi_sensor_id=csi_id,
                            width=int(cam_hw.get("image_width", 1280)),
                            height=int(cam_hw.get("image_height", 720)),
                            fps_nominal=fps_nom,
                        )
                        cap = cv2.VideoCapture(sc.build_jetson_csi_gstreamer_pipeline(), cv2.CAP_GSTREAMER)
                        seq_name = f"csi_{csi_id}"
                    else:
                        cam_idx = int(source_trimmed)
                        cap = cv2.VideoCapture(cam_idx)
                        seq_name = f"usb_{cam_idx}"
                else:
                    cap = cv2.VideoCapture(str(source_p))
                    seq_name = source_p.stem
                if not cap.isOpened():
                    raise RuntimeError(f"[Headless FAIL-FAST] Could not open video/camera source: {source_trimmed}")
                vid_fps = float(cap.get(cv2.CAP_PROP_FPS) or fps_nom)
                if vid_fps <= 1.0 or vid_fps > 240.0:
                    vid_fps = fps_nom
                dt_vid = 1.0 / vid_fps
                f_idx = 0
                t_cam0 = time.perf_counter()
                try:
                    while True:
                        ok, bgr = cap.read()
                        if not ok or bgr is None:
                            break
                        ts_val = round(time.perf_counter() - t_cam0, 4) if is_live_cam else round(f_idx * dt_vid, 4)
                        pkt = RawFramePacket(
                            frame_id=f_idx,
                            sequence_name=seq_name,
                            timestamp_s=ts_val,
                            frame_bgr=bgr,
                        )
                        res = pipeline.process_frame(pkt)
                        rec_dict = res.to_json_dict(include_raw_lanes=True)
                        jf.write(json.dumps(rec_dict, ensure_ascii=False) + "\n")
                        total_processed += 1
                        total_det_objs += len(res.objects_3d)
                        _handle_hud_outputs(bgr, rec_dict, vid_fps)
                        f_idx += 1
                except KeyboardInterrupt:
                    pass
                finally:
                    cap.release()
            else:
                raise FileNotFoundError(f"[Headless FAIL-FAST] Source path does not exist: {source_p}")

        if writer is not None:
            writer.release()
        if total_processed == 0:
            raise RuntimeError("[Headless FAIL-FAST] Zero frames were processed!")

        wall_s = time.perf_counter() - t0_wall
        print(
            f"[ADAS Headless COMPLETE] Processed {total_processed} frames in {wall_s:.2f}s "
            f"({total_processed / max(1e-3, wall_s):.2f} FPS) | objects_3d={total_det_objs} | "
            f"backends={pipeline.active_backends} | jsonl={out_jsonl_path}"
        )
        return 0
    finally:
        if mjpeg_srv is not None:
            mjpeg_srv.stop()
        pipeline.close()


def run_headless_kitti_834_fusion_replay(
    ref_jsonl_path: Path,
    depth_npz_path: Path,
    kitti_img_root: Path,
    config_path: Optional[Path],
    out_jsonl_path: Path,
) -> int:
    """Run `ADASPerceptionPipeline.fuse_perception_step` across 100% of the 834 KITTI benchmark frames."""
    cfg_mgr = ADASConfigManager(yaml_path=config_path or (adas_app.CONFIGS_DIR / "adas_default_config.yaml"))
    pipeline = ADASPerceptionPipeline(config_manager=cfg_mgr, fusion_only=True)
    try:
        ref_frames = [json.loads(line) for line in ref_jsonl_path.read_text(encoding="utf-8").splitlines() if line.strip()]
        depth_maps = np.load(str(depth_npz_path))["depth_maps"]
        if len(ref_frames) != 834 or len(depth_maps) != 834:
            raise RuntimeError(
                f"[Headless 834 Replay FAIL-FAST] Expected 834 frames, got {len(ref_frames)} jsonl / {len(depth_maps)} depth!"
            )

        out_jsonl_path.parent.mkdir(parents=True, exist_ok=True)
        t0 = time.perf_counter()
        fus_ms_list: List[float] = []
        with open(out_jsonl_path, "w", encoding="utf-8") as jf:
            for idx, ref in enumerate(ref_frames):
                seq = str(ref["sequence"])
                fidx = int(ref["frame_idx"])
                ts = float(ref["timestamp_s"])
                bgr = _safe_imread_bgr(kitti_img_root / seq / f"{fidx:06d}.png")
                d_map = np.asarray(depth_maps[idx], dtype=np.float32)
                raw_lanes = {int(k): v for k, v in (ref.get("raw_lanes_dict") or {}).items()}
                res = pipeline.fuse_perception_step(
                    frame_bgr=bgr,
                    sequence_name=seq,
                    frame_idx=fidx,
                    timestamp_s=ts,
                    depth_map=d_map,
                    objects_3d=ref["objects_3d"],
                    raw_lanes_dict=raw_lanes,
                    ai_timings_ms=ref.get("timing_ms"),
                    frame_id_str=str(ref["frame_id"]),
                )
                fus_ms_list.append(res.timing_ms.fus)
                jf.write(json.dumps(res.to_json_dict(include_raw_lanes=False), ensure_ascii=False) + "\n")

        wall_s = time.perf_counter() - t0
        med_fus = float(np.median(fus_ms_list))
        mean_fus = float(np.mean(fus_ms_list))
        print(
            f"[ADAS M3 834-Frame Replay COMPLETE] 834/834 frames in {wall_s:.2f}s | "
            f"fus median={med_fus:.3f}ms mean={mean_fus:.3f}ms | out={out_jsonl_path}"
        )
        return 0
    finally:
        pipeline.close()


def run_gpu_init_diagnostics(config_path: Optional[Path], out_log_path: Path) -> int:
    """Probe DXGI/CUDA/NVML/nvidia-smi hardware, initialize all 3 ADAS runners, run 1-frame smoke inference,
    and write a deterministic diagnostic report to both stdout and `out_log_path` (works even in GUI `.exe`)."""
    from adas_app.inference.trt_engine_builder import detect_host_hardware_profile
    from adas_app.io.hardware_monitor import HardwareMonitor, _find_nvidia_smi_binary

    lines: List[str] = []

    def _emit(msg: str = "") -> None:
        lines.append(msg)
        try:
            print(msg)
        except Exception:
            pass

    _emit("=" * 84)
    _emit("KLTN-ADAS GPU & BACKEND INITIALIZATION DIAGNOSTIC REPORT")
    _emit("=" * 84)
    _emit(f"Executable          : {sys.executable}")
    _emit(f"App Root            : {adas_app.APP_ROOT}")
    _emit(f"ONNX Directory      : {adas_app.ONNX_DIR}")
    _emit(f"Engine Cache Dir    : {adas_app.ENGINE_CACHE_DIR}")

    hw = detect_host_hardware_profile()
    smi_bin = _find_nvidia_smi_binary()
    hw_mon = HardwareMonitor(poll_interval_s=1.0)
    snap_hw = hw_mon.sample_once()

    _emit("-" * 84)
    _emit("[1] HOST HARDWARE & RUNTIME PROVIDERS")
    _emit(f"  OS / Arch         : {hw.get('os')} / {hw.get('arch')}")
    _emit(f"  Primary GPU Name  : {hw.get('primary_gpu_name') or '(none)'}")
    _emit(f"  CUDA SM Arch      : {hw.get('gpu_sm_arch')} (has_cuda_runtime={hw.get('has_cuda_runtime')}, has_torch_cuda={hw.get('has_torch_cuda')})")
    _emit(f"  ONNX Runtime Ver  : {hw.get('ort_version') or 'MISSING'}")
    _emit(f"  ORT Providers     : {hw.get('ort_providers')}")
    _emit(f"  DirectML Probe IDs: {hw.get('dml_device_order')}")
    _emit(f"  nvidia-smi Path   : {smi_bin or 'NOT FOUND'}")
    _emit(
        f"  Telemetry Sample  : gpu='{snap_hw.gpu_name}' | vram={snap_hw.gpu_vram_used_mb:.1f}/{snap_hw.gpu_vram_total_mb:.1f} MB "
        f"| temp={snap_hw.gpu_temp_c:.1f} C | util={snap_hw.gpu_util_pct:.1f}%"
    )

    dxgi_list = hw.get("dxgi_gpus", [])
    _emit(f"  DXGI Adapters ({len(dxgi_list)}) :")
    if dxgi_list:
        for g in dxgi_list:
            role = "DISCRETE (dGPU)" if g.get("is_discrete") else "INTEGRATED (iGPU)"
            _emit(
                f"    • device_id={g['device_id']} | {g['name']} | vendor={g['vendor_id']} "
                f"| VRAM={g['vram_total_mb']:.0f} MB | shared={g['shared_mb']:.0f} MB | {role}"
            )
    else:
        _emit("    • (No physical DXGI adapters enumerated)")

    _emit("-" * 84)
    _emit("[2] 3-SUBSYSTEM PIPELINE INITIALIZATION & 1-FRAME SMOKE TEST")
    rc = 0
    cfg_mgr = ADASConfigManager(yaml_path=config_path or (adas_app.CONFIGS_DIR / "adas_default_config.yaml"))
    pipeline: Optional[ADASPerceptionPipeline] = None
    try:
        t0 = time.perf_counter()
        pipeline = ADASPerceptionPipeline(
            config_manager=cfg_mgr,
            fusion_only=False,
            on_build_progress=lambda step_msg: _emit(f"  [Build] {step_msg}"),
        )
        init_s = time.perf_counter() - t0
        _emit(f"  Init Duration     : {init_s:.2f} s")
        _emit(f"  Active Backends   : {pipeline.active_backends}")
        for r_key, r_obj in (("det", pipeline.det_runner), ("depth", pipeline.dep_runner), ("lane", pipeline.lan_runner)):
            prov = getattr(r_obj, "active_provider", type(r_obj).__name__)
            dml_id = getattr(r_obj, "dml_device_id", None)
            onnx_p = getattr(r_obj, "onnx_path", None)
            extra = f", dml_device_id={dml_id}" if prov == "DmlExecutionProvider" else ""
            _emit(f"    • {r_key:<5}: provider={prov}{extra} | model={Path(onnx_p).name if onnx_p else 'N/A'}")

        _emit("  Router Notes / Fallback Trace:")
        if pipeline.notes:
            for nt in pipeline.notes:
                _emit(f"    - {nt}")
        else:
            _emit("    - (No fallback warnings; primary backend succeeded cleanly)")

        # Run 1 deterministic synthetic frame end-to-end
        rng = np.random.default_rng(17)
        synth_bgr = rng.integers(40, 200, size=(375, 1242, 3), dtype=np.uint8)
        pkt = RawFramePacket(
            frame_id=0,
            sequence_name="diag",
            timestamp_s=0.0,
            frame_bgr=synth_bgr,
        )
        res = pipeline.process_frame(pkt)
        tm = res.timing_ms
        _emit(
            f"  1-Frame Smoke Pass: active_backend='{res.active_backend}' | total_ai={tm.total_ai:.2f} ms "
            f"(det={tm.det:.2f}, dep={tm.dep:.2f}, lan={tm.lan:.2f}, fus={tm.fus:.2f})"
        )
    except Exception as exc:
        rc = 1
        _emit(f"  [ERROR] Pipeline diagnostic failed: {type(exc).__name__}: {exc}")
    finally:
        if pipeline is not None:
            pipeline.close()
        else:
            cfg_mgr.close()

    _emit("=" * 84)
    out_log_path.parent.mkdir(parents=True, exist_ok=True)
    out_log_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    _emit(f"Saved diagnostic log -> {out_log_path}")
    return rc


def build_arg_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="KLTN-ADAS Real-Time Application (Windows x64 & NVIDIA Jetson)")
    ap.add_argument("--headless", action="store_true", help="Run in headless CLI mode without launching Qt GUI")
    ap.add_argument(
        "--diagnose-gpu",
        action="store_true",
        help="Probe DXGI/CUDA/DirectML GPUs, test 3 ONNX runners, and write gpu_init_diagnostic.log",
    )
    ap.add_argument(
        "--diag-out",
        type=str,
        default=str(adas_app.RECORDINGS_DIR / "gpu_init_diagnostic.log"),
        help="Output log path for --diagnose-gpu",
    )
    ap.add_argument("--cockpit", action="store_true", help="Launch GUI directly in In-Vehicle Fullscreen Cockpit mode")
    ap.add_argument("--mjpeg-port", type=int, default=0, help="Optional MJPEG HTTP server port in --headless mode (e.g. 8080)")
    ap.add_argument("--mjpeg-host", type=str, default="127.0.0.1", help="Bind host for --mjpeg-port (use 0.0.0.0 on LAN)")
    ap.add_argument("--source", type=str, default="", help="Image directory, video file, USB index ('0'), or 'csi://0'")
    ap.add_argument("--config", type=str, default="", help="Optional path to ADAS 6-block YAML config")
    ap.add_argument(
        "--hud-preset",
        type=str,
        default="",
        choices=["", "DRIVER_MINIMAL", "ADAS_STANDARD", "ENGINEERING_FULL", "CUSTOM"],
        help="Optional HUD preset override on startup",
    )
    ap.add_argument(
        "--out-jsonl",
        type=str,
        default=str(adas_app.RECORDINGS_DIR / "pipeline_replay_frames.jsonl"),
        help="Output FrameRecord v1.0.0 JSONL path",
    )
    ap.add_argument("--out-mp4", type=str, default="", help="Optional rendered HUD MP4 video path")
    ap.add_argument("--warmup", type=int, default=-1, help="Override warmup iterations (-1 uses YAML setting)")
    ap.add_argument(
        "--verify-kitti-replay",
        action="store_true",
        help="Run Stage-M3 834-frame KITTI deterministic fusion verification",
    )
    ap.add_argument("--ref-jsonl", type=str, default="", help="Reference JSONL for --verify-kitti-replay")
    ap.add_argument("--depth-npz", type=str, default="", help="Depth NPZ for --verify-kitti-replay")
    ap.add_argument("--kitti-root", type=str, default="", help="KITTI image_02 root for --verify-kitti-replay")
    return ap


def main(argv: Optional[List[str]] = None) -> int:
    args = build_arg_parser().parse_args(argv)
    cfg_path = Path(args.config) if args.config else None

    if args.diagnose_gpu:
        return run_gpu_init_diagnostics(cfg_path, Path(args.diag_out))

    if args.headless:
        if args.verify_kitti_replay:
            art_root = adas_app.APP_ROOT.parent.parent / "KLTN_ADAS_ARTIFACT"
            ref_j = Path(args.ref_jsonl) if args.ref_jsonl else (art_root / "Pipeline_test_18" / "pipeline_replay_frames.jsonl")
            dep_n = Path(args.depth_npz) if args.depth_npz else (art_root / "Pipeline_test_15" / "depth_maps_834_fp16.npz")
            kit_r = Path(args.kitti_root) if args.kitti_root else (art_root / "KITTI_Tracking_Local" / "training" / "image_02")
            return run_headless_kitti_834_fusion_replay(ref_j, dep_n, kit_r, cfg_path, Path(args.out_jsonl))

        if not args.source:
            raise ValueError("--headless requires either --source <dir_or_video> or --verify-kitti-replay")
        w_iters = args.warmup if args.warmup >= 0 else None
        out_mp4 = Path(args.out_mp4) if args.out_mp4 else None
        return run_headless_live_source(
            args.source,
            cfg_path,
            Path(args.out_jsonl),
            out_mp4,
            w_iters,
            mjpeg_host=args.mjpeg_host,
            mjpeg_port=int(args.mjpeg_port),
            hud_preset=args.hud_preset,
        )

    from PySide6.QtWidgets import QApplication
    from adas_app.ui.main_window import MainWindow

    app = QApplication.instance() or QApplication(sys.argv)
    cfg_mgr = ADASConfigManager(yaml_path=cfg_path or (adas_app.CONFIGS_DIR / "adas_default_config.yaml"))
    if args.hud_preset:
        cfg_mgr.apply_hud_preset(args.hud_preset)
    win = MainWindow(config_manager=cfg_mgr, start_cockpit=bool(args.cockpit))
    win.show()
    return int(app.exec())


if __name__ == "__main__":
    raise SystemExit(main())
