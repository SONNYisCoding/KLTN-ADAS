# KẾ HOẠCH THIẾT KẾ CHI TIẾT LUỒNG DỮ LIỆU HỆ THỐNG TÍCH HỢP TOÀN DIỆN (MASTER PIPELINE V2.1)

> **Kiến trúc**: Phân tầng Hiệp đồng Tiến dần (Hierarchical Cascaded Synergistic Fusion) + Tái sử dụng 100% Thành phần Thực nghiệm Đã Nghiệm Thu  
> **Luồng cốt lõi**: `Phân hệ 1 (Det & Track 10 lớp)` $\to$ `Phân hệ 3 (Depth 518px + LiDAR Calib + 1D Adaptive Kalman + Lead Gate)` $\to$ `Phân hệ 2 (UFLDv2 Lean v3.0 + Multi-Cue Corridor)` $\to$ `Master Decision Engine (3-Point FCW + Near-Zone LDW)`  
> **Chế độ vận hành**: Hỗ trợ kép **Live GPU Inference** và **Precomputed Handoff Cache** (`trajectories_yolov10s.jsonl` / `pipeline_replay_frames.csv`).  
> **Tiêu chuẩn tuân thủ**: Contract `FrameRecord v1.0.0` (tương thích ngược 100%), ISO 15623 (FCW: `1.6s / 2.7s`), ISO 17361 (LDW + TLC), Ngân sách thời gian thực $\le 35.0\text{ ms}$ ($\ge 30\text{ FPS}$).

---

## 1. Động Lực Chuyển Đổi Kiến Trúc (Từ Song Song Độc Lập Sang Phân Tầng Hiệp Đồng)

Trong kiến trúc v1.0 (3 nhánh chạy song song độc lập), Phân hệ 2 (Lane Detection) thực thi đầu tiên trong trạng thái "mù ngữ cảnh": không biết vị trí phương tiện phía trước, không biết vùng bị che khuất (occlusion), và không có ranh giới vật lý của các xe làn bên. Hệ quả là khi vạch sơn bị mờ, đứt quãng hoặc bị xe khác che lấp, Phân hệ 2 dễ bắt nhầm vạch lề đường ($W > 3.75\text{m}$) hoặc mất phương hướng, kéo theo sai số lan truyền sang bài toán lọc vật thể trong làn (`in_ego_lane`) của cảnh báo va chạm FCW.

**Kiến trúc Master Pipeline v2.0** đảo ngược thứ tự thực thi nhằm tận dụng tối đa sự hiệp đồng giữa 3 phân hệ:
1. **Phân hệ 1 chạy trước** để định vị và bám vết toàn bộ phương tiện động/tĩnh theo thời gian (`Track ID`).
2. **Phân hệ 3 chạy kế tiếp** sử dụng BBox từ Phân hệ 1 để tái cấu trúc không gian 3D (tọa độ thực địa $X, Y, Z$, vận tốc tương đối, TTC) và trích xuất mặt đường lái được (3D Ground Free-Space) cùng Xe dẫn đường đã kiểm duyệt (Validated Lead Vehicle).
3. **Phân hệ 2 chạy thứ ba** kết hợp ngõ ra thô của mô hình UFLDv2 (CULane) với toàn bộ tri thức 3D từ Phân hệ 1 & 3 để lọc nhiễu vạch lề, bắc cầu vùng che khuất, và tổng hợp hành lang xe chủ theo cơ chế Bầu chọn Đa Giả thuyết.
4. **Động cơ Quyết định (Stage 4)** sử dụng hành lang 5 làn hoàn chỉnh để thực hiện lọc không gian 3 điểm tiếp đất (3-Point Ground Patch In-Lane Gating) và phát cảnh báo kép LDW + FCW.

---

## 2. Sơ Đồ Kiến Trúc Luồng Dữ Liệu Tổng Thể (End-to-End Data Flow)

