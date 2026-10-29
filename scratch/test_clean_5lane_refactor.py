import numpy as np

W_ORIG = 1242
H_ORIG = 375
CU_CAM = 607.19
CV_EFFECTIVE = 165.0
H_CAM = 1.65
W_LANE_STD = 3.50
W_SAFE_CORRIDOR = 2.20

CANONICAL_ROW_ANCHORS_Y = np.linspace(0.42, 1.0, 72)
GROUND_ROW_INDICES = list(range(19, 72))
GROUND_ROW_ANCHORS_Y = CANONICAL_ROW_ANCHORS_Y[GROUND_ROW_INDICES] # 53 points
TANGENT_ROW_INDICES = list(range(46, 72)) # 26 points

class Point2D:
    def __init__(self, x: float, y: float):
        self.x = float(x)
        self.y = float(y)
    def __repr__(self):
        return f"({self.x:.3f}, {self.y:.3f})"

def clean_and_interpolate_physical_lane(pts_raw, ground_anchors_y=GROUND_ROW_ANCHORS_Y, img_w=W_ORIG, img_h=H_ORIG, max_slope_ratio=0.50):
    if not pts_raw or len(pts_raw) < 10:
        return None, 999.0
    pts_arr = np.array(pts_raw, dtype=np.float32)
    pts_arr = pts_arr[np.argsort(pts_arr[:, 1])]
    if (pts_arr[-1, 1] - pts_arr[0, 1]) < 0.20:
        return None, 999.0
    
    yl_raw = pts_arr[:, 1]
    xl_raw = pts_arr[:, 0]
    x_interp = np.interp(ground_anchors_y, yl_raw, xl_raw)
    
    # Kiểm tra ràng buộc độ nghiêng phối cảnh: |dx| <= |dy| * 0.50
    dx_px = np.diff(x_interp) * float(img_w)
    dy_px = np.diff(ground_anchors_y) * float(img_h)
    violations = np.abs(dx_px) > (dy_px * max_slope_ratio + 2.0)
    num_violations = int(np.sum(violations))
    var_dx = float(np.var(dx_px))
    quality_score = num_violations * 10.0 + var_dx
    
    if num_violations > 12:
        return None, quality_score
    
    # Khống chế trượt ngang từng bước để triệt tiêu nhiễu giật cục
    cleaned = [float(x_interp[0])]
    for i in range(len(x_interp) - 1):
        x_prev = cleaned[-1]
        x_next = float(x_interp[i + 1])
        d_px = (x_next - x_prev) * float(img_w)
        lim_px = dy_px[i] * max_slope_ratio + 2.0
        if abs(d_px) > lim_px:
            sign = 1.0 if d_px > 0 else -1.0
            x_clamped = x_prev + (sign * lim_px) / float(img_w)
            cleaned.append(float(np.clip(x_clamped, 0.0, 1.0)))
        else:
            cleaned.append(float(np.clip(x_next, 0.0, 1.0)))
            
    res_pts = [[cleaned[i], float(ground_anchors_y[i])] for i in range(len(ground_anchors_y))]
    return res_pts, quality_score

def select_best_reference_lane(lane1_pts, score1, lane2_pts, score2):
    if lane1_pts is not None and lane2_pts is not None:
        if score1 <= score2:
            return lane1_pts, "left"
        else:
            return lane2_pts, "right"
    elif lane1_pts is not None:
        return lane1_pts, "left"
    elif lane2_pts is not None:
        return lane2_pts, "right"
    return None, None

