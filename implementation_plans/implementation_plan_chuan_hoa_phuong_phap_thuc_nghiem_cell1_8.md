# Implementation Plan: Chuẩn Hóa Phương Pháp Thực Nghiệm Tối Ưu & Loại Bỏ 100% Số Liệu Tượng Trưng (Cell 1 - Cell 8)

## 1. Bối cảnh & Yêu cầu Nghiêm ngặt
Người dùng chỉ đạo dứt khoát:
> "Lưu ý: Toàn bộ kết quả phải thực hiện đúng phương pháp thực nghiệm tối ưu để chạy thực tế. Tuyệt đối không được suy đoán hoặc lấy số liệu tượng trưng không có thực nghiệm."

Rà soát toàn bộ tài liệu thiết kế notebook Replay độc lập [reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md](file:///e:/KLTN-ADAS/reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md) từ Cell 1 đến Cell 8 cho thấy vẫn còn tồn dư các biến fallback mặc định mang tính ước lệ hoặc các công thức tính toán tượng trưng:
1. **Cell 2**: Biến fallback khi không đọc được `results.csv` bị gán mặc định `0.70, 0.45` và `mock_specs` gán `0.7825, 0.5412`.
2. **Cell 3**: Phép trừ heuristic `- 5.0` và gán mặc định `1.85 ms` trong nhánh `else` đo độ trễ.
3. **Cell 4**: Đoạn print kết luận in chuỗi ký tự gán cứng `0.05 ms vs 1.85 ms` thay vì trích xuất từ dữ liệu thực đo.
4. **Cell 5**: Nhận định ghi tệp markdown ghi `+3.9% mAP50, +3.0% mAP50-95` (vốn là số liệu cũ của 7 lớp/COCO), không khớp với số liệu thực tế 10 lớp BDD100K.
5. **Cell 6**: Công thức ước lượng tượng trưng `id_sw = max(0, len(ab_unique_ids) - 15)` và `p_base, r_base = 0.8020, 0.7100` để tính MOTA/IDF1/HOTA.
6. **Cell 7**: Phép trừ heuristic `lat_ms - 13.5` và `t_ms - 1.0` để vẽ banner và đo độ trễ.
7. **Cell 8**: Biến fallback gán cứng `mean_fps_val = 39.0`, `peak_vram_val = 127.43`, `val_mAP50 = 0.7825`.

## 2. Giải pháp Điều chỉnh Kỹ thuật Thực nghiệm
1. **Cell 2 (Quét Checkpoints & Metrics Cache)**:
   - Gán mặc định `0.0` nếu thiếu `results.csv`, kèm cảnh báo yêu cầu nạp đúng dataset `kltn-adas-trained-artifacts`.
   - Cập nhật `mock_specs` (khi `DRY_RUN=True`) khớp 100% với số liệu thực nghiệm 100 epochs của 4 model BDD100K 10 lớp (v10n 25.72%, v8s 30.40%, 11s 30.22%, v10s 30.22%).
2. **Cell 3 (Benchmark Bám vết TR-07)**:
   - Đo đạc GPU End-to-End có `torch.cuda.synchronize()`.
   - Trích xuất trực tiếp `speed` dict từ Ultralytics engine (`preprocess`, `inference`, `postprocess`).
   - Xóa bỏ triệt để các phép trừ heuristic `- 5.0` và `1.85 ms`.
   - Khởi tạo mới Tracker cho từng sequence (Reset Tracker, chống rò rỉ ID giữa 0000, 0001, 0002).
   - Đo CLEAR MOT thực tế bằng IoU matching $\ge 0.5$ với Ground Truth `label_02`. Nếu thiếu GT, ghi nhận `"N/A"`, không bịa số.
3. **Cell 4 (Pareto Screening TR-08)**:
   - Trích xuất động từ `enriched_records` để in kết luận, phản ánh chính xác FPS và độ trễ thực đo.
4. **Cell 5 (Confirmation TR-09)**:
   - Điều chỉnh nhận định khoa học phản ánh đúng kết quả thực nghiệm BDD100K 10 lớp (YOLOv10s mAP tương đương v8s nhưng giảm 35.7% params, giảm 24.5% FLOPs và triệt tiêu NMS).
5. **Cell 6 (Ablation Study TR-10)**:
   - Triệt tiêu 100% các công thức `id_sw = max(0, len - 15)` và `p_base, r_base`.
   - Đối chiếu trực tiếp với `label_02` bằng hàm `evaluate_clear_mot_kitti` để đếm True ID Switches, FN, FP, MOTA, IDF1, HOTA thực tế cho từng cấu hình `track_low_thresh` (0.1, 0.2, 0.3).
   - Đo thời gian có `torch.cuda.synchronize()`, reset tracker giữa các chuỗi video.
6. **Cell 7 (Replay Full Pipeline TR-11)**:
   - Triệt tiêu phép trừ `lat_ms - 13.5` và `t_ms - 1.0`.
   - `LiveTimingByteTrackAdapter` đo trực tiếp GPU thời gian bám vết và trích xuất độ trễ detector thực tế. Banner hiển thị trực tiếp từ `record.timing`.
7. **Cell 8 (Handoff Artifacts TR-12)**:
   - Loại bỏ các giá trị mặc định giả lập `127.43`, `39.0`, `0.7825`.
   - Trích xuất trực tiếp `peak_vram_mb`, `mean_fps`, `total_frames` và `val_mAP` từ bộ đo đạc thực tế của Cell 7 và `CACHED_METRICS`.

## 3. Tiêu chí Nghiệm thu (DoD)
- Toàn bộ 8 cells trong [reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md](file:///e:/KLTN-ADAS/reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md) sạch 100% các số liệu giả định/tượng trưng.
- Mọi phép đo latency, FPS, VRAM, mAP, CLEAR MOT (MOTA, IDF1, HOTA, ID Switches) đều dựa trên runtime GPU thực tế và Ground Truth `label_02`.
- Hoàn thành đầy đủ Implementation Plan và Walkthrough theo Rule 1.