```mermaid
flowchart TD
    IN["Khung hình Video RGB/BGR (t)<br/>KITTI 1242x375 | Timestamp (s)"]

    subgraph S1 ["STAGE 1: PHÂN HỆ 1 — DETECTION & TRACKING (<= 9.5 ms)"]
        M1_DET["YOLOv10s FP16 (NMS-Free)<br/>BDD100K 10-Class Taxonomy"]
        M1_TRK["ByteTrack Two-Stage Association<br/>Quản lý Track ID xuyên suốt thời gian"]
        M1_DET --> M1_TRK
    end

    subgraph S2 ["STAGE 2: PHÂN HỆ 3 — DEPTH 3D, KINEMATICS & LEAD GATE (<= 12.5 ms)"]
        M3_DEP["Metric Depth Anything V2 (ViT-S)<br/>Khóa cạnh dài 518px -> Depth Map Z(u,v)"]
        M3_3D["Tái cấu trúc 3D & Động học:<br/>• Adaptive ROI Inset 20% + LiDAR Calib<br/>• 1D Adaptive Kalman -> v_rel, v_lat, TTC"]
        M3_FS["Trích xuất Biên Mặt Đường 3D<br/>(3D Ground Free-Space Boundaries)"]
        M3_GATE["Cổng Kiểm Duyệt Xe Dẫn Đường 3 Tầng:<br/>1. Bẫy Đánh võng (|v_lat| > 0.6 m/s)<br/>2. Bẫy Rời làn (|X_lead| > 1.2 m)<br/>3. Bẫy Vi phạm biên 3D (Leo lề)"]
        M3_DEP --> M3_3D
        M3_DEP --> M3_FS
        M3_3D --> M3_GATE
        M3_FS --> M3_GATE
    end

    subgraph S3 ["STAGE 3: PHÂN HỆ 2 — SYNERGISTIC LANE & CORRIDOR (<= 5.0 ms)"]
        M2_NN["UFLDv2 ResNet-18 Pure PyTorch FP16<br/>Giải mã Dict {0, 1, 2, 3} | 53 Hàng neo"]
        M2_FILT["Lọc Vạch Hiệp Đồng:<br/>• Rào chắn 3D Xe Bên (Lateral Obstacle Gating)<br/>• Phân giải Bất đối xứng [2.20m, 3.75m]<br/>• Bắc cầu Vùng Che khuất (Occlusion Bridge)"]
        M2_FUSE["Bầu Chọn Đa Giả Thuyết (Multi-Cue Fusion):<br/>w_lane * H1 (Vạch) + w_lead * H2 (Xe trước)<br/>+ w_ego * H3 (Quán tính & Mặt đường 3D)"]
        M2_5L["Dựng Hệ Thống 5 Làn Tinh Gọn:<br/>• Lane 1, 2 (Vạch thật sạch)<br/>• Lane C (Pinhole Coupling, W_road = 3.50m)<br/>• Lane L, R (Vệt bánh xe 1.82m)"]
        M2_LDW["Phán quyết LDW Gated Near-Zone<br/>(26 hàng ca-pô | ISO 17361)"]
        M2_NN --> M2_FILT --> M2_FUSE --> M2_5L --> M2_LDW
    end

    subgraph S4 ["STAGE 4: MASTER DECISION & DECOUPLED OUTPUT (<= 0.5 ms)"]
        D_GATE["3-Point Ground Patch In-Lane Gating<br/>(Bánh trái, Tâm đáy, Bánh phải > 35%)"]
        D_WARN["Hợp nhất Cảnh báo Kép:<br/>• FCW (ISO 15623: L1 <= 2.7s, L2 <= 1.6s)<br/>• LDW (ISO 17361: Safe/Caution/Warn/Standby)"]
        D_REC["Xuất FrameRecord v1.0.0 (JSONL/CSV)<br/>Pha 2 CPU Async Render Video MP4 HUD"]
        D_GATE --> D_WARN --> D_REC
    end

    IN --> M1_DET
    IN --> M3_DEP
    IN --> M2_NN

    M1_TRK -- "Packet 1: Track2DList" --> M3_3D
    M1_TRK -- "BBox Che khuất" --> M2_FILT
    M3_3D -- "Packet 2: Objects3D" --> M2_FILT
    M3_FS -- "Biên Mặt Đường 3D" --> M2_FUSE
    M3_GATE -- "Validated Lead Trail" --> M2_FUSE

    M2_5L -- "Packet 3: FiveLaneCorridor" --> D_GATE
    M3_3D -- "Objects3D + TTC" --> D_GATE
    M2_LDW -- "LDW State" --> D_WARN
```

---

## 3. Đặc Tả Chi Tiết Hợp Đồng Dữ Liệu Trung Gian (Inter-Stage Data Packets)

