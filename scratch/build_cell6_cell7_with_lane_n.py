import re
import ast
import json
from pathlib import Path

# Load current cell 6
with open("e:/KLTN-ADAS/scratch/cell_6_clean.py", "r", encoding="utf-8") as f:
    c6_text = f.read()

# Load current cell 7
with open("e:/KLTN-ADAS/scratch/cell_7_clean.py", "r", encoding="utf-8") as f:
    c7_text = f.read()

# -----------------------------------------------------------------------------
# 1. Update Cell 6 with Lane N / Lane R narrow corridor & obstacle clamping
# -----------------------------------------------------------------------------

# Add is_narrow_street to ExtendedLaneEstimate
old_dataclass = """@dataclass(frozen=True)
class ExtendedLaneEstimate(LaneEstimate):
    \"\"\"Bản ghi mở rộng của LaneEstimate tương thích 100% với Hợp đồng Contract v1.0.0,
    bổ sung các chỉ số động học LDW & độ trễ đo đạc mà không vi phạm tính bất biến.\"\"\"
    lateral_offset_meters: float = 0.0
    curvature_radius_m: float = 500.0
    time_to_lane_crossing_s: float = 99.0
    ldw_status: str = "safe"
    lane_latency_ms: float = 4.5"""

new_dataclass = """@dataclass(frozen=True)
class ExtendedLaneEstimate(LaneEstimate):
    \"\"\"Bản ghi mở rộng của LaneEstimate tương thích 100% với Hợp đồng Contract v1.0.0,
    bổ sung các chỉ số động học LDW & độ trễ đo đạc mà không vi phạm tính bất biến.\"\"\"
    lateral_offset_meters: float = 0.0
    curvature_radius_m: float = 500.0
    time_to_lane_crossing_s: float = 99.0
    ldw_status: str = "safe"
    lane_latency_ms: float = 4.5
    is_narrow_street: bool = False"""

c6_text = c6_text.replace(old_dataclass, new_dataclass)

# Add clamp_corridor_with_parked_obstacles before couple_and_synthesize_lanes_with_canonical_matrix
clamp_func_code = """def clamp_corridor_with_parked_obstacles(smooth_l, smooth_r, detections, img_w=W_KITTI, img_h=H_KITTI, cv=CV_KITTI, margin=0.015):
    \"\"\"Module 4.5: Kẹp Biên Thích Ứng Chướng Ngại Vật Dọc Đường (Obstacle-Aware Boundary Clamping):
    Phát hiện dãy xe ô tô đỗ bên lề (như Sequence 0000 xe ID:325, 620, 646) và kẹp cứng vạch Lane R / Lane L
    không bao giờ đâm xuyên qua thân xe đỗ, bảo toàn hành lang Lane N an toàn.\"\"\"
    if not detections or not smooth_l or not smooth_r:
        return smooth_l, smooth_r, False
        
    parked_left = []
    parked_right = []
    
    for d in detections:
        lbl = str(d.get("label", "")).lower()
        if lbl not in {"car", "truck", "van", "bus"}:
            continue
        bx = d.get("box", [])
        if len(bx) != 4:
            continue
        xmin, ymin, xmax, ymax = bx
        cx_norm = (xmin + xmax) / (2.0 * img_w)
        cy_norm = ymax / float(img_h)
        
        # Chỉ xét xe tiếp xúc mặt đường phía dưới đường chân trời
        if cy_norm < (cv / float(img_h) + 0.02):
            continue
            
        if cx_norm < 0.44:
            parked_left.append((xmin / float(img_w), xmax / float(img_w), ymin / float(img_h), cy_norm))
        elif cx_norm > 0.52:
            parked_right.append((xmin / float(img_w), xmax / float(img_w), ymin / float(img_h), cy_norm))
            
    is_narrow_street = (len(parked_left) >= 1 and len(parked_right) >= 1) or len(parked_right) >= 2
    
    clamped_l = []
    clamped_r = []
    
    for pl, pr in zip(smooth_l, smooth_r):
        xl, y = pl[0], pl[1]
        xr = pr[0]
        
        for p_xmin, p_xmax, p_ymin, p_ymax in parked_left:
            if p_ymin <= y <= p_ymax:
                xl = max(xl, p_xmax + margin)
                
        for p_xmin, p_xmax, p_ymin, p_ymax in parked_right:
            if p_ymin <= y <= p_ymax:
                xr = min(xr, p_xmin - margin)
                
        # Giữ khoảng cách tối thiểu giữa 2 biên
        if xr <= xl + 0.04:
            mid = (xl + xr) / 2.0
            xl = max(0.0, mid - 0.025)
            xr = min(1.0, mid + 0.025)
            
        clamped_l.append([float(np.clip(xl, 0.0, 1.0)), float(y)])
        clamped_r.append([float(np.clip(xr, 0.0, 1.0)), float(y)])
        
    return clamped_l, clamped_r, is_narrow_street


def couple_and_synthesize_lanes_with_canonical_matrix("""

