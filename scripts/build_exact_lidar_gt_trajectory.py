#!/usr/bin/env python3
"""
Exact LiDAR 3D Ground-Truth Ego Trajectory Builder (KITTI label_02/0001.txt)
============================================================================
Computes the centimeter-accurate SE(2) ego-vehicle trajectory over Seq 0001 (f0180..f0285)
directly from static parked vehicles' LiDAR 3D coordinates in official KITTI label_02/0001.txt
via RANSAC + Kabsch/SVD rigid registration (zero camera/depth estimation error).

Used strictly as an objective Ground-Truth benchmark to:
  1. Measure the EXACT pixel u_bot at y=375px where the real KITTI car crosses the image bottom.
  2. Measure exact true v_ego(t), omega(t), R(t) and total turn angle.
  3. Generate the exact ideal anchor set for evaluating causal Only-Vision Clothoid algorithms.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Dict, List, Tuple

import cv2
import numpy as np


def load_kitti_p2(calib_path: Path) -> Dict[str, float]:
    for line in calib_path.read_text(encoding="utf-8").splitlines():
        if line.startswith("P2:"):
            vals = np.fromstring(line.split(":", 1)[1], sep=" ").reshape(3, 4)
            fu = float(vals[0, 0])
            fv = float(vals[1, 1])
            cu = float(vals[0, 2])
            cv_y = float(vals[1, 2])
            tx = float(vals[0, 3]) / fu
            return {"f_u": fu, "f_v": fv, "c_u": cu, "c_v": cv_y, "tx_ego": tx}
    raise RuntimeError(f"P2 not found in {calib_path}")


def load_label02(label_path: Path) -> Dict[int, Dict[int, np.ndarray]]:
    """Return {frame_idx: {track_id: np.array([X, Z])}} in Cam 0 frame from KITTI label_02."""
    by_frame: Dict[int, Dict[int, np.ndarray]] = {}
    for line in label_path.read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if len(parts) < 17:
            continue
        fidx = int(parts[0])
        tid = int(parts[1])
        cls = parts[2]
        if cls not in ("Car", "Van", "Truck"):
            continue
        x_m = float(parts[13])
        z_m = float(parts[15])
        if z_m > 1.5 and z_m < 65.0:
            by_frame.setdefault(fidx, {})[tid] = np.array([x_m, z_m], dtype=np.float64)
    return by_frame


def kabsch_2d(P: np.ndarray, Q: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Find R (2x2), t (2,) minimizing ||R @ P_i + t - Q_i||^2."""
    p_bar = P.mean(axis=0)
    q_bar = Q.mean(axis=0)
    Pc = P - p_bar
    Qc = Q - q_bar
    H = Pc.T @ Qc
    U, _, Vt = np.linalg.svd(H)
    R = Vt.T @ U.T
    if np.linalg.det(R) < 0:
        Vt[-1, :] *= -1
        R = Vt.T @ U.T
    t = q_bar - R @ p_bar
    res = np.linalg.norm((P @ R.T) + t - Q, axis=1)
    return R, t, res


def solve_rigid_step(
    objs_a: Dict[int, np.ndarray], objs_b: Dict[int, np.ndarray]
) -> Tuple[np.ndarray, np.ndarray, int, float]:
    """Robustly solve static world transform p_b = R @ p_a + t from shared parked cars."""
    common = sorted(set(objs_a.keys()) & set(objs_b.keys()))
    if len(common) < 2:
        return np.eye(2), np.zeros(2), 0, 99.0
    P = np.array([objs_a[k] for k in common], dtype=np.float64)
    Q = np.array([objs_b[k] for k in common], dtype=np.float64)

    # 2-pass outlier rejection (removes any moving car)
    R, t, res = kabsch_2d(P, Q)
    if len(common) >= 4:
        inliers = res <= max(0.25, float(np.median(res)) * 2.5)
        if int(np.count_nonzero(inliers)) >= 3:
            R, t, res = kabsch_2d(P[inliers], Q[inliers])
            return R, t, int(np.count_nonzero(inliers)), float(np.mean(res))
    return R, t, len(common), float(np.mean(res))


