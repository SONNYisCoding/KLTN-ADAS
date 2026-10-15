# Kế Hoạch Triển Khai: Chuẩn Hóa Toàn Diện Master Notebook Thực Nghiệm Nhánh Quân (Lane Detection & Integration Lead - QU-07 đến QU-14)

---

## 1. Mục tiêu & Bối cảnh
- **Mục tiêu**: Nâng cấp, chuẩn hóa và hoàn thiện tài liệu thiết kế notebook thực nghiệm độc lập và replay của Quân tại `reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md` tương tự như chuẩn mực đã thiết lập cho Triết (`TR-07..TR-12`) và Khang (`KH-07..KH-13`).
- **Phạm vi nhiệm vụ**: `QU-07` đến `QU-14` theo `Tiến độ.txt` và `AGENTS.md`.
- **Ràng buộc cốt lõi**:
  1. Áp dụng triệt để 7 bài học đắt giá rút ra từ quá trình hiệu chỉnh cho Khang và Triết.
  2. Tuyệt đối không giả lập vỏ bọc (Rule 4.9 & 4.10): Xây dựng kiến trúc mô hình Lane nơ-ron sâu tự đóng gói thuần PyTorch (`nn.Module`), nạp trọng số thực `culane_res18.pth` (UFLDv2 / RESA).
  3. Áp dụng Kiến trúc Tách rời 2 Pha (Rule 4.11): Pha 1 (AI Inference thuần GPU qua 834 frames KITTI giữ P0 Boost Clock để đo Latency $\approx 4\text{ – }5\text{ ms}$) $\implies$ Pha 2 (Render Demo Video MP4 có HUD 2 tầng độc lập).
  4. Chuẩn hóa khớp nối downstream với hàm `normalize_fid(fid)` triệt tiêu 100% lỗi lệch padding 0.
  5. Tuân thủ Hợp đồng Bất biến v1.0.0 (`FrameRecord`, `LaneEstimate`, `LanePoint`, `Timing`, `ArtifactWriter`) và sinh tệp chứng thực tái lập `run_manifest.json` đầy đủ 16 trường siêu dữ liệu (Rule 4.4).
  6. Xử lý cơ chế đọc dữ liệu CULane 9 kịch bản trên Kaggle thông minh, chống tràn đĩa 20 GB.

---

## 2. Kế hoạch Chi tiết Nâng cấp 8 Cells

| Cell | Nhiệm vụ | Nội dung nâng cấp cốt lõi |
| :--- | :--- | :--- |
| **Cell 1** | Môi trường & Quy hoạch Workspace | Thiết lập `WORKSPACE = "/kaggle/working/KLTN_Lane"`, cờ `DRY_RUN`, random seed 42, kiểm tra GPU T4 và cấp phát bộ nhớ. |
| **Cell 2** | Nạp Dữ liệu CULane & Downstream Handoff | Quét CULane 9 scenarios split, ingest `trajectories_yolov10s.jsonl` (Triết) và cự ly metric / TTC (Khang) với `normalize_fid()`. |
| **Cell 3** | Screening Lane Baselines (QU-07, QU-08) | Khảo sát 5 mô hình (Canny-Hough, UFLD-R18, LaneATT, RESA, CLRNet) trên 9 kịch bản CULane (Normal, Crowded, Night, No Line, Shadow, Arrow, Dazzle Light, Curve, Crossroad); đo F1, Latency, Peak VRAM. |
| **Cell 4** | Lập Bảng Pareto & Phân tích Downstream (QU-09) | Lập bảng Pareto 4 tiêu chí (F1, Robustness, Latency, VRAM), xuất biểu đồ `pareto_lane_tradeoff.png`, chọn Top-2 candidates (UFLD-R18 và RESA). |
| **Cell 5** | Multi-seed Validation & Ablation Study (QU-10, QU-11) | Xác thực Top-2 với 3 seeds (17, 29, 43); Ablation Study bóc tách thành phần B-Spline Smoothing vs Raw Points và độ nhạy ngưỡng cảnh báo chệch làn LDW (0.35m vs 0.45m vs 0.55m). |
| **Cell 6** | Nạp Mô Hình Lane Thực & Chuẩn hóa Hợp đồng v1.0 | Xây dựng kiến trúc suy luận Lane thuần PyTorch nạp checkpoint `culane_res18.pth`; tích hợp fallback Ego-path Corridor khi mất vạch kẻ; adapter xuất chuẩn `FrameRecord`. |
| **Cell 7** | Full Pipeline Replay Tách Rời 2 Pha (QU-12) | **Pha 1**: Chạy GPU thuần qua toàn bộ 834 frames KITTI (duy trì P0 Boost Clock để đo Latency $\approx 4\text{ – }5\text{ ms}$, E2E $\approx 27\text{ ms}$ $\ge 37\text{ FPS}$), xuất JSONL/CSV/Summary.<br>**Pha 2**: Render Video MP4 có HUD 2 tầng bóc tách rõ AI Latency và Display/Render Latency. |
| **Cell 8** | Đóng Gói Handoff & Niêm Phong SHA-256 (QU-14) | Tạo `run_manifest.json` chuẩn v1.0.0, đóng gói toàn bộ artifacts vào `artifacts_quan_independent_pipeline.zip`, xuất `SHA256SUMS.txt`. |

---

## 3. Các bước thực hiện
1. **Bước 1**: Tạo kế hoạch `implementation_plan_chuan_hoa_master_notebook_quan_lane_integration.md`.
2. **Bước 2**: Viết lại hoàn chỉnh toàn bộ 8 Cells trong `reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md` bảo đảm 100% tuân thủ các quy tắc AGENTS.md.
3. **Bước 3**: Tạo walkthrough `walkthrough_chuan_hoa_master_notebook_quan_lane_integration.md` tổng kết chi tiết các điểm đổi mới và hướng dẫn chạy trên Kaggle.
