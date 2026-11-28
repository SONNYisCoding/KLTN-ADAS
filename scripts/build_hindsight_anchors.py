#!/usr/bin/env python3
"""
Step 1: Hindsight Ground-Truth Future Trajectory Anchors & Physical Invariant Verification
==========================================================================================
Pure physics & data-driven verification on real KITTI Seq 0001 (f0175..f0285):
  1. Reads official P2 projection matrix directly from calib/0001.txt (zero c_v_eff / Z_anchor hacks).
  2. Checks 2 physical invariants:
     - Total integrated turn angle: sum(omega * dt) over f0186..f0245 vs real ~90 deg left turn.
     - Integrated travel distance: sum(v_ego * dt) vs depth closure of static parked cars (ID:123, ID:167).
  3. Integrates hindsight future SE(2) trajectory {(X_gt(k), Z_gt(k))} from actual future (v, omega).
  4. Fits real per-frame 3D road plane Y_road(Z) from depth_maps_834_fp16.npz and projects the
     hindsight anchors onto the image using exact P2 (marking 3D depth-occluded points explicitly).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Dict, List, Tuple

import cv2
import numpy as np

from clothoid_depth_vo import CameraIntrinsics, ClothoidDepthVOEngine, ClothoidVOConfig


def load_kitti_p2(calib_path: Path) -> Dict[str, float]:
    for line in calib_path.read_text(encoding="utf-8").splitlines():
        if line.startswith("P2:"):
            vals = np.fromstring(line.split(":", 1)[1], sep=" ").reshape(3, 4)
            fu = float(vals[0, 0])
            fv = float(vals[1, 1])
            cu = float(vals[0, 2])
            cv_y = float(vals[1, 2])
            tx = float(vals[0, 3]) / fu  # +0.0622 m (P0/Velodyne centerline in P2 frame)
            return {"f_u": fu, "f_v": fv, "c_u": cu, "c_v": cv_y, "tx_ego": tx}
    raise RuntimeError(f"P2 not found in {calib_path}")


def fit_road_plane_from_depth(
    depth_raw: np.ndarray,
    p2: Dict[str, float],
    img_w: int = 1242,
    img_h: int = 375,
    lidar_alpha: float = 0.997823,
    lidar_beta: float = 0.059170,
) -> Tuple[float, float, float]:
    """Fit real 3D road plane Y_road(Z) = y_med + slope_yz * (Z - z_med) from near-hood depth patch."""
    dh, dw = depth_raw.shape[:2]
    sx, sy = dw / float(img_w), dh / float(img_h)
    fu, fv, cu, cv_y = p2["f_u"], p2["f_v"], p2["c_u"], p2["c_v"]

    # Near-hood center road strip: bottom 22% of image, center 24% horizontally
    r0 = int(dh * 0.78)
    c0 = int((cu - 150.0) * sx)
    c1 = int((cu + 150.0) * sx)
    c0, c1 = max(0, c0), min(dw, c1)

    z_patch = depth_raw[r0:dh, c0:c1].astype(np.float32) * lidar_alpha + lidar_beta
    vv = (np.arange(r0, dh, dtype=np.float32) + 0.5) / sy
    y_patch = ((vv[:, None] - cv_y) / fv) * z_patch

    valid = np.isfinite(z_patch) & (z_patch >= 3.5) & (z_patch <= 18.0) & (y_patch >= 1.20) & (y_patch <= 2.10)
    if int(np.count_nonzero(valid)) < 20:
        return 1.65, 8.0, 0.0

    zv = z_patch[valid]
    yv = y_patch[valid]
    z_med = float(np.median(zv))
    y_med = float(np.median(yv))
    dz = zv - z_med
    denom = float(np.dot(dz, dz))
    slope_yz = float(np.clip(np.dot(dz, yv - y_med) / denom, -0.06, 0.06)) if denom > 1.0 else 0.0
    return y_med, z_med, slope_yz


def main() -> None:
    kitti_root = Path(r"e:\KLTN_ADAS_ARTIFACT\KITTI_Tracking_Local\training")
    depth_npz = Path(r"e:\KLTN_ADAS_ARTIFACT\Pipeline_test_15\depth_maps_834_fp16.npz")
    baseline_jsonl = Path(r"e:\KLTN_ADAS_ARTIFACT\Pipeline_test_18\pipeline_replay_frames.jsonl")
    out_dir = Path(r"e:\KLTN_ADAS_ARTIFACT\Hindsight_GT_Seq0001")
    vis_dir = out_dir / "vis"
    vis_dir.mkdir(parents=True, exist_ok=True)

    p2 = load_kitti_p2(kitti_root / "calib" / "0001.txt")
    print(f"[CALIB P2] fu={p2['f_u']:.4f} fv={p2['f_v']:.4f} cu={p2['c_u']:.4f} cv={p2['c_v']:.4f} tx_ego={p2['tx_ego']:+.4f}m")

    all_refs = [json.loads(l) for l in baseline_jsonl.read_text(encoding="utf-8").splitlines() if l.strip()]
    dmaps = np.load(str(depth_npz))["depth_maps"]

    seq01: List[Tuple[int, Dict]] = [
        (i, r) for i, r in enumerate(all_refs) if r["sequence"] == "0001" and 175 <= int(r["frame_idx"]) <= 285
    ]

    cam = CameraIntrinsics(
        f_u_px=p2["f_u"], f_v_px=p2["f_v"], c_u_px=p2["c_u"],
        c_v_px=p2["c_v"], c_v_effective_px=p2["c_v"], x_cam_to_ego_m=p2["tx_ego"],
    )
    eng = ClothoidDepthVOEngine(cam=cam, cfg=ClothoidVOConfig())

    # 1. Run pure Tier1+Tier2 across f0175..f0285
    kin_seq: List[Dict] = []
    prev_ts = None
    for gidx, r in seq01:
        fidx = int(r["frame_idx"])
        ts = float(r["timestamp_s"])
        dt = 0.1 if prev_ts is None else max(0.02, min(0.5, ts - prev_ts))
        prev_ts = ts
        img = cv2.imread(str(kitti_root / "image_02" / "0001" / f"{fidx:06d}.png"))
        dmap = dmaps[gidx]
        out = eng.update(img, dmap, r.get("objects_3d", []), dt=dt)
        kin = out.kinematics
        kin_seq.append({
            "gidx": gidx,
            "frame_idx": fidx,
            "dt": dt,
            "omega": kin.omega_rad_s,
            "omega_meas": kin.omega_meas_rad_s,
            "v_ego": kin.v_ego_mps,
            "v_meas": kin.v_meas_mps,
            "base_omega": float(r["road_context"]["omega_rad_s"]),
            "base_v_ego": float(r["road_context"]["v_ego_mps"]),
            "objects_3d": r.get("objects_3d", []),
        })

    # 2. Check Physical Invariant 1: Total integrated turn angle f0186..f0245
    ang_kf = sum(x["omega"] * x["dt"] for x in kin_seq if 186 <= x["frame_idx"] <= 245)
    ang_raw = sum(x["omega_meas"] * x["dt"] for x in kin_seq if 186 <= x["frame_idx"] <= 245)
    ang_base = sum(x["base_omega"] * x["dt"] for x in kin_seq if 186 <= x["frame_idx"] <= 245)
    print(f"[INVARIANT 1 — Turn Angle f0186..f0245]")
    print(f"  Kalman omega integral : {ang_kf:+.3f} rad ({math.degrees(ang_kf):+.1f} deg)")
    print(f"  Raw VO omega integral : {ang_raw:+.3f} rad ({math.degrees(ang_raw):+.1f} deg)")
    print(f"  Baseline Test18 om    : {ang_base:+.3f} rad ({math.degrees(ang_base):+.1f} deg)")

    # 3. Check Physical Invariant 2: Travel distance vs static parked car depth closure
    def get_obj_z(fidx: int, tid: int):
        for x in kin_seq:
            if x["frame_idx"] == fidx:
                for o in x["objects_3d"]:
                    if int(o.get("track_id", -1)) == tid:
                        return float(o["distance_m"])
        return None

    for tid, f_a, f_b in [(123, 232, 240), (167, 240, 255)]:
        za, zb = get_obj_z(f_a, tid), get_obj_z(f_b, tid)
        dist_kf = sum(x["v_ego"] * x["dt"] for x in kin_seq if f_a < x["frame_idx"] <= f_b)
        dist_base = sum(x["base_v_ego"] * x["dt"] for x in kin_seq if f_a < x["frame_idx"] <= f_b)
        dz_obs = (za - zb) if (za is not None and zb is not None) else None
        print(f"[INVARIANT 2 — Static Car ID:{tid} f{f_a:04d}..f{f_b:04d}]")
        print(f"  Depth closure dZ_obs={dz_obs:.2f}m ({za}->{zb}m) | Integral v_ego={dist_kf:.2f}m | Base v_ego={dist_base:.2f}m")

    # 4. Build Hindsight Ground-Truth Future Anchors for f0186..f0262 & project using EXACT P2 + real Y_road(Z)
    by_f = {x["frame_idx"]: i for i, x in enumerate(kin_seq)}
    vis_targets = {215, 224, 232, 236, 245}
    anchors_out: Dict[str, Dict] = {}

    for f0 in range(186, 263):
        i0 = by_f[f0]
        x_cur, z_cur, th_cur = 0.0, 0.0, 0.0
        pts_bev: List[List[float]] = []
        for step in range(1, 36):
            if i0 + step >= len(kin_seq):
                break
            nxt = kin_seq[i0 + step]
            dt_s = nxt["dt"]
            om_s = nxt["omega"]
            v_s = nxt["v_ego"]
            th_mid = th_cur + 0.5 * om_s * dt_s
            x_cur += v_s * math.sin(th_mid) * dt_s
            z_cur += v_s * math.cos(th_mid) * dt_s
            th_cur += om_s * dt_s
            pts_bev.append([round(x_cur, 3), round(z_cur, 3), round(th_cur, 4)])

        dmap = dmaps[kin_seq[i0]["gidx"]]
        y_med, z_med, slope_yz = fit_road_plane_from_depth(dmap, p2)
        dh, dw = dmap.shape[:2]
        sx, sy = dw / 1242.0, dh / 375.0

        # Project using EXACT P2 (c_v = 172.854) onto fitted 3D road plane Y_road(Z)
        proj_pts = []
        for xb, zb, thb in pts_bev:
            if zb < 2.0:
                continue
            y_road = y_med + slope_yz * (zb - z_med)
            u = p2["c_u"] + p2["f_u"] * ((xb + p2["tx_ego"]) / zb)
            v = p2["c_v"] + p2["f_v"] * (y_road / zb)
            if 0 <= u < 1242 and 0 <= v < 375:
                ui = min(dw - 1, max(0, int(u * sx)))
                vi = min(dh - 1, max(0, int(v * sy)))
                z_dep = float(dmap[vi, ui]) * 0.997823 + 0.059170
                occluded = (zb > z_dep + 1.2)
                proj_pts.append({
                    "u": int(round(u)), "v": int(round(v)),
                    "x_bev": xb, "z_bev": zb, "y_road": round(y_road, 3),
                    "z_depth": round(z_dep, 2), "occluded": bool(occluded),
                })

        anchors_out[f"0001_{f0:06d}"] = {
            "frame_idx": f0,
            "road_plane": {"y_med": round(y_med, 3), "z_med": round(z_med, 2), "slope_yz": round(slope_yz, 5)},
            "n_bev": len(pts_bev),
            "n_visible_px": sum(1 for p in proj_pts if not p["occluded"]),
            "n_occluded_px": sum(1 for p in proj_pts if p["occluded"]),
            "pts_bev": pts_bev,
            "pts_px": proj_pts,
        }

        if f0 in vis_targets:
            img = cv2.imread(str(kitti_root / "image_02" / "0001" / f"{f0:06d}.png"))
            # Draw bboxes lightly
            for o in kin_seq[i0]["objects_3d"]:
                bx = o.get("bbox")
                if bx and len(bx) == 4:
                    cv2.rectangle(img, (int(bx[0]), int(bx[1])), (int(bx[2]), int(bx[3])), (170, 170, 170), 1)
                    cv2.putText(img, f"ID:{o.get('track_id')} {o.get('distance_m')}m", (int(bx[0]), max(15, int(bx[1]) - 4)),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.42, (220, 220, 220), 1, cv2.LINE_AA)
            # Draw visible vs occluded hindsight ground-truth anchors (center + +-1.10m ego wheels)
            vis_c = [(p["u"], p["v"]) for p in proj_pts if not p["occluded"]]
            occ_c = [(p["u"], p["v"]) for p in proj_pts if p["occluded"]]
            if len(vis_c) >= 2:
                cv2.polylines(img, [np.array(vis_c, dtype=np.int32)], False, (0, 255, 0), 3, cv2.LINE_AA)
            for p in proj_pts:
                col = (0, 255, 0) if not p["occluded"] else (120, 120, 255)
                cv2.circle(img, (p["u"], p["v"]), 4, col, -1)
            # Also draw +/- 1.10m wheel tracks for visible anchors
            l_pts, r_pts = [], []
            for p in proj_pts:
                if p["occluded"]:
                    break
                zb = p["z_bev"]
                yr = p["y_road"]
                ul = int(round(p2["c_u"] + p2["f_u"] * ((p["x_bev"] - 1.10 + p2["tx_ego"]) / zb)))
                ur = int(round(p2["c_u"] + p2["f_u"] * ((p["x_bev"] + 1.10 + p2["tx_ego"]) / zb)))
                l_pts.append((ul, p["v"]))
                r_pts.append((ur, p["v"]))
            if len(l_pts) >= 2:
                cv2.polylines(img, [np.array(l_pts, dtype=np.int32)], False, (0, 220, 255), 2, cv2.LINE_AA)
                cv2.polylines(img, [np.array(r_pts, dtype=np.int32)], False, (0, 220, 255), 2, cv2.LINE_AA)

            cv2.rectangle(img, (0, 0), (1242, 34), (20, 20, 20), -1)
            hdr = (
                f"HINDSIGHT GT ANCHORS | Seq:0001 f{f0:04d} | EXACT P2 (cv=172.85) | "
                f"RoadPlane: y0={y_med:.2f}m slope={slope_yz:+.4f} | "
                f"Vis={len(vis_c)} Occ={len(occ_c)} (Green=OnRoad, Pink=DepthOccluded)"
            )
            cv2.putText(img, hdr, (10, 23), cv2.FONT_HERSHEY_SIMPLEX, 0.50, (240, 240, 240), 1, cv2.LINE_AA)
            cv2.imwrite(str(vis_dir / f"gt_0001_f{f0:04d}.jpg"), img)

    (out_dir / "hindsight_anchors_0001.json").write_text(json.dumps(anchors_out, indent=2), encoding="utf-8")
    print(f"Saved hindsight anchors and 5 verification images to {out_dir}")


if __name__ == "__main__":
    main()
