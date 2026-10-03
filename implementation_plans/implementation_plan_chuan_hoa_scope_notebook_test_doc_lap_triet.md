# KẾ HOẠCH ĐIỀU CHỈNH CHUẨN HÓA TOÀN DIỆN MÃ NGUỒN NOTEBOOK TEST ĐỘC LẬP & REPLAY PIPELINE (TRIẾT)

## 1. Mục tiêu và Bối cảnh
- **Mục tiêu**: Khắc phục triệt để các sai phạm kỹ thuật, hiện tượng tự ý cắt xén giảm scope dữ liệu (khung hình video tracking), sai lệch bản chất nghiên cứu (Ablation Study) và bỏ sót deliverables bàn giao trong tệp thiết kế [THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md](file:///e:/KLTN-ADAS/reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md).
- **Ràng buộc**:
  - Tuân thủ 100% Definition of Done (DoD) trong [Tiến độ.txt](file:///e:/KLTN-ADAS/reference/Tiến%20độ.txt) (Nhiệm vụ `TR-07`, `TR-08`, `TR-09`, `TR-10`, `TR-11`, `TR-12`).
  - Phù hợp với đề cương bảo vệ trong [NOI_DUNG_SLIDE_REVIEW_1_CAPSTONE_PROJECT.md](file:///e:/KLTN-ADAS/reference/NOI_DUNG_SLIDE_REVIEW_1_CAPSTONE_PROJECT.md).
  - Giữ vững cơ chế 2 chế độ: `DRY_RUN = True` (test nhanh thông suốt toàn bộ 8 cell trong 30 giây bằng Mock Data) và `DRY_RUN = False` (chạy thực nghiệm đầy đủ 100% scope trên tập dữ liệu chuẩn).

---

## 2. Chi tiết Kế hoạch Điều chỉnh Từng Cell

### Bước 1: Điều chỉnh Cell 3 (Nhiệm vụ TR-07 - Tracking Benchmark)
- **Vấn đề hiện tại**: Dòng 460 đặt `max_frames = 100` khi `not DRY_RUN`, vứt bỏ 64% dữ liệu video (chỉ chạy 300/834 frames); thiếu file log đánh giá chi tiết theo DoD (`raw evaluator output`).
- **Giải pháp điều chỉnh**:
  1. Loại bỏ `max_frames = 100`. Khi `DRY_RUN = False`, nạp **toàn bộ danh sách ảnh** của từng chuỗi video (`img_list = sorted(glob.glob(...))`), bảo đảm chạy trọn vẹn 834 khung hình cho 3 chuỗi (`0000`: 154 frames, `0001`: 447 frames, `0002`: 233 frames).
  2. Bổ sung xuất file `raw_tracking_evaluation.log` ghi nhận nhật ký bám vết chi tiết theo từng frame/sequence (số track mới xuất hiện, số track mất dấu, ID switch events, thống kê confidence).
  3. Chuẩn hóa tên thư mục kết quả thành `benchmark_yolov10n`, `benchmark_yolov10s`, `benchmark_yolov10m` (đồng bộ với quy ước trong `Tiến độ.txt` và `CAY_THU_MUC_ARTIFACTS_KET_QUA_TR04_TR09.md`).

### Bước 2: Điều chỉnh Cell 4 (Nhiệm vụ TR-08 - Lập Bảng Pareto Screening)
- **Vấn đề hiện tại**: Chỉ số `HOTA (%)`, `MOTA (%)`, `IDF1 (%)`, `ID Switches` bị tính toán trên tập 300 frames cắt xén.
- **Giải pháp điều chỉnh**:
  1. Cập nhật hàm tổng hợp đọc dữ liệu quỹ đạo và chỉ số tracking từ Cell 3 đã chạy đủ 834 frames.
  2. Giữ nguyên định dạng 24 cột chuẩn hóa trong `pareto_screening_report.csv` và sinh biểu đồ trực quan hóa Pareto đánh đổi `pareto_tradeoff.png`.

### Bước 3: Chuẩn hóa Cell 5 (Nhiệm vụ TR-09 - Xác thực Multi-Seed & Compute-Limited Memo)
- **Vấn đề hiện tại**: Seed 43 bị để trống với ghi chú ngắn, cần đảm bảo tính pháp lý học thuật khi giải trình hội đồng.
- **Giải pháp điều chỉnh**:
  1. Tiếp tục duy trì việc nạp kết quả tối ưu từ `results.csv` cho Seed 17 và Seed 29 (hoàn tất 100 epochs, tiết kiệm ~40 phút val vô ích).
  2. Bổ sung phần xuất biên bản kỹ thuật chính thức `compute_limited_memo_tr09.md` trong thư mục `runs/detect/`, trích dẫn chi tiết quy định quota tài nguyên GPU Kaggle (30h/tuần), bảo lưu phương pháp luận huấn luyện cho Seed 43 mà không làm gián đoạn tiến độ chung.

### Bước 4: Tái cấu trúc toàn diện Cell 6 (Nhiệm vụ TR-10 - Ablation Study & Failure Gallery)
- **Vấn đề hiện tại**: Đang chạy nhầm sang kiểm thử confidence threshold của Detector trên BDD100K; hoàn toàn bỏ qua ByteTrack Ablation (`track_low_thresh`); nhặt 4 ảnh ngẫu nhiên không đúng phân loại lỗi.
- **Giải pháp điều chỉnh**:
  1. **Tái cấu trúc thí nghiệm Ablation chuẩn TR-10**:
     - Cố định mô hình chọn lọc `YOLOv10s` và bộ phát hiện.
     - Thay đổi ngưỡng ghép nối cấp 2 của ByteTrack (`track_low_thresh`: **0.1 vs 0.2 vs 0.3**) trên chuỗi video KITTI Tracking.
     - Đo lường và so sánh:
       - `Total Tracks`
       - `ID Switches`
       - `MOTA (%)`, `IDF1 (%)`, `HOTA (%)`
       - `Tracking Latency (ms)` và `Tracking FPS`
     - Xuất bảng [ablation_study.csv](file:///e:/KLTN-ADAS/reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md) phản ánh sự đánh đổi thực sự giữa tỷ lệ mất dấu (ID Switches) và cảnh báo giả (False Positive Tracks).
  2. **Triệt tiêu thư mục rác**: Xóa bỏ các lệnh gọi sinh ra các thư mục `runs/detect/val*`.
  3. **Nâng cấp Failure Gallery theo 3 kịch bản thực tế**:
     - Phân loại và trích xuất đúng 3 nhóm ca lỗi điển hình:
       - `failure_scenario_01_occlusion.jpg`: Xe bị che khuất một phần bởi xe khác.
       - `failure_scenario_02_night_glare.jpg`: Khung cảnh ban đêm chói đèn pha hoặc ánh sáng yếu.
       - `failure_scenario_03_small_distant_objects.jpg`: Phương tiện kích thước nhỏ ở khoảng cách xa gần đường chân trời.
     - Xuất kèm tệp phân tích [failure_analysis_report.md](file:///e:/KLTN-ADAS/reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md) giải thích nguyên nhân vật lý/thị giác và hướng giải quyết của hệ thống.

### Bước 5: Điều chỉnh Cell 7 (Nhiệm vụ TR-11 - Independent Pipeline Replay)
- **Vấn đề hiện tại**: Dòng 959 chỉ chọn 1 chuỗi video và cắt cứng `[:150]` frames; thiếu đo đạc `peak_vram_mb` trong `pipeline_replay_summary.json`.
- **Giải pháp điều chỉnh theo chỉ đạo của Người dùng**:
  1. Replay trên **toàn bộ 100% khung hình của TẤT CẢ 3 CHUỖI VIDEO KITTI** (`0000`: 154 frames, `0001`: 447 frames, `0002`: 233 frames ➔ Tổng cộng **834 frames**).
     - Khi `DRY_RUN = True`: Chạy 5 frames trên chuỗi dummy để kiểm chứng cú pháp trong 30 giây.
     - Khi `DRY_RUN = False`: Duyệt tuần tự qua cả 3 chuỗi video, render toàn bộ 834 frames vào video demo `triet_independent_pipeline_demo.mp4` với visual banner hiển thị rõ tên Sequence và Frame index.
     - Xuất đầy đủ 834 bản ghi hợp đồng bất biến vào `pipeline_replay_frames.jsonl` và `pipeline_replay_frames.csv`.
  2. Tích hợp module giám sát VRAM qua `torch.cuda.reset_peak_memory_stats()` và `torch.cuda.max_memory_allocated() / (1024 * 1024)`, ghi nhận giá trị số thực chính xác (MB) vào `pipeline_replay_summary.json` và `run_manifest.json`.

### Bước 6: Điều chỉnh Cell 8 (Nhiệm vụ TR-12 - Đóng gói Deliverables Bàn giao)
- **Vấn đề hiện tại**: Danh sách đóng gói bỏ sót toàn bộ các file quỹ đạo `trajectories_*.jsonl` và `tracking_summary.json` của TR-07 trong `artifacts_triet_independent_pipeline.zip`.
- **Giải pháp điều chỉnh**:
  1. Cập nhật danh sách tệp deliverables để đưa vào zip:
     - Toàn bộ thư mục `benchmark_yolov10n`, `benchmark_yolov10s`, `benchmark_yolov10m` (chứa các file `trajectories_*.jsonl`, `tracking_summary.json`, `raw_tracking_evaluation.log`, đồ thị PR/F1/Confusion matrix).
     - Bổ sung `compute_limited_memo_tr09.md` và `failure_analysis_report.md`.
  2. Tính toán mã băm SHA-256 cho từng tệp và ghi đầy đủ vào [SHA256SUMS.txt](file:///e:/KLTN-ADAS/reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md), đảm bảo tính toàn vẹn và khả năng tái lập 100% khi bàn giao cho các thành viên Quân và Khang.

---

## 3. Kế hoạch Kiểm tra & Xác minh (Verification Plan)
1. **Kiểm tra Cú pháp & Toàn vẹn Mã nguồn**: Chạy script kiểm tra AST / cú pháp Python trên tệp thiết kế markdown.
2. **Kiểm tra Logic DRY_RUN**: Đảm bảo toàn bộ 8 Cells khi bật `DRY_RUN = True` vẫn chạy thông suốt trong 30 giây với dữ liệu giả lập.
3. **Kiểm tra Danh mục Bàn giao (File Inventory)**: Đối chiếu danh mục đầu ra của Cell 8 với danh sách deliverables trong [Tiến độ.txt](file:///e:/KLTN-ADAS/reference/Tiến%20độ.txt) để bảo đảm không còn bất kỳ sự thiếu sót nào.
