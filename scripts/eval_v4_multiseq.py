#!/usr/bin/env python3
"""
Multi-Sequence 834-Frame Comprehensive Evaluator for Clothoid v4.0 (Hard Gates G1-G7)
======================================================================================
Evaluates 100% causal Only-Vision ClothoidDepthVOEngine (v4.0) across ALL 834 KITTI frames
(Seq 0000: 154f, Seq 0001: 447f, Seq 0002: 233f) against Multi-Sequence Exact LiDAR 3D GT
(multiseq_lidar_gt.json) and Baseline Test 18, verifying every gate G1-G7 from AGENTS.md Rule 6:
  - G1: Max |dX_18m|/frame & p99 |dX_18m|/frame across ALL 834 frames (per-seq + global)
  - G2: Lateral sign-flips (>0.5m) during cornering/exiting
  - G3: BEV ADE & FDE vs LiDAR 3D GT across Seq 0000, Seq 0001 (Full & Turn 1), Seq 0002
  - G4: C4 Straight-road false bend (< 5.0%) & C2 Exit Lag (<= 1 frame @ f0245)
  - G5: 3D Ray-Ground Free-Space extraction rate (> 90%)
  - G6: CPU mean/p95 latency (<= 6.0 ms/frame)
  - G7: Sequential visual overlays across ALL 3 sequences
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np

from clothoid_depth_vo import CameraIntrinsics, ClothoidDepthVOEngine, ClothoidVOConfig


def eval_bev_ade_fde(gt_bev: List[List[float]], pred_bev: np.ndarray) -> Tuple[float, float, float]:
    """Return (ADE over [5.5..20m], FDE near 18m, signed_err near 18m)."""
    gt_arr = np.asarray(gt_bev, dtype=np.float64)
    if gt_arr.shape[0] < 3 or pred_bev.shape[0] < 3:
        return float("nan"), float("nan"), float("nan")
    z_lo = max(5.5, float(gt_arr[0, 1]), float(pred_bev[0, 1]))
    z_hi = min(20.0, float(gt_arr[-1, 1]), float(pred_bev[-1, 1]))
    if z_hi <= z_lo + 1.0:
        return float("nan"), float("nan"), float("nan")
    z_eval = np.linspace(z_lo, z_hi, 15)
    x_gt = np.interp(z_eval, gt_arr[:, 1], gt_arr[:, 0])
    x_pr = np.interp(z_eval, pred_bev[:, 1], pred_bev[:, 0])
    ade = float(np.mean(np.abs(x_pr - x_gt)))
    z_fde = min(18.0, z_hi)
    s_err = float(np.interp(z_fde, pred_bev[:, 1], pred_bev[:, 0])) - float(np.interp(z_fde, gt_arr[:, 1], gt_arr[:, 0]))
    return ade, abs(s_err), s_err


def _safe_imread(path: Path) -> np.ndarray:
    img = cv2.imread(str(path))
    if img is not None:
        return img
    from PIL import Image, ImageFile
    ImageFile.LOAD_TRUNCATED_IMAGES = True
    return np.asarray(Image.open(path).convert("RGB"))[:, :, ::-1].copy()


def circle_bev_from_kappa(kappa: float, z_max: float = 24.0) -> np.ndarray:
    s = np.linspace(2.5, z_max, 24)
    if abs(kappa) < 1e-4:
        return np.column_stack([np.zeros_like(s), s])
    th = np.clip(kappa * s, -math.radians(65.0), math.radians(65.0))
    x = (1.0 - np.cos(th)) / kappa
    z = np.sin(th) / kappa
    return np.column_stack([x, z])


def main() -> None:
    kitti_root = Path(r"e:\KLTN_ADAS_ARTIFACT\KITTI_Tracking_Local\training")
    depth_npz = Path(r"e:\KLTN_ADAS_ARTIFACT\Pipeline_test_15\depth_maps_834_fp16.npz")
    baseline_jsonl = Path(r"e:\KLTN_ADAS_ARTIFACT\Pipeline_test_18\pipeline_replay_frames.jsonl")
    lidar_gt_json = Path(r"e:\KLTN_ADAS_ARTIFACT\MultiSeq_LiDAR_GT\multiseq_lidar_gt.json")
    out_dir = Path(r"e:\KLTN_ADAS_ARTIFACT\Clothoid_v4_MultiSeq_Eval")
    vis_dir = out_dir / "vis"
    vis_dir.mkdir(parents=True, exist_ok=True)

    all_gt = json.loads(lidar_gt_json.read_text(encoding="utf-8"))
    all_refs = [json.loads(l) for l in baseline_jsonl.read_text(encoding="utf-8").splitlines() if l.strip()]
    dmaps = np.load(str(depth_npz))["depth_maps"]

    cam = CameraIntrinsics()
    eng = ClothoidDepthVOEngine(cam=cam, cfg=ClothoidVOConfig())

    vis_targets = {
        # Seq 0001 Turn 1 full sequential transition + Turn 2
        ("0001", 215), ("0001", 220), ("0001", 224), ("0001", 226), ("0001", 228),
        ("0001", 232), ("0001", 236), ("0001", 240), ("0001", 245), ("0001", 300),
        # Seq 0000 S-curve sequence
        ("0000", 20), ("0000", 50), ("0000", 80), ("0000", 106), ("0000", 130),
        # Seq 0002 urban straight & intersection
        ("0002", 40), ("0002", 100), ("0002", 160), ("0002", 200),
    }

    cpu_times: List[float] = []
    valid_free_cnt = 0
    total_cnt = 0

    dx18_by_seq: Dict[str, List[Tuple[float, int, float, float]]] = {"0000": [], "0001": [], "0002": []}
    ade_base_seq: Dict[str, List[float]] = {"0000": [], "0001": [], "0002": [], "0001_T1": [], "0001_Act": []}
    ade_v4_seq: Dict[str, List[float]] = {"0000": [], "0001": [], "0002": [], "0001_T1": [], "0001_Act": []}
    fde_base_seq: Dict[str, List[float]] = {"0000": [], "0001": [], "0002": [], "0001_T1": [], "0001_Act": []}
    fde_v4_seq: Dict[str, List[float]] = {"0000": [], "0001": [], "0002": [], "0001_T1": [], "0001_Act": []}

    straight_total = 0
    straight_false_v4 = 0
    exit_straight_frame: Optional[int] = None
    t1_rows = []
    t1_signed_exit: List[Tuple[int, float]] = []

    cur_seq = None
    prev_ts = None
    prev_x18: Optional[float] = None

    for gidx, r in enumerate(all_refs):
        seq = r["sequence"]
        fidx = int(r["frame_idx"])
        if seq != cur_seq:
            eng.reset()
            cur_seq = seq
            prev_ts = None
            prev_x18 = None

        ts = float(r["timestamp_s"])
        dt = 0.1 if prev_ts is None else max(0.02, min(0.5, ts - prev_ts))
        prev_ts = ts

        img = _safe_imread(kitti_root / "image_02" / seq / f"{fidx:06d}.png")
        dmap = dmaps[gidx]
        out = eng.update(img, dmap, r.get("objects_3d", []), dt=dt)
        kin = out.kinematics
        traj = out.trajectory
        chk = out.corridor_check

        cpu_times.append(out.cpu_time_ms)
        total_cnt += 1
        if chk.valid_slices > 0:
            valid_free_cnt += 1

        x18 = float(np.interp(18.0, traj.center_bev[:, 1], traj.center_bev[:, 0]))
        if prev_x18 is not None:
            dx18_by_seq[seq].append((abs(x18 - prev_x18), fidx, prev_x18, x18))
        prev_x18 = x18

        # C4 Straight roads check (same 503-frame mask as baseline)
        is_straight_gt = (
            (seq == "0001" and ((5 <= fidx <= 164) or (330 <= fidx <= 444)))
            or (seq == "0002" and (5 <= fidx <= 232))
        )
        if is_straight_gt:
            straight_total += 1
            if kin.turn_dir != "STRAIGHT":
                straight_false_v4 += 1

        if seq == "0001" and 244 <= fidx <= 262 and exit_straight_frame is None and kin.turn_dir == "STRAIGHT":
            exit_straight_frame = fidx

        # LiDAR GT ADE/FDE evaluation
        gt_f = all_gt[seq]["frames"].get(f"{seq}_{fidx:06d}")
        if gt_f is not None:
            kb = float(r["road_context"].get("kappa_ego", 0.0) or 0.0)
            ab, fb, _ = eval_bev_ade_fde(gt_f["pts_bev"], circle_bev_from_kappa(kb))
            ac, fc, sc = eval_bev_ade_fde(gt_f["pts_bev"], traj.center_bev)
            if not math.isnan(ab) and not math.isnan(ac):
                ade_base_seq[seq].append(ab); fde_base_seq[seq].append(fb)
                ade_v4_seq[seq].append(ac); fde_v4_seq[seq].append(fc)
                if seq == "0001" and 186 <= fidx <= 262:
                    ade_base_seq["0001_T1"].append(ab); fde_base_seq["0001_T1"].append(fb)
                    ade_v4_seq["0001_T1"].append(ac); fde_v4_seq["0001_T1"].append(fc)
                if seq == "0001" and 212 <= fidx <= 262:
                    ade_base_seq["0001_Act"].append(ab); fde_base_seq["0001_Act"].append(fb)
                    ade_v4_seq["0001_Act"].append(ac); fde_v4_seq["0001_Act"].append(fc)
            if seq == "0001" and 186 <= fidx <= 262:
                if 224 <= fidx <= 245 and not math.isnan(sc):
                    t1_signed_exit.append((fidx, sc))
                t1_rows.append((fidx, kin.v_ego_mps, kin.omega_rad_s, kin.curve_radius_m, kin.steering_phase, x18, ab, ac, fb, fc, chk.valid_slices))

        if (seq, fidx) in vis_targets:
            canvas = img.copy()
            # Baseline (Orange)
            fl_b = r["five_lane"]
            for k_b in ("lane_l_px", "lane_r_px"):
                pts_b = fl_b.get(k_b) or []
                if len(pts_b) >= 2:
                    cv2.polylines(canvas, [np.array(pts_b, dtype=np.int32)], False, (0, 120, 255), 2, cv2.LINE_AA)
            # LiDAR GT (Bright Green)
            if gt_f is not None:
                gt_px = []
                for xb, zb in gt_f["pts_bev"]:
                    if zb >= 2.0:
                        u = cam.c_u_px + cam.f_u_px * ((xb + cam.x_cam_to_ego_m) / zb)
                        v = cam.c_v_px + cam.f_v_px * (cam.h_cam_m / zb)
                        if 0 <= u < 1242 and 170 <= v < 380:
                            gt_px.append((int(round(u)), int(round(v))))
                if len(gt_px) >= 2:
                    cv2.polylines(canvas, [np.array(gt_px, dtype=np.int32)], False, (0, 255, 0), 3, cv2.LINE_AA)
            # v4.0 Corridor (Cyan/White)
            if len(traj.left_px) >= 2 and len(traj.right_px) >= 2:
                ov = canvas.copy()
                poly = np.array(traj.left_px + traj.right_px[::-1], dtype=np.int32)
                cv2.fillPoly(ov, [poly], (255, 220, 0))
                cv2.addWeighted(ov, 0.25, canvas, 0.75, 0.0, canvas)
                cv2.polylines(canvas, [np.array(traj.left_px, dtype=np.int32)], False, (255, 255, 0), 2, cv2.LINE_AA)
                cv2.polylines(canvas, [np.array(traj.right_px, dtype=np.int32)], False, (255, 255, 0), 2, cv2.LINE_AA)
            if len(traj.center_px) >= 2:
                cv2.polylines(canvas, [np.array(traj.center_px, dtype=np.int32)], False, (255, 255, 255), 2, cv2.LINE_AA)

            cv2.rectangle(canvas, (0, 0), (1242, 34), (20, 20, 20), -1)
            hdr = (
                f"v5.0 3D PITCH VO + PURE CLOTHOID | {seq} f{fidx:04d} | {kin.steering_phase} | "
                f"v={kin.v_ego_mps:.2f} om={kin.omega_rad_s:+.3f} R={kin.curve_radius_m:.1f}m X18={x18:+.2f}m Free={chk.valid_slices}/{eng.cfg.corridor_n_slices} | "
                f"Green=LiDAR White=v5 Orange=Base"
            )
            cv2.putText(canvas, hdr, (8, 23), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (240, 240, 240), 1, cv2.LINE_AA)
            cv2.imwrite(str(vis_dir / f"v4_{seq}_f{fidx:04d}.jpg"), canvas)

    # Compute G1 & G2
    all_dx = [t[0] for seq in ("0000", "0001", "0002") for t in dx18_by_seq[seq]]
    sign_flips = 0
    prev_s = 0
    for _, se in t1_signed_exit:
        if abs(se) > 0.50:
            cs = 1 if se > 0 else -1
            if prev_s != 0 and cs != prev_s:
                sign_flips += 1
            prev_s = cs

    exit_lag = 0 if (exit_straight_frame is not None and exit_straight_frame <= 245) else (
        (exit_straight_frame - 245) if exit_straight_frame is not None else 99
    )

    print("========================================================================================================")
    print("CLOTHOID v5.0 (3D PITCH-COMPENSATED VO + PURE FRESNEL LATTICE) — 834-FRAME SCORECARD (GATES G1-G6)")
    print("========================================================================================================")
    print(f"[G1 Temporal Smoothness (834f)] Global Max |dX18|/f = {max(all_dx):.2f} m | p99 = {np.percentile(all_dx, 99):.2f} m | mean = {np.mean(all_dx):.3f} m")
    for seq in ("0000", "0001", "0002"):
        mx = max(dx18_by_seq[seq], key=lambda t: t[0])
        p99 = float(np.percentile([t[0] for t in dx18_by_seq[seq]], 99))
        print(f"    Seq {seq}: Max={mx[0]:.2f}m (f{mx[1]-1:04d}->f{mx[1]:04d}: {mx[2]:+.2f}->{mx[3]:+.2f}m) | p99={p99:.2f}m")
    print(f"[G2 Sign-Flips (>0.5m, f224..245)] {sign_flips}")
    print("[G3 BEV ADE / FDE vs Exact LiDAR 3D GT]")
    for key in ("0001_Act", "0001_T1", "0001", "0000", "0002"):
        n_k = len(ade_v4_seq[key])
        if n_k > 0:
            print(
                f"    {key:7s} (n={n_k:3d}): ADE Base={np.mean(ade_base_seq[key]):.3f}m -> v4.0={np.mean(ade_v4_seq[key]):.3f}m | "
                f"FDE Base={np.mean(fde_base_seq[key]):.3f}m -> v4.0={np.mean(fde_v4_seq[key]):.3f}m"
            )
    print(f"[G4 C4 Straight False-Bend] {straight_false_v4}/{straight_total} ({100.0*straight_false_v4/max(straight_total,1):.2f}%) | C2 Exit Lag @ f0245 = {exit_lag} frames")
    print(f"[G5 3D Ray-Ground Free-Space] Valid slices > 0 on {valid_free_cnt}/{total_cnt} frames ({100.0*valid_free_cnt/max(total_cnt,1):.1f}%)")
    print(f"[G6 CPU Latency (834f)] mean = {np.mean(cpu_times):.3f} ms | p95 = {np.percentile(cpu_times, 95):.3f} ms | max = {np.max(cpu_times):.3f} ms")

    print("\n--- Seq 0001 Turn 1 Key Transition (f0215..f0245) ---")
    print("Frame | v_VO  om_VO  R_VO   Phase    | X18_v4 | ADE_b ADE_v4 | FDE_b FDE_v4 | FreeSl")
    for row in t1_rows:
        f, vv, ov, rv, ph, x18, ab, ac, fb, fc, ns = row
        if f in {200, 210, 215, 220, 222, 223, 224, 226, 228, 232, 236, 240, 244, 245, 250}:
            print(f"f{f:04d} | {vv:4.2f} {ov:+6.3f} {rv:6.1f} {ph:8s} | {x18:+6.2f} | {ab:5.2f}  {ac:5.2f} | {fb:5.2f}  {fc:5.2f} |  {ns}/8")


if __name__ == "__main__":
    main()