c6_text = c6_text.replace("def couple_and_synthesize_lanes_with_canonical_matrix(", clamp_func_code)

# Update couple_and_synthesize_lanes_with_canonical_matrix signature and implementation
old_couple_header = """def couple_and_synthesize_lanes_with_canonical_matrix(
    best_left, best_right, x_bot_l, x_bot_r,
    img_w=W_KITTI, img_h=H_KITTI, cv=CV_KITTI, cu=CU_KITTI,
    h_cam=H_CAM_KITTI, w_lane_nom=W_LANE_STD
):"""

new_couple_header = """def couple_and_synthesize_lanes_with_canonical_matrix(
    best_left, best_right, x_bot_l, x_bot_r,
    img_w=W_KITTI, img_h=H_KITTI, cv=CV_KITTI, cu=CU_KITTI,
    h_cam=H_CAM_KITTI, w_lane_nom=W_LANE_STD,
    w_narrow=W_CORRIDOR_SEDAN, parked_detections=None
):"""

c6_text = c6_text.replace(old_couple_header, new_couple_header)

# Update return inside couple_and_synthesize_lanes_with_canonical_matrix to apply clamping
old_couple_body_end = """        meas_d = (x_bot_l + x_bot_r) / 2.0
        w_meas = x_bot_r - x_bot_l
        meas_r = round(float((rl + rr) / 2.0), 1)
        return smooth_l, smooth_r, True, "dual_deep_lanes", meas_d, w_meas, meas_r
        
    elif best_left and not best_right:
        smooth_l, rl = smooth_lane_curve(best_left, y_targets_norm=target_anchors, img_w=img_w, img_h=img_h)
        virtual_r = []
        for p in smooth_l:
            w_px = canonical_pixel_lane_width(p[1], img_h=img_h, cv=cv, h_cam=h_cam, w_lane=w_lane_nom)
            xr = p[0] + (w_px / float(img_w))
            virtual_r.append([float(np.clip(xr, 0.0, 1.0)), float(p[1])])
        meas_d = x_bot_l + w_lane_nom / 2.0
        meas_r = round(float(rl), 1)
        return smooth_l, virtual_r, True, "single_left_virtual_right", meas_d, w_lane_nom, meas_r
        
    elif best_right and not best_left:
        smooth_r, rr = smooth_lane_curve(best_right, y_targets_norm=target_anchors, img_w=img_w, img_h=img_h)
        virtual_l = []
        for p in smooth_r:
            w_px = canonical_pixel_lane_width(p[1], img_h=img_h, cv=cv, h_cam=h_cam, w_lane=w_lane_nom)
            xl = p[0] - (w_px / float(img_w))
            virtual_l.append([float(np.clip(xl, 0.0, 1.0)), float(p[1])])
        meas_d = x_bot_r - w_lane_nom / 2.0
        meas_r = round(float(rr), 1)
        return virtual_l, smooth_r, True, "single_right_virtual_left", meas_d, w_lane_nom, meas_r
        
    else:
        # Đường không vạch hoặc ngã tư: Trả về None để TemporalLaneTracker xử lý duy nhất 1 mối
        return None, None, False, "unmarked", None, w_lane_nom, 500.0"""

