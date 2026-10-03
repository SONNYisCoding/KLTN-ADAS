# KẾ HOẠCH THỰC HIỆN: THIẾT KẾ MASTER NOTEBOOK THỰC NGHIỆM ĐỘC LẬP & REPLAY TÍCH HỢP CHO QUÂN (LANE DETECTION & INTEGRATION LEAD)

## 1. Mục Đích & Bối Cảnh
- **Mục tiêu**: Thiết kế tài liệu hướng dẫn kỹ thuật và khung mã nguồn thực thi 100% Python (`THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md`) cho nhánh của **Quân (Track 2: Lane Detection & Master Pipeline Integration Architecture)** bao gồm các nhiệm vụ `QU-07` đến `QU-14`.
- **Ràng buộc AGENTS.md Mục 4.1 & 4.2**:
  1. **Tuyệt đối cấm cắt xén heuristic**: Loại bỏ hoàn toàn `[:50]` ảnh hay dummy 30 frames khi `DRY_RUN = False`.
  2. **Cơ chế 2 chế độ**:
     - `DRY_RUN = True`: Chạy mock data tổng hợp ngắn (3-5 frames) để kiểm tra thông suốt toàn bộ 8 cell trong 30 giây mà không cần dataset.
     - `DRY_RUN = False`: Tự động nạp và duyệt **100% dữ liệu thực tế** (toàn bộ split CULane được phân công gồm 9 kịch bản + Replay toàn bộ **834 frames** của 3 chuỗi KITTI).
  3. **Screening & Pareto Table**: Đo đạc đầy đủ Overall F1 + 9 scenario F1 (Normal, Crowded, Night, No line, Shadow, Arrow, Dazzle light, Curve, Crossroad), Latency, Peak VRAM thực tế trên GPU. Chọn Top-2 candidates.
  4. **Multi-seed Confirmation (`QU-10`)**: 3 seeds (17, 29, 43), báo cáo Mean ± Std.
  5. **Ablation Study (`QU-11`)**: So sánh Baseline vs Proposed (B-Spline curve smoothing và LDW ISO 17361 lateral offset $|y_{offset}| > 0.45\text{m}$).
  6. **Replay tích hợp đa nhiệm (`QU-12`)**: Chạy Master Pipeline với frozen YOLOv10s + ByteTrack (từ Triết `TR-12`) + Depth/TTC (từ Khang `KH-13`) trên toàn bộ 3 chuỗi KITTI (834 frames), render video HUD, đo đạc End-to-End Latency và Peak VRAM.
  7. **Handoff Packaging (`QU-14`)**: Đóng gói tự túc `artifacts_quan_master_pipeline.zip` có kèm file mã băm `SHA256SUMS.txt`.

---

## 2. Thiết Kế Cấu Trúc 8 Cell Python Executable

- **Cell 1: Cấu hình Môi Trường & Cơ Chế DRY_RUN Thống Nhất**
  - Cờ `DRY_RUN = False` (mặc định cho bài toán thật) hoặc `True` (smoke test).
  - Pinned seeds, Torch GPU device selection, tự động thiết lập thư mục `runs/quan_lane_integration/`.
- **Cell 2: Tự Động Nạp CULane Data Split & Handoff Downstream (Triết + Khang)**
  - Quét tập dữ liệu CULane theo 9 kịch bản.
  - Nạp artifact bàn giao từ Triết (`trajectories_yolov10s.jsonl`) và Khang (`ttc_trajectories.jsonl`) cho Replay KITTI.
- **Cell 3: Screening 5 Lane Baselines & Đánh Giá 9 Kịch Bản CULane (`QU-07, QU-08`)**
  - Canny-ROI-Hough, UFLD-R18, LaneATT, RESA, CLRNet.
  - Tính toán Line IoU (độ rộng 30px, IoU threshold 0.5), xuất bảng F1 cho 9 scenarios.
- **Cell 4: Lập Bảng Pareto Frontier & Đánh Giá Ego-Path Impact (`QU-09`)**
  - Bảng Pareto: F1, Robustness across 9 scenarios, Latency (ms), Peak VRAM (MB).
  - Lựa chọn Top-2 candidates (ví dụ: UFLD-R18 cho Fast, CLRNet cho Accurate).
- **Cell 5: Xác Thực Multi-seed Top-2 & Ablation Study (`QU-10, QU-11`)**
  - Đánh giá Top-2 trên 3 seeds (17, 29, 43), tính $\mu \pm \sigma$.
  - Ablation Study: Đánh giá tác động của B-Spline curve smoothing và thuật toán phát hiện lệch làn LDW ISO 17361 ($|y_{offset}| > 0.45\text{m}$).
- **Cell 6: Tích Hợp Master IntegratedPipeline (Lane + Detection + Depth/TTC)**
  - Ghép Lane candidate với frozen YOLOv10s + ByteTrack + Depth/TTC.
  - Thực thi End-to-End, đo thời gian từng module và đo Peak VRAM GPU.
- **Cell 7: Replay Master Pipeline Toàn Bộ 3 Video KITTI (834 Frames) & Render HUD (`QU-12`)**
  - Chạy đủ 834 frames (0000: 154f, 0001: 447f, 0002: 233f).
  - Vẽ HUD đa nhiệm: Vạch làn xanh/đỏ (LDW warning), Bounding box + ID tracking, TTC HUD + khoảng cách metric depth. Render video MP4 hoàn chỉnh.
- **Cell 8: Đóng Gói Bàn Giao Handoff & Niêm Phong Bằng Mã Băm SHA-256 (`QU-14`)**
  - Đóng gói toàn bộ artifacts vào `artifacts_quan_master_pipeline.zip` gồm `frames.jsonl` (FrameRecord v1.0), `lane_pareto_table.csv`, `multi_seed_evaluation.csv`, `ablation_bspline_ldw.csv`, video render và `SHA256SUMS.txt`.

---

## 3. Tiêu Chí Nghiệm Thu (Definition of Done)
1. Tạo tệp [THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md](file:///e:/KLTN-ADAS/reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md).
2. Kiểm tra cú pháp AST 100% thành công trên toàn bộ 8 cell code Python.
3. Tạo file walkthrough tương ứng [walkthrough_thiet_ke_master_notebook_quan_lane_integration.md](file:///e:/KLTN-ADAS/implementation_plans/walkthrough_thiet_ke_master_notebook_quan_lane_integration.md).
