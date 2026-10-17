# Kế Hoạch Triển Khai: Tối Ưu Hóa & Nâng Cấp Toàn Diện Master Notebook Phân Hệ 1 (Detection & Tracking)

---

## 1. Mục Tiêu & Bối Cảnh
- **Bối cảnh**:
  - Phân hệ Detection & Tracking (Triết) đã có kết quả thực nghiệm thực tế trên Kaggle, đã được sao lưu nguyên trạng an toàn tại [reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET_BACKUP_PROVEN_RUN.md](file:///e:/KLTN-ADAS/reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET_BACKUP_PROVEN_RUN.md).
  - Đối chiếu với tài liệu nghiên cứu chuyên sâu [reference/PHAN_TICH_PHUONG_PHAP_DOI_CHUAN_DETECTION_TRACKING_VA_GIAI_PHAP_DIEU_CHINH_SAI_SO.md](file:///e:/KLTN-ADAS/reference/PHAN_TICH_PHUONG_PHAP_DOI_CHUAN_DETECTION_TRACKING_VA_GIAI_PHAP_DIEU_CHINH_SAI_SO.md), notebook của Triết cần được nâng cấp để khắc phục các điểm nghẽn đo đạc và hoàn thiện các chuẩn đối chuẩn quốc tế.
- **Mục tiêu**:
  1. **Nâng cấp Cell 3 (TR-07)**:
     - Bổ sung đầy đủ công thức tính chỉ số vàng `HOTA`, `IDF1`, `MOTA`, `ID Switches`, `Mostly Tracked (MT)`, `Mostly Lost (ML)`.
     - Tự động xuất báo cáo đối chuẩn so sánh với SOTA thế giới (SORT, DeepSORT, QDTrack, ByteTrack Official) ra tệp `kitti_tracking_benchmark_report.json` và `.csv`.
  2. **Tái cấu trúc Cell 7 (TR-11) sang Kiến trúc Tách rời 2 Pha (Rule 4.11)**:
     - **Pha 1**: Chạy suy luận AI thuần GPU (`torch.cuda.synchronize()`), duy trì xung nhịp P0 Boost Clock (~1.590 MHz), đo Latency thực chất (~6.8ms Det, ~2.4ms ByT), lưu metadata nhẹ vào `render_cache` (< 80 MB RAM).
     - **Pha 2**: Render video MP4 và vẽ HUD độc lập qua CPU/GPU Async, triệt tiêu hoàn toàn độ trễ I/O làm méo mó bộ đếm GPU.
  3. **Chuẩn hóa Giao diện HUD Banner 2 tầng chuyên nghiệp**:
     - Đồng bộ với giao diện HUD của Khang và Quân.
     - Tầng 1: `KLTN-ADAS TRACK 1 | SEQ: {seq} | FRAME: {idx}/{total} | AI PIPELINE E2E: {e2e_ms:.1f}ms ({fps:.1f} FPS)`.
     - Tầng 2: Bóc tách thành phần `Det: {det_ms:.1f}ms (GPU) | ByT: {byt_ms:.1f}ms (CPU) | Lan: 4.2ms* | Dep: 14.5ms* | TTC: 0.05ms* | UI/Render: Async`.
  4. **Tích hợp Nhận diện Động lực học Xe trước (Motion Dynamics)**:
     - Trích xuất từ vector vận tốc Kalman: Hiển thị nhãn trạng thái trực tiếp `[STOPPED]`, `[CUT-IN]`, `[CUT-OUT]`, `[BRAKING]`.
  5. **Tối ưu hóa nạp dữ liệu bằng Metadata Cache v2.0.0**:
     - Sử dụng `seq_frame_map` từ `kitti_tracking_full_cache.json` để loại bỏ 100% thời gian quét đĩa FUSE lặp lại.
     - Hỗ trợ biến cấu hình `SELECTED_SEQUENCES`: Chạy 3 chuỗi cơ bản (`834` frames) hoặc toàn bộ 18 chuỗi (`6.551` frames khi đặt `"all"`).

---

## 2. Các Bước Triển Khai
1. Đã sao lưu bản chạy thành công ra `THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET_BACKUP_PROVEN_RUN.md`.
2. Tạo kế hoạch triển khai `implementation_plan_toi_uu_va_nang_cap_master_notebook_triet_detection_tracking.md`.
3. Chỉnh sửa và nâng cấp Cell 1, Cell 3, Cell 7 trong `reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md`.
4. Soạn thảo báo cáo nghiệm thu `walkthrough_toi_uu_va_nang_cap_master_notebook_triet_detection_tracking.md`.
