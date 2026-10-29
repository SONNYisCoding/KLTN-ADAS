# Scratch script to test the pure 5-lane architecture for Cell 6 & Cell 7
import numpy as np
import cv2
import json
from dataclasses import dataclass
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path

# Camera & vehicle parameters
W_ORIG, H_ORIG = 1242, 375
FU_CAM, FV_CAM = 721.5377, 721.5377
CU_CAM, CV_CAM = 609.5593, 172.8540
H_CAM = 1.65
CV_EFFECTIVE = CV_CAM
Y_TOP_CUTOFF_PX = 215.0

W_VEHICLE = 1.85
SAFE_CLEARANCE = 0.175
W_SAFE_CORRIDOR = W_VEHICLE + 2.0 * SAFE_CLEARANCE # 2.20 m

# 72 Canonical row anchors from CULane UFLDv2
CANONICAL_ROW_ANCHORS_Y = np.linspace(0.42, 1.0, 72)
GROUND_ROW_INDICES = [i for i, y in enumerate(CANONICAL_ROW_ANCHORS_Y) if y * H_ORIG >= (Y_TOP_CUTOFF_PX - 1.0)] # 19..71 (53 anchors)
TANGENT_ROW_INDICES = [i for i in GROUND_ROW_INDICES if i >= 46] # 46..71 (26 anchors, 3.5m)
FAR_ROW_INDICES = [i for i in GROUND_ROW_INDICES if i < 46]     # 19..45 (27 anchors, lookahead)

print(f"Lưới neo chuẩn tắc: {len(CANONICAL_ROW_ANCHORS_Y)} hàng")
print(f"Hàng neo mặt đất (19..71): {len(GROUND_ROW_INDICES)} hàng")
print(f"Hàng neo tiếp tuyến thân xe (46..71): {len(TANGENT_ROW_INDICES)} hàng (3.5 mét)")
print(f"Hàng neo nhìn xa (19..45): {len(FAR_ROW_INDICES)} hàng")

@dataclass
class Point2D:
    x: float
    y: float

@dataclass
class FiveLaneSystem:
    lane_1: List[Point2D] # Vạch mặt đường thật bên trái (UFLD-R18)
    lane_2: List[Point2D] # Vạch mặt đường thật bên phải (UFLD-R18)
    lane_c: List[Point2D] # Trục tim xe chủ (Ego Centerline)
    lane_l: List[Point2D] # Biên an toàn thân xe bên trái (2.20m corridor)
    lane_r: List[Point2D] # Biên an toàn thân xe bên phải (2.20m corridor)
    ldw_status: str       # safe, warning_left, warning_right
    lateral_offset_m: float
    curvature_radius_m: float
    in_tangent_invasion_count: int

