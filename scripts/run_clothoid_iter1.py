#!/usr/bin/env python3
"""
Iteration 1 Full 834-Frame Evaluation & Visual Verification Runner
for Clothoid + Kalman [omega, alpha_yaw] + Pinhole-Depth 3D VO.

Runs strictly on real KITTI PNG images, real float16 depth maps
(Pipeline_test_15/depth_maps_834_fp16.npz), and real baseline telemetry
(Pipeline_test_18/pipeline_replay_frames.jsonl). Zero mock / zero slicing.
"""

from __future__ import annotations

import argparse
import json
import math
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np

from clothoid_depth_vo import (
    CameraIntrinsics,
    ClothoidDepthVOEngine,
    ClothoidVOConfig,
    ClothoidVOOutput,
)


def render_comparison_frame(
    img_bgr: np.ndarray,
    ref: Dict,
    out: ClothoidVOOutput,
    cam: Optional[CameraIntrinsics] = None,
) -> np.ndarray:
    """Render perspective overlay (Baseline Test 18 vs Iter 1 Clothoid) + BEV mini-map."""
    canvas = img_bgr.copy()
    h, w = canvas.shape[:2]
    kin = out.kinematics
    traj = out.trajectory
    chk = out.corridor_check
    rc_base = ref["road_context"]
    fl_base = ref["five_lane"]

    # 1. Draw Baseline Test 18 corridor (orange/red thin lines for comparison)
    for key in ("lane_l_px", "lane_r_px"):
        pts = fl_base.get(key) or []
        if len(pts) >= 2:
            cv2.polylines(canvas, [np.array(pts, dtype=np.int32)], False, (0, 120, 255), 2, cv2.LINE_AA)
    pts_bc = fl_base.get("lane_c_px") or []
    if len(pts_bc) >= 2:
        cv2.polylines(canvas, [np.array(pts_bc, dtype=np.int32)], False, (0, 60, 255), 1, cv2.LINE_AA)

    # 2. Draw Iter 1 Clothoid corridor (filled translucent cyan-green + crisp borders)
    if len(traj.left_px) >= 2 and len(traj.right_px) >= 2:
        overlay = canvas.copy()
        poly = np.array(traj.left_px + traj.right_px[::-1], dtype=np.int32)
        phase_col = {
            "STRAIGHT": (60, 210, 80),
            "ENTERING": (255, 190, 0),
            "APEX": (255, 80, 180),
            "EXITING": (0, 230, 230),
        }.get(kin.steering_phase, (60, 210, 80))
        cv2.fillPoly(overlay, [poly], phase_col)
        cv2.addWeighted(overlay, 0.28, canvas, 0.72, 0.0, canvas)
        cv2.polylines(canvas, [np.array(traj.left_px, dtype=np.int32)], False, (0, 255, 255), 2, cv2.LINE_AA)
        cv2.polylines(canvas, [np.array(traj.right_px, dtype=np.int32)], False, (0, 255, 255), 2, cv2.LINE_AA)
    if len(traj.center_px) >= 2:
        cv2.polylines(canvas, [np.array(traj.center_px, dtype=np.int32)], False, (255, 255, 255), 2, cv2.LINE_AA)

    # Mark s_exit point on image if in EXITING phase (exact arc length ahead of visible hood z_hood_m)
    if kin.steering_phase == "EXITING" and kin.s_exit_m is not None:
        cam_vis = cam if cam is not None else CameraIntrinsics()
        c_bev = traj.center_bev
        # Find anchor index (first point at or after z_hood_m) and accumulate true arc length
        idx0 = int(np.searchsorted(c_bev[:, 1], cam_vis.z_hood_m - 1e-3))
        if idx0 < len(c_bev) - 1:
            seg = np.diff(c_bev[idx0:], axis=0)
            s_cum = np.concatenate(([0.0], np.cumsum(np.hypot(seg[:, 0], seg[:, 1]))))
            if kin.s_exit_m <= s_cum[-1]:
                x_ex = float(np.interp(kin.s_exit_m, s_cum, c_bev[idx0:, 0]))
                z_ex = float(np.interp(kin.s_exit_m, s_cum, c_bev[idx0:, 1]))
                u_ex = int(round(cam_vis.c_u_px + cam_vis.f_u_px * (x_ex + cam_vis.x_cam_to_ego_m) / z_ex))
                v_ex = int(round(cam_vis.c_v_effective_px + cam_vis.f_v_px * cam_vis.h_cam_m / z_ex))
                if 0 <= u_ex < w and 0 <= v_ex < h:
                    cv2.circle(canvas, (u_ex, v_ex), 6, (255, 0, 255), -1)
                    cv2.putText(
                        canvas, f"s_exit={kin.s_exit_m:.1f}m",
                        (min(w - 130, u_ex + 8), max(20, v_ex - 4)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 0, 255), 1, cv2.LINE_AA,
                    )

    # 3. Draw objects_3d bboxes lightly
    for obj in ref.get("objects_3d", []):
        bx = obj.get("bbox")
        if bx and len(bx) == 4:
            x1, y1, x2, y2 = [int(v) for v in bx]
            cv2.rectangle(canvas, (x1, y1), (x2, y2), (180, 180, 180), 1)

    # 4. Build BEV mini-map panel (right side, 260 x h)
    bev_w = 260
    bev = np.full((h, bev_w, 3), 24, dtype=np.uint8)
    # BEV mapping: X in [-12m, +12m] -> [0, bev_w], Z in [0m, 28m] -> [h-20, 20]
    def bev_pt(x_m: float, z_m: float) -> Tuple[int, int]:
        px = int(round(bev_w * 0.5 + (x_m / 12.0) * (bev_w * 0.46)))
        py = int(round((h - 20) - (z_m / 28.0) * (h - 40)))
        return px, py

    # Grid lines
    for z_g in (5, 10, 15, 20, 25):
        _, py = bev_pt(0.0, float(z_g))
        cv2.line(bev, (0, py), (bev_w, py), (50, 50, 50), 1)
        cv2.putText(bev, f"{z_g}m", (4, py - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.36, (120, 120, 120), 1)
    cv2.line(bev, bev_pt(0.0, 0.0), bev_pt(0.0, 28.0), (65, 65, 65), 1)

    # Draw 3D Depth drivable corridor free-space bounds in BEV (dark green dots)
    for (xl, zt), (xr, _) in zip(chk.free_left_bev, chk.free_right_bev):
        cv2.line(bev, bev_pt(xl, zt), bev_pt(xr, zt), (45, 95, 45), 2)

    # Draw Baseline circular arc in BEV (red-orange) using baseline kappa_ego
    k_base = float(rc_base.get("kappa_ego", 0.0) or 0.0)
    z_b = np.linspace(2.5, 26.0, 30)
    if abs(k_base) > 1e-4:
        # Constant-curvature circle arc
        th_b = np.clip(k_base * z_b, -math.radians(75), math.radians(75))
        x_b = (1.0 - np.cos(th_b)) / k_base
        z_bc = np.sin(th_b) / k_base
        pts_b = np.array([bev_pt(float(xv), float(zv)) for xv, zv in zip(x_b, z_bc)], dtype=np.int32)
    else:
        pts_b = np.array([bev_pt(0.0, float(zv)) for zv in z_b], dtype=np.int32)
    cv2.polylines(bev, [pts_b], False, (0, 90, 255), 2, cv2.LINE_AA)

    # Draw Iter 1 Clothoid centerline + edges in BEV (cyan/yellow)
    pts_cl = np.array([bev_pt(float(p[0]), float(p[1])) for p in traj.left_bev], dtype=np.int32)
    pts_cr = np.array([bev_pt(float(p[0]), float(p[1])) for p in traj.right_bev], dtype=np.int32)
    pts_cc = np.array([bev_pt(float(p[0]), float(p[1])) for p in traj.center_bev], dtype=np.int32)
    cv2.polylines(bev, [pts_cl], False, (0, 220, 220), 1, cv2.LINE_AA)
    cv2.polylines(bev, [pts_cr], False, (0, 220, 220), 1, cv2.LINE_AA)
    cv2.polylines(bev, [pts_cc], False, (255, 255, 255), 2, cv2.LINE_AA)
    cv2.circle(bev, bev_pt(0.0, 0.0), 5, (0, 255, 0), -1)

    cv2.putText(bev, "BEV: White=Clothoid", (8, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.40, (255, 255, 255), 1, cv2.LINE_AA)
    cv2.putText(bev, "Orange=Base Circle", (8, 32), cv2.FONT_HERSHEY_SIMPLEX, 0.40, (0, 120, 255), 1, cv2.LINE_AA)
    cv2.putText(bev, "Green=3D FreeSpace", (8, 48), cv2.FONT_HERSHEY_SIMPLEX, 0.40, (80, 200, 80), 1, cv2.LINE_AA)

    body = np.hstack([canvas, bev])
    tot_w = body.shape[1]
    bar = np.zeros((50, tot_w, 3), dtype=np.uint8)
    s_ex_txt = f"{kin.s_exit_m:.1f}m" if kin.s_exit_m is not None else "--"
    line1 = (
        f"CLOTHOID ITER-1 | Seq:{ref['sequence']} f{ref['frame_idx']:04d} | "
        f"Phase:{kin.steering_phase:8s} ({kin.turn_dir:8s}) | "
        f"om:{kin.omega_rad_s:+.3f} rad/s | al:{kin.alpha_yaw_rad_s2:+.3f} rad/s2 | "
        f"v:{kin.v_ego_mps:4.2f} m/s | R:{kin.curve_radius_m:6.1f}m | s_exit:{s_ex_txt}"
    )
    line2 = (
        f"BASELINE T18    | om:{rc_base['omega_rad_s']:+.3f} | v:{rc_base['v_ego_mps']:4.2f} | "
        f"R:{str(rc_base['curve_radius_m']):>6s}m | dir:{rc_base['curve_turn_dir']:8s} || "
        f"3D-Clear:{chk.clearance_ratio:.2f} (dev:{chk.mean_axis_dev_m:.2f}m, ref:{chk.s_exit_refined}) | "
        f"Inl:{kin.n_inliers:2d} | CPU:{out.cpu_time_ms:.2f}ms"
    )
    cv2.putText(bar, line1, (10, 19), cv2.FONT_HERSHEY_SIMPLEX, 0.46, (235, 255, 235), 1, cv2.LINE_AA)
    cv2.putText(bar, line2, (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.44, (180, 210, 255), 1, cv2.LINE_AA)
    return np.vstack([bar, body])


def run_iteration_1(
    kitti_root: Path,
    depth_npz_path: Path,
    baseline_jsonl_path: Path,
    out_dir: Path,
) -> Dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    vis_dir = out_dir / "vis"
    vis_dir.mkdir(parents=True, exist_ok=True)

    ref_frames = [json.loads(line) for line in open(baseline_jsonl_path, encoding="utf-8")]
    npz = np.load(str(depth_npz_path))
    depth_maps = npz["depth_maps"]
    assert len(ref_frames) == len(depth_maps), f"Length mismatch: {len(ref_frames)} vs {len(depth_maps)}"

    cam = CameraIntrinsics()
    cfg = ClothoidVOConfig()
    engine = ClothoidDepthVOEngine(cam=cam, cfg=cfg)

    vis_targets = {
        ("0001", 215), ("0001", 224), ("0001", 232), ("0001", 236), ("0001", 245), ("0001", 255),
        ("0000", 50), ("0000", 106), ("0001", 301),
    }

    records: List[Dict] = []
    cpu_times: List[float] = []
    cur_seq = None
    prev_ts = None

    t_wall0 = time.perf_counter()
    for idx, ref in enumerate(ref_frames):
        seq = ref["sequence"]
        fidx = int(ref["frame_idx"])
        ts = float(ref["timestamp_s"])
        if seq != cur_seq:
            engine.reset()
            cur_seq = seq
            prev_ts = None

        dt = 0.1 if prev_ts is None else max(0.02, min(0.5, ts - prev_ts))
        prev_ts = ts

        img_path = kitti_root / seq / f"{fidx:06d}.png"
        frame_bgr = cv2.imread(str(img_path))
        if frame_bgr is None:
            raise FileNotFoundError(f"Missing KITTI image: {img_path}")

        dmap_raw = depth_maps[idx]
        out = engine.update(
            frame_bgr=frame_bgr,
            depth_map_raw=dmap_raw,
            objects_3d=ref.get("objects_3d", []),
            dt=dt,
            depth_already_calibrated=False,
        )
        # Exclude very first frame of each sequence (no prev frame) from steady-state CPU stats
        if fidx > 0:
            cpu_times.append(out.cpu_time_ms)

        kin = out.kinematics
        traj = out.trajectory
        chk = out.corridor_check
        rc_b = ref["road_context"]

        # Lateral X at Z=18m and Z=22m for Clothoid vs Baseline Circle
        c_z = traj.center_bev[:, 1]
        c_x = traj.center_bev[:, 0]
        x_at_18 = float(np.interp(18.0, c_z, c_x)) if c_z[-1] >= 18.0 else float(c_x[-1])
        x_at_22 = float(np.interp(22.0, c_z, c_x)) if c_z[-1] >= 22.0 else float(c_x[-1])

        kb = float(rc_b.get("kappa_ego", 0.0) or 0.0)
        if abs(kb) > 1e-4:
            th18 = max(-math.radians(75), min(math.radians(75), kb * 18.0))
            xb_18 = (1.0 - math.cos(th18)) / kb
        else:
            xb_18 = 0.0

        rec = {
            "sequence": seq,
            "frame_idx": fidx,
            "base_omega": float(rc_b["omega_rad_s"]),
            "base_v_ego": float(rc_b["v_ego_mps"]),
            "base_kappa": kb,
            "base_radius": float(rc_b["curve_radius_m"]),
            "base_dir": str(rc_b["curve_turn_dir"]),
            "base_x_18m": round(xb_18, 2),
            "omega": kin.omega_rad_s,
            "omega_meas": kin.omega_meas_rad_s,
            "alpha_yaw": kin.alpha_yaw_rad_s2,
            "v_ego": kin.v_ego_mps,
            "v_meas": kin.v_meas_mps,
            "kappa_0": kin.kappa_0,
            "c_s": kin.c_s,
            "radius_m": kin.curve_radius_m,
            "turn_dir": kin.turn_dir,
            "phase": kin.steering_phase,
            "s_exit_m": kin.s_exit_m,
            "t_exit_s": kin.t_exit_s,
            "is_stationary": kin.is_stationary,
            "n_inliers": kin.n_inliers,
            "x_18m": round(x_at_18, 2),
            "x_22m": round(x_at_22, 2),
            "clearance_ratio": chk.clearance_ratio,
            "mean_axis_dev_m": chk.mean_axis_dev_m,
            "s_exit_refined": chk.s_exit_refined,
            "cpu_ms": out.cpu_time_ms,
        }
        records.append(rec)

        if (seq, fidx) in vis_targets:
            vis = render_comparison_frame(frame_bgr, ref, out, cam=cam)
            cv2.imwrite(str(vis_dir / f"iter1_{seq}_f{fidx:04d}.jpg"), vis, [cv2.IMWRITE_JPEG_QUALITY, 92])

    wall_s = time.perf_counter() - t_wall0
    mean_cpu = float(np.mean(cpu_times))
    p95_cpu = float(np.percentile(cpu_times, 95))
    max_cpu = float(np.max(cpu_times))

    # --- Quantitative Evaluation against 5 Acceptance Criteria ---
    by_key = {(r["sequence"], r["frame_idx"]): r for r in records}

    # Criterion 2: Exit Lag after f0245 on Seq 0001
    base_exit_frame = next(
        (f for f in range(245, 270) if by_key[("0001", f)]["base_dir"] == "STRAIGHT"),
        None,
    )
    iter1_exit_frame = next(
        (f for f in range(245, 270) if by_key[("0001", f)]["turn_dir"] == "STRAIGHT"),
        None,
    )
    base_exit_lag = (base_exit_frame - 245) if base_exit_frame is not None else -1
    iter1_exit_lag = (iter1_exit_frame - 245) if iter1_exit_frame is not None else -1

    # Criterion 4: Straight-road false bending rate
    straight_segs = (
        [("0001", f) for f in range(5, 165)]
        + [("0001", f) for f in range(330, 445)]
        + [("0002", f) for f in range(5, 233)]
    )
    false_bend_iter1 = sum(1 for k in straight_segs if by_key[k]["turn_dir"] != "STRAIGHT")
    false_bend_base = sum(1 for k in straight_segs if by_key[k]["base_dir"] != "STRAIGHT")

    # Turning segments summary
    s01_turn1 = [by_key[("0001", f)] for f in range(186, 263)]
    s00_scurve = [by_key[("0000", f)] for f in range(2, 154)]
    s01_turn2 = [by_key[("0001", f)] for f in range(291, 312)]

    summary = {
        "total_frames": len(records),
        "wall_time_s": round(wall_s, 2),
        "cpu_mean_ms": round(mean_cpu, 4),
        "cpu_p95_ms": round(p95_cpu, 4),
        "cpu_max_ms": round(max_cpu, 4),
        "criterion_2_exit_lag": {
            "ref_exit_frame": 245,
            "baseline_straight_frame": base_exit_frame,
            "baseline_exit_lag_frames": base_exit_lag,
            "iter1_straight_frame": iter1_exit_frame,
            "iter1_exit_lag_frames": iter1_exit_lag,
        },
        "criterion_3_f0232": by_key[("0001", 232)],
        "criterion_4_straight_roads": {
            "total_straight_frames": len(straight_segs),
            "baseline_false_bend_frames": false_bend_base,
            "baseline_false_bend_pct": round(100.0 * false_bend_base / len(straight_segs), 2),
            "iter1_false_bend_frames": false_bend_iter1,
            "iter1_false_bend_pct": round(100.0 * false_bend_iter1 / len(straight_segs), 2),
        },
        "seq0001_turn1_phase_counts": {
            p: sum(1 for r in s01_turn1 if r["phase"] == p)
            for p in ("STRAIGHT", "ENTERING", "APEX", "EXITING")
        },
        "seq0000_scurve_dir_counts": {
            d: sum(1 for r in s00_scurve if r["turn_dir"] == d)
            for d in ("LEFT", "RIGHT", "STRAIGHT")
        },
        "seq0001_turn2_right_detected": sum(1 for r in s01_turn2 if r["turn_dir"] == "RIGHT"),
        "seq0001_turn2_base_right_detected": sum(1 for r in s01_turn2 if r["base_dir"] == "RIGHT"),
    }

    with open(out_dir / "clothoid_iter1_results.json", "w", encoding="utf-8") as fp:
        json.dump({"summary": summary, "frames": records}, fp, indent=2)

    print("=" * 112)
    print(f"CLOTHOID ITER-1 COMPLETED | {len(records)} frames in {wall_s:.2f}s | CPU mean={mean_cpu:.3f}ms p95={p95_cpu:.3f}ms max={max_cpu:.3f}ms")
    print("=" * 112)
    print(f"[C2 Exit Lag @ f0245] Baseline={base_exit_lag} frames (f{base_exit_frame}) | Iter1={iter1_exit_lag} frames (f{iter1_exit_frame})")
    r232 = by_key[("0001", 232)]
    print(f"[C3 Path @ f0232]     Base: R={r232['base_radius']}m X(18m)={r232['base_x_18m']:+.2f}m | Iter1: phase={r232['phase']} R={r232['radius_m']}m s_exit={r232['s_exit_m']}m X(18m)={r232['x_18m']:+.2f}m clr={r232['clearance_ratio']}")
    print(f"[C4 Straight Roads]   Base false-bend={false_bend_base}/{len(straight_segs)} ({summary['criterion_4_straight_roads']['baseline_false_bend_pct']}%) | Iter1={false_bend_iter1}/{len(straight_segs)} ({summary['criterion_4_straight_roads']['iter1_false_bend_pct']}%)")
    print(f"[Seq0001 Turn1 Phases] {summary['seq0001_turn1_phase_counts']}")
    print(f"[Seq0000 S-Curve Dirs] {summary['seq0000_scurve_dir_counts']}")
    print(f"[Seq0001 Turn2 f291-311 RIGHT] Base={summary['seq0001_turn2_base_right_detected']}/21 | Iter1={summary['seq0001_turn2_right_detected']}/21")
    print("\n--- Seq 0001 | f0186 .. f0262 (Step 2 + Key Frames) ---")
    print("Frame |  Base_om Base_v Base_R BaseDir |  I1_om   I1_al  I1_v   I1_R  Phase    s_ex | X18_b  X18_i1 | Clr  Inl")
    key_fs = {215, 224, 232, 236, 245, 246, 247, 248, 255}
    for f in range(186, 263):
        if (f % 2 == 0) or (f in key_fs):
            r = by_key[("0001", f)]
            sx = f"{r['s_exit_m']:4.1f}" if r["s_exit_m"] is not None else "  --"
            print(
                f"f{f:04d} | {r['base_omega']:+7.3f} {r['base_v_ego']:5.2f} {r['base_radius']:6.1f} {r['base_dir']:>8s} | "
                f"{r['omega']:+6.3f} {r['alpha_yaw']:+7.3f} {r['v_ego']:5.2f} {r['radius_m']:6.1f} {r['phase']:8s} {sx} | "
                f"{r['base_x_18m']:+6.2f} {r['x_18m']:+6.2f} | {r['clearance_ratio']:.2f} {r['n_inliers']:3d}"
            )
    return summary


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--kitti", default=r"e:\KLTN_ADAS_ARTIFACT\KITTI_Tracking_Local\training\image_02")
    ap.add_argument("--depth-npz", default=r"e:\KLTN_ADAS_ARTIFACT\Pipeline_test_15\depth_maps_834_fp16.npz")
    ap.add_argument("--baseline-jsonl", default=r"e:\KLTN_ADAS_ARTIFACT\Pipeline_test_18\pipeline_replay_frames.jsonl")
    ap.add_argument("--out-dir", default=r"e:\KLTN_ADAS_ARTIFACT\Clothoid_Iter1")
    args = ap.parse_args()
    run_iteration_1(Path(args.kitti), Path(args.depth_npz), Path(args.baseline_jsonl), Path(args.out_dir))
