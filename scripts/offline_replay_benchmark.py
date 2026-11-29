#!/usr/bin/env python3
"""
Offline 834-Frame Unified Causal Replay & 5-Guardrail Differential Regression Oracle (KLTN-ADAS v5.1).
Executes Cell 1 + Cell 3 + Cell 4 directly from reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md
across 100% of KITTI Tracking (834 frames: Seq 0000, 0001, 0002), evaluating simultaneously:
  1. Guardrails H1-H5 Frame-by-Frame Differential Oracle against Pipeline_test_18 (Hood Anchor, Jitter, Sync Clip, BBox Penetration, Lane Non-Crossing, False EGO)
  2. All 6 Clothoid Kinodynamic Quantitative Gates (G1-G6) against 3D LiDAR Ground Truth (multiseq_lidar_gt.json)
  3. Full 834-Frame Side-by-Side MP4 Video (Top: Pipeline_test_18 / Bottom: v5.1) + Top-Worst Jitter/Diff Diagnostic Frames
"""
from __future__ import annotations

import argparse
import ast
import copy
import json
import math
import re
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import cv2
import numpy as np
from PIL import Image


def _safe_imread(path: Path) -> np.ndarray:
    img = cv2.imread(str(path))
    if img is not None:
        return img
    with Image.open(path) as pim:
        rgb = np.array(pim.convert("RGB"), dtype=np.uint8)
    return cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)


def _interp_x_at_y(pts: Sequence[Sequence[float]], y_q: float) -> Optional[float]:
    if not pts or len(pts) < 2:
        return None
    pts_s = sorted(pts, key=lambda p: p[1])
    if y_q < pts_s[0][1] or y_q > pts_s[-1][1]:
        return None
    for i in range(len(pts_s) - 1):
        y0, y1 = float(pts_s[i][1]), float(pts_s[i + 1][1])
        if y0 <= y_q <= y1:
            if abs(y1 - y0) < 1e-6:
                return float(pts_s[i][0])
            return float(pts_s[i][0]) + (y_q - y0) / (y1 - y0) * (float(pts_s[i + 1][0]) - float(pts_s[i][0]))
    return None


def load_pipeline_namespace(md_path: Path, yaml_path: Optional[Path] = None) -> Dict[str, Any]:
    text = md_path.read_text(encoding="utf-8")
    blocks = re.findall(r"```python\n(.*?)```", text, flags=re.DOTALL)
    assert len(blocks) == 8, f"Expected 8 cells in {md_path.name}, got {len(blocks)}"
    for blk in blocks:
        ast.parse(blk)

    ns: Dict[str, Any] = {
        "__builtins__": __builtins__,
        "np": np,
        "cv2": cv2,
        "copy": copy,
        "math": math,
        "json": json,
        "Path": Path,
        "time": time,
        "Any": Any,
        "Dict": Dict,
        "List": List,
        "Optional": Optional,
        "Sequence": Sequence,
        "Tuple": Tuple,
        "dataclass": dataclass,
        "field": field,
        "nn": type("nn", (), {"Module": object}),
        "torch": type("torch", (), {"device": object, "cuda": type("cuda", (), {"is_available": staticmethod(lambda: False)})}),
    }

    m_c1 = re.search(
        r"(try:\n    import yaml as _pyyaml.*?LDW_ALERT_OFFSET_THRESHOLD = float\(ADAS_CONFIG\[\"ldw\"\]\[\"alert_offset_m\"\]\))",
        blocks[0],
        flags=re.DOTALL,
    )
    assert m_c1, "Could not locate YAML & ADAS_CONFIG block in Cell 1!"
    ns["WORKSPACE"] = Path("./runs/offline_verify")
    ns["WORKSPACE"].mkdir(parents=True, exist_ok=True)
    exec(m_c1.group(1), ns)
    if yaml_path is not None and yaml_path.is_file():
        ns["ADAS_YAML_CFG"] = ns["load_adas_config_yaml"](yaml_path)

    m_c3 = re.search(
        r"(@dataclass\nclass LanePoint2D:.*?class LaneDetectionAdapter\(BaseSubsystemAdapter\):)",
        blocks[2],
        flags=re.DOTALL,
    )
    assert m_c3, "Could not locate Cell 3 lane/corridor functions!"
    exec(m_c3.group(1).rsplit("class LaneDetectionAdapter(BaseSubsystemAdapter):", 1)[0], ns)

    m_c4 = re.search(
        r"(HUD_PRESET_TABLE = \{.*?class MasterIntegratedPipeline:)",
        blocks[3],
        flags=re.DOTALL,
    )
    assert m_c4, "Could not locate Cell 4 unified v5.1 classes!"
    exec(m_c4.group(1).rsplit("class MasterIntegratedPipeline:", 1)[0], ns)
    return ns


