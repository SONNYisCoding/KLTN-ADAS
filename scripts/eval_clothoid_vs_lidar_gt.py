#!/usr/bin/env python3
"""
Objective Causal Clothoid vs Exact 3.5cm LiDAR Ground-Truth Evaluator (Seq 0001 f0186..f0262)
=============================================================================================
Evaluates 100% causal Only-Vision ClothoidDepthVOEngine (using only frames <= t) against the
exact centimeter-accurate LiDAR SE(2) Ground Truth (exact_lidar_gt_0001.json):
  - MAE(v_ego) vs v_LiDAR (m/s)
  - MAE(omega) vs omega_LiDAR (rad/s)
  - BEV ADE (Average Displacement Error over Z in [5.5m, 20.0m]) — Baseline Circle vs Causal Clothoid
  - BEV FDE (Final Displacement Error at Z = 18.0m) — Baseline Circle vs Causal Clothoid
  - Image u_bot error at y = 375px vs Exact LiDAR u_bot
  - Visual comparison images (Green = Exact LiDAR GT, Cyan/White = Causal Clothoid, Orange = Baseline)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np

from clothoid_depth_vo import CameraIntrinsics, ClothoidDepthVOEngine, ClothoidVOConfig


def eval_bev_ade_fde(gt_bev: List[List[float]], pred_bev: np.ndarray) -> Tuple[float, float]:
    """Compute ADE over overlapping Z in [5.5m, 20.0m] and FDE near Z=18m."""
    gt_arr = np.asarray(gt_bev, dtype=np.float64)
    if gt_arr.shape[0] < 3 or pred_bev.shape[0] < 3:
        return float("nan"), float("nan")
    z_lo = max(5.5, float(gt_arr[0, 1]), float(pred_bev[0, 1]))
    z_hi = min(20.0, float(gt_arr[-1, 1]), float(pred_bev[-1, 1]))
    if z_hi <= z_lo + 1.0:
        return float("nan"), float("nan")
    z_eval = np.linspace(z_lo, z_hi, 15)
    x_gt = np.interp(z_eval, gt_arr[:, 1], gt_arr[:, 0])
    x_pr = np.interp(z_eval, pred_bev[:, 1], pred_bev[:, 0])
    errs = np.abs(x_pr - x_gt)
    ade = float(np.mean(errs))
    z_fde = min(18.0, z_hi)
    fde = abs(float(np.interp(z_fde, pred_bev[:, 1], pred_bev[:, 0])) - float(np.interp(z_fde, gt_arr[:, 1], gt_arr[:, 0])))
    return ade, fde


def circle_bev_from_kappa(kappa: float, z_max: float = 24.0) -> np.ndarray:
    s = np.linspace(2.5, z_max, 24)
    if abs(kappa) < 1e-4:
        return np.column_stack([np.zeros_like(s), s])
    th = np.clip(kappa * s, -math.radians(65.0), math.radians(65.0))
    x = (1.0 - np.cos(th)) / kappa
    z = np.sin(th) / kappa
    return np.column_stack([x, z])


def interp_u_bot(px_list: List[Tuple[int, int]]) -> float | None:
    for i in range(len(px_list) - 1):
        u0, v0 = px_list[i]
        u1, v1 = px_list[i + 1]
        if (v0 >= 375 >= v1) or (v1 >= 375 >= v0):
            if abs(v0 - v1) > 0:
                return round(u0 + ((375.0 - v0) / float(v1 - v0)) * (u1 - u0), 1)
    if px_list and abs(px_list[0][1] - 375) <= 20:
        return float(px_list[0][0])
    return None


def main() -> None:
    kitti_root = Path(r"e:\KLTN_ADAS_ARTIFACT\KITTI_Tracking_Local\training")
    depth_npz = Path(r"e:\KLTN_ADAS_ARTIFACT\Pipeline_test_15\depth_maps_834_fp16.npz")
    baseline_jsonl = Path(r"e:\KLTN_ADAS_ARTIFACT\Pipeline_test_18\pipeline_replay_frames.jsonl")
    lidar_gt_json = Path(r"e:\KLTN_ADAS_ARTIFACT\Exact_LiDAR_GT_Seq0001\exact_lidar_gt_0001.json")
    out_dir = Path(r"e:\KLTN_ADAS_ARTIFACT\Clothoid_v3_LiDAR_Eval")
    vis_dir = out_dir / "vis"
    vis_dir.mkdir(parents=True, exist_ok=True)

    gt_data = json.loads(lidar_gt_json.read_text(encoding="utf-8"))
    step_gt = {int(k): v for k, v in gt_data["step_stats"].items()}
    frame_gt = gt_data["frames"]

    all_refs = [json.loads(l) for l in baseline_jsonl.read_text(encoding="utf-8").splitlines() if l.strip()]
    dmaps = np.load(str(depth_npz))["depth_maps"]

    cam = CameraIntrinsics()
    eng = ClothoidDepthVOEngine(cam=cam, cfg=ClothoidVOConfig())

    vis_targets = {
        ("0001", 215), ("0001", 224), ("0001", 228), ("0001", 232),
        ("0001", 236), ("0001", 240), ("0001", 245), ("0000", 106),
    }

    v_errs, om_errs = [], []
    ade_base_l, fde_base_l = [], []
    ade_cl_l, fde_cl_l = [], []
    ubot_errs = []
    rows_summary = []
    exit_x18_seq: List[Tuple[int, float, float, float, Optional[float], float]] = []  # (fidx, x18_vo, x18_gt, signed_err, s_exit, abs_om)

    cur_seq = None
    prev_ts = None
    for gidx, r in enumerate(all_refs):
        seq = r["sequence"]
        fidx = int(r["frame_idx"])
        if seq == "0002":
            continue
        if seq == "0001" and (fidx < 175 or fidx > 265):
            continue
        if seq == "0000" and fidx > 115:
            continue
        if seq != cur_seq:
            eng.reset()
            cur_seq = seq
            prev_ts = None

        ts = float(r["timestamp_s"])
        dt = 0.1 if prev_ts is None else max(0.02, min(0.5, ts - prev_ts))
        prev_ts = ts
        img_p = kitti_root / "image_02" / seq / f"{fidx:06d}.png"
        img = cv2.imread(str(img_p))
        if img is None:
            from PIL import Image, ImageFile
            ImageFile.LOAD_TRUNCATED_IMAGES = True
            img = np.asarray(Image.open(img_p).convert("RGB"))[:, :, ::-1].copy()
        dmap = dmaps[gidx]
        out = eng.update(img, dmap, r.get("objects_3d", []), dt=dt)
        kin = out.kinematics
        traj = out.trajectory

        if seq == "0001" and 186 <= fidx <= 262:
            gt_s = step_gt.get(fidx)
            gt_f = frame_gt.get(f"0001_{fidx:06d}")
            if gt_s and gt_f:
                v_errs.append(abs(kin.v_ego_mps - gt_s["v_true_mps"]))
                om_errs.append(abs(kin.omega_rad_s - gt_s["omega_true_rad_s"]))
                kb = float(r["road_context"].get("kappa_ego", 0.0) or 0.0)
                ab, fb = eval_bev_ade_fde(gt_f["pts_bev"], circle_bev_from_kappa(kb))
                ac, fc = eval_bev_ade_fde(gt_f["pts_bev"], traj.center_bev)
                if not math.isnan(ab) and not math.isnan(ac):
                    ade_base_l.append(ab); fde_base_l.append(fb)
                    ade_cl_l.append(ac); fde_cl_l.append(fc)
                ub_pred = interp_u_bot(traj.center_px)
                ub_gt = gt_f.get("u_bot_at_y375")
                if ub_pred is not None and ub_gt is not None:
                    ubot_errs.append(abs(ub_pred - ub_gt))
                # Track signed lateral error & temporal smoothness during EXITING/unwinding (f0220..f0245)
                if 220 <= fidx <= 245:
                    gt_arr = np.asarray(gt_f["pts_bev"], dtype=np.float64)
                    x18_vo = float(np.interp(18.0, traj.center_bev[:, 1], traj.center_bev[:, 0]))
                    x18_gt = float(np.interp(18.0, gt_arr[:, 1], gt_arr[:, 0])) if gt_arr[-1, 1] >= 12.0 else float("nan")
                    exit_x18_seq.append((fidx, x18_vo, x18_gt, x18_vo - x18_gt, kin.s_exit_m, abs(kin.omega_rad_s)))
                rows_summary.append((fidx, gt_s["v_true_mps"], kin.v_ego_mps, gt_s["omega_true_rad_s"], kin.omega_rad_s, kin.steering_phase, kin.curve_radius_m, kin.s_exit_m, ab, ac, fb, fc, ub_gt, ub_pred))

        if (seq, fidx) in vis_targets:
            canvas = img.copy()
            # 1. Baseline Test 18 corridor (Orange)
            fl_b = r["five_lane"]
            for k_b in ("lane_l_px", "lane_r_px"):
                pts_b = fl_b.get(k_b) or []
                if len(pts_b) >= 2:
                    cv2.polylines(canvas, [np.array(pts_b, dtype=np.int32)], False, (0, 120, 255), 2, cv2.LINE_AA)
            # 2. Exact LiDAR GT centerline (Bright Green, if Seq 0001)
            gt_f = frame_gt.get(f"{seq}_{fidx:06d}") if seq == "0001" else None
            if gt_f:
                gt_px = []
                for xb, zb in gt_f["pts_bev"]:
                    if zb >= 2.0:
                        u = cam.c_u_px + cam.f_u_px * ((xb + cam.x_cam_to_ego_m) / zb)
                        v = cam.c_v_px + cam.f_v_px * (cam.h_cam_m / zb)
                        if 0 <= u < 1242 and 170 <= v < 380:
                            gt_px.append((int(round(u)), int(round(v))))
                if len(gt_px) >= 2:
                    cv2.polylines(canvas, [np.array(gt_px, dtype=np.int32)], False, (0, 255, 0), 3, cv2.LINE_AA)
            # 3. Causal Clothoid v3.0 corridor (Cyan/White, depth-clipped, exact P2)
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
            sx_str = f"{kin.s_exit_m:.1f}m" if kin.s_exit_m is not None else "--"
            hdr = (
                f"CLOTHOID v5.0 (3D PITCH VO + PURE FRESNEL + DEPTH CLIP) | {seq} f{fidx:04d} | {kin.steering_phase} | "
                f"v={kin.v_ego_mps:.2f} om={kin.omega_rad_s:+.3f} R={kin.curve_radius_m:.1f}m s_ex={sx_str} | "
                f"Green=LiDAR_GT White=Clothoid Orange=Base"
            )
            cv2.putText(canvas, hdr, (8, 23), cv2.FONT_HERSHEY_SIMPLEX, 0.46, (240, 240, 240), 1, cv2.LINE_AA)
            cv2.imwrite(str(vis_dir / f"v3_{seq}_f{fidx:04d}.jpg"), canvas)

    # Compute temporal consistency & monotonicity metrics (AGENTS.md Rule 6)
    dx18_steps = []
    s_exit_violations = 0
    sign_flips = 0
    prev_sign = 0
    for idx_e in range(1, len(exit_x18_seq)):
        f_p, x_p, _, _, sx_p, om_p = exit_x18_seq[idx_e - 1]
        f_c, x_c, _, se_c, sx_c, om_c = exit_x18_seq[idx_e]
        dx18_steps.append((abs(x_c - x_p), f_p, f_c, x_p, x_c))
        if sx_p is not None and sx_c is not None and (sx_c - sx_p) > 0.30 and om_c <= om_p + 0.04:
            s_exit_violations += 1
        if f_c >= 224 and not math.isnan(se_c) and abs(se_c) > 0.50:
            cur_sign = 1 if se_c > 0 else -1
            if prev_sign != 0 and cur_sign != prev_sign:
                sign_flips += 1
            prev_sign = cur_sign
    max_dx18 = max(dx18_steps, key=lambda t: t[0]) if dx18_steps else (0.0, 0, 0, 0.0, 0.0)
    mean_dx18 = float(np.mean([t[0] for t in dx18_steps])) if dx18_steps else 0.0

    print("========================================================================================================")
    print("CAUSAL CLOTHOID v5.0 vs EXACT 2.57cm LIDAR GROUND TRUTH (Seq 0001 | f0186..f0262)")
    print("========================================================================================================")
    print(f"  MAE(v_ego)   vs LiDAR GT : {np.mean(v_errs):.3f} m/s")
    print(f"  MAE(omega)   vs LiDAR GT : {np.mean(om_errs):.4f} rad/s ({math.degrees(np.mean(om_errs)):.2f} deg/s)")
    print(f"  BEV ADE      [5.5..20m]  : Baseline={np.mean(ade_base_l):.3f} m  -->  Clothoid v3.1={np.mean(ade_cl_l):.3f} m")
    print(f"  BEV FDE      [@ 18.0m]   : Baseline={np.mean(fde_base_l):.3f} m  -->  Clothoid v3.1={np.mean(fde_cl_l):.3f} m")
    print(f"  u_bot MAE    [@ y=375px] : {np.mean(ubot_errs):.1f} px (median={np.median(ubot_errs):.1f} px)")
    print(f"  [TEMPORAL] Max |dX_18m|/f: {max_dx18[0]:.2f} m (f{max_dx18[1]:04d}->{max_dx18[2]:04d}: {max_dx18[3]:+.2f}->{max_dx18[4]:+.2f}m) | Mean={mean_dx18:.2f} m/f")
    print(f"  [TEMPORAL] s_exit upward violations: {s_exit_violations} | Lateral sign-flips (>0.5m, f224..245): {sign_flips}")
    print("\nFrame | v_GT  v_VO | om_GT   om_VO  | Phase    R_VO   s_ex | ADE_b ADE_c | FDE_b FDE_c | uB_GT uB_VO")
    for row in rows_summary:
        f, vg, vv, og, ov, ph, rv, sx, ab, ac, fb, fc, ubg, ubp = row
        if f in {190, 200, 210, 215, 220, 224, 228, 232, 236, 240, 244, 245, 250, 255}:
            sxs = f"{sx:4.1f}" if sx is not None else "  --"
            ubgs = f"{ubg:5.1f}" if ubg is not None else "   --"
            ubps = f"{ubp:5.1f}" if ubp is not None else "   --"
            print(f"f{f:04d} | {vg:4.2f}  {vv:4.2f} | {og:+6.3f} {ov:+6.3f} | {ph:8s} {rv:5.1f}  {sxs} | {ab:5.2f} {ac:5.2f} | {fb:5.2f} {fc:5.2f} | {ubgs} {ubps}")


if __name__ == "__main__":
    main()
