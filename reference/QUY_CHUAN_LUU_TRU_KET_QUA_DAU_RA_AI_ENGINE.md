# TÀI LIỆU KỸ THUẬT: ĐẶC TẢ KẾT QUẢ ĐẦU RA VÀ QUY CHUẨN LƯU TRỮ CỦA INTEGRATED AI ENGINE (3 LUỒNG THỊ GIÁC)
**Đặc tả chi tiết các trường dữ liệu đầu ra và hệ thống tệp tin bàn giao nghiệm thu đồ án ADAS**

* **Mã đề cương nghiên cứu**: FA26AI50  
* **Tên đề tài**: Real-time Vision-Based Lane Detection, Object Detection, and Collision Warning System for Driver Assistance  
* **Khối kiến trúc**: `⚡ INTEGRATED AI ENGINE` (Động cơ AI Tích hợp Đa nhiệm)  
* **Tài liệu căn cứ**:
  - Hồ sơ đề cương đăng ký: [FA26AI50...md](file:///e:/KLTN-ADAS/FA26AI50_Real-time%20Vision-Based%20Lane%20Detection,%20Object%20Detection,%20and%20Collision%20Warning%20System%20for%20Driver%20Assistance_Huynx23_trungnq46.md)
  - Phân tích kiến trúc Pipeline: [PHAN_TICH_PIPELINE_ARCHITECTURE_REVIEW_1.md](file:///e:/KLTN-ADAS/reference/PHAN_TICH_PIPELINE_ARCHITECTURE_REVIEW_1.md)
  - Quy ước phân chia và hợp đồng dữ liệu: [Phân chia/README.md](file:///e:/KLTN-ADAS/Phân%20chia/README.md) & [adas_baselines/contracts](file:///e:/KLTN-ADAS/Phân%20chia/Triết/tests/test_contracts.py)

---

## 1. TỔNG QUAN KIẾN TRÚC `⚡ INTEGRATED AI ENGINE`

Khối **`⚡ INTEGRATED AI ENGINE`** là trái tim xử lý thị giác máy tính của toàn bộ hệ thống ADAS, thực thi đồng bộ **3 luồng nhận thức độc lập** từ khung hình đầu vào $I_t$:

```
                                  Khung hình Camera Đầu vào (I_t)
                                                │
                 ┌──────────────────────────────┼──────────────────────────────┐
                 ▼                              ▼                              ▼
      ┌──────────────────────┐      ┌──────────────────────┐      ┌──────────────────────┐
      │  🛣️ LANE PERCEPTION   │      │ 🚗 DETECT & TRACKING │      │ 📏 MONOCULAR DEPTH   │
      │  (UFLDv2 ResNet-18)  │      │ (YOLOv10s+ByteTrack) │      │ (Depth Anything V2)  │
      ├──────────────────────┤      ├──────────────────────┤      ├──────────────────────┤
      │• Row-Anchor Discret. │      │• Dual-Head NMS-Free  │      │• Metric Depth Map (m)│
      │• Tốc độ > 120 FPS    │      │• 10 Classes BDD100K  │      │• Vận tốc tương đối Vz│
      │• B-Spline Polyline   │      │• Invariant Track IDs │      │• ISO 15623 TTC Metric│
      └──────────┬───────────┘      └──────────┬───────────┘      └──────────┬───────────┘
                 │                             │                             │
                 └─────────────────────────────┼─────────────────────────────┘
                                               │
                                               ▼
                              ┌──────────────────────────────────┐
                              │  FUSION & DECISION DOWNSTREAM    │
                              │  • In-Ego-Path Spatial Filtering │
                              │  • FCW & LDW Safety Alerts       │
                              └──────────────────────────────────┘
```

---

## 2. LIỆT KÊ CHI TIẾT KẾT QUẢ ĐẦU RA CỦA 3 LUỒNG

### 2.1. Luồng 1: Nhận diện Làn đường (`Lane Perception`)
* **Mô hình**: **UFLDv2** (Ultra Fast Deep Lane Detection v2 - Backbone ResNet-18).
* **Đặc tính cơ chế**: Phân loại cell trên 72 hàng quét ngang ($72 \times 100$ row-anchors), tốc độ siêu tốc $> 120\text{ FPS}$, nội suy đường cong B-Spline.
* **Chi tiết kết quả đầu ra**:
  1. **Tọa độ hình học vạch làn (`Lane Polylines & Points`)**:
     - Mảng tọa độ chuẩn hóa $(x, y) \in [0.0, 1.0]$ của từng vạch làn phát hiện được.
     - Phân định không gian: Vạch trái (`left`), vạch phải (`right`), và vạch phụ cận ngoài (`outer lanes`).
  2. **Quỹ đạo tim đường xe chạy (`Ego-Path Corridor & Centerline`)**:
     - Hàm đa thức B-Spline $y = f(x)$ biểu diễn tim đường mà xe chủ đang di chuyển.
     - Bán kính cong (Lane Curvature $\kappa$ hoặc $R$) phục vụ tính toán góc chuyển hướng.
  3. **Độ lệch tâm ngang (`Lateral Offset / Lane Center Error`)**:
     - Độ lệch giữa trục tâm xe chủ so với tim đường làn xe (tính bằng mét $m$).
  4. **Chỉ số tin cậy làn đường (`Confidence Score & Missing Ratio`)**:
     - Điểm số tin cậy $P_{lane} \in [0.0, 1.0]$ và tỷ lệ mất dấu vạch kẻ (Missing Anchor Ratio).
  - *Hợp đồng mã nguồn tương ứng*: Contract `LaneEstimate` (gồm `left`, `right`, `polylines`, `confidence`).

---

### 2.2. Luồng 2: Phát hiện & Bám vết Vật thể (`Detection & Tracking`)
* **Mô hình & Thuật toán**: **YOLOv10s + ByteTrack**.
* **Đặc tính cơ chế**: Kiến trúc Dual-Head triệt tiêu hoàn toàn độ trễ lọc trùng NMS ($0.0\text{ ms}$), phát hiện 10 phân lớp giao thông BDD100K, duy trì Track ID bất biến ở tốc độ $72.2\text{ FPS}$.
* **Chi tiết kết quả đầu ra**:
  1. **Hộp bao 2D (`2D Bounding Boxes - BBox`)**:
     - Tọa độ pixel giới hạn: $[x_{min}, y_{min}, x_{max}, y_{max}]$.
     - Tọa độ tâm đáy tiếp đất $(x_{bottom}, y_{bottom})$ đại diện cho vị trí tiếp xúc bánh xe/chân người với mặt đường.
  2. **Mã định danh bám vết bất biến (`Persistent Track ID`)**:
     - Số nguyên định danh duy nhất (`track_id: int`, ví dụ: `ID: 01, ID: 08`) được giữ nguyên qua chuỗi khung hình liên tiếp, chống hiện tượng nhảy ID (ID Switching).
  3. **Nhãn phân loại & Độ tin cậy (`Semantic Class & Confidence`)**:
     - Tên phân lớp (`class_name`: `car`, `truck`, `bus`, `pedestrian`,...) và mã lớp (`class_id` từ 0 đến 9).
     - Điểm xác suất tin cậy của thuật toán phát hiện: $P_{detect} \in [0.0, 1.0]$.
  4. **Vector trạng thái chuyển động 2D (`State Vector & Motion History`)**:
     - Vận tốc di chuyển của bounding box trên mặt phẳng ảnh $[\dot{x}, \dot{y}]$ từ bộ lọc Kalman của ByteTrack.
  - *Hợp đồng mã nguồn tương ứng*: Contract `Detection` (gồm `label`, `confidence`, `bbox`, `track_id`, `class_id`).

---

### 2.3. Luồng 3: Ước lượng Độ sâu Đơn thị & Thời gian Va chạm (`Monocular Depth & TTC`)
* **Mô hình & Chuẩn mực**: **Depth Anything V2** (ViT-Small Metric Depth).
* **Đặc tính cơ chế**: Tinh chỉnh trực tiếp trên LiDAR ngoài trời, ước lượng khoảng cách mét thực tế ($m$), đạo hàm sai phân tính vận tốc tương đối $v_z = \frac{dZ}{dt}$, đánh giá rủi ro theo tiêu chuẩn ISO 15623.
* **Chi tiết kết quả đầu ra**:
  1. **Bản đồ chiều sâu hệ mét dày đặc (`Dense Metric Depth Map`)**:
     - Ma trận độ sâu 2D $Z_{map} \in \mathbb{R}^{H \times W}$ (mảng float32), mỗi pixel mang giá trị khoảng cách mét thực tế từ camera đến điểm phản xạ.
  2. **Khoảng cách khoảng cách đối tượng (`Object Metric Distance Z`)**:
     - Giá trị cự ly $Z_{obj}$ (tính bằng mét $m$) được trích xuất cho từng Bounding Box (sử dụng phân vị Percentile $10\% – 20\%$ để loại bỏ nhiễu hậu cảnh).
  3. **Vận tốc tương đối dọc trục sâu (`Relative Longitudinal Velocity v_z`)**:
     - Vận tốc tương đối tính bằng đạo hàm sai phân:
       $$v_z = \frac{dZ}{dt} \approx \frac{Z_t - Z_{t-\Delta t}}{\Delta t} \quad (\text{m/s hoặc km/h})$$
     - $v_z < 0$: Xe phía trước đang giảm tốc hoặc xe chủ đang áp sát (Closing Speed).
     - $v_z \ge 0$: Xe phía trước đang tăng tốc chạy xa dần (Opening Speed).
  4. **Thời gian tới lúc va chạm (`Time-to-Collision - TTC`)**:
     - Đại lượng thời gian thực tính bằng giây ($s$):
       $$\text{TTC} = -\frac{Z}{v_z} \quad (\text{khi } v_z < 0)$$
  5. **Mức độ rủi ro va chạm chuẩn ISO 15623 (`Risk Assessment Level`)**:
     - Phân cấp cảnh báo: `SAFE` (An toàn, $\text{TTC} > 3.0\text{s}$), `WARNING` (Cảnh báo chú ý, $1.5\text{s} < \text{TTC} \le 3.0\text{s}$), `CRITICAL / BRAKE` (Phanh khẩn cấp, $\text{TTC} \le 1.5\text{s}$).
  - *Hợp đồng mã nguồn tương ứng*: Contract `DepthArtifact` và `RiskAssessment`.

---

## 3. QUY CHUẨN CÁC TỆP TIN ĐƯỢC TẠO RA ĐỂ LƯU TRỮ ARTIFACTS

Để lưu giữ toàn bộ các nội dung đầu ra trên một cách toàn vẹn, tối ưu hóa I/O và đảm bảo tính tái lập khoa học (Reproducibility), hệ thống xuất ra **Bộ sản phẩm bàn giao (Artifacts Suite)** gồm 6 thành phần:

```
artifacts/
├── frames.jsonl                 <-- [CỐT LÕI] Lưu chuỗi thời gian tích hợp của cả 3 luồng
├── frames.csv                   <-- [BẢNG PHẲNG] Phục vụ vẽ đồ thị, phân tích thống kê Pandas
├── summary.json                 <-- [BÁO CÁO KPI] Tổng kết độ trễ, FPS, VRAM, số lần cảnh báo
├── run_manifest.json            <-- [CHỨNG THỰC TÁI LẬP] Hash SHA-256 các tệp, cấu hình chạy
├── demo_hud_annotated.mp4       <-- [VIDEO MINH CHỨNG] Render trực quan đè cả 3 luồng lên video
└── depth/                       <-- [THƯ MỤC NHỊ PHÂN] Lưu bản đồ độ sâu hệ mét đầy đủ
    ├── frame_000001.npy (hoặc .png 16-bit)
    ├── frame_000002.npy
    └── ...
```

---

### 3.1. Tệp Dữ liệu Tích hợp Trung tâm: `frames.jsonl`
* **Mục đích**: Tệp JSON Lines lưu trữ chuỗi thời gian chi tiết của từng khung hình ($FrameRecord$). Mỗi dòng là một đối tượng JSON khép kín chứa toàn bộ kết quả của Luồng 1, Luồng 2, Luồng 3, kèm theo kết quả dung hợp rủi ro và đo kiểm thời gian.
* **Cấu trúc mẫu**:
```json
{
  "frame_id": "frame_000125",
  "timestamp_seconds": 4.166,
  
  "lanes": {
    "left": [[0.352, 0.980], [0.418, 0.650]],
    "right": [[0.648, 0.980], [0.582, 0.650]],
    "centerline_spline": [[0.500, 0.980], [0.500, 0.650]],
    "lateral_offset_m": -0.15,
    "confidence": 0.94
  },
  
  "detections": [
    {
      "track_id": 8,
      "class_id": 2,
      "label": "car",
      "confidence": 0.89,
      "bbox": [520, 380, 680, 510],
      "in_ego_path": true
    }
  ],
  
  "depth": {
    "artifact_path": "depth/frame_000125.npy",
    "scale_type": "metric",
    "format": "npy",
    "height": 384,
    "width": 640,
    "checksum_sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
  },
  
  "risk": {
    "primary_target_track_id": 8,
    "distance_m": 18.5,
    "relative_speed_mps": -4.2,
    "ttc_seconds": 1.85,
    "risk_level": "warning",
    "warning_code": "FCW_CLOSING_IN_PATH"
  },
  
  "timing": {
    "lane_latency_ms": 6.8,
    "detect_track_latency_ms": 13.8,
    "depth_ttc_latency_ms": 19.2,
    "total_latency_ms": 39.8,
    "instant_fps": 25.12,
    "peak_vram_mb": 1840.0
  }
}
```

---

### 3.2. Thư mục Lưu Bản đồ Độ sâu Nhị phân: `depth/*.npy` (hoặc `.png` 16-bit)
* **Lý do tách riêng**: Một ma trận điểm ảnh $384 \times 640$ kiểu float32 chiếm $\approx 1\text{ MB}$/frame. Với video 1,800 frames ($1\text{ phút}@30\text{fps}$), tổng dung lượng lên tới $\approx 1.8\text{ GB}$. Việc nhét thẳng dữ liệu thô này vào JSONL sẽ làm file phình to và làm chậm hệ thống đọc ghi.
* **Quy chuẩn lưu trữ**:
  - `depth/<frame_id>.npy`: Mảng nhị phân NumPy thô nguyên bản (Raw Float32 Metric Depth Map) lưu trữ giá trị khoảng cách mét thực tế với độ chính xác số học cao nhất.
  - *Phương án tối ưu dung lượng*: Lưu dưới dạng `depth/<frame_id>.png` (ảnh 16-bit Grayscale PNG, giá trị pixel tương ứng với khoảng cách tính bằng milimet từ $0 – 65,535\text{ mm}$), giúp nén dung lượng xuống chỉ còn $\approx 150\text{ KB}$/frame.

---

### 3.3. Tệp Bảng Số liệu Thống kê Phẳng: `frames.csv`
* **Mục đích**: Chuyển đổi dữ liệu chuỗi thời gian về dạng bảng phẳng (Tabular format), cho phép nhập trực tiếp vào Excel hoặc thư viện `pandas` để vẽ biểu đồ và phân tích thống kê.
* **Cấu trúc cột dữ liệu**:

| Cột (Column) | Kiểu dữ liệu | Ý nghĩa |
| :--- | :--- | :--- |
| `frame_id` | String | Mã định danh khung hình |
| `timestamp` | Float | Thời gian thực kể từ đầu video (giây) |
| `lane_offset_m` | Float | Độ lệch ngang so với tim làn (mét) |
| `tracked_vehicles`| Integer | Tổng số đối tượng đang được ByteTrack duy trì ID |
| `target_id` | Integer | Track ID của đối tượng nguy hiểm nhất |
| `target_dist_m` | Float | Khoảng cách đến đối tượng nguy hiểm (mét) |
| `rel_speed_mps` | Float | Vận tốc tương đối dọc trục sâu ($v_z$) |
| `ttc_sec` | Float | Chỉ số thời gian tới lúc va chạm (TTC) |
| `risk_level` | Enum | Mức độ cảnh báo: `SAFE`, `WARNING`, `CRITICAL` |
| `total_latency_ms`| Float | Tổng độ trễ toàn pipeline (mili-giây) |
| `fps` | Float | Tốc độ khung hình tức thời (FPS) |

---

### 3.4. Tệp Báo cáo Tổng kết Nghiệm thu: `summary.json`
* **Mục đích**: Tổng hợp toàn bộ các chỉ số KPI, hiệu năng phần cứng và thống kê an toàn của đợt chạy để trình chiếu trực tiếp trước Hội đồng đánh giá:
```json
{
  "total_frames_processed": 1800,
  "video_duration_seconds": 60.0,
  "average_fps": 31.2,
  "latency_metrics": {
    "p50_latency_ms": 28.4,
    "p95_latency_ms": 32.8,
    "p99_latency_ms": 35.1
  },
  "hardware_metrics": {
    "gpu_device": "NVIDIA GeForce RTX 4060 Laptop GPU",
    "peak_vram_mb": 1845.2
  },
  "safety_statistics": {
    "total_detections_tracked": 1420,
    "safe_frames": 1640,
    "warning_frames": 128,
    "critical_brake_frames": 32
  }
}
```

---

### 3.5. Tệp Chứng thực Tính Tái lập Khoa học: `run_manifest.json`
* **Mục đích**: Chứng minh tính trung thực khoa học $100\%$ (Reproducibility), cam kết dữ liệu nghiệm thu không bị chỉnh sửa thủ công sau khi chạy:
  - Lưu mã `git_revision_sha`.
  - Checkpoint path và mã băm SHA-256 của trọng số 3 mô hình (UFLDv2, YOLOv10s, Depth Anything V2).
  - Bảng mã băm SHA-256 của từng tệp đầu ra (`frames.jsonl`, `summary.json`, `frames.csv`).

---

### 3.6. Video Minh chứng Trực quan: `demo_hud_annotated.mp4`
* **Mục đích**: Video đầu ra được render đè giao diện Heads-Up Display (HUD) đa tầng trực quan hóa đồng bộ cả 3 luồng:
  1. **Lớp Làn đường (Lane HUD)**: Hai dải đường đa giác màu xanh ngọc bám theo vệt bánh xe và tim đường.
  2. **Lớp Vật thể (BBox HUD)**: Khung chữ nhật bao quanh xe kèm nhãn `[Car #08 | Dist: 18.5m | Speed: -15.1 km/h]`.
  3. **Lớp Độ sâu (Depth Inset)**: Ô cửa sổ phụ góc trên hiển thị bản đồ nhiệt (Colormap Heatmap) của chiều sâu metric.
  4. **Lớp Cảnh báo (FCW Alert Banner)**: Banner hiển thị màu Vàng (`CẢNH BÁO: GIỮ KHOẢNG CÁCH`) hoặc Đỏ nhấp nháy (`NGUY HIỂM: PHANH KHẨN CẤP`).

---

## 4. BẢNG ÁNH XẠ TOÀN DIỆN: NỘI DUNG ĐẦU RA ➔ CẤU TRÚC TỆP LƯU TRỮ

| Phân hệ / Luồng | Nội dung Đầu ra Cụ thể | Được Lưu Trữ Tại Tệp Tin Nào? | Kiểu dữ liệu / Đơn vị |
| :--- | :--- | :--- | :--- |
| **Luồng 1 (Lane Perception)** | • Tọa độ vạch làn (Row Anchors, Splines)<br>• Tim đường Ego-path & Độ lệch ngang<br>• Lane Confidence Score | • Khối `"lanes"` trong `frames.jsonl`<br>• Cột `lane_offset_m` trong `frames.csv`<br>• Vẽ lớp đồ họa trên `demo_hud_annotated.mp4` | Array $(x, y) \in [0, 1]$<br>Float (mét $m$)<br>Float $[0.0, 1.0]$ |
| **Luồng 2 (Detect & Track)** | • Tọa độ Bounding Box 2D $[x_1, y_1, x_2, y_2]$<br>• Persistent Track ID<br>• Phân lớp 10 nhãn BDD100K & Confidence | • Mảng `"detections"` trong `frames.jsonl`<br>• Cột `tracked_vehicles` trong `frames.csv`<br>• Khung BBox & ID trên `demo_hud_annotated.mp4` | Integer (pixel)<br>Integer ID<br>String / Float $[0, 1]$ |
| **Luồng 3 (Depth & TTC)** | • Bản đồ độ sâu Dense Metric Depth Map<br>• Cự ly đối tượng $Z$<br>• Vận tốc tiếp cận tương đối $v_z$<br>• Thời gian va chạm TTC<br>• Cấp độ rủi ro va chạm ISO 15623 | • Tệp nhị phân riêng: `depth/<frame_id>.npy`<br>• Khối `"risk"` trong `frames.jsonl`<br>• Các cột `target_dist_m`, `rel_speed_mps`, `ttc_sec` trong `frames.csv`<br>• Cửa sổ Heatmap & Banner trên `demo_hud_annotated.mp4` | Matrix Float32 ($H \times W$)<br>Float (mét $m$)<br>Float ($\text{m/s}$)<br>Float (giây $s$)<br>Enum (`SAFE`/`WARN`/`BRAKE`) |
| **Toàn Pipeline (System)** | • Độ trễ thành phần & Độ trễ tổng thể (p95)<br>• Tốc độ khung hình (FPS) & Peak VRAM<br>• Bảng kê khai chứng thực tính tái lặp | • Khối `"timing"` trong `frames.jsonl`<br>• Tệp tổng kết: `summary.json`<br>• Tệp chứng thực: `run_manifest.json` | Float ($\text{ms}$)<br>Float (FPS) / MB<br>JSON SHA-256 Hashes |

## 5. PHÂN TÍCH CHUYÊN SÂU: KIẾN TRÚC LUỒNG DỮ LIỆU (DATAFLOW) vs LẬP LỊCH THỰC THI PHẦN CỨNG (EXECUTION SCHEDULING)

Trong quá trình thiết kế và phản biện hệ thống, một câu hỏi cốt tử thường được đặt ra:  
> *"3 khối AI này có thể chạy nối tiếp (Sequential/Cascade) thay vì song song được không? Nếu chạy nối tiếp thì luồng sau lấy frame ảnh ở đâu để chạy khi đầu vào của mỗi luồng đều là frame ảnh?"*

Để trả lời chính xác và tránh nhầm lẫn học thuật, nhóm làm rõ sự khác biệt giữa hai khái niệm: **Kiến trúc Luồng dữ liệu (Dataflow Topology)** và **Lập lịch Thực thi Phần cứng (Hardware Execution Policy)**.

---

### 5.1. Về mặt Luồng Dữ liệu (Dataflow): BẮT BUỘC PHẢI LÀ NHÁNH SONG SONG (FORK / BROADCAST)
Về mặt toán học và logic cấu trúc mô hình, **3 khối AI này TUYỆT ĐỐI KHÔNG THỂ nối tiếp dữ liệu theo chuỗi (Cascaded Chaining: $A \rightarrow B \rightarrow C$)**, bởi vì cả 3 mô hình đều đòi hỏi đầu vào là ma trận điểm ảnh gốc $I_t \in \mathbb{R}^{H \times W \times 3}$:

```
                                  Khung hình Camera Đầu vào (I_t)
                                                │
                 ┌──────────────────────────────┼──────────────────────────────┐
                 │ (Ảnh RGB)                    │ (Ảnh RGB)                    │ (Ảnh RGB)
                 ▼                              ▼                              ▼
      ┌──────────────────────┐      ┌──────────────────────┐      ┌──────────────────────┐
      │ 🛣️ LANE PERCEPTION   │      │ 🚗 DETECT & TRACKING │      │ 📏 MONOCULAR DEPTH   │
      │  (UFLDv2 ResNet-18)  │      │ (YOLOv10s+ByteTrack) │      │ (Depth Anything V2)  │
      └──────────┬───────────┘      └──────────┬───────────┘      └──────────┬───────────┘
                 │ (Tọa độ Spline)              │ (Bbox 2D + ID)               │ (Depth Map mét)
                 └──────────────────────────────┼──────────────────────────────┘
                                                │
                                                ▼
                                    [ KHỐI FUSION & DECISION ]
```

* **Vì sao không thể nối tiếp dữ liệu?**:
  1. **Đầu ra của Luồng 1 (Lane)**: Là một mảng vector tọa độ 2D của các vạch kẻ đường. Mô hình **YOLOv10s ở Luồng 2 không thể nhận vector tọa độ vạch làn làm đầu vào để phát hiện xe ô tô** (YOLO bắt buộc phải đọc ảnh RGB).
  2. **Đầu ra của Luồng 2 (Detection)**: Là danh sách các hộp bao $[x_1, y_1, x_2, y_2]$. Mô hình **Depth Anything V2 ở Luồng 3 cũng không thể nhận Bounding Box làm đầu vào** (vì mạng Vision Transformer cần toàn cảnh bức ảnh để suy luận trường độ sâu và ngữ cảnh không gian 3D).
* **Kết luận**: Về luồng thông tin (Dataflow), bức ảnh $I_t$ bắt buộc phải được **sao chép/phát tán (Broadcast)** đồng thời đến cả 3 phân hệ.

---

### 5.2. Về mặt Lập lịch Phần cứng (Execution Scheduling): ĐANG THỰC THI TUẦN TỰ THEO THỜI GIAN (TIME-MULTIPLEXED)
Từ "chạy tuần tự / nối tiếp" trong triển khai thực tế của nhóm không ám chỉ dòng dữ liệu $Output_1 \rightarrow Input_2$, mà ám chỉ **Thứ tự thực thi luân phiên trên chip GPU (Serial Execution on GPU)**.

Bằng chứng kỹ thuật tại tệp mã nguồn trung tâm [pipeline.py (Dòng 43–47 & 76–79)](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/pipeline.py#L43-L47):
```python
# CÙNG 1 KHUNG HÌNH ẢNH frame (I_t) ĐƯỢC ĐƯA LẦN LƯỢT CHO TỪNG ADAPTER:

# 1. Tại thời điểm t0: GPU nạp ảnh I_t cho Lane Model
lane_record = lane_adapter.predict(frame)         # Chạy mất ~6.8 ms

# 2. Tại thời điểm t1: GPU nạp lại chính ảnh I_t đó cho Detection Model
detect_record = detect_adapter.predict(frame)     # Chạy tiếp mất ~13.8 ms

# 3. Tại thời điểm t2: GPU nạp lại chính ảnh I_t đó cho Depth Model
depth_record = depth_adapter.predict(frame)       # Chạy tiếp mất ~19.2 ms

# 4. Tại thời điểm t3: Gom kết quả của cả 3 lần chạy trên để phân tích rủi ro
final_record = merge_frame_records([lane_record, detect_record, depth_record])
```

Hệ thống tính tổng thời gian xử lý của 1 khung hình theo công thức cộng dồn:
$$T_{total}(I_t) = T_{lane}(I_t) + T_{detect}(I_t) + T_{depth}(I_t) + T_{fusion}$$

---

### 5.3. BẢNG SO SÁNH ĐỊNH LƯỢNG: CHẠY TUẦN TỰ THỜI GIAN vs CHẠY SONG SONG PHẦN CỨNG

```
[ PHƯƠNG ÁN 1: CHẠY TUẦN TỰ THEO THỜI GIAN (TIME-MULTIPLEXED / SERIAL) ]
Frame t ──► [ UFLDv2: 6.8ms ] ──► [ YOLOv10s: 13.8ms ] ──► [ DAv2: 19.2ms ] ──► [ Fusion: 1.0ms ] ──► Output
            ◄─────────────────────────── Tổng Latency ≈ 40.8 ms (24.5 FPS) ────────────────────────►

[ PHƯƠNG ÁN 2: CHẠY SONG SONG ĐA LUỒNG (CUDA STREAMS / CONCURRENT) ]
            ┌──► [ UFLDv2: 6.8ms ] ──────────────┐
Frame t ────┼──► [ YOLOv10s: 13.8ms ] ───────────┼──► [ Đồng bộ Frame & Fusion: 2ms ] ──► Output
            └──► [ DAv2 Metric: 19.2ms ] ────────┘
            ◄───── Latency bị chi phối bởi nhánh chậm nhất ≈ 24–28 ms (35–42 FPS) ─────►
```

| Tiêu chí Đánh giá | Chạy Tuần tự theo Thời gian (Baseline hiện tại) | Chạy Song song (CUDA Streams / Asynchronous) |
| :--- | :--- | :--- |
| **Cơ chế tính Độ trễ** | **Cộng dồn (Additive Latency)**:<br>$T_{total} = T_{lane} + T_{detect} + T_{depth} + T_{fusion}$ | **Bị chi phối bởi nhánh chậm nhất**:<br>$T_{total} \approx \max(T_{lane}, T_{detect}, T_{depth}) + T_{sync}$ |
| **Độ trễ Thực tế ($p95$)** | $\approx 6.8 + 13.8 + 19.2 + 1.0 \approx \mathbf{40.8\text{ ms}}$ | $\approx \max(6.8, 13.8, 19.2) + \Delta_{CUDA} \approx \mathbf{24\text{ – }28\text{ ms}}$ |
| **Tốc độ Khung hình (FPS)** | **$24.5\text{ – }26.0\text{ FPS}$** (Trên GPU RTX 4060) | **$35.0\text{ – }42.0\text{ FPS}$** (Chia sẻ Tensor Cores) |
| **Đỉnh VRAM (Peak VRAM)** | **Cực nhẹ ($\approx 1.8\text{ GB}$)**: Mỗi model tính xong mới sang model kế tiếp, giải phóng tensor đệm. | **Cao hơn ($\approx 2.5\text{ – }2.8\text{ GB}$)**: Cả 3 model giữ tensor trung gian đồng thời trên VRAM. |
| **Độ phức tạp Lập trình** | **Rất đơn giản, ổn định $100\%$**: Không lo race condition, không dính khóa GIL. | **Phức tạp**: Cần Ring Buffer, hàng đợi bất đồng bộ và cơ chế Frame Synchronizer. |
| **Rủi ro Lệch pha Khung hình**| **$0\%$**: Cả 3 luồng luôn xử lý chung đúng $1$ frame $I_t$. | **Dễ bị lệch pha (Temporal Mismatch)**: Luồng Lane nhanh (120 FPS) chạy trước frame $I_{t+2}$, trong khi Depth mới xong $I_t$. |

---

### 5.4. LÝ DO CHỌN CHẠY TUẦN TỰ THỜI GIAN TRONG GIAI ĐOẠN BASELINE
1. **Đáp ứng Trọn vẹn Chuẩn Thời gian thực của Đề cương [FA26AI50](file:///e:/KLTN-ADAS/FA26AI50_Real-time%20Vision-Based%20Lane%20Detection,%20Object%20Detection,%20and%20Collision%20Warning%20System%20for%20Driver%20Assistance_Huynx23_trungnq46.md)**:
   - Đề cương quy định ngưỡng thời gian thực là $\ge 15\text{ – }30\text{ FPS}$.
   - Tốc độ cộng dồn **$24.5\text{ – }26\text{ FPS}$** (độ trễ $\approx 40.8\text{ ms}$) đã hoàn toàn thỏa mãn tiêu chuẩn an toàn ADAS (xe chạy $60\text{ km/h}$ chỉ di chuyển $\approx 0.68\text{m}$ giữa hai chu kỳ cảnh báo).
2. **Khắc phục Giới hạn Phần cứng Đơn GPU**:
   - Card đồ họa laptop RTX 4060 chỉ có 1 khối Tensor Core dùng chung. Chạy song song không nhân 3 tốc độ vì phần cứng vẫn phải luân phiên phân chia thời gian (Time-slicing).
3. **Tuyệt đối Loại trừ Hiện tượng Lệch pha (Zero Temporal Mismatch)**:
   - Đảm bảo Bounding box của ô tô và Bản đồ độ sâu của ô tô đó luôn được chụp lại ở **chính xác cùng một thời điểm $t$**, không có sai số trôi dạt (drift) do độ trễ hàng đợi gây ra.

---
*Tài liệu được lưu trữ làm chuẩn mực thiết kế dữ liệu đầu ra và cơ sở nghiệm thu kỹ thuật cho đồ án tốt nghiệp KLTN-ADAS.*

