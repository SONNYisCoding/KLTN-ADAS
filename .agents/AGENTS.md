# WORKSPACE AGENT RULES (KLTN-ADAS)

## 1. PERSISTENCE OF INDIVIDUAL PLANS & WALKTHROUGHS
- Mỗi nhiệm vụ phải lưu một file `implementation_plan_<ten_nhiem_vu>.md` riêng trong `e:\KLTN-ADAS\implementation_plans\`.
- Mỗi nhiệm vụ phải lưu một file `walkthrough_<ten_nhiem_vu>.md` riêng tương ứng trong `e:\KLTN-ADAS\implementation_plans\`.
- Không ghi đè chung một file duy nhất để duy trì lịch sử từng công việc.

## 2. STRICT BASELINE FOCUS
- Tuyệt đối tuân thủ hướng phát triển Baseline gốc trong `Phân chia/` (`Triết`, `Quân`, `Khang`).
- Không thêm các thư viện hay mô hình cải tiến Multitask SOTA trừ khi có chỉ đạo trực tiếp từ người dùng.

## 3. STRICT FACTUAL VERIFICATION & NO GUESSING
- Tuyệt đối KHÔNG trả lời phỏng đoán, suy diễn chủ quan, hoặc phóng đại sai sự thật.
- Khi người dùng yêu cầu rà soát/kiểm tra thư mục hoặc tệp tin, Agent BẮT BỘC phải trực tiếp kiểm tra tỉ mỉ thực tế, đọc kỹ nội dung để hiểu chính xác bản chất trước khi đưa ra nhận định.
- Mọi câu trả lời và giải pháp đưa ra phải dựa trên bằng chứng kỹ thuật thực tế 100%, không suy đoán cảm tính.

## 4. STRICT SCOPE & DELIVERABLES INTEGRITY (BẢO TOÀN SCOPE DỮ LIỆU & TIÊU CHUẨN BÀN GIAO)
Agent BẮT BỘC phải tuân thủ 100% các ràng buộc phạm vi dữ liệu và tiêu chuẩn nghiệm thu (Definition of Done - DoD) trong `Tiến độ.txt`, Đề cương và Slide bảo vệ:

### 4.1. Cấm Tự Ý Cắt Giảm Scope Dữ Liệu (Zero Ad-hoc Heuristic Slicing)
- Tuyệt đối CẤM chèn các lệnh cắt xén danh sách khung hình heuristic như `[:100]`, `[:150]`, `[:50]`.
- Mọi chuỗi video kiểm thử (Tracking / Replay) BẮT BỘC phải chạy trên **100% khung hình thực tế** của toàn bộ các chuỗi video được giao:
  + Dữ liệu KITTI Tracking: Duyệt trọn vẹn cả 3 sequence (Tổng 834 frames: `0000` = 154f, `0001` = 447f, `0002` = 233f).
  + Dữ liệu CULane (Quân): Đánh giá đầy đủ trên toàn bộ split được phân công (đủ 9 kịch bản: normal, crowded, night, no line, shadow, arrow, dazzle light, curve, crossroad).
  + Dữ liệu KITTI Depth / CARLA / CCD (Khang): Duyệt toàn vẹn chuỗi thời gian, không ngắt quãng cự ly.
- **Cơ chế DRY_RUN**:
  + Khi `DRY_RUN = True`: Chỉ dùng dữ liệu giả lập (Mock data) ngắn (3-5 frames) nhằm mục đích kiểm tra thông suốt cú pháp toàn bộ pipeline trong 30 giây mà không cần dataset.
  + Khi `DRY_RUN = False`: Tự động nạp và duyệt **100% dữ liệu thực tế**, bảo đảm tính toàn vẹn temporal của bám vết và hồi quy động học.

### 4.2. Tuân Thủ Đề Cương Nghiên Cứu & Cam Kết Học Thuật (Slide Review 1)
- **Nhánh Triết (Detection & Tracking - `TR-07..TR-12`)**:
  + `TR-07`: Chạy ByteTrack trên cả 3 chuỗi KITTI (834 frames). Xuất file quỹ đạo `trajectories_*.jsonl`, `tracking_summary.json` và tệp nhật ký đánh giá chi tiết `raw_tracking_evaluation.log`.
  + `TR-08`: Bảng Pareto 24 cột đầy đủ (HOTA, MOTA, IDF1, ID Switches, FPS, Latency, Peak VRAM, Best Epoch, Val Box Loss) + biểu đồ `pareto_tradeoff.png`.
  + `TR-09`: Xác thực Top-2 models x Multi-seed (17, 29, 43). Nếu thiếu quota GPU Kaggle (30h/w), bắt buộc xuất văn bản giải trình kỹ thuật `compute_limited_memo_tr09.md`.
  + `TR-10`: **Ablation Study bắt buộc là bài toán ByteTrack** (`track_low_thresh`: 0.1 vs 0.2 vs 0.3) đo sự đánh đổi giữa `ID Switches` và `False Positive Tracks`. Phân loại Failure Gallery theo **3 nhóm kịch bản thực tế**: Che khuất (Occlusion), Ban đêm chói đèn (Night glare), Vật thể nhỏ ở xa (Small distant objects) kèm `failure_analysis_report.md`. CẤM đánh tráo sang detector confidence threshold.
  + `TR-11`: Full pipeline replay trên **toàn bộ 3 video KITTI (834 frames)**, render MP4 có visual banner chi tiết, xuất trọn bộ hợp đồng bất biến v1.0, đo đạc và cập nhật Peak VRAM thực tế trên GPU (không để `null`).
  + `TR-12`: Gói nén bàn giao `artifacts_triet_independent_pipeline.zip` BẮT BỘC chứa đầy đủ các file quỹ đạo TR-07 (`trajectories_*.jsonl`), tracking summaries, raw logs, ablation csv, failure gallery, training plots và file mã băm niêm phong `SHA256SUMS.txt`.
- **Nhánh Quân (Lane Detection & LDW - `QU-07..QU-14`)**:
  + `QU-07`, `QU-08`: Screening RESA và CLRNet theo official config, khóa 1 seed. Đo Overall F1 + 9 scenario F1, latency, VRAM.
  + `QU-09`: Lập Pareto table F1-robustness-latency-VRAM, chọn top-2 candidates, phân tích ảnh hưởng đến ego-path downstream.
  + `QU-10`: Xác thực top-2 candidates bằng 3 seeds; báo cáo Mean/Std và raw official evaluator output; tuyệt đối không tune trên official test split.
  + `QU-11`: Ablation study bóc tách thành phần (Baseline vs Proposed) trên cùng split/evaluator scope.
  + `QU-12`: Chạy lane candidate với frozen YOLOv10s/ByteTrack/depth/TTC trên Integration val; xuất warning artifacts hợp lệ, đo runtime/VRAM.
  + `QU-14`: Đóng gói bàn giao toàn diện, failure gallery 9 scenarios, clean rerun và đồng bộ group freeze.
- **Nhánh Khang (Metric Depth & TTC Engine - `KH-07..KH-13`)**:
  + `KH-07`: Khóa timebase giao thức TTC (official timestamp hoặc nominal `dt_s`), trích xuất distance trajectories theo `track_id`. Xử lý dropped frames, ID switches, non-closing objects (`TTC = null` kèm reason code chuẩn hóa).
  + `KH-08`: Ma trận thực nghiệm 3 depth models x 4 TTC methods (Finite Difference, Linear Regression, Theil-Sen, Kalman CV) trên locked timebase ➔ 12 combinations với đầy đủ MAE/RMSE và runtime.
  + `KH-09`: Khóa định nghĩa dangerous-event theo tiêu chuẩn ISO 15623 / TTC threshold có nguồn trích dẫn; bootstrap CI và sensitivity analysis trên val; không tune ngưỡng trên test.
  + `KH-10`: Bóc tách Oracle distance/TTC upper-bound vs Predicted mode; TUYỆT ĐỐI không dùng Ground Truth trong predicted mode.
  + `KH-11`: Stress-test chất lượng rủi ro trên CCD dataset và CARLA oracle/predicted protocol; CCD không được claim metric-depth GT.
  + `KH-12`: Full pipeline replay với frozen UFLD/YOLOv10s/ByteTrack trên Integration val; xuất đầy đủ depth/TTC traces, JSONL/CSV/video, đo runtime/VRAM.
  + `KH-13`: Báo cáo error propagation, 95% CI, failure cases, reproducibility package bàn giao hoàn chỉnh.

### 4.3. Toàn Vẹn Handoff Downstream Giữa Các Thành Viên
- Mọi gói nén bàn giao (`artifacts_*.zip`) phải đảm bảo tính tự túc (self-contained): Thành viên nhận gói (downstream member) có thể giải nén và sử dụng ngay lập tức các tệp kết quả (quỹ đạo jsonl, ma trận depth, tọa độ lane) để chạy Replay mà không cần phải chạy lại các bước tiền xử lý hay training.
- Luôn niêm phong tính toàn vẹn bằng bảng băm `SHA256SUMS.txt`.

### 4.4. Quy Định Bắt Buộc Về Tệp Chứng Thực Tái Lập `run_manifest.json` (Zero Missing Manifest Rule)
- **Bắt buộc hiện diện**: Tệp `run_manifest.json` là deliverable bắt buộc phải được sinh ra và đóng gói trong mọi gói bàn giao (`TR-12`, `KH-13`, `QU-14`).
- **Tuân thủ Hợp đồng Dữ liệu Chuẩn**: Bắt buộc tuân thủ 100% schema `RunManifest` và `ExperimentContext` trong `src/adas_baselines/contracts.py` (Contract v1.0.0):
  1. `run_id`: Định danh duy nhất phiên chạy (`<track>-<model>-<dataset>-<timestamp>`).
  2. `created_at`: Thời gian chuẩn ISO 8601 UTC (`%Y-%m-%dT%H:%M:%SZ`).
  3. `adapter`: Tên adapter thực thi (`ultralytics-bytetrack`, `depth-anything-v2-theilsen-ttc`, `master-integrated-pipeline`).
  4. `source`: Nguồn dữ liệu kiểm thử.
  5. `contract_version`: Bắt buộc là `"1.0.0"`.
  6. `experiment`: Đủ 16 trường siêu dữ liệu tái lập (`model_name`, `model_variant`, `paper_reference`, `git_revision`, `seed`, `config_sha256`, `dataset`, `split`, `hardware`, `environment`, `dependency_snapshot`, `image_width`, `image_height`, `preprocessing`, `started_at`, `finished_at`).
  7. `artifacts` & `file_hashes`: Tự động tính toán và nhúng trực tiếp bảng băm SHA-256 của từng file deliverable thành phần trước khi nén zip.
  8. `metadata`: Chứa các chỉ số đo đạc thực tế (`peak_vram_mb`, `mean_fps`, `total_frames`, `dod_status`).
- **Cấm Liệt Kê Ảo**: Tuyệt đối CẤM đưa `run_manifest.json` vào danh sách `deliverables` đóng gói mà không có đoạn code thực sự khởi tạo và `json.dump(...)` ra đĩa trước đó (gây lỗi cảnh báo `⚠️ Thiếu file`).
- **Niêm Phong Toàn Diện**: `run_manifest.json` bắt buộc phải được nén vào `artifacts_*.zip` và được niêm phong trong `SHA256SUMS.txt`.

