"""
Test script for Ego Corridor and UFLD-R18 Alignment:
1. 72 Row Anchors mathematical alignment and coplanarity
2. Window-averaged LDW calculation across 12 hood-adjacent rows
3. Ego Corridor generation without BBox lane mutation
4. Direct metric boundary classification for parked cars
"""
import sys
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
import numpy as np

# Camera intrinsics (KITTI benchmark)
img_w, img_h = 1242, 375
cu, cv = 609.5593, 172.8
fu = 721.5377
h_cam = 1.65

# Vehicle specs
VEHICLE_SPECS = {
    "sedan": {"width": 1.85, "corridor_w": 2.50},
    "suv_van": {"width": 2.00, "corridor_w": 2.70},
    "truck_bus": {"width": 2.50, "corridor_w": 3.20}
}
ACTIVE_SPEC = VEHICLE_SPECS["sedan"]
W_VEHICLE = ACTIVE_SPEC["width"]
W_CORRIDOR = ACTIVE_SPEC["corridor_w"]

# Official 72 row anchors of UFLDv2
r_anchors = np.linspace(1.0, 0.44, 72)

def generate_ego_corridor_72rows(cu=cu, cv=cv, fu=fu, h_cam=h_cam, w_corridor=W_CORRIDOR, img_w=img_w, img_h=img_h):
    """Sinh hành lang xe chủ (lane L, lane R) đối xứng quanh tim xe lane C trên đúng 72 row anchors."""
    w_half_m = w_corridor / 2.0
    lane_c = []
    lane_l = []
    lane_r = []
    
    for y in r_anchors:
        y_px = y * img_h
        dy_px = max(10.0, y_px - cv)
        # delta_px = (w_half_m * dy_px) / h_cam
        delta_norm = (w_half_m * dy_px) / (h_cam * img_w)
        xc_norm = cu / float(img_w)
        
        xl_norm = float(np.clip(xc_norm - delta_norm, 0.0, 1.0))
        xr_norm = float(np.clip(xc_norm + delta_norm, 0.0, 1.0))
        
        lane_c.append([float(xc_norm), float(y)])
        lane_l.append([xl_norm, float(y)])
        lane_r.append([xr_norm, float(y)])
        
    return lane_l, lane_r, lane_c

def compute_windowed_lateral_offset(lane_l, lane_r, cu=cu, cv=cv, h_cam=h_cam, img_w=img_w, img_h=img_h, w_vehicle=W_VEHICLE, window_size=12):
    """Tính cự ly lệch tâm và phán quyết LDW trung bình qua cửa sổ trượt 12 hàng neo gần xe nhất."""
    if not lane_l or not lane_r:
        return 0.0, 99.0, "standby"
        
    # Lấy window_size hàng neo đầu tiên (gần nắp capo nhất: y in [0.75, 1.0])
    pts_l = lane_l[:window_size]
    pts_r = lane_r[:window_size]
    
    dist_l_list = []
    dist_r_list = []
    
    for pl, pr in zip(pts_l, pts_r):
        y = pl[1]
        y_px = y * img_h
        dy_px = max(10.0, y_px - cv)
        
        xl_px = pl[0] * img_w
        xr_px = pr[0] * img_w
        
        dist_l_m = ((cu - xl_px) * h_cam) / dy_px
        dist_r_m = ((xr_px - cu) * h_cam) / dy_px
        
        dist_l_list.append(dist_l_m)
        dist_r_list.append(dist_r_m)
        
    mean_dist_l = float(np.mean(dist_l_list))
    mean_dist_r = float(np.mean(dist_r_list))
    
    d_offset = (mean_dist_r - mean_dist_l) / 2.0
    w_safe = w_vehicle / 2.0
    
    # Cảnh báo theo khoảng cách từ thân xe đến vạch
    clearance_l = mean_dist_l - w_safe
    clearance_r = mean_dist_r - w_safe
    min_clearance = min(clearance_l, clearance_r)
    
    if clearance_l < 0.15:
        ldw_status = "warning_left"
    elif clearance_r < 0.15:
        ldw_status = "warning_right"
    elif min_clearance < 0.30:
        ldw_status = "caution"
    else:
        ldw_status = "safe"
        
    return round(d_offset, 3), round(min_clearance, 3), ldw_status

