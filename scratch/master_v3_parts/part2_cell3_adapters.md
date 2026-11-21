### CELL 3: Tầng Adapter 3 Phân Hệ Độc Lập (Kế Thừa Nguyên Bản Từ 3 Phân Hệ Thực Nghiệm)
```python
# ==============================================================================
# CELL 3: TẦNG ADAPTER 3 PHÂN HỆ ĐỘC LẬP (KẾ THỪA NGUYÊN BẢN TỪ 3 PHÂN HỆ)
# ==============================================================================
from contextlib import nullcontext
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple
import torchvision.models as tv_models

print("=" * 90)
print("🧩 [CELL 3] KHỞI TẠO TẦNG ADAPTER 3 PHÂN HỆ (DET/TRACK + LANE 5-LANES + DEPTH/KALMAN 2x2)")
print("=" * 90)


def amp_autocast(enabled=True):
    """Bọc autocast FP16 tương thích đa phiên bản PyTorch (kế thừa nguyên bản Phân hệ 3)."""
    if not (enabled and torch.cuda.is_available()):
        return nullcontext()
    try:
        return torch.amp.autocast(device_type="cuda", dtype=torch.float16)
    except Exception:
        return torch.cuda.amp.autocast(dtype=torch.float16)


class BaseSubsystemAdapter:
    """Giao diện cơ sở chuẩn hóa (Adapter Pattern) cho mọi phân hệ trong Master Pipeline."""
    def __init__(self, mode="baseline", device="cpu"):
        self.mode = mode
        self.device = device
        self._load_model()

    def _load_model(self):
        pass


# ==============================================================================
# 1. PHÂN HỆ 1: PHÁT HIỆN VẬT THỂ (YOLOv10s) & BÁM VẾT (BYTETRACK PARETO 0.30)
# ==============================================================================
class DetectionTrackingAdapter(BaseSubsystemAdapter):
    """Adapter Phân hệ 1 (kế thừa Phân hệ 1):
    - Baseline (CASE_1): YOLOv10s COCO pretrained + ByteTrack mặc định.
    - Custom (CASE_2..4): YOLOv10s Fine-tuned BDD100K 10 lớp + ByteTrack track_low_thresh = 0.30.
    - Hỗ trợ reset_tracker() cô lập hoàn toàn trạng thái ID giữa các chuỗi KITTI Tracking.
    """
    BDD10_SET = {
        "pedestrian", "person", "rider", "car", "truck", "bus",
        "train", "motorcycle", "bicycle", "traffic light", "traffic sign"
    }
    VEHICLE_SET = {"car", "truck", "bus", "train", "motorcycle"}

    def _load_model(self):
        self.model = None
        self.tracker_cfg = "bytetrack.yaml"
        if not DRY_RUN:
            det_path = ACTIVE_MODEL_PATHS["det"]
            if not det_path.exists():
                raise FileNotFoundError(f"[DetAdapter LỖI] Không tìm thấy trọng số: {det_path}")
            from ultralytics import YOLO
            self.model = YOLO(str(det_path))
            if self.mode == "custom":
                pareto_yaml = WORKSPACE / "bytetrack_pareto_030.yaml"
                low_th = float(ADAS_CONFIG["tracking"].get("bytetrack_low_thresh", 0.30))
                pareto_yaml.write_text(
                    "tracker_type: bytetrack\n"
                    "track_high_thresh: 0.5\n"
                    f"track_low_thresh: {low_th}\n"
                    "new_track_thresh: 0.6\n"
                    "track_buffer: 30\n"
                    "match_thresh: 0.8\n"
                    "fuse_score: True\n",
                    encoding="utf-8"
                )
                self.tracker_cfg = str(pareto_yaml)
            print(f"  [DetAdapter] ✅ Nạp YOLOv10s ({self.mode}) từ {det_path.name} | Tracker: {Path(self.tracker_cfg).name}")
        else:
            print(f"  [DetAdapter] Chế độ DRY_RUN = True: Khởi tạo nhánh kiểm thử cú pháp.")

    def reset_tracker(self):
        """Xóa bộ đệm ByteTrack khi chuyển sequence (chống rò rỉ Track ID giữa 0000/0001/0002)."""
        if self.model is not None and hasattr(self.model, "predictor") and self.model.predictor is not None:
            if hasattr(self.model.predictor, "trackers"):
                for trk in self.model.predictor.trackers:
                    if hasattr(trk, "reset"):
                        trk.reset()
            self.model.predictor = None

    def infer(self, frame_bgr, frame_id):
        if torch.cuda.is_available():
            torch.cuda.synchronize()
        t0 = time.perf_counter()

        if DRY_RUN:
            h, w = frame_bgr.shape[:2]
            tracks = [
                {"track_id": 1, "class_id": 2, "class": "car", "bbox": [int(w*0.45), int(h*0.50), int(w*0.55), int(h*0.72)], "confidence": 0.93, "is_confirmed": True, "is_vehicle": True, "is_collision_target": True},
                {"track_id": 2, "class_id": 2, "class": "car", "bbox": [int(w*0.72), int(h*0.53), int(w*0.82), int(h*0.70)], "confidence": 0.87, "is_confirmed": True, "is_vehicle": True, "is_collision_target": True}
            ]
            dt_tot = (time.perf_counter() - t0) * 1000.0
            return tracks, dt_tot, dt_tot, 0.0

        if self.model is None:
            raise RuntimeError("[DetAdapter FAIL-FAST] Mô hình YOLOv10 chưa được nạp khi DRY_RUN = False!")

        tracks = []
        cfg_trk = ADAS_CONFIG["tracking"]
        use_half = (str(self.device).startswith("cuda") and torch.cuda.is_available())
        results = self.model.track(
            source=frame_bgr,
            persist=True,
            tracker=self.tracker_cfg,
            imgsz=int(cfg_trk.get("imgsz", 640)),
            conf=float(cfg_trk.get("conf", 0.25)),
            iou=float(cfg_trk.get("iou", 0.45)),
            half=use_half,
            device=self.device,
            verbose=False
        )
        if results and len(results) > 0 and results[0].boxes is not None:
            boxes = results[0].boxes
            for i in range(len(boxes)):
                box = boxes.xyxy[i].cpu().numpy().astype(int).tolist()
                conf = float(boxes.conf[i].cpu().numpy())
                cls_id = int(boxes.cls[i].cpu().numpy())
                cls_name = self.model.names.get(cls_id, str(cls_id))
                trk_id = int(boxes.id[i].cpu().numpy()) if (boxes.id is not None and boxes.id[i] is not None) else (i + 1)
                cls_low = cls_name.lower()
                if cls_low in self.BDD10_SET:
                    tracks.append({
                        "track_id": trk_id,
                        "class_id": cls_id,
                        "class": cls_name,
                        "bbox": box,
                        "confidence": round(conf, 3),
                        "is_confirmed": True,
                        "is_vehicle": cls_low in self.VEHICLE_SET,
                        "is_collision_target": cls_low not in {"traffic light", "traffic sign"}
                    })

        if torch.cuda.is_available():
            torch.cuda.synchronize()
        total_ms = (time.perf_counter() - t0) * 1000.0

        dt_det = 0.0
        if results and len(results) > 0 and hasattr(results[0], "speed"):
            spd = results[0].speed
            dt_det = float(spd.get("preprocess", 0.0) + spd.get("inference", 0.0) + spd.get("postprocess", 0.0))
        if dt_det <= 0.0:
            dt_det = total_ms
        dt_byt = max(0.0, total_ms - dt_det)
        return tracks, total_ms, dt_det, dt_byt


# ==============================================================================
# 2. PHÂN HỆ 2: STANDALONE UFLDv2 & HỆ 5 LÀN VẬT LÝ (KẾ THỪA NGUYÊN BẢN PHÂN HỆ 2)
# ==============================================================================
@dataclass
class LanePoint2D:
    x: float
    y: float

    def to_dict(self) -> Dict[str, float]:
        return {"x": round(self.x, 5), "y": round(self.y, 5)}


# Hằng số hình học chuẩn hóa kế thừa Phân hệ 2 (53 hàng neo mặt đất Idx 19..71)
ALL_ROW_ANCHORS_Y = np.linspace(0.42, 1.0, 72)
GROUND_ROW_ANCHORS_Y = ALL_ROW_ANCHORS_Y[19:]
Y_EVAL_NORM = 0.90


def pixel_to_ground_meter(x_norm, y_norm, img_w=CAMERA_IMG_W, img_h=CAMERA_IMG_H):
    """Chuyển đổi hình học phối cảnh Pinhole từ tọa độ chuẩn hóa sang mét ngang thực địa."""
    cam = ADAS_CONFIG["camera"]
    dy_horizon = max(5.0, float(y_norm) * float(img_h) - float(cam["c_v_px"]))
    dx_center = float(x_norm) * float(img_w) - float(cam["c_u_px"])
    ratio_f = float(cam["f_v_px"]) / max(1.0, float(cam["f_u_px"]))
    return (dx_center * float(cam["h_cam_m"]) / dy_horizon) * ratio_f


def get_interp_x(pts_list, target_y=Y_EVAL_NORM):
    """Nội suy hoành độ chuẩn hóa x tại target_y từ danh sách điểm sắp xếp từ chân trời xuống capo."""
    if not pts_list:
        return 0.50
    pts_sorted = sorted(pts_list, key=lambda p: p[1])
    if target_y <= pts_sorted[0][1]:
        return float(pts_sorted[0][0])
    if target_y >= pts_sorted[-1][1]:
        return float(pts_sorted[-1][0])
    for k in range(len(pts_sorted) - 1):
        if pts_sorted[k][1] <= target_y <= pts_sorted[k + 1][1]:
            dy = pts_sorted[k + 1][1] - pts_sorted[k][1]
            if dy > 0:
                t = (target_y - pts_sorted[k][1]) / dy
                return float(pts_sorted[k][0] + t * (pts_sorted[k + 1][0] - pts_sorted[k][0]))
    return float(pts_sorted[-1][0])


def clean_and_filter_physical_lane(pts_raw, img_w=CAMERA_IMG_W, img_h=CAMERA_IMG_H, max_slope_ratio=0.50, prev_pts=None, alpha_temporal=0.75):
    """Kế thừa nguyên bản Phân hệ 2:
    - Bảo toàn 100% tọa độ thực nghiệm UFLDv2 (không sinh vạch ảo).
    - Khống chế trượt ngang phối cảnh: |dx| <= |dy| * 0.50.
    - Khống chế dao động liên khung hình bằng EMA (alpha = 0.75) và tính quality_score."""
    if not pts_raw or len(pts_raw) < 4:
        return None, 999.0
    pts_arr = np.array(pts_raw, dtype=np.float32)
    pts_arr = pts_arr[np.argsort(pts_arr[:, 1])]
    if (pts_arr[-1, 1] - pts_arr[0, 1]) < 0.05:
        return None, 999.0

    cleaned = [list(pts_arr[0])]
    num_violations = 0
    dx_list = []

    for i in range(len(pts_arr) - 1):
        x_prev, y_prev = cleaned[-1]
        x_next, y_next = float(pts_arr[i + 1, 0]), float(pts_arr[i + 1, 1])
        dy_px = max(1.0, (y_next - y_prev) * float(img_h))
        dx_px = (x_next - x_prev) * float(img_w)
        lim_px = dy_px * max_slope_ratio + 3.0
        if abs(dx_px) > lim_px:
            num_violations += 1
            sign = 1.0 if dx_px > 0 else -1.0
            x_clamped = x_prev + (sign * lim_px) / float(img_w)
            cleaned.append([float(np.clip(x_clamped, 0.0, 1.0)), y_next])
            dx_list.append(sign * lim_px)
        else:
            cleaned.append([float(np.clip(x_next, 0.0, 1.0)), y_next])
            dx_list.append(dx_px)

    var_dx = float(np.var(dx_list)) if dx_list else 0.0
    quality_score = float(num_violations * 5.0 + var_dx)

    if prev_pts and len(prev_pts) >= 4:
        prev_arr = np.array(prev_pts, dtype=np.float32)
        smoothed = []
        for p in cleaned:
            px, py = p[0], p[1]
            if prev_arr[0, 1] <= py <= prev_arr[-1, 1]:
                prev_x_interp = float(np.interp(py, prev_arr[:, 1], prev_arr[:, 0]))
                if abs(px - prev_x_interp) < 0.06:
                    px = alpha_temporal * px + (1.0 - alpha_temporal) * prev_x_interp
            smoothed.append([float(np.clip(px, 0.0, 1.0)), py])
        cleaned = smoothed

    return cleaned, quality_score


def select_best_reference_lane(lane1_pts, score1, lane2_pts, score2):
    """Chọn duy nhất 1 vạch mốc tốt nhất theo quality_score (kế thừa nguyên bản Phân hệ 2)."""
    if lane1_pts is not None and lane2_pts is not None:
        return (lane1_pts, "left") if score1 <= score2 else (lane2_pts, "right")
    if lane1_pts is not None:
        return lane1_pts, "left"
    if lane2_pts is not None:
        return lane2_pts, "right"
    return None, None


class AdaptiveLaneWidthEstimator:
    """Bộ ước lượng bề rộng làn thích nghi & lọc 3 subcase vật lý (kế thừa nguyên bản Phân hệ 2):
    - Subcase 3A: Hợp lệ vật lý [2.20m, 3.75m] -> cập nhật EMA active_width_m.
    - Subcase 3B: Quá rộng (> 3.75m, bắt nhầm vỉa hè/làn bên cạnh) -> giữ lại vạch hợp lý nhất.
    - Subcase 3C: Quá hẹp (< 2.20m, vạch kép) -> loại vạch sai phía."""
    def __init__(self, default_w_m=3.50, w_min_m=2.20, w_max_m=3.75):
        self.default_w_m = float(default_w_m)
        self.w_min_m = float(w_min_m)
        self.w_max_m = float(w_max_m)
        self.reset()

    def reset(self):
        self.active_width_m = self.default_w_m
        self.last_valid_lane1 = None
        self.last_valid_lane2 = None

    def update(self, lane1_pts, lane2_pts, img_w=CAMERA_IMG_W, img_h=CAMERA_IMG_H):
        cam = ADAS_CONFIG["camera"]
        cu_norm = float(cam["c_u_px"]) / float(img_w)
        cv_eff = float(cam["c_v_effective_px"])
        h_cam = float(cam["h_cam_m"])
        dy_hood = max(5.0, float(img_h) - cv_eff)
        ratio_px_to_m = float(cam["f_v_px"]) / max(1.0, float(cam["f_u_px"]))

        has_l1 = (lane1_pts is not None and len(lane1_pts) >= 4)
        has_l2 = (lane2_pts is not None and len(lane2_pts) >= 4)

        if not has_l1 and not has_l2:
            return None, None, self.active_width_m

        if has_l1 and not has_l2:
            x_l1 = get_interp_x(lane1_pts, 1.0)
            d1_m = (cu_norm - x_l1) * float(img_w) * (h_cam / dy_hood) * ratio_px_to_m
            if x_l1 > (cu_norm + 0.05) or d1_m < 0.20 or d1_m > 4.50:
                return None, None, self.active_width_m
            self.last_valid_lane1 = lane1_pts
            return lane1_pts, None, self.active_width_m

        if not has_l1 and has_l2:
            x_l2 = get_interp_x(lane2_pts, 1.0)
            d2_m = (x_l2 - cu_norm) * float(img_w) * (h_cam / dy_hood) * ratio_px_to_m
            if x_l2 < (cu_norm - 0.05) or d2_m < 0.20 or d2_m > 4.50:
                return None, None, self.active_width_m
            self.last_valid_lane2 = lane2_pts
            return None, lane2_pts, self.active_width_m

        x_l1 = get_interp_x(lane1_pts, 1.0)
        x_l2 = get_interp_x(lane2_pts, 1.0)
        d1_m = (cu_norm - x_l1) * float(img_w) * (h_cam / dy_hood) * ratio_px_to_m
        d2_m = (x_l2 - cu_norm) * float(img_w) * (h_cam / dy_hood) * ratio_px_to_m

        if x_l1 >= x_l2:
            if x_l1 <= cu_norm:
                return lane1_pts, None, self.active_width_m
            if x_l2 >= cu_norm:
                return None, lane2_pts, self.active_width_m
            return None, None, self.active_width_m

        sample_widths = []
        for i_h in range(1, min(5, len(GROUND_ROW_ANCHORS_Y)) + 1):
            yt = float(GROUND_ROW_ANCHORS_Y[-i_h])
            dy_px = max(5.0, yt * float(img_h) - cv_eff)
            w_px = max(1.0, (get_interp_x(lane2_pts, yt) - get_interp_x(lane1_pts, yt)) * float(img_w))
            sample_widths.append((w_px * h_cam / dy_px) * ratio_px_to_m)
        meas_w_m = float(np.median(sample_widths))

        half_w = self.active_width_m / 2.0
        err1, err2 = abs(d1_m - half_w), abs(d2_m - half_w)

        if self.w_min_m <= meas_w_m <= self.w_max_m:
            self.active_width_m = float(np.clip(0.85 * self.active_width_m + 0.15 * meas_w_m, self.w_min_m, self.w_max_m))
            self.last_valid_lane1, self.last_valid_lane2 = lane1_pts, lane2_pts
            return lane1_pts, lane2_pts, self.active_width_m
        elif meas_w_m > self.w_max_m:
            if (0.80 <= d1_m <= 2.40) and (d2_m > 2.40 or err1 < err2 - 0.40):
                self.last_valid_lane1 = lane1_pts
                return lane1_pts, None, self.active_width_m
            elif (0.80 <= d2_m <= 2.40) and (d1_m > 2.40 or err2 < err1 - 0.40):
                self.last_valid_lane2 = lane2_pts
                return None, lane2_pts, self.active_width_m
            elif d1_m > 2.40 and d2_m > 2.40:
                return None, None, self.active_width_m
            elif err1 <= err2:
                self.last_valid_lane1 = lane1_pts
                return lane1_pts, None, self.active_width_m
            else:
                self.last_valid_lane2 = lane2_pts
                return None, lane2_pts, self.active_width_m
        else:
            if x_l2 <= cu_norm:
                self.last_valid_lane1 = lane1_pts
                return lane1_pts, None, self.active_width_m
            elif x_l1 >= cu_norm:
                self.last_valid_lane2 = lane2_pts
                return None, lane2_pts, self.active_width_m
            elif err1 <= err2:
                self.last_valid_lane1 = lane1_pts
                return lane1_pts, None, self.active_width_m
            else:
                self.last_valid_lane2 = lane2_pts
                return None, lane2_pts, self.active_width_m


def clamp_safety_corridor_with_parked_obstacles(
    lane_l, lane_r, objects_3d, img_w=CAMERA_IMG_W, img_h=CAMERA_IMG_H, max_z_m=35.0
):
    """Kế thừa Phân hệ 2 + Nâng cấp Cộng hưởng 3D (1+3 -> 2):
    Co ngót hành lang an toàn Lane L & Lane R theo xe đỗ bên đường có lọc cự ly 3D (Z <= 35.0 m),
    tuyệt đối không can thiệp hay làm méo vạch vật lý Lane 1 / Lane 2."""
    if not objects_3d or not lane_l or not lane_r:
        return lane_l, lane_r, False
    cam = ADAS_CONFIG["camera"]
    cv_eff = float(cam["c_v_effective_px"])
    h_cam = float(cam["h_cam_m"])
    safe_margin_m = float(ADAS_CONFIG["vehicle"].get("safe_clearance_m", 0.45))
    ratio_m_to_px = float(cam["f_u_px"]) / max(1.0, float(cam["f_v_px"]))

    parked_left, parked_right = [], []
    for obj in objects_3d:
        lbl = str(obj.get("class", "")).lower()
        if lbl not in {"car", "truck", "van", "bus"}:
            continue
        # Điểm chạm cộng hưởng 3D (Phân hệ 3): Chỉ co ngót với xe ở cự ly gần <= max_z_m
        z_m = obj.get("distance_m", None)
        if z_m is not None and float(z_m) > float(max_z_m):
            continue
        bx = obj.get("bbox", [])
        if len(bx) != 4:
            continue
        xmin, ymin, xmax, ymax = bx
        cx_norm = (xmin + xmax) / (2.0 * float(img_w))
        cy_norm = ymax / float(img_h)
        if cy_norm < (cv_eff / float(img_h) + 0.05):
            continue
        if cx_norm < 0.44:
            parked_left.append((xmin / float(img_w), xmax / float(img_w), ymin / float(img_h), cy_norm))
        elif cx_norm > 0.52:
            parked_right.append((xmin / float(img_w), xmax / float(img_w), ymin / float(img_h), cy_norm))

    is_narrow = (len(parked_left) >= 1 and len(parked_right) >= 1) or len(parked_right) >= 2
    clamped_l, clamped_r = [], []
    for pl, pr in zip(lane_l, lane_r):
        xl, y = pl.x, pl.y
        xr = pr.x
        margin_px = (safe_margin_m / max(0.5, h_cam)) * max(5.0, y * float(img_h) - cv_eff) * ratio_m_to_px
        margin_norm = margin_px / float(img_w)
        for p_xmin, p_xmax, p_ymin, p_ymax in parked_left:
            if p_ymin <= y <= p_ymax:
                xl = max(xl, p_xmax + margin_norm)
        for p_xmin, p_xmax, p_ymin, p_ymax in parked_right:
            if p_ymin <= y <= p_ymax:
                xr = min(xr, p_xmin - margin_norm)
        if xr <= xl + 0.04:
            mid = (xl + xr) / 2.0
            xl, xr = max(0.0, mid - 0.025), min(1.0, mid + 0.025)
        clamped_l.append(LanePoint2D(x=float(np.clip(xl, 0.0, 1.0)), y=y))
        clamped_r.append(LanePoint2D(x=float(np.clip(xr, 0.0, 1.0)), y=y))
    return clamped_l, clamped_r, is_narrow


class StandaloneUFLDv2(nn.Module):
    """Kiến trúc thuần PyTorch UFLDv2 ResNet-18 (kế thừa nguyên bản Phân hệ 2 — Zero Git Clone):
    Khớp 100% 128 keys trong culane_res18.pth, ngõ ra 91,224 logits Hybrid Anchor."""
    def __init__(self, num_row=72, num_col=81, num_cell_row=200, num_cell_col=100, num_lanes=4):
        super().__init__()
        resnet = tv_models.resnet18(weights=None)
        self.conv1 = resnet.conv1
        self.bn1 = resnet.bn1
        self.relu = resnet.relu
        self.maxpool = resnet.maxpool
        self.layer1 = resnet.layer1
        self.layer2 = resnet.layer2
        self.layer3 = resnet.layer3
        self.layer4 = resnet.layer4
        self.total_dim = (num_cell_row * num_row + num_cell_col * num_col + 2 * num_row + 2 * num_col) * num_lanes
        self.pool = nn.Conv2d(512, 8, kernel_size=1)
        self.cls = nn.Sequential(
            nn.LayerNorm(4000),
            nn.Linear(4000, 2048),
            nn.ReLU(),
            nn.Linear(2048, self.total_dim)
        )

    def forward(self, x):
        feat = self.maxpool(self.relu(self.bn1(self.conv1(x))))
        feat = self.layer4(self.layer3(self.layer2(self.layer1(feat))))
        pooled = self.pool(feat)
        if pooled.shape[-2:] != (10, 50):
            pooled = nn.functional.adaptive_avg_pool2d(pooled, (10, 50))
        return self.cls(pooled.view(pooled.size(0), -1))


def load_ufld_model(checkpoint_path: Path, device: torch.device) -> nn.Module:
    """Nạp chuẩn 128 keys từ culane_res18.pth và kích hoạt Pure FP16 trên GPU."""
    model = StandaloneUFLDv2().to(device)
    if not checkpoint_path.exists():
        raise FileNotFoundError(f"[LaneAdapter FAIL-FAST] Không tìm thấy checkpoint: {checkpoint_path}")
    state = torch.load(str(checkpoint_path), map_location="cpu")
    if isinstance(state, dict) and "model" in state:
        state = state["model"]
    elif isinstance(state, dict) and "state_dict" in state:
        state = state["state_dict"]
    cleaned_state = {k.replace("module.", "").replace("model.", ""): v for k, v in state.items()}
    res = model.load_state_dict(cleaned_state, strict=False)
    if device.type == "cuda":
        model = model.half()
    model.eval()
    print(f"  [LaneAdapter] ✅ Nạp StandaloneUFLDv2 FP16 ({checkpoint_path.name} | Thiếu: {len(res.missing_keys)}, Thừa: {len(res.unexpected_keys)})")
    return model


def decode_ufld_predictions_dict(preds, W_orig=CAMERA_IMG_W, H_orig=CAMERA_IMG_H, exist_thresh=0.5, local_width=4, y_cutoff=215.0):
    """Giải mã 91,224 logits UFLDv2 thành Từ điển 4 làn {0, 1, 2, 3} sắp xếp chân trời -> capo."""
    if preds is None:
        return {}
    flat = preds.float().view(-1)
    if flat.numel() != 91224:
        raise ValueError(f"[UFLDv2 LỖI CHIỀU] Tensor trả về {flat.numel()} phần tử, không khớp 91,224 logits!")
    loc_row = flat[:57600].view(1, 200, 72, 4)
    loc_col = flat[57600:90000].view(1, 100, 81, 4)
    exist_row = flat[90000:90576].view(1, 2, 72, 4)
    exist_col = flat[90576:91224].view(1, 2, 81, 4)

    dev = loc_row.device
    prob_exist_row = torch.softmax(exist_row[0], dim=0)[1]
    prob_exist_col = torch.softmax(exist_col[0], dim=0)[1]
    c_anchors = np.linspace(0.0, 1.0, 81)
    decoded = {}

    for lane_idx in range(4):
        pts = []
        if lane_idx in (0, 3):
            for k in range(81):
                if float(prob_exist_col[k, lane_idx]) > exist_thresh:
                    col_pred = loc_col[0, :, k, lane_idx]
                    idx_max = int(torch.argmax(col_pred).item())
                    lo, hi = max(0, idx_max - local_width), min(100, idx_max + local_width + 1)
                    sub_soft = torch.softmax(col_pred[lo:hi], dim=0)
                    pos = torch.sum(sub_soft * torch.arange(lo, hi, device=dev).float()).item()
                    y_px = (pos / 99.0) * float(H_orig)
                    x_px = float(c_anchors[k]) * float(W_orig)
                    if y_px >= y_cutoff:
                        pts.append([x_px, y_px])
        if len(pts) < 16:
            pts = []
            for k in range(72):
                if float(prob_exist_row[k, lane_idx]) > exist_thresh:
                    row_pred = loc_row[0, :, k, lane_idx]
                    idx_max = int(torch.argmax(row_pred).item())
                    lo, hi = max(0, idx_max - local_width), min(200, idx_max + local_width + 1)
                    sub_soft = torch.softmax(row_pred[lo:hi], dim=0)
                    pos = torch.sum(sub_soft * torch.arange(lo, hi, device=dev).float()).item()
                    x_px = (pos / 199.0) * float(W_orig)
                    y_px = float(ALL_ROW_ANCHORS_Y[k]) * float(H_orig)
                    if y_px >= y_cutoff:
                        pts.append([x_px, y_px])
        if len(pts) >= 4:
            pts.sort(key=lambda p: p[1], reverse=False)
            decoded[lane_idx] = pts
    return decoded


def select_best_ego_lanes_from_dict(decoded_dict, img_w=CAMERA_IMG_W, img_h=CAMERA_IMG_H):
    """Chọn vạch trái/phải xe chủ tối ưu từ từ điển 4 làn (ưu tiên 1, 2; dự phòng 0, 3)."""
    cu = float(ADAS_CONFIG["camera"]["c_u_px"])
    left_pts, right_pts = None, None
    min_span = 0.08

    if 1 in decoded_dict and len(decoded_dict[1]) >= 4:
        raw_l = [[float(np.clip(p[0] / float(img_w), 0.0, 1.0)), float(np.clip(p[1] / float(img_h), 0.0, 1.0))] for p in decoded_dict[1]]
        if (raw_l[-1][1] - raw_l[0][1]) >= min_span and (raw_l[-1][0] * img_w) <= (cu + 45.0):
            left_pts = raw_l

    if 2 in decoded_dict and len(decoded_dict[2]) >= 4:
        raw_r = [[float(np.clip(p[0] / float(img_w), 0.0, 1.0)), float(np.clip(p[1] / float(img_h), 0.0, 1.0))] for p in decoded_dict[2]]
        if (raw_r[-1][1] - raw_r[0][1]) >= min_span and (raw_r[-1][0] * img_w) >= (cu - 45.0):
            right_pts = raw_r

    if left_pts is None and 0 in decoded_dict and len(decoded_dict[0]) >= 4:
        raw_0 = [[float(np.clip(p[0] / float(img_w), 0.0, 1.0)), float(np.clip(p[1] / float(img_h), 0.0, 1.0))] for p in decoded_dict[0]]
        if (raw_0[-1][0] * img_w) >= (cu * 0.35) and (raw_0[-1][1] - raw_0[0][1]) >= min_span:
            left_pts = raw_0

    if right_pts is None and 3 in decoded_dict and len(decoded_dict[3]) >= 4:
        raw_3 = [[float(np.clip(p[0] / float(img_w), 0.0, 1.0)), float(np.clip(p[1] / float(img_h), 0.0, 1.0))] for p in decoded_dict[3]]
        if (raw_3[-1][0] * img_w) <= (img_w - cu * 0.15) and (raw_3[-1][1] - raw_3[0][1]) >= min_span:
            right_pts = raw_3

    return left_pts, right_pts


def build_five_lane_system(
    lane1_pts, lane2_pts, w_road_m, history_queue, objects_3d=None,
    img_w=CAMERA_IMG_W, img_h=CAMERA_IMG_H, lead_guide_x_norm=None,
    is_intersection_open=False, enable_clamp_3d=True
):
    """Kế thừa nguyên bản Hệ 5 Làn (v2.1 perspective_ratio) của Phân hệ 2 + tích hợp 1+3 -> 2:
    - Lane 1 & Lane 2: Vạch vật lý thực tế (không sinh ảo khi thiếu).
    - Lane C: Tim hành lang an toàn 53 hàng neo (uốn theo phối cảnh Pinhole + Lead Guidance khi mất vạch).
    - Lane L & Lane R: Biên an toàn thân xe 2.20m + co ngót 3D theo xe đỗ lề đường.
    - Phán quyết LDW theo ISO 17361:2019 (ức chế cảnh báo STANDBY khi mất vạch hoặc giao lộ)."""
    cam = ADAS_CONFIG["camera"]
    cu = float(cam["c_u_px"])
    cu_norm = cu / float(img_w)
    cv_eff = float(cam["c_v_effective_px"])
    h_cam = float(cam["h_cam_m"])
    dy_hood = max(5.0, float(img_h) - cv_eff)
    ratio_px_to_m = float(cam["f_v_px"]) / max(1.0, float(cam["f_u_px"]))
    ratio_m_to_px = float(cam["f_u_px"]) / max(1.0, float(cam["f_v_px"]))
    w_safe_m = 2.20

    meas_d = None
    if lane1_pts is not None and lane2_pts is not None:
        c_road = (get_interp_x(lane1_pts, 1.0) + get_interp_x(lane2_pts, 1.0)) / 2.0
        meas_d = float(-(c_road - cu_norm) * float(img_w) * (h_cam / dy_hood) * ratio_px_to_m)
    elif lane1_pts is not None:
        w_px_hood = (w_road_m / h_cam) * dy_hood * ratio_m_to_px
        c_road = get_interp_x(lane1_pts, 1.0) + (w_px_hood / 2.0) / float(img_w)
        meas_d = float(-(c_road - cu_norm) * float(img_w) * (h_cam / dy_hood) * ratio_px_to_m)
    elif lane2_pts is not None:
        w_px_hood = (w_road_m / h_cam) * dy_hood * ratio_m_to_px
        c_road = get_interp_x(lane2_pts, 1.0) - (w_px_hood / 2.0) / float(img_w)
        meas_d = float(-(c_road - cu_norm) * float(img_w) * (h_cam / dy_hood) * ratio_px_to_m)

    if meas_d is not None and not np.isnan(meas_d):
        if history_queue:
            med = float(np.median(history_queue))
            history_queue.append(meas_d if abs(meas_d - med) <= 0.60 else med)
        else:
            history_queue.append(meas_d)
        if len(history_queue) > 5:
            history_queue.pop(0)
        d_stable = float(np.median(history_queue))
    elif history_queue:
        d_stable = float(np.median(history_queue))
    else:
        d_stable = 0.0
    d_stable = float(np.clip(d_stable, -0.95, 0.95))

    x_road_all = []
    for y_a in GROUND_ROW_ANCHORS_Y:
        y_f = float(y_a)
        dy_px = max(5.0, y_f * float(img_h) - cv_eff)
        w_half_norm = ((w_road_m / h_cam) * dy_px * ratio_m_to_px / 2.0) / float(img_w)
        if lane1_pts is not None and lane2_pts is not None:
            x_road_all.append((get_interp_x(lane1_pts, y_f) + get_interp_x(lane2_pts, y_f)) / 2.0)
        elif lane1_pts is not None:
            x_road_all.append(get_interp_x(lane1_pts, y_f) + w_half_norm)
        elif lane2_pts is not None:
            x_road_all.append(get_interp_x(lane2_pts, y_f) - w_half_norm)
        elif (not is_intersection_open) and (lead_guide_x_norm is not None):
            # Điểm chạm cộng hưởng 1+3 -> 2: Dẫn hướng nhẹ theo xe dẫn đầu khi mất cả 2 vạch
            alpha_far = float(np.clip((1.0 - y_f) / max(0.05, 1.0 - float(GROUND_ROW_ANCHORS_Y[0])), 0.0, 1.0))
            x_road_all.append(cu_norm + (lead_guide_x_norm - cu_norm) * (alpha_far ** 1.2) * 0.65)
        else:
            # Giao lộ mở rộng hoặc mất vạch không có xe dẫn đầu: giữ thẳng ổn định chống gập mỏ chim
            offset_px = ratio_m_to_px * (d_stable / max(0.5, h_cam)) * dy_px
            x_road_all.append((cu - offset_px) / float(img_w))

    hood_offsets = [cu_norm - x_road_all[-i] for i in range(1, min(5, len(x_road_all)) + 1)]
    d_ref_hood = float(np.median(hood_offsets)) if hood_offsets else 0.0
    w_real_hood = None
    if lane1_pts is not None and lane2_pts is not None:
        w_real_hood = abs(get_interp_x(lane2_pts, 1.0) - get_interp_x(lane1_pts, 1.0))
        if w_real_hood <= 0.05:
            w_real_hood = None

    center_pts = []
    for i_pt, y_a in enumerate(GROUND_ROW_ANCHORS_Y):
        y_f = float(y_a)
        if w_real_hood is not None and lane1_pts is not None and lane2_pts is not None:
            sc = float(np.clip(abs(get_interp_x(lane2_pts, y_f) - get_interp_x(lane1_pts, y_f)) / w_real_hood, 0.0, 1.0))
        else:
            dy_px = max(5.0, y_f * float(img_h) - cv_eff)
            sc = float(np.clip((dy_px / dy_hood) ** 1.15, 0.0, 1.0))
        x_c = float(np.clip(x_road_all[i_pt] + d_ref_hood * sc, 0.0, 1.0))
        center_pts.append([x_c, y_f])

    lane_l_raw, lane_r_raw = [], []
    for p in center_pts:
        y_val = float(p[1])
        dy_eff = max(5.0, y_val * float(img_h) - cv_eff)
        hw_norm = (((w_safe_m / h_cam) * dy_eff * ratio_m_to_px) / 2.0) / float(img_w)
        lane_l_raw.append(LanePoint2D(x=float(np.clip(p[0] - hw_norm, 0.0, 1.0)), y=y_val))
        lane_r_raw.append(LanePoint2D(x=float(np.clip(p[0] + hw_norm, 0.0, 1.0)), y=y_val))

    if enable_clamp_3d and objects_3d:
        max_z = float(ADAS_CONFIG["synergy"].get("obstacle_mask_max_z_m", 35.0))
        lane_l, lane_r, is_narrow = clamp_safety_corridor_with_parked_obstacles(
            lane_l_raw, lane_r_raw, objects_3d, img_w=img_w, img_h=img_h, max_z_m=max_z
        )
    else:
        lane_l, lane_r, is_narrow = lane_l_raw, lane_r_raw, False

    if (lane1_pts is None and lane2_pts is None) or is_intersection_open:
        ldw_status_str = "STANDBY"
        ldw_alert = False
    elif abs(d_stable) > LDW_ALERT_OFFSET_THRESHOLD:
        ldw_status_str = "WARNING_LEFT" if d_stable < 0 else "WARNING_RIGHT"
        ldw_alert = True
    else:
        ldw_status_str = "SAFE"
        ldw_alert = False

    # Chuyển về tọa độ pixel [x_px, y_px] phục vụ In-Lane Gating & HUD
    to_px = lambda plist: [[int(p.x * img_w), int(p.y * img_h)] for p in plist]
    return {
        "lane1_px": [[int(p[0] * img_w), int(p[1] * img_h)] for p in lane1_pts] if lane1_pts else [],
        "lane2_px": [[int(p[0] * img_w), int(p[1] * img_h)] for p in lane2_pts] if lane2_pts else [],
        "lane_c_px": [[int(p[0] * img_w), int(p[1] * img_h)] for p in center_pts],
        "lane_l_px": to_px(lane_l),
        "lane_r_px": to_px(lane_r),
        "is_narrow_street": is_narrow,
        "is_intersection_open": is_intersection_open,
        "w_road_m": round(float(w_road_m), 2),
        "ldw": {
            "lateral_offset_meters": round(float(d_stable), 3),
            "alert": bool(ldw_alert),
            "status": ldw_status_str
        }
    }


class LaneDetectionAdapter(BaseSubsystemAdapter):
    """Adapter Phân hệ 2 duy nhất (đã loại bỏ hoàn toàn bản polyfit cũ trùng lặp):
    - Chỉ đảm nhiệm suy luận GPU StandaloneUFLDv2 FP16 và giải mã Từ điển 4 làn {0, 1, 2, 3}."""
    def _load_model(self):
        self.lane_model = None
        if not DRY_RUN:
            self.lane_model = load_ufld_model(ACTIVE_MODEL_PATHS["lane"], torch.device(self.device))
        else:
            print("  [LaneAdapter] Chế độ DRY_RUN = True: Khởi tạo nhánh kiểm thử cú pháp.")

    def infer_raw_dict(self, frame_bgr):
        if torch.cuda.is_available():
            torch.cuda.synchronize()
        t0 = time.perf_counter()
        h, w = frame_bgr.shape[:2]
        y_cutoff = float(ADAS_CONFIG["image"].get("ground_horizon_cutoff_y_px", 215.0))
        crop_top = int(ADAS_CONFIG["image"].get("crop_top_y_px", int(h * 0.4)))

        if DRY_RUN:
            ys = np.linspace(y_cutoff, h - 1, 25)
            decoded = {
                1: [[float(w * 0.44 - w * 0.22 * (y - y_cutoff) / max(1.0, h - y_cutoff)), float(y)] for y in ys],
                2: [[float(w * 0.56 + w * 0.22 * (y - y_cutoff) / max(1.0, h - y_cutoff)), float(y)] for y in ys]
            }
            return decoded, (time.perf_counter() - t0) * 1000.0

        crop_img = frame_bgr[crop_top:, :]
        resized = cv2.resize(crop_img, (1600, 320), interpolation=cv2.INTER_LINEAR)
        rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
        tensor_in = torch.from_numpy(np.ascontiguousarray(rgb.transpose(2, 0, 1))).float().unsqueeze(0).to(self.device) / 255.0
        mean = torch.tensor([0.485, 0.456, 0.406], device=self.device).view(1, 3, 1, 1)
        std = torch.tensor([0.229, 0.224, 0.225], device=self.device).view(1, 3, 1, 1)
        tensor_in = (tensor_in - mean) / std
        if next(self.lane_model.parameters()).dtype == torch.float16:
            tensor_in = tensor_in.half()

        with torch.no_grad():
            preds = self.lane_model(tensor_in)
        decoded = decode_ufld_predictions_dict(preds, W_orig=w, H_orig=h, exist_thresh=0.50, y_cutoff=y_cutoff)

        if torch.cuda.is_available():
            torch.cuda.synchronize()
        return decoded, (time.perf_counter() - t0) * 1000.0


# ==============================================================================
# 3. PHÂN HỆ 3: DEPTH ANYTHING V2 FP16 + KALMAN CV 2x2 + OPTICAL LOOMING (KẾ THỪA PHÂN HỆ 3)
# ==============================================================================
class DepthTTCAdapter(BaseSubsystemAdapter):
    """Adapter Phân hệ 3 (kế thừa nguyên bản Cell 7 Phân hệ 3):
    - Baseline (CASE_1..3): Z_raw chưa hiệu chuẩn LiDAR + Hồi quy Theil-Sen cơ bản.
    - Custom (CASE_4):
      + Giải pháp 1: Adaptive ROI Inset 4 phía (20% ngang, 10% đỉnh, 25% đáy) trên GPU Tensor.
      + Giải pháp 2: Hiệu chuẩn OLS LiDAR 64 tia (Z_calib = 0.997823 * Z_raw + 0.059170).
      + Giải pháp 3: Kalman CV 2x2 thích nghi 3 vùng R(z) (0.053 / 0.271 / 3.388) +
        Ràng buộc gia tốc |a| <= 6.0 m/s^2 + Inertial Coasting Latch + Optical Looming TTC.
    """
    def _load_model(self):
        self.depth_model = None
        self.kalman_trackers = {}
        self.area_ema = {}
        self.area_history = {}
        self.theil_history = {}
        self.last_depth_map = None

        if not DRY_RUN:
            depth_path = ACTIVE_MODEL_PATHS["depth"]
            if not depth_path.exists():
                raise FileNotFoundError(f"[DepthAdapter FAIL-FAST] Không tìm thấy checkpoint: {depth_path}")
            from depth_anything_v2.dpt import DepthAnythingV2
            cfg_vits = {"encoder": "vits", "features": 64, "out_channels": [48, 96, 192, 384], "max_depth": 80.0}
            self.depth_model = DepthAnythingV2(**cfg_vits)
            self.depth_model.load_state_dict(torch.load(str(depth_path), map_location="cpu"))
            use_fp16 = str(self.device).startswith("cuda") and torch.cuda.is_available()
            self.depth_model = self.depth_model.to(device=self.device, dtype=torch.float16 if use_fp16 else torch.float32).eval()
            print(f"  [DepthAdapter] ✅ Nạp DepthAnythingV2 ViT-S ({self.mode} | Pure FP16={use_fp16}) từ {depth_path.name}")
        else:
            print("  [DepthAdapter] Chế độ DRY_RUN = True: Khởi tạo nhánh kiểm thử cú pháp.")

    def reset_state(self):
        """Xóa toàn bộ bộ đệm Kalman 2x2, Optical Looming và Theil-Sen khi chuyển sequence."""
        self.kalman_trackers.clear()
        self.area_ema.clear()
        self.area_history.clear()
        self.theil_history.clear()
        self.last_depth_map = None

    def _update_kalman_cv_2x2(self, tid, z_meas, timestamp_s):
        """Kế thừa nguyên bản Bộ lọc Kalman CV 2x2 (3 vùng sai số R LiDAR) + Inertial Coasting."""
        if tid not in self.kalman_trackers:
            self.kalman_trackers[tid] = {
                "x": np.array([float(z_meas), 0.0], dtype=np.float64),
                "P": np.diag([1.0, 4.0]),
                "last_ts": float(timestamp_s),
                "last_valid_ttc": None,
                "coast_count": 0
            }
            return float(z_meas), 0.0, None, False

        trk = self.kalman_trackers[tid]
        dt = max(0.01, min(0.5, float(timestamp_s) - trk["last_ts"]))
        trk["last_ts"] = float(timestamp_s)
        prev_v = float(trk["x"][1])

        F = np.array([[1.0, dt], [0.0, 1.0]], dtype=np.float64)
        q_a = 1.5
        G = np.array([0.5 * dt * dt, dt], dtype=np.float64)
        Q = np.outer(G, G) * (q_a ** 2)

        trk["x"] = F @ trk["x"]
        trk["P"] = F @ trk["P"] @ F.T + Q

        z_prior = max(1.0, float(trk["x"][0]))
        if z_prior < 15.0:
            R = 0.053
        elif z_prior <= 40.0:
            R = 0.271
        else:
            R = 3.388

        H = np.array([1.0, 0.0], dtype=np.float64)
        y_res = float(z_meas) - float(H @ trk["x"])
        S = float(H @ trk["P"] @ H.T) + R
        K = (trk["P"] @ H.T) / max(1e-6, S)

        trk["x"] = trk["x"] + K * y_res
        trk["P"] = (np.eye(2) - np.outer(K, H)) @ trk["P"]

        # Ràng buộc gia tốc vật lý ô tô |a| <= 6.0 m/s^2
        max_dv = float(ADAS_CONFIG["depth_calibration"].get("max_accel_mps2", 6.0)) * dt
        v_clamped = float(np.clip(trk["x"][1], prev_v - max_dv, prev_v + max_dv))
        trk["x"][1] = v_clamped

        z_est = max(0.5, float(trk["x"][0]))
        v_closing = -v_clamped
        is_coasting = False

        if v_closing > 0.30:
            ttc_val = max(0.1, round(z_est / v_closing, 2))
            trk["last_valid_ttc"] = ttc_val
            trk["coast_count"] = 0
        elif -0.50 <= v_closing <= 0.30:
            if trk["last_valid_ttc"] is not None and trk["coast_count"] < 4:
                ttc_val = trk["last_valid_ttc"]
                trk["coast_count"] += 1
                is_coasting = True
            else:
                ttc_val = None
        else:
            ttc_val = None
            trk["last_valid_ttc"] = None
            trk["coast_count"] = 0

        return round(z_est, 2), round(v_clamped, 2), ttc_val, is_coasting

    def _compute_optical_looming_ttc(self, tid, bbox, timestamp_s):
        """Kế thừa nguyên bản Optical Looming TTC kết hợp EMA diện tích hộp bao."""
        raw_area = max(1.0, float((bbox[2] - bbox[0]) * (bbox[3] - bbox[1])))
        cur_ema = 0.70 * raw_area + 0.30 * self.area_ema.get(tid, raw_area)
        self.area_ema[tid] = cur_ema
        hist = self.area_history.setdefault(tid, [])
        hist.append((float(timestamp_s), cur_ema))
        if len(hist) > 8:
            hist.pop(0)
        if len(hist) >= 2:
            dt_a = hist[-1][0] - hist[0][0]
            d_a = hist[-1][1] - hist[0][1]
            if dt_a > 1e-4 and d_a > 1.0:
                return round(float(cur_ema / max(1.0, d_a / dt_a)), 1)
        return None

    def _compute_theil_sen_ttc(self, tid, z_meas, timestamp_s):
        """Hồi quy trung vị Theil-Sen cho nhánh Baseline (CASE_1..3)."""
        hist = self.theil_history.setdefault(tid, [])
        hist.append((float(timestamp_s), float(z_meas)))
        if len(hist) > 8:
            hist.pop(0)
        if len(hist) < 2:
            return round(float(z_meas), 2), 0.0, None
        slopes = []
        for i in range(len(hist) - 1):
            for j in range(i + 1, len(hist)):
                dt = hist[j][0] - hist[i][0]
                if dt > 0.05:
                    slopes.append((hist[j][1] - hist[i][1]) / dt)
        v_rel = round(float(np.median(slopes)), 2) if slopes else 0.0
        ttc_val = max(0.1, round(float(z_meas) / abs(v_rel), 2)) if v_rel < -0.30 else None
        return round(float(z_meas), 2), v_rel, ttc_val

    def infer(self, frame_bgr, tracks, frame_id, timestamp_s):
        if torch.cuda.is_available():
            torch.cuda.synchronize()
        t0 = time.perf_counter()
        h, w = frame_bgr.shape[:2]

        if DRY_RUN:
            # Sinh bản đồ độ sâu mặt phẳng Pinhole vật lý cho nhánh kiểm thử cú pháp
            cam = ADAS_CONFIG["camera"]
            yy = np.arange(h, dtype=np.float32)[:, None]
            dy = np.maximum(5.0, yy - float(cam["c_v_px"]))
            self.last_depth_map = np.broadcast_to(
                np.clip((float(cam["f_v_px"]) * float(cam["h_cam_m"])) / dy, 2.0, 80.0), (h, w)
            ).copy()
            objects_3d = []
            for trk in tracks:
                tid = trk["track_id"]
                z_m = 18.5 if tid == 1 else 28.0
                ttc_v = 1.90 if tid == 1 else None
                objects_3d.append({
                    **trk,
                    "distance_m": z_m, "lateral_x_m": 0.15 if tid == 1 else 3.4,
                    "relative_speed_mps": -3.1 if tid == 1 else 0.0,
                    "ttc_s": ttc_v, "looming_ttc_s": 2.4 if tid == 1 else None,
                    "is_coasting": False,
                    "risk_level": "CAUTION" if ttc_v else "SAFE",
                    "alert_code": "FCW_L1" if ttc_v else None
                })
            dt_tot = (time.perf_counter() - t0) * 1000.0
            return objects_3d, self.last_depth_map, dt_tot, dt_tot, 0.0

        # 1. Tiền xử lý 518px GPU Pure FP16 (kế thừa nguyên bản Phân hệ 3)
        scale = 518.0 / max(h, w)
        new_w, new_h = 518, max(14, int(round(h * scale / 14.0)) * 14)
        resized = cv2.resize(frame_bgr, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
        rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
        use_fp16 = str(self.device).startswith("cuda") and torch.cuda.is_available()
        dtype_calc = torch.float16 if use_fp16 else torch.float32

        tensor_in = torch.from_numpy(rgb).permute(2, 0, 1).unsqueeze(0).to(self.device, non_blocking=True)
        mean_gpu = torch.tensor([0.485, 0.456, 0.406], device=self.device, dtype=dtype_calc).view(1, 3, 1, 1)
        std_gpu = torch.tensor([0.229, 0.224, 0.225], device=self.device, dtype=dtype_calc).view(1, 3, 1, 1)
        tensor_in = (tensor_in.to(dtype_calc) / 255.0 - mean_gpu) / std_gpu

        with torch.no_grad(), amp_autocast(enabled=use_fp16):
            d_pred = self.depth_model(tensor_in)
            if d_pred.ndim == 3:
                d_pred = d_pred.unsqueeze(1)
            d_full = torch.nn.functional.interpolate(d_pred, size=(h, w), mode="bilinear", align_corners=True)[0, 0]

        if torch.cuda.is_available():
            torch.cuda.synchronize()
        t_dep_end = time.perf_counter()
        dt_depth = (t_dep_end - t0) * 1000.0

        # Chuyển bản đồ độ sâu sang numpy 1 lần cho bộ phân tích mặt đường 1+3 -> 2
        self.last_depth_map = d_full.float().cpu().numpy()

        # 2. Trích xuất ROI 4 phía ngay trên GPU Tensor & Tính TTC (Kalman 2x2 hoặc Theil-Sen)
        t_ttc0 = time.perf_counter()
        cal = ADAS_CONFIG["depth_calibration"]
        cam = ADAS_CONFIG["camera"]
        alpha_cal = float(cal["lidar_alpha"]) if self.mode == "custom" else 1.0
        beta_cal = float(cal["lidar_beta"]) if self.mode == "custom" else 0.0
        rx, rt, rb = float(cal["roi_inset_x"]), float(cal["roi_inset_top"]), float(cal["roi_inset_bottom"])

        objects_3d = []
        for trk in tracks:
            if not trk.get("is_collision_target", True):
                continue
            tid = trk["track_id"]
            x1, y1, x2, y2 = [max(0, int(v)) for v in trk["bbox"]]
            x2, y2 = min(w, x2), min(h, y2)
            bw, bh = max(1, x2 - x1), max(1, y2 - y1)

            # Adaptive ROI Inset 4 phía (20% ngang, 10% đỉnh, 25% đáy) kế thừa nguyên bản Phân hệ 3
            ix1 = int(x1 + rx * bw)
            ix2 = max(ix1 + 1, int(x2 - rx * bw))
            iy1 = int(y1 + rt * bh)
            iy2 = max(iy1 + 1, int(y2 - rb * bh))
            roi_gpu = d_full[iy1:iy2, ix1:ix2]
            raw_z = float(torch.median(roi_gpu).item()) if roi_gpu.numel() > 0 else 25.0
            calib_z = max(1.0, alpha_cal * raw_z + beta_cal)
            lat_x_m = round((((x1 + x2) / 2.0 - float(cam["c_u_px"])) * calib_z) / max(1.0, float(cam["f_u_px"])), 2)

            if self.mode == "custom":
                z_est, v_rel, ttc_val, is_coast = self._update_kalman_cv_2x2(tid, calib_z, timestamp_s)
                looming_ttc = self._compute_optical_looming_ttc(tid, trk["bbox"], timestamp_s)
            else:
                z_est, v_rel, ttc_val = self._compute_theil_sen_ttc(tid, calib_z, timestamp_s)
                is_coast, looming_ttc = False, None

            # Phân cấp rủi ro sơ bộ ISO 15623 (sẽ được chốt lại sau In-Lane Gating ở Chặng 4)
            if (ttc_val is not None and ttc_val <= FCW_CRITICAL_TTC_THRESHOLD and z_est <= 35.0) or z_est <= 3.5:
                risk, code = "CRITICAL_BRAKE", "FCW_L2_URGENT"
            elif (ttc_val is not None and ttc_val <= FCW_ALERT_TTC_THRESHOLD and z_est <= 40.0) or z_est <= 10.0:
                risk, code = "CAUTION", "FCW_L1"
            else:
                risk, code = "SAFE", None

            objects_3d.append({
                **trk,
                "distance_m": z_est,
                "lateral_x_m": lat_x_m,
                "relative_speed_mps": v_rel,
                "ttc_s": ttc_val,
                "looming_ttc_s": looming_ttc,
                "is_coasting": is_coast,
                "risk_level": risk,
                "alert_code": code
            })

        dt_ttc = (time.perf_counter() - t_ttc0) * 1000.0
        total_ms = (time.perf_counter() - t0) * 1000.0
        return objects_3d, self.last_depth_map, total_ms, dt_depth, dt_ttc

print("🎉 [CELL 3 SUCCESS] Đã khởi tạo sạch 3 Adapter kế thừa nguyên bản (Zero Duplicate Code)!")
```