def build_five_lane_system(
    raw_lane1_pts: List[Point2D], # pts from UFLD-R18
    raw_lane2_pts: List[Point2D], # pts from UFLD-R18
    cu_px: float = CU_CAM,
    w_orig: int = W_ORIG,
    h_orig: int = H_ORIG,
    h_cam: float = H_CAM,
    cv_eff: float = CV_EFFECTIVE,
    w_safe_m: float = W_SAFE_CORRIDOR
) -> FiveLaneSystem:
    """Xây dựng hoàn chỉnh Hệ thống 5 Làn:
    - Lane 1 & Lane 2: Vạch mặt đường thật được nội suy trên 53 hàng neo mặt đất Idx 19..71.
    - Lane C: Trục tim xe chủ (thẳng tắp trong dải Idx 46..71, sau đó uốn cong theo Lane 1 & 2 ở Idx 19..45).
    - Lane L & Lane R: Biên an toàn thân xe tịnh tiến cố định W_safe / 2 = 1.10m từ Lane C.
    - Phán quyết LDW Gated Near-Zone: Chỉ kiểm tra xâm lấn trong dải tiếp tuyến 3.5m (Idx 46..71).
    """
    center_cam_norm = cu_px / float(w_orig)
    
    # 1. Nội suy Lane 1 và Lane 2 trên đúng 53 hàng neo mặt đất
    def resample_to_ground_anchors(pts: List[Point2D], fallback_x_norm: float) -> Dict[int, Point2D]:
        res = {}
        if not pts:
            for idx in GROUND_ROW_INDICES:
                res[idx] = Point2D(x=fallback_x_norm, y=float(CANONICAL_ROW_ANCHORS_Y[idx]))
            return res
        
        pts_sorted = sorted(pts, key=lambda p: p.y)
        xs = [p.x for p in pts_sorted]
        ys = [p.y for p in pts_sorted]
        
        for idx in GROUND_ROW_INDICES:
            target_y = float(CANONICAL_ROW_ANCHORS_Y[idx])
            interp_x = float(np.interp(target_y, ys, xs))
            interp_x = float(np.clip(interp_x, 0.0, 1.0))
            res[idx] = Point2D(x=interp_x, y=target_y)
        return res

    dict_l1 = resample_to_ground_anchors(raw_lane1_pts, fallback_x_norm=center_cam_norm - 0.15)
    dict_l2 = resample_to_ground_anchors(raw_lane2_pts, fallback_x_norm=center_cam_norm + 0.15)

    # 2. Xây dựng Lane C (Trục tim xe chủ)
    # Tại đoạn tiếp tuyến thân xe (Idx 46..71, tức 3.5m trước mũi xe):
    # Khóa thẳng tắp theo phương song song với trục camera center_cam_norm
    dict_lc = {}
    for idx in TANGENT_ROW_INDICES: # 46..71
        dict_lc[idx] = Point2D(x=center_cam_norm, y=float(CANONICAL_ROW_ANCHORS_Y[idx]))
        
    # Tại đoạn nhìn xa (Idx 19..45):
    # Chuyển tiếp mượt mà từ trục camera hướng về tâm giữa của Lane 1 và Lane 2
    # Sử dụng trọng số chuyển tiếp alpha từ 0.0 (tại Idx 46) đến 1.0 (tại Idx 19)
    num_far = len(FAR_ROW_INDICES)
    for step, idx in enumerate(reversed(FAR_ROW_INDICES)): # từ Idx 45 về 19
        alpha = float(step + 1) / float(num_far + 1)
        # Sử dụng hàm chuyển tiếp mượt mà Smoothstep: 3*alpha^2 - 2*alpha^3
        smooth_alpha = 3.0 * (alpha ** 2) - 2.0 * (alpha ** 3)
        road_mid_x = (dict_l1[idx].x + dict_l2[idx].x) / 2.0
        c_x = (1.0 - smooth_alpha) * center_cam_norm + smooth_alpha * road_mid_x
        dict_lc[idx] = Point2D(x=float(np.clip(c_x, 0.0, 1.0)), y=float(CANONICAL_ROW_ANCHORS_Y[idx]))

    # 3. Xây dựng Lane L và Lane R (Hành lang an toàn thân xe rộng cố định 2.20 mét)
    dict_ll = {}
    dict_lr = {}
    for idx in GROUND_ROW_INDICES:
        y_val = float(CANONICAL_ROW_ANCHORS_Y[idx])
        y_px = y_val * float(h_orig)
        dy_eff = max(5.0, y_px - cv_eff)
        # Bề rộng an toàn quy đổi ra pixel tại cao độ này theo phối cảnh
        w_safe_px = (w_safe_m / h_cam) * dy_eff
        half_w_safe_norm = (w_safe_px / 2.0) / float(w_orig)
        
        c_x = dict_lc[idx].x
        l_x = float(np.clip(c_x - half_w_safe_norm, 0.0, 1.0))
        r_x = float(np.clip(c_x + half_w_safe_norm, 0.0, 1.0))
        
        dict_ll[idx] = Point2D(x=l_x, y=y_val)
        dict_lr[idx] = Point2D(x=r_x, y=y_val)

    # 4. Phán quyết LDW Gated Near-Zone (Chỉ kiểm tra xâm lấn trong dải tiếp tuyến 3.5m Idx 46..71)
    # Lấn trái: Lane 1 mặt đường thật chạm hoặc vượt qua vạch an toàn Lane L (dict_l1[idx].x >= dict_ll[idx].x)
    # Lấn phải: Lane 2 mặt đường thật chạm hoặc vượt qua vạch an toàn Lane R (dict_l2[idx].x <= dict_lr[idx].x)
    in_tangent_left_invasions = 0
    in_tangent_right_invasions = 0
    
    for idx in TANGENT_ROW_INDICES:
        # Khoảng cách vi phạm: nếu Lane 1 thật lấn sang bên phải của Lane L
        if dict_l1[idx].x >= (dict_ll[idx].x - 0.005): # có biên dung sai nhỏ 0.5%
            in_tangent_left_invasions += 1
        # Nếu Lane 2 thật lấn sang bên trái của Lane R
        if dict_l2[idx].x <= (dict_lr[idx].x + 0.005):
            in_tangent_right_invasions += 1
            
    ldw_status = "safe"
    if in_tangent_left_invasions >= 4: # ít nhất 4 hàng neo liên tiếp bị xâm lấn trong dải 3.5m
        ldw_status = "warning_left"
    elif in_tangent_right_invasions >= 4:
        ldw_status = "warning_right"

    # Tính độ lệch ngang lateral_offset tại nắp ca-pô (Idx 71)
    road_mid_hood_x = (dict_l1[71].x + dict_l2[71].x) / 2.0
    dx_hood_norm = dict_lc[71].x - road_mid_hood_x
    dy_hood_px = CANONICAL_ROW_ANCHORS_Y[71] * float(h_orig) - cv_eff
    lateral_offset_m = float((dx_hood_norm * float(w_orig) * h_cam) / max(5.0, dy_hood_px))

    # Tính bán kính cong r_curve qua 3 điểm đặc trưng của Lane C
    r_curve = 500.0
    pts_c_arr = np.array([[dict_lc[i].x * float(w_orig), dict_lc[i].y * float(h_orig)] for i in GROUND_ROW_INDICES])
    if len(pts_c_arr) >= 3:
        try:
            poly = np.polyfit(pts_c_arr[:, 1], pts_c_arr[:, 0], 2)
            a_phys = float(poly[0]) * (float(w_orig) / float(h_orig ** 2))
            r_curve = float(min(500.0, max(50.0, 0.50 / max(0.0005, abs(a_phys)))))
        except Exception:
            r_curve = 500.0

    return FiveLaneSystem(
        lane_1=[dict_l1[i] for i in GROUND_ROW_INDICES],
        lane_2=[dict_l2[i] for i in GROUND_ROW_INDICES],
        lane_c=[dict_lc[i] for i in GROUND_ROW_INDICES],
        lane_l=[dict_ll[i] for i in GROUND_ROW_INDICES],
        lane_r=[dict_lr[i] for i in GROUND_ROW_INDICES],
        ldw_status=ldw_status,
        lateral_offset_m=round(lateral_offset_m, 3),
        curvature_radius_m=round(r_curve, 1),
        in_tangent_invasion_count=max(in_tangent_left_invasions, in_tangent_right_invasions)
    )

