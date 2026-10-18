path = r'e:\KLTN-ADAS\reference_quan\THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md'

with open(path, 'r', encoding='utf-8') as f:
    text = f.read()

old_block = """        # 2. Cơ chế Hành lang Phối cảnh Xe chủ (Ego-path Corridor Fallback) theo chuẩn Rule 4.9
        # Khi đường thiếu vạch sơn, khu vực ngã tư, hoặc vạch bị che khuất:
        if len(raw_left) < 2 or len(raw_right) < 2:
            vp_x, vp_y, _ = self.compute_vanishing_point(None, None, w, h)
            vp_norm_x = vp_x / float(w)
            vp_norm_y = vp_y / float(h)
            # Dựng hành lang thị giác đối xứng qua trục xe đáy ảnh hướng về Điểm triệt tiêu
            raw_left = [[0.35, 1.0], [0.35 + (vp_norm_x - 0.35)*0.5, 0.75], [vp_norm_x - 0.05, max(0.45, vp_norm_y)]]
            raw_right = [[0.65, 1.0], [0.65 + (vp_norm_x - 0.65)*0.5, 0.75], [vp_norm_x + 0.05, max(0.45, vp_norm_y)]]
        
        # 3. Áp dụng Bộ lọc Thời gian Hàm mũ (Temporal EMA Filter - Alpha = 0.70)
        if self.smoothed_left_pts is None:
            self.smoothed_left_pts = np.array(raw_left, dtype=np.float32)
            self.smoothed_right_pts = np.array(raw_right, dtype=np.float32)
        else:
            # Làm trơn nếu số lượng điểm khớp nhau, hoặc cập nhật mượt mà
            if len(self.smoothed_left_pts) == len(raw_left):
                self.smoothed_left_pts = self.ema_alpha * np.array(raw_left, dtype=np.float32) + (1.0 - self.ema_alpha) * self.smoothed_left_pts
            else:
                self.smoothed_left_pts = np.array(raw_left, dtype=np.float32)
            if len(self.smoothed_right_pts) == len(raw_right):
                self.smoothed_right_pts = self.ema_alpha * np.array(raw_right, dtype=np.float32) + (1.0 - self.ema_alpha) * self.smoothed_right_pts
            else:
                self.smoothed_right_pts = np.array(raw_right, dtype=np.float32)

        left_pts = [LanePoint(float(p[0]), float(p[1])) for p in self.smoothed_left_pts]
        right_pts = [LanePoint(float(p[0]), float(p[1])) for p in self.smoothed_right_pts]
        
        # 4. Tính toán Độ lệch tâm ngang vật lý theo chuẩn ISO 17361
        lane_center_bottom = (left_pts[0].x + right_pts[0].x) / 2.0
        vehicle_center = 0.50
        offset_normalized = vehicle_center - lane_center_bottom
        raw_offset_m = offset_normalized * STANDARD_LANE_WIDTH_METERS
        self.last_offset_m = round(float(raw_offset_m), 3)
        
        # 5. Tính toán Vận tốc trôi ngang và TLC (Time-to-Lane-Crossing)
        if self.prev_offset_m is not None and self.prev_timestamp is not None:
            dt_s = max(1e-4, timestamp_seconds - self.prev_timestamp)
            v_lat = abs(self.last_offset_m - self.prev_offset_m) / dt_s
            # Khoảng cách từ mép bánh xe tới vạch (W_lane = 3.7m, W_car = 1.8m -> margin = 0.95m)
            dist_to_line = max(0.0, 0.95 - abs(self.last_offset_m))
            self.last_tlc_s = round(float(dist_to_line / max(0.05, v_lat)), 2)
        else:
            self.last_tlc_s = 99.0
            
        self.prev_offset_m = self.last_offset_m
        self.prev_timestamp = timestamp_seconds
        
        # 6. Ước lượng Bán kính cong (Curvature Radius)
        dx1 = (left_pts[0].x + right_pts[0].x) / 2.0
        dx2 = (left_pts[1].x + right_pts[1].x) / 2.0
        dx3 = (left_pts[2].x + right_pts[2].x) / 2.0
        curve_delta = abs((dx1 - dx2) - (dx2 - dx3))
        self.last_curvature_r = round(float(500.0 / max(0.01, curve_delta * 100.0)), 1)"""

