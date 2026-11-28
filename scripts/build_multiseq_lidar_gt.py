#!/usr/bin/env python3
"""
Multi-Sequence Exact LiDAR 3D Ground-Truth Ego Trajectory Builder (KITTI 0000, 0001, 0002)
==========================================================================================
Reconstructs centimeter-accurate SE(2) ego-vehicle trajectories across ALL 3 KITTI sequences
from static parked vehicles in official KITTI label_02/{0000,0001,0002}.txt using exhaustive
pairwise rigid Kabsch-RANSAC (automatically rejecting moving vehicles).

Used strictly offline as an objective Ground-Truth benchmark (never fed into Only-Vision VO).
Output: e:\\KLTN_ADAS_ARTIFACT\\MultiSeq_LiDAR_GT\\multiseq_lidar_gt.json
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Dict, List, Optional, Tuple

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


def load_label02(label_path: Path) -> Tuple[Dict[int, Dict[int, np.ndarray]], int]:
    """Return ({frame_idx: {track_id: np.array([X, Z])}}, max_frame_idx)."""
    by_frame: Dict[int, Dict[int, np.ndarray]] = {}
    max_f = 0
    for line in label_path.read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if len(parts) < 17:
            continue
        fidx = int(parts[0])
        if fidx > max_f:
            max_f = fidx
        tid = int(parts[1])
        cls = parts[2]
        if cls not in ("Car", "Van", "Truck"):
            continue
        x_m = float(parts[13])
        z_m = float(parts[15])
        if 1.5 < z_m < 65.0:
            by_frame.setdefault(fidx, {})[tid] = np.array([x_m, z_m], dtype=np.float64)
    return by_frame, max_f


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


def solve_rigid_step_ransac(
    objs_a: Dict[int, np.ndarray],
    objs_b: Dict[int, np.ndarray],
    inlier_thresh_m: float = 0.18,
) -> Tuple[np.ndarray, np.ndarray, int, float, bool]:
    """Exhaustive pairwise rigid Kabsch-RANSAC rejecting moving vehicles."""
    common = sorted(set(objs_a.keys()) & set(objs_b.keys()))
    n = len(common)
    if n < 2:
        return np.eye(2), np.zeros(2), 0, 99.0, False

    P = np.array([objs_a[k] for k in common], dtype=np.float64)
    Q = np.array([objs_b[k] for k in common], dtype=np.float64)

    best_inliers: Optional[np.ndarray] = None
    best_count = 0
    best_err = 99.0

    for i in range(n):
        for j in range(i + 1, n):
            da = float(np.linalg.norm(P[j] - P[i]))
            db = float(np.linalg.norm(Q[j] - Q[i]))
            # Pair must be spatially separated and rigid across frames
            if da < 1.5 or abs(da - db) > inlier_thresh_m:
                continue
            R_c, t_c, _ = kabsch_2d(P[[i, j]], Q[[i, j]])
            ego_pos = -R_c.T @ t_c
            dtheta = -math.atan2(R_c[0, 1], R_c[0, 0])
            # Physical 10Hz ego-car motion sanity bounds
            if not (-0.30 <= ego_pos[1] <= 3.0 and abs(ego_pos[0]) <= 0.80 and abs(dtheta) <= 0.14):
                continue
            res_all = np.linalg.norm((P @ R_c.T) + t_c - Q, axis=1)
            inl = res_all <= inlier_thresh_m
            cnt = int(np.count_nonzero(inl))
            err = float(np.mean(res_all[inl])) if cnt > 0 else 99.0
            if cnt > best_count or (cnt == best_count and err < best_err):
                best_count = cnt
                best_err = err
                best_inliers = inl

    if best_inliers is None or best_count < 2:
        return np.eye(2), np.zeros(2), 0, 99.0, False

    R_fin, t_fin, res_fin = kabsch_2d(P[best_inliers], Q[best_inliers])
    mean_err = float(np.mean(res_fin))
    valid = (best_count >= 2) and (mean_err <= 0.15)
    return R_fin, t_fin, best_count, mean_err, valid


def build_sequence_gt(kitti_root: Path, seq: str, n_frames: int) -> Dict:
    p2 = load_kitti_p2(kitti_root / "calib" / f"{seq}.txt")
    labels, _ = load_label02(kitti_root / "label_02" / f"{seq}.txt")

    step_stats: Dict[str, Dict] = {}
    R_step: Dict[int, np.ndarray] = {}
    t_step: Dict[int, np.ndarray] = {}
    valid_step: Dict[int, bool] = {}

    for f in range(n_frames - 1):
        R_ab, t_ab, n_inl, err, ok = solve_rigid_step_ransac(labels.get(f, {}), labels.get(f + 1, {}))
        R_step[f] = R_ab
        t_step[f] = t_ab
        valid_step[f] = ok
        if ok:
            ego_pos = -R_ab.T @ t_ab
            dtheta = -math.atan2(R_ab[0, 1], R_ab[0, 0])
            dist = float(np.linalg.norm(ego_pos))
            step_stats[str(f + 1)] = {
                "valid": True,
                "dX": round(float(ego_pos[0]), 4),
                "dZ": round(float(ego_pos[1]), 4),
                "v_true_mps": round(dist / 0.1, 3),
                "omega_true_rad_s": round(dtheta / 0.1, 4),
                "n_inliers": n_inl,
                "fit_err_m": round(err, 4),
            }
        else:
            step_stats[str(f + 1)] = {"valid": False, "n_inliers": n_inl, "fit_err_m": round(err, 4)}

    # For each frame f0, chain contiguous valid future steps to get exact future ego path in frame f0 coords
    frames_gt: Dict[str, Dict] = {}
    h_cam = 1.65
    for f0 in range(n_frames - 5):
        R_rel = np.eye(2)
        t_rel = np.zeros(2)
        pts_bev: List[List[float]] = []
        for f_k in range(f0, min(n_frames - 1, f0 + 45)):
            if not valid_step.get(f_k, False):
                break
            # p_{k+1} = R_k @ p_k + t_k  =>  chain world-to-frame from f0
            R_rel = R_step[f_k] @ R_rel
            t_rel = R_step[f_k] @ t_rel + t_step[f_k]
            # Position of camera at frame (f_k + 1) expressed in frame f0 coordinates:
            # 0 = R_rel @ p_f0 + t_rel  =>  p_f0 = -R_rel^T @ t_rel
            pos_f0 = -R_rel.T @ t_rel
            xb, zb = float(pos_f0[0]), float(pos_f0[1])
            if zb > 0.3 and zb <= 26.0:
                pts_bev.append([round(xb, 4), round(zb, 4)])
        if len(pts_bev) >= 5 and pts_bev[-1][1] >= 8.0:
            # Interpolate exact u_bot at y = 375 px (Z_bot = f_v * h_cam / (375 - c_v))
            z_bot = p2["f_v"] * h_cam / (375.0 - p2["c_v"])
            arr = np.asarray(pts_bev, dtype=np.float64)
            u_bot: Optional[float] = None
            if arr[0, 1] <= z_bot <= arr[-1, 1]:
                x_bot = float(np.interp(z_bot, arr[:, 1], arr[:, 0]))
                u_bot = round(p2["c_u"] + p2["f_u"] * ((x_bot + p2["tx_ego"]) / z_bot), 1)
            frames_gt[f"{seq}_{f0:06d}"] = {
                "pts_bev": pts_bev,
                "z_max_m": round(float(arr[-1, 1]), 2),
                "u_bot_at_y375": u_bot,
            }

    valid_errs = [v["fit_err_m"] for v in step_stats.values() if v.get("valid")]
    n_valid_steps = len(valid_errs)
    mean_cm = (float(np.mean(valid_errs)) * 100.0) if valid_errs else 999.0
    print(
        f"[Seq {seq}] frames={n_frames} | valid_Kabsch_steps={n_valid_steps}/{n_frames - 1} "
        f"| mean_err={mean_cm:.2f} cm | GT_trajectory_frames(Z>=8m)={len(frames_gt)}"
    )
    return {
        "p2": p2,
        "n_frames": n_frames,
        "valid_steps": n_valid_steps,
        "mean_kabsch_err_cm": round(mean_cm, 2),
        "step_stats": step_stats,
        "frames": frames_gt,
    }


def main() -> None:
    kitti_root = Path(r"e:\KLTN_ADAS_ARTIFACT\KITTI_Tracking_Local\training")
    out_dir = Path(r"e:\KLTN_ADAS_ARTIFACT\MultiSeq_LiDAR_GT")
    out_dir.mkdir(parents=True, exist_ok=True)

    seq_counts = {"0000": 154, "0001": 447, "0002": 233}
    all_gt = {}
    for seq, n_f in seq_counts.items():
        all_gt[seq] = build_sequence_gt(kitti_root, seq, n_f)

    out_path = out_dir / "multiseq_lidar_gt.json"
    out_path.write_text(json.dumps(all_gt), encoding="utf-8")
    print(f"Saved multi-sequence LiDAR GT to {out_path}")


if __name__ == "__main__":
    main()