new_couple_body_end = """        meas_d = (x_bot_l + x_bot_r) / 2.0
        w_meas = x_bot_r - x_bot_l
        meas_r = round(float((rl + rr) / 2.0), 1)
        is_narrow = False
        if parked_detections:
            smooth_l, smooth_r, is_narrow = clamp_corridor_with_parked_obstacles(smooth_l, smooth_r, parked_detections, img_w, img_h, cv)
            if is_narrow: meas_r = 500.0
        return smooth_l, smooth_r, True, "dual_deep_lanes", meas_d, w_meas, meas_r, is_narrow
        
    elif best_left and not best_right:
        smooth_l, rl = smooth_lane_curve(best_left, y_targets_norm=target_anchors, img_w=img_w, img_h=img_h)
        virtual_r = []
        eff_w = w_narrow if (parked_detections and len(parked_detections) >= 2) else w_lane_nom
        for p in smooth_l:
            w_px = canonical_pixel_lane_width(p[1], img_h=img_h, cv=cv, h_cam=h_cam, w_lane=eff_w)
            xr = p[0] + (w_px / float(img_w))
            virtual_r.append([float(np.clip(xr, 0.0, 1.0)), float(p[1])])
        meas_d = x_bot_l + eff_w / 2.0
        meas_r = round(float(rl), 1)
        is_narrow = False
        if parked_detections:
            smooth_l, virtual_r, is_narrow = clamp_corridor_with_parked_obstacles(smooth_l, virtual_r, parked_detections, img_w, img_h, cv)
            if is_narrow: meas_r = 500.0
        return smooth_l, virtual_r, True, "single_left_virtual_right", meas_d, eff_w, meas_r, is_narrow
        
    elif best_right and not best_left:
        smooth_r, rr = smooth_lane_curve(best_right, y_targets_norm=target_anchors, img_w=img_w, img_h=img_h)
        virtual_l = []
        eff_w = w_narrow if (parked_detections and len(parked_detections) >= 2) else w_lane_nom
        for p in smooth_r:
            w_px = canonical_pixel_lane_width(p[1], img_h=img_h, cv=cv, h_cam=h_cam, w_lane=eff_w)
            xl = p[0] - (w_px / float(img_w))
            virtual_l.append([float(np.clip(xl, 0.0, 1.0)), float(p[1])])
        meas_d = x_bot_r - eff_w / 2.0
        meas_r = round(float(rr), 1)
        is_narrow = False
        if parked_detections:
            virtual_l, smooth_r, is_narrow = clamp_corridor_with_parked_obstacles(virtual_l, smooth_r, parked_detections, img_w, img_h, cv)
            if is_narrow: meas_r = 500.0
        return virtual_l, smooth_r, True, "single_right_virtual_left", meas_d, eff_w, meas_r, is_narrow
        
    else:
        # Đường không vạch hoặc ngã tư: Trả về None để TemporalLaneTracker xử lý duy nhất 1 mối
        return None, None, False, "unmarked", None, w_lane_nom, 500.0, False"""

c6_text = c6_text.replace(old_couple_body_end, new_couple_body_end)

# Update TemporalLaneTracker.update to accept is_narrow_street
old_tracker_update_header = """    def update(self, meas_left, meas_right, is_valid_detection, mode, meas_d_m, meas_w_m, meas_r_m, timestamp_s,
               img_w=W_KITTI, img_h=H_KITTI, cu=CU_KITTI, cv=CV_KITTI, fu=FU_KITTI, h_cam=H_CAM_KITTI):"""

new_tracker_update_header = """    def update(self, meas_left, meas_right, is_valid_detection, mode, meas_d_m, meas_w_m, meas_r_m, timestamp_s,
               img_w=W_KITTI, img_h=H_KITTI, cu=CU_KITTI, cv=CV_KITTI, fu=FU_KITTI, h_cam=H_CAM_KITTI, is_narrow_street=False):"""

c6_text = c6_text.replace(old_tracker_update_header, new_tracker_update_header)

old_tracker_update_body = """            self.curvature_r = 0.70 * self.curvature_r + 0.30 * meas_r_m
            self.curvature = 1.0 / max(1.0, self.curvature_r)"""

new_tracker_update_body = """            if is_narrow_street:
                self.curvature_r = 500.0
                self.curvature = 1.0 / 500.0
                self.w_lane = min(self.w_lane, 2.70)
            else:
                self.curvature_r = 0.70 * self.curvature_r + 0.30 * meas_r_m
                self.curvature = 1.0 / max(1.0, self.curvature_r)"""

c6_text = c6_text.replace(old_tracker_update_body, new_tracker_update_body)