Để bảo đảm tính mô-đun hóa cao, tương thích 100% với **4 kịch bản đối chứng (`CASE_1` $\to$ `CASE_4`)** và hợp đồng `FrameRecord v1.0.0`, dữ liệu truyền giữa các tầng được chuẩn hóa bằng 4 gói tin bất biến (`@dataclass(frozen=True)`):

### 3.1. Gói tin 1: `Stage1TrackOutput` (Phân hệ 1 $\to$ Phân hệ 3 & Phân hệ 2)
Giữ trọn vẹn **10 lớp BDD100K** (Rule 01: `pedestrian, rider, car, truck, bus, train, motorcycle, bicycle, traffic light, traffic sign`), phân tách rõ cờ `is_collision_target` (8 lớp xe/người) để không tính TTC cho đèn giao thông/biển báo.
```python
@dataclass(frozen=True)
class Track2DItem:
    track_id: int
    class_id: int                   # 0..9 (BDD100K 10-class taxonomy)
    class_name: str                 # Đủ 10 lớp chuẩn BDD100K
    bbox_xyxy: Tuple[float, float, float, float]  # [x1, y1, x2, y2] pixel
    confidence: float               # [0.0, 1.0]
    is_confirmed: bool
    is_vehicle: bool                # True nếu thuộc {car, truck, bus, train, motorcycle}
    is_collision_target: bool       # True nếu thuộc 8 lớp xe/người (loại trừ traffic light/sign khỏi TTC)

@dataclass(frozen=True)
class Stage1Output:
    frame_id: str
    source_mode: str                # "LIVE_GPU" hoặc "PRECOMPUTED_CACHE"
    tracks: List[Track2DItem]
    det_latency_ms: float
    track_latency_ms: float
```

### 3.2. Gói tin 2: `Stage2SpatialOutput` (Phân hệ 3 $\to$ Phân hệ 2 & Stage 4)
Tái sử dụng 100% chuẩn Phân hệ 3 (Rule 03): **Adaptive ROI Inset 20%** (`torch.median` trên GPU), **Hiệu chuẩn Tuyến tính LiDAR 64 tia** ($Z_{\text{calib}} = \alpha Z_{\text{pred}} + \beta$), **1D Adaptive Kalman Filter** ($R(z)$ thích nghi, Inertial State Latching 1–3 frames, chặn gia tốc $|a| \le 6.0\text{ m/s}^2$) và chuẩn **ISO 15623** ($v_{\text{rel}} < -0.5\text{ m/s}$, L2 $\le 1.6\text{s}$, L1 $\le 2.7\text{s}$):

```python
@dataclass(frozen=True)
class Object3DItem:
    track_id: int
    class_name: str
    bbox_xyxy: Tuple[float, float, float, float]
    raw_depth_m: float              # Trung vị GPU từ Adaptive ROI Inset 20%
    calibrated_z_m: float           # Z_calib = alpha * Z_pred + beta (LiDAR 64-beam)
    lateral_x_m: float              # X = (u_center - c_u) * Z / f_u (mét, ISO 8855)
    width_m: float                  # Bề rộng ước lượng theo phối cảnh
    v_rel_mps: float                # Vận tốc tương đối dọc trục Z (1D Adaptive Kalman)
    v_lat_mps: float                # Vận tốc trôi ngang dọc trục X (phát hiện đánh võng)
    ttc_seconds: Optional[float]    # TTC = Z / (-v_rel) khi v_rel < -0.5 m/s
    is_static_obstacle: bool        # Xe đỗ lề đường / chướng ngại vật tĩnh
    risk_level: str                 # "SAFE", "CAUTION", "CRITICAL_BRAKE"
    alert_code: Optional[str]       # None, "FCW_L1", "FCW_L2_URGENT"

@dataclass(frozen=True)
class ValidatedLeadVehicle:
    exists: bool                    # True chỉ khi vượt qua đủ 3 tầng Kiểm duyệt Bất thường
    track_id: Optional[int]
    current_x_m: float              # Hoành độ 3D hiện tại
    current_z_m: float              # Cự ly 3D hiện tại
    v_lat_mps: float
    trail_3d_points: List[Tuple[float, float]]  # Quỹ đạo Breadcrumb Trail [(X_m, Z_m), ...]
    confidence_score: float         # [0.0, 1.0] (0.0 nếu bị Cổng Anomaly loại bỏ)
    rejection_reason: str           # "VALID", "NO_LEAD", "ERRATIC_SWERVE", "LANE_DIVERGENCE", "OUT_OF_ROAD"

@dataclass(frozen=True)
class GroundFreeSpace:
    left_edge_x_m: float            # Biên mặt đường phẳng bên trái tại ca-pô (mét)
    right_edge_x_m: float           # Biên mặt đường phẳng bên phải tại ca-pô (mét)
    center_offset_m: float          # Tâm khoảng trống lái được
    confidence: float               # Độ tin cậy (0.0 ở chế độ PRECOMPUTED_CACHE không có depth_map)

@dataclass(frozen=True)
class Stage2Output:
    source_mode: str                # "LIVE_GPU" hoặc "PRECOMPUTED_CACHE"
    objects_3d: List[Object3DItem]
    lead_vehicle: ValidatedLeadVehicle
    free_space: GroundFreeSpace
    depth_latency_ms: float
    ttc_latency_ms: float
```

