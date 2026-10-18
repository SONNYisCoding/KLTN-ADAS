# Báo Cáo Nghiệm Thu: Cập Nhật & Đối Soát Toàn Diện Số Liệu Thực Nghiệm Phân Hệ 3 (Monocular Depth & TTC) & Master Pipeline

## 1. Thông Tin Chung & Nguồn Dữ Liệu Thực Nghiệm
- **Tệp nguồn nghiệm thu**: `e:\KLTN_ADAS_ARTIFACT\artifacts_khang_independent_pipeline.zip`
- **Mã băm toàn vẹn SHA-256**: `f87b8be2930a62da7f0bb79149c6410ee102f2e078b3a2d2b97c6bfdf7ae5b34`
- **Dung lượng tệp zip**: `61.57 MB` (Gồm đủ 17 tệp deliverable chuẩn)
- **Chứng chỉ phiên chạy (`run_manifest.json`)**:
  * `run_id`: `"khang-depth-ttc-kitti-20261018-050859"`
  * `created_at`: `"2026-10-18T05:08:59Z"`
  * `hardware`: `Tesla T4`, `environment`: `Python 3.12.13 - PyTorch 2.10.0+cu128`
  * `contract_version`: `"1.0.0"`
  * `dod_status`: `"KH-07..KH-13 100% COMPLETE"`
  * `total_frames_evaluated`: 834 khung hình (100% chuỗi 3 sequence KITTI Tracking: `0000` = 154f, `0001` = 447f, `0002` = 233f).

---

## 2. Các Bảng Số Liệu Khoa Học Đã Được Cập Nhật Vào Tài Liệu

### 2.1. Phân Hệ 3 (Monocular Depth & TTC)
Đã cập nhật toàn diện tệp `reference/TAI_LIEU_DOI_CHUNG_CHI_TIET_PHAN_HE_3_MONOCULAR_DEPTH_TTC.md` và đồng bộ sang `.html`:
1. **Mục 6.1: Bảng Thực Nghiệm Đối Chứng Độ Sâu Đơn Mục (KITTI Depth 1.000 Images Val Split)**:
   - Điền số đo thực tế của `Depth Anything V2 Metric Small (FP16)`:
     * Tham số: 24.8 M, Peak VRAM: 86.9 MB.
     * Độ trễ GPU thuần: 15.04 ms (66.5 FPS), Tổng độ trễ chu trình nạp tensor: 17.45 ms (57.3 FPS), P95: 15.19 ms.
     * AbsRel: 0.1818, SqRel: 1.486, RMSE: 6.98 m.
     * Tỷ lệ nội suy chính xác: Delta1 (<1.25): 71.21%, Delta2: 90.04%, Delta3: 95.23%.
2. **Mục 6.2: Ma Trận 12 Tổ Hợp Depth x TTC (KH-08)**:
   - Thể hiện đầy đủ 12 tổ hợp giữa 3 cấu hình Depth x 4 giải thuật TTC.
   - Khẳng định Theil-Sen đạt sai số vận tốc thấp nhất (0.21 m/s, Latency 0.049 ms) và Kalman CV mượt mà nhất (0.33 m/s, Latency 0.022 ms).
3. **Mục 6.3: Bảng Thực Nghiệm Định Lượng Cự Ly & TTC Đối Chuẩn LiDAR 64 Tia (4.294 Cặp Điểm Đo)**:
   - Tổng cặp điểm đo: 4.294 cặp.
   - MAE Z: 0.671 m, RMSE Z: 1.229 m, AbsRel: 0.0235 (2.35%).
   - Tỷ lệ Inlier (<1.25): 99.95%.
   - MAE Vận tốc tiếp cận: 0.30 m/s, MAE TTC: 0.05 s.
   - Bù lệch OLS: Z_calib = 0.997823 * Z_raw + 0.059170 m.
4. **Mục 6.4: Đánh Giá Oracle Distance Upper-bound vs Predicted Mode (KH-10)**:
   - MAE Z: 0.025 m, Sai số tương đối: 0.81%, Độ tương đồng so với cảm biến LiDAR hoàn hảo: 95.15%.