# Update ActiveLaneAdapter._predict call to couple_and_synthesize_lanes_with_canonical_matrix
old_adapter_predict_block = """        # C. Ghép cặp & Khởi tạo Biên làn Ảo dựa trên Ma trận 72 Hàng neo chuẩn
        smooth_left, smooth_right, is_valid_lane, mode, meas_d_m, meas_w_m, meas_r_m = couple_and_synthesize_lanes_with_canonical_matrix(
            best_left=best_left, best_right=best_right,
            x_bot_l=x_bot_l, x_bot_r=x_bot_r,
            img_w=w, img_h=h, cv=CV_KITTI, cu=CU_KITTI,
            h_cam=H_CAM_KITTI, w_lane_nom=W_LANE_STD
        )

        # D. Cập nhật Bộ theo dõi Quán tính Thời gian Đa tầng
        final_l, final_r, effective_valid, current_mode, d_est, v_est, w_est, r_est = self.tracker.update(
            meas_left=smooth_left, meas_right=smooth_right,
            is_valid_detection=is_valid_lane, mode=mode,
            meas_d_m=meas_d_m, meas_w_m=meas_w_m, meas_r_m=meas_r_m,
            timestamp_s=timestamp_seconds,
            img_w=w, img_h=h, cu=CU_KITTI, cv=CV_KITTI, fu=FU_KITTI, h_cam=H_CAM_KITTI
        )"""

new_adapter_predict_block = """        # Trích xuất danh sách chướng ngại vật từ Phân hệ 1 để kẹp biên đường hẹp (TH-01)
        norm_k = frame_id if frame_id.startswith("000") else ("000" + str(frame_id))
        matched_item = tracking_trajectories_by_fid.get(norm_k, {}) if "tracking_trajectories_by_fid" in globals() else {}
        parked_dets = matched_item.get("detections", [])

        # C. Ghép cặp & Khởi tạo Biên làn Ảo (Lane R & Lane N) dựa trên Ma trận 72 Hàng neo chuẩn
        smooth_left, smooth_right, is_valid_lane, mode, meas_d_m, meas_w_m, meas_r_m, is_narrow = couple_and_synthesize_lanes_with_canonical_matrix(
            best_left=best_left, best_right=best_right,
            x_bot_l=x_bot_l, x_bot_r=x_bot_r,
            img_w=w, img_h=h, cv=CV_KITTI, cu=CU_KITTI,
            h_cam=H_CAM_KITTI, w_lane_nom=W_LANE_STD,
            w_narrow=W_CORRIDOR_SEDAN, parked_detections=parked_dets
        )

        # D. Cập nhật Bộ theo dõi Quán tính Thời gian Đa tầng (Khóa độ cong giả khi qua đường hẹp)
        final_l, final_r, effective_valid, current_mode, d_est, v_est, w_est, r_est = self.tracker.update(
            meas_left=smooth_left, meas_right=smooth_right,
            is_valid_detection=is_valid_lane, mode=mode,
            meas_d_m=meas_d_m, meas_w_m=meas_w_m, meas_r_m=meas_r_m,
            timestamp_s=timestamp_seconds,
            img_w=w, img_h=h, cu=CU_KITTI, cv=CV_KITTI, fu=FU_KITTI, h_cam=H_CAM_KITTI,
            is_narrow_street=is_narrow
        )"""

c6_text = c6_text.replace(old_adapter_predict_block, new_adapter_predict_block)

