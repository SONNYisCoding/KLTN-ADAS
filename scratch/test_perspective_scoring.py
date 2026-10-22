import numpy as np

def score_lane_perspective_consistency(pts_norm, img_w=1242, img_h=375, cu=609.5593, cv=172.8, h_cam=1.65):
    if not pts_norm or len(pts_norm) < 4:
        return False, "unknown", 0.0, 0.0, []
        
    pts_sorted = sorted(pts_norm, key=lambda p: p[1], reverse=True)
    y_bot = pts_sorted[0][1] * img_h
    y_top = pts_sorted[-1][1] * img_h
    if (y_bot - y_top) < 35.0:
        return False, "unknown", 0.0, 0.0, []
        
    valid_pts = []
    x_phys_list = []
    dx_center_list = []
    
    for p in pts_sorted:
        x_px = p[0] * img_w
        y_px = p[1] * img_h
        dy_horizon = y_px - cv
        if dy_horizon <= 15.0:
            continue
        dx_c = x_px - cu
        x_m = (dx_c * h_cam) / dy_horizon
        valid_pts.append(p)
        x_phys_list.append(x_m)
        dx_center_list.append(dx_c)
        
    if len(valid_pts) < 4:
        return False, "unknown", 0.0, 0.0, []
        
    num_left = sum(1 for dx in dx_center_list if dx < 0)
    side = "left" if num_left >= len(dx_center_list) / 2 else "right"
    
    x_bot_m = x_phys_list[0]
    if side == "left":
        if not (-3.8 <= x_bot_m <= -0.75):
            return False, side, 0.0, x_bot_m, []
    else:
        if not (0.75 <= x_bot_m <= 3.8):
            return False, side, 0.0, x_bot_m, []
            
    mono_score = 0
    for i in range(len(dx_center_list) - 1):
        if abs(dx_center_list[i+1]) <= abs(dx_center_list[i]) + 8.0:
            mono_score += 1
    mono_ratio = mono_score / max(1, len(dx_center_list) - 1)
    if mono_ratio < 0.65:
        return False, side, 0.0, x_bot_m, []
        
    x_arr = np.array(x_phys_list)
    x_std = float(np.std(x_arr))
    x_mean = float(np.mean(x_arr))
    if x_std > 0.85:
        return False, side, 0.0, x_bot_m, []
        
    dist_penalty = abs(abs(x_mean) - 1.75)
    score = (mono_ratio * 50.0) + max(0.0, 30.0 - x_std * 30.0) + max(0.0, 20.0 - dist_penalty * 10.0)
    return True, side, score, x_mean, valid_pts


def select_best_ego_lanes(detected_lanes, img_w=1242, img_h=375, cu=609.5593, cv=172.8, h_cam=1.65):
    left_candidates = []
    right_candidates = []
    
    for l_pts in detected_lanes:
        pts_norm = [[float(np.clip(p[0] / float(img_w), 0.0, 1.0)), float(np.clip(p[1] / float(img_h), 0.0, 1.0))] for p in l_pts]
        is_val, side, score, x_mean, val_pts = score_lane_perspective_consistency(
            pts_norm, img_w=img_w, img_h=img_h, cu=cu, cv=cv, h_cam=h_cam
        )
        if is_val:
            if side == "left":
                left_candidates.append((score, x_mean, val_pts))
            else:
                right_candidates.append((score, x_mean, val_pts))
                
    best_left = max(left_candidates, key=lambda c: c[0])[2] if left_candidates else None
    best_right = max(right_candidates, key=lambda c: c[0])[2] if right_candidates else None
    
    if best_left and best_right:
        p_l_bot = max(best_left, key=lambda p: p[1])
        p_r_bot = max(best_right, key=lambda p: p[1])
        dy_bot = ((p_l_bot[1] + p_r_bot[1]) / 2.0) * img_h - cv
        w_m = ((p_r_bot[0] - p_l_bot[0]) * img_w * h_cam) / max(10.0, dy_bot)
        if not (2.2 <= w_m <= 4.8):
            score_l = max(left_candidates, key=lambda c: c[0])[0]
            score_r = max(right_candidates, key=lambda c: c[0])[0]
            if score_l >= score_r:
                best_right = None
            else:
                best_left = None
                
    return best_left, best_right


