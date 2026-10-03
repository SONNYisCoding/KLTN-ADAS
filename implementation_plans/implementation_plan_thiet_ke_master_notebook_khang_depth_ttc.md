# KẾ HOẠCH THIẾT KẾ MASTER NOTEBOOK TEST ĐỘC LẬP & REPLAY PIPELINE CHO KHANG (METRIC DEPTH & TTC ENGINE)

## 1. Mục tiêu và Căn cứ Kỹ thuật
- **Mục tiêu**: Xây dựng tệp thiết kế Master Notebook 8 Cells hoàn chỉnh, chuẩn hóa 100% cho nhánh của Khang (**Monocular Metric Depth & Time-to-Collision Engine**) tại [THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_KHANG.md](file:///e:/KLTN-ADAS/reference_khang/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_KHANG.md).
- **Căn cứ bắt buộc**:
  - Tuân thủ Quy tắc Agent tối cao trong [AGENTS.md](file:///e:/KLTN-ADAS/.agents/AGENTS.md) (Mục 4.1, 4.2, 4.3 về nhánh Khang `KH-07` đến `KH-13`).
  - Tiêu chuẩn Definition of Done (DoD) trong [Tiến độ.txt](file:///e:/KLTN-ADAS/reference/Tiến%20độ.txt).
  - Tích hợp 2 chế độ:
    + `DRY_RUN = True`: Chạy thông suốt toàn bộ 8 cells trong 30 giây bằng Mock Data để kiểm chứng cú pháp trước khi commit.
    + `DRY_RUN = False`: Tự động nạp và đánh giá **100% dữ liệu thực tế** (1.000 cặp ảnh KITTI Depth, toàn bộ 834 frames chuỗi video KITTI Tracking, ma trận 12 thực nghiệm).
  - Kế thừa trực tiếp gói bàn giao từ Triết: Nạp tệp quỹ đạo `trajectories_yolov10s.jsonl` và weights `best_yolov10s.pt`.

---

## 2. Chi tiết Thiết kế 8 Cells của Notebook Khang

### Cell 1: Thiết lập Môi trường, Bung Mã Nguồn & Cơ chế DRY_RUN
- Cài đặt thư viện: `timm`, `opencv-python`, `matplotlib`.
- Vá lỗi PyTorch 2.6+ `weights_only=False`.
- Thiết lập thư mục `WORKSPACE = /kaggle/working/KLTN_Depth`, cấu hình `sys.path`.
- Định nghĩa cờ `DRY_RUN = True` / `False`.
- Tự động bung toàn bộ mã nguồn từ `FULL_SOURCE_BUNDLE_KHANG.md` và cài đặt package editable `adas_baselines`.
- Thiết lập tiện ích ghi log tập trung `CellLogger` (lưu từ `cell1_*.log` đến `cell8_*.log`).

### Cell 2: Tải Mã Nguồn Depth-Anything-V2 & Nạp Checkpoint Metric Small
- Clone repository chính thức `Depth-Anything-V2` (hoặc nạp offline nếu có).
- Nạp checkpoint chính thức `depth_anything_v2_metric_vkitti_vits.pth` (~98.6 MB, `max_depth = 80.0m`).
- Khởi tạo kiến trúc `DepthAnythingV2` (ViT-Small) đưa lên GPU, kiểm tra VRAM và thiết lập chế độ inference tối ưu.

### Cell 3: Tự động Quét và Khám phá Dữ liệu Đầy đủ (Zero Slicing)
- Quét tập dữ liệu `KITTI Depth val` (ghép cặp 100% các file RGB và Depth GT 16-bit PNG).
- Quét 3 chuỗi video `KITTI Tracking` (`0000`: 154f, `0001`: 447f, `0002`: 233f ➔ Tổng 834 frames).
- Nạp tệp quỹ đạo bám vết `trajectories_yolov10s.jsonl` do Triết bàn giao.
- Khi `DRY_RUN = True`: Tự động tạo thư mục dummy với 5 ảnh Depth và 5 detection records để chạy test nhanh.

### Cell 4 (Nhiệm vụ KH-04, KH-06): Benchmark Standalone Metric Depth (Toàn bộ 1.000 pairs)
- **Không cắt xén**: Khi `DRY_RUN = False`, duyệt qua **100% các mẫu ảnh thực tế** của tập KITTI Depth val.
- Đo thời gian suy luận GPU (`mean_fps`, `p95_latency_ms`, `peak_vram_mb`).
- Tính toán Vectorized bộ độ đo tiêu chuẩn KITTI Depth:
  + Sai số tương đối tuyệt đối: $AbsRel = \frac{1}{|V|} \sum \frac{|d - d^*|}{d^*}$
  + Sai số toàn phương: $SqRel$, $RMSE$, $RMSE_{log}$
  + Tỷ lệ ngưỡng chính xác: $\delta_1 (\delta < 1.25)$, $\delta_2 (\delta < 1.25^2)$, $\delta_3 (\delta < 1.25^3)$
- Xuất tệp `depth_standalone_benchmark.csv` và `depth_standalone_summary.json`.

### Cell 5 (Nhiệm vụ KH-07, KH-08): Trích xuất Object Distance & Ma trận 12 Thực nghiệm TTC
- **Khắc phục lỗi hardcode**: Nạp trực tiếp bounding boxes từ `trajectories_yolov10s.jsonl` của Triết.
- Cắt ROI vật thể trên Depth map, tính khoảng cách metric $Z(t) = \text{median}(\text{ROI Depth})$.
- Xử lý các tình huống biên: dropped frames, ID switches, xe đi xa dần hoặc đứng yên (`TTC = null` kèm reason code chuẩn hóa: `non_closing_velocity`, `insufficient_frames`, `out_of_path`).
- **Thực thi Ma trận 12 Combinations (KH-08)**:
  + Đối chiếu 4 thuật toán TTC:
    1. *Finite Difference* ($TTC = -Z / \Delta Z$)
    2. *Linear Regression* (Hồi quy tuyến tính cự ly theo thời gian)
    3. *Theil-Sen Robust Estimator* (Thuật toán đề xuất - trung vị các hệ số góc dốc, kháng Outlier 100%)
    4. *Kalman Constant Velocity Filter* (Bộ lọc Kalman 1D làm mịn cự ly và vận tốc)
  + Đo lường: Sai số ước lượng vận tốc $\Delta v$ (MAE, RMSE), độ trễ suy luận, và khả năng kháng điểm nhiễu ngoại lai.
- Xuất bảng kết quả `ttc_12_matrix_benchmark.csv` và vẽ biểu đồ `ttc_matrix_tradeoff.png`.

### Cell 6 (Nhiệm vụ KH-09, KH-10): Đánh giá Rủi ro ISO 15623 & Phân tích Độ nhạy (Sensitivity Analysis)
- Khóa giao thức phân loại rủi ro chuẩn hóa theo tiêu chuẩn an toàn ô tô quốc tế **ISO 15623**:
  + *Safe*: $TTC > 3.0s$ hoặc $Z > 30m$ hoặc xe không tiếp cận.
  + *Warning (Cảnh báo người lái)*: $1.5s < TTC \le 3.0s$ và nằm trong làn di chuyển (`in_ego_path = True`).
  + *Critical (Phanh khẩn cấp tự động - AEB)*: $TTC \le 1.5s$.
- Bóc tách phân tích **Oracle Mode** (dùng khoảng cách lý tưởng) vs **Predicted Mode** (dùng Depth Anything V2 + Theil-Sen), tuyệt đối không dùng Ground Truth trong predicted mode.
- Phân tích độ nhạy thời gian báo trước (Warning Lead Time distribution) và bảng Bootstrap sai số.
- Xuất tệp `risk_assessment_protocol.csv`, `iso15623_sensitivity_analysis.csv`, `risk_timeline.png`.

### Cell 7 (Nhiệm vụ KH-12): Full Pipeline Replay trên Cả 3 Video KITTI (834 frames) & Render Demo Video
- Ghép nối Full Pipeline Replay chuẩn kiến trúc:
  + Frozen Lane Adapter (`UFLD-R18`)
  + Frozen Detection & Tracking Adapter (`YOLOv10s` + `ByteTrack`)
  + Active Metric Depth & TTC Engine (`DepthAnythingV2` + `Theil-Sen`)
- Replay qua trọn vẹn cả 3 video KITTI (`0000`, `0001`, `0002` - **834 frames**).
- Render Video Demo `khang_independent_pipeline_demo.mp4` với HUD:
  + Visual Overlay: Bounding box xe kèm khoảng cách mét ($Z$), nhãn TTC ($s$).
  + Mini Depth Map Picture-in-Picture (Góc trên).
  + Banner hiển thị: `KHANG ADAS DEPTH/TTC | Distance: ...m | TTC: ...s | Risk: SAFE/WARNING/CRITICAL | Peak VRAM: ...MB`.
- Đo đạc chính xác `peak_vram_mb` bằng `torch.cuda.max_memory_allocated()`.
- Xuất trọn bộ hợp đồng bất biến: `pipeline_replay_frames.jsonl` (chuẩn `FrameRecord v1.0`), `pipeline_replay_frames.csv`, `pipeline_replay_summary.json`.

### Cell 8 (Nhiệm vụ KH-13): Đóng gói Trọn bộ Handoff Deliverables & Niêm phong SHA-256
- Đóng gói toàn bộ artifacts vào tệp nén `artifacts_khang_independent_pipeline.zip`:
  + `depth_standalone_benchmark.csv` & `depth_standalone_summary.json`
  + `ttc_12_matrix_benchmark.csv` & `ttc_matrix_tradeoff.png`
  + `risk_assessment_protocol.csv` & `iso15623_sensitivity_analysis.csv`
  + `pipeline_replay_frames.jsonl` & `pipeline_replay_frames.csv` & `pipeline_replay_summary.json`
  + `khang_independent_pipeline_demo.mp4`
  + `run_manifest.json`
  + `SHA256SUMS.txt`
- Đảm bảo tính tự túc (self-contained) để Quân (Integration Lead) nhận gói có thể giải nén và sử dụng ngay lập tức cho `QU-12` mà không cần chạy lại Depth hay TTC.

---

## 3. Kế hoạch Kiểm tra & Xác minh (Verification Plan)
1. **Kiểm tra Cú pháp AST**: Kiểm tra toàn bộ 8 khối mã python bằng AST parser để đảm bảo 100% không có lỗi cú pháp.
2. **Kiểm tra Cơ chế DRY_RUN**: Xác minh toàn bộ 8 Cells chạy thông suốt với dữ liệu giả lập trong 30 giây.
3. **Đối chiếu DoD**: Kiểm tra từng Deliverable đối chiếu với `Tiến độ.txt` (`KH-07` đến `KH-13`).
