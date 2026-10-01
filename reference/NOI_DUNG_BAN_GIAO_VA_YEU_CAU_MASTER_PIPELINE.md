# NỘI DUNG BÀN GIAO VÀ ĐIỀU KIỆN ĐẦU VÀO CỦA TỪNG THÀNH VIÊN ĐỂ TÍCH HỢP MASTER PIPELINE

> **Tài liệu quy chuẩn kỹ thuật**: Xác lập giao ước bàn giao (Deliverables) và các phụ thuộc đầu vào (Inputs/Dependencies) giữa **Triết**, **Quân** và **Khang** khi tích hợp vào `IntegratedPipeline` theo chuẩn bất biến **`FrameRecord v1.0`**.

---

## 1. TỔNG QUAN KIẾN TRÚC MASTER PIPELINE

Căn cứ vào mã nguồn cốt lõi tại [`contracts.py`](file:///e:/KLTN-ADAS/Phân%20chia/Quân/src/adas_baselines/contracts.py) và [`pipeline.py`](file:///e:/KLTN-ADAS/Phân%20chia/Quân/src/adas_baselines/pipeline.py):
- `IntegratedPipeline` hoạt động theo nguyên lý **Adapter Pattern**: nhận một danh sách `adapters: Sequence[BaseAdapter]`.
- Trên mỗi khung hình `frame`, pipeline gọi tuần tự/đồng thời hàm `adapter.predict(frame, frame_id, timestamp_seconds)`.
- Hàm `merge_frame_records()` tự động hợp nhất các trường không trùng lặp thành một bản ghi duy nhất:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                              CANONICAL FrameRecord (v1.0)                              │
├────────────────────────────────────────────────────────────────────────────────────────┤
│  • frame_id: str                      • timestamp_seconds: float                       │
│  • lanes: LaneEstimate                (do QUÂN bàn giao)                               │
│  • detections: tuple[Detection, ...]  (do TRIẾT bàn giao)                              │
│  • depth: DepthArtifact               (do KHANG bàn giao)                              │
│  • risk: RiskAssessment               (FUSION ENGINE kết nối dữ liệu 3 người)          │
│  • timing: Timing                     (Tổng hợp độ trễ ms, FPS, Peak VRAM)            │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. BẢNG TỔNG HỢP GIAO ƯỚC BÀN GIAO VÀ ĐẦU VÀO GIỮA 3 THÀNH VIÊN

| Thành viên | Trách nhiệm chuyên môn | Nội dung BÀN GIAO cho Master Pipeline (Outputs) | Nội dung CẦN THIẾT từ người khác (Inputs) | Định dạng dữ liệu chuẩn |
| :--- | :--- | :--- | :--- | :--- |
| **Triết** | Phát hiện & Bám vết vật thể (YOLOv10s + ByteTrack) | 1. File trọng số `.pt` đã train trên BDD100K.<br>2. Lớp `UltralyticsDetectorAdapter(BaseAdapter)`.<br>3. Danh sách `tuple[Detection, ...]`. | Ảnh RGB/BGR đầu vào (`frame`). Không phụ thuộc vào Quân và Khang. | `Detection(label, confidence, bbox, track_id, class_id)` |
| **Quân** | Phát hiện vạch làn & Kiến trúc Master Pipeline | 1. File trọng số `ufldv2_r18.pth`.<br>2. Lớp `UFLDv2Adapter(BaseAdapter)`.<br>3. Bản ghi `LaneEstimate` (tọa độ vạch B-Spline).<br>4. Độ lệch tâm ngang $y_{offset}$ & Cờ cảnh báo LDW.<br>5. **Bộ điều phối `IntegratedPipeline`**. | Ảnh RGB/BGR đầu vào (`frame`). Để chạy full pipeline: Cần nhận `detection_adapter` của Triết và `depth_adapter` của Khang. | `LaneEstimate(left, right, polylines, confidence)` |
| **Khang** | Ước lượng độ sâu & Phân tích rủi ro va chạm | 1. Checkpoint `depth_anything_v2_vits.pth`.<br>2. Lớp `DepthAnythingV2Adapter(BaseAdapter)`.<br>3. Bản ghi `DepthArtifact` (Depth map metric $Z$).<br>4. Module `estimate_ttc()` (tính khoảng cách $d$, vận tốc $v_{rel}$, $TTC$). | 1. Ảnh `frame`.<br>2. **Từ Triết**: Danh sách `detections` (Bounding Box và `track_id`) để cắt vùng lấy median depth $d_{obj}$. | `DepthArtifact(format, scale_type='metric', units='m')` & `TtcEstimate` |
| **Chung** | Risk & Fusion Engine (Logic cảnh báo) | Bản ghi `RiskAssessment`: Cấp độ rủi ro (Safe / Warning / Critical), $TTC$, khoảng cách $d$, cờ cảnh báo FCW và LDW. | 1. **Quân**: `lanes` để xác định hành lang xe mình (`in_ego_path`).<br>2. **Triết**: `detections` xe trước.<br>3. **Khang**: `depth` & thuật toán TTC. | `RiskAssessment(level, score, ttc_seconds, distance_m, in_ego_path, reason_codes)` |

---

## 3. CHI TIẾT NỘI DUNG BÀN GIAO VÀ ĐẦU VÀO CỦA TỪNG NGƯỜI

```mermaid
graph TD
    subgraph S_TRIET["1. NGUYỄN MINH TRIẾT (Detection & Tracking)"]
        T_IN["INPUT: Frame RGB (1280x720)"] --> T_MODEL["YOLOv10s + ByteTrack"]
        T_MODEL --> T_OUT1["File trọng số: best.pt (SHA-256)"]
        T_MODEL --> T_OUT2["Adapter: UltralyticsDetectorAdapter"]
        T_MODEL --> T_OUT3["Output: tuple[Detection, ...] (BBox, track_id, label)"]
    end

    subgraph S_QUAN["2. NGUYỄN TRẦN MINH QUÂN (Lane & Integration)"]
        Q_IN["INPUT: Frame RGB (1280x720)"] --> Q_MODEL["UFLDv2 ResNet-18 + B-Spline"]
        Q_MODEL --> Q_OUT1["File trọng số: ufldv2_r18.pth"]
        Q_MODEL --> Q_OUT2["Adapter: UFLDv2Adapter"]
        Q_MODEL --> Q_OUT3["Output: LaneEstimate (left, right, B-Spline)"]
        Q_MODEL --> Q_OUT4["Output: Độ lệch y_offset & Cảnh báo LDW ISO 17361"]
        Q_MODEL --> Q_OUT5["Cốt lõi: Cỗ máy IntegratedPipeline"]
    end

    subgraph S_KHANG["3. ĐỖ KHANG (Depth & TTC)"]
        K_IN["INPUT: Frame RGB + BBoxes từ Triết"] --> K_MODEL["Depth Anything V2 + TTC Calculator"]
        K_MODEL --> K_OUT1["File checkpoint: depth_anything_v2_vits.pth"]
        K_MODEL --> K_OUT2["Adapter: DepthAnythingV2Adapter"]
        K_MODEL --> K_OUT3["Output: DepthArtifact (Metric Z in meters)"]
        K_MODEL --> K_OUT4["Output: estimate_ttc() -> d, v_rel, TTC_seconds"]
    end

    subgraph S_FUSION["4. MASTER RISK FUSION ENGINE (HỢP NHẤT)"]
        T_OUT3 & Q_OUT3 & K_OUT3 & K_OUT4 --> F_ENGINE["Risk & Decision Engine"]
        F_ENGINE --> F_OUT["FrameRecord v1.0 -> RiskAssessment (FCW + LDW Alert)"]
    end
```

### 3.1. NGUYỄN MINH TRIẾT (Track 1: Object Detection & Tracking)

#### A. Nội dung bàn giao (Deliverables):
1. **Tệp trọng số mô hình**:
   - `yolov10s_bdd100k_best.pt` (hoặc biến thể nano/small tương đương) huấn luyện qua 50 epochs trên BDD100K.
   - Mã băm kiểm định SHA-256 đi kèm.
2. **Lớp Adapter tích hợp**:
   - `UltralyticsDetectorAdapter(BaseAdapter)` nằm trong `src/adas_baselines/detection/external.py`.
3. **Dữ liệu xuất ra trên mỗi Frame (`contracts.py`)**:
   - Trả về danh sách `detections: tuple[Detection, ...]`.
   - Mỗi phần tử gồm:
     - `label: str`: Thuộc 10 lớp ADAS (`car`, `truck`, `bus`, `pedestrian`, `rider`, v.v.).
     - `confidence: float`: Ngưỡng tin cậy $\ge 0.25$.
     - `bbox: BBox(xmin, ymin, xmax, ymax)`: Tọa độ pixel hộp giới hạn trong ảnh gốc.
     - `track_id: str`: Định danh vật thể duy nhất không đổi qua các frame liên tiếp (do ByteTrack duy trì).
     - `class_id: int`: ID số của lớp đối tượng.
   - Thống kê thời gian `timing: Timing(preprocess_ms, inference_ms, postprocess_ms, peak_vram_mb)`.
4. **Báo cáo độc lập**:
   - Bảng mAP50, mAP50-95, số lượng ID switches, đồ thị latency.

#### B. Nội dung cần thiết để chạy (Inputs):
- Chỉ cần mảng hình ảnh `frame` (NumPy BGR/RGB $1280 \times 720$ hoặc $640 \times 640$).
- Hoàn toàn độc lập, không phụ thuộc vào lane của Quân hay depth của Khang.

---

### 3.2. NGUYỄN TRẦN MINH QUÂN (Track 2: Lane Detection & Master Architecture)

#### A. Nội dung bàn giao (Deliverables):
1. **Tệp trọng số mô hình Lane**:
   - `ufldv2_resnet18_culane.pth` (hoặc checkpoint Canny-Hough baseline) kèm SHA-256.
2. **Lớp Adapter tích hợp**:
   - `UFLDv2Adapter(BaseAdapter)` kế thừa `BaseAdapter`.
3. **Dữ liệu xuất ra trên mỗi Frame (`contracts.py`)**:
   - `lanes: LaneEstimate`:
     - `left: tuple[LanePoint, ...]`, `right: tuple[LanePoint, ...]`: Tọa độ vạch làn đã chuẩn hóa về dải $[0.0, 1.0]$.
     - `polylines: tuple[LanePolyline, ...]`.
     - `confidence: float`: Độ tin cậy nhận diện làn.
   - Chuỗi tọa độ vạch cong mượt mà sau khi qua thuật toán làm mịn **B-Spline curve smoothing**.
   - Độ lệch ngang tim xe **$y_{offset}$** (mét) và cờ cảnh báo **LDW (Lane Departure Warning)** khi $|y_{offset}| > 0.45\text{ m}$ theo chuẩn ISO 17361.
   - Thống kê thời gian `timing: Timing(preprocess_ms, inference_ms, postprocess_ms)`.
4. **Cỗ máy điều phối Master Pipeline (`IntegratedPipeline`)**:
   - Là người bàn giao lớp `IntegratedPipeline` và hàm `merge_frame_records()`.
   - File log đầu ra chuẩn bất biến `frames.jsonl`.
5. **Báo cáo độc lập**:
   - Bảng $F_1$-measure trên 9 kịch bản CULane (Đêm, Đông đúc, Đường cong, v.v.), biểu đồ Pareto $F_1$ vs FPS vs VRAM.

#### B. Nội dung cần thiết để chạy (Inputs):
- Ảnh đầu vào `frame`.
- Để chạy Master Pipeline hoàn chỉnh: Quân cần nhận `detection_adapter` của Triết và `depth_adapter` của Khang để đưa vào hàm khởi tạo:
  ```python
  pipeline = IntegratedPipeline([quan_lane_adapter, triet_det_adapter, khang_depth_adapter])
  ```

---

### 3.3. ĐỖ KHANG (Track 3: Monocular Depth Estimation & TTC)

#### A. Nội dung bàn giao (Deliverables):
1. **Tệp trọng số mô hình Depth**:
   - `depth_anything_v2_vits_metric.pth` (pretrained chính thức trên VKITTI / LiDAR-KITTI) kèm SHA-256.
2. **Lớp Adapter tích hợp**:
   - `DepthAnythingV2Adapter(BaseAdapter)`.
3. **Dữ liệu xuất ra trên mỗi Frame (`contracts.py`)**:
   - `depth: DepthArtifact`:
     - `scale_type: "metric"`, `units: "m"`
     - Bản đồ độ sâu vật lý $Z(x, y)$ dưới dạng mảng `float32` (giá trị mỗi pixel là khoảng cách tính bằng mét).
   - Thống kê thời gian `timing: Timing(preprocess_ms, inference_ms, postprocess_ms)`.
4. **Thuật toán tính TTC theo chuỗi thời gian (`depth/ttc.py`)**:
   - Hàm `estimate_ttc(observations, method="linear_regression")`.
   - Đầu ra `TtcEstimate`:
     - `distance_m: float`: Khoảng cách từ xe mình đến xe mục tiêu (lấy giá trị trung vị median trong Bounding Box).
     - `relative_speed_mps: float`: Vận tốc tiếp cận tương đối $v_{rel} = -\frac{dd}{dt}$.
     - `ttc_seconds: float | None`: Thời gian còn lại tới điểm va chạm ($TTC = \frac{d}{v_{rel}}$).
     - `reason: str`: Mã trạng thái (`"approaching"`, `"diverging"`, `"stationary"`, v.v.).
5. **Báo cáo độc lập**:
   - Bảng chỉ số depth ($AbsRel < 0.12$, $RMSE$, $\delta_1$).
   - Bảng đánh giá ma trận 12 tổ hợp (3 Depth Models x 4 TTC Methods) trên KITTI/CCD.

#### B. Nội dung cần thiết để chạy (Inputs):
- Ảnh đầu vào `frame` để chạy mô hình suy luận Depth Map.
- **BẮT BUỘC CẦN TỪ TRIẾT**: Danh sách các hộp giới hạn `detections` (Bounding Box `BBox` và `track_id` của từng xe).
  - Khang không thể tự biết xe ở đâu nếu không có bounding box của Triết. Khang dùng `bbox` của Triết để crop vùng depth tương ứng:
    $$d_{obj} = \text{median}\Big(Z\big[y_{min}:y_{max},\, x_{min}:x_{max}\big]\Big)$$

---

## 4. KHỐI LOGIC HỢP NHẤT RỦI RO TOÀN HỆ THỐNG: RISK & FUSION ENGINE

Đây là điểm giao thoa tối quan trọng kết nối toàn bộ thành quả của 3 thành viên để sinh ra trường dữ liệu cuối cùng:
`risk: RiskAssessment | None` trong `FrameRecord`.

### Cơ chế hoạt động của Risk Engine:
1. **Xác định xe đi chung làn (`in_ego_path`)**:
   - Lấy tọa độ 2 dải phân làn `left` và `right` từ **Quân**.
   - Kiểm tra xem tâm đáy hộp giới hạn $(x_{center}, y_{bottom})$ của xe từ **Triết** có nằm lọt vào giữa 2 đường cong B-Spline hay không.
   - Nếu nằm ngoài làn $\rightarrow$ Đặt `in_ego_path = False` (Không cảnh báo phanh ma khi xe ở làn bên cạnh).
   - Nếu nằm trong làn $\rightarrow$ Đặt `in_ego_path = True` (Mục tiêu có nguy cơ va chạm trực diện).
2. **Ước tính khoảng cách và TTC**:
   - Lấy khoảng cách $d$ và $TTC$ tương ứng từ **Khang** cho chiếc xe đi đầu trong làn (Lead Vehicle).
3. **Phát tín hiệu cảnh báo chủ động (Active Safety Decision)**:
   - Theo chuẩn **ISO 15623 (Forward Collision Warning - FCW)**:
     - $TTC > 3.0\text{ s}$ hoặc $d > 30\text{ m}$: `level = "SAFE"` (Màu xanh lá).
     - $1.5\text{ s} < TTC \le 3.0\text{ s}$: `level = "WARNING"` (Màu vàng cam).
     - $TTC \le 1.5\text{ s}$: `level = "CRITICAL"` (Màu đỏ chói, kích hoạt còi báo động khẩn cấp).
   - Theo chuẩn **ISO 17361 (Lane Departure Warning - LDW)**:
     - Nếu độ lệch xe $|y_{offset}| > 0.45\text{ m}$: Bổ sung mã lỗi `reason_codes = ("lane_departure_warning",)`.

---

## 5. CHECKLIST NGHIỆM THU ĐỂ MASTER PIPELINE SẴN SÀNG CHẠY

- [ ] **Triết**: Cung cấp file trọng số `best.pt` + class `UltralyticsDetectorAdapter`.
- [ ] **Khang**: Cung cấp checkpoint `depth_anything_v2_vits.pth` + class `DepthAnythingV2Adapter`.
- [ ] **Quân**: Cung cấp checkpoint `ufldv2_r18.pth` + class `UFLDv2Adapter` + file điều phối `IntegratedPipeline`.
- [ ] **Tích hợp**: Ghép nối `RiskFusionEngine` kết nối 3 luồng và xuất log ra `frames.jsonl`.
- [ ] **Desktop**: Nạp toàn bộ vào giao diện `app_adas_gui.py` hiển thị dashboard thời gian thực.
