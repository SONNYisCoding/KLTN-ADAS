# KẾ HOẠCH ĐIỀU CHỈNH CODE CHI TIẾT: NOTEBOOK KIỂM THỬ ĐỘC LẬP & REPLAY BÁM VẾT TRIỆT (TR-07 ĐẾN TR-12)

## 1. MỤC TIÊU CỐT LÕI & NGUYÊN TẮC THIẾT KẾ
1. **Kiến trúc Tinh Gọn (Zero Heavy Payload)**:
   - Gỡ bỏ hoàn toàn dataset `kltn-adas-merged-data` (4.69 GB, 160.000 files) khỏi notebook Replay.
   - Chỉ sử dụng đúng **4 Datasets chuyên dụng**:
     1. `kltn-adas-config` (~50 MB): File cấu hình bài toán và siêu dữ liệu.
     2. `kltn-adas-source-bundle` (~300 KB): Bộ mã nguồn `adas_baselines`.
     3. `kltn-adas-trained-artifacts` (~1.5 GB): Checkpoints `best.pt` và logs `results.csv` của 4 mô hình 100 epochs.
     4. `kltn-adas-integration-data` (5.33 GB): Dữ liệu chuỗi KITTI Tracking thực tế (834 frames).
2. **Kế Thừa Thành Quả Huấn Luyện (Artifact-First Evaluation)**:
   - 4 mô hình đối chứng đa thế hệ (`YOLOv10n`, `YOLOv8s`, `YOLO11s`, `YOLOv10s`) **đã được huấn luyện trọn vẹn 100 epochs** trên tập BDD100K 10 lớp và đã có sẵn `results.csv`, `best.pt`, `args.yaml` trong `kltn-adas-trained-artifacts`.
   - Tuyệt đối không chạy lại `model.val()` trên 10.000 ảnh để tránh nghẽn I/O.
3. **Bảo Tồn Toàn Vẹn Phần Cứng (Natural Multi-GPU Visibility)**:
   - Giữ nguyên khả năng nhận diện cả 2 GPU Tesla T4 tự nhiên, không khóa cứng `CUDA_VISIBLE_DEVICES = "0"` ở cấp hệ điều hành. Chỉ định `device="cuda:0"` cho luồng suy luận chuỗi video.
4. **Bảo Toàn 100% Phạm Vi Dữ Liệu Thực Tế (DoD TR-07 đến TR-12)**:
   - Chạy ByteTrack và Replay trên **toàn bộ 100% khung hình thực tế** (đủ 834 frames của cả 3 chuỗi KITTI: `0000`, `0001`, `0002`), không cắt xén heuristic.
5. **Hoàn Thiện Bộ Dữ Liệu BDD100K 10 Lớp với `val.cache` & `train.cache`**:
   - Cung cấp công cụ chuẩn `tools/generate_bdd100k_cache.py` để sinh sẵn cả 2 tệp cache nhị phân cho tập dữ liệu BDD100K 10 lớp, giúp nạp 80.000 nhãn trong 0.2 giây.
6. **Thời Gian Thực Thi Cam Kết**: Giảm từ 25.937 giây (~7.2 giờ) xuống còn **8 - 12 phút** cho toàn bộ 8 Cells.

---

## 2. KẾ HOẠCH ĐIỀU CHỈNH CHI TIẾT TỪ CELL 1 ĐẾN CELL 8