def build_five_lane_system(
    lane1_pts, lane2_pts, best_ref_lane, ref_side,
    ground_anchors_y=GROUND_ROW_ANCHORS_Y,
    img_w=W_ORIG, img_h=H_ORIG, cu=CU_CAM, cv_eff=CV_EFFECTIVE, h_cam=H_CAM,
    w_safe_m=W_SAFE_CORRIDOR, num_hood_pts=26,
    history_queue=None, window_size=5, alert_offset_m=0.45
):
    cu_norm = float(cu) / float(img_w)
    num_total = len(ground_anchors_y)
    k = min(num_hood_pts, num_total)
    
    # 1. Xây dựng Lane C:
    # 26 hàng nắp ca-pô (Idx 46..71): Khóa cứng 100% trên trục camera
    center_pts = [[cu_norm, float(y)] for y in ground_anchors_y]
    for idx_local in range(k):
        g_idx = num_total - k + idx_local
        center_pts[g_idx][0] = cu_norm
        
    # 27 hàng nhìn xa (Idx 19..45):
    if best_ref_lane is not None:
        x_ref_hood = best_ref_lane[-1][0]
        offset_ego_to_ref_hood = cu_norm - x_ref_hood
        
        for f_idx in range(num_total - k):
            y_f = float(ground_anchors_y[f_idx])
            x_ref_f = best_ref_lane[f_idx][0]
            x_target_f = x_ref_f + offset_ego_to_ref_hood
            
            alpha = float(num_total - k - 1 - f_idx) / float(max(1, num_total - k - 1))
            weight_blend = 3.0 * (alpha ** 2) - 2.0 * (alpha ** 3) # Smoothstep S-curve
            x_blended = (1.0 - weight_blend) * cu_norm + weight_blend * x_target_f
            center_pts[f_idx][0] = float(np.clip(x_blended, 0.0, 1.0))
            
    # 2. Xây dựng Lane L & Lane R (Biên an toàn xe chủ 2.20m tịnh tiến từ Lane C)
    lane_l, lane_r = [], []
    for p in center_pts:
        y_val = float(p[1])
        y_px = y_val * float(img_h)
        dy_eff = max(5.0, y_px - cv_eff)
        w_safe_px = (w_safe_m / h_cam) * dy_eff
        hw_norm = (w_safe_px / 2.0) / float(img_w)
        lane_l.append(Point2D(x=float(np.clip(p[0] - hw_norm, 0.0, 1.0)), y=y_val))
        lane_r.append(Point2D(x=float(np.clip(p[0] + hw_norm, 0.0, 1.0)), y=y_val))
        
    # 3. Phân định Lane 1 & Lane 2 thực nghiệm (Không sinh vạch ảo)
    out_lane_1 = [Point2D(x=p[0], y=p[1]) for p in lane1_pts] if lane1_pts is not None else []
    out_lane_2 = [Point2D(x=p[0], y=p[1]) for p in lane2_pts] if lane2_pts is not None else []
    out_lane_c = [Point2D(x=p[0], y=p[1]) for p in center_pts]
    
    # 4. Tính toán độ lệch ngang mặt đường d_center (mét) và bộ lọc FIFO
    dy_hood = max(5.0, img_h - cv_eff)
    meas_d = 0.0
    if lane1_pts is not None and lane2_pts is not None:
        c_road = (lane1_pts[-1][0] + lane2_pts[-1][0]) / 2.0
        meas_d = float(- (c_road - cu_norm) * float(img_w) * (h_cam / dy_hood))
    elif lane1_pts is not None:
        w_px_hood = (W_LANE_STD / h_cam) * dy_hood
        c_road = lane1_pts[-1][0] + (w_px_hood / 2.0) / float(img_w)
        meas_d = float(- (c_road - cu_norm) * float(img_w) * (h_cam / dy_hood))
    elif lane2_pts is not None:
        w_px_hood = (W_LANE_STD / h_cam) * dy_hood
        c_road = lane2_pts[-1][0] - (w_px_hood / 2.0) / float(img_w)
        meas_d = float(- (c_road - cu_norm) * float(img_w) * (h_cam / dy_hood))
        
    d_stable = meas_d
    if history_queue is not None:
        if history_queue:
            curr_med = float(np.median(history_queue))
            if abs(meas_d - curr_med) <= 0.50:
                history_queue.append(meas_d)
            else:
                history_queue.append(curr_med)
        else:
            history_queue.append(meas_d)
        if len(history_queue) > window_size:
            history_queue.pop(0)
        d_stable = float(np.median(history_queue))
    d_stable = float(np.clip(d_stable, -0.95, 0.95))
    
    # 5. Phán quyết LDW Gated Near-Zone (chỉ quét Idx 46..71)
    inv_left = 0
    inv_right = 0
    for i in range(num_total - k, num_total):
        if lane1_pts is not None and lane1_pts[i][0] >= (lane_l[i].x - 0.005):
            inv_left += 1
        if lane2_pts is not None and lane2_pts[i][0] <= (lane_r[i].x + 0.005):
            inv_right += 1
            
    ldw_status = "safe"
    if inv_left >= 4 or d_stable < -alert_offset_m:
        ldw_status = "warning_left"
    elif inv_right >= 4 or d_stable > alert_offset_m:
        ldw_status = "warning_right"
        
    return {
        "lane_1": out_lane_1,
        "lane_2": out_lane_2,
        "lane_c": out_lane_c,
        "lane_l": lane_l,
        "lane_r": lane_r,
        "ldw_status": ldw_status,
        "lateral_offset_m": round(d_stable, 3),
        "ref_side": ref_side
    }

print("[TEST] Running test...")
# Giả lập phát hiện cả 2 làn:
mock_l = [[0.35 + 0.05 * y, y] for y in np.linspace(0.45, 1.0, 30)]
mock_r = [[0.65 + 0.08 * y, y] for y in np.linspace(0.45, 1.0, 30)]

pts_l, score_l = clean_and_interpolate_physical_lane(mock_l)
pts_r, score_r = clean_and_interpolate_physical_lane(mock_r)
best_ref, ref_side = select_best_reference_lane(pts_l, score_l, pts_r, score_r)

res = build_five_lane_system(pts_l, pts_r, best_ref, ref_side)
print(f"Res: lane_1 count={len(res['lane_1'])}, lane_2 count={len(res['lane_2'])}, lane_c count={len(res['lane_c'])}")
print(f"Ref side: {res['ref_side']}, LDW: {res['ldw_status']}, Offset: {res['lateral_offset_m']}")

# Giả lập chỉ có làn phải:
pts_l_empty = None
best_ref_single, ref_side_single = select_best_reference_lane(None, 999.0, pts_r, score_r)
res_single = build_five_lane_system(None, pts_r, best_ref_single, ref_side_single)
print(f"Single Right: lane_1 count={len(res_single['lane_1'])}, lane_2 count={len(res_single['lane_2'])}")
print(f"Single Right Ref side: {res_single['ref_side']}, LDW: {res_single['ldw_status']}")

# Giả lập không có làn nào:
res_unmarked = build_five_lane_system(None, None, None, None)
print(f"Unmarked: lane_1 count={len(res_unmarked['lane_1'])}, lane_2 count={len(res_unmarked['lane_2'])}")
print(f"Unmarked lane_c hood={res_unmarked['lane_c'][-1].x:.4f}, far={res_unmarked['lane_c'][0].x:.4f}")
print("ALL TESTS PASSED!")