# Update center lane calculation & LanePolyline in ExtendedLaneEstimate
old_lane_est_block = """        left_pts = [LanePoint(float(np.clip(p[0], 0.0, 1.0)), float(np.clip(p[1], 0.0, 1.0))) for p in final_l]
        right_pts = [LanePoint(float(np.clip(p[0], 0.0, 1.0)), float(np.clip(p[1], 0.0, 1.0))) for p in final_r]

        # E. Tính toán TLC (Time-to-Lane-Crossing)
        dist_to_line = max(0.0, (w_est / 2.0 - 0.90) - abs(self.last_offset_m))
        if abs(v_est) > 0.02:
            self.last_tlc_s = round(float(dist_to_line / (abs(v_est) + 0.001)), 2)
        else:
            self.last_tlc_s = 99.0

        # F. Phán định trạng thái cảnh báo theo Chuẩn ISO 17361
        ldw_thresh = globals().get("LDW_ALERT_LATERAL_OFFSET_THRESHOLD", 0.45)
        if not effective_valid:
            # ISO 17361: Chế độ Standby khi qua giao lộ hoặc đường không có vạch sơn
            self.last_ldw_status = "standby"
        elif self.last_curvature_r < 120.0:
            self.last_ldw_status = "curve_warning"
        elif self.last_offset_m < -ldw_thresh or (self.last_tlc_s <= 1.0 and self.last_offset_m < 0):
            self.last_ldw_status = "warning_left"
        elif self.last_offset_m > ldw_thresh or (self.last_tlc_s <= 1.0 and self.last_offset_m > 0):
            self.last_ldw_status = "warning_right"
        elif abs(self.last_offset_m) > 0.25 or self.last_tlc_s < 2.5:
            self.last_ldw_status = "caution"
        else:
            self.last_ldw_status = "safe"

        lane_est = ExtendedLaneEstimate(
            left=tuple(left_pts), right=tuple(right_pts), confidence=0.94 if is_valid_lane else 0.70,
            polylines=(
                LanePolyline("left", tuple(left_pts), 0.94 if is_valid_lane else 0.70),
                LanePolyline("right", tuple(right_pts), 0.94 if is_valid_lane else 0.70)
            ),
            lateral_offset_meters=self.last_offset_m,
            curvature_radius_m=self.last_curvature_r,
            time_to_lane_crossing_s=self.last_tlc_s,
            ldw_status=self.last_ldw_status,
            lane_latency_ms=round(dt_inf, 2)
        )"""

new_lane_est_block = """        left_pts = [LanePoint(float(np.clip(p[0], 0.0, 1.0)), float(np.clip(p[1], 0.0, 1.0))) for p in final_l]
        right_pts = [LanePoint(float(np.clip(p[0], 0.0, 1.0)), float(np.clip(p[1], 0.0, 1.0))) for p in final_r]
        
        # Tạo đường tim xe Lane C chính xác từ cặp vạch lọt lòng
        center_pts = []
        if len(left_pts) == len(right_pts) and len(left_pts) > 0:
            center_pts = [LanePoint((pl.x + pr.x) / 2.0, pl.y) for pl, pr in zip(left_pts, right_pts)]

        # E. Tính toán TLC (Time-to-Lane-Crossing)
        dist_to_line = max(0.0, (w_est / 2.0 - 0.90) - abs(self.last_offset_m))
        if abs(v_est) > 0.02:
            self.last_tlc_s = round(float(dist_to_line / (abs(v_est) + 0.001)), 2)
        else:
            self.last_tlc_s = 99.0

        # F. Phán định trạng thái cảnh báo theo Chuẩn ISO 17361
        ldw_thresh = globals().get("LDW_ALERT_LATERAL_OFFSET_THRESHOLD", 0.45)
        if not effective_valid or is_narrow:
            # ISO 17361: Chế độ Standby khi qua giao lộ, đường mất vạch hoặc đường hẹp có xe đỗ
            self.last_ldw_status = "standby"
        elif self.last_curvature_r < 120.0 and not is_narrow:
            self.last_ldw_status = "curve_warning"
        elif self.last_offset_m < -ldw_thresh or (self.last_tlc_s <= 1.0 and self.last_offset_m < 0):
            self.last_ldw_status = "warning_left"
        elif self.last_offset_m > ldw_thresh or (self.last_tlc_s <= 1.0 and self.last_offset_m > 0):
            self.last_ldw_status = "warning_right"
        elif abs(self.last_offset_m) > 0.25 or self.last_tlc_s < 2.5:
            self.last_ldw_status = "caution"
        else:
            self.last_ldw_status = "safe"

        polylines_list = [
            LanePolyline("left", tuple(left_pts), 0.94 if is_valid_lane else 0.70),
            LanePolyline("right", tuple(right_pts), 0.94 if is_valid_lane else 0.70)
        ]
        if center_pts:
            polylines_list.append(LanePolyline("center", tuple(center_pts), 0.95))

        lane_est = ExtendedLaneEstimate(
            left=tuple(left_pts), right=tuple(right_pts), confidence=0.94 if is_valid_lane else 0.70,
            polylines=tuple(polylines_list),
            lateral_offset_meters=self.last_offset_m,
            curvature_radius_m=self.last_curvature_r,
            time_to_lane_crossing_s=self.last_tlc_s,
            ldw_status=self.last_ldw_status,
            lane_latency_ms=round(dt_inf, 2),
            is_narrow_street=is_narrow
        )"""