| Cell | Nhiệm vụ | Hiện trạng gây nghẽn / Rủi ro | Giải pháp điều chỉnh chi tiết | Thời gian chạy dự kiến |
| :---: | :--- | :--- | :--- | :---: |
| **Cell 1** | Setup Môi trường & Codebase | `pip install` có thể kích hoạt AutoUpdate gói `lap` gây block; `CellLogger` che lấp output Kaggle. | • Cài đặt `lapx` với `--prefer-binary` triệt tiêu AutoUpdate.<br>• Thêm cờ `flush=True` vào terminal logger.<br>• Cấu hình đường dẫn tới đúng 4 datasets cần thiết (bỏ `merged-data`). | **~45 giây** |
| **Cell 2** | Quét Checkpoints & Metrics Cache | Đọc file phân tán, tạo symlink BDD100K val không cần thiết. | • Quét 4 thư mục phẳng chuẩn mực từ `kltn-adas-trained-artifacts`.<br>• Đọc trước toàn bộ chỉ số từ `results.csv` vào `CACHED_METRICS` (nhanh 0.05s).<br>• Kiểm tra SHA-256 của 4 file `best.pt`. Bỏ symlink BDD100K. | **~2 giây** |
| **Cell 3** | **TR-07**: Bám vết ByteTrack trên KITTI (4 Models) | Chạy lại `yolo_model.val()` trên 40.000 ảnh validation qua FUSE mount không có cache. | • **LOẠI BỎ HOÀN TOÀN** lệnh `yolo_model.val()`. Lấy mAP từ `CACHED_METRICS`.<br>• Chỉ chạy bám vết ByteTrack với `UltralyticsByteTrackAdapter(..., device="cuda:0")` trên cả 3 chuỗi KITTI (834 frames).<br>• Xuất `trajectories_*.jsonl`, `tracking_summary.json` và `raw_tracking_evaluation.log`. | **~1 - 2 phút** (15s / model) |
| **Cell 4** | **TR-08**: Lập Bảng Pareto 24 Cột & Vẽ Đồ Thị | Phụ thuộc vào việc đọc file rải rác. | • Kế thừa `CACHED_METRICS` và kết quả ByteTrack từ Cell 3.<br>• Điền đủ 24 cột chuẩn mực.<br>• Vẽ `pareto_tradeoff.png` phân tách 2 cơ chế NMS-free vs NMS.<br>• Xuất `pareto_screening_report.csv`. | **~2 giây** |
| **Cell 5** | **TR-09**: Xác thực Đa Thế Hệ 100 Epochs | Có nhánh fallback gọi `model.val()` nếu đọc CSV không khớp. | • Khóa nhánh đọc 100% từ `results.csv` có sẵn trong `CACHED_METRICS`.<br>• Tuyệt đối không fallback sang `model.val()`.<br>• Xuất `confirmation_multi_generation_report.csv` và `.md`. | **~1 giây** |
| **Cell 6** | **TR-10**: Ablation Study ByteTrack & Failure Gallery | Chưa truyền `device="cuda:0"` vào bộ theo dõi. | • Khóa `device="cuda:0"`.<br>• Chạy ByteTrack với `track_low_thresh` = [0.1, 0.2, 0.3] trên KITTI.<br>• Xuất `ablation_study.csv` và phân loại ảnh Failure Gallery theo 3 kịch bản thực tế. | **~2 - 3 phút** |
| **Cell 7** | **TR-11**: Replay Full Pipeline & Render Video MP4 | Cần đảm bảo render video 834 frames mượt mà trên GPU. | • Duyệt 100% 834 frames của 3 video KITTI.<br>• Truyền `device="cuda:0"` vào `LiveTimingByteTrackAdapter`.<br>• Ghi trực tiếp video MP4 `detection_tracking_pipeline_demo.mp4` bằng `cv2.VideoWriter`.<br>• Xuất hợp đồng bất biến `pipeline_replay_frames.jsonl` và đo Peak VRAM GPU thực tế. | **~3 - 5 phút** |
| **Cell 8** | **TR-12**: Đóng gói Artifacts & Niêm phong SHA-256 | Cần đảm bảo `run_manifest.json` tuân thủ đủ 16 trường siêu dữ liệu chuẩn v1.0.0. | • Thu thập toàn bộ biểu đồ, file quỹ đạo, báo cáo CSV/MD.<br>• Khởi tạo và ghi đĩa `run_manifest.json` chuẩn v1.0.0.<br>• Đóng gói `artifacts_triet_independent_pipeline.zip` và sinh `SHA256SUMS.txt`. | **~1 phút** |
