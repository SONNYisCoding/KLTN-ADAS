# RULE 00: MASTER PIPELINE CONTRACTS & CROSS-SUBSYSTEM FUSION

> **Phạm vi áp dụng**: Full Pipeline Replay, Fusion Engine, Deliverables & Nghiệm thu Tổng thể.  
> **Tài liệu nền tảng**: `src/adas_baselines/contracts.py`, `Tiến độ.txt`.

---

## 1. Hợp Đồng Dữ Liệu Giữa Các Phân Hệ (Data Contracts Interface)

Mọi module thành phần khi kết nối vào Master Pipeline BẮT BỘC phải tuân thủ chuẩn giao diện sau:

### 1.1. Giao diện Đầu ra Phân hệ 1 (Detection & Tracking Output)
```python
@dataclass
class DetectionTrackOutput:
    frame_idx: int
    track_id: int               # ID duy nhất xuyên suốt thời gian
    class_id: int               # 0..9 theo BDD100K 10-class taxonomy
    class_name: str             # pedestrian, car, truck, bus, motorcycle, bicycle...
    bbox_xyxy: Tuple[float, float, float, float]  # [x1, y1, x2, y2] pixel coordinates
    confidence: float           # Detector confidence score [0.0, 1.0]
    is_confirmed: bool          # ByteTrack confirmed track state
```

### 1.2. Giao diện Đầu ra Phân hệ 2 (Lane Detection Output)
```python
@dataclass
class LaneDetectionOutput:
    frame_idx: int
    lanes: Dict[int, List[Tuple[float, float]]]  # {lane_idx: [(x, y), ...]} với lane_idx in {0, 1, 2, 3}
    ego_left_idx: int = 1       # Luôn khóa ID 1 cho Left-ego
    ego_right_idx: int = 2      # Luôn khóa ID 2 cho Right-ego
    ego_center_x: float         # Hoành độ tâm làn tại đáy nắp ca-pô
    lane_width_px: float        # Bề rộng làn đo được tại nắp ca-pô
    ldw_state: str              # "NORMAL", "WARNING_LEFT", "WARNING_RIGHT", "DEPARTURE"
    is_virtual_fallback: bool   # True nếu đang dùng hành lang xe chủ nội suy
```

### 1.3. Giao diện Đầu ra Phân hệ 3 (Depth & TTC Output)
```python
@dataclass
class DepthTtcOutput:
    track_id: int
    raw_depth_m: float          # Trung vị độ sâu thô từ Depth Anything V2
    calibrated_depth_m: float   # Cự ly sau hiệu chuẩn tuyến tính LiDAR: alpha * Z + beta
    relative_velocity_mps: float # Vận tốc tương đối dọc trục Z: dz / dt (âm = đang tiến lại gần)
    filtered_distance_m: float  # Cự ly sau lọc 1D Adaptive Kalman Filter
    ttc_seconds: Optional[float] # TTC = d / (-v_rel) khi v_rel < -0.5 m/s, ngược lại None
    risk_level: str             # "SAFE", "CAUTION", "CRITICAL_BRAKE"
    alert_code: Optional[str]   # None, "FCW_L1", "FCW_L2_URGENT"
```

---

## 2. Ngân Sách Độ Trễ Thời Gian Thực (Real-Time Latency Budget)

Hệ thống hướng tới năng lực Only-Vision Real-Time ADAS với chuẩn tối thiểu **30 FPS (Độ trễ toàn trình <= 35ms)** trên phần cứng mục tiêu (GPU NVIDIA T4 / RTX 3060/4060):