def main() -> None:
    kitti_root = Path(r"e:\KLTN_ADAS_ARTIFACT\KITTI_Tracking_Local\training")
    out_dir = Path(r"e:\KLTN_ADAS_ARTIFACT\Exact_LiDAR_GT_Seq0001")
    vis_dir = out_dir / "vis"
    vis_dir.mkdir(parents=True, exist_ok=True)

    p2 = load_kitti_p2(kitti_root / "calib" / "0001.txt")
    labels = load_label02(kitti_root / "label_02" / "0001.txt")

    # Solve step-by-step exact SE(2) world-to-frame transforms T_w_f for f = 180..285
    # Convention: p_cam_f = R_wf @ p_world + t_wf  <=>  camera position in world = -R_wf^T @ t_wf
    f_start, f_end = 180, 285
    R_wf: Dict[int, np.ndarray] = {f_start: np.eye(2)}
    t_wf: Dict[int, np.ndarray] = {f_start: np.zeros(2)}
    step_stats: Dict[int, Dict] = {}

    for f in range(f_start, f_end):
        R_ab, t_ab, n_inl, err = solve_rigid_step(labels.get(f, {}), labels.get(f + 1, {}))
        # p_{f+1} = R_ab @ p_f + t_ab = R_ab @ (R_wf[f] @ p_w + t_wf[f]) + t_ab
        R_wf[f + 1] = R_ab @ R_wf[f]
        t_wf[f + 1] = R_ab @ t_wf[f] + t_ab

        # Ego camera motion in frame f coordinates: where is origin of frame f+1 in frame f?
        # 0 = R_ab @ p_f + t_ab => p_f = -R_ab^T @ t_ab
        ego_pos_in_f = -R_ab.T @ t_ab  # [dX, dZ] in frame f
        # Yaw change of ego car (+right, -left):
        # If ego turns LEFT (dtheta < 0), static world rotates RIGHT around ego -> R_ab = [[cos, -sin],[sin, cos]]
        # Check: a point at [0, Z] moves to [+Z*sin(|dth|), Z*cos(|dth|)] -> R_ab[0,1] > 0!
        # So dtheta_ego = -atan2(R_ab[0, 1], R_ab[0, 0])
        dtheta = -math.atan2(R_ab[0, 1], R_ab[0, 0])
        dist = float(np.linalg.norm(ego_pos_in_f))
        dt = 0.1
        step_stats[f + 1] = {
            "dX": round(float(ego_pos_in_f[0]), 4),
            "dZ": round(float(ego_pos_in_f[1]), 4),
            "v_true_mps": round(dist / dt, 3),
            "omega_true_rad_s": round(dtheta / dt, 4),
            "n_inliers": n_inl,
            "fit_err_m": round(err, 4),
        }

    # Check total turn angle f0186..f0245
    tot_ang = sum(step_stats[f]["omega_true_rad_s"] * 0.1 for f in range(186, 246))
    mean_err = float(np.mean([step_stats[f]["fit_err_m"] for f in range(186, 263)]))
    print(f"[EXACT LIDAR SE(2) GT f0186..f0245]")
    print(f"  Total turn angle  : {tot_ang:+.4f} rad ({math.degrees(tot_ang):+.2f} deg)")
    print(f"  Mean Kabsch error : {mean_err*100:.2f} cm across static parked cars")
    print("\nFrame | v_LiDAR(m/s) | om_LiDAR(rad/s) | R_LiDAR(m) | inl | err(cm)")
    for f in [190, 200, 210, 215, 220, 224, 228, 232, 236, 240, 245, 250, 255]:
        s = step_stats[f]
        om = s["omega_true_rad_s"]
        R_m = abs(s["v_true_mps"] / om) if abs(om) > 0.01 else 999.0
        print(f"f{f:04d} | {s['v_true_mps']:12.2f} | {om:+15.4f} | {R_m:10.1f} | {s['n_inliers']:3d} | {s['fit_err_m']*100:6.2f}")

    # Compute exact ego camera positions in world frame: C_w[f] = -R_wf[f]^T @ t_wf[f]
    C_w = {f: (-R_wf[f].T @ t_wf[f]) for f in range(f_start, f_end + 1)}

    # For key frames, express future real ego positions C_w[f0+k] directly in frame f0 coordinates!
    vis_targets = [215, 224, 232, 236, 245]
    gt_records: Dict[str, Dict] = {}
    h_cam = 1.65

    print("\n--- EXACT LIDAR GT BOTTOM-EDGE CROSSING (y=375px, Z_bot=5.89m) ---")
    for f0 in range(186, 263):
        pts_bev = []
        for f_fut in range(f0 + 1, min(f_end + 1, f0 + 40)):
            # Exact position of real KITTI car at f_fut expressed in frame f0's Cam 0 coordinates!
            p_in_f0 = R_wf[f0] @ C_w[f_fut] + t_wf[f0]
            xb, zb = float(p_in_f0[0]), float(p_in_f0[1])
            if zb > 0.5 and zb < 40.0:
                pts_bev.append([round(xb, 3), round(zb, 3)])

        # Project using EXACT P2 (c_v = 172.854, tx_ego = +0.0622m)
        proj_c = []
        proj_l = []
        proj_r = []
        for idx_p, (xb, zb) in enumerate(pts_bev):
            if zb < 2.0:
                continue
            # Local tangent for normal wheel offset +-1.10m
            if idx_p + 1 < len(pts_bev):
                dx_t = pts_bev[idx_p + 1][0] - xb
                dz_t = pts_bev[idx_p + 1][1] - zb
            elif idx_p > 0:
                dx_t = xb - pts_bev[idx_p - 1][0]
                dz_t = zb - pts_bev[idx_p - 1][1]
            else:
                dx_t, dz_t = 0.0, 1.0
            norm_t = max(1e-6, math.hypot(dx_t, dz_t))
            nx, nz = dz_t / norm_t, -dx_t / norm_t  # right normal

            u = p2["c_u"] + p2["f_u"] * ((xb + p2["tx_ego"]) / zb)
            v = p2["c_v"] + p2["f_v"] * (h_cam / zb)
            proj_c.append((u, v, xb, zb))

            xl, zl = xb - 1.10 * nx, zb - 1.10 * nz
            xr, zr = xb + 1.10 * nx, zb + 1.10 * nz
            if zl > 1.5 and zr > 1.5:
                ul = p2["c_u"] + p2["f_u"] * ((xl + p2["tx_ego"]) / zl)
                vl = p2["c_v"] + p2["f_v"] * (h_cam / zl)
                ur = p2["c_u"] + p2["f_u"] * ((xr + p2["tx_ego"]) / zr)
                vr = p2["c_v"] + p2["f_v"] * (h_cam / zr)
                proj_l.append((ul, vl))
                proj_r.append((ur, vr))

        # Interpolate EXACT u_bot where real KITTI trajectory crosses y = 375.0 px!
        u_bot_375 = None
        for i in range(len(proj_c) - 1):
            u0, v0 = proj_c[i][0], proj_c[i][1]
            u1, v1 = proj_c[i + 1][0], proj_c[i + 1][1]
            if (v0 >= 375.0 >= v1) or (v1 >= 375.0 >= v0):
                if abs(v0 - v1) > 1e-6:
                    t_i = (375.0 - v0) / (v1 - v0)
                    u_bot_375 = round(u0 + t_i * (u1 - u0), 1)
                    break

        gt_records[f"0001_{f0:06d}"] = {
            "frame_idx": f0,
            "u_bot_at_y375": u_bot_375,
            "pts_bev": pts_bev,
        }

        if f0 in vis_targets:
            print(f"  f{f0:04d} | EXACT LiDAR u_bot @ y=375px = {u_bot_375} px (image center=621.0, straight ego=617.5)")
            img = cv2.imread(str(kitti_root / "image_02" / "0001" / f"{f0:06d}.png"))
            # Draw vertical reference tick at u=617.5 (straight ego hood) and u=621 (image center)
            cv2.line(img, (621, 355), (621, 375), (255, 255, 255), 1)
            vis_c = [(int(round(u)), int(round(v))) for u, v, _, _ in proj_c if 0 <= u < 1242 and 170 <= v < 380]
            vis_l = [(int(round(u)), int(round(v))) for u, v in proj_l if -50 <= u < 1292 and 170 <= v < 385]
            vis_r = [(int(round(u)), int(round(v))) for u, v in proj_r if -50 <= u < 1292 and 170 <= v < 385]
            if len(vis_c) >= 2:
                cv2.polylines(img, [np.array(vis_c, dtype=np.int32)], False, (0, 255, 0), 3, cv2.LINE_AA)
            for u, v in vis_c:
                cv2.circle(img, (u, v), 3, (0, 255, 255), -1)
            if len(vis_l) >= 2:
                cv2.polylines(img, [np.array(vis_l, dtype=np.int32)], False, (0, 200, 255), 2, cv2.LINE_AA)
            if len(vis_r) >= 2:
                cv2.polylines(img, [np.array(vis_r, dtype=np.int32)], False, (0, 200, 255), 2, cv2.LINE_AA)
            if u_bot_375 is not None:
                cv2.circle(img, (int(round(u_bot_375)), 372), 6, (0, 0, 255), -1)
                cv2.putText(img, f"u_bot={u_bot_375:.0f}px", (int(round(u_bot_375)) + 10, 368),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 80, 255), 2, cv2.LINE_AA)

            cv2.rectangle(img, (0, 0), (1242, 34), (20, 20, 20), -1)
            hdr = (
                f"EXACT LIDAR 3D GROUND-TRUTH TRAJECTORY | Seq:0001 f{f0:04d} | "
                f"Kabsch err={mean_err*100:.1f}cm | u_bot@375={u_bot_375}px | Exact P2 (cv=172.85)"
            )
            cv2.putText(img, hdr, (10, 23), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (240, 240, 240), 1, cv2.LINE_AA)
            cv2.imwrite(str(vis_dir / f"lidar_gt_0001_f{f0:04d}.jpg"), img)

    (out_dir / "exact_lidar_gt_0001.json").write_text(json.dumps({"step_stats": step_stats, "frames": gt_records}, indent=2), encoding="utf-8")
    print(f"\nSaved exact LiDAR GT to {out_dir}")


if __name__ == "__main__":
    main()
