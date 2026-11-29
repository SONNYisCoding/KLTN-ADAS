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
from typing import List, Optional, Tuple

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
    source_path: Path,
    config_path: Optional[Path],
    out_jsonl_path: Path,
    out_mp4_path: Optional[Path] = None,
    warmup_iters: Optional[int] = None,
) -> int:
    cfg_mgr = ADASConfigManager(yaml_path=config_path or (adas_app.CONFIGS_DIR / "adas_default_config.yaml"))
    pipeline = ADASPerceptionPipeline(config_manager=cfg_mgr, fusion_only=False)
    try:
        pipeline.warmup(num_iterations=warmup_iters)
        snap = cfg_mgr.get_snapshot()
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

        with open(out_jsonl_path, "w", encoding="utf-8") as jf:
            if source_path.is_dir():
                frames = _discover_image_frames(source_path)
                if not frames:
                    raise RuntimeError(f"[Headless FAIL-FAST] Zero image files found in {source_path}")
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

                    if out_mp4_path is not None:
                        hud_img = hud_renderer.render(bgr, rec_dict)
                        if writer is None:
                            out_mp4_path.parent.mkdir(parents=True, exist_ok=True)
                            writer = cv2.VideoWriter(
                                str(out_mp4_path),
                                cv2.VideoWriter_fourcc(*"mp4v"),
                                fps_nom,
                                (hud_img.shape[1], hud_img.shape[0]),
                            )
                        writer.write(hud_img)
            elif source_path.is_file():
                cap = cv2.VideoCapture(str(source_path))
                if not cap.isOpened():
                    raise RuntimeError(f"[Headless FAIL-FAST] Could not open video file: {source_path}")
                vid_fps = float(cap.get(cv2.CAP_PROP_FPS) or fps_nom)
                if vid_fps <= 1.0 or vid_fps > 240.0:
                    vid_fps = fps_nom
                dt_vid = 1.0 / vid_fps
                seq_name = source_path.stem
                f_idx = 0
                try:
                    while True:
                        ok, bgr = cap.read()
                        if not ok or bgr is None:
                            break
                        pkt = RawFramePacket(
                            frame_id=f_idx,
                            sequence_name=seq_name,
                            timestamp_s=round(f_idx * dt_vid, 4),
                            frame_bgr=bgr,
                        )
                        res = pipeline.process_frame(pkt)
                        rec_dict = res.to_json_dict(include_raw_lanes=True)
                        jf.write(json.dumps(rec_dict, ensure_ascii=False) + "\n")
                        total_processed += 1
                        total_det_objs += len(res.objects_3d)
                        if out_mp4_path is not None:
                            hud_img = hud_renderer.render(bgr, rec_dict)
                            if writer is None:
                                out_mp4_path.parent.mkdir(parents=True, exist_ok=True)
                                writer = cv2.VideoWriter(
                                    str(out_mp4_path),
                                    cv2.VideoWriter_fourcc(*"mp4v"),
                                    vid_fps,
                                    (hud_img.shape[1], hud_img.shape[0]),
                                )
                            writer.write(hud_img)
                        f_idx += 1
                finally:
                    cap.release()
            else:
                raise FileNotFoundError(f"[Headless FAIL-FAST] Source path does not exist: {source_path}")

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


def build_arg_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="KLTN-ADAS Real-Time Application (Windows x64 & NVIDIA Jetson)")
    ap.add_argument("--headless", action="store_true", help="Run in headless CLI mode without launching Qt GUI")
    ap.add_argument("--source", type=str, default="", help="Image directory or video file for headless live inference")
    ap.add_argument("--config", type=str, default="", help="Optional path to ADAS 6-block YAML config")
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
        return run_headless_live_source(Path(args.source), cfg_path, Path(args.out_jsonl), out_mp4, w_iters)

    raise NotImplementedError(
        "PySide6 GUI mode is scheduled for Stage M5 (`adas_app/ui/main_window.py`). "
        "Use `python -m adas_app.main --headless --source <path>` in Stages M3-M4."
    )


if __name__ == "__main__":
    raise SystemExit(main())