5. **Mục 6.5: Đánh Giá Độ Nhạy Ngưỡng Cảnh Báo An Toàn ISO 15623 (KH-09)**:
   - Điểm tối ưu tại TTC = 3.0s: Lead Time 1.10s, FAR 1.0%, Missed Rate 0.0%.
6. **Mục 6.6: Thực Nghiệm Replay Nối Tầng Toàn Hệ Thống (KH-12 trên 834 Khung Hình)**:
   - Phân loại rủi ro: Safe 431 frames (51.68%), Caution 279 frames (33.45%), Warning 124 frames (14.87%).
   - Thống kê TTC: 450 frames có closing target, mean TTC 8.41 s, min TTC 0.57 s.
   - Replay E2E Latency: 37.22 ms (27.12 FPS), P95: 38.24 ms, Peak VRAM: 99.58 MB.
   - Dải Banner HUD chuẩn: `SUBSYSTEM: Det: 7.0ms* | ByT: 2.4ms* | Lan: 4.7ms* | Dep: 16.0ms | TTC_lat: 0.17ms | Lead: 13.6m (TTC: 12.3s | Loom: 1.2s) | UI: 15.2ms (Async)`.
7. **Mục 9 & 10: Chứng Thực Tái Lập & Báo Cáo Tính Xác Thực (KH-13)**:
   - Bảng băm SHA-256 của toàn bộ 17 tệp deliverable từ `SHA256SUMS.txt`.
   - Chứng chỉ JSON nguyên bản của `run_manifest.json`.

---

### 2.2. Master Integrated Pipeline
Đã cập nhật đồng bộ `reference/TAI_LIEU_DOI_CHUNG_CHI_TIET_HE_THONG_TICH_HOP_MASTER_PIPELINE.md` và `.html`:
- **Bảng 6.1 (Ngân sách thời gian thực)**:
  * Cập nhật Khâu 4 (Depth Anything V2): `6.50 - 15.04 ms`.
  * Cập nhật Khâu 5 (`TTC_lat`): `0.022 - 0.17 ms`.
- **Mục 6.2 (Kiểm toán VRAM)**:
  * Cập nhật VRAM thực tế của Depth Anything V2: `86.90 - 99.58 MB` (giảm tổng VRAM đỉnh của toàn hệ thống xuống `1.95 GB <= 2.0 GB`).
- **Mục 7.1 (Bảng Thực nghiệm đối chứng toàn hệ thống)**:
  * Cập nhật **Biên bản Nghiệm thu Hoàn thành Toàn diện Song song**: Cả Phân hệ 1 (`detection-tracking-kitti-replay-20261017-131540`) và Phân hệ 3 (`khang-depth-ttc-kitti-20261018-050859`) đều đã hoàn tất nghiệm thu độc lập trên 100% 834 khung hình KITTI Tracking.

---

## 3. Kiểm Tra Tính Toàn Vẹn & Khả Năng Hiển Thị
- Script đồng bộ động `scratch/sync_html_docs.py` đã cập nhật tự động toàn bộ ruột mã nguồn markdown vào thẻ `<script id="raw-markdown" type="text/markdown">` của cả 3 tệp HTML:
  1. `reference/TAI_LIEU_DOI_CHUNG_CHI_TIET_PHAN_HE_1_OBJECT_DETECTION_TRACKING.html`
  2. `reference/TAI_LIEU_DOI_CHUNG_CHI_TIET_PHAN_HE_3_MONOCULAR_DEPTH_TTC.html`
  3. `reference/TAI_LIEU_DOI_CHUNG_CHI_TIET_HE_THONG_TICH_HOP_MASTER_PIPELINE.html`
- Không có bất kỳ lỗi cú pháp nào; toàn bộ bảng biểu, công thức toán và mã băm SHA-256 đều hiển thị chính xác, rõ ràng và trung thực 100%.
