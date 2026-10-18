# Báo Cáo Nghiệm Thu: Hoàn Tất Cập Nhật Số Liệu Thực Nghiệm & Chuẩn Hóa Nhãn HUD Trên Toàn Bộ Hệ Thống

## 1. Mục Tiêu Thực Hiện
1. Rà soát, trích xuất và đồng bộ 100% số liệu đo đạc thực nghiệm mới nhất từ gói artifacts `artifacts_triet_independent_pipeline.zip` (SHA-256: `d6ac320068149fe51214fe8c3bd9438faa60f28b788289d7d7632c2f58258c3b`, chạy trên 834 khung hình KITTI không cắt xén) vào các tài liệu đối chứng của Phân hệ 1 và Master Pipeline.
2. Giải quyết triệt để sự mơ hồ giữa **Độ trễ tính toán CPU (TTC Latency - đơn vị ms)** và **Thời gian va chạm vật lý ngoài đời (Physical TTC - đơn vị s)** trên dải Banner HUD hiển thị video và trong toàn bộ mã nguồn của cả 3 phân hệ và Master Integrated Pipeline.

---

## 2. Danh Mục Các Tệp Tin Đã Được Cập Nhật Đồng Bộ

### 2.1. Phân Hệ 3 (Metric Depth & TTC)
- **Tệp**: `reference_khang/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_KHANG.md`
  * **Cell 7 Lý Thuyết**: Mở rộng Giải pháp 2 (Hiệu chuẩn tuyến tính OLS với LiDAR 64 tia: Z_calib = 0.9978 * Z_raw + 0.059) và Giải pháp 3 (Bộ lọc Kalman CV 1D Thích Nghi R(z)).
  * **Tiểu mục mới**: Phân tích chi tiết cơ chế định lượng và ý nghĩa hai chỉ số độc lập trên HUD: `TTC` (Kalman) và `Loom` (Optical Looming), làm rõ nguyên nhân lệch số do rung lắc vi mô BBox và giá trị bảo vệ đa tầng (Fail-safe Verification).
  * **Mã nguồn Replay HUD (Dòng 1854)**: Đổi nhãn `TTC: {ttc_lat:.2f}ms` thành `TTC_lat: {ttc_lat:.2f}ms`.
  * **Bảng Bóc Tách Độ Trễ (Dòng 1375)**: Đổi ký hiệu `TTC` thành `TTC_lat`, cập nhật số đo thực tế CPU là `0.17 ms` (0.6%).
  * **Log Kết Quả Pha 1 (Dòng 1753)**: In rõ `Dep: 16.03ms | TTC_lat: 0.17ms`.

### 2.2. Master Integrated Pipeline
- **Tệp**: `reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md`
  * **Mã nguồn Replay HUD (Dòng 1453)**: Đổi nhãn trong `txt_line2` từ `TTC: {t_ttc:.1f}ms` thành `TTC_lat: {t_ttc:.2f}ms`.
- **Tệp**: `reference/TAI_LIEU_DOI_CHUNG_CHI_TIET_HE_THONG_TICH_HOP_MASTER_PIPELINE.md` và `.html`
  * **Bảng SOTA Cấp 1**: Cập nhật Tốc độ 45.3 FPS (Latency 22.3 ms, P95 23.4 ms), Peak VRAM 156.07 MB.
  * **Mục 6.1 (Bảng Ngân Sách Phân Bổ Thời Gian)**: Đổi tên Khâu 5 thành `Độ trễ Tính toán TTC (TTC_lat)` đo đạc `0.17 - 1.50 ms`.
  * **Mục 7.1 (Bảng Thực Nghiệm Đối Chứng Toàn Hệ Thống)**: Cập nhật dòng Master Pipeline đạt `22.31 ms | 45.27 FPS | 156.07 MB | ĐÃ NGHIỆM THU (834f)`.

### 2.3. Phân Hệ 1 (Object Detection & Tracking)
- **Tệp**: `reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md`
  * **Mã nguồn Replay HUD (Dòng 1582)**: Đổi nhãn trong `tier2_text` từ `TTC: {item['ttc_ms']:.1f}ms*` thành `TTC_lat: {item['ttc_ms']:.2f}ms*`.
- **Tệp**: `reference/TAI_LIEU_DOI_CHUNG_CHI_TIET_PHAN_HE_1_OBJECT_DETECTION_TRACKING.md` và `.html`
  * Cập nhật 100% số liệu đo đạc thực tế của 4 mô hình (YOLOv10s: 9.31ms Det, 12.38ms Track, 80.8 FPS; v10n: 9.14ms/12.00ms/83.3 FPS; v8s: 10.57ms/13.83ms/72.3 FPS; yolo11s: 10.83ms/14.08ms/71.0 FPS).
  * Cập nhật Bảng 7.2 KITTI Tracking (MOTA 3.41%, IDF1 61.22%, HOTA 1.02%, IDSW 73 lần, Peak VRAM 207.50 MB).
  * Cập nhật Bảng 7.3 Ablation ByteTrack theo 3 ngưỡng `track_low_thresh` (0.10, 0.20, 0.30).
  * Mục 8.3: Cập nhật dòng HUD Banner hiển thị `TTC_lat: 1.5ms*`.

---

## 3. Kết Quả Sau Chuẩn Hóa
1. **Tính Nhất Quán 100% Trên Giao Diện HUD Video**:
   - Dòng 2 Banner HUD của mọi video demo trong toàn bộ đồ án hiện nay đều tuân thủ cấu trúc chuẩn:
     `SUBSYSTEM: Det: X.Xms | ByT: X.Xms | Lan: X.Xms | Dep: X.Xms | TTC_lat: 0.17ms | Lead: X.Xm (TTC: Y.Ys | Loom: Z.Zs) | UI: X.Xms (Async)`
   - Người chấm/người xem video phân biệt ngay lập tức:
     * `TTC_lat: 0.17ms`: Độ trễ phần cứng CPU thực thi thuật toán.
     * `TTC: 12.3s` (hoặc `1.7s`): Thời gian va chạm vật lý ngoài đời thực.
2. **Đồng Bộ HTML Động**:
   - Cả 2 tệp HTML đối chứng đều đã được nạp tự động nội dung markdown mới nhất, sẵn sàng phục vụ trình chiếu và bảo vệ.
