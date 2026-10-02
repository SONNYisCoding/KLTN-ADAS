# Implementation Plan - Thiết kế Master Notebook Test Độc Lập & Pipeline Replay (Nhánh Triết)

## 1. Mục tiêu
Thiết kế một tài liệu hướng dẫn kỹ thuật chuyên biệt độc lập và tự đóng gói (Self-contained Runbook) để triển khai một Notebook Kaggle duy nhất mang tên **`KLTN_Triet_Independent_Pipeline_Replay.ipynb`**. Notebook này:
- Cho phép bấm **`Save Version` $\rightarrow$ `Save & Run All (Commit)`** chạy một mạch từ đầu đến cuối trong khoảng 25 – 35 phút (không cần chia nhỏ nhiều phiên).
- Mặc định toàn bộ các mô hình YOLOv10 (Screening 50 epochs và Confirmation 100 epochs) đã được huấn luyện xong và có weights `best.pt` sẵn trong các Dataset đầu vào.
- Tận dụng lại 100% các Cell code đã kiểm chứng trong `reference/CONG_VIEC_TRIET_DETECTION_TRACKING.md`.
- Giải quyết trọn gói và đáp ứng 100% tiêu chí nghiệm thu (DoD) của các nhiệm vụ từ **`TR-07` đến `TR-12`** theo kế hoạch tổng thể `reference/Tiến độ.txt`.

## 2. Các tài liệu cần tạo và cập nhật

### 2.1. Tạo tài liệu mới: `reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md`
Tài liệu hướng dẫn chi tiết từng bước gồm:
1. **Tổng quan & Bảng chuẩn bị Kaggle Input Datasets** (`kltn-adas-merged-data`, `kltn-adas-config`, `kltn-adas-source-bundle`, và các Datasets chứa weights `best.pt`).
2. **Cấu trúc 8 Cells code chuẩn mực**:
   - `Cell 1`: Khởi tạo môi trường, giải nén source bundle, thiết lập `ADAS_DATA_ROOT` & `ADAS_CONFIG_ROOT`, PyTorch 2.6+ patch.
   - `Cell 2`: Chuẩn hóa symlink BDD100K val, nạp `bdd100k.yaml`, quét và kiểm tra mã băm SHA-256 các file weights `best.pt`.
   - `Cell 3 (TR-07)`: Đánh giá mAP Validation & Bám vết ByteTrack trên KITTI Tracking (HOTA, MOTA, IDF1, ID Switches, xuất `trajectories_yolov10*.jsonl`).
   - `Cell 4 (TR-08)`: Bảng Pareto Trade-off 17 chỉ số, vẽ biểu đồ phân tán Pareto, xuất `pareto_screening_report.csv` và chốt Top-2 candidates.
   - `Cell 5 (TR-09)`: Tổng hợp Confirmation đa seeds (Seed 17 & Seed 29 đã hoàn thành), áp dụng điều khoản `compute-limited` minh bạch cho các seeds còn lại.
   - `Cell 6 (TR-10)`: Thí nghiệm bóc tách thành phần (Ablation Study) và phân loại lỗi (Failure Taxonomy).
   - `Cell 7 (TR-11)`: Full Pipeline Replay độc lập trên 18 sequences của `00_SHARED_INTEGRATION` (kết hợp Frozen Lane UFLD, Frozen Depth DAV2, robust TTC), xuất `frames.jsonl` và render **Video demo MP4 hoàn chỉnh**.
   - `Cell 8 (TR-12)`: Đóng gói toàn bộ artifacts vào `artifacts_triet_independent_pipeline.zip` và niêm phong `SHA256SUMS.txt`.
3. **Danh mục sản phẩm đầu ra (Deliverables Checklist)** đối chiếu với `Tiến độ.txt`.

### 2.2. Cập nhật `reference/CONG_VIEC_TRIET_DETECTION_TRACKING.md`
- Chèn các liên kết dẫn chiếu (Cross-reference links) tại mục `TR-07`, `TR-08`, `TR-11` và Mục 5 để người đọc dễ dàng điều hướng sang tài liệu Master Notebook mới.

## 3. Các bước thực hiện
1. Soạn thảo và lưu file kế hoạch `implementation_plans/implementation_plan_thiet_ke_master_notebook_test_doc_lap_triet.md`.
2. Tạo file tài liệu chuyên biệt `reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md` với đầy đủ 8 Cells code hoàn chỉnh, comment giải thích chi tiết và cơ chế fallback an toàn.
3. Cập nhật các liên kết dẫn chiếu trong `reference/CONG_VIEC_TRIET_DETECTION_TRACKING.md`.
4. Tạo walkthrough `implementation_plans/walkthrough_thiet_ke_master_notebook_test_doc_lap_triet.md`.
5. Báo cáo hoàn tất và tóm lược các điểm mấu chốt cho người dùng.
