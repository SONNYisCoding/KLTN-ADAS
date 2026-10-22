import numpy as np

def pixel_to_ground_meter(x_norm, y_norm, img_w=1242, img_h=375, cu=609.5593, cv=172.8, h_cam=1.65):
    dy_horizon = max(10.0, y_norm * img_h - cv)
    dx_center = x_norm * img_w - cu
    return (dx_center * h_cam) / dy_horizon


def filter_spatial_lateral_drift(pts, img_w=1242, img_h=375, max_slope_ratio=0.85):
    if not pts or len(pts) < 2:
        return pts
    pts_sorted = sorted(pts, key=lambda p: p[1], reverse=True)
    cleaned = [list(pts_sorted[0])]
    for i in range(len(pts_sorted) - 1):
        x1, y1 = cleaned[-1]
        x2, y2 = pts_sorted[i + 1]
        dy_px = (y1 - y2) * img_h
        dx_px = (x2 - x1) * img_w
        max_dx_px = max(6.0, dy_px * max_slope_ratio)
        if abs(dx_px) > max_dx_px:
            sign = 1.0 if dx_px > 0 else -1.0
            x2_clamped = x1 + (sign * max_dx_px) / float(img_w)
            cleaned.append([float(np.clip(x2_clamped, 0.0, 1.0)), float(y2)])
        else:
            cleaned.append([float(x2), float(y2)])
    return cleaned


def smooth_lane_curve(pts, y_min_eval=0.48, num_points=24):
    if not pts or len(pts) < 2:
        return pts, 0.0
    pts_arr = np.array(pts, dtype=np.float32)
    y_vals = pts_arr[:, 1]
    x_vals = pts_arr[:, 0]
    y_top = max(y_min_eval, float(np.min(y_vals)))
    y_bot = min(1.0, float(np.max(y_vals)))
    y_targets = np.linspace(y_bot, y_top, num_points)
    a_coef = 0.0
    if len(pts) >= 3:
        try:
            poly = np.polyfit(y_vals, x_vals, 2)
            a_coef = float(poly[0])
            x_targets = np.polyval(poly, y_targets)
            return [[float(np.clip(x, 0.0, 1.0)), float(y)] for x, y in zip(x_targets, y_targets)], a_coef
        except Exception:
            pass
    x_targets = np.interp(y_targets, y_vals[::-1], x_vals[::-1])
    return [[float(np.clip(x, 0.0, 1.0)), float(y)] for x, y in zip(x_targets, y_targets)], a_coef


def score_lane_candidate(cleaned_pts, img_w=1242, img_h=375, cu=609.5593, cv=172.8, h_cam=1.65):
    if not cleaned_pts or len(cleaned_pts) < 4:
        return False, "unknown", 0.0, 0.0, []
    y_bot = cleaned_pts[0][1] * img_h
    y_top = cleaned_pts[-1][1] * img_h
    if (y_bot - y_top) < 40.0:
        return False, "unknown", 0.0, 0.0, []
    valid_pts = []
    x_phys_list = []
    dx_center_list = []
    for p in cleaned_pts:
        if (p[1] * img_h - cv) <= 15.0:
            continue
        x_m = pixel_to_ground_meter(p[0], p[1], img_w, img_h, cu, cv, h_cam)
        dx_c = p[0] * img_w - cu
        valid_pts.append(p)
        x_phys_list.append(x_m)
        dx_center_list.append(dx_c)
    if len(valid_pts) < 4:
        return False, "unknown", 0.0, 0.0, []
    num_left = sum(1 for dx in dx_center_list if dx < 0)
    side = "left" if num_left >= len(dx_center_list) / 2 else "right"
    x_bot_m = x_phys_list[0]
    if side == "left":
        if not (-2.8 <= x_bot_m <= -0.85):
            return False, side, 0.0, x_bot_m, []
    else:
        if not (0.85 <= x_bot_m <= 2.8):
            return False, side, 0.0, x_bot_m, []
    mono_score = sum(1 for i in range(len(dx_center_list) - 1) if abs(dx_center_list[i+1]) <= abs(dx_center_list[i]) + 8.0)
    mono_ratio = mono_score / max(1, len(dx_center_list) - 1)
    if mono_ratio < 0.65:
        return False, side, 0.0, x_bot_m, []
    x_std = float(np.std(x_phys_list))
    x_mean = float(np.mean(x_phys_list))
    if x_std > 0.70:
        return False, side, 0.0, x_bot_m, []
    dist_penalty = abs(abs(x_mean) - 1.75)
    score = (mono_ratio * 50.0) + max(0.0, 30.0 - x_std * 30.0) + max(0.0, 20.0 - dist_penalty * 10.0)
    return True, side, score, x_bot_m, valid_pts