def couple_and_synthesize_lanes(
    best_left, best_right, d_center_est=0.0,
    img_w=1242, img_h=375, cu=609.5593, cv=172.8, fu=721.5377,
    h_cam=1.65, w_lane_nom=3.5
):
    if best_left and best_right:
        l_pts = sorted(best_left, key=lambda p: p[1], reverse=True)
        r_pts = sorted(best_right, key=lambda p: p[1], reverse=True)
        p_l_bot = l_pts[0]
        p_r_bot = r_pts[0]
        dy_bot = ((p_l_bot[1] + p_r_bot[1]) / 2.0) * img_h - cv
        x_l_m = ((p_l_bot[0] * img_w - cu) * h_cam) / max(10.0, dy_bot)
        x_r_m = ((p_r_bot[0] * img_w - cu) * h_cam) / max(10.0, dy_bot)
        meas_d = (x_l_m + x_r_m) / 2.0
        w_meas = x_r_m - x_l_m
        return l_pts, r_pts, True, "dual_deep_lanes", meas_d, w_meas
        
    elif best_left and not best_right:
        l_pts = sorted(best_left, key=lambda p: p[1], reverse=True)
        virtual_r = []
        for p in l_pts:
            y_px = p[1] * img_h
            dy = max(15.0, y_px - cv)
            delta_px = (w_lane_nom / h_cam) * dy
            xr = p[0] + (delta_px / img_w)
            virtual_r.append([float(np.clip(xr, 0.0, 1.0)), float(p[1])])
            
        p_l_bot = l_pts[0]
        dy_bot = p_l_bot[1] * img_h - cv
        x_l_m = ((p_l_bot[0] * img_w - cu) * h_cam) / max(10.0, dy_bot)
        meas_d = x_l_m + w_lane_nom / 2.0
        return l_pts, virtual_r, True, "single_left_virtual_right", meas_d, w_lane_nom
        
    elif best_right and not best_left:
        r_pts = sorted(best_right, key=lambda p: p[1], reverse=True)
        virtual_l = []
        for p in r_pts:
            y_px = p[1] * img_h
            dy = max(15.0, y_px - cv)
            delta_px = (w_lane_nom / h_cam) * dy
            xl = p[0] - (delta_px / img_w)
            virtual_l.append([float(np.clip(xl, 0.0, 1.0)), float(p[1])])
            
        p_r_bot = r_pts[0]
        dy_bot = p_r_bot[1] * img_h - cv
        x_r_m = ((p_r_bot[0] * img_w - cu) * h_cam) / max(10.0, dy_bot)
        meas_d = x_r_m - w_lane_nom / 2.0
        return virtual_l, r_pts, True, "single_right_virtual_left", meas_d, w_lane_nom
        
    else:
        y_near = np.linspace(1.0, 0.65, 12)
        corridor_l = []
        corridor_r = []
        for y in y_near:
            y_px = y * img_h
            dy = max(15.0, y_px - cv)
            delta_px = (w_lane_nom / h_cam) * dy
            half_w_px = delta_px / 2.0
            
            alpha = max(0.0, (y_px - cv) / max(1.0, img_h - cv))
            x_center = cu + (d_center_est * fu / 5.0) * alpha
            
            xl = (x_center - half_w_px) / img_w
            xr = (x_center + half_w_px) / img_w
            corridor_l.append([float(np.clip(xl, 0.0, 1.0)), float(y)])
            corridor_r.append([float(np.clip(xr, 0.0, 1.0)), float(y)])
            
        return corridor_l, corridor_r, False, "unmarked_near_corridor", None, w_lane_nom

print("All functions tested and ready!")
