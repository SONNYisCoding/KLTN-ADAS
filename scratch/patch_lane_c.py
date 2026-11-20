import sys

file_path = r'e:\KLTN-ADAS\reference_quan\THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md'

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

start_marker = "    parked_detections: Optional[List[Any]] = None,\n    fu: float = FU_CAM,\n    fv: float = FV_CAM\n) -> Dict[str, Any]:"
end_marker = "    # 3. Xây dựng Lane L & Lane R (Biên an toàn thân xe 2.20m)"

if start_marker not in content:
    print("Error: start_marker not found")
    sys.exit(1)
if end_marker not in content:
    print("Error: end_marker not found")
    sys.exit(1)

start_idx = content.index(start_marker)
end_idx = content.index(end_marker)

print(f"Found markers from index {start_idx} to {end_idx}")

new_block = """    parked_detections: Optional[List[Any]] = None,
    fu: float = FU_CAM,
    fv: float = FV_CAM,
    lane_c_method: str = "perspective_ratio" # 'perspective_ratio' (v2.1 tối ưu) hoặc 'hybrid_s_curve' (v2.0 đối chiếu)
) -> Dict[str, Any]:
    \"\"\"Dựng hoàn chỉnh Hệ Thống 5 Làn Xe và phán quyết LDW:
    - Lane 1 & Lane 2: Vạch mặt đường thực tế từ UFLD-R18 (không sinh vạch ảo khi thiếu).
    - Lane C: Tim hành lang an toàn xe chủ:
      + Phương án v2.1 ('perspective_ratio'): Uốn lượn liên tục 53 hàng neo theo Pinhole Perspective Coupling.
        Khóa khoảng dời chuẩn d_ref_hood bằng trung vị 5 điểm gần nắp ca-pô nhất giữa tâm xe và tim đường thực tế.
      + Phương án v2.0 ('hybrid_s_curve'): Khóa cứng 26 hàng nắp ca-pô trên trục camera, uốn viễn cảnh bằng S-curve.
    - Lane L & Lane R: Khổ an toàn thân xe 2.20 mét (tịnh tiến đối xứng quanh Lane C, co ngót khi có chướng ngại vật).
    - Phán quyết LDW: Chỉ kiểm tra sự xâm lấn trong 26 hàng tiếp tuyến nắp ca-pô (Idx 46..71).\"\"\"
    cu_norm = float(cu) / float(img_w)
    num_total = len(ground_anchors_y)
    k = min(num_hood_pts, num_total)
    dy_hood = max(5.0, float(img_h) - cv_eff)
    ratio_px_to_m = float(fv) / float(max(1.0, fu))
    ratio_m_to_px = float(fu) / float(max(1.0, fv))

    # 1. Tính toán độ lệch tâm ngang và ổn định qua bộ lọc FIFO
    meas_d = None
    if lane1_pts is not None and lane2_pts is not None:
        x_hood_l = get_interp_x(lane1_pts, target_y=ground_anchors_y[-1])
        x_hood_r = get_interp_x(lane2_pts, target_y=ground_anchors_y[-1])
        c_road = (x_hood_l + x_hood_r) / 2.0
        meas_d = float(- (c_road - cu_norm) * float(img_w) * (h_cam / dy_hood) * ratio_px_to_m)
    elif lane1_pts is not None:
        x_hood_l = get_interp_x(lane1_pts, target_y=ground_anchors_y[-1])
        w_px_hood = (W_LANE_STD / h_cam) * dy_hood * ratio_m_to_px
        c_road = x_hood_l + (w_px_hood / 2.0) / float(img_w)
        meas_d = float(- (c_road - cu_norm) * float(img_w) * (h_cam / dy_hood) * ratio_px_to_m)
    elif lane2_pts is not None:
        x_hood_r = get_interp_x(lane2_pts, target_y=ground_anchors_y[-1])
        w_px_hood = (W_LANE_STD / h_cam) * dy_hood * ratio_m_to_px
        c_road = x_hood_r - (w_px_hood / 2.0) / float(img_w)
        meas_d = float(- (c_road - cu_norm) * float(img_w) * (h_cam / dy_hood) * ratio_px_to_m)

    # Cập nhật hàng đợi FIFO
    if history_queue is not None:
        if meas_d is not None and not np.isnan(meas_d):
            if history_queue:
                curr_med = float(np.median(history_queue))
                if abs(meas_d - curr_med) <= 0.60:
                    history_queue.append(meas_d)
                else:
                    history_queue.append(curr_med)
            else:
                history_queue.append(meas_d)
            if len(history_queue) > window_size:
                history_queue.pop(0)
            d_stable = float(np.median(history_queue))
        elif history_queue:
            d_stable = float(np.median(history_queue))
        else:
            d_stable = 0.0
    else:
        d_stable = meas_d if meas_d is not None else 0.0
    d_stable = float(np.clip(d_stable, -0.95, 0.95))

    # 2. Xây dựng Lane C (53 hàng neo chuẩn Idx 19..71):
    center_pts = [[cu_norm, float(y)] for y in ground_anchors_y]

    # === PHƯƠNG ÁN v2.1: NGOẠI SUY PHỐI CẢNH PINHOLE LIÊN TỤC (MẶC ĐỊNH TỐI ƯU) ===
    if lane_c_method == "perspective_ratio":
        # Xác định đường tim mặt đường x_road(y) trên toàn bộ 53 hàng neo
        x_road_all = []
        for y_a in ground_anchors_y:
            y_f = float(y_a)
            dy_px = max(5.0, y_f * float(img_h) - cv_eff)
            w_half_norm = ((W_LANE_STD / h_cam) * dy_px * ratio_m_to_px / 2.0) / float(img_w)

            if lane1_pts is not None and lane2_pts is not None:
                x_l = get_interp_x(lane1_pts, target_y=y_f)
                x_r = get_interp_x(lane2_pts, target_y=y_f)
                x_road_all.append((x_l + x_r) / 2.0)
            elif lane1_pts is not None:
                x_l = get_interp_x(lane1_pts, target_y=y_f)
                x_road_all.append(x_l + w_half_norm)
            elif lane2_pts is not None:
                x_r = get_interp_x(lane2_pts, target_y=y_f)
                x_road_all.append(x_r - w_half_norm)
            else:
                offset_px = ratio_m_to_px * (d_stable / max(0.5, h_cam)) * dy_px
                x_road_all.append((cu - offset_px) / float(img_w))

        # Tính khoảng dời chuẩn tại nắp ca-pô d_ref_hood bằng trung vị của 5 điểm neo gần ca-pô nhất (Idx 67..71)
        num_hood_sample = min(5, num_total)
        hood_offsets = [cu_norm - x_road_all[-i] for i in range(1, num_hood_sample + 1)]
        d_ref_hood = float(np.median(hood_offsets)) if hood_offsets else 0.0

        # Ngoại suy tỷ lệ phối cảnh Pinhole: S(y) = dy_px / dy_hood
        for i_pt, y_a in enumerate(ground_anchors_y):
            y_f = float(y_a)
            dy_px = max(5.0, y_f * float(img_h) - cv_eff)
            scale_perspective = dy_px / dy_hood
            x_c_calc = x_road_all[i_pt] + d_ref_hood * scale_perspective
            center_pts[i_pt][0] = float(np.clip(x_c_calc, 0.0, 1.0))

    # === PHƯƠNG ÁN v2.0: CƠ SỞ ĐA VÙNG HYBRID S-CURVE (BẢO TOÀN ĐỐI CHIẾU) ===
    else:
        # Khóa cứng 26 hàng nắp ca-pô trên trục camera (Idx 46..71)
        for idx_local in range(k):
            g_idx = num_total - k + idx_local
            center_pts[g_idx][0] = cu_norm

        # 27 hàng nhìn xa (Idx 19..45):
        if best_ref_lane is not None:
            x_ref_hood = get_interp_x(best_ref_lane, target_y=ground_anchors_y[-1])
            offset_ego_to_ref_hood = cu_norm - x_ref_hood

            for f_idx in range(num_total - k):
                y_f = float(ground_anchors_y[f_idx])
                x_ref_f = get_interp_x(best_ref_lane, target_y=y_f)
                x_target_f = x_ref_f + offset_ego_to_ref_hood

                alpha = float(num_total - k - 1 - f_idx) / float(max(1, num_total - k - 1))
                weight_blend = 3.0 * (alpha ** 2) - 2.0 * (alpha ** 3)
                x_blended = (1.0 - weight_blend) * cu_norm + weight_blend * x_target_f
                center_pts[f_idx][0] = float(np.clip(x_blended, 0.0, 1.0))
        else:
            ratio_f = float(fu) / float(max(1.0, fv))
            for f_idx in range(num_total - k):
                y_f = float(ground_anchors_y[f_idx])
                dy_px = max(5.0, y_f * float(img_h) - cv_eff)
                offset_far_px = ratio_f * (d_stable / max(0.5, h_cam)) * dy_px
                x_target_f = (cu - offset_far_px) / float(img_w)

                alpha = float(num_total - k - 1 - f_idx) / float(max(1, num_total - k - 1))
                weight_blend = 3.0 * (alpha ** 2) - 2.0 * (alpha ** 3)
                x_blended = (1.0 - weight_blend) * cu_norm + weight_blend * x_target_f
                center_pts[f_idx][0] = float(np.clip(x_blended, 0.0, 1.0))

"""

updated_content = content[:start_idx] + new_block + content[end_idx:]

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(updated_content)

print("Successfully updated Lane C in THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md")