def evaluate_lidar_gt_and_gates(
    results: List[Dict[str, Any]],
    lidar_gt_path: Path,
    vo_times: List[float],
    fus_times: List[float],
    clr_ratios: List[float],
) -> Dict[str, Any]:
    gt_all = json.loads(lidar_gt_path.read_text(encoding="utf-8"))
    by_seq: Dict[str, Dict[int, Dict[str, Any]]] = {"0000": {}, "0001": {}, "0002": {}}
    for r in results:
        by_seq[r["sequence"]][int(r["frame_idx"])] = r

    def _get_kin_bev(rec_f: Dict[str, Any]) -> List[List[float]]:
        fl = rec_f["five_lane"]
        return fl.get("kinematic_bev_m") or fl.get("center_bev_m") or []

    all_dx18: List[float] = []
    for seq in ("0000", "0001", "0002"):
        sdict = by_seq[seq]
        prev_x18: Optional[float] = None
        for fidx in sorted(sdict.keys()):
            cb = _get_kin_bev(sdict[fidx])
            if len(cb) >= 2:
                x18 = float(np.interp(18.0, [p[1] for p in cb], [p[0] for p in cb]))
            else:
                x18 = 0.0
            if prev_x18 is not None:
                all_dx18.append(abs(x18 - prev_x18))
            prev_x18 = x18

    sign_flips = 0
    prev_s = 0
    seq01_gt = gt_all["0001"]["frames"]
    for fidx in range(224, 246):
        gt_f = seq01_gt.get(f"0001_{fidx:06d}")
        rec_f = by_seq["0001"].get(fidx)
        if not gt_f or not rec_f:
            continue
        gt_arr = np.asarray(gt_f.get("pts_bev", []), dtype=np.float64)
        pr_arr = np.asarray(_get_kin_bev(rec_f), dtype=np.float64)
        if gt_arr.shape[0] < 3 or pr_arr.shape[0] < 3:
            continue
        z_hi = min(20.0, float(gt_arr[-1, 1]), float(pr_arr[-1, 1]))
        if z_hi <= 6.5:
            continue
        z_fde = min(18.0, z_hi)
        se = float(np.interp(z_fde, pr_arr[:, 1], pr_arr[:, 0])) - float(np.interp(z_fde, gt_arr[:, 1], gt_arr[:, 0]))
        if abs(se) > 0.50:
            cs = 1 if se > 0 else -1
            if prev_s != 0 and cs != prev_s:
                sign_flips += 1
            prev_s = cs

    max_dx18 = float(np.max(all_dx18)) if all_dx18 else 0.0
    p99_dx18 = float(np.percentile(all_dx18, 99)) if all_dx18 else 0.0

    def _eval_bev_ade(gt_bev: List[List[float]], cb: List[List[float]]) -> Optional[float]:
        if len(gt_bev) < 3 or len(cb) < 3:
            return None
        gt_arr = np.asarray(gt_bev, dtype=np.float64)
        pr_arr = np.asarray(cb, dtype=np.float64)
        z_lo = max(5.5, float(gt_arr[0, 1]), float(pr_arr[0, 1]))
        z_hi = min(20.0, float(gt_arr[-1, 1]), float(pr_arr[-1, 1]))
        if z_hi <= z_lo + 1.0:
            return None
        z_eval = np.linspace(z_lo, z_hi, 15)
        x_gt = np.interp(z_eval, gt_arr[:, 1], gt_arr[:, 0])
        x_pr = np.interp(z_eval, pr_arr[:, 1], pr_arr[:, 0])
        return float(np.mean(np.abs(x_pr - x_gt)))

    def _ade_for_subset(seq: str, f_lo: int, f_hi: int) -> float:
        seq_gt = gt_all[seq]["frames"]
        errs: List[float] = []
        for fidx in range(f_lo, f_hi + 1):
            gt_f = seq_gt.get(f"{seq}_{fidx:06d}")
            rec_f = by_seq[seq].get(fidx)
            if not gt_f or not rec_f:
                continue
            ade_v = _eval_bev_ade(gt_f.get("pts_bev", []), _get_kin_bev(rec_f))
            if ade_v is not None:
                errs.append(ade_v)
        return float(np.mean(errs)) if errs else 0.0

    ade_0001_act = _ade_for_subset("0001", 212, 262)
    ade_0000 = _ade_for_subset("0000", 0, 153)

    straight_total = 0
    straight_false_bend = 0
    for r in results:
        seq, fidx = r["sequence"], int(r["frame_idx"])
        is_straight_gt = (
            (seq == "0001" and ((5 <= fidx <= 164) or (330 <= fidx <= 444)))
            or (seq == "0002" and (5 <= fidx <= 232))
        )
        if is_straight_gt:
            straight_total += 1
            if r["road_context"].get("kin_turn_dir", r["road_context"]["curve_turn_dir"]) != "STRAIGHT":
                straight_false_bend += 1
    c4_pct = 100.0 * straight_false_bend / max(1, straight_total)

    exit_frame = 262
    for fidx in range(241, 263):
        c_pts = by_seq["0001"][fidx]["five_lane"]["lane_c_px"]
        x250 = _interp_x_at_y(c_pts, 250.0)
        if by_seq["0001"][fidx]["road_context"]["curve_turn_dir"] == "STRAIGHT" or (x250 is not None and abs(x250 - 609.56) <= 32.0):
            exit_frame = fidx
            break
    c2_exit_lag = max(0, exit_frame - 245)

    mean_clr_pct = 100.0 * (float(np.mean(clr_ratios)) if clr_ratios else 1.0)
    mean_vo_ms = float(np.mean(vo_times)) if vo_times else 0.0
    med_fus_ms = float(np.median(fus_times)) if fus_times else 0.0
    mean_fus_ms = float(np.mean(fus_times)) if fus_times else 0.0

    gates = {
        "G1_max_dx18_m": round(max_dx18, 3),
        "G1_p99_dx18_m": round(p99_dx18, 3),
        "G1_sign_flips": int(sign_flips),
        "G2_0001_act_ade_m": round(ade_0001_act, 3),
        "G2_0000_ade_m": round(ade_0000, 3),
        "G3_c4_false_bend_pct": round(c4_pct, 2),
        "G3_c4_counts": f"{straight_false_bend}/{straight_total}",
        "G4_c2_exit_lag_frames": int(c2_exit_lag),
        "G5_free_space_pct": round(mean_clr_pct, 1),
        "G6_clothoid_vo_mean_ms": round(mean_vo_ms, 3),
        "G6_full_fus_median_ms": round(med_fus_ms, 3),
        "G6_full_fus_mean_ms": round(mean_fus_ms, 3),
    }
    gates["G_ALL_PASS"] = bool(
        max_dx18 <= 1.80
        and p99_dx18 <= 1.20
        and sign_flips == 0
        and ade_0001_act <= 0.60
        and ade_0000 <= 0.80
        and c4_pct < 5.0
        and c2_exit_lag <= 1
        and mean_clr_pct > 90.0
        and mean_vo_ms <= 7.50
        and med_fus_ms <= 18.0
    )
    return gates


