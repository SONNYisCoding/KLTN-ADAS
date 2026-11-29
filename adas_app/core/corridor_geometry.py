"""
`adas_app/core/corridor_geometry.py` — Unified 3D Road Geometry, Virtual_Lane_2 & 5-Guardrail Clothoid Corridor
===============================================================================================================
Self-contained pure-NumPy/OpenCV transcription of the verified production mathematical core from:
`/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` (Cell 3 & Cell 4, `v5.4`).

Zero PyTorch / Ultralytics / Markdown-exec dependency. Parameterized cleanly via `adas_cfg`
(produced by `yaml_to_adas_config_bridge`) so live hot-reload snapshots run lock-free.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple

import cv2
import numpy as np


@dataclass
class LanePoint2D:
    x: float
    y: float

    def to_dict(self) -> Dict[str, float]:
        return {"x": round(self.x, 5), "y": round(self.y, 5)}


ALL_ROW_ANCHORS_Y = np.linspace(0.42, 1.0, 72)
GROUND_ROW_ANCHORS_Y = ALL_ROW_ANCHORS_Y[19:]
Y_EVAL_NORM = 0.90


def get_interp_x(pts_list: Optional[Sequence[Sequence[float]]], target_y: float = Y_EVAL_NORM) -> float:
    """Linearly interpolate normalized `x` at `target_y` from horizon->hood sorted points."""
    if not pts_list:
        return 0.50
    pts_sorted = sorted(pts_list, key=lambda p: p[1])
    if target_y <= pts_sorted[0][1]:
        return float(pts_sorted[0][0])
    if target_y >= pts_sorted[-1][1]:
        return float(pts_sorted[-1][0])
    for k in range(len(pts_sorted) - 1):
        if pts_sorted[k][1] <= target_y <= pts_sorted[k + 1][1]:
            dy = pts_sorted[k + 1][1] - pts_sorted[k][1]
            if dy > 0:
                t = (target_y - pts_sorted[k][1]) / dy
                return float(pts_sorted[k][0] + t * (pts_sorted[k + 1][0] - pts_sorted[k][0]))
    return float(pts_sorted[-1][0])


def decode_ufld_predictions_dict(
    preds: Any,
    W_orig: int = 1242,
    H_orig: int = 375,
    exist_thresh: float = 0.5,
    local_width: int = 4,
    y_cutoff: float = 215.0,
) -> Dict[int, List[List[float]]]:
    """Decode `91,224` UFLDv2 Hybrid-Anchor logits into `{0, 1, 2, 3}` horizon->hood polylines.
    Accepts either a `np.ndarray` or a `torch.Tensor` with zero PyTorch dependency."""
    if preds is None:
        return {}
    if hasattr(preds, "detach"):
        flat = preds.detach().float().cpu().numpy().reshape(-1)
    else:
        flat = np.asarray(preds, dtype=np.float32).reshape(-1)

    if flat.size != 91224:
        raise ValueError(f"[UFLDv2 FAIL-FAST] Expected 91,224 logits, got {flat.size}!")

    loc_row_np = flat[:57600].reshape(200, 72, 4)
    loc_col_np = flat[57600:90000].reshape(100, 81, 4)
    exist_row_np = flat[90000:90576].reshape(2, 72, 4)
    exist_col_np = flat[90576:91224].reshape(2, 81, 4)

    er_max = np.max(exist_row_np, axis=0, keepdims=True)
    er_exp = np.exp(exist_row_np - er_max)
    prob_exist_row = er_exp[1] / np.sum(er_exp, axis=0)

    ec_max = np.max(exist_col_np, axis=0, keepdims=True)
    ec_exp = np.exp(exist_col_np - ec_max)
    prob_exist_col = ec_exp[1] / np.sum(ec_exp, axis=0)

    c_anchors = np.linspace(0.0, 1.0, 81)
    decoded: Dict[int, List[List[float]]] = {}

    for lane_idx in range(4):
        pts: List[List[float]] = []
        if lane_idx in (0, 3):
            valid_cols = np.nonzero(prob_exist_col[:, lane_idx] > exist_thresh)[0]
            for k in valid_cols:
                col_pred = loc_col_np[:, k, lane_idx]
                idx_max = int(np.argmax(col_pred))
                lo, hi = max(0, idx_max - local_width), min(100, idx_max + local_width + 1)
                sub = col_pred[lo:hi]
                sub_exp = np.exp(sub - np.max(sub))
                sub_soft = sub_exp / np.sum(sub_exp)
                pos = float(np.dot(sub_soft, np.arange(lo, hi, dtype=np.float32)))
                y_px = (pos / 99.0) * float(H_orig)
                if y_px >= y_cutoff:
                    pts.append([float(c_anchors[k]) * float(W_orig), y_px])
        if len(pts) < 16:
            pts = []
            valid_rows = np.nonzero(prob_exist_row[:, lane_idx] > exist_thresh)[0]
            for k in valid_rows:
                y_px = float(ALL_ROW_ANCHORS_Y[k]) * float(H_orig)
                if y_px < y_cutoff:
                    continue
                row_pred = loc_row_np[:, k, lane_idx]
                idx_max = int(np.argmax(row_pred))
                lo, hi = max(0, idx_max - local_width), min(200, idx_max + local_width + 1)
                sub = row_pred[lo:hi]
                sub_exp = np.exp(sub - np.max(sub))
                sub_soft = sub_exp / np.sum(sub_exp)
                pos = float(np.dot(sub_soft, np.arange(lo, hi, dtype=np.float32)))
                pts.append([(pos / 199.0) * float(W_orig), y_px])
        if len(pts) >= 4:
            pts.sort(key=lambda p: p[1], reverse=False)
            decoded[lane_idx] = pts
    return decoded


def clean_and_filter_physical_lane(
    pts_raw: Optional[Sequence[Sequence[float]]],
    img_w: int = 1242,
    img_h: int = 375,
    max_slope_ratio: float = 0.50,
    prev_pts: Optional[Sequence[Sequence[float]]] = None,
    alpha_temporal: float = 0.45,
) -> Tuple[Optional[List[List[float]]], float]:
    """Clean perspective outliers, apply temporal EMA (`alpha=0.45`) and 5-tap endpoint-preserving 1D smoothing."""
    if not pts_raw or len(pts_raw) < 4:
        return None, 999.0
    pts_arr = np.array(pts_raw, dtype=np.float32)
    pts_arr = pts_arr[np.argsort(pts_arr[:, 1])]
    if (pts_arr[-1, 1] - pts_arr[0, 1]) < 0.05:
        return None, 999.0

    cleaned = [list(pts_arr[0])]
    num_violations = 0
    dx_list: List[float] = []

    for i in range(len(pts_arr) - 1):
        x_prev, y_prev = cleaned[-1]
        x_next, y_next = float(pts_arr[i + 1, 0]), float(pts_arr[i + 1, 1])
        dy_px = max(1.0, (y_next - y_prev) * float(img_h))
        dx_px = (x_next - x_prev) * float(img_w)
        lim_px = dy_px * max_slope_ratio + 3.0
        if abs(dx_px) > lim_px:
            num_violations += 1
            sign = 1.0 if dx_px > 0 else -1.0
            x_clamped = x_prev + (sign * lim_px) / float(img_w)
            cleaned.append([min(1.0, max(0.0, x_clamped)), y_next])
            dx_list.append(sign * lim_px)
        else:
            cleaned.append([min(1.0, max(0.0, x_next)), y_next])
            dx_list.append(dx_px)

    var_dx = float(np.var(dx_list)) if dx_list else 0.0
    quality_score = float(num_violations * 5.0 + var_dx)

    if prev_pts and len(prev_pts) >= 4:
        prev_arr = np.asarray(prev_pts, dtype=np.float32)
        c_arr = np.asarray(cleaned, dtype=np.float32)
        ys_c = c_arr[:, 1]
        xs_c = c_arr[:, 0]
        in_rng = (ys_c >= prev_arr[0, 1]) & (ys_c <= prev_arr[-1, 1])
        if np.any(in_rng):
            prev_x_vec = np.interp(ys_c[in_rng], prev_arr[:, 1], prev_arr[:, 0])
            close_m = np.abs(xs_c[in_rng] - prev_x_vec) < 0.06
            blended = np.where(close_m, alpha_temporal * xs_c[in_rng] + (1.0 - alpha_temporal) * prev_x_vec, xs_c[in_rng])
            xs_c[in_rng] = np.clip(blended, 0.0, 1.0)
        cleaned = np.column_stack([np.clip(xs_c, 0.0, 1.0), ys_c]).tolist()

    if len(cleaned) >= 5:
        xs = np.array([p[0] for p in cleaned], dtype=np.float32)
        kernel = np.array([0.15, 0.20, 0.30, 0.20, 0.15], dtype=np.float32)
        xs_pad = np.pad(xs, 2, mode="edge")
        xs_sm = np.convolve(xs_pad, kernel, mode="valid")
        xs_sm[0], xs_sm[-1] = xs[0], xs[-1]
        xs_sm_l = np.clip(xs_sm, 0.0, 1.0).tolist()
        cleaned = [[xs_sm_l[i], cleaned[i][1]] for i in range(len(cleaned))]

    return cleaned, quality_score


def select_best_ego_lanes_from_dict(
    decoded_dict: Dict[int, List[List[float]]],
    adas_cfg: Dict[str, Any],
    img_w: int = 1242,
    img_h: int = 375,
) -> Tuple[Optional[List[List[float]]], Optional[List[List[float]]]]:
    """Select optimal left/right ego lanes from `{0, 1, 2, 3}` (priority `1, 2`; fallback `0, 3`)."""
    cu = float(adas_cfg["camera"]["c_u_px"])
    inv_w, inv_h = 1.0 / float(img_w), 1.0 / float(img_h)
    left_pts, right_pts = None, None
    min_span = 0.08
    tol_px = max(45.0, 0.036 * float(img_w))

    if 1 in decoded_dict and len(decoded_dict[1]) >= 4:
        raw_l = [[min(1.0, max(0.0, p[0] * inv_w)), min(1.0, max(0.0, p[1] * inv_h))] for p in decoded_dict[1]]
        if (raw_l[-1][1] - raw_l[0][1]) >= min_span and (raw_l[-1][0] * img_w) <= (cu + tol_px):
            left_pts = raw_l

    if 2 in decoded_dict and len(decoded_dict[2]) >= 4:
        raw_r = [[min(1.0, max(0.0, p[0] * inv_w)), min(1.0, max(0.0, p[1] * inv_h))] for p in decoded_dict[2]]
        if (raw_r[-1][1] - raw_r[0][1]) >= min_span and (raw_r[-1][0] * img_w) >= (cu - tol_px):
            right_pts = raw_r

    if left_pts is None and 0 in decoded_dict and len(decoded_dict[0]) >= 4:
        raw_0 = [[min(1.0, max(0.0, p[0] * inv_w)), min(1.0, max(0.0, p[1] * inv_h))] for p in decoded_dict[0]]
        if (raw_0[-1][0] * img_w) >= (cu * 0.35) and (raw_0[-1][1] - raw_0[0][1]) >= min_span:
            left_pts = raw_0

    if right_pts is None and 3 in decoded_dict and len(decoded_dict[3]) >= 4:
        raw_3 = [[min(1.0, max(0.0, p[0] * inv_w)), min(1.0, max(0.0, p[1] * inv_h))] for p in decoded_dict[3]]
        if (raw_3[-1][0] * img_w) <= (img_w - cu * 0.15) and (raw_3[-1][1] - raw_3[0][1]) >= min_span:
            right_pts = raw_3

    return left_pts, right_pts


class AdaptiveLaneWidthEstimator:
    """3-subcase physical lane width estimator (`[2.20m, 3.75m]` EMA)."""

    def __init__(self, default_w_m: float = 3.50, w_min_m: float = 2.20, w_max_m: float = 3.75) -> None:
        self.default_w_m = float(default_w_m)
        self.w_min_m = float(w_min_m)
        self.w_max_m = float(w_max_m)
        self.reset()

    def reset(self) -> None:
        self.active_width_m = self.default_w_m
        self.last_valid_lane1: Optional[List[List[float]]] = None
        self.last_valid_lane2: Optional[List[List[float]]] = None

    def update(
        self,
        lane1_pts: Optional[List[List[float]]],
        lane2_pts: Optional[List[List[float]]],
        adas_cfg: Dict[str, Any],
        img_w: int = 1242,
        img_h: int = 375,
    ) -> Tuple[Optional[List[List[float]]], Optional[List[List[float]]], float]:
        cam = adas_cfg["camera"]
        cu_norm = float(cam["c_u_px"]) / float(img_w)
        cv_eff = float(cam["c_v_effective_px"])
        h_cam = float(cam["h_cam_m"])
        dy_hood = max(5.0, float(img_h) - cv_eff)
        ratio_px_to_m = float(cam["f_v_px"]) / max(1.0, float(cam["f_u_px"]))

        has_l1 = lane1_pts is not None and len(lane1_pts) >= 4
        has_l2 = lane2_pts is not None and len(lane2_pts) >= 4

        if not has_l1 and not has_l2:
            return None, None, self.active_width_m

        if has_l1 and not has_l2:
            x_l1 = get_interp_x(lane1_pts, 1.0)
            d1_m = (cu_norm - x_l1) * float(img_w) * (h_cam / dy_hood) * ratio_px_to_m
            if x_l1 > (cu_norm + 0.05) or d1_m < 0.20 or d1_m > 4.50:
                return None, None, self.active_width_m
            self.last_valid_lane1 = lane1_pts
            return lane1_pts, None, self.active_width_m

        if not has_l1 and has_l2:
            x_l2 = get_interp_x(lane2_pts, 1.0)
            d2_m = (x_l2 - cu_norm) * float(img_w) * (h_cam / dy_hood) * ratio_px_to_m
            if x_l2 < (cu_norm - 0.05) or d2_m < 0.20 or d2_m > 4.50:
                return None, None, self.active_width_m
            self.last_valid_lane2 = lane2_pts
            return None, lane2_pts, self.active_width_m

        x_l1 = get_interp_x(lane1_pts, 1.0)
        x_l2 = get_interp_x(lane2_pts, 1.0)
        d1_m = (cu_norm - x_l1) * float(img_w) * (h_cam / dy_hood) * ratio_px_to_m
        d2_m = (x_l2 - cu_norm) * float(img_w) * (h_cam / dy_hood) * ratio_px_to_m

        if x_l1 >= x_l2:
            if x_l1 <= cu_norm:
                return lane1_pts, None, self.active_width_m
            if x_l2 >= cu_norm:
                return None, lane2_pts, self.active_width_m
            return None, None, self.active_width_m

        sample_widths = []
        for i_h in range(1, min(5, len(GROUND_ROW_ANCHORS_Y)) + 1):
            yt = float(GROUND_ROW_ANCHORS_Y[-i_h])
            dy_px = max(5.0, yt * float(img_h) - cv_eff)
            w_px = max(1.0, (get_interp_x(lane2_pts, yt) - get_interp_x(lane1_pts, yt)) * float(img_w))
            sample_widths.append((w_px * h_cam / dy_px) * ratio_px_to_m)
        meas_w_m = float(np.median(sample_widths))

        half_w = self.active_width_m / 2.0
        err1, err2 = abs(d1_m - half_w), abs(d2_m - half_w)

        if self.w_min_m <= meas_w_m <= self.w_max_m:
            self.active_width_m = float(np.clip(0.85 * self.active_width_m + 0.15 * meas_w_m, self.w_min_m, self.w_max_m))
            self.last_valid_lane1, self.last_valid_lane2 = lane1_pts, lane2_pts
            return lane1_pts, lane2_pts, self.active_width_m
        elif meas_w_m > self.w_max_m:
            if (0.80 <= d1_m <= 2.40) and (d2_m > 2.40 or err1 < err2 - 0.40):
                self.last_valid_lane1 = lane1_pts
                return lane1_pts, None, self.active_width_m
            elif (0.80 <= d2_m <= 2.40) and (d1_m > 2.40 or err2 < err1 - 0.40):
                self.last_valid_lane2 = lane2_pts
                return None, lane2_pts, self.active_width_m
            elif d1_m > 2.40 and d2_m > 2.40:
                return None, None, self.active_width_m
            elif err1 <= err2:
                self.last_valid_lane1 = lane1_pts
                return lane1_pts, None, self.active_width_m
            else:
                self.last_valid_lane2 = lane2_pts
                return None, lane2_pts, self.active_width_m
        else:
            if x_l2 <= cu_norm:
                self.last_valid_lane1 = lane1_pts
                return lane1_pts, None, self.active_width_m
            elif x_l1 >= cu_norm:
                self.last_valid_lane2 = lane2_pts
                return None, lane2_pts, self.active_width_m
            elif err1 <= err2:
                self.last_valid_lane1 = lane1_pts
                return lane1_pts, None, self.active_width_m
            else:
                self.last_valid_lane2 = lane2_pts
                return None, lane2_pts, self.active_width_m


def clamp_safety_corridor_with_parked_obstacles(
    lane_l: List[LanePoint2D],
    lane_r: List[LanePoint2D],
    objects_3d: Sequence[Dict[str, Any]],
    adas_cfg: Dict[str, Any],
    img_w: int = 1242,
    img_h: int = 375,
    max_z_m: float = 35.0,
) -> Tuple[List[LanePoint2D], List[LanePoint2D], bool]:
    """Raised-Cosine smooth corridor clamping around roadside parked vehicles (`Z <= 35m`, `|X| <= 3.8m`)."""
    if not objects_3d or not lane_l or not lane_r:
        return lane_l, lane_r, False
    cam = adas_cfg["camera"]
    cv_eff = float(cam["c_v_effective_px"])
    h_cam = float(cam["h_cam_m"])
    safe_margin_m = float(adas_cfg["vehicle"].get("safe_clearance_m", 0.45))
    ratio_m_to_px = float(cam["f_u_px"]) / max(1.0, float(cam["f_v_px"]))

    parked_left, parked_right = [], []
    for obj in objects_3d:
        lbl = str(obj.get("class", "")).lower()
        if lbl not in {"car", "truck", "van", "bus"}:
            continue
        z_m = obj.get("distance_m", None)
        if z_m is not None and float(z_m) > float(max_z_m):
            continue
        lat_x = obj.get("lateral_x_m", None)
        if lat_x is not None and abs(float(lat_x)) > 3.8:
            continue
        bx = obj.get("bbox", [])
        if len(bx) != 4:
            continue
        xmin, ymin, xmax, ymax = bx
        cx_norm = (xmin + xmax) / (2.0 * float(img_w))
        cy_norm = ymax / float(img_h)
        if cy_norm < (cv_eff / float(img_h) + 0.05):
            continue
        if cx_norm < 0.44:
            parked_left.append((xmin / float(img_w), xmax / float(img_w), ymin / float(img_h), cy_norm))
        elif cx_norm > 0.52:
            parked_right.append((xmin / float(img_w), xmax / float(img_w), ymin / float(img_h), cy_norm))

    is_narrow = (len(parked_left) >= 1 and len(parked_right) >= 1) or len(parked_right) >= 2
    n_rows = len(lane_l)
    ys_norm = np.array([p.y for p in lane_l], dtype=np.float32)
    xl_base = np.array([p.x for p in lane_l], dtype=np.float32)
    xr_base = np.array([p.x for p in lane_r], dtype=np.float32)
    margin_norm_vec = (
        ((safe_margin_m / max(0.5, h_cam)) * np.maximum(5.0, ys_norm * float(img_h) - cv_eff) * ratio_m_to_px)
        / float(img_w)
    ).astype(np.float32)

    pad_y = 0.095
    push_l = np.zeros(n_rows, dtype=np.float32)
    push_r = np.zeros(n_rows, dtype=np.float32)
    for _, p_xmax, p_ymin, p_ymax in parked_left:
        dist = np.where(ys_norm < p_ymin, p_ymin - ys_norm, np.where(ys_norm > p_ymax, ys_norm - p_ymax, 0.0))
        w_env = np.where(
            dist <= 0.0, 1.0, np.where(dist < pad_y, 0.5 * (1.0 + np.cos(np.pi * dist / pad_y)), 0.0)
        ).astype(np.float32)
        req_push = np.maximum(0.0, (float(p_xmax) + margin_norm_vec) - xl_base)
        push_l = np.maximum(push_l, w_env * req_push)

    for p_xmin, _, p_ymin, p_ymax in parked_right:
        dist = np.where(ys_norm < p_ymin, p_ymin - ys_norm, np.where(ys_norm > p_ymax, ys_norm - p_ymax, 0.0))
        w_env = np.where(
            dist <= 0.0, 1.0, np.where(dist < pad_y, 0.5 * (1.0 + np.cos(np.pi * dist / pad_y)), 0.0)
        ).astype(np.float32)
        req_push = np.maximum(0.0, xr_base - (float(p_xmin) - margin_norm_vec))
        push_r = np.maximum(push_r, w_env * req_push)

    if n_rows >= 5 and (np.any(push_l > 0.0) or np.any(push_r > 0.0)):
        k5 = np.array([0.10, 0.20, 0.40, 0.20, 0.10], dtype=np.float32)
        if np.any(push_l > 0.0):
            push_l = np.maximum(push_l * 0.85, np.convolve(np.pad(push_l, 2, mode="edge"), k5, mode="valid"))
        if np.any(push_r > 0.0):
            push_r = np.maximum(push_r * 0.85, np.convolve(np.pad(push_r, 2, mode="edge"), k5, mode="valid"))

    xl_out = np.clip(xl_base + push_l, 0.0, 1.0)
    xr_out = np.clip(xr_base - push_r, 0.0, 1.0)
    clamped_l, clamped_r = [], []
    for xl, xr, y in zip(xl_out.tolist(), xr_out.tolist(), ys_norm.tolist()):
        if xr <= xl + 0.04:
            mid = 0.5 * (xl + xr)
            xl, xr = max(0.0, mid - 0.025), min(1.0, mid + 0.025)
        clamped_l.append(LanePoint2D(x=xl, y=y))
        clamped_r.append(LanePoint2D(x=xr, y=y))
    return clamped_l, clamped_r, is_narrow


def _mask_vl2_polyline_vru(vl2_pts: Sequence[Sequence[int]], objects_3d: Optional[Sequence[Dict[str, Any]]]) -> List[List[int]]:
    if not vl2_pts:
        return []
    vru_boxes = []
    for obj in objects_3d or []:
        bx = obj.get("bbox", [])
        if len(bx) != 4:
            continue
        cls_low = str(obj.get("class", obj.get("class_name", ""))).lower()
        if cls_low in {"person", "pedestrian", "rider", "bicycle", "motor", "motorcycle"} and float(obj.get("distance_m", 99.0)) <= 25.5:
            vru_boxes.append((float(bx[0]) - 4.0, float(bx[1]) - 4.0, float(bx[2]) + 4.0, float(bx[3]) + 4.0))
    if not vru_boxes:
        return [list(p) for p in vl2_pts]
    segs, cur_seg = [], []
    for pt in vl2_pts:
        px_v, py_v = float(pt[0]), float(pt[1])
        if any(vx1 <= px_v <= vx2 and vy1 <= py_v <= vy2 for vx1, vy1, vx2, vy2 in vru_boxes):
            if len(cur_seg) >= 4:
                segs.append(cur_seg)
            cur_seg = []
        else:
            cur_seg.append(list(pt))
    if len(cur_seg) >= 4:
        segs.append(cur_seg)
    return max(segs, key=len) if segs else []


def _hold_vl2_with_vru_mask(
    prev_vl2_state: Optional[Dict[str, Any]],
    objects_3d: Optional[Sequence[Dict[str, Any]]],
    increment_miss: bool = True,
) -> Tuple[Optional[Dict[str, Any]], Optional[Dict[str, Any]]]:
    if prev_vl2_state is None or prev_vl2_state.get("last_result") is None:
        return None, None
    if increment_miss and prev_vl2_state.get("miss_count", 99) >= 4:
        return None, None
    st_hold = dict(prev_vl2_state)
    if increment_miss:
        st_hold["miss_count"] = int(st_hold.get("miss_count", 0)) + 1
    res_hold = dict(st_hold["last_result"])
    masked_px = _mask_vl2_polyline_vru(res_hold.get("virtual_lane2_px", []), objects_3d)
    if len(masked_px) < 4:
        return None, None
    res_hold["virtual_lane2_px"] = masked_px
    return res_hold, st_hold


def build_virtual_lane2_from_depth(
    lane2_pts: Optional[Sequence[Sequence[float]]],
    road_geom: Optional[Dict[str, Any]],
    adas_cfg: Dict[str, Any],
    objects_3d: Optional[Sequence[Dict[str, Any]]] = None,
    curvature_info: Optional[Dict[str, Any]] = None,
    prev_vl2_state: Optional[Dict[str, Any]] = None,
    is_intersection_open: bool = False,
    is_stationary: bool = False,
    img_w: int = 1242,
    img_h: int = 375,
    min_clear_pts: int = 35,
    omega_rad_s: float = 0.0,
) -> Tuple[Optional[Dict[str, Any]], Optional[Dict[str, Any]]]:
    """[v4.6] Ground-tangent & maximum-linearity `Virtual_Lane_2` from 3D Depth Map + right-side tire contacts."""
    if is_stationary and prev_vl2_state is not None and prev_vl2_state.get("last_result") is not None:
        return _hold_vl2_with_vru_mask(prev_vl2_state, objects_3d, increment_miss=False)

    if is_intersection_open:
        return None, None
    if lane2_pts is not None and len(lane2_pts) >= int(min_clear_pts):
        return None, None
    if not road_geom or road_geom.get("h_ground_roi") is None or road_geom.get("z_roi") is None:
        return None, prev_vl2_state

    cam = adas_cfg["camera"]
    cu = float(cam["c_u_px"])
    cv_eff = float(cam["c_v_effective_px"])
    f_u = max(1.0, float(cam["f_u_px"]))
    f_v = max(1.0, float(cam["f_v_px"]))
    h_cam = float(cam["h_cam_m"])
    z_hood = (f_v * h_cam) / max(5.0, float(img_h - 1) - cv_eff)

    z_roi = road_geom["z_roi"]
    h_ground_roi = road_geom["h_ground_roi"]
    ny_abs_roi = road_geom.get("ny_abs_roi")
    drivable_static = road_geom.get("drivable_static")
    y_start = int(road_geom.get("y_start", 0))
    sx = max(1e-6, float(road_geom.get("sx", z_roi.shape[1] / float(img_w))))
    sy = max(1e-6, float(road_geom.get("sy", 1.0)))
    curb_thresh = float(road_geom.get("curb_thresh", 0.14))
    h_roi, dw = z_roi.shape[:2]
    if dw < 6 or h_roi < 8:
        return None, prev_vl2_state

    curv = curvature_info or {}
    c1_c = float(curv.get("heading_ema", 0.0) or 0.0)
    k_c = float(curv.get("kappa_ema", 0.0) or 0.0)

    y_min_tire = max(cv_eff + 20.0, float(adas_cfg["image"].get("ground_horizon_cutoff_y_px", 215.0)) + 1.0)
    exclude_mask = np.zeros((h_roi, dw), dtype=bool)
    tire_u_pts: List[float] = []
    tire_y_pts: List[float] = []
    right_veh_count = 0
    for obj in objects_3d or []:
        bx = obj.get("bbox", [])
        if len(bx) != 4:
            continue
        x1, y1, x2, y2 = float(bx[0]), float(bx[1]), float(bx[2]), float(bx[3])
        cls_low = str(obj.get("class", obj.get("class_name", ""))).lower()
        is_vru = cls_low in {"person", "pedestrian", "rider", "bicycle", "motor", "motorcycle"}
        z_m = float(obj.get("distance_m", 99.0))
        lat_x = float(obj.get("lateral_x_m", 0.0))
        v_rel = float(obj.get("relative_speed_mps", 0.0))

        if is_vru:
            mx1, mx2 = max(0, int(x1 * sx) - 3), min(dw, int(x2 * sx) + 3)
            my1, my2 = max(0, int(y1 * sy) - y_start - 3), min(h_roi, int(y2 * sy) - y_start + 3)
            if mx2 > mx1 and my2 > my1:
                exclude_mask[my1:my2, mx1:mx2] = True
            continue

        if abs(lat_x) <= 1.10:
            mx1, mx2 = max(0, int(x1 * sx) - 3), min(dw, int(x2 * sx) + 3)
            my1, my2 = max(0, int(y1 * sy) - y_start - 3), min(h_roi, int(y2 * sy) - y_start + 3)
            if mx2 > mx1 and my2 > my1:
                exclude_mask[my1:my2, mx1:mx2] = True
            continue

        is_veh_obj = bool(obj.get("is_vehicle", False)) or (cls_low in {"car", "truck", "bus", "van"})
        if is_veh_obj and 1.05 <= lat_x <= 4.50 and 4.0 <= z_m <= 38.0 and v_rel > -8.0:
            bw, bh = max(4.0, x2 - x1), max(4.0, y2 - y1)
            body_top_y2 = y2 - max(5.0, 0.16 * bh)
            mx1, mx2 = max(0, int(x1 * sx) - 1), min(dw, int(x2 * sx) + 2)
            my1, my2 = max(0, int(y1 * sy) - y_start), min(h_roi, int(body_top_y2 * sy) - y_start)
            if mx2 > mx1 and my2 > my1:
                exclude_mask[my1:my2, mx1:mx2] = True

            if y2 >= y_min_tire:
                right_veh_count += 1
                cropped_bot_or_right = (y2 >= float(img_h) - 6.0) or (x2 >= float(img_w) - 12.0)
                if cropped_bot_or_right:
                    u_t = float(np.clip(x1 + min(14.0, 0.05 * bw), 0.0, float(img_w - 1)))
                    y_t = float(np.clip(y2 - 2.0, y_min_tire, float(img_h - 1)))
                    tire_u_pts.append(u_t)
                    tire_y_pts.append(y_t)
                else:
                    u_fl = float(np.clip(x1 + 0.04 * bw, 0.0, float(img_w - 1)))
                    y_fl = float(np.clip(y2 - 0.16 * bh, y_min_tire, float(img_h - 1)))
                    u_rl = float(np.clip(x1 + 0.16 * bw, 0.0, float(img_w - 1)))
                    y_rl = float(np.clip(y2 - 2.0, y_min_tire, float(img_h - 1)))
                    tire_u_pts.extend([u_fl, u_rl])
                    tire_y_pts.extend([y_fl, y_rl])

    yy_orig = np.arange(y_start, y_start + h_roi, dtype=np.float32) / sy
    z_pinhole_row = (f_v * h_cam) / np.maximum(5.0, yy_orig - cv_eff)
    dz_row = np.maximum(0.0, z_pinhole_row - z_hood)
    x_c_row = c1_c * dz_row + 0.5 * k_c * (dz_row**2)

    uu_orig = (np.arange(dw, dtype=np.float32) / sx)[None, :]
    x_pinhole_grid = ((uu_orig - cu) * z_pinhole_row[:, None]) / f_u
    dx_rel_pinhole = x_pinhole_grid - x_c_row[:, None]

    h_obs_thr = max(0.22, curb_thresh + 0.08) + 0.008 * np.clip(z_roi, 0.0, 38.0)
    if ny_abs_roi is not None:
        elev_obs = (h_ground_roi > h_obs_thr) | ((ny_abs_roi < 0.68) & (h_ground_roi > 0.16))
    else:
        elev_obs = h_ground_roi > h_obs_thr

    if drivable_static is not None:
        road_left = np.zeros_like(drivable_static)
        road_left[:, 2:] = drivable_static[:, :-2] | drivable_static[:, 1:-1]
    else:
        road_left = np.ones((h_roi, dw), dtype=bool)

    valid_band = (
        (~exclude_mask)
        & (z_pinhole_row[:, None] >= 4.1)
        & (z_pinhole_row[:, None] <= 38.0)
        & (dx_rel_pinhole >= 0.95)
        & (dx_rel_pinhole <= 4.35)
    )
    obs_seam = valid_band & elev_obs & road_left
    ok_col = elev_obs & (~exclude_mask)
    run4 = obs_seam[:, :-3] & ok_col[:, 1:-2] & ok_col[:, 2:-1] & ok_col[:, 3:]
    has_hit = np.any(run4, axis=1)
    hit_rows = np.nonzero(has_hit)[0]

    near_mid_rows = np.nonzero((z_pinhole_row >= 5.5) & (z_pinhole_row <= 20.0))[0]
    if right_veh_count == 0 and near_mid_rows.size >= 8:
        hit_ratio = float(np.count_nonzero(has_hit[near_mid_rows])) / float(near_mid_rows.size)
        if hit_ratio < 0.25:
            return None, None

    u_all_list, y_all_list, w_src_list = [], [], []
    if hit_rows.size > 0:
        first_u = np.argmax(run4[hit_rows], axis=1)
        u_seam = first_u.astype(np.float32) / sx
        y_seam = yy_orig[hit_rows]
        u_all_list.append(u_seam)
        y_all_list.append(y_seam)
        w_src_list.append(np.ones(len(u_seam), dtype=np.float32))

    if tire_u_pts:
        u_t_arr = np.asarray(tire_u_pts, dtype=np.float32)
        y_t_arr = np.asarray(tire_y_pts, dtype=np.float32)
        u_all_list.append(u_t_arr)
        y_all_list.append(y_t_arr)
        w_src_list.append(np.full(len(u_t_arr), 3.5, dtype=np.float32))

    if not u_all_list:
        return _hold_vl2_with_vru_mask(prev_vl2_state, objects_3d, increment_miss=True)

    u_pts = np.concatenate(u_all_list)
    y_pts = np.concatenate(y_all_list)
    w_pts = np.concatenate(w_src_list)

    z_pts = (f_v * h_cam) / np.maximum(5.0, y_pts - cv_eff)
    dz_pts = np.maximum(0.0, z_pts - z_hood)
    x_pts = ((u_pts - cu) * z_pts) / f_u
    x_c_at_pts = c1_c * dz_pts + 0.5 * k_c * (dz_pts**2)
    d_pts = x_pts - x_c_at_pts

    valid_m = (z_pts >= 4.1) & (z_pts <= 38.0) & (d_pts >= 0.68) & (d_pts <= 4.35)
    z_pts, dz_pts, x_pts, d_pts, w_pts = z_pts[valid_m], dz_pts[valid_m], x_pts[valid_m], d_pts[valid_m], w_pts[valid_m]

    min_req_pts = 4 if right_veh_count >= 2 else (6 if right_veh_count == 1 else 10)
    if z_pts.size < min_req_pts:
        return _hold_vl2_with_vru_mask(prev_vl2_state, objects_3d, increment_miss=True)

    z_min_h, z_max_h = float(np.min(z_pts)), float(np.max(z_pts))
    if (z_max_h - z_min_h) < 3.5 and right_veh_count < 2:
        return _hold_vl2_with_vru_mask(prev_vl2_state, objects_3d, increment_miss=True)

    n_bins = max(3, min(18, int(round((z_max_h - z_min_h) / 1.5)) + 1))
    bin_edges = np.linspace(z_min_h, z_max_h + 0.02, n_bins + 1, dtype=np.float32)
    bin_idx = np.clip(np.searchsorted(bin_edges, z_pts, side="right") - 1, 0, n_bins - 1)
    zb_list, xb_list, wb_list = [], [], []
    for b_i in range(n_bins):
        m_b = bin_idx == b_i
        if np.any(m_b):
            zs_sub = z_pts[m_b]
            xs_sub = x_pts[m_b]
            ws_sub = w_pts[m_b]
            tire_m = ws_sub >= 3.0
            if np.any(tire_m):
                zb_list.append(float(np.median(zs_sub[tire_m])))
                xb_list.append(float(np.median(xs_sub[tire_m])))
                wb_list.append(3.5)
            else:
                xs_sorted = np.sort(xs_sub)
                k28 = max(0, int(0.28 * (len(xs_sorted) - 1)))
                zb_list.append(float(np.median(zs_sub)))
                xb_list.append(float(xs_sorted[k28]))
                wb_list.append(1.0)

    if len(zb_list) < 2:
        return None, prev_vl2_state

    zb_arr = np.asarray(zb_list, dtype=np.float32)
    xb_arr = np.asarray(xb_list, dtype=np.float32)
    dz_b = zb_arr - z_hood
    w_base = np.asarray(wb_list, dtype=np.float32) / np.maximum(5.0, zb_arr)
    w_iter = w_base.copy()

    is_turning_curve = (
        (abs(float(omega_rad_s)) >= 0.14) and (abs(k_c) >= 0.008) and (len(zb_arr) >= 5) and ((z_max_h - z_min_h) >= 10.0)
    )
    c0_fit = float(np.median(xb_arr))
    c1_fit = float(np.clip(c1_c, -0.18, 0.18))
    k_fit = 0.0
    try:
        for _ in range(4):
            sw = np.sqrt(w_iter)
            if len(zb_arr) >= 2 and (float(np.max(dz_b) - np.min(dz_b)) >= 1.5):
                A1 = np.column_stack([dz_b * sw, sw])
                c1_p, c0_p = np.linalg.lstsq(A1, xb_arr * sw, rcond=None)[0]
                c1_fit = float(np.clip(c1_p, c1_c - 0.045, c1_c + 0.045))
                c0_fit = float(np.clip(c0_p, 0.75, 4.20))
            else:
                c1_fit = float(np.clip(c1_c, -0.12, 0.12))
                c0_fit = float(np.clip(float(np.median(xb_arr)) - c1_fit * float(np.mean(dz_b)), 0.75, 4.20))

            k_fit = 0.0
            if is_turning_curve:
                A2 = np.column_stack([0.5 * (dz_b**2) * sw, dz_b * sw, sw])
                k_p, c1_q, c0_q = np.linalg.lstsq(A2, xb_arr * sw, rcond=None)[0]
                if (k_p * k_c) > 0.0:
                    k_lim = min(1.0 / 25.0, abs(k_c))
                    k_cand = float(np.clip(k_p, -k_lim, k_lim))
                    pred_lin = c0_fit + c1_fit * dz_b
                    pred_quad = (
                        float(np.clip(c0_q, 0.75, 4.20))
                        + float(np.clip(c1_q, -0.25, 0.25)) * dz_b
                        + 0.5 * k_cand * (dz_b**2)
                    )
                    if float(np.mean((xb_arr - pred_quad) ** 2)) < 0.75 * float(np.mean((xb_arr - pred_lin) ** 2)):
                        c0_fit = float(np.clip(c0_q, 0.75, 4.20))
                        c1_fit = float(np.clip(c1_q, -0.25, 0.25))
                        k_fit = k_cand

            x_pred = c0_fit + c1_fit * dz_b + 0.5 * k_fit * (dz_b**2)
            resid = xb_arr - x_pred
            asym = np.where(
                resid < -0.65,
                0.05,
                np.where(resid < -0.02, 3.8, np.where(resid <= 0.22, 1.8, 0.06 / (1.0 + resid))),
            ).astype(np.float32)
            w_iter = w_base * asym
    except Exception:
        return None, prev_vl2_state

    if lane2_pts is not None and len(lane2_pts) >= 6:
        l2_arr = np.asarray(lane2_pts, dtype=np.float32)
        l2_z = (f_v * h_cam) / np.maximum(5.0, l2_arr[:, 1] * float(img_h) - cv_eff)
        l2_x = ((l2_arr[:, 0] * float(img_w) - cu) * l2_z) / f_u
        m_l2_near = (l2_z >= 4.2) & (l2_z <= 16.0) & (l2_x >= 0.85) & (l2_x <= 3.80)
        if int(np.count_nonzero(m_l2_near)) >= 4:
            x_l2_floor = float(np.percentile(l2_x[m_l2_near], 30))
            if c0_fit < x_l2_floor:
                c0_fit = x_l2_floor

    if prev_vl2_state is not None and prev_vl2_state.get("params") is not None:
        p_c0, p_c1, p_k = prev_vl2_state["params"]
        c0_b = 0.45 * c0_fit + 0.55 * p_c0
        c1_b = 0.40 * c1_fit + 0.60 * p_c1
        c0_s = float(np.clip(p_c0 + np.clip(c0_b - p_c0, -0.22, 0.22), 0.75, 4.20))
        c1_s = float(np.clip(p_c1 + np.clip(c1_b - p_c1, -0.025, 0.025), -0.25, 0.25))
        if not is_turning_curve:
            k_s = 0.0
        else:
            k_b = 0.40 * k_fit + 0.60 * p_k
            k_s = float(np.clip(p_k + np.clip(k_b - p_k, -0.005, 0.005), -1.0 / 25.0, 1.0 / 25.0))
    else:
        c0_s, c1_s, k_s = c0_fit, c1_fit, (k_fit if is_turning_curve else 0.0)

    dy_53 = np.maximum(5.0, GROUND_ROW_ANCHORS_Y * float(img_h) - cv_eff)
    z_53 = (f_v * h_cam) / dy_53
    dz_53 = np.maximum(0.0, z_53 - float(z_53[-1]))
    x_c_53 = c1_c * dz_53 + 0.5 * k_c * (dz_53**2)
    x_raw_53 = (c0_s + c1_s * dz_53 + 0.5 * k_s * (dz_53**2)).astype(np.float32)

    z_draw_max = min(38.0, z_max_h + 1.8)
    valid_right_53 = (z_53 <= z_draw_max) & (x_raw_53 >= x_c_53 + 0.72)
    start_valid_idx = 0
    for idx_rev in range(len(z_53) - 1, -1, -1):
        if valid_right_53[idx_rev]:
            start_valid_idx = idx_rev
        else:
            if start_valid_idx > 0:
                break

    u_float_53 = cu + (f_u * x_raw_53) / np.maximum(1.0, z_53)
    y_float_53 = GROUND_ROW_ANCHORS_Y * float(img_h)

    vl2_px: List[List[int]] = []
    max_x_px = float(img_w - 1)
    for i in range(start_valid_idx, len(z_53)):
        if not valid_right_53[i]:
            continue
        uf, yf = float(u_float_53[i]), float(y_float_53[i])
        if 0.0 <= uf <= max_x_px:
            vl2_px.append([int(round(uf)), int(round(yf))])
        elif uf > max_x_px and len(vl2_px) >= 1 and i > start_valid_idx:
            u_prev, y_prev = float(u_float_53[i - 1]), float(y_float_53[i - 1])
            if u_prev < max_x_px and uf > u_prev:
                t_hit = (max_x_px - u_prev) / (uf - u_prev)
                y_cross = y_prev + t_hit * (yf - y_prev)
                vl2_px.append([int(max_x_px), int(round(np.clip(y_cross, 0.0, float(img_h - 1))))])
            break

    if len(vl2_px) < 5:
        return None, None

    vl2_px = _mask_vl2_polyline_vru(vl2_px, objects_3d)
    if len(vl2_px) < 4:
        return None, None

    support_mask = np.zeros(len(z_53), dtype=bool)
    support_mask[start_valid_idx:] = valid_right_53[start_valid_idx:]
    x_bev_53 = np.where(support_mask, x_raw_53, x_c_53 + 9.9).astype(np.float32)
    near_chk = support_mask & (z_53 >= max(4.2, z_min_h - 0.8)) & (z_53 <= min(12.0, z_max_h + 0.8))
    min_x_near_m = float(np.min(x_bev_53[near_chk])) if int(np.count_nonzero(near_chk)) >= 3 else 9.9

    result = {
        "x_bev_53": x_bev_53,
        "support_mask_53": support_mask,
        "virtual_lane2_px": vl2_px,
        "min_x_near_m": round(min_x_near_m, 3),
        "z_min_hit_m": round(z_min_h, 2),
        "z_max_hit_m": round(z_max_h, 2),
        "params": (round(c0_s, 4), round(c1_s, 5), round(k_s, 6)),
        "z_span_m": round(float(z_draw_max - z_53[-1]), 2),
    }
    new_state = {"params": (c0_s, c1_s, k_s), "miss_count": 0, "last_result": result}
    return result, new_state


def _estimate_bev_lane_offset_and_geometry(
    lane1_pts: Optional[Sequence[Sequence[float]]],
    lane2_pts: Optional[Sequence[Sequence[float]]],
    w_road_m: float,
    adas_cfg: Dict[str, Any],
    img_w: int = 1242,
    img_h: int = 375,
    y_trim_max_norm: float = 0.94,
    min_radius_m: float = 6.0,
    fit_curve: bool = True,
) -> Tuple[Optional[float], float, float]:
    cam = adas_cfg["camera"]
    cu = float(cam["c_u_px"])
    cv_eff = float(cam["c_v_effective_px"])
    f_u = max(1.0, float(cam["f_u_px"]))
    f_v = max(1.0, float(cam["f_v_px"]))
    h_cam = float(cam["h_cam_m"])
    dy_hood = max(5.0, float(img_h) - cv_eff)
    z_hood = (f_v * h_cam) / dy_hood
    max_kappa = 1.0 / max(5.0, float(min_radius_m))

    def _lane_to_bev(pts_norm: Optional[Sequence[Sequence[float]]]) -> Tuple[Optional[np.ndarray], Optional[np.ndarray]]:
        if not pts_norm or len(pts_norm) < 2:
            return None, None
        arr = np.asarray(sorted(pts_norm, key=lambda p: p[1]), dtype=np.float32)
        trimmed = arr[arr[:, 1] <= float(y_trim_max_norm)]
        if len(trimmed) >= 4:
            arr = trimmed
        dy = np.maximum(5.0, arr[:, 1] * float(img_h) - cv_eff)
        z_m = (f_v * h_cam) / dy
        x_m = ((arr[:, 0] * float(img_w) - cu) * z_m) / f_u
        valid = (z_m >= 4.0) & (z_m <= 45.0) & (np.abs(x_m) <= 12.0)
        if int(np.count_nonzero(valid)) < 2:
            return None, None
        return z_m[valid], x_m[valid]

    def _near_hood_x(z_arr: np.ndarray, x_arr: np.ndarray) -> float:
        near_m = z_arr <= 12.0
        if int(np.count_nonzero(near_m)) >= 2:
            return float(np.median(x_arr[near_m]))
        order = np.argsort(z_arr)
        return float(np.median(x_arr[order[: min(5, len(order))]]))

    z1, x1 = _lane_to_bev(lane1_pts)
    z2, x2 = _lane_to_bev(lane2_pts)
    meas_d: Optional[float] = None
    z_pts, x_pts = None, None

    if z1 is not None and z2 is not None:
        x1_near = _near_hood_x(z1, x1)
        x2_near = _near_hood_x(z2, x2)
        meas_d = float(-0.5 * (x1_near + x2_near))
        z_pts = np.concatenate([z1, z2])
        x_pts = np.concatenate([x1 + 0.5 * float(w_road_m), x2 - 0.5 * float(w_road_m)])
    elif z1 is not None:
        x1_near = _near_hood_x(z1, x1)
        if abs(x1_near) >= 0.70:
            meas_d = float(-(x1_near + 0.5 * float(w_road_m)))
        z_pts, x_pts = z1, x1 + 0.5 * float(w_road_m)
    elif z2 is not None:
        x2_near = _near_hood_x(z2, x2)
        if abs(x2_near) >= 0.70:
            meas_d = float(-(x2_near - 0.5 * float(w_road_m)))
        z_pts, x_pts = z2, x2 - 0.5 * float(w_road_m)

    if (not fit_curve) or z_pts is None or z_pts.size < 2:
        return meas_d, 0.0, 0.0

    dz_pts = z_pts.astype(np.float64) - float(z_hood)
    x_pts64 = x_pts.astype(np.float64)
    z_span = float(np.max(z_pts) - np.min(z_pts))
    w2 = (1.0 / np.maximum(4.0, z_pts.astype(np.float64))) ** 2
    c1_fit, kappa_fit = 0.0, 0.0
    has_dual = (z1 is not None) and (z2 is not None)

    def _wlin_c1(dz_v: np.ndarray, xv: np.ndarray, w2_v: np.ndarray) -> float:
        s0 = float(np.sum(w2_v))
        s1 = float(np.dot(w2_v, dz_v))
        s2 = float(np.dot(w2_v, dz_v * dz_v))
        b0 = float(np.dot(w2_v, xv))
        b1 = float(np.dot(w2_v * dz_v, xv))
        det = s2 * s0 - s1 * s1
        return (b1 * s0 - b0 * s1) / det if abs(det) > 1e-9 else 0.0

    try:
        if (has_dual and z_pts.size >= 8 and z_span >= 6.0) or (z_pts.size >= 18 and z_span >= 10.0):
            dz2 = dz_pts * dz_pts
            A3 = np.column_stack((dz2, dz_pts, np.ones_like(dz_pts)))
            Aw = A3 * w2[:, None]
            c2, c1, _ = np.linalg.solve(A3.T @ Aw + 1e-9 * np.eye(3), Aw.T @ x_pts64)
            c1_fit = min(0.28, max(-0.28, float(c1)))
            kappa_fit = min(max_kappa, max(-max_kappa, float(2.0 * c2)))
            if (c1_fit * kappa_fit) < 0.0 and abs(kappa_fit) < 0.025:
                c1_lin = _wlin_c1(dz_pts, x_pts64, w2)
                c1_fit = min(0.22, max(-0.22, float(c1_lin)))
                kappa_fit = 0.0
        elif z_pts.size >= 4 and z_span >= 2.5:
            c1 = _wlin_c1(dz_pts, x_pts64, w2)
            c1_fit = min(0.22, max(-0.22, float(c1)))
    except Exception:
        pass
    return meas_d, c1_fit, kappa_fit


class ObjectMaskedRoadGeometryAnalyzer:
    """[v5.0 Streamlined] 3D Surface Normals (`|n_y|`), Slope-Compensated Elevation (`H_ground`),
    Static Drivable Mask, and Open-Intersection Hysteresis."""

    def __init__(
        self,
        inter_hold_frames: int = 4,
        inter_release_thresh_m: float = 10.0,
        inter_enter_confirm: int = 3,
    ) -> None:
        self.inter_hold_frames = int(inter_hold_frames)
        self.inter_release_thresh_m = float(inter_release_thresh_m)
        self.inter_enter_confirm = max(1, int(inter_enter_confirm))
        self._morph_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (7, 1))
        self._grid_cache: Optional[Tuple[Any, np.ndarray, np.ndarray]] = None
        self.reset()

    def reset(self) -> None:
        self._inter_latch = 0.0
        self._inter_enter_count = 0.0

    def compute_3d_normals_and_drivable_mask(
        self,
        depth_map: np.ndarray,
        obj_mask: np.ndarray,
        adas_cfg: Dict[str, Any],
        img_w: int = 1242,
        img_h: int = 375,
        omega_rad_s: float = 0.0,
    ) -> Dict[str, Any]:
        cam = adas_cfg["camera"]
        syn = adas_cfg["synergy"]
        h_cam = float(cam["h_cam_m"])
        f_v = max(1.0, float(cam["f_v_px"]))
        f_u = max(1.0, float(cam["f_u_px"]))
        c_u = float(cam["c_u_px"])
        c_v = float(cam["c_v_effective_px"])
        f_scale = f_u / max(1.0, float(cam.get("depth_focal_ref_px", f_u)))
        curb_thresh = float(syn.get("curb_elevation_thresh_m", 0.14))

        dh, dw_full = depth_map.shape[:2]
        step_u = 2 if dw_full > 640 else 1
        dw = (dw_full + step_u - 1) // step_u
        sx, sy = dw / float(img_w), dh / float(img_h)
        y_start_orig = float(adas_cfg["image"].get("ground_horizon_cutoff_y_px", int(img_h * 0.57)))
        y_start = max(0, min(dh - 1, int(y_start_orig * sy)))

        cache_key = (dh, dw, img_w, img_h, y_start, round(c_u, 2), round(c_v, 2), round(f_u, 2), round(f_v, 2))
        if self._grid_cache is None or self._grid_cache[0] != cache_key:
            uu_half = (((np.arange(0, dw, 2, dtype=np.float32) / max(1e-6, sx)) - c_u) / f_u)[None, :]
            yy_col = (((np.arange(y_start, dh, dtype=np.float32) / max(1e-6, sy)) - c_v) / f_v)[:, None]
            self._grid_cache = (cache_key, uu_half, yy_col)
        _, uu_half, yy_col = self._grid_cache

        z_roi_raw = np.asarray(depth_map[y_start:dh, ::step_u], dtype=np.float32)
        if abs(f_scale - 1.0) > 1e-4:
            z_roi_raw = z_roi_raw * f_scale
        z_s = cv2.GaussianBlur(z_roi_raw, (3, 3), 0)
        h_roi = z_s.shape[0]
        Y_3d = yy_col * z_s

        ny_abs_roi = np.ones((h_roi, dw), dtype=np.float32)
        if h_roi >= 3 and dw >= 6:
            Zs = z_s[:, ::2]
            Xs = uu_half * Zs
            Ys = Y_3d[:, ::2]
            dX_u, dY_u, dZ_u = Xs[1:-1, 2:] - Xs[1:-1, :-2], Ys[1:-1, 2:] - Ys[1:-1, :-2], Zs[1:-1, 2:] - Zs[1:-1, :-2]
            dX_v, dY_v, dZ_v = Xs[2:, 1:-1] - Xs[:-2, 1:-1], Ys[2:, 1:-1] - Ys[:-2, 1:-1], Zs[2:, 1:-1] - Zs[:-2, 1:-1]
            nx = dY_u * dZ_v - dZ_u * dY_v
            ny = dZ_u * dX_v - dX_u * dZ_v
            nz = dX_u * dY_v - dY_u * dX_v
            n_len = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
            ny_half = np.ones_like(Xs, dtype=np.float32)
            ny_half[1:-1, 1:-1] = np.abs(ny) / n_len
            ny_half[0, :], ny_half[-1, :] = ny_half[1, :], ny_half[-2, :]
            ny_half[:, 0], ny_half[:, -1] = ny_half[:, 1], ny_half[:, -2]
            ny_abs_roi[:, 0::2] = ny_half
            ny_abs_roi[:, 1::2] = ny_half[:, : dw // 2]

        mid_u = min(dw - 1, max(0, int(c_u * sx)))
        m_lo, m_hi = max(0, mid_u - 18), min(dw, mid_u + 19)
        near_rows = max(6, int(dh * 0.14))
        near_Y, near_Z, near_ny = Y_3d[-near_rows:, m_lo:m_hi], z_s[-near_rows:, m_lo:m_hi], ny_abs_roi[-near_rows:, m_lo:m_hi]
        valid_near = (near_ny >= 0.85) & (near_Z >= 2.0) & (near_Z <= 20.0)
        if int(np.count_nonzero(valid_near)) >= 12:
            y_v, z_v = near_Y[valid_near], near_Z[valid_near]
            z_med_near, y_med_near = float(np.mean(z_v)), float(np.mean(y_v))
            dz_c = z_v - z_med_near
            denom_z = float(np.dot(dz_c, dz_c))
            slope_yz = min(0.18, max(-0.18, float(np.dot(dz_c, y_v - y_med_near) / denom_z))) if denom_z > 1.0 else 0.0
        else:
            z_med_near, y_med_near, slope_yz = 6.0, h_cam, 0.0

        y_plane = y_med_near + slope_yz * (z_s - z_med_near)
        h_ground_roi = y_plane - Y_3d

        tol_roi = curb_thresh + 0.008 * np.minimum(z_s, 50.0)
        obj_roi = obj_mask[y_start:dh, ::step_u]
        w_turn = min(1.0, max(0.0, (abs(float(omega_rad_s)) - 0.135) / 0.085))
        neg_limit = (1.0 - w_turn) * (-0.85) + w_turn * (-tol_roi)
        elev_ok = (h_ground_roi <= tol_roi) & (h_ground_roi >= neg_limit)
        drivable_raw = (ny_abs_roi >= 0.85) & elev_ok & (~obj_roi) & (z_s <= 50.0)
        drivable_closed = cv2.morphologyEx(drivable_raw.astype(np.uint8), cv2.MORPH_CLOSE, self._morph_kernel).astype(bool)
        drivable_static = drivable_closed & (~obj_roi)

        return {
            "y_start": y_start,
            "y_start_orig": y_start_orig,
            "sx": sx,
            "sy": sy,
            "m_lo": m_lo,
            "m_hi": m_hi,
            "curb_thresh": curb_thresh,
            "z_roi": z_s,
            "x_3d_roi": None,
            "h_ground_roi": h_ground_roi,
            "ny_abs_roi": ny_abs_roi,
            "obj_roi": obj_roi,
            "drivable_static": drivable_static,
        }

    def measure_free_space_width(self, norm_data: Dict[str, Any], adas_cfg: Dict[str, Any]) -> float:
        cam = adas_cfg["camera"]
        f_u = max(1.0, float(cam["f_u_px"]))
        drivable_static = norm_data["drivable_static"]
        z_roi = norm_data["z_roi"]
        y_start = int(norm_data["y_start"])
        sx = max(1e-6, float(norm_data["sx"]))
        m_lo, m_hi = int(norm_data["m_lo"]), int(norm_data["m_hi"])
        h_roi, dw = drivable_static.shape[:2]
        dh = y_start + h_roi

        r_lo = max(0, int(dh * 0.65) - y_start)
        r_hi = max(r_lo + 1, int(dh * 0.85) - y_start)
        widths_m = []
        row_start = ((r_lo + 2) // 3) * 3
        for row_idx in range(row_start, min(h_roi, r_hi), 3):
            row_l = drivable_static[row_idx].tolist()
            mid_hits = [u for u in range(m_lo, m_hi) if row_l[u]]
            if not mid_hits:
                continue
            seed_u = mid_hits[len(mid_hits) // 2]
            left_u = 0
            for u in range(seed_u - 1, -1, -1):
                if not row_l[u]:
                    left_u = u + 1
                    break
            right_u = dw - 1
            for u in range(seed_u + 1, dw):
                if not row_l[u]:
                    right_u = u - 1
                    break
            if right_u <= left_u + 4:
                continue
            z_mean_row = float(np.mean(z_roi[row_idx, left_u : right_u + 1 : 4]))
            widths_m.append((((right_u - left_u) / sx) * z_mean_row) / f_u)

        if not widths_m:
            return float(adas_cfg["infrastructure"]["standard_lane_width_m"])
        widths_m.sort()
        return float(widths_m[len(widths_m) // 2])

    def analyze(
        self,
        depth_map: Optional[np.ndarray],
        objects_3d: Optional[Sequence[Dict[str, Any]]],
        adas_cfg: Dict[str, Any],
        img_w: int = 1242,
        img_h: int = 375,
        omega_rad_s: float = 0.0,
        dt: float = 0.1,
    ) -> Dict[str, Any]:
        if depth_map is None or depth_map.size == 0:
            return {
                "h_ground_roi": None,
                "ny_abs_roi": None,
                "obj_mask": None,
                "obj_roi": None,
                "free_space_width_m": float(adas_cfg["infrastructure"]["standard_lane_width_m"]),
                "is_intersection_open": False,
            }

        syn = adas_cfg["synergy"]
        max_z_mask = float(syn.get("obstacle_mask_max_z_m", 35.0))
        dh, dw = depth_map.shape[:2]
        sx, sy = dw / float(img_w), dh / float(img_h)
        hood_y = int(adas_cfg["image"].get("hood_cutoff_y_px", img_h))
        hood_d = min(dh, int(hood_y * sy))

        obj_mask = np.zeros((dh, dw), dtype=bool)
        if hood_d < dh:
            obj_mask[hood_d:, :] = True
        for obj in objects_3d or []:
            z_m = obj.get("distance_m", None)
            if z_m is not None and float(z_m) > max_z_mask:
                continue
            bx = obj.get("bbox", [])
            if len(bx) == 4:
                x1, y1 = max(0, int(bx[0] * sx)), max(0, int(bx[1] * sy))
                x2, y2 = min(dw, int(bx[2] * sx)), min(dh, int(bx[3] * sy))
                if x2 > x1 and y2 > y1:
                    obj_mask[y1:y2, x1:x2] = True

        norm_data = self.compute_3d_normals_and_drivable_mask(
            depth_map, obj_mask, adas_cfg, img_w=img_w, img_h=img_h, omega_rad_s=omega_rad_s
        )
        free_w_m = self.measure_free_space_width(norm_data, adas_cfg)

        dt_scale = max(0.2, min(5.0, float(dt) / 0.10))
        inter_thresh = max(12.0, float(syn.get("intersection_width_thresh_m", 12.0)))
        if free_w_m >= 15.0:
            self._inter_enter_count = float(self.inter_enter_confirm)
            self._inter_latch = float(self.inter_hold_frames)
            is_intersection_open = True
        elif free_w_m >= inter_thresh:
            self._inter_enter_count = min(float(self.inter_enter_confirm), self._inter_enter_count + dt_scale)
            if self._inter_enter_count >= float(self.inter_enter_confirm) - 1e-6:
                self._inter_latch = float(self.inter_hold_frames)
                is_intersection_open = True
            else:
                is_intersection_open = self._inter_latch > 1e-6
        else:
            self._inter_enter_count = 0.0
            if self._inter_latch > 1e-6:
                if free_w_m < self.inter_release_thresh_m:
                    self._inter_latch = max(0.0, self._inter_latch - dt_scale)
                is_intersection_open = self._inter_latch > 1e-6
            else:
                is_intersection_open = False

        return {
            "y_start": norm_data["y_start"],
            "y_start_orig": norm_data["y_start_orig"],
            "sx": norm_data["sx"],
            "sy": norm_data["sy"],
            "z_roi": norm_data["z_roi"],
            "x_3d_roi": norm_data["x_3d_roi"],
            "h_ground_roi": norm_data["h_ground_roi"],
            "ny_abs_roi": norm_data["ny_abs_roi"],
            "drivable_static": norm_data["drivable_static"],
            "obj_mask": obj_mask,
            "obj_roi": norm_data["obj_roi"],
            "curb_thresh": norm_data["curb_thresh"],
            "free_space_width_m": round(free_w_m, 2),
            "is_intersection_open": is_intersection_open,
        }

    def filter_raw_lanes_with_3d(
        self, raw_lanes_dict: Dict[int, List[List[float]]], road_geom: Dict[str, Any]
    ) -> Dict[int, List[List[float]]]:
        if not raw_lanes_dict or road_geom.get("h_ground_roi") is None:
            return raw_lanes_dict
        y_start = int(road_geom["y_start"])
        sx, sy = float(road_geom.get("sx", 1.0)), float(road_geom.get("sy", 1.0))
        h_ground_roi = road_geom["h_ground_roi"]
        ny_abs_roi = road_geom.get("ny_abs_roi")
        obj_mask = road_geom["obj_mask"]
        obj_roi = road_geom.get("obj_roi")
        curb_thresh = float(road_geom["curb_thresh"])
        h_roi, w_roi = h_ground_roi.shape[:2]

        filtered: Dict[int, List[List[float]]] = {}
        for lane_idx, pts in raw_lanes_dict.items():
            if not pts:
                continue
            arr = np.asarray(pts, dtype=np.float32)
            px = np.rint(arr[:, 0] * sx).astype(np.int32)
            py = np.rint(arr[:, 1] * sy).astype(np.int32)
            inb = (px >= 0) & (px < w_roi) & (py >= y_start) & (py < (y_start + h_roi))
            if int(np.count_nonzero(inb)) < 4:
                continue
            idx_in = np.nonzero(inb)[0]
            px_v, py_v = px[inb], py[inb]
            rr = py_v - y_start
            ok = (~obj_roi[rr, px_v]) if obj_roi is not None else (~obj_mask[py_v, px_v])
            for du in (-2, -1, 0, 1, 2):
                uc = np.clip(px_v + du, 0, w_roi - 1)
                ok &= h_ground_roi[rr, uc] <= curb_thresh
                if ny_abs_roi is not None:
                    ok &= ny_abs_roi[rr, uc] >= 0.80
            kept = [pts[int(i)] for i in idx_in[ok]]
            if len(kept) >= 4:
                filtered[lane_idx] = kept
        return filtered


class PhaseAwareCorridorSmoother:
    """[v5.1] Spatio-temporal 53-row corridor smoother & synchronized `y_clip_px` barrier clipper (`Asym L/R == 0`)."""

    def __init__(self) -> None:
        self._kernel = np.array([0.08, 0.13, 0.18, 0.22, 0.18, 0.13, 0.08], dtype=np.float64)
        self._step_calm = np.linspace(8.0, 0.0, 53, dtype=np.float64) ** 1.25 / (8.0**0.25)
        self._step_calm[-1] = 0.0
        self._step_fast = np.linspace(26.0, 0.0, 53, dtype=np.float64) ** 1.10 / (26.0**0.10)
        self._step_fast[-1] = 0.0
        self.reset()

    def reset(self) -> None:
        self.prev_l: Optional[np.ndarray] = None
        self.prev_c: Optional[np.ndarray] = None
        self.prev_r: Optional[np.ndarray] = None
        self.prev_y_clip: Optional[float] = None

    def _smooth_1d_53(
        self, raw_arr: np.ndarray, prev_arr: Optional[np.ndarray], alpha_t: float, step_vec: np.ndarray
    ) -> np.ndarray:
        bot_anchor = float(raw_arr[-1])
        sp = np.convolve(np.pad(raw_arr, 3, mode="edge"), self._kernel, mode="valid")
        sp[-1] = bot_anchor
        if prev_arr is not None and len(prev_arr) == len(sp):
            blended = alpha_t * sp + (1.0 - alpha_t) * prev_arr
            delta = np.clip(blended - prev_arr, -step_vec, step_vec)
            out = prev_arr + delta
            out[-1] = bot_anchor
            return out
        return sp

    def smooth_and_clip(
        self,
        u_l_53: np.ndarray,
        u_c_53: np.ndarray,
        u_r_53: np.ndarray,
        y_53_px: np.ndarray,
        z_vec_53: np.ndarray,
        z_max_reach: float,
        objects_3d: Optional[Sequence[Dict[str, Any]]] = None,
        road_geom: Optional[Dict[str, Any]] = None,
        is_fast_unwind: bool = False,
        omega_rad_s: float = 0.0,
        y_cutoff: float = 215.0,
        img_w: int = 1242,
        img_h: int = 375,
        dt: float = 0.1,
    ) -> Tuple[List[List[int]], List[List[int]], List[List[int]]]:
        dt_scale = max(0.2, min(4.0, float(dt) / 0.10))
        abs_om = abs(float(omega_rad_s))
        if is_fast_unwind or abs_om >= 0.25:
            alpha_t = min(0.68, 1.0 - (0.42**dt_scale))
            step_vec = self._step_fast * dt_scale
        else:
            alpha_t = min(0.38, 1.0 - (0.76**dt_scale))
            step_vec = self._step_calm * dt_scale

        xs_c = self._smooth_1d_53(np.asarray(u_c_53, dtype=np.float64), self.prev_c, alpha_t, step_vec)
        xs_l = self._smooth_1d_53(np.asarray(u_l_53, dtype=np.float64), self.prev_l, alpha_t, step_vec * 1.15)
        xs_r = self._smooth_1d_53(np.asarray(u_r_53, dtype=np.float64), self.prev_r, alpha_t, step_vec * 1.15)

        xs_l = np.minimum(xs_l, xs_c - 14.0)
        xs_r = np.maximum(xs_r, xs_c + 14.0)
        self.prev_c = xs_c.copy()
        self.prev_l = xs_l.copy()
        self.prev_r = xs_r.copy()

        y_stop_geom = float(y_cutoff)
        for i in range(len(y_53_px) - 1, -1, -1):
            if (
                xs_c[i] < 22.0
                or xs_c[i] > (float(img_w) - 23.0)
                or (xs_r[i] - xs_l[i]) < 18.0
                or z_vec_53[i] > (z_max_reach + 0.5)
            ):
                y_stop_geom = max(y_stop_geom, float(y_53_px[min(len(y_53_px) - 1, i + 1)]))
                break

        y_stop_obj = float(y_cutoff)
        xs_l_draw = xs_l.copy()
        xs_r_draw = xs_r.copy()
        for obj in objects_3d or []:
            if not obj.get("is_collision_target", True):
                continue
            z_m = float(obj.get("distance_m", 99.0))
            bx = obj.get("bbox", [])
            if len(bx) != 4 or z_m > 26.5:
                continue
            x1, y1, x2, y2 = float(bx[0]), float(bx[1]), float(bx[2]), float(bx[3])
            if y2 < y_cutoff + 4.0:
                continue
            bw = max(4.0, x2 - x1)
            cx_o = 0.5 * (x1 + x2)
            y_foot = min(float(img_h - 2), max(float(y_cutoff), y2))
            xl_f = float(np.interp(y_foot, y_53_px, xs_l_draw))
            xc_f = float(np.interp(y_foot, y_53_px, xs_c))
            xr_f = float(np.interp(y_foot, y_53_px, xs_r_draw))
            cw_f = max(16.0, xr_f - xl_f)

            ox1, ox2 = x1 + 0.12 * bw, x2 - 0.12 * bw
            ix1, ix2 = xl_f + 0.12 * cw_f, xr_f - 0.12 * cw_f
            ov = min(ox2, ix2) - max(ox1, ix1)
            if ov >= min(10.0, 0.22 * bw) or (xl_f + 6.0 <= cx_o <= xr_f - 6.0):
                y_stop_obj = max(y_stop_obj, min(float(img_h - 16), y2 + 1.0))
                continue

            in_y = (y_53_px >= max(y_cutoff, y1 + 4.0)) & (y_53_px <= min(float(img_h - 4), y2 - 2.0))
            if z_m <= 25.2 and np.any(in_y):
                if cx_o >= xc_f and np.any(xs_r_draw[in_y] > (x1 + 4.0)):
                    cand_r = np.minimum(xs_r_draw, x1 + 3.0)
                    if np.all((cand_r[in_y] - xs_l_draw[in_y]) >= 30.0) and np.all(cand_r[in_y] >= xs_c[in_y] + 10.0):
                        w_b = np.where(in_y, 1.0, np.exp(-0.08 * np.minimum(np.abs(y_53_px - y1), np.abs(y_53_px - y2))))
                        w_b[-1] = 0.0
                        xs_r_draw = (1.0 - w_b) * xs_r_draw + w_b * cand_r
                    else:
                        y_stop_obj = max(y_stop_obj, min(float(img_h - 16), y2 + 1.0))
                elif cx_o < xc_f and np.any(xs_l_draw[in_y] < (x2 - 4.0)):
                    cand_l = np.maximum(xs_l_draw, x2 - 3.0)
                    if np.all((xs_r_draw[in_y] - cand_l[in_y]) >= 30.0) and np.all(cand_l[in_y] <= xs_c[in_y] - 10.0):
                        w_b = np.where(in_y, 1.0, np.exp(-0.08 * np.minimum(np.abs(y_53_px - y1), np.abs(y_53_px - y2))))
                        w_b[-1] = 0.0
                        xs_l_draw = (1.0 - w_b) * xs_l_draw + w_b * cand_l
                    else:
                        y_stop_obj = max(y_stop_obj, min(float(img_h - 16), y2 + 1.0))

        y_stop_3d = float(y_cutoff)
        hg_roi = road_geom.get("h_ground_roi") if road_geom else None
        ny_roi = road_geom.get("ny_abs_roi") if road_geom else None
        obj_roi = road_geom.get("obj_roi") if road_geom else None
        driv_roi = road_geom.get("drivable_static") if road_geom else None
        z_rg = road_geom.get("z_roi") if road_geom else None
        if hg_roi is not None:
            sx_r = float(road_geom.get("sx", 1.0))
            sy_r = float(road_geom.get("sy", 1.0))
            y_st_r = int(road_geom.get("y_start", 0))
            h_rg, w_rg = hg_roi.shape[:2]
            thr_2d = (0.20 + 0.006 * np.minimum(z_rg, 40.0)) if z_rg is not None else 0.24
            stat_2d = hg_roi > thr_2d
            if ny_roi is not None:
                stat_2d |= (hg_roi > 0.14) & (ny_roi < 0.75)
            if abs_om >= 0.16 and driv_roi is not None:
                turn_curb = (~driv_roi) & ((z_rg <= 24.0) if z_rg is not None else True)
                stat_2d |= turn_curb
            if obj_roi is not None:
                stat_2d &= ~obj_roi
            stat_csum = np.hstack([np.zeros((h_rg, 1), dtype=np.int32), np.cumsum(stat_2d, axis=1, dtype=np.int32)])
            consec_3d = 0
            ys_l = y_53_px.tolist()
            xl_l = xs_l_draw.tolist()
            xr_l = xs_r_draw.tolist()
            ratio_req = 0.42 if abs_om >= 0.16 else 0.28
            for i in range(len(ys_l) - 5, -1, -1):
                rr = int(round(ys_l[i] * sy_r)) - y_st_r
                if rr < 0 or rr >= h_rg:
                    continue
                cw_i = max(10.0, xr_l[i] - xl_l[i])
                u_lo = max(0, min(w_rg - 1, int((xl_l[i] + 0.10 * cw_i) * sx_r)))
                u_hi = max(u_lo + 1, min(w_rg, int((xr_l[i] - 0.10 * cw_i) * sx_r) + 1))
                n_w = u_hi - u_lo
                if n_w >= 2 and (stat_csum[rr, u_hi] - stat_csum[rr, u_lo]) >= max(2, int(math.ceil(ratio_req * n_w))):
                    consec_3d += 1
                    if consec_3d >= 2:
                        y_stop_3d = float(ys_l[min(len(ys_l) - 1, i + 2)])
                        break
                else:
                    consec_3d = 0

        y_env_raw = max(float(y_cutoff), y_stop_geom, y_stop_3d)
        if self.prev_y_clip is None:
            y_env_sm = y_env_raw
        elif y_env_raw >= self.prev_y_clip:
            y_env_sm = 0.65 * y_env_raw + 0.35 * self.prev_y_clip
        else:
            y_env_sm = max(self.prev_y_clip - 10.0 * dt_scale, 0.28 * y_env_raw + 0.72 * self.prev_y_clip)
        self.prev_y_clip = y_env_sm

        y_clip_final = min(float(img_h - 16), max(float(y_cutoff), max(y_env_sm, y_stop_obj)))
        y_cap_int = int(round(y_clip_final))
        max_x_i = int(img_w - 1)

        xl_cap = min(max_x_i, max(0, int(round(float(np.interp(y_clip_final, y_53_px, xs_l_draw))))))
        xc_cap = min(max_x_i, max(0, int(round(float(np.interp(y_clip_final, y_53_px, xs_c))))))
        xr_cap = min(max_x_i, max(0, int(round(float(np.interp(y_clip_final, y_53_px, xs_r_draw))))))

        xl_i_arr = np.clip(np.rint(xs_l_draw), 0, max_x_i).astype(np.int32).tolist()
        xc_i_arr = np.clip(np.rint(xs_c), 0, max_x_i).astype(np.int32).tolist()
        xr_i_arr = np.clip(np.rint(xs_r_draw), 0, max_x_i).astype(np.int32).tolist()
        yi_arr = np.rint(y_53_px).astype(np.int32).tolist()

        out_l, out_c, out_r = [[xl_cap, y_cap_int]], [[xc_cap, y_cap_int]], [[xr_cap, y_cap_int]]
        for xl_v, xc_v, xr_v, yi in zip(xl_i_arr, xc_i_arr, xr_i_arr, yi_arr):
            if yi <= y_cap_int:
                continue
            out_l.append([int(xl_v), int(yi)])
            out_c.append([int(xc_v), int(yi)])
            out_r.append([int(xr_v), int(yi)])

        if len(out_c) < 2:
            yb = int(img_h - 1)
            cu_i = int(xc_i_arr[-1])
            out_c = [[xc_cap, min(yb - 8, y_cap_int)], [cu_i, yb]]
            out_l = [[xl_cap, min(yb - 8, y_cap_int)], [int(xl_i_arr[-1]), yb]]
            out_r = [[xr_cap, min(yb - 8, y_cap_int)], [int(xr_i_arr[-1]), yb]]
        return out_l, out_c, out_r


def build_clothoid_five_lane_system(
    lane1_pts: Optional[Sequence[Sequence[float]]],
    lane2_pts: Optional[Sequence[Sequence[float]]],
    w_road_m: float,
    history_queue: List[float],
    clothoid_out: Any,
    planner_engine: Any,
    depth_map: np.ndarray,
    adas_cfg: Dict[str, Any],
    road_geom: Optional[Dict[str, Any]] = None,
    objects_3d: Optional[Sequence[Dict[str, Any]]] = None,
    vl2_info: Optional[Dict[str, Any]] = None,
    is_intersection_open: bool = False,
    depth_already_calibrated: bool = False,
    prev_locked_five_lane: Optional[Dict[str, Any]] = None,
    prev_c1_lane_ema: Optional[Dict[str, Any]] = None,
    corridor_smoother: Optional[PhaseAwareCorridorSmoother] = None,
    dt: float = 0.1,
    img_w: int = 1242,
    img_h: int = 375,
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """[v5.1] 5-Guardrail Hood-Anchored Kinodynamic-Geometric Corridor."""
    _ = depth_map, depth_already_calibrated
    cam = adas_cfg["camera"]
    veh = adas_cfg["vehicle"]
    cu = float(cam["c_u_px"])
    cv_eff = float(cam["c_v_effective_px"])
    f_u = max(1.0, float(cam["f_u_px"]))
    f_v = max(1.0, float(cam["f_v_px"]))
    h_cam = float(cam["h_cam_m"])
    hood_y = float(min(img_h, int(adas_cfg["image"].get("hood_cutoff_y_px", img_h))))
    y_cutoff = float(adas_cfg["image"].get("ground_horizon_cutoff_y_px", 215.0))
    ldw_thresh = float(adas_cfg["ldw"]["alert_offset_m"])

    w_ego_m = float(veh.get("vehicle_width_m", 1.82))
    min_side_margin_m = float(veh.get("min_side_margin_m", 0.19))
    obs_buffer_m = float(veh.get("obs_surface_buffer_m", 0.25))
    w_safe_m = w_ego_m + 2.0 * min_side_margin_m
    half_w = 0.5 * w_safe_m
    r_min_m = float(veh.get("min_turn_radius_m", 6.0))
    max_kappa = 1.0 / max(5.0, r_min_m)

    l1_span = (
        float(max(p[1] for p in lane1_pts) - min(p[1] for p in lane1_pts))
        if lane1_pts and len(lane1_pts) >= 2
        else 0.0
    )
    l2_span = (
        float(max(p[1] for p in lane2_pts) - min(p[1] for p in lane2_pts))
        if lane2_pts and len(lane2_pts) >= 2
        else 0.0
    )
    lane_span_max = max(l1_span, l2_span)

    kin = clothoid_out.kinematics
    kin_bev_list = np.round(clothoid_out.trajectory.center_bev, 3).tolist()
    meas_d, c1_lanes, kappa_lanes = _estimate_bev_lane_offset_and_geometry(
        lane1_pts,
        lane2_pts,
        w_road_m,
        adas_cfg,
        img_w=img_w,
        img_h=img_h,
        y_trim_max_norm=0.94,
        min_radius_m=r_min_m,
        fit_curve=True,
    )
    if meas_d is not None and not np.isnan(meas_d):
        if history_queue:
            med = float(np.median(history_queue))
            history_queue.append(meas_d if abs(meas_d - med) <= 0.60 else med)
        else:
            history_queue.append(meas_d)
        if len(history_queue) > 5:
            history_queue.pop(0)
        d_stable = float(np.median(history_queue))
    elif history_queue:
        d_stable = float(np.median(history_queue))
    else:
        d_stable = 0.0
    d_stable = float(np.clip(d_stable, -0.95, 0.95))

    state = (
        prev_c1_lane_ema
        if isinstance(prev_c1_lane_ema, dict)
        else {"c1_ema": float(prev_c1_lane_ema or 0.0), "k_ema": 0.0, "g_ema": 0.08, "was_turning": False}
    )

    if kin.is_stationary and prev_locked_five_lane is not None:
        locked = dict(prev_locked_five_lane)
        locked["lane1_px"] = [[int(p[0] * img_w), int(p[1] * img_h)] for p in lane1_pts] if lane1_pts else []
        locked["lane2_px"] = [[int(p[0] * img_w), int(p[1] * img_h)] for p in lane2_pts] if lane2_pts else []
        locked["virtual_lane2_px"] = (
            list(vl2_info.get("virtual_lane2_px", [])) if (vl2_info and not is_intersection_open) else []
        )
        locked["vl2_encroachment"] = False
        locked["is_intersection_open"] = bool(is_intersection_open)
        locked["kinematic_bev_m"] = kin_bev_list
        locked["ldw"] = {"lateral_offset_meters": round(float(d_stable), 3), "alert": False, "status": "STANDBY"}
        return locked, state

    bumper_tol_px = max(80.0, 0.064 * float(img_w))
    l1_bot_x = (
        (sorted(lane1_pts, key=lambda p: p[1])[-1][0] * float(img_w)) if (lane1_pts and len(lane1_pts) >= 6) else 9999.0
    )
    l2_bot_x = (
        (sorted(lane2_pts, key=lambda p: p[1])[-1][0] * float(img_w)) if (lane2_pts and len(lane2_pts) >= 6) else -9999.0
    )
    has_l1 = (lane1_pts is not None) and (len(lane1_pts) >= 8) and (l1_span >= 0.16) and (l1_bot_x <= cu - bumper_tol_px)
    has_l2 = (lane2_pts is not None) and (len(lane2_pts) >= 8) and (l2_span >= 0.16) and (l2_bot_x >= cu + bumper_tol_px)
    if has_l1 and has_l2:
        w_lane = min(0.92, 0.62 + 0.80 * min(l1_span, l2_span))
    elif has_l1 or has_l2:
        w_lane = min(0.75, 0.35 + 0.75 * (l1_span if has_l1 else l2_span))
    else:
        w_lane = 0.0

    abs_om = abs(float(kin.omega_rad_s))
    if is_intersection_open:
        w_lane *= 0.15
    elif abs_om >= 0.28 and not (has_l1 and has_l2):
        w_lane *= 0.20

    t_sharp = min(1.0, max(0.0, (abs_om - 0.22) / 0.10))
    v_eff_curv = (1.0 - t_sharp) * max(float(kin.v_ego_mps), 4.8) + t_sharp * max(float(kin.v_ego_mps), 2.3)
    kappa_vo = 0.0 if kin.turn_dir == "STRAIGHT" else min(max_kappa, max(-max_kappa, float(kin.omega_rad_s) / v_eff_curv))
    free_w = float(road_geom.get("free_space_width_m", 3.5)) if road_geom else 3.5
    if (not is_intersection_open) and (not has_l1 and not has_l2) and (free_w < 7.2) and (abs_om < 0.24):
        kappa_vo *= 0.40

    if w_lane > 0.05:
        c1_geom = min(0.18, max(-0.18, float(c1_lanes)))
        k_geom = min(max_kappa, max(-max_kappa, float(kappa_lanes)))
    elif (not is_intersection_open) and (vl2_info is not None) and (vl2_info.get("params") is not None) and (abs_om < 0.18):
        c1_geom = min(0.12, max(-0.12, float(vl2_info["params"][1])))
        k_geom = 0.0
        w_lane = 0.50
    else:
        c1_geom, k_geom = 0.0, 0.0

    was_sharp_turn = bool(state.get("was_sharp_turn", False))
    is_unwinding = was_sharp_turn and ((kin.steering_phase == "EXITING") or (kin.turn_dir == "STRAIGHT") or (w_lane >= 0.55))
    c1_vo = 0.0 if is_unwinding else min(0.16, max(-0.16, 0.26 * kappa_vo))
    if kin.steering_phase == "EXITING":
        kappa_vo *= 0.65

    c1_tgt = w_lane * c1_geom + (1.0 - w_lane) * c1_vo
    k_tgt = w_lane * k_geom + (1.0 - w_lane) * kappa_vo
    alpha_p = 0.62 if is_unwinding else (0.46 if abs_om >= 0.26 else 0.26)
    prev_c1 = float(state["c1_ema"])
    prev_k = float(state["k_ema"])
    max_dc1 = 0.055 if (is_unwinding or abs_om >= 0.26) else 0.018
    c1_ema = prev_c1 + min(max_dc1, max(-max_dc1, alpha_p * (c1_tgt - prev_c1)))
    k_ema = (1.0 - alpha_p) * prev_k + alpha_p * k_tgt
    if abs(k_ema) < 0.0025 and kin.turn_dir == "STRAIGHT" and abs(k_geom) < 0.0025:
        k_ema = 0.0

    if (c1_ema * k_ema) < 0.0:
        if abs(k_ema) >= 0.012:
            c1_ema = 0.0
        else:
            k_ema = 0.0

    if (not is_intersection_open) and (has_l1 or has_l2):
        z_chk_l = 14.0
        dz_chk_l = max(1.0, z_chk_l - ((f_v * h_cam) / max(5.0, (hood_y - 1.0) - cv_eff)))
        y_chk_norm = (cv_eff + (f_v * h_cam) / z_chk_l) / float(img_h)
        xc_pred_chk = c1_ema * dz_chk_l + 0.5 * k_ema * (dz_chk_l**2)
        if has_l1:
            x1_n = get_interp_x(lane1_pts, y_chk_norm)
            x1_m = ((x1_n * float(img_w) - cu) * z_chk_l) / f_u
            req_min_xc = x1_m + 0.42 * w_safe_m
            if xc_pred_chk < req_min_xc:
                c1_ema = min(0.24, c1_ema + (req_min_xc - xc_pred_chk) / dz_chk_l)
                if k_ema < 0.0:
                    k_ema *= 0.35
        if has_l2:
            x2_n = get_interp_x(lane2_pts, y_chk_norm)
            x2_m = ((x2_n * float(img_w) - cu) * z_chk_l) / f_u
            req_max_xc = x2_m - 0.42 * w_safe_m
            if xc_pred_chk > req_max_xc:
                c1_ema = max(-0.24, c1_ema - (xc_pred_chk - req_max_xc) / dz_chk_l)
                if k_ema > 0.0:
                    k_ema *= 0.35

    g_ema = max(0.26, float(planner_engine._prev_gamma)) if is_unwinding else float(planner_engine._prev_gamma)
    still_sharp = (abs(k_ema) >= 0.032) or (abs_om >= 0.24) or (was_sharp_turn and abs(c1_ema) + 6.0 * abs(k_ema) >= 0.045)
    new_state = {
        "c1_ema": c1_ema,
        "k_ema": k_ema,
        "g_ema": g_ema,
        "was_sharp_turn": bool(still_sharp),
        "c1_lanes": c1_lanes,
        "k_lanes": kappa_lanes,
        "has_valid_lane": bool(has_l1 or has_l2),
    }

    y_53_px = np.minimum(hood_y - 1.0, GROUND_ROW_ANCHORS_Y * float(img_h))
    y_53_px[-1] = hood_y - 1.0
    dy_53 = np.maximum(5.0, y_53_px - cv_eff)
    z_vec_53 = (f_v * h_cam) / dy_53

    x_c_bev, x_l_bev, x_r_bev, z_max_reach = planner_engine.integrate_hood_anchored_fresnel(
        z_vec_53, c1_ema, k_ema, g_ema, half_w_m=half_w
    )
    x_c_bev[-1] = 0.0

    vl2_encroachment = False
    vl2_contracted = False
    vl2_px_out: List[List[int]] = []
    if (not is_intersection_open) and (vl2_info is not None) and (vl2_info.get("x_bev_53") is not None):
        x_vl2_53 = np.asarray(vl2_info["x_bev_53"], dtype=np.float64)
        sup_mask = vl2_info.get("support_mask_53")
        if sup_mask is None or len(sup_mask) != len(x_r_bev):
            sup_mask = np.ones(len(x_r_bev), dtype=bool)
        vl2_px_out = list(vl2_info.get("virtual_lane2_px", []))
        if len(x_vl2_53) == len(x_r_bev):
            x_r_lim = x_vl2_53 - obs_buffer_m
            z_min_obs = float(vl2_info.get("z_min_hit_m", 4.2))
            z_max_obs = float(vl2_info.get("z_max_hit_m", 20.0))
            z_lo_sup = max(3.5, z_min_obs - 1.2)
            z_hi_sup = min(20.0, z_max_obs + 1.8)
            w_sup = np.clip((z_vec_53 - (z_lo_sup - 2.2)) / 2.2, 0.0, 1.0) * np.clip(
                ((z_hi_sup + 2.5) - z_vec_53) / 2.5, 0.0, 1.0
            )
            w_fade = w_sup * np.clip((20.0 - z_vec_53) / 4.0, 0.0, 1.0)
            w_fade[-1] = 0.0
            act_m = sup_mask & (w_fade > 0.05) & (x_r_lim < (x_r_bev - 0.02))
            if np.any(act_m):
                vl2_contracted = True
                tgt_r = np.maximum(x_c_bev + 0.5 * w_ego_m - 0.05, x_r_lim)
                x_r_bev = np.where(sup_mask & (w_fade > 0.0), (1.0 - w_fade) * x_r_bev + w_fade * np.minimum(x_r_bev, tgt_r), x_r_bev)

            near_zone = sup_mask & (z_vec_53 >= max(4.2, z_min_obs - 0.8)) & (z_vec_53 <= min(12.5, z_max_obs + 0.8))
            if int(np.count_nonzero(near_zone)) >= 3:
                w_avail_near = float(np.percentile(x_r_lim[near_zone] - x_l_bev[near_zone], 25))
                x_vl2_near_min = float(np.percentile(x_vl2_53[near_zone], 20))
                x_ego_safe_r = 0.5 * w_ego_m + min_side_margin_m + obs_buffer_m
                if (w_avail_near < w_safe_m - 0.03) and (x_vl2_near_min < x_ego_safe_r):
                    vl2_encroachment = True

    inv_z53 = 1.0 / np.maximum(1.0, z_vec_53)
    u_c_53 = cu + (f_u * x_c_bev) * inv_z53
    u_l_53 = cu + (f_u * x_l_bev) * inv_z53
    u_r_53 = cu + (f_u * x_r_bev) * inv_z53
    u_c_53[-1] = cu

    if (not is_intersection_open) and objects_3d and abs(k_ema) <= 0.035:
        y_53_l = (y_53_px / float(img_h)).tolist()
        ul_n = np.clip(u_l_53 / float(img_w), -0.25, 1.25).tolist()
        ur_n = np.clip(u_r_53 / float(img_w), -0.25, 1.25).tolist()
        lane_l_raw = [LanePoint2D(x=xl, y=yn) for xl, yn in zip(ul_n, y_53_l)]
        lane_r_raw = [LanePoint2D(x=xr, y=yn) for xr, yn in zip(ur_n, y_53_l)]
        max_z_park = float(adas_cfg["synergy"].get("obstacle_mask_max_z_m", 35.0))
        lane_l_cl, lane_r_cl, is_park_narrow = clamp_safety_corridor_with_parked_obstacles(
            lane_l_raw, lane_r_raw, objects_3d, adas_cfg, img_w=img_w, img_h=img_h, max_z_m=max_z_park
        )
        if is_park_narrow:
            u_l_53[:-1] = np.array([p.x * float(img_w) for p in lane_l_cl[:-1]], dtype=np.float64)
            u_r_53[:-1] = np.array([p.x * float(img_w) for p in lane_r_cl[:-1]], dtype=np.float64)
    else:
        is_park_narrow = False
    is_narrow = bool(is_park_narrow or vl2_contracted)

    if corridor_smoother is not None:
        lane_l_px, lane_c_px, lane_r_px = corridor_smoother.smooth_and_clip(
            u_l_53,
            u_c_53,
            u_r_53,
            y_53_px,
            z_vec_53,
            z_max_reach=z_max_reach,
            objects_3d=objects_3d,
            road_geom=road_geom,
            is_fast_unwind=is_unwinding,
            omega_rad_s=kin.omega_rad_s,
            y_cutoff=y_cutoff,
            img_w=img_w,
            img_h=int(hood_y),
            dt=dt,
        )
    else:
        max_x_i = int(img_w - 1)
        lane_c_px = [[int(np.clip(round(uc), 0, max_x_i)), int(round(yp))] for uc, yp in zip(u_c_53, y_53_px)]
        lane_l_px = [[int(np.clip(round(ul), 0, max_x_i)), int(round(yp))] for ul, yp in zip(u_l_53, y_53_px)]
        lane_r_px = [[int(np.clip(round(ur), 0, max_x_i)), int(round(yp))] for ur, yp in zip(u_r_53, y_53_px)]

    l2_is_complete = (lane2_pts is not None) and (len(lane2_pts) >= 35)
    has_both_complete = (lane1_pts is not None) and l2_is_complete
    has_vl2 = len(vl2_px_out) >= 2
    if is_intersection_open or (lane1_pts is None and lane2_pts is None and not has_vl2):
        ldw_status_str = "STANDBY"
        ldw_alert = False
    elif vl2_encroachment:
        ldw_status_str = "WARNING_RIGHT"
        ldw_alert = True
        d_stable = float(np.clip(max(float(d_stable), ldw_thresh + 0.05), -0.95, 0.95))
    elif has_both_complete:
        if abs(d_stable) > ldw_thresh:
            ldw_status_str = "WARNING_LEFT" if d_stable < 0 else "WARNING_RIGHT"
            ldw_alert = True
        else:
            ldw_status_str = "SAFE"
            ldw_alert = False
    elif has_vl2:
        if lane1_pts is not None and meas_d is not None and d_stable < -(ldw_thresh + 0.12):
            ldw_status_str = "WARNING_LEFT"
            ldw_alert = True
        else:
            ldw_status_str = "SAFE"
            ldw_alert = False
    elif abs(d_stable) > ldw_thresh:
        ldw_status_str = "WARNING_LEFT" if d_stable < 0 else "WARNING_RIGHT"
        ldw_alert = True
    else:
        ldw_status_str = "SAFE"
        ldw_alert = False

    center_bev_asc = np.round(np.column_stack((x_c_bev[::-1], z_vec_53[::-1])), 3).tolist()
    out_dict = {
        "lane1_px": [[int(p[0] * img_w), int(p[1] * img_h)] for p in lane1_pts] if lane1_pts else [],
        "lane2_px": [[int(p[0] * img_w), int(p[1] * img_h)] for p in lane2_pts] if lane2_pts else [],
        "virtual_lane2_px": vl2_px_out,
        "vl2_encroachment": bool(vl2_encroachment),
        "lane_c_px": lane_c_px,
        "lane_l_px": lane_l_px,
        "lane_r_px": lane_r_px,
        "center_bev_m": center_bev_asc,
        "kinematic_bev_m": kin_bev_list,
        "is_narrow_street": bool(is_narrow),
        "is_intersection_open": bool(is_intersection_open),
        "w_road_m": round(float(w_road_m), 2),
        "lane_span_max": round(float(lane_span_max), 3),
        "corridor_params": {
            "c0_m": 0.0,
            "c1_rad": round(float(c1_ema), 5),
            "kappa_m_inv": round(float(k_ema), 6),
            "gamma_m_inv": round(float(g_ema), 4),
            "r_min_m": r_min_m,
        },
        "ldw": {
            "lateral_offset_meters": round(float(d_stable), 3),
            "alert": bool(ldw_alert),
            "status": ldw_status_str,
        },
    }
    return out_dict, new_state


def _interp_x_px(pts_px: Sequence[Sequence[float]], target_y: float) -> Optional[float]:
    if not pts_px:
        return None
    pts_s = sorted(pts_px, key=lambda p: p[1])
    if target_y <= pts_s[0][1]:
        return float(pts_s[0][0])
    if target_y >= pts_s[-1][1]:
        return float(pts_s[-1][0])
    for i in range(len(pts_s) - 1):
        y0, y1 = pts_s[i][1], pts_s[i + 1][1]
        if y0 <= target_y <= y1 and y1 > y0:
            t = (target_y - y0) / float(y1 - y0)
            return float(pts_s[i][0] + t * (pts_s[i + 1][0] - pts_s[i][0]))
    return float(pts_s[-1][0])


def check_3point_ground_patch_in_lane(
    bbox: Sequence[float],
    lane_l_px: Sequence[Sequence[float]],
    lane_r_px: Sequence[Sequence[float]],
    tolerance_px: float = 12.0,
) -> bool:
    if not lane_l_px or not lane_r_px or len(bbox) != 4:
        return False
    x1, _, x2, y2 = bbox
    xl = _interp_x_px(lane_l_px, y2)
    xr = _interp_x_px(lane_r_px, y2)
    if xl is None or xr is None:
        return False
    bw = max(1.0, float(x2 - x1))
    sample_xs = [x1 + 0.25 * bw, x1 + 0.50 * bw, x1 + 0.75 * bw]
    hits = sum(1 for sx in sample_xs if (xl - tolerance_px) <= sx <= (xr + tolerance_px))
    return hits >= 2


def check_strict_ego_corridor_gating(
    obj: Dict[str, Any],
    lane_l_px: Sequence[Sequence[float]],
    lane_r_px: Sequence[Sequence[float]],
    adas_cfg: Dict[str, Any],
    five_lane: Optional[Dict[str, Any]] = None,
    curve_info: Optional[Dict[str, Any]] = None,
    ego_motion: Optional[Dict[str, Any]] = None,
    prev_obj_lat_map: Optional[Dict[Any, float]] = None,
    dt: float = 0.1,
) -> bool:
    """[v5.1] Multi-stage Strict Ego-Corridor Gating (`Z <= 40m`, physical lane & `Virtual_Lane_2` barriers, VRU protection)."""
    bbox = obj.get("bbox", [])
    if not lane_l_px or not lane_r_px or len(bbox) != 4:
        return False

    z_m = float(obj.get("distance_m", 99.0))
    if z_m > 40.0:
        return False

    x_obj = float(obj.get("lateral_x_m", 99.0))
    v_rel = float(obj.get("relative_speed_mps", 0.0))
    cls_low = str(obj.get("class", "")).lower()
    tid = obj.get("track_id", None)
    v_ego = float((ego_motion or {}).get("v_ego_mps", 5.0) or 5.0)
    cam_x_off = float(adas_cfg["camera"].get("x_cam_to_ego_m", 0.0622))
    cx_box = 0.5 * (float(bbox[0]) + float(bbox[2]))
    y2_box = float(bbox[3])

    fl_dict = five_lane or {}
    l1_pts = fl_dict.get("lane1_px") or []
    l2_pts = fl_dict.get("lane2_px") or []
    vl2_pts = fl_dict.get("virtual_lane2_px") or []
    r_bound_pts = vl2_pts if len(vl2_pts) >= 5 else (l2_pts if len(l2_pts) >= 6 else None)

    is_vru = cls_low in {"person", "pedestrian", "rider", "bicycle", "motor", "motorcycle"}

    if not is_vru:
        if len(l1_pts) >= 6:
            xl_phys = _interp_x_px(l1_pts, y2_box)
            if xl_phys is not None and cx_box < (xl_phys - 8.0):
                return False
        if r_bound_pts:
            xr_phys = _interp_x_px(r_bound_pts, y2_box)
            if xr_phys is not None and cx_box > (xr_phys + 8.0):
                return False
    elif z_m > 12.0:
        if len(l1_pts) >= 6:
            xl_phys = _interp_x_px(l1_pts, y2_box)
            if xl_phys is not None and cx_box < (xl_phys - 14.0):
                return False
        if r_bound_pts:
            xr_phys = _interp_x_px(r_bound_pts, y2_box)
            if xr_phys is not None and cx_box > (xr_phys + 14.0):
                return False

    cb_list = fl_dict.get("center_bev_m")
    if cb_list and len(cb_list) >= 2:
        zs_cb = [float(p[1]) for p in cb_list]
        xs_cb = [float(p[0]) for p in cb_list]
        if z_m <= zs_cb[-1]:
            x_ego_at_z = float(np.interp(z_m, zs_cb, xs_cb))
        else:
            slope_end = (xs_cb[-1] - xs_cb[-2]) / max(0.20, zs_cb[-1] - zs_cb[-2])
            x_ego_at_z = xs_cb[-1] + slope_end * (z_m - zs_cb[-1])
    else:
        curv = curve_info or {}
        kappa_eff = float(curv.get("kappa_ema", 0.0) or 0.0)
        heading_eff = float(curv.get("heading_ema", 0.0) or 0.0)
        x_ego_at_z = heading_eff * z_m + 0.5 * kappa_eff * (z_m**2)

    x_rel_curve = x_obj - x_ego_at_z

    if is_vru:
        if z_m <= 12.0:
            if abs(x_obj) <= 1.50 and check_3point_ground_patch_in_lane(bbox, lane_l_px, lane_r_px, tolerance_px=18.0):
                return True
            if z_m <= 11.5 and abs(x_obj - cam_x_off) <= 1.45:
                xr_road = _interp_x_px(r_bound_pts, y2_box) if r_bound_pts else None
                xl_road = _interp_x_px(l1_pts, y2_box) if len(l1_pts) >= 4 else None
                in_road_r = True if xr_road is None else (cx_box <= xr_road + 14.0)
                in_road_l = True if xl_road is None else (cx_box >= xl_road - 14.0)
                if in_road_l and in_road_r:
                    return True
        v_lat = 0.0
        if tid is not None and prev_obj_lat_map is not None and tid in prev_obj_lat_map:
            v_lat = (x_obj - float(prev_obj_lat_map[tid])) / max(0.02, float(dt))
        approaching_center = (z_m <= 20.0) and ((x_rel_curve * v_lat) < -0.15)
        tol_px = 26.0 if approaching_center else 12.0
        lat_lim = 1.55 if approaching_center else 1.20
        if abs(x_rel_curve) > lat_lim:
            return False
        y_top_vru = min(p[1] for p in lane_l_px)
        if y2_box < (float(y_top_vru) - 8.0):
            return False
        return check_3point_ground_patch_in_lane(bbox, lane_l_px, lane_r_px, tolerance_px=tol_px)

    if x_rel_curve < -1.30 and v_rel < -(max(v_ego, 3.0) + 3.0):
        return False

    lat_gate_m = 1.40 if cls_low in {"truck", "bus"} else 1.20
    if abs(x_rel_curve) > lat_gate_m:
        return False

    y_top_corr = max(min(p[1] for p in lane_l_px), min(p[1] for p in lane_r_px))
    if y2_box < (float(y_top_corr) - 6.0):
        return False

    t_dir = str((curve_info or {}).get("turn_dir", "STRAIGHT"))
    k_abs = abs(float((curve_info or {}).get("kappa_ema", 0.0) or 0.0))
    if t_dir != "STRAIGHT" and k_abs >= 0.035 and z_m > 28.0:
        return False

    return check_3point_ground_patch_in_lane(bbox, lane_l_px, lane_r_px, tolerance_px=12.0)


__all__ = [
    "ALL_ROW_ANCHORS_Y",
    "AdaptiveLaneWidthEstimator",
    "GROUND_ROW_ANCHORS_Y",
    "LanePoint2D",
    "ObjectMaskedRoadGeometryAnalyzer",
    "PhaseAwareCorridorSmoother",
    "build_clothoid_five_lane_system",
    "build_virtual_lane2_from_depth",
    "check_3point_ground_patch_in_lane",
    "check_strict_ego_corridor_gating",
    "clamp_safety_corridor_with_parked_obstacles",
    "clean_and_filter_physical_lane",
    "decode_ufld_predictions_dict",
    "get_interp_x",
    "select_best_ego_lanes_from_dict",
]