### 3.3. Gói tin 3: `Stage3LaneOutput` (Phân hệ 2 $\to$ Stage 4)
Tái sử dụng trọn vẹn thành quả Phân hệ 2 Lean v3.0 (`StandaloneUFLDv2` FP16, `decode_ufld_predictions_dict {0,1,2,3}`, 53 hàng neo `reverse=False`, `spec_setup.yaml`, vệt bánh xe `1.82m`, Disambiguation `[2.20m, 3.75m]`, LDW Gated Near-Zone 26 hàng) và bổ sung đầy đủ chỉ số `v_lat_ego_mps`, `time_to_lane_crossing_s` (TLC) theo Đề cương FA26AI50:
```python
@dataclass(frozen=True)
class Stage3Output:
    raw_lanes_dict: Dict[int, List[Tuple[float, float]]]  # {0, 1, 2, 3} chuẩn thứ tự chân trời -> ca-pô
    lane_1_clean: List[Tuple[float, float]]               # Vạch trái thật sau lọc 3D & Clamping
    lane_2_clean: List[Tuple[float, float]]               # Vạch phải thật sau lọc 3D & Clamping
    lane_c: List[Tuple[float, float]]                     # Tim hành lang xe chủ (53 hàng neo)
    lane_l: List[Tuple[float, float]]                     # Biên bánh xe trái (1.82m từ spec_setup.yaml)
    lane_r: List[Tuple[float, float]]                     # Biên bánh xe phải (1.82m từ spec_setup.yaml)
    fusion_weights: Dict[str, float]                      # {"w_lane": .., "w_lead": .., "w_ego": ..}
    active_mode: str                                      # "VISION_LANE", "LEAD_GUIDED", "EGO_INERTIAL"
    lateral_offset_m: float                               # Độ lệch tâm ngang xe chủ (mét)
    v_lat_ego_mps: float                                  # Vận tốc trôi ngang xe chủ (m/s)
    time_to_lane_crossing_s: float                        # Thời gian chạm vạch TLC (giây, ISO 17361)
    curvature_radius_m: float                             # Bán kính cong đường R (mét, CSW)
    ldw_status: str                                       # "safe", "caution", "warning_left", "warning_right", "standby"
    lane_latency_ms: float
```

### 3.4. Bộ Chuyển Đổi Tương Thích Ngược (`FrameRecord v1.0.0` Serializer)
Để bảo đảm **Cell 6 (Đánh giá định lượng)**, **Cell 7 (`run_manifest.json`)** và **Cell 8 (`SHA256SUMS.txt`)** vận hành không lỗi:
- Giữ nguyên 100% các khóa gốc: `frame_id`, `seq_id`, `timestamp_seconds`, `lane_detection` (`lanes`, `ldw_status`, `latency_ms`), `object_tracking` (`tracks` kèm `in_ego_lane`, `distance_m`, `ttc_s`, `relative_speed_mps`, `det_latency_ms`, `bytetrack_latency_ms`), `depth_ttc` (`objects`, `depth_latency_ms`, `ttc_latency_ms`), `system_warning` (`ldw_alert`, `fcw_alert`, `primary_threat_id`, `audio_buzzer`), `end_to_end_latency_ms`.
- Mở rộng thêm các khóa chuẩn v2.1 (không phá vỡ khóa cũ): `lane_c`, `lane_l`, `lane_r`, `active_mode`, `fusion_weights`, `time_to_lane_crossing_s`, `lead_vehicle_status`, `overlap_ratio` trong từng track.

---

## 4. Đặc Tả Chi Tiết Các Thuật Toán Lõi Trong Luồng Hiệp Đồng

