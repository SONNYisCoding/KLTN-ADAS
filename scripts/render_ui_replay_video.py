#!/usr/bin/env python3
"""
`scripts/render_ui_replay_video.py` — Offscreen PySide6 UI/UX Replay Video Exporter (Windows & Kaggle Linux)
============================================================================================================
Renders 100% of frames from a real `pipeline_replay_frames.jsonl` (e.g., all 21 KITTI sequences = 8,008 frames)
through the authentic `adas_app` PySide6 `MainWindow` (Desktop Split-View `1440x840`, In-Vehicle `Cockpit`
`1440x840`, alternating Desktop/Cockpit `Showcase` `1440x840`, or pure OpenCV `HUD` mode) without requiring a
physical display (`QT_QPA_PLATFORM=offscreen`).

Supports:
  - Shared directory resolution (`--artifact-root`, `--run-name`, `--run-dir`, `--kitti-dir`)
    in addition to explicit `--jsonl`, `--img-root`, and `--out-mp4` paths.
  - Sequence subset filtering (`--sequences 0000,0001,0002,0018,0020`) preserving 100% of frames per sequence.
  - Presentation showcase mode (`--mode showcase`) alternating between Desktop Window and Fullscreen Cockpit UI.
  - Granular HUD layer suppression flags:
    `--no-lane1`, `--no-lane2`, `--no-vl2`, `--no-label`, `--no-out`, `--no-ego`,
    `--no-stack`, `--no-corridor`, `--no-banner`.

Scientific Integrity:
  - Processes 100% of frames in `--jsonl` (zero heuristic slicing).
  - Never fabricates latency, FPS, VRAM, or temperature metrics; presents exact recorded values.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# Configure headless Qt6 offscreen rendering & system TrueType fonts BEFORE importing PySide6
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
if not os.environ.get("QT_QPA_FONTDIR"):
    if sys.platform == "win32":
        win_fonts = Path(os.environ.get("WINDIR", "Windows")) / "Fonts"
        if win_fonts.is_dir():
            os.environ["QT_QPA_FONTDIR"] = str(win_fonts)
    else:
        for cand_font_dir in (
            Path("/usr/share/fonts/truetype/dejavu"),
            Path("/usr/share/fonts/truetype/liberation"),
            Path("/usr/share/fonts"),
        ):
            if cand_font_dir.is_dir():
                os.environ["QT_QPA_FONTDIR"] = str(cand_font_dir)
                break

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import cv2  # noqa: E402
import numpy as np  # noqa: E402
from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtGui import QImage  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

import adas_app  # noqa: E402
from adas_app.core.adas_config_hud import ConfigurableHUDRenderer, HUD_PRESET_TABLE  # noqa: E402
from adas_app.core.config_manager import ADASConfigManager  # noqa: E402
from adas_app.core.contracts import AppLifecycleState, FramePerceptionResult  # noqa: E402
from adas_app.io.audio_alert_worker import AudioAlertWorker  # noqa: E402
from adas_app.ui.i18n import I18nManager  # noqa: E402
from adas_app.ui.main_window import MainWindow  # noqa: E402


def _safe_imread_bgr(path: Path) -> np.ndarray:
    img = cv2.imread(str(path))
    if img is not None:
        return img
    from PIL import Image

    with Image.open(path) as pim:
        rgb = np.array(pim.convert("RGB"), dtype=np.uint8)
    return cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)


def _qpixmap_to_bgr(widget) -> np.ndarray:
    qimg = widget.grab().toImage().convertToFormat(QImage.Format.Format_RGBA8888)
    w, h = qimg.width(), qimg.height()
    bpl = qimg.bytesPerLine()
    buf = qimg.constBits()
    arr = np.frombuffer(buf, dtype=np.uint8).reshape((h, bpl))
    rgba = arr[:, : w * 4].reshape((h, w, 4))
    return cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGR)


def resolve_replay_paths(
    artifact_root: Optional[Path] = None,
    run_name: str = "",
    run_dir: Optional[Path] = None,
    kitti_dir: Optional[Path] = None,
    jsonl_path: Optional[Path] = None,
    img_root: Optional[Path] = None,
    out_mp4: Optional[Path] = None,
    mode: str = "desktop",
    lang: str = "en",
) -> Tuple[Path, Path, Path]:
    """Resolve `(jsonl_path, img_root, out_mp4)` from either shared directory flags or explicit paths."""
    resolved_run_dir: Optional[Path] = Path(run_dir) if run_dir else None
    if resolved_run_dir is None and artifact_root and run_name:
        resolved_run_dir = Path(artifact_root) / run_name
    if resolved_run_dir is None and jsonl_path:
        resolved_run_dir = Path(jsonl_path).parent

    # 1. Resolve JSONL
    if jsonl_path:
        final_jsonl = Path(jsonl_path)
    elif resolved_run_dir is not None:
        final_jsonl = resolved_run_dir / "pipeline_replay_frames.jsonl"
    else:
        raise ValueError(
            "Missing replay JSONL source. Provide `--jsonl <file>`, `--run-dir <dir>`, "
            "or `--artifact-root <dir> --run-name <folder>`."
        )

    # 2. Resolve KITTI image_02 root
    raw_img_root: Optional[Path] = Path(img_root) if img_root else (Path(kitti_dir) if kitti_dir else None)
    if raw_img_root is None and artifact_root:
        for cand in (
            Path(artifact_root) / "KITTI_Tracking_Local" / "training" / "image_02",
            Path(artifact_root) / "training" / "image_02",
            Path(artifact_root) / "image_02",
        ):
            if cand.is_dir():
                raw_img_root = cand
                break
        if raw_img_root is None:
            raw_img_root = Path(artifact_root) / "KITTI_Tracking_Local" / "training" / "image_02"
    if raw_img_root is None:
        raise ValueError(
            "Missing KITTI image directory. Provide `--kitti-dir <dir>`, `--img-root <dir>`, "
            "or `--artifact-root <dir>`."
        )

    # Allow `--kitti-dir` to point either to `KITTI_Tracking_Local/`, `training/`, or directly to `image_02/`
    if (raw_img_root / "training" / "image_02").is_dir():
        final_img_root = raw_img_root / "training" / "image_02"
    elif (raw_img_root / "image_02").is_dir():
        final_img_root = raw_img_root / "image_02"
    else:
        final_img_root = raw_img_root

    # 3. Resolve output MP4 path
    if out_mp4:
        final_out_mp4 = Path(out_mp4)
    else:
        tag_run = (resolved_run_dir.name if resolved_run_dir is not None else "replay").replace(" ", "_")
        out_base = (resolved_run_dir / "visualizations") if resolved_run_dir is not None else adas_app.RECORDINGS_DIR
        final_out_mp4 = out_base / f"adas_app_{mode.lower()}_{tag_run}_{lang.lower()}.mp4"

    return final_jsonl, final_img_root, final_out_mp4


def build_hud_layers_from_flags(
    preset: str = "ENGINEERING_FULL",
    no_lane1: bool = False,
    no_lane2: bool = False,
    no_vl2: bool = False,
    no_label: bool = False,
    no_out: bool = False,
    no_ego: bool = False,
    no_stack: bool = False,
    no_corridor: bool = False,
    no_banner: bool = False,
) -> Tuple[str, Dict[str, Any]]:
    """Build `(effective_preset_mode, layers_dict)` applying all `--no-*` suppression overrides."""
    preset_u = str(preset).upper()
    layers: Dict[str, Any] = dict(HUD_PRESET_TABLE.get(preset_u, HUD_PRESET_TABLE["ENGINEERING_FULL"]))
    any_override = False

    if no_lane1:
        layers["show_physical_lane_1"] = False
        any_override = True
    if no_lane2:
        layers["show_physical_lane_2"] = False
        any_override = True
    if no_vl2:
        layers["show_virtual_lane_2"] = False
        any_override = True
    if no_label:
        layers["show_object_distance_ttc"] = False
        any_override = True
    if no_out:
        layers["show_out_of_lane_objects_dist"] = False
        any_override = True
    if no_ego:
        layers["show_in_lane_objects_dist"] = False
        any_override = True
    if no_stack:
        layers["show_right_target_stack"] = False
        any_override = True
    if no_corridor:
        layers["show_ego_corridor_fill"] = False
        layers["show_ego_corridor_borders"] = False
        layers["show_clothoid_centerline"] = False
        any_override = True
    if no_banner:
        layers["show_top_telemetry_banner"] = False
        any_override = True

    eff_mode = "CUSTOM" if any_override else preset_u
    return eff_mode, layers


def _apply_running_visual_state(win: MainWindow, active_tab_idx: int) -> None:
    """Display authentic RUNNING transport button styling while replaying recorded JSONL frames."""
    tr = win.i18n.tr
    win._lifecycle_state = AppLifecycleState.RUNNING_LIVE
    win.btn_start.setEnabled(False)
    win.btn_start.setText(tr("window.btn_running"))
    win.btn_pause.setEnabled(True)
    win.btn_pause.setChecked(False)
    win.btn_pause.setText(tr("window.btn_pause"))
    win.btn_stop.setEnabled(True)
    win.btn_stop.setText(tr("window.btn_stop"))

    win.btn_ck_stop.setText(tr("cockpit.btn_stop"))
    win.btn_ck_stop.setObjectName("StopBtn")
    st = win.btn_ck_stop.style()
    if st is not None:
        st.unpolish(win.btn_ck_stop)
        st.polish(win.btn_ck_stop)

    if 0 <= active_tab_idx < win.right_sidebar.count():
        win.right_sidebar.setCurrentIndex(active_tab_idx)


def render_replay_video(
    jsonl_path: Path,
    img_root: Path,
    out_mp4: Path,
    mode: str = "desktop",
    lang: str = "en",
    preset: str = "ENGINEERING_FULL",
    layer_flags: Optional[Dict[str, bool]] = None,
    fps: float = 10.0,
    width: int = 1440,
    height: int = 840,
    active_tab: int = 0,
    backend_label: str = "onnx_trt_t4",
    sequences: Optional[List[str]] = None,
) -> Path:
    if not jsonl_path.is_file():
        raise FileNotFoundError(f"Replay JSONL not found: {jsonl_path}")
    if not img_root.is_dir():
        raise FileNotFoundError(f"Image root directory not found: {img_root}")

    records: List[Dict[str, Any]] = [
        json.loads(ln) for ln in jsonl_path.read_text(encoding="utf-8").splitlines() if ln.strip()
    ]
    if sequences:
        seq_allow = {str(s).strip() for s in sequences if str(s).strip()}
        records = [r for r in records if str(r.get("sequence", "")).strip() in seq_allow]
    if not records:
        raise RuntimeError(f"Zero records found in {jsonl_path} (sequences={sequences})")

    fl = layer_flags or {}
    eff_mode, base_layers = build_hud_layers_from_flags(
        preset=preset,
        no_lane1=bool(fl.get("no_lane1", False)),
        no_lane2=bool(fl.get("no_lane2", False)),
        no_vl2=bool(fl.get("no_vl2", False)),
        no_label=bool(fl.get("no_label", False)),
        no_out=bool(fl.get("no_out", False)),
        no_ego=bool(fl.get("no_ego", False)),
        no_stack=bool(fl.get("no_stack", False)),
        no_corridor=bool(fl.get("no_corridor", False)),
        no_banner=bool(fl.get("no_banner", False)),
    )

    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    mode_l = mode.strip().lower()
    t0 = time.perf_counter()

    # Pure OpenCV HUD-only mode (no Qt overhead)
    if mode_l == "hud":
        cfg_mgr = ADASConfigManager(yaml_path=adas_app.CONFIGS_DIR / "profiles" / "kitti_p2_calibrated.yaml")
        hud_cfg = {"language": lang, "preset_mode": eff_mode, "layers": base_layers}
        renderer = ConfigurableHUDRenderer(
            hud_cfg=hud_cfg,
            ext_cfg=cfg_mgr.get_snapshot().yaml_dict["mounting_extrinsics"],
        )
        writer: Optional[cv2.VideoWriter] = None
        prev_seq = None
        try:
            for idx, rec in enumerate(records):
                seq = str(rec["sequence"])
                fidx = int(rec["frame_idx"])
                if seq != prev_seq:
                    renderer.reset_state()
                    prev_seq = seq
                bgr = _safe_imread_bgr(img_root / seq / f"{fidx:06d}.png")
                hud_img = renderer.render(bgr, rec)
                h_ev, w_ev = hud_img.shape[0] & ~1, hud_img.shape[1] & ~1
                frame_out = np.ascontiguousarray(hud_img[:h_ev, :w_ev])
                if writer is None:
                    writer = cv2.VideoWriter(str(out_mp4), cv2.VideoWriter_fourcc(*"mp4v"), float(fps), (w_ev, h_ev))
                writer.write(frame_out)
                if (idx + 1) % 200 == 0 or (idx + 1) == len(records):
                    print(f"[HUD Render] {idx + 1}/{len(records)} frames ({time.perf_counter() - t0:.1f}s)")
        finally:
            if writer is not None:
                writer.release()
        wall = time.perf_counter() - t0
        sz_mb = out_mp4.stat().st_size / (1024.0 * 1024.0)
        print(f"[DONE] Saved {out_mp4} ({sz_mb:.2f} MB, {len(records)} frames @ {fps:.1f} FPS in {wall:.1f}s)")
        return out_mp4

    # Full PySide6 UI mode (`desktop` or `cockpit`)
    app = QApplication.instance() or QApplication([])
    with tempfile.TemporaryDirectory() as tmp:
        tmp_yaml = Path(tmp) / "replay_ui.yaml"
        src_profile = adas_app.CONFIGS_DIR / "profiles" / "kitti_p2_calibrated.yaml"
        tmp_yaml.write_text(src_profile.read_text(encoding="utf-8"), encoding="utf-8")

        cfg_mgr = ADASConfigManager(yaml_path=tmp_yaml, debounce_s=0.0)
        cfg_mgr.update_values(
            {
                "hud_display": {
                    "language": lang,
                    "preset_mode": eff_mode,
                    "layers": base_layers,
                }
            },
            persist=False,
        )

        aud = AudioAlertWorker(sounds_dir=Path(tmp) / "sounds", enabled=False, player_override=lambda _k, _p: None)
        i18n = I18nManager(initial_lang=lang)
        win = MainWindow(config_manager=cfg_mgr, pipeline=None, start_cockpit=False, audio_worker=aud, i18n=i18n)

        seq_idx = win.panel_source.cmb_source_type.findData("IMAGE_SEQUENCE")
        if seq_idx >= 0:
            win.panel_source.cmb_source_type.setCurrentIndex(seq_idx)
        win.panel_source.edt_uri.setText(str(img_root.name))

        w_ev, h_ev = int(width) & ~1, int(height) & ~1
        if mode_l == "cockpit":
            win.set_cockpit_mode(True)
            win.setWindowState(Qt.WindowState.WindowNoState)
        win.resize(w_ev, h_ev)
        win.show()
        _apply_running_visual_state(win, active_tab_idx=active_tab)
        app.processEvents()

        writer = cv2.VideoWriter(str(out_mp4), cv2.VideoWriter_fourcc(*"mp4v"), float(fps), (w_ev, h_ev))
        if not writer.isOpened():
            raise RuntimeError(f"Failed to open VideoWriter for {out_mp4}")

        prev_seq = None
        seq_counts: Dict[str, int] = {}
        seq_order: List[str] = []
        for _r in records:
            _sq = str(_r["sequence"])
            if _sq not in seq_counts:
                seq_order.append(_sq)
            seq_counts[_sq] = seq_counts.get(_sq, 0) + 1
        seq_pos_in_order = {sq: i for i, sq in enumerate(seq_order)}
        seq_frame_seen: Dict[str, int] = {}
        cur_cockpit_state = (mode_l == "cockpit")

        try:
            for idx, rec in enumerate(records):
                seq = str(rec["sequence"])
                fidx = int(rec["frame_idx"])
                if seq != prev_seq:
                    win.hud_renderer.reset_state()
                    prev_seq = seq
                local_f = seq_frame_seen.get(seq, 0)
                seq_frame_seen[seq] = local_f + 1

                if mode_l == "showcase":
                    s_ord = seq_pos_in_order.get(seq, 0)
                    tot_in_seq = seq_counts.get(seq, 1)
                    base_cockpit = (s_ord % 2 == 1)
                    # For long sequences (>= 400 frames), toggle once cleanly at midpoint to showcase live switching
                    want_cockpit = (not base_cockpit) if (tot_in_seq >= 400 and local_f >= (tot_in_seq // 2)) else base_cockpit
                    if want_cockpit != cur_cockpit_state:
                        win.set_cockpit_mode(want_cockpit)
                        win.setWindowState(Qt.WindowState.WindowNoState)
                        win.resize(w_ev, h_ev)
                        cur_cockpit_state = want_cockpit
                        app.processEvents()

                bgr = _safe_imread_bgr(img_root / seq / f"{fidx:06d}.png")
                res = FramePerceptionResult.from_json_dict(rec)
                res.frame_bgr = bgr
                res.active_backend = backend_label
                win.inject_perception_result(res, record_to_blackbox=False)
                app.processEvents()

                ui_bgr = _qpixmap_to_bgr(win)
                if ui_bgr.shape[1] != w_ev or ui_bgr.shape[0] != h_ev:
                    ui_bgr = cv2.resize(ui_bgr, (w_ev, h_ev), interpolation=cv2.INTER_AREA)
                writer.write(ui_bgr)

                if (idx + 1) % 200 == 0 or (idx + 1) == len(records):
                    el = time.perf_counter() - t0
                    print(
                        f"[UI {mode_l.upper()} Render] {idx + 1}/{len(records)} frames in {el:.1f}s "
                        f"({(idx + 1) / max(0.1, el):.1f} fps render speed)"
                    )
        finally:
            writer.release()
            win.close()
            app.processEvents()

    wall = time.perf_counter() - t0
    sz_mb = out_mp4.stat().st_size / (1024.0 * 1024.0)
    print(f"[DONE] Saved {out_mp4} ({sz_mb:.2f} MB, {len(records)} frames @ {fps:.1f} FPS in {wall:.1f}s)")
    return out_mp4


def build_arg_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        description="Export KLTN-ADAS PySide6 UI/UX Replay Video from Experiment JSONL (Windows & Kaggle Linux)"
    )
    # Shared directory path flags
    path_grp = ap.add_argument_group("Input / Output Path Options")
    path_grp.add_argument(
        "--artifact-root",
        type=str,
        default="",
        help="Common root directory containing both experiment folders (e.g. Pipeline_test_v5.4) and KITTI_Tracking_Local",
    )
    path_grp.add_argument(
        "--run-name",
        type=str,
        default="",
        help="Experiment subfolder inside --artifact-root (e.g. Pipeline_test_v5.4)",
    )
    path_grp.add_argument(
        "--run-dir",
        type=str,
        default="",
        help="Direct path to experiment result folder containing pipeline_replay_frames.jsonl",
    )
    path_grp.add_argument(
        "--kitti-dir",
        type=str,
        default="",
        help="Path to KITTI root (auto-resolves training/image_02) or directly to image_02",
    )
    path_grp.add_argument("--jsonl", type=str, default="", help="Explicit override path to pipeline_replay_frames.jsonl")
    path_grp.add_argument("--img-root", type=str, default="", help="Explicit override path to <seq>/<frame:06d>.png root")
    path_grp.add_argument("--out-mp4", type=str, default="", help="Explicit output MP4 path (defaults inside <run-dir>/visualizations/)")

    # Presentation & UI mode flags
    ui_grp = ap.add_argument_group("UI Mode & Video Options")
    ui_grp.add_argument("--mode", type=str, default="desktop", choices=["desktop", "cockpit", "showcase", "hud"], help="Render mode")
    ui_grp.add_argument("--sequences", type=str, default="", help="Optional comma-separated KITTI sequence IDs to include (e.g. 0000,0001,0002,0018,0020)")
    ui_grp.add_argument("--lang", type=str, default="en", help="UI language code (en, vi, or custom locale)")
    ui_grp.add_argument(
        "--preset",
        type=str,
        default="ENGINEERING_FULL",
        choices=["DRIVER_MINIMAL", "ADAS_STANDARD", "ENGINEERING_FULL"],
        help="Base HUD preset before applying --no-* overrides",
    )
    ui_grp.add_argument("--fps", type=float, default=10.0, help="Output video FPS (KITTI native = 10.0)")
    ui_grp.add_argument("--width", type=int, default=1440, help="UI window width in pixels (desktop/cockpit)")
    ui_grp.add_argument("--height", type=int, default=840, help="UI window height in pixels (desktop/cockpit)")
    ui_grp.add_argument("--tab", type=int, default=0, help="Active right sidebar tab (0=Source, 1=Calib, 2=HUD, 3=Safety)")
    ui_grp.add_argument("--backend-label", type=str, default="onnx_trt_t4", help="Backend label shown in status bar")

    # Granular HUD layer suppression flags
    layer_grp = ap.add_argument_group("Granular HUD Layer Suppression Flags")
    layer_grp.add_argument("--no-lane1", action="store_true", help="Hide physical left lane (Lane 1)")
    layer_grp.add_argument("--no-lane2", action="store_true", help="Hide physical right lane (Lane 2)")
    layer_grp.add_argument("--no-vl2", action="store_true", help="Hide depth-based virtual right obstacle edge (Virtual Lane 2)")
    layer_grp.add_argument("--no-label", action="store_true", help="Hide distance/ID/TTC text pills on 3D object boxes")
    layer_grp.add_argument("--no-out", action="store_true", help="Hide all out-of-lane [OUT] boxes, pills, and stack cards")
    layer_grp.add_argument("--no-ego", action="store_true", help="Hide all in-lane [EGO] boxes, pills, and stack cards")
    layer_grp.add_argument("--no-stack", action="store_true", help="Hide right-side 8-row dynamic target stack column")
    layer_grp.add_argument("--no-corridor", action="store_true", help="Hide Clothoid ego safety corridor fill, borders & centerline")
    layer_grp.add_argument("--no-banner", action="store_true", help="Hide top 2-row engineering telemetry banner")
    return ap


def main(argv: Optional[List[str]] = None) -> int:
    args = build_arg_parser().parse_args(argv)
    jsonl_p, img_p, out_p = resolve_replay_paths(
        artifact_root=Path(args.artifact_root) if args.artifact_root else None,
        run_name=args.run_name,
        run_dir=Path(args.run_dir) if args.run_dir else None,
        kitti_dir=Path(args.kitti_dir) if args.kitti_dir else None,
        jsonl_path=Path(args.jsonl) if args.jsonl else None,
        img_root=Path(args.img_root) if args.img_root else None,
        out_mp4=Path(args.out_mp4) if args.out_mp4 else None,
        mode=args.mode,
        lang=args.lang,
    )
    render_replay_video(
        jsonl_path=jsonl_p,
        img_root=img_p,
        out_mp4=out_p,
        mode=args.mode,
        lang=args.lang,
        preset=args.preset,
        layer_flags={
            "no_lane1": bool(args.no_lane1),
            "no_lane2": bool(args.no_lane2),
            "no_vl2": bool(args.no_vl2),
            "no_label": bool(args.no_label),
            "no_out": bool(args.no_out),
            "no_ego": bool(args.no_ego),
            "no_stack": bool(args.no_stack),
            "no_corridor": bool(args.no_corridor),
            "no_banner": bool(args.no_banner),
        },
        fps=float(args.fps),
        width=int(args.width),
        height=int(args.height),
        active_tab=int(args.tab),
        backend_label=args.backend_label,
        sequences=[s.strip() for s in args.sequences.split(",") if s.strip()] if args.sequences else None,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