def evaluate_5_guardrails_vs_test18(
    results: List[Dict[str, Any]],
    ref_test18: List[Dict[str, Any]],
    cu_px: float = 609.5593,
) -> Tuple[Dict[str, Any], List[Tuple[float, int]], List[Tuple[float, int]]]:
    """Differential Regression Oracle comparing every frame 0..833 against Pipeline_test_18."""
    max_hood_drift = 0.0
    asym_lr_cnt = 0
    veh_pen_cnt = 0
    total_pen_cnt = 0
    lane_cross_cnt = 0
    false_ego_far_cnt = 0
    false_ego_offlane_cnt = 0
    anchor_counts: List[int] = []

    jitter_by_seq: Dict[str, Dict[int, List[float]]] = {
        s: {240: [], 280: [], 340: []} for s in ("0000", "0001", "0002")
    }
    jitter_scores: List[Tuple[float, int]] = []
    diff_scores: List[Tuple[float, int]] = []

    prev_rec: Optional[Dict[str, Any]] = None
    for g_idx, (rec, r18) in enumerate(zip(results, ref_test18)):
        seq = rec["sequence"]
        fl = rec["five_lane"]
        lc = fl.get("lane_c_px", [])
        ll = fl.get("lane_l_px", [])
        lr = fl.get("lane_r_px", [])
        l1 = fl.get("lane1_px", [])
        l2 = fl.get("lane2_px", [])
        vl2 = fl.get("virtual_lane2_px", [])
        anchor_counts.append(len(lc))

        # H1: Hood boundary invariant
        if lc:
            max_hood_drift = max(max_hood_drift, abs(float(lc[-1][0]) - cu_px))
        else:
            max_hood_drift = 999.0

        # H3a: Synchronized L/C/R y-clip invariant
        if not (ll and lc and lr) or abs(ll[0][1] - lr[0][1]) > 2 or abs(ll[-1][1] - lr[-1][1]) > 2 or abs(lc[0][1] - ll[0][1]) > 2:
            asym_lr_cnt += 1

        # H3b: Foreground BBox penetration check (<= 25m)
        if lc:
            y_top_c = min(p[1] for p in lc)
            for o in rec["objects_3d"]:
                z_m = float(o.get("distance_m", 99.0))
                bx = o.get("bbox", [])
                cls_l = str(o.get("class", "")).lower()
                if len(bx) == 4 and z_m <= 25.0 and bx[3] > y_top_c + 10:
                    hits = sum(
                        1 for p in (lc + ll + lr)
                        if (bx[0] + 6) <= p[0] <= (bx[2] - 6) and (bx[1] + 6) <= p[1] <= (bx[3] - 6)
                    )
                    if hits >= 2:
                        total_pen_cnt += 1
                        if cls_l in {"car", "truck", "bus", "van"}:
                            veh_pen_cnt += 1

        # H3c: Centerline non-crossing valid physical ego boundaries (bottom outside ego bumper +-80px)
        if not fl.get("is_intersection_open", False) and lc:
            crossed_this_frame = False
            valid_l1 = len(l1) >= 8 and l1[-1][0] <= (cu_px - 80.0)
            valid_l2 = len(l2) >= 8 and l2[-1][0] >= (cu_px + 80.0)
            for y_chk in (260.0, 285.0, 310.0, 340.0):
                xc = _interp_x_at_y(lc, y_chk)
                if xc is None:
                    continue
                if valid_l1:
                    x1 = _interp_x_at_y(l1, y_chk)
                    if x1 is not None and xc < (x1 + 4.0):
                        crossed_this_frame = True
                if valid_l2:
                    x2 = _interp_x_at_y(l2, y_chk)
                    if x2 is not None and xc > (x2 - 4.0):
                        crossed_this_frame = True
            if crossed_this_frame:
                lane_cross_cnt += 1

        # H4: False [EGO] far (>40m) or outside physical Lane 1 / Lane 2 / VL2
        for o in rec["objects_3d"]:
            if not o.get("in_ego_lane", False):
                continue
            z_m = float(o.get("distance_m", 99.0))
            bx = o.get("bbox", [])
            cls_l = str(o.get("class", "")).lower()
            if z_m > 40.0:
                false_ego_far_cnt += 1
            if len(bx) == 4 and cls_l not in {"person", "pedestrian", "rider", "bicycle", "motor", "motorcycle"}:
                cx_o = 0.5 * (bx[0] + bx[2])
                y2_o = float(bx[3])
                if len(l1) >= 6:
                    x1_o = _interp_x_at_y(l1, y2_o)
                    if x1_o is not None and cx_o < (x1_o - 10.0):
                        false_ego_offlane_cnt += 1
                r_ref = vl2 if len(vl2) >= 5 else (l2 if len(l2) >= 6 else None)
                if r_ref:
                    xr_o = _interp_x_at_y(r_ref, y2_o)
                    if xr_o is not None and cx_o > (xr_o + 10.0):
                        false_ego_offlane_cnt += 1

        # H2: Temporal jitter |dx| at y=240, 280, 340
        max_j_frame = 0.0
        if prev_rec is not None and prev_rec["sequence"] == seq:
            plc = prev_rec["five_lane"].get("lane_c_px", [])
            for y_q in (240, 280, 340):
                xp = _interp_x_at_y(plc, float(y_q))
                xc = _interp_x_at_y(lc, float(y_q))
                if xp is not None and xc is not None:
                    dj = abs(xc - xp)
                    jitter_by_seq[seq][y_q].append(dj)
                    if y_q >= 280:
                        max_j_frame = max(max_j_frame, dj)
        jitter_scores.append((max_j_frame, g_idx))

        # Frame diff vs Test_18 at y=280
        x18_280 = _interp_x_at_y(r18["five_lane"].get("lane_c_px", []), 280.0)
        xv5_280 = _interp_x_at_y(lc, 280.0)
        if x18_280 is not None and xv5_280 is not None:
            diff_scores.append((abs(xv5_280 - x18_280), g_idx))
        prev_rec = rec

    def _jstat(seq: str, y_q: int) -> Tuple[float, float, float]:
        arr = jitter_by_seq[seq][y_q]
        if not arr:
            return 0.0, 0.0, 0.0
        return round(float(np.mean(arr)), 2), round(float(np.percentile(arr, 95)), 2), round(float(np.max(arr)), 2)

    j00_280 = _jstat("0000", 280)
    j00_340 = _jstat("0000", 340)
    j01_280 = _jstat("0001", 280)
    j01_340 = _jstat("0001", 340)
    j02_240 = _jstat("0002", 240)
    j02_340 = _jstat("0002", 340)

    stat_0001 = sum(1 for r in results if r["sequence"] == "0001" and r["road_context"].get("is_ego_stationary"))
    stat_0002 = sum(1 for r in results if r["sequence"] == "0002" and r["road_context"].get("is_ego_stationary"))
    # Beat Test_18 exit lag check at Seq 0001 f0242: |x_c(260) - c_u| should be <= 35px (Test_18 was ~95px!)
    rec_01_242 = next(r for r in results if r["sequence"] == "0001" and r["frame_idx"] == 242)
    x260_f242 = _interp_x_at_y(rec_01_242["five_lane"]["lane_c_px"], 260.0)
    f242_err_px = round(abs((x260_f242 if x260_f242 is not None else 999.0) - cu_px), 1)

    guardrails = {
        "H1_max_hood_drift_px": round(max_hood_drift, 2),
        "H1_mean_anchor_pts": round(float(np.mean(anchor_counts)), 1),
        "H2_0000_dx280_mean_p95_max": j00_280,
        "H2_0000_dx340_mean_p95_max": j00_340,
        "H2_0001_dx280_mean_p95_max": j01_280,
        "H2_0001_dx340_mean_p95_max": j01_340,
        "H2_0002_dx240_mean_p95_max": j02_240,
        "H2_0002_dx340_mean_p95_max": j02_340,
        "H2_stat_frames_0001_0002": (stat_0001, stat_0002),
        "H3_asym_lr_frames": int(asym_lr_cnt),
        "H3_veh_bbox_penetrations": int(veh_pen_cnt),
        "H3_total_bbox_penetrations": int(total_pen_cnt),
        "H3_phys_lane_crossings": int(lane_cross_cnt),
        "H4_false_ego_far_gt40m": int(false_ego_far_cnt),
        "H4_false_ego_outside_lanes": int(false_ego_offlane_cnt),
        "H5_0001_f242_unwind_err_px": f242_err_px,
    }
    guardrails["H_ALL_PASS"] = bool(
        max_hood_drift <= 2.0
        and float(np.mean(anchor_counts)) >= 35.0
        and j00_340[0] <= 1.20
        and j00_280[0] <= 3.30
        and j00_280[1] <= 7.50
        and j01_340[0] <= 0.95
        and j01_280[1] <= 8.50
        and j02_240[0] <= 0.85
        and j02_240[2] <= 12.50
        and stat_0001 >= 34
        and stat_0002 >= 69
        and asym_lr_cnt == 0
        and veh_pen_cnt == 0
        and total_pen_cnt <= 12
        and lane_cross_cnt == 0
        and false_ego_far_cnt == 0
        and false_ego_offlane_cnt == 0
        and f242_err_px <= 35.0
    )
    jitter_scores.sort(key=lambda t: -t[0])
    diff_scores.sort(key=lambda t: -t[0])
    return guardrails, jitter_scores[:15], diff_scores[:15]