### 4.1. Cổng Kiểm Duyệt Xe Dẫn Đường 3 Tầng (`LeadVehicleAnomalyGate` - Stage 2)
Ứng viên Xe dẫn đường (POV) được lọc từ `objects_3d` với điều kiện sơ bộ: `is_vehicle == True`, cự ly $Z \in [6.0\text{m}, 45.0\text{m}]$, gần xe chủ nhất trong hành lang $|X| \le 1.8\text{m}$. Sau đó bắt buộc vượt qua 3 cổng kiểm duyệt:

1. **Tầng 1 — Kiểm tra Đánh võng / Lạng lách (`ERRATIC_SWERVE`)**:
   - Duy trì cửa sổ lịch sử $v_{\text{lat}}$ của `track_id` trong 10 frames gần nhất (1.0 giây).
   - Nếu $|v_{\text{lat}}| > 0.60\text{ m/s}$ hoặc số lần đảo dấu $v_{\text{lat}}$ liên tục $\ge 3$ lần với biên độ $> 0.35\text{ m/s}$ $\implies$ **Bác bỏ** (`exists = False`, `confidence_score = 0.0`, `rejection_reason = "ERRATIC_SWERVE"`).
2. **Tầng 2 — Kiểm tra Rời làn / Rẽ nhánh (`LANE_DIVERGENCE`)**:
   - Nếu $|X_{\text{lead}}| > 1.20\text{ m}$ (xe trước đã dịch tâm vượt quá giới hạn lệch tâm của làn xe chủ để chuyển làn hoặc rẽ nhánh) $\implies$ **Bác bỏ** (`rejection_reason = "LANE_DIVERGENCE"`).
3. **Tầng 3 — Kiểm tra Ranh giới Mặt đường 3D (`OUT_OF_ROAD`)**:
   - Nếu $X_{\text{lead}} < \text{free\_space.left\_edge\_x\_m}$ hoặc $X_{\text{lead}} > \text{free\_space.right\_edge\_x\_m}$ (xe leo lề hoặc dừng làn khẩn cấp) $\implies$ **Bác bỏ** (`rejection_reason = "OUT_OF_ROAD"`).
4. **Hợp lệ (`VALID`)**:
   - Lưu vết 3D $(X_t, Z_t)$ vào `trail_3d_points` (tối đa 15 điểm lịch sử, tự động chiếu bù theo vận tốc tiến của xe chủ), tính `confidence_score` tỷ lệ nghịch với $|v_{\text{lat}}|$ và khoảng cách $Z$.

### 4.2. Lọc Vạch Hiệp Đồng Với Vật Cản 3D (Stage 3)
Trước khi hợp nhất quỹ đạo, `lane_1_raw` và `lane_2_raw` từ UFLDv2 đi qua 2 bộ lọc không gian cứng:
1. **Rào chắn Không gian Xe Lân cận (Lateral Obstacle Gating)**:
   - Xét mọi xe lân cận trong `objects_3d` có $Z \in [5.0\text{m}, 30.0\text{m}]$ nằm ở làn trái ($X_{\text{obs}} < -1.5\text{m}$) hoặc làn phải ($X_{\text{obs}} > +1.5\text{m}$).
   - Nếu vạch `lane_1_raw` vượt ra ngoài phía trái của một xe đang chạy làn bên trái (tức $X_{\text{lane1}} < X_{\text{obs\_left}} - 0.3\text{m}$) $\implies$ Vạch đó chắc chắn là vạch của làn bên cạnh $\implies$ **Loại bỏ `lane_1`**. Tương tự cho `lane_2_raw` với xe bên phải.
2. **Khống chế Biên Vật lý Cứng `[2.20m, 3.75m]` & Phân giải Bất đối xứng**:
   - Áp dụng đúng giao thức Disambiguation đã chuẩn hóa (Case 0, 1, 2, 3A, 3B, 3C, 3D). Bề rộng làn danh định khi nội suy 1 vạch khóa cứng ở $W_{\text{road}} = 3.50\text{m}$.