| Phân Hệ / Thành Phần | Mô Hình / Thuật Toán | Ngân Sách Thời Gian Tối Đa |
| :--- | :--- | :--- |
| **Phân hệ 1 (Detection)** | YOLOv10s FP16 / TensorRT | **<= 12.0 ms** |
| **Phân hệ 1 (Tracking)** | ByteTrack (Kalman Box Association) | **<= 2.0 ms** |
| **Phân hệ 2 (Lane Detection)** | UFLDv2 ResNet-18 (518x288 / 800x288) | **<= 8.0 ms** |
| **Phân hệ 3 (Monocular Depth)** | Metric Depth Anything V2 (Max edge 518px) | **<= 12.0 ms** |
| **Phân hệ 3 (TTC & Kalman)** | 1D Adaptive Kalman Filter + ISO 15623 | **<= 0.5 ms** |
| **Master Fusion Engine** | Spatial Gating + Corridor Filtering + Fusion | **<= 0.5 ms** |
| **TỔNG TOÀN HỆ THỐNG** | **Full Vision ADAS Perception** | **<= 35.0 ms (>= 28.5 - 35+ FPS)** |

---

## 3. Giao Thức Lọc Không Gian & Cảnh Báo Va Chạm (Lateral In-Lane Gating)

1. **Nguyên lý An toàn Thực tế**:
   - Camera quan sát thấy hàng chục phương tiện cùng lúc, nhưng hệ thống FCW chỉ được cảnh báo phương tiện đe dọa va chạm trực tiếp với xe chủ.
   - Các phương tiện ở làn ngược chiều, làn bên cạnh hoặc vỉa hè PHẢI BỊ LOẠI BỎ khỏi luồng cảnh báo khẩn cấp.
2. **Thuật toán Lateral In-Lane Gating**:
   - Sử dụng đa giác tạo bởi 2 vạch làn chủ `{1: Left-ego, 2: Right-ego}` (hoặc hành lang ảo xe chủ `Ego-Corridor` khi không có vạch đường).
   - Kiểm tra điểm tiếp đất của bánh xe hoặc tâm đáy Bounding Box `(x_bottom_mid, y_bottom)`.
   - Nếu tâm đáy nằm trong hành lang chủ -> Đưa vào nhóm **In-Path Target** và tính toán TTC khẩn cấp.
   - Nếu nằm ngoài hành lang -> Đánh nhãn **Out-of-Path Target**, chỉ bám vết độ sâu nền tảng, không kích hoạt còi/đèn cảnh báo FCW.

---

## 4. Tách Rời Tuyệt Đối: GPU Perception vs CPU Render/HUD

- **Pha 1 (GPU Perception Stream)**:
  + Chạy toàn bộ suy luận 3 mô hình liên tục trên GPU.
  + Đo đạc chính xác độ trễ từng phân hệ bằng `torch.cuda.Event` hoặc `torch.cuda.synchronize()`.
  + Ghi metadata, trajectories và log ra file đĩa (JSONL, CSV).
  + Giữ GPU ở trạng thái hiệu năng cao liên tục, không bị nghẽn bởi I/O hay mã hóa video.
- **Pha 2 (Async UI / HUD Video Render)**:
  + Đọc lại ảnh và metadata từ Pha 1.
  + Vẽ các thành phần đồ họa (vạch làn đa giác, BBox 3D, thanh đo TTC, dải banner cảnh báo).
  + Ghi video MP4 chuẩn H.264 độc lập.
  + Bóc tách minh bạch trên Banner: `GPU Latency: xx.x ms (xx FPS)` và `UI Render: yy.y ms`.

---

## 5. Quy Chuẩn Đóng Gói Niêm Phong Tái Lập (Run Manifest v1.0.0)

Mọi gói bàn giao (`artifacts_*.zip`) BẮT BỘC phải chứa:
1. `run_manifest.json` theo đúng Schema v1.0.0 (`src/adas_baselines/contracts.py`).
2. Tệp băm xác thực toàn vẹn `SHA256SUMS.txt`.
3. Tệp quỹ đạo `trajectories_*.jsonl`, tracking summaries, raw logs và bảng Pareto.
4. Tuyệt đối không nạp tệp rỗng hoặc đóng gói danh sách ảo mà không có file thực tế trên đĩa.