new_block = """        # 2. Cơ chế Hành lang Phối cảnh Xe chủ (Ego-path Corridor Fallback) theo chuẩn Rule 4.9
        # Kích hoạt khi AI phát hiện thiếu vạch (cần tối thiểu 3 điểm neo để ước lượng hình học)
        if len(raw_left) < 3 or len(raw_right) < 3:
            vp_x, vp_y, _ = self.compute_vanishing_point(None, None, w, h)
            vp_norm_x = vp_x / float(w)
            vp_norm_y = vp_y / float(h)
            # Dựng hành lang thị giác 5 điểm neo đối xứng qua trục xe đáy ảnh hướng về Điểm triệt tiêu
            y_steps = np.linspace(1.0, max(0.45, vp_norm_y), 5)
            denom_y = max(1e-3, 1.0 - vp_norm_y)
            raw_left = [[float(0.35 + (vp_norm_x - 0.35) * ((1.0 - y) / denom_y)), float(y)] for y in y_steps]
            raw_right = [[float(0.65 + (vp_norm_x - 0.65) * ((1.0 - y) / denom_y)), float(y)] for y in y_steps]
        
        # 3. Áp dụng Bộ lọc Thời gian Hàm mũ (Temporal EMA Filter - Alpha = 0.70)
        if self.smoothed_left_pts is None:
            self.smoothed_left_pts = np.array(raw_left, dtype=np.float32)
            self.smoothed_right_pts = np.array(raw_right, dtype=np.float32)
        else:
            # Làm trơn nếu số lượng điểm khớp nhau, hoặc cập nhật mượt mà
            if len(self.smoothed_left_pts) == len(raw_left):
                self.smoothed_left_pts = self.ema_alpha * np.array(raw_left, dtype=np.float32) + (1.0 - self.ema_alpha) * self.smoothed_left_pts
            else:
                self.smoothed_left_pts = np.array(raw_left, dtype=np.float32)
            if len(self.smoothed_right_pts) == len(raw_right):
                self.smoothed_right_pts = self.ema_alpha * np.array(raw_right, dtype=np.float32) + (1.0 - self.ema_alpha) * self.smoothed_right_pts
            else:
                self.smoothed_right_pts = np.array(raw_right, dtype=np.float32)

        left_pts = [LanePoint(float(p[0]), float(p[1])) for p in self.smoothed_left_pts]
        right_pts = [LanePoint(float(p[0]), float(p[1])) for p in self.smoothed_right_pts]
        
        # 4. Tính toán Độ lệch tâm ngang vật lý theo chuẩn ISO 17361
        lane_center_bottom = (left_pts[0].x + right_pts[0].x) / 2.0 if (left_pts and right_pts) else 0.50
        vehicle_center = 0.50
        offset_normalized = vehicle_center - lane_center_bottom
        raw_offset_m = offset_normalized * STANDARD_LANE_WIDTH_METERS
        self.last_offset_m = round(float(raw_offset_m), 3)
        
        # 5. Tính toán Vận tốc trôi ngang và TLC (Time-to-Lane-Crossing)
        if self.prev_offset_m is not None and self.prev_timestamp is not None:
            dt_s = max(1e-4, timestamp_seconds - self.prev_timestamp)
            v_lat = abs(self.last_offset_m - self.prev_offset_m) / dt_s
            # Khoảng cách từ mép bánh xe tới vạch (W_lane = 3.7m, W_car = 1.8m -> margin = 0.95m)
            dist_to_line = max(0.0, 0.95 - abs(self.last_offset_m))
            self.last_tlc_s = round(float(dist_to_line / max(0.05, v_lat)), 2)
        else:
            self.last_tlc_s = 99.0
            
        self.prev_offset_m = self.last_offset_m
        self.prev_timestamp = timestamp_seconds
        
        # 6. Ước lượng Bán kính cong (Curvature Radius) an toàn (chống IndexError khi thiếu điểm)
        if len(left_pts) >= 3 and len(right_pts) >= 3:
            dx1 = (left_pts[0].x + right_pts[0].x) / 2.0
            dx2 = (left_pts[1].x + right_pts[1].x) / 2.0
            dx3 = (left_pts[2].x + right_pts[2].x) / 2.0
            curve_delta = abs((dx1 - dx2) - (dx2 - dx3))
            self.last_curvature_r = round(float(500.0 / max(0.01, curve_delta * 100.0)), 1)
        else:
            self.last_curvature_r = 500.0"""

assert old_block in text, "old_block not found in text"
text = text.replace(old_block, new_block)

with open(path, 'w', encoding='utf-8') as f:
    f.write(text)

print("SUCCESS: Fixed IndexError in ActiveLaneAdapter.")