# Test execution with mock lane points
mock_l1 = [Point2D(0.35, 1.0), Point2D(0.48, 0.575)]
mock_l2 = [Point2D(0.65, 1.0), Point2D(0.54, 0.575)]
system = build_five_lane_system(mock_l1, mock_l2)
print(f"Build thành công FiveLaneSystem:")
print(f"  - Lane 1 length: {len(system.lane_1)} (Idx 19..71)")
print(f"  - Lane 2 length: {len(system.lane_2)} (Idx 19..71)")
print(f"  - Lane C length: {len(system.lane_c)} (Idx 19..71)")
print(f"  - Lane L length: {len(system.lane_l)} (Idx 19..71)")
print(f"  - Lane R length: {len(system.lane_r)} (Idx 19..71)")
print(f"  - LDW Status: {system.ldw_status}")
print(f"  - Lateral Offset: {system.lateral_offset_m} m")
print(f"  - Curvature Radius: {system.curvature_radius_m} m")
print(f"  - Lane C at Hood (Idx 71): x={system.lane_c[-1].x:.4f}, y={system.lane_c[-1].y:.4f}")
print(f"  - Lane C at Tangent End (Idx 46): x={system.lane_c[46-19].x:.4f}, y={system.lane_c[46-19].y:.4f}")
print(f"  - Lane C at Horizon (Idx 19): x={system.lane_c[0].x:.4f}, y={system.lane_c[0].y:.4f}")