### 4.3. Cơ Chế Bầu Chọn Đa Giả Thuyết (Multi-Cue Consensus Fusion - Stage 3)
Tại mỗi hàng neo $y_i \in \text{Idx } [19..71]$, hoành độ tim đường $x_{\text{road}}(y_i)$ được tổng hợp từ 3 nguồn giả thuyết:
- **$H_1(y_i)$ (Vạch sơn UFLDv2)**: Tính từ trung bình 2 vạch sạch hoặc dịch chuyển $W_{\text{road}}/2$ từ 1 vạch sạch. Trọng số cơ sở $w_{\text{lane}} \in \{0.0, 0.65, 0.85\}$ tương ứng với $\{0, 1, 2\}$ vạch hợp lệ.
- **$H_2(y_i)$ (Quỹ đạo Xe dẫn đường)**: Chiếu các điểm 3D trong `lead_vehicle.trail_3d_points` ngược về mặt phẳng ảnh qua ma trận nội tại camera $P_2$ và nội suy tại $y_i$. Trọng số $w_{\text{lead}} = 0.70 \times \text{lead.confidence\_score}$ khi mất vạch, giảm xuống $0.15$ khi đã đủ 2 vạch rõ.
- **$H_3(y_i)$ (Quán tính Xe chủ & Biên Mặt đường 3D)**: Trục quang học $c_u$ kết hợp độ lệch tâm mặt đường phẳng `free_space.center_offset_m`. Trọng số nền $w_{\text{ego}}$ tự động bù phần còn lại để tổng trọng số luôn dương ($w_{\text{ego}} = 1.0$ khi cả vạch lẫn xe dẫn đường đều không khả dụng).

$$x_{\text{road\_final}}(y_i) = \frac{w_{\text{lane}} \cdot H_1(y_i) + w_{\text{lead}} \cdot H_2(y_i) + w_{\text{ego}} \cdot H_3(y_i)}{w_{\text{lane}} + w_{\text{lead}} + w_{\text{ego}}}$$

Từ $x_{\text{road\_final}}(y_i)$, hệ thống dựng `Lane C` bằng ngoại suy Pinhole Perspective Coupling liên tục và dựng 2 vệt bánh xe ngoài `Lane L`, `Lane R` theo đúng khổ vệt lốp $1.82\text{m}$ (đọc động từ cấu hình).

### 4.4. Phán Quyết 3-Point Ground Patch In-Lane Gating (Stage 4)
Thay vì chỉ kiểm tra 1 điểm tâm đáy BBox (dễ bắt nhầm xe làn bên khi vào cua), Stage 4 kiểm tra 3 điểm tiếp đất của mỗi đối tượng trong `objects_3d` tại tung độ $y_2$:
- Điểm trái: $(x_1, y_2)$, Tâm đáy: $((x_1 + x_2)/2, y_2)$, Điểm phải: $(x_2, y_2)$.
- Tính tỷ lệ chồng lấn đoạn ngang $[x_1, x_2]$ với khoảng hành lang $[x_{\text{corridor\_left}}(y_2), x_{\text{corridor\_right}}(y_2)]$ (tạo bởi `Lane 1/2` hoặc mở rộng từ `Lane C` $\pm 1.75\text{m}$):
  $$\text{OverlapRatio} = \frac{\max(0, \ \min(x_2, x_R) - \max(x_1, x_L))}{\max(1.0, \ x_2 - x_1)}$$
- Điều kiện `in_ego_lane = True` khi và chỉ khi $\text{OverlapRatio} \ge 0.35$.
- Chỉ các đối tượng có `in_ego_lane == True` và `is_collision_target == True` mới được đưa vào đánh giá **FCW theo ISO 15623** ($\text{TTC} \le 1.6\text{s}$: Critical Brake; $1.6\text{s} < \text{TTC} \le 2.7\text{s}$: Caution).

### 4.5. Ma Trận 4 Kịch Bản Đối Chứng Có Kiểm Soát (`CASE_MATRIX` với `fusion_mode`) & Tách Rời 2 Pha Replay
Để bóc tách định lượng công bằng đóng góp của kiến trúc hiệp đồng v2.1 so với mốc cơ sở:

| Kịch bản | Phân hệ 1 | Phân hệ 3 | Phân hệ 2 | Chế độ Hợp nhất (`fusion_mode`) |
| :--- | :--- | :--- | :--- | :--- |
| **`CASE_1`** | Baseline (COCO) | Baseline (VKITTI + Theil-Sen) | Baseline (UFLDv2 gốc) | `parallel_baseline` (Mốc đối chuẩn gốc) |
| **`CASE_2`** | Custom (BDD100K 10 lớp) | Baseline | Baseline | `parallel_baseline` (Cô lập tác động Phân hệ 1) |
| **`CASE_3`** | Custom (BDD100K 10 lớp) | Baseline | Custom Lean v3.0 | `synergistic_v2` (Đánh giá tương tác Det + Lane hiệp đồng) |
| **`CASE_4`** | Custom (BDD100K 10 lớp) | Custom (LiDAR Calib + 1D Adaptive Kalman) | Custom Lean v3.0 | `synergistic_v2` (Hệ thống Đề xuất Toàn diện + 3-Point FCW) |

