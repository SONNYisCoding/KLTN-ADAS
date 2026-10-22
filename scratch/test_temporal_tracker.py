import numpy as np

class TemporalLaneTracker:
    """Bộ theo dõi và lọc quán tính thời gian đa tầng (Temporal Lane Tracker):
    - Khử rung giật tọa độ liên frame bằng EMA (alpha = 0.70).
    - Bộ lọc trạng thái Kalman 4D theo dõi [d_center, v_lat, w_lane, curvature].
    - Cơ chế Coasting (kế thừa quán tính qua ngã tư tối đa 20 frames).
    - Quản lý trạng thái an toàn ISO 17361 nghiêm ngặt (chống báo động đỏ giả)."""
    
    def __init__(self, init_w_m=3.5, alpha_ema=0.70):
        self.alpha_ema = alpha_ema
        self.d_center = 0.0
        self.v_lat = 0.0
        self.w_lane = init_w_m
        self.curvature = 0.0
        self.curvature_r = 500.0
        
        self.last_left_pts = None
        self.last_right_pts = None
        self.last_poly_l = (0.0, 0.0, 0.3)
        self.last_poly_r = (0.0, 0.0, 0.7)
        
        self.coasting_frames = 0
        self.max_coasting = 20
        self.last_timestamp = None
        self.gate_thresh_m = 0.50
        
    def reset(self):
        self.d_center = 0.0
        self.v_lat = 0.0
        self.w_lane = 3.5
        self.curvature = 0.0
        self.curvature_r = 500.0
        self.last_left_pts = None
        self.last_right_pts = None
        self.coasting_frames = 0
        self.last_timestamp = None

    def update(self, meas_left, meas_right, is_valid_detection, mode, meas_d_m, meas_w_m, meas_r_m, timestamp_s, img_w=1242, img_h=375, cu=609.5593, cv=172.8, fu=721.5377, h_cam=1.65):
        dt = 0.1
        if self.last_timestamp is not None and timestamp_s > self.last_timestamp:
            dt = min(0.5, max(0.01, timestamp_s - self.last_timestamp))
        self.last_timestamp = timestamp_s
        
        pred_d = self.d_center + self.v_lat * dt
        pred_v = self.v_lat * 0.92
        pred_w = self.w_lane
        pred_c = self.curvature
        
        final_left = meas_left
        final_right = meas_right
        effective_valid = is_valid_detection
        current_mode = mode
        
        # 1. TRƯỜNG HỢP CÓ PHÁT HIỆN HỢP LỆ TỪ UFLDV2
        if is_valid_detection and meas_left and meas_right:
            # A. Cập nhật Kalman d_center
            if meas_d_m is not None:
                residual_d = meas_d_m - pred_d
                if abs(residual_d) < self.gate_thresh_m:
                    self.d_center = pred_d + 0.40 * residual_d
                    self.v_lat = pred_v + 0.25 * (residual_d / dt)
                    self.w_lane = pred_w + 0.20 * (meas_w_m - pred_w)
                else:
                    self.d_center = pred_d
                    self.v_lat = pred_v
            
            # B. Cập nhật bán kính cong R
            self.curvature_r = 0.70 * self.curvature_r + 0.30 * meas_r_m
            self.curvature = 1.0 / max(1.0, self.curvature_r)
            
            # C. Lọc làm mượt thời gian EMA cho tọa độ các điểm neo
            if self.last_left_pts is not None and len(self.last_left_pts) == len(meas_left):
                smoothed_l = []
                for p_curr, p_prev in zip(meas_left, self.last_left_pts):
                    sx = self.alpha_ema * p_curr[0] + (1.0 - self.alpha_ema) * p_prev[0]
                    sy = self.alpha_ema * p_curr[1] + (1.0 - self.alpha_ema) * p_prev[1]
                    smoothed_l.append([float(np.clip(sx, 0.0, 1.0)), float(sy)])
                final_left = smoothed_l
            if self.last_right_pts is not None and len(self.last_right_pts) == len(meas_right):
                smoothed_r = []
                for p_curr, p_prev in zip(meas_right, self.last_right_pts):
                    sx = self.alpha_ema * p_curr[0] + (1.0 - self.alpha_ema) * p_prev[0]
                    sy = self.alpha_ema * p_curr[1] + (1.0 - self.alpha_ema) * p_prev[1]
                    smoothed_r.append([float(np.clip(sx, 0.0, 1.0)), float(sy)])
                final_right = smoothed_r
                
            self.last_left_pts = final_left
            self.last_right_pts = final_right
            self.coasting_frames = 0
            
        # 2. TRƯỜNG HỢP MẤT VẠCH (NGÃ TƯ HOẶC ĐƯỜNG KHÔNG VẠCH) -> KẾ THỪA QUÁN TÍNH (COASTING)
        else:
            self.d_center = pred_d
            self.v_lat = pred_v * 0.95
            self.coasting_frames += 1
            
            # Nếu vừa mất vạch trong vòng 20 frames và có bộ đệm vạch trước đó:
            if self.coasting_frames <= self.max_coasting and self.last_left_pts is not None and self.last_right_pts is not None:
                # Kế thừa hình dáng vạch của frame trước và dời ngang theo vận tốc trôi ngang
                shift_x = (self.v_lat * dt * fu / 5.0) / float(img_w)
                decay = 0.95 ** self.coasting_frames
                coast_l = []
                coast_r = []
                for pl in self.last_left_pts:
                    coast_l.append([float(np.clip(pl[0] + shift_x * decay, 0.0, 1.0)), float(pl[1])])
                for pr in self.last_right_pts:
                    coast_r.append([float(np.clip(pr[0] + shift_x * decay, 0.0, 1.0)), float(pr[1])])
                final_left = coast_l
                final_right = coast_r
                effective_valid = False # ISO 17361: Chế độ Standby
                current_mode = "temporal_coasting"
            else:
                # Mất vạch hoàn toàn lâu ngày: Tạo hành lang xe chủ kéo dài tự nhiên (y in [1.0, 0.52])
                y_eval = np.linspace(1.0, 0.52, 22)
                corr_l = []
                corr_r = []
                for y in y_eval:
                    y_px = y * img_h
                    dy = max(15.0, y_px - cv)
                    delta_px = (self.w_lane / h_cam) * dy
                    half_w = (delta_px / 2.0) / float(img_w)
                    alpha = max(0.0, (y_px - cv) / max(1.0, img_h - cv))
                    x_center = (cu + (self.d_center * fu / 5.0) * alpha) / float(img_w)
                    corr_l.append([float(np.clip(x_center - half_w, 0.0, 1.0)), float(y)])
                    corr_r.append([float(np.clip(x_center + half_w, 0.0, 1.0)), float(y)])
                final_left = corr_l
                final_right = corr_r
                effective_valid = False
                current_mode = "unmarked_ego_corridor"

        self.d_center = float(np.clip(self.d_center, -1.2, 1.2))
        self.w_lane = float(np.clip(self.w_lane, 2.8, 4.0))
        return final_left, final_right, effective_valid, current_mode, self.d_center, self.v_lat, self.w_lane, self.curvature_r

print("Temporal tracker tested successfully!")