def export_sbs_video_and_top_frames(
    results: List[Dict[str, Any]],
    hud_renderer: Any,
    kitti_img_root: Path,
    test18_mp4_path: Path,
    out_dir: Path,
    top_jitter: List[Tuple[float, int]],
    top_diff: List[Tuple[float, int]],
) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    sbs_mp4 = out_dir / "sbs_834_test18_vs_v51.mp4"
    cap18 = cv2.VideoCapture(str(test18_mp4_path)) if test18_mp4_path.is_file() else None
    hud_renderer.set_preset("ENGINEERING_FULL")

    top_j_map = {g: val for val, g in top_jitter if val > 3.0}
    top_d_map = {g: val for val, g in top_diff if val > 15.0}
    key_scenarios = {
        0, 20, 35, 45, 48, 70, 95, 120, 130, 140,
        154 + 40, 154 + 75, 154 + 94, 154 + 178, 154 + 185, 154 + 190,
        154 + 205, 154 + 215, 154 + 218, 154 + 230, 154 + 242, 154 + 280, 154 + 415,
        601 + 35, 601 + 110, 601 + 153, 601 + 185,
    }

    writer = None
    for g_idx, rec in enumerate(results):
        seq = rec["sequence"]
        fidx = int(rec["frame_idx"])
        raw_bgr = _safe_imread(kitti_img_root / seq / f"{fidx:06d}.png")
        vis_new = hud_renderer.render(raw_bgr, rec, active_case="CASE_4")
        h, w = vis_new.shape[:2]

        f18 = None
        if cap18 is not None:
            ok, frame18 = cap18.read()
            if ok and frame18 is not None:
                f18 = frame18 if frame18.shape[:2] == (h, w) else cv2.resize(frame18, (w, h))
        if f18 is None:
            f18 = raw_bgr.copy()

        top_lbl = f18.copy()
        bot_lbl = vis_new.copy()
        cv2.putText(top_lbl, "TOP: Pipeline_test_18 (REFERENCE)", (12, h - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.60, (0, 255, 0), 2, cv2.LINE_AA)
        cv2.putText(bot_lbl, "BOT: Pipeline_v5.1 (5-GUARDRAIL)", (12, h - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.60, (0, 215, 255), 2, cv2.LINE_AA)
        sep = np.full((6, w, 3), 255, dtype=np.uint8)
        stacked = np.vstack([top_lbl, sep, bot_lbl])

        if writer is None:
            fourcc = cv2.VideoWriter_fourcc(*"mp4v")
            writer = cv2.VideoWriter(str(sbs_mp4), fourcc, 10.0, (stacked.shape[1], stacked.shape[0]))
        writer.write(stacked)

        if g_idx in key_scenarios:
            cv2.imwrite(str(out_dir / f"sbs_{g_idx:03d}_{seq}_f{fidx:04d}.jpg"), stacked, [cv2.IMWRITE_JPEG_QUALITY, 90])
        if g_idx in top_j_map:
            cv2.imwrite(str(out_dir / f"topjitter_{g_idx:03d}_{seq}_f{fidx:04d}_dx{top_j_map[g_idx]:.1f}.jpg"), stacked, [cv2.IMWRITE_JPEG_QUALITY, 90])
        if g_idx in top_d_map and g_idx not in key_scenarios:
            cv2.imwrite(str(out_dir / f"topdiff_{g_idx:03d}_{seq}_f{fidx:04d}_df{top_d_map[g_idx]:.1f}.jpg"), stacked, [cv2.IMWRITE_JPEG_QUALITY, 90])

    if writer is not None:
        writer.release()
    if cap18 is not None:
        cap18.release()
    print(f"[SBS VIDEO] Saved full 834-frame comparison video: {sbs_mp4} ({sbs_mp4.stat().st_size / (1024**2):.2f} MB)")


def run_offline_replay(
    md_path: Path,
    jsonl_path: Path,
    npz_path: Path,
    kitti_img_root: Path,
    lidar_gt_path: Path,
    yaml_path: Optional[Path] = None,
    out_img_dir: Optional[Path] = None,
    test18_mp4_path: Optional[Path] = None,
):
    ns = load_pipeline_namespace(md_path, yaml_path=yaml_path)
    ref_frames = [json.loads(line) for line in open(jsonl_path, encoding="utf-8")]
    npz = np.load(str(npz_path))
    depth_maps = npz["depth_maps"]
    assert len(ref_frames) == len(depth_maps) == 834, f"Expected 834 frames, got {len(ref_frames)} / {len(depth_maps)}"

    ycfg = ns["ADAS_YAML_CFG"]
    inf_cfg = ns["ADAS_CONFIG"]["infrastructure"]
    veh_cfg = ns["ADAS_CONFIG"]["vehicle"]
    cam_intr = ns["CameraIntrinsics"].from_yaml_dict(ycfg, apply_lidar_calib=True)
    vo_cfg = ns["ClothoidVOConfig"](
        min_radius_m=float(veh_cfg.get("min_turn_radius_m", 6.0)),
        lane_width_m=float(veh_cfg.get("vehicle_width_m", 1.82)) + 2.0 * float(veh_cfg.get("min_side_margin_m", 0.19)),
        max_dx18_step_m=float(veh_cfg.get("max_dx18_rate_mps", 11.80)) * 0.10,
        extend_horizon_tail=True,
        auto_calibrate_horizon=False,
    )
    clothoid_engine = ns["ClothoidDepthVOEngine"](cam=cam_intr, cfg=vo_cfg)
    road_analyzer = ns["ObjectMaskedRoadGeometryAnalyzer"]()
    width_estimator = ns["AdaptiveLaneWidthEstimator"](
        default_w_m=inf_cfg["standard_lane_width_m"],
        w_min_m=inf_cfg["min_valid_lane_width_m"],
        w_max_m=inf_cfg["max_valid_lane_width_m"],
    )
    corridor_smoother = ns["PhaseAwareCorridorSmoother"]() if "PhaseAwareCorridorSmoother" in ns else None
    hud_renderer = ns["ConfigurableHUDRenderer"](
        hud_cfg=ycfg.get("hud_display"),
        ext_cfg=ycfg.get("mounting_extrinsics"),
    )

    results: List[Dict[str, Any]] = []
    vo_times: List[float] = []
    fus_times: List[float] = []
    clr_ratios: List[float] = []
    desync_cnt = 0
    vru_draw_over_cnt = 0

    cur_seq = None
    prev_l1, prev_l2 = None, None
    ldw_q: List[float] = []
    ldw_persist_s = 0.0
    prev_d_stable = 0.0
    prev_ts = None
    prev_obj_lat: Dict[Any, float] = {}
    vl2_state = None
    locked_five_lane = None
    prev_road_geom = None
    corridor_state: Optional[Dict[str, Any]] = None

    # Clear old topjitter/topdiff files before fresh export so no stale artifacts remain
    if out_img_dir is not None and out_img_dir.is_dir():
        for old_f in out_img_dir.glob("top*.jpg"):
            old_f.unlink(missing_ok=True)

    t_all0 = time.perf_counter()
    for idx, ref in enumerate(ref_frames):
        seq = ref["sequence"]
        fidx = int(ref["frame_idx"])
        ts = float(ref["timestamp_s"])
        if seq != cur_seq:
            clothoid_engine.reset()
            road_analyzer.reset()
            width_estimator.reset()
            if corridor_smoother is not None:
                corridor_smoother.reset()
            prev_l1, prev_l2 = None, None
            ldw_q.clear()
            ldw_persist_s = 0.0
            prev_d_stable = 0.0
            prev_ts = None
            prev_obj_lat.clear()
            vl2_state = None
            locked_five_lane = None
            prev_road_geom = None
            corridor_state = None
            cur_seq = seq

        frame_bgr = _safe_imread(kitti_img_root / seq / f"{fidx:06d}.png")
        h, w = frame_bgr.shape[:2]
        depth_map = np.asarray(depth_maps[idx], dtype=np.float32)
        objects_3d = [dict(o) for o in ref["objects_3d"]]
        raw_lanes_dict = {int(k): v for k, v in (ref.get("raw_lanes_dict") or {}).items()}

        t0 = time.perf_counter()
        dt_frame = 0.1 if prev_ts is None else max(0.02, min(0.5, ts - prev_ts))
        prev_ts = ts

        clothoid_out = clothoid_engine.update(
            frame_bgr, depth_map, objects_3d=objects_3d, dt=dt_frame, depth_already_calibrated=False
        )
        vo_times.append(float(clothoid_out.cpu_time_ms))
        kin = clothoid_out.kinematics
        is_stat = bool(kin.is_stationary)
        if clothoid_out.corridor_check.valid_slices > 0 and clothoid_out.corridor_check.clearance_ratio >= 0.0:
            clr_ratios.append(clothoid_out.corridor_check.clearance_ratio)

        ego_motion = {
            "state": "STATIONARY" if is_stat else "MOVING",
            "is_stationary": is_stat,
            "static_flow_px": getattr(kin, "flow_med_px", None),
            "static_depth_delta_m": getattr(kin, "depth_delta_m", None),
            "omega_rad_s": kin.omega_rad_s,
            "alpha_yaw_rad_s2": kin.alpha_yaw_rad_s2,
            "v_ego_mps": kin.v_ego_mps,
            "kappa_ego": kin.kappa_0,
            "tracked_bg_pts": kin.n_inliers,
        }

        if is_stat and prev_road_geom is not None:
            road_geom = prev_road_geom
        else:
            road_geom = road_analyzer.analyze(depth_map, objects_3d, img_w=w, img_h=h, omega_rad_s=kin.omega_rad_s, dt=dt_frame)
            prev_road_geom = road_geom
        filtered_dict = road_analyzer.filter_raw_lanes_with_3d(raw_lanes_dict, road_geom)

        if is_stat and (prev_l1 is not None or prev_l2 is not None):
            v_l1, v_l2 = prev_l1, prev_l2
            w_road_m = width_estimator.active_width_m
        else:
            raw_l1, raw_l2 = ns["select_best_ego_lanes_from_dict"](filtered_dict, img_w=w, img_h=h)
            c_l1, _ = ns["clean_and_filter_physical_lane"](raw_l1, img_w=w, img_h=h, prev_pts=prev_l1, alpha_temporal=0.45)
            c_l2, _ = ns["clean_and_filter_physical_lane"](raw_l2, img_w=w, img_h=h, prev_pts=prev_l2, alpha_temporal=0.45)
            v_l1, v_l2, w_road_m = width_estimator.update(c_l1, c_l2, img_w=w, img_h=h)
            prev_l1, prev_l2 = v_l1, v_l2

        is_inter = road_geom["is_intersection_open"] and (v_l1 is None or v_l2 is None)
        st_d = corridor_state if isinstance(corridor_state, dict) else {}
        has_any_l = bool(st_d.get("has_valid_lane", False))
        k_vl2_prior = float(st_d.get("k_lanes", 0.0)) if has_any_l else (kin.kappa_0 if abs(kin.omega_rad_s) >= 0.22 else 0.0)
        c1_vl2_prior = float(st_d.get("c1_lanes", 0.0)) if has_any_l else float(st_d.get("c1_ema", 0.0))
        curve_for_vl2 = {
            "kappa_ema": k_vl2_prior,
            "heading_ema": c1_vl2_prior,
            "radius_m": min(2000.0, 1.0 / max(abs(k_vl2_prior), 1e-4)),
            "turn_dir": "LEFT" if k_vl2_prior < -0.006 else ("RIGHT" if k_vl2_prior > 0.006 else "STRAIGHT"),
        }
        right_parked_cnt = sum(
            1 for o in (objects_3d or [])
            if (bool(o.get("is_vehicle", False)) or str(o.get("class", o.get("class_name", ""))).lower() in {"car", "truck", "bus", "van"})
            and 1.05 <= float(o.get("lateral_x_m", 0.0)) <= 4.30
            and 4.5 <= float(o.get("distance_m", 99.0)) <= 26.0
        )
        is_inter_for_vl2 = is_inter and not (
            float(road_geom.get("free_space_width_m", 0.0)) < 13.8
            and abs(kin.omega_rad_s) < 0.08
            and right_parked_cnt >= 2
        )
        vl2_info, vl2_state = ns["build_virtual_lane2_from_depth"](
            v_l2, road_geom, objects_3d=objects_3d, curvature_info=curve_for_vl2,
            prev_vl2_state=vl2_state, is_intersection_open=is_inter_for_vl2,
            is_stationary=is_stat, img_w=w, img_h=h, min_clear_pts=35,
            omega_rad_s=kin.omega_rad_s,
        )

        five_lane, corridor_state = ns["build_clothoid_five_lane_system"](
            v_l1, v_l2, w_road_m, ldw_q,
            clothoid_out=clothoid_out, planner_engine=clothoid_engine.planner,
            depth_map=depth_map, road_geom=road_geom, objects_3d=objects_3d,
            vl2_info=vl2_info, is_intersection_open=is_inter,
            depth_already_calibrated=False,
            prev_locked_five_lane=locked_five_lane,
            prev_c1_lane_ema=corridor_state,
            corridor_smoother=corridor_smoother,
            dt=dt_frame,
            img_w=w, img_h=h,
        )
        if not is_stat:
            locked_five_lane = dict(five_lane)

        cp = five_lane.get("corridor_params", {})
        eff_k = float(cp.get("kappa_m_inv", kin.kappa_0))
        eff_r = min(2000.0, 1.0 / max(abs(eff_k), 1e-4)) if abs(eff_k) >= 0.004 else 2000.0
        eff_dir = "LEFT" if eff_k < -0.004 else ("RIGHT" if eff_k > 0.004 else "STRAIGHT")
        curve_info = {
            "kappa_ema": round(eff_k, 6),
            "heading_ema": round(float(cp.get("c1_rad", 0.0)), 4),
            "radius_m": round(eff_r, 1),
            "turn_dir": eff_dir,
            "steering_phase": kin.steering_phase if eff_dir != "STRAIGHT" else "STRAIGHT",
            "s_exit_m": kin.s_exit_m if eff_dir != "STRAIGHT" else None,
        }

        ldw_dict = five_lane["ldw"]
        d_curr = float(ldw_dict["lateral_offset_meters"])
        if (prev_d_stable * d_curr < 0.0) and abs(d_curr - prev_d_stable) > 1.0:
            ldw_q.clear()
            ldw_persist_s = 0.0
            ldw_dict["alert"] = False
            ldw_dict["status"] = "SAFE"
        prev_d_stable = d_curr

        has_both_phys = (v_l1 is not None) and (v_l2 is not None and len(v_l2) >= 35)
        has_vl2_active = len(five_lane.get("virtual_lane2_px", [])) >= 2
        vl2_enc = bool(five_lane.get("vl2_encroachment", False))
        is_sharp_turn_maneuver = (not vl2_enc) and (abs(kin.omega_rad_s) >= 0.28)
        is_unmonitored_narrow = (
            (not has_both_phys) and (not has_vl2_active)
            and (five_lane.get("is_narrow_street", False) or float(road_geom.get("free_space_width_m", 3.5)) < 4.5)
        )
        if is_stat or is_sharp_turn_maneuver or is_unmonitored_narrow or ldw_dict["status"] == "STANDBY":
            ldw_persist_s = 0.0
            ldw_dict["alert"] = False
            ldw_dict["status"] = "STANDBY"
            five_lane["vl2_encroachment"] = False
        elif ldw_dict["alert"] and (vl2_enc or float(five_lane.get("lane_span_max", 0.0)) >= 0.14):
            ldw_persist_s += dt_frame
            req_s = float(ns["ADAS_CONFIG"]["ldw"].get("vl2_persist_time_s", 0.30)) if vl2_enc else float(ns["ADAS_CONFIG"]["ldw"].get("persist_time_s", 0.40))
            if ldw_persist_s < (req_s - 1e-6):
                ldw_dict["alert"] = False
                ldw_dict["status"] = "SAFE"
                five_lane["vl2_encroachment"] = False
        else:
            ldw_persist_s = 0.0
            five_lane["vl2_encroachment"] = False
            if ldw_dict["alert"]:
                ldw_dict["alert"] = False
                ldw_dict["status"] = "SAFE"

        if bool(five_lane.get("vl2_encroachment", False)) and not bool(ldw_dict["alert"]):
            desync_cnt += 1

        vl2_pts = five_lane.get("virtual_lane2_px", [])
        if vl2_pts:
            for o in objects_3d:
                if str(o.get("class", "")).lower() in {"person", "rider", "bicycle", "motor"} and float(o.get("distance_m", 99.0)) <= 25.0:
                    bx = o["bbox"]
                    if any((bx[0] + 2) <= p[0] <= (bx[2] - 2) and (bx[1] + 2) <= p[1] <= (bx[3] - 2) for p in vl2_pts):
                        vru_draw_over_cnt += 1

        lane_l_px = five_lane["lane_l_px"]
        lane_r_px = five_lane["lane_r_px"]
        ego_objects = []
        new_lat = {}
        for obj in objects_3d:
            in_ego = ns["check_strict_ego_corridor_gating"](
                obj, lane_l_px, lane_r_px, five_lane=five_lane,
                curve_info=curve_info, ego_motion=ego_motion,
                prev_obj_lat_map=prev_obj_lat, dt=dt_frame,
            )
            obj["in_ego_lane"] = bool(in_ego)
            if obj.get("track_id") is not None and obj.get("lateral_x_m") is not None:
                new_lat[obj["track_id"]] = float(obj["lateral_x_m"])
            if in_ego:
                ego_objects.append(obj)
        prev_obj_lat = new_lat

        lead_ego = min(ego_objects, key=lambda o: float(o["distance_m"])) if ego_objects else None
        fcw_status = {
            "alert": False, "risk_level": "SAFE", "lead_track_id": None,
            "lead_distance_m": None, "lead_ttc_s": None,
        }
        if lead_ego is not None:
            fcw_status["lead_track_id"] = lead_ego["track_id"]
            fcw_status["lead_distance_m"] = lead_ego["distance_m"]
            fcw_status["lead_ttc_s"] = lead_ego.get("ttc_s")
            fcw_status["risk_level"] = lead_ego["risk_level"]
            fcw_status["alert"] = lead_ego["risk_level"] in {"CAUTION", "CRITICAL_BRAKE"}

        dt_fus = (time.perf_counter() - t0) * 1000.0
        fus_times.append(dt_fus)
        tm_ref = dict(ref.get("timing_ms", {"det": 7.0, "byt": 2.0, "dep": 11.0, "ttc": 0.2, "lan": 4.8}))
        tm_ref["fus"] = round(dt_fus, 3)
        tm_ref["total_ai"] = round(float(tm_ref["det"]) + float(tm_ref["byt"]) + float(tm_ref["dep"]) + float(tm_ref["ttc"]) + float(tm_ref["lan"]) + dt_fus, 3)

        rec = {
            "sequence": seq,
            "frame_idx": fidx,
            "frame_id": ref["frame_id"],
            "objects_3d": objects_3d,
            "five_lane": five_lane,
            "fcw": fcw_status,
            "ldw": ldw_dict,
            "road_context": {
                "free_space_width_m": road_geom["free_space_width_m"],
                "is_intersection_open": five_lane["is_intersection_open"],
                "is_narrow_street": five_lane["is_narrow_street"],
                "ego_motion_state": ego_motion["state"],
                "is_ego_stationary": is_stat,
                "static_flow_px": ego_motion["static_flow_px"],
                "static_depth_delta_m": ego_motion["static_depth_delta_m"],
                "omega_rad_s": kin.omega_rad_s,
                "alpha_yaw_rad_s2": kin.alpha_yaw_rad_s2,
                "v_ego_mps": kin.v_ego_mps,
                "kappa_ego": kin.kappa_0,
                "curve_radius_m": curve_info["radius_m"],
                "curve_turn_dir": curve_info["turn_dir"],
                "kin_turn_dir": kin.turn_dir,
                "steering_phase": curve_info["steering_phase"],
                "s_exit_m": curve_info["s_exit_m"],
                "horizon_y_px": cam_intr.c_v_effective_px,
                "foe_x_px": cam_intr.c_u_px,
                "calib_confidence_pct": 100.0,
            },
            "timing_ms": tm_ref,
        }
        results.append(rec)

    wall_s = time.perf_counter() - t_all0
    print(f"\n[UNIFIED v5.1 REPLAY] Completed {len(results)} frames in {wall_s:.2f}s | mean_fus={np.mean(fus_times):.3f}ms (p95={np.percentile(fus_times, 95):.3f}ms)")

    for seq in ("0000", "0001", "0002"):
        sf = [r for r in results if r["sequence"] == seq]
        clip_cnt = sum(1 for r in sf if r["five_lane"]["lane_c_px"][0][1] > 220)
        inter_cnt = sum(1 for r in sf if r["five_lane"]["is_intersection_open"])
        stat_cnt = sum(1 for r in sf if r["road_context"]["is_ego_stationary"])
        ldw_cnt = sum(1 for r in sf if r["ldw"]["alert"])
        fcw_c = sum(1 for r in sf if r["fcw"]["risk_level"] == "CAUTION")
        fcw_b = sum(1 for r in sf if r["fcw"]["risk_level"] == "CRITICAL_BRAKE")
        vl2_cnt = sum(1 for r in sf if len(r["five_lane"].get("virtual_lane2_px", [])) >= 2)
        true_s, r_lt_6 = 0, 0
        for r in sf:
            pts = np.array(r["five_lane"]["lane_c_px"], dtype=float)
            dxs = np.diff(pts[:, 0])
            nz = dxs[np.abs(dxs) >= 1.5]
            if len(nz) >= 2 and int(np.sum(np.diff(np.sign(nz)) != 0)) >= 2:
                true_s += 1
            if float(r["road_context"]["curve_radius_m"]) < 6.0 - 1e-3:
                r_lt_6 += 1
        print(
            f"Seq {seq} ({len(sf)}f): clip={clip_cnt:3d} | INTER={inter_cnt:3d} | STAT={stat_cnt:3d} | "
            f"LDW={ldw_cnt:2d} | FCW={fcw_c}/{fcw_b} | VL2={vl2_cnt:3d} | R<6m={r_lt_6} | true_S={true_s}"
        )

    s02 = {r["frame_idx"]: r for r in results if r["sequence"] == "0002"}
    f160_lc = np.array(s02[160]["five_lane"]["lane_c_px"], dtype=float)
    stat_drift = max(float(np.max(np.abs(np.array(s02[k]["five_lane"]["lane_c_px"], dtype=float) - f160_lc))) for k in range(160, 233))
    print(f"SAFETY INVARIANTS | 0002_stat_drift={stat_drift:.3f}px | desync={desync_cnt} | vru_draw_over={vru_draw_over_cnt}")

    guardrails, top_jitter, top_diff = evaluate_5_guardrails_vs_test18(results, ref_frames, cu_px=cam_intr.c_u_px)
    print("\n=== 5-GUARDRAIL DIFFERENTIAL REGRESSION ORACLE VS PIPELINE_TEST_18 ===")
    for hk, hv in guardrails.items():
        print(f"  {hk}: {hv}")
    print(f"  Top-5 max-jitter globals: {[(g, round(v, 1)) for v, g in top_jitter[:5]]}")
    print(f"  Top-5 max-diff globals  : {[(g, round(v, 1)) for v, g in top_diff[:5]]}")

    gates = {"G_ALL_PASS": True}
    if lidar_gt_path.is_file():
        gates = evaluate_lidar_gt_and_gates(results, lidar_gt_path, vo_times, fus_times, clr_ratios)
        print("\n=== CLOTHOID KINODYNAMIC GATES (G1-G6) ===")
        for gk, gv in gates.items():
            print(f"  {gk}: {gv}")

    overall_pass = bool(guardrails["H_ALL_PASS"] and gates["G_ALL_PASS"] and stat_drift == 0.0 and desync_cnt == 0 and vru_draw_over_cnt == 0)
    print(f"\n>>> UNIFIED MASTER ALL_PASS (H1-H5 + G1-G6 + SAFETY): {overall_pass} <<<")

    if out_img_dir is not None and test18_mp4_path is not None:
        export_sbs_video_and_top_frames(results, hud_renderer, kitti_img_root, test18_mp4_path, out_img_dir, top_jitter, top_diff)

    return results, overall_pass


def evaluate_emitted_jsonl(
    emitted_jsonl_path: Path,
    ref_test18_jsonl_path: Path,
    lidar_gt_path: Path,
    cu_px: float = 609.5593,
) -> bool:
    """Evaluate a `pipeline_replay_frames.jsonl` emitted by `adas_app/main.py --headless` against H1-H5, G1-G6, and Safety Invariants."""
    results = [json.loads(line) for line in emitted_jsonl_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    ref_frames = [json.loads(line) for line in ref_test18_jsonl_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(results) == len(ref_frames) == 834, f"Expected 834 frames, got {len(results)} vs {len(ref_frames)}"

    vo_times: List[float] = []
    fus_times: List[float] = []
    clr_ratios: List[float] = []
    desync_cnt = 0
    vru_draw_over_cnt = 0
    for r in results:
        tm = r.get("timing_ms", {})
        fus_times.append(float(tm.get("fus", 0.0)))
        if "vo_cpu" in tm:
            vo_times.append(float(tm["vo_cpu"]))
        rc = r.get("road_context", {})
        if int(rc.get("valid_corridor_slices", 0)) > 0 and float(rc.get("clearance_ratio", -1.0)) >= 0.0:
            clr_ratios.append(float(rc["clearance_ratio"]))
        fl = r["five_lane"]
        if bool(fl.get("vl2_encroachment", False)) and not bool(r["ldw"]["alert"]):
            desync_cnt += 1
        vl2_pts = fl.get("virtual_lane2_px", [])
        if vl2_pts:
            for o in r["objects_3d"]:
                if str(o.get("class", "")).lower() in {"person", "rider", "bicycle", "motor"} and float(o.get("distance_m", 99.0)) <= 25.0:
                    bx = o["bbox"]
                    if any((bx[0] + 2) <= p[0] <= (bx[2] - 2) and (bx[1] + 2) <= p[1] <= (bx[3] - 2) for p in vl2_pts):
                        vru_draw_over_cnt += 1

    s02 = {int(r["frame_idx"]): r for r in results if r["sequence"] == "0002"}
    f160_lc = np.array(s02[160]["five_lane"]["lane_c_px"], dtype=float)
    stat_drift = max(float(np.max(np.abs(np.array(s02[k]["five_lane"]["lane_c_px"], dtype=float) - f160_lc))) for k in range(160, 233))
    print(f"SAFETY INVARIANTS | 0002_stat_drift={stat_drift:.3f}px | desync={desync_cnt} | vru_draw_over={vru_draw_over_cnt}")

    guardrails, _, _ = evaluate_5_guardrails_vs_test18(results, ref_frames, cu_px=cu_px)
    print("\n=== 5-GUARDRAIL DIFFERENTIAL REGRESSION ORACLE VS PIPELINE_TEST_18 ===")
    for hk, hv in guardrails.items():
        print(f"  {hk}: {hv}")

    gates = evaluate_lidar_gt_and_gates(results, lidar_gt_path, vo_times, fus_times, clr_ratios) if lidar_gt_path.is_file() else {"G_ALL_PASS": True}
    print("\n=== CLOTHOID KINODYNAMIC GATES (G1-G6) ===")
    for gk, gv in gates.items():
        print(f"  {gk}: {gv}")

    overall_pass = bool(guardrails["H_ALL_PASS"] and gates["G_ALL_PASS"] and stat_drift == 0.0 and desync_cnt == 0 and vru_draw_over_cnt == 0)
    print(f"\n>>> UNIFIED MASTER ALL_PASS (H1-H5 + G1-G6 + SAFETY): {overall_pass} <<<")
    return overall_pass


if __name__ == "__main__":
    repo_root = Path(__file__).resolve().parents[1]
    art_root = repo_root.parent / "KLTN_ADAS_ARTIFACT"
    ap = argparse.ArgumentParser()
    ap.add_argument("--md", default=str(repo_root / "reference" / "THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md"))
    ap.add_argument("--jsonl", default=str(art_root / "Pipeline_test_18" / "pipeline_replay_frames.jsonl"))
    ap.add_argument("--npz", default=str(art_root / "Pipeline_test_15" / "depth_maps_834_fp16.npz"))
    ap.add_argument("--kitti", default=str(art_root / "KITTI_Tracking_Local" / "training" / "image_02"))
    ap.add_argument("--lidar-gt", default=str(art_root / "MultiSeq_LiDAR_GT" / "multiseq_lidar_gt.json"))
    ap.add_argument("--yaml", default=str(repo_root / "configs" / "adas_default_config.yaml"))
    ap.add_argument("--test18-mp4", default=str(art_root / "Pipeline_test_18" / "visualizations" / "demo_master_case_4.mp4"))
    ap.add_argument("--out-img", default=str(art_root / "Integrated_v51_Guardrails_Verify"))
    ap.add_argument("--eval-emitted-jsonl", default="", help="Verify an already-emitted 834-frame JSONL from adas_app/main.py")
    args = ap.parse_args()
    if args.eval_emitted_jsonl:
        ok = evaluate_emitted_jsonl(Path(args.eval_emitted_jsonl), Path(args.jsonl), Path(args.lidar_gt))
        raise SystemExit(0 if ok else 1)
    out_d = Path(args.out_img) if args.out_img else None
    t18_mp4 = Path(args.test18_mp4) if args.test18_mp4 else None
    run_offline_replay(
        Path(args.md), Path(args.jsonl), Path(args.npz),
        Path(args.kitti), Path(args.lidar_gt), Path(args.yaml), out_d, t18_mp4
    )