- **Tách rời 2 Pha Replay (Rule 00 Mục 4)**:
  + **Pha 1 (Pure GPU Perception Stream)**: Chạy 100% khung hình trên GPU không vẽ OpenCV/MP4, xuất `frame_records_<case>.jsonl`.
  + **Pha 2 (Async CPU Video Render)**: Đọc lại ảnh + JSONL, tự động `cv2.resize(frame, (v_w, v_h))` chống lỗi FFmpeg khi chuyển sequence, vẽ 5 làn + BBox + HUD Glassmorphism 2 tầng.
- **Cấu hình động & Tập chuỗi linh hoạt**: Đọc toàn bộ thông số camera/xe (`f_u`, `f_v`, `c_u`, `c_v`, `h_cam`, `wheel_track_width_m = 1.82m`, `w_road = 3.50m`) từ `ADAS_CONFIG` (`spec_setup.yaml`). Hỗ trợ chuyển đổi giữa **Urban Baseline (834 frames: `0000, 0001, 0002`)** và **Highway Marked (1.409 frames: `0002, 0018, 0020`)**.

---

## 5. Phân Bổ Ngân Sách Độ Trễ Thời Gian Thực (Latency Budget)

| Giai đoạn | Thành phần thực thi | Ngân sách Mục tiêu (NVIDIA T4 FP16) |
| :--- | :--- | :---: |
| **Stage 1** | YOLOv10s (7.0 ms) + ByteTrack (2.0 ms) | **9.0 ms** |
| **Stage 2** | Depth Anything V2 518px (12.0 ms) + 3D/Kalman/Lead Gate (0.5 ms) | **12.5 ms** |
| **Stage 3** | UFLDv2 ResNet-18 (4.5 ms) + Synergistic Filter & Multi-Cue (0.5 ms) | **5.0 ms** |
| **Stage 4** | 3-Point In-Lane Gating + Dual ISO Warning + Record Serialization | **0.5 ms** |
| **TỔNG GPU THUẦN (PHA 1)** | **End-to-End Synergistic Perception** | **~27.0 ms (~37.0 FPS)** |
| **PHA 2 (ĐỘC LẬP)** | CPU Async Render Video MP4 HUD (không tính vào độ trễ AI) | Chạy độc lập sau Pha 1 |

---

## 6. Lộ Trình Triển Khai & Nghiệm Thu (Verification Plan)

1. **Bước 1 (Chốt Thiết kế & Đồng bộ Tài liệu)**:
   - Người dùng rà soát và phê duyệt bản đặc tả luồng dữ liệu v2.0 này.
   - Cập nhật sơ đồ kiến trúc và tài liệu `reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` (giữ nguyên ma trận 4 kịch bản `CASE_1` $\to$ `CASE_4` để đối chứng công bằng).
2. **Bước 2 (Triển khai Mã nguồn Modular)**:
   - Cài đặt các lớp `LeadVehicleAnomalyGate`, `SynergisticLaneCorridorEngine`, `ThreePointInLaneGating` và cập nhật `MasterIntegratedPipeline.process_frame` theo đúng thứ tự Stage 1 $\to$ Stage 2 $\to$ Stage 3 $\to$ Stage 4.
   - Chạy kiểm toán cú pháp (`ast.parse`) và kiểm toán tĩnh (`python scripts/audit_adas_rules.py` thoát mã 0).
3. **Bước 3 (Kiểm thử Thực nghiệm trên Kaggle)**:
   - Chạy `DRY_RUN = True` (3 frames) xác nhận thông suốt 100% các gói tin trung gian.
   - Chạy `DRY_RUN = False` trên trọn vẹn 100% dữ liệu KITTI Tracking (834 frames chuẩn đối chứng `0000, 0001, 0002` và/hoặc 1.409 frames cao tốc `0002, 0018, 0020`), xuất `FrameRecord v1.0.0`, `run_manifest.json` và Video HUD 2 pha tách rời.