def select_best_ego_lanes(raw_detected_lanes, img_w=1242, img_h=375, cu=609.5593, cv=172.8, h_cam=1.65):
    left_candidates = []
    right_candidates = []
    for l_pts in raw_detected_lanes:
        pts_norm = [[float(np.clip(p[0] / float(img_w), 0.0, 1.0)), float(np.clip(p[1] / float(img_h), 0.0, 1.0))] for p in l_pts]
        clean_pts = filter_spatial_lateral_drift(pts_norm, img_w=img_w, img_h=img_h)
        is_val, side, score, x_bot_m, val_pts = score_lane_candidate(clean_pts, img_w=img_w, img_h=img_h, cu=cu, cv=cv, h_cam=h_cam)
        if is_val:
            candidate = (score, x_bot_m, val_pts)
            if side == "left":
                left_candidates.append(candidate)
            else:
                right_candidates.append(candidate)
    best_left_cand = max(left_candidates, key=lambda c: c[0]) if left_candidates else None
    best_right_cand = max(right_candidates, key=lambda c: c[0]) if right_candidates else None
    best_left = best_left_cand[2] if best_left_cand else None
    best_right = best_right_cand[2] if best_right_cand else None
    x_bot_l = best_left_cand[1] if best_left_cand else None
    x_bot_r = best_right_cand[1] if best_right_cand else None
    if best_left and best_right:
        w_m = x_bot_r - x_bot_l
        if not (2.4 <= w_m <= 4.5):
            if best_left_cand[0] >= best_right_cand[0]:
                best_right, x_bot_r = None, None
            else:
                best_left, x_bot_l = None, None
    return best_left, best_right, x_bot_l, x_bot_r


def couple_and_synthesize_lanes(
    best_left, best_right, x_bot_l, x_bot_r,
    img_w=1242, img_h=375, cv=172.8, h_cam=1.65, w_lane_nom=3.5, y_min_eval=0.48
):
    if best_left and best_right:
        smooth_l, al = smooth_lane_curve(best_left, y_min_eval=y_min_eval)
        smooth_r, ar = smooth_lane_curve(best_right, y_min_eval=y_min_eval)
        meas_d = (x_bot_l + x_bot_r) / 2.0
        w_meas = x_bot_r - x_bot_l
        avg_a = (abs(al) + abs(ar)) / 2.0
        meas_r = round(float(min(500.0, max(50.0, 0.50 / max(0.0005, avg_a)))), 1)
        return smooth_l, smooth_r, True, "dual_deep_lanes", meas_d, w_meas, meas_r
    elif best_left and not best_right:
        smooth_l, al = smooth_lane_curve(best_left, y_min_eval=y_min_eval)
        virtual_r = []
        for p in smooth_l:
            dy = max(15.0, p[1] * img_h - cv)
            delta_px = (w_lane_nom / h_cam) * dy
            xr = p[0] + (delta_px / img_w)
            virtual_r.append([float(np.clip(xr, 0.0, 1.0)), float(p[1])])
        meas_d = x_bot_l + w_lane_nom / 2.0
        meas_r = round(float(min(500.0, max(50.0, 0.50 / max(0.0005, abs(al))))), 1)
        return smooth_l, virtual_r, True, "single_left_virtual_right", meas_d, w_lane_nom, meas_r
    elif best_right and not best_left:
        smooth_r, ar = smooth_lane_curve(best_right, y_min_eval=y_min_eval)
        virtual_l = []
        for p in smooth_r:
            dy = max(15.0, p[1] * img_h - cv)
            delta_px = (w_lane_nom / h_cam) * dy
            xl = p[0] - (delta_px / img_w)
            virtual_l.append([float(np.clip(xl, 0.0, 1.0)), float(p[1])])
        meas_d = x_bot_r - w_lane_nom / 2.0
        meas_r = round(float(min(500.0, max(50.0, 0.50 / max(0.0005, abs(ar))))), 1)
        return virtual_l, smooth_r, True, "single_right_virtual_left", meas_d, w_lane_nom, meas_r
    else:
        return None, None, False, "unmarked", None, w_lane_nom, 500.0

print("Refactored DRY functions compiled successfully!")