# -------------------------------------------------------------
# RUN TESTS
# -------------------------------------------------------------
print("=============================================================")
print("🧪 KIỂM THỬ ĐỒNG BỘ HÀNH LANG XE CHỦ VỚI 72 ROW ANCHORS UFLDV2")
print("=============================================================")

# 1. Test 72 Row Anchors Generation
l_l, l_r, l_c = generate_ego_corridor_72rows()
assert len(l_l) == 72 and len(l_r) == 72 and len(l_c) == 72, "Must have exactly 72 points"
print(f"✅ Sinh hành lang 72 rows thành công! y_range=[{l_l[0][1]:.2f}, {l_l[-1][1]:.2f}]")

# Check width at hood (y=1.0) and horizon (y=0.44)
hood_w_px = (l_r[0][0] - l_l[0][0]) * img_w
horiz_w_px = (l_r[-1][0] - l_l[-1][0]) * img_w
dy_hood = 1.0 * img_h - cv
w_hood_m = (hood_w_px * h_cam) / dy_hood
print(f"  Chiều rộng tại nắp capo: {w_hood_m:.2f}m (chuẩn {W_CORRIDOR:.2f}m, pixel={hood_w_px:.1f}px)")
assert abs(w_hood_m - W_CORRIDOR) < 0.05, f"Width mismatch: {w_hood_m} vs {W_CORRIDOR}"

# 2. Test Window-averaged LDW
d_off, min_clr, status = compute_windowed_lateral_offset(l_l, l_r)
print(f"✅ Window-averaged LDW (giữa làn): d_offset={d_off:.3f}m, clearance={min_clr:.3f}m, status={status}")
assert abs(d_off) < 0.01 and status == "safe", "Centered corridor must be safe"

# Test shifted lane (vehicle near right line)
l_r_shifted = [[p[0] - 0.03, p[1]] for p in l_r]
d_off_s, min_clr_s, status_s = compute_windowed_lateral_offset(l_l, l_r_shifted)
print(f"✅ Window-averaged LDW (lệch phải): d_offset={d_off_s:.3f}m, clearance={min_clr_s:.3f}m, status={status_s}")
assert status_s in ["caution", "warning_right"], f"Should warn right, got {status_s}"

# 3. Test Hazard Detection for Car 325 intersecting lane R (Phương án 1 & 3)
car325_xmin = 646.81 / float(img_w) # 0.5208
car325_xmax = 769.92 / float(img_w) # 0.6199
car325_ymin = 174.24 / float(img_h) # 0.4646
car325_ymax = 271.21 / float(img_h) # 0.7232

# Vạch lane R giữ nguyên hình học thuần khiết từ lane C (KHÔNG BỊ BẺ CONG BỞI BBOX!)
# Thay vào đó, phát hiện xe 325 lấn vào mép phải hành lang (Hazard Straddle)
r_at_car_base = min(l_r, key=lambda p: abs(p[1] - car325_ymax))
print(f"✅ Vạch phải lane R tại đáy xe 325: x={r_at_car_base[0]:.4f} ({r_at_car_base[0]*img_w:.1f}px) vs car325_xmin={car325_xmin:.4f} ({car325_xmin*img_w:.1f}px)")

is_straddling = (car325_xmin <= r_at_car_base[0] <= car325_xmax)
print(f"✅ Phán quyết vật cản lấn làn (Phương án 1 & 3): is_straddling={is_straddling}")
assert is_straddling, "Car 325 overlaps lane R, should be correctly detected as hazard straddling boundary"
print("🎉 TOÀN BỘ CÁC BÀI TEST TOÁN HỌC & ĐỒNG BỘ 72 ROWS ĐỀU ĐẠT 100%!")
print("=============================================================")