c6_text = c6_text.replace(old_lane_est_block, new_lane_est_block)

# -----------------------------------------------------------------------------
# 2. Update Cell 7 to render Lane N / Lane R narrow street corridor badge
# -----------------------------------------------------------------------------
old_c7_badge = """    if ldw_st == "standby":
        badge_bg = (100, 80, 40) # Xanh xám nhạt: Chế độ chờ hành lang xe chủ theo ISO 17361
        badge_txt = "LDW: STANDBY (CORRIDOR)\""""

new_c7_badge = """    is_narrow = getattr(lane, "is_narrow_street", False) if lane else False
    if ldw_st == "standby":
        badge_bg = (100, 80, 40) # Xanh xám nhạt: Chế độ chờ hành lang xe chủ theo ISO 17361
        badge_txt = "LDW: STANDBY (NARROW STREET)" if is_narrow else "LDW: STANDBY (CORRIDOR)\""""

c7_text = c7_text.replace(old_c7_badge, new_c7_badge)

# Update JSONL dump in Cell 7 to include is_narrow_street
old_c7_jsonl_lane = """                "curvature_radius_m": getattr(r.lanes, "curvature_radius_m", 500.0) if r.lanes else 500.0,
                "ldw_status": getattr(r.lanes, "ldw_status", "safe") if r.lanes else "safe",
                "lane_latency_ms": getattr(r.lanes, "lane_latency_ms", 4.5) if r.lanes else 4.5"""

new_c7_jsonl_lane = """                "curvature_radius_m": getattr(r.lanes, "curvature_radius_m", 500.0) if r.lanes else 500.0,
                "ldw_status": getattr(r.lanes, "ldw_status", "safe") if r.lanes else "safe",
                "lane_latency_ms": getattr(r.lanes, "lane_latency_ms", 4.5) if r.lanes else 4.5,
                "is_narrow_street": getattr(r.lanes, "is_narrow_street", False) if r.lanes else False"""

c7_text = c7_text.replace(old_c7_jsonl_lane, new_c7_jsonl_lane)

# -----------------------------------------------------------------------------
# 3. Check AST and ZERO DOLLAR
# -----------------------------------------------------------------------------
ast.parse(c6_text)
ast.parse(c7_text)
print("AST parse check: PASSED for both Cell 6 and Cell 7!")

d_c6 = re.findall(r"\$", c6_text)
d_c7 = re.findall(r"\$", c7_text)
if d_c6 or d_c7:
    print(f"ERROR: Found dollar signs! C6: {len(d_c6)}, C7: {len(d_c7)}")
    exit(1)
print("ZERO-DOLLAR RULE VERIFIED: 0 dollar signs in both Cell 6 and Cell 7.")

# Save clean scratch files
with open("e:/KLTN-ADAS/scratch/cell_6_clean.py", "w", encoding="utf-8") as f:
    f.write(c6_text)

with open("e:/KLTN-ADAS/scratch/cell_7_clean.py", "w", encoding="utf-8") as f:
    f.write(c7_text)

# -----------------------------------------------------------------------------
# 4. Apply to notebook kltn-lane-detection.ipynb
# -----------------------------------------------------------------------------
nb_path = Path("e:/KLTN_ADAS_ARTIFACT/kltn-lane-detection.ipynb")
with open(nb_path, "r", encoding="utf-8") as f:
    nb = json.load(f)

# Cell index 8 is Cell 6
c6_lines = [l + "\n" for l in c6_text.split("\n")]
c6_lines[-1] = c6_lines[-1].rstrip("\n")
nb["cells"][8]["source"] = c6_lines

# Cell index 9 is Cell 7
c7_lines = [l + "\n" for l in c7_text.split("\n")]
c7_lines[-1] = c7_lines[-1].rstrip("\n")
nb["cells"][9]["source"] = c7_lines

with open(nb_path, "w", encoding="utf-8") as f:
    json.dump(nb, f, indent=1, ensure_ascii=False)

print(f"Successfully applied updated Cell 6 and Cell 7 to {nb_path}!")
