# Walkthrough: Hoàn Thành Liệt Kê Chi Tiết Nội Dung Bàn Giao và Điều Kiện Cần Thiết Để Chạy Master Pipeline

## 1. Kết quả thực hiện
Đã khởi tạo thành công tài liệu quy chuẩn kỹ thuật tại:
👉 [`reference/NOI_DUNG_BAN_GIAO_VA_YEU_CAU_MASTER_PIPELINE.md`](file:///e:/KLTN-ADAS/reference/NOI_DUNG_BAN_GIAO_VA_YEU_CAU_MASTER_PIPELINE.md)

## 2. Các điểm cốt lõi đã được xác lập chính xác 100%

### A. Triết (Track 1: Object Detection & Tracking):
- **Bàn giao**:
  1. Trọng số `best.pt` đã train BDD100K 50 epochs.
  2. Adapter `UltralyticsDetectorAdapter(BaseAdapter)`.
  3. Dữ liệu frame: `tuple[Detection, ...]` gồm `bbox: BBox`, `track_id: str`, `label: str`, `confidence: float`.
- **Cần thiết**: Chỉ cần ảnh `frame`. Độc lập 100%.

### B. Quân (Track 2: Lane Detection & Master Architecture):
- **Bàn giao**:
  1. Trọng số `ufldv2_r18.pth` trên CULane.
  2. Adapter `UFLDv2Adapter(BaseAdapter)`.
  3. Dữ liệu frame: `LaneEstimate` (tọa độ vạch chuẩn hóa $[0, 1]$, B-Spline curve smoothing, độ lệch $y_{offset}$, cờ LDW ISO 17361).
  4. Cốt lõi: Lớp điều phối `IntegratedPipeline` và hàm gộp `merge_frame_records()`.
- **Cần thiết**: Ảnh `frame` + 2 adapter của Triết và Khang để nạp vào pipeline.

### C. Khang (Track 3: Monocular Depth Estimation & TTC):
- **Bàn giao**:
  1. Checkpoint `depth_anything_v2_vits.pth`.
  2. Adapter `DepthAnythingV2Adapter(BaseAdapter)`.
  3. Dữ liệu frame: `DepthArtifact` (Depth map metric $Z$ tính bằng mét).
  4. Thuật toán `estimate_ttc()` xuất ra `TtcEstimate(d, v_rel, TTC_seconds)`.
- **Cần thiết**:
  - Ảnh `frame`.
  - **Bắt buộc cần từ Triết**: Bounding boxes và `track_id` của từng xe để crop lấy `median(Z[bbox])`.

### D. Khối Logic Hợp Nhất (Risk & Fusion Engine):
- Điểm giao thoa 3 luồng:
  - Quân cấp `lanes` để xác định xe có nằm trong làn mình hay không (`in_ego_path`).
  - Triết cấp vị trí và track xe (`detections`).
  - Khang cấp khoảng cách $d$ và $TTC$.
- Quyết định cảnh báo 3 cấp độ (Safe / Warning / Critical) theo ISO 15623 và cảnh báo lệch làn ISO 17361.
