### CELL 4: Bộ Phân Tích Hình Học Đường Bộ (`1+3 -> 2`) & Bộ Điều Phối Hợp Nhất (`MasterIntegratedPipeline`)
```python
# ==============================================================================
# CELL 4: BỘ PHÂN TÍCH HÌNH HỌC ĐƯỜNG BỘ (1+3 -> 2) & MASTER INTEGRATED PIPELINE
# ==============================================================================
print("=" * 90)
print("🔗 [CELL 4] XÂY DỰNG BỘ PHÂN TÍCH MẶT ĐƯỜNG 3D (1+3 -> 2) & MASTER INTEGRATED PIPELINE")
print("=" * 90)


class ObjectMaskedRoadGeometryAnalyzer:
    """Bộ phân tích cấu trúc hình học đường bộ từ BBox (Phân hệ 1) + Depth Map (Phân hệ 3) -> hỗ trợ Phân hệ 2:
    1. Che mặt nạ BBox vật thể (Object Depth Masking) tách phương tiện ra khỏi nền hạ tầng đường bộ.
    2. Tính cao độ vật lý so với mặt đường bằng phép chiếu ngược Pinhole:
       H_ground(u, v) = h_cam - ((v - c_v) * Z(u, v)) / f_v
       -> Tách Mặt đường phẳng (|H_ground| <= 0.18m, bất biến bóng râm) vs Vỉa hè/Lề đường (H_ground > 0.18m).
    3. Khử nhiễu điểm neo UFLDv2 rơi vào thân xe gần (Z < 35m) hoặc vỉa hè/gờ đá (H_ground > 0.18m).
    4. Phát hiện dấu hiệu mở rộng không gian tự do tại ngã ba/ngã tư (Free-Space Expansion > 9.0m).
    """
    def analyze(self, depth_map, objects_3d, img_w=CAMERA_IMG_W, img_h=CAMERA_IMG_H):
        if depth_map is None or depth_map.size == 0:
            return {
                "h_ground": None,
                "obj_mask": None,
                "free_space_width_m": float(ADAS_CONFIG["infrastructure"]["standard_lane_width_m"]),
                "is_intersection_open": False
            }

        cam = ADAS_CONFIG["camera"]
        syn = ADAS_CONFIG["synergy"]
        h_cam = float(cam["h_cam_m"])
        f_v = max(1.0, float(cam["f_v_px"]))
        f_u = max(1.0, float(cam["f_u_px"]))
        c_v = float(cam["c_v_px"])
        curb_thresh = float(syn.get("curb_elevation_thresh_m", 0.18))
        inter_thresh = float(syn.get("intersection_width_thresh_m", 9.0))
        max_z_mask = float(syn.get("obstacle_mask_max_z_m", 35.0))

        h, w = depth_map.shape[:2]
        y_start = int(ADAS_CONFIG["image"].get("ground_horizon_cutoff_y_px", int(h * 0.57)))
        y_start = max(0, min(h - 1, y_start))

        # 1. Tạo mặt nạ BBox vật thể ở cự ly gần (Object Depth Masking từ Phân hệ 1 + 3)
        obj_mask = np.zeros((h, w), dtype=bool)
        for obj in (objects_3d or []):
            z_m = obj.get("distance_m", None)
            if z_m is not None and float(z_m) > max_z_mask:
                continue
            bx = obj.get("bbox", [])
            if len(bx) == 4:
                x1, y1, x2, y2 = max(0, int(bx[0])), max(0, int(bx[1])), min(w, int(bx[2])), min(h, int(bx[3]))
                if x2 > x1 and y2 > y1:
                    obj_mask[y1:y2, x1:x2] = True

        # 2. Tính ma trận cao độ H_ground(u, v) trên dải mặt đường (y >= y_start) — Vectorized < 0.3 ms
        yy = np.arange(y_start, h, dtype=np.float32)[:, None]
        z_roi = depth_map[y_start:h, :].astype(np.float32)
        h_ground_roi = h_cam - ((yy - c_v) * z_roi) / f_v

        # Mặt nạ mặt đường phẳng đi được (bất biến với bóng râm vì bóng râm vẫn có H_ground ~ 0)
        drivable_roi = (np.abs(h_ground_roi) <= curb_thresh) & (~obj_mask[y_start:h, :]) & (z_roi <= 55.0)

        # 3. Đo bề rộng không gian tự do (Free-Space Expansion) trên dải giữa [65%..85% chiều cao ảnh]
        r_lo = max(0, int(h * 0.65) - y_start)
        r_hi = max(r_lo + 1, int(h * 0.85) - y_start)
        widths_m = []
        mid_u = int(cam["c_u_px"])
        for row_idx in range(r_lo, min(r_hi, drivable_roi.shape[0]), 4):
            row_mask = drivable_roi[row_idx]
            if not row_mask[min(w - 1, max(0, mid_u))]:
                continue
            # Quét liên tục từ tâm xe ra hai bên đến khi chạm vỉa hè/gờ đá/xe đỗ
            left_u = mid_u
            while left_u > 0 and row_mask[left_u - 1]:
                left_u -= 1
            right_u = mid_u
            while right_u < (w - 1) and row_mask[right_u + 1]:
                right_u += 1
            z_med = float(np.median(z_roi[row_idx, left_u:right_u + 1])) if right_u > left_u else 15.0
            widths_m.append(((right_u - left_u) * z_med) / f_u)

        free_w_m = float(np.median(widths_m)) if widths_m else float(ADAS_CONFIG["infrastructure"]["standard_lane_width_m"])
        is_intersection_open = bool(free_w_m >= inter_thresh)

        return {
            "y_start": y_start,
            "h_ground_roi": h_ground_roi,
            "obj_mask": obj_mask,
            "curb_thresh": curb_thresh,
            "free_space_width_m": round(free_w_m, 2),
            "is_intersection_open": is_intersection_open
        }

    def filter_raw_lanes_with_3d(self, raw_lanes_dict, road_geom):
        """Khử nhiễu điểm neo UFLDv2 trước khi làm mượt (1+3 -> 2):
        - Loại bỏ điểm neo rơi vào thân xe gần (obj_mask == True).
        - Loại bỏ điểm neo rơi lên vỉa hè/gờ đá (H_ground > 0.18m), giữ nguyên điểm thuộc bóng râm trên mặt đường."""
        if not raw_lanes_dict or road_geom.get("h_ground_roi") is None:
            return raw_lanes_dict

        y_start = int(road_geom["y_start"])
        h_ground_roi = road_geom["h_ground_roi"]
        obj_mask = road_geom["obj_mask"]
        curb_thresh = float(road_geom["curb_thresh"])
        h_roi, w_roi = h_ground_roi.shape[:2]

        filtered = {}
        for lane_idx, pts in raw_lanes_dict.items():
            clean_pts = []
            for pt in pts:
                px, py = int(round(pt[0])), int(round(pt[1]))
                if 0 <= px < w_roi and y_start <= py < (y_start + h_roi):
                    if obj_mask[py, px]:
                        continue  # Điểm neo bị che khuất bởi thân xe phía trước
                    if float(h_ground_roi[py - y_start, px]) > curb_thresh:
                        continue  # Điểm neo leo lên vỉa hè/gờ đá
                    clean_pts.append(pt)
            if len(clean_pts) >= 4:
                filtered[lane_idx] = clean_pts
        return filtered


class LeadVehicleAnomalyGate:
    """Cổng kiểm duyệt Xe Dẫn Đầu (1+3 -> 2):
    Chỉ chấp nhận xe phía trước làm mốc dẫn hướng tâm hành lang Lane C khi mất hoàn toàn vạch sơn nếu:
    - Là phương tiện cơ giới (car/truck/bus) trong dải [5.0m, 45.0m].
    - Nằm trong biên ngang hợp lý |lateral_x_m| <= 1.65m (không phải xe đỗ lề hay cắt ngang).
    - Không đi ngược chiều với tốc độ tiến lại cực đoan (relative_speed_mps > -18.0 m/s).
    """
    def __init__(self):
        self.reset()

    def reset(self):
        self.ema_lead_x_norm = None

    def evaluate(self, objects_3d, img_w=CAMERA_IMG_W):
        syn = ADAS_CONFIG["synergy"]
        z_min = float(syn.get("lead_guide_min_z_m", 5.0))
        z_max = float(syn.get("lead_guide_max_z_m", 45.0))

        candidates = []
        for obj in (objects_3d or []):
            if not obj.get("is_vehicle", False):
                continue
            z_m = float(obj.get("distance_m", 99.0))
            lat_x = abs(float(obj.get("lateral_x_m", 99.0)))
            v_rel = float(obj.get("relative_speed_mps", 0.0))
            if z_min <= z_m <= z_max and lat_x <= 1.65 and v_rel > -18.0:
                candidates.append(obj)

        if not candidates:
            return None, self.ema_lead_x_norm

        lead = min(candidates, key=lambda o: float(o["distance_m"]))
        bx = lead["bbox"]
        raw_x_norm = float(np.clip(((bx[0] + bx[2]) / 2.0) / float(img_w), 0.15, 0.85))
        if self.ema_lead_x_norm is None:
            self.ema_lead_x_norm = raw_x_norm
        else:
            self.ema_lead_x_norm = 0.65 * raw_x_norm + 0.35 * self.ema_lead_x_norm
        return lead, self.ema_lead_x_norm


def _interp_x_px(pts_px, target_y):
    """Nội suy hoành độ pixel x tại cao độ target_y từ polyline pixel."""
    if not pts_px:
        return None
    pts_s = sorted(pts_px, key=lambda p: p[1])
    if target_y <= pts_s[0][1]:
        return float(pts_s[0][0])
    if target_y >= pts_s[-1][1]:
        return float(pts_s[-1][0])
    for i in range(len(pts_s) - 1):
        y0, y1 = pts_s[i][1], pts_s[i + 1][1]
        if y0 <= target_y <= y1 and y1 > y0:
            t = (target_y - y0) / float(y1 - y0)
            return float(pts_s[i][0] + t * (pts_s[i + 1][0] - pts_s[i][0]))
    return float(pts_s[-1][0])


def check_3point_ground_patch_in_lane(bbox, lane_l_px, lane_r_px, tolerance_px=12.0):
    """Chặng 4 (Feedback Gating): Kiểm tra 3 điểm tiếp đất đáy hộp bao [25%, 50%, 75%]
    có nằm trong hành lang an toàn [Lane L - tol, Lane R + tol] hay không."""
    if not lane_l_px or not lane_r_px or len(bbox) != 4:
        return False
    x1, _, x2, y2 = bbox
    xl = _interp_x_px(lane_l_px, y2)
    xr = _interp_x_px(lane_r_px, y2)
    if xl is None or xr is None:
        return False
    bw = max(1.0, float(x2 - x1))
    sample_xs = [x1 + 0.25 * bw, x1 + 0.50 * bw, x1 + 0.75 * bw]
    hits = sum(1 for sx in sample_xs if (xl - tolerance_px) <= sx <= (xr + tolerance_px))
    return hits >= 2


class MasterIntegratedPipeline:
    """Bộ điều phối hợp nhất Master Integrated Pipeline v3.0 — Luồng nối tầng 1 -> 3 -> (1+3 -> 2) -> 4:
    - CASE_1, CASE_2 (parallel_baseline): Vận hành các thành phần độc lập để làm mốc đối chứng công bằng.
    - CASE_3, CASE_4 (synergistic_v3): Kích hoạt đầy đủ 3 tầng kế thừa + Object-Masked Road Elevation
      + Co ngót hành lang 3D + Lead-Vehicle Guidance + Feedback In-Lane Gating 3 điểm tiếp đất.
    """
    def __init__(self, config, device="cuda"):
        self.config = config
        self.device = device
        self.fusion_mode = config.get("fusion_mode", "synergistic_v3")

        print(f"\n[MasterPipeline] Đang khởi tạo 3 phân hệ cho {ACTIVE_CASE} (Fusion={self.fusion_mode})...")
        self.det_adapter = DetectionTrackingAdapter(mode=config["det"], device=device)
        self.depth_adapter = DepthTTCAdapter(mode=config["depth"], device=device)
        self.lane_adapter = LaneDetectionAdapter(mode=config["lane"], device=device)

        # Các bộ xử lý hình học & trạng thái liên khung hình (kế thừa Phân hệ 2 + Cầu nối 1+3 -> 2)
        inf_cfg = ADAS_CONFIG["infrastructure"]
        self.road_analyzer = ObjectMaskedRoadGeometryAnalyzer()
        self.lead_gate = LeadVehicleAnomalyGate()
        self.width_estimator = AdaptiveLaneWidthEstimator(
            default_w_m=inf_cfg["standard_lane_width_m"],
            w_min_m=inf_cfg["min_valid_lane_width_m"],
            w_max_m=inf_cfg["max_valid_lane_width_m"]
        )
        self.prev_lane1_norm = None
        self.prev_lane2_norm = None
        self.ldw_history_queue = []
        print(f"🎉 [MasterPipeline] Khởi tạo thành công 100% các phân hệ cho {ACTIVE_CASE}!")

    def reset_sequence_state(self):
        """Khóa sạch trạng thái giữa các chuỗi video KITTI (0000 / 0001 / 0002)."""
        self.det_adapter.reset_tracker()
        self.depth_adapter.reset_state()
        self.lead_gate.reset()
        self.width_estimator.reset()
        self.prev_lane1_norm = None
        self.prev_lane2_norm = None
        self.ldw_history_queue.clear()

    def warmup(self, num_frames=2):
        """Khởi động nóng GPU (CUDA Warmup) để triệt tiêu độ trễ biên dịch kernel ở khung hình đầu tiên."""
        dummy = np.zeros((CAMERA_IMG_H, CAMERA_IMG_W, 3), dtype=np.uint8)
        for i in range(num_frames):
            self.process_frame(dummy, frame_id=f"warmup_{i}", timestamp=float(i) * 0.1)
        self.reset_sequence_state()
        if torch.cuda.is_available():
            torch.cuda.synchronize()
            torch.cuda.reset_peak_memory_stats()
        print(f"[MasterPipeline] ✅ Hoàn tất GPU Warmup ({num_frames} khung hình).")

    def process_frame(self, frame_bgr, frame_id, timestamp):
        h, w = frame_bgr.shape[:2]

        # === CHẶNG 1: PHÂN HỆ 1 (DETECTION + BYTETRACK) ===
        tracks, _, dt_det, dt_byt = self.det_adapter.infer(frame_bgr, frame_id)

        # === CHẶNG 2: PHÂN HỆ 3 (1 -> 3: DEPTH + ROI 4 PHÍA + LIDAR CALIB + KALMAN 2x2) ===
        objects_3d, depth_map, _, dt_dep, dt_ttc = self.depth_adapter.infer(frame_bgr, tracks, frame_id, timestamp)

        # === CHẶNG 3: PHÂN HỆ 2 (1+3 -> 2: STANDALONE UFLDv2 + ROAD GEOMETRY + HỆ 5 LÀN) ===
        raw_lanes_dict, dt_lan = self.lane_adapter.infer_raw_dict(frame_bgr)

        t_fus0 = time.perf_counter()
        if self.fusion_mode == "synergistic_v3" and self.config["lane"] == "custom":
            # 3.1. Phân tích mặt đường phẳng vs vỉa hè/bóng râm & dấu hiệu giao lộ từ BBox + Depth
            road_geom = self.road_analyzer.analyze(depth_map, objects_3d, img_w=w, img_h=h)
            filtered_dict = self.road_analyzer.filter_raw_lanes_with_3d(raw_lanes_dict, road_geom)

            # 3.2. Chọn vạch chủ, lọc độ dốc phối cảnh + EMA và ước lượng bề rộng làn thích nghi (kế thừa Phân hệ 2)
            raw_l1, raw_l2 = select_best_ego_lanes_from_dict(filtered_dict, img_w=w, img_h=h)
            c_l1, sc1 = clean_and_filter_physical_lane(raw_l1, img_w=w, img_h=h, prev_pts=self.prev_lane1_norm)
            c_l2, sc2 = clean_and_filter_physical_lane(raw_l2, img_w=w, img_h=h, prev_pts=self.prev_lane2_norm)
            v_l1, v_l2, w_road_m = self.width_estimator.update(c_l1, c_l2, img_w=w, img_h=h)
            self.prev_lane1_norm, self.prev_lane2_norm = v_l1, v_l2

            # 3.3. Kiểm duyệt xe dẫn đầu làm mốc dẫn hướng khi mất hoàn toàn cả 2 vạch sơn
            _, lead_x_norm = self.lead_gate.evaluate(objects_3d, img_w=w)
            is_inter = road_geom["is_intersection_open"] and (v_l1 is None or v_l2 is None)

            # 3.4. Dựng trọn vẹn Hệ 5 Làn + Co ngót hành lang 3D
            five_lane = build_five_lane_system(
                v_l1, v_l2, w_road_m, self.ldw_history_queue,
                objects_3d=objects_3d, img_w=w, img_h=h,
                lead_guide_x_norm=lead_x_norm,
                is_intersection_open=is_inter,
                enable_clamp_3d=True
            )
            free_space_w_m = road_geom["free_space_width_m"]
        else:
            # Nhánh Baseline đối chứng (CASE_1, CASE_2): Không lọc 3D, không co ngót, không dẫn hướng
            raw_l1, raw_l2 = select_best_ego_lanes_from_dict(raw_lanes_dict, img_w=w, img_h=h)
            five_lane = build_five_lane_system(
                raw_l1, raw_l2, float(ADAS_CONFIG["infrastructure"]["standard_lane_width_m"]),
                self.ldw_history_queue, objects_3d=None, img_w=w, img_h=h,
                lead_guide_x_norm=None, is_intersection_open=False, enable_clamp_3d=False
            )
            free_space_w_m = float(ADAS_CONFIG["infrastructure"]["standard_lane_width_m"])

        # === CHẶNG 4: HOÀN THIỆN HỆ THỐNG (FEEDBACK IN-LANE GATING & DUAL ISO WARNING) ===
        lane_l_px = five_lane["lane_l_px"]
        lane_r_px = five_lane["lane_r_px"]
        ego_objects = []
        for obj in objects_3d:
            in_ego = check_3point_ground_patch_in_lane(obj["bbox"], lane_l_px, lane_r_px, tolerance_px=12.0)
            obj["in_ego_lane"] = bool(in_ego)
            if in_ego:
                ego_objects.append(obj)

        # Chốt xe dẫn đầu nguy hiểm nhất trong làn chủ -> Quyết định cảnh báo FCW (ISO 15623)
        lead_ego = min(ego_objects, key=lambda o: float(o["distance_m"])) if ego_objects else None
        fcw_status = {
            "alert": False,
            "risk_level": "SAFE",
            "alert_code": None,
            "lead_track_id": None,
            "lead_distance_m": None,
            "lead_ttc_s": None,
            "lead_looming_ttc_s": None
        }
        if lead_ego is not None:
            fcw_status["lead_track_id"] = lead_ego["track_id"]
            fcw_status["lead_distance_m"] = lead_ego["distance_m"]
            fcw_status["lead_ttc_s"] = lead_ego["ttc_s"]
            fcw_status["lead_looming_ttc_s"] = lead_ego.get("looming_ttc_s")
            fcw_status["risk_level"] = lead_ego["risk_level"]
            fcw_status["alert_code"] = lead_ego["alert_code"]
            fcw_status["alert"] = lead_ego["risk_level"] in {"CAUTION", "CRITICAL_BRAKE"}

        dt_fus = (time.perf_counter() - t_fus0) * 1000.0
        total_ai_ms = dt_det + dt_byt + dt_dep + dt_ttc + dt_lan + dt_fus

        return {
            "frame_id": str(frame_id),
            "timestamp_s": round(float(timestamp), 3),
            "tracks": tracks,
            "objects_3d": objects_3d,
            "five_lane": five_lane,
            "fcw": fcw_status,
            "ldw": five_lane["ldw"],
            "road_context": {
                "free_space_width_m": free_space_w_m,
                "is_intersection_open": five_lane["is_intersection_open"],
                "is_narrow_street": five_lane["is_narrow_street"]
            },
            "timing_ms": {
                "det": round(dt_det, 3),
                "byt": round(dt_byt, 3),
                "dep": round(dt_dep, 3),
                "ttc": round(dt_ttc, 3),
                "lan": round(dt_lan, 3),
                "fus": round(dt_fus, 3),
                "total_ai": round(total_ai_ms, 3)
            }
        }

print("🎉 [CELL 4 SUCCESS] Đã sẵn sàng ObjectMaskedRoadGeometryAnalyzer & MasterIntegratedPipeline v3.0!")
```
