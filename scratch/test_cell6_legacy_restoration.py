import sys
import numpy as np
import cv2

# Test geometry and interpolation
W_ORIG = 1242
H_ORIG = 375
FU_CAM = 721.5377
FV_CAM = 721.5377
CU_CAM = 609.5593
CV_CAM = 172.8540
H_CAM = 1.65
CV_EFFECTIVE = CV_CAM
Y_TOP_CUTOFF_PX = 215.0
W_LANE_STD = 3.50
W_VEHICLE = 1.85
SAFE_CLEARANCE = 0.175
W_SAFE_CORRIDOR = 2.20
Y_EVAL_NORM = (375 - 30) / 375.0

CANONICAL_ROW_ANCHORS_Y = np.linspace(0.42, 1.0, 72)
GROUND_ROW_INDICES = [i for i, y_val in enumerate(CANONICAL_ROW_ANCHORS_Y) if (y_val * H_ORIG) >= (Y_TOP_CUTOFF_PX - 1.0)]
GROUND_ROW_ANCHORS_Y = CANONICAL_ROW_ANCHORS_Y[GROUND_ROW_INDICES]

def pixel_to_ground_meter(x_norm, y_norm, img_w=W_ORIG, img_h=H_ORIG, cu=CU_CAM, cv=CV_CAM, h_cam=H_CAM):
    dy_horizon = max(5.0, y_norm * img_h - cv)
    dx_center = x_norm * img_w - cu
    return (dx_center * h_cam) / dy_horizon

def canonical_pixel_lane_width(y_norm, img_h=H_ORIG, cv=CV_CAM, h_cam=H_CAM, w_lane=W_LANE_STD):
    dy = max(0.0, y_norm * img_h - cv)
    return (w_lane / h_cam) * dy

def filter_spatial_lateral_drift(pts, img_w=W_ORIG, img_h=H_ORIG, max_slope_ratio=0.85):
    if not pts or len(pts) < 2: return pts
    pts_sorted = sorted(pts, key=lambda p: p[1], reverse=False)
    cleaned = [list(pts_sorted[0])]
    for i in range(len(pts_sorted) - 1):
        x1, y1 = cleaned[-1]
        x2, y2 = pts_sorted[i + 1]
        dy_px = (y2 - y1) * img_h
        dx_px = (x2 - x1) * img_w
        max_dx_px = max(6.0, dy_px * max_slope_ratio)
        if abs(dx_px) > max_dx_px:
            sign = 1.0 if dx_px > 0 else -1.0
            x2_clamped = x1 + (sign * max_dx_px) / float(img_w)
            cleaned.append([float(np.clip(x2_clamped, 0.0, 1.0)), float(y2)])
        else:
            cleaned.append([float(x2), float(y2)])
    return cleaned

def get_interp_x(pts_list, target_y=Y_EVAL_NORM):
    if not pts_list: return 0.50
    pts_sorted = sorted(pts_list, key=lambda p: p[1])
    for k in range(len(pts_sorted) - 1):
        if pts_sorted[k][1] <= target_y <= pts_sorted[k+1][1]:
            dy = pts_sorted[k+1][1] - pts_sorted[k][1]
            if dy > 0:
                t = (target_y - pts_sorted[k][1]) / dy
                return float(pts_sorted[k][0] + t * (pts_sorted[k+1][0] - pts_sorted[k][0]))
    return float(pts_sorted[-1][0] if target_y >= pts_sorted[-1][1] else pts_sorted[0][0])

def smooth_lane_curve(pts, y_targets_norm=None, img_w=W_ORIG, img_h=H_ORIG):
    if not pts or len(pts) < 2: return pts, 500.0
    pts_arr = np.array(pts, dtype=np.float32)
    pts_arr = pts_arr[np.argsort(pts_arr[:, 1])]
    y_raw = pts_arr[:, 1]
    x_raw = pts_arr[:, 0]
    r_curve = 500.0
    poly = None
    if len(pts_arr) >= 3:
        try:
            poly = np.polyfit(y_raw, x_raw, 2)
            a_coef = float(poly[0])
            a_phys = a_coef * (img_w / float(img_h ** 2))
            r_curve = float(min(500.0, max(50.0, 0.50 / max(0.0005, abs(a_phys)))))
        except Exception:
            poly = None
            r_curve = 500.0
    if y_targets_norm is None:
        return [[float(np.clip(x, 0.0, 1.0)), float(y)] for x, y in zip(x_raw, y_raw)], r_curve
    resampled_pts = []
    for yt in y_targets_norm:
        yt_f = float(yt)
        if poly is not None:
            xt = float(poly[0] * (yt_f ** 2) + poly[1] * yt_f + poly[2])
        else:
            xt = float(np.interp(yt_f, y_raw, x_raw))
        resampled_pts.append([float(np.clip(xt, 0.0, 1.0)), yt_f])
    resampled_pts.sort(key=lambda p: p[1], reverse=False)
    return resampled_pts, r_curve

def smooth_and_finalize_lane_geometry(raw_left_53, raw_right_53, ground_anchors_y=GROUND_ROW_ANCHORS_Y, img_w=W_ORIG, img_h=H_ORIG):
    smooth_l, rl = smooth_lane_curve(raw_left_53, y_targets_norm=ground_anchors_y, img_w=img_w, img_h=img_h)
    smooth_r, rr = smooth_lane_curve(raw_right_53, y_targets_norm=ground_anchors_y, img_w=img_w, img_h=img_h)
    r_curve = round(float((rl + rr) / 2.0), 1)
    return smooth_l, smooth_r, r_curve

print("Helper functions defined successfully!")
