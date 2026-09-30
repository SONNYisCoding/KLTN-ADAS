# Kế hoạch Thực hiện: Xây dựng Tài liệu Thực nghiệm Benchmark Chuyên sâu Depth & TTC trên Kaggle (reference_khang)

## 1. Mục tiêu
1. Chuẩn hóa phân kỳ phát triển của nhánh Khang:
   - **Pha 1 (Hiện tại trong `CONG_VIEC_KHANG_DEPTH_TTC.md`)**: Định danh rõ ràng là **Pha Kiểm thử Khói & Toàn vẹn Cú pháp (Smoke Test & Contract Verification)**.
   - **Pha 2 (Tài liệu mới `THUC_NGHIEM_BENCHMARK_DEPTH_TTC_KAGGLE.md`)**: Là **Pha Thực nghiệm Chuyên sâu trên Model & Dữ liệu thật (Empirical Benchmark & Downstream Evaluation)**, chạy mô hình thật Depth Anything V2 Metric Small, tập KITTI Depth val thật và chuỗi tracking thật để xuất số liệu bàn giao.
2. Cung cấp mã nguồn 7 cells hoàn chỉnh, tự động tải mã nguồn, checkpoint chính thức và thực thi đánh giá metric depth, TTC ma trận trên GPU Kaggle.

## 2. Các tệp tin tác động
- `reference_khang/CONG_VIEC_KHANG_DEPTH_TTC.md`: Thêm ghi chú phân kỳ (Pha 1 Smoke Test) và liên kết chuyển tiếp sang Pha 2.
- `reference_khang/THUC_NGHIEM_BENCHMARK_DEPTH_TTC_KAGGLE.md` [NEW]: Soạn thảo tài liệu hướng dẫn và mã nguồn Master Notebook cho Pha 2.

## 3. Nội dung tài liệu mới (`THUC_NGHIEM_BENCHMARK_DEPTH_TTC_KAGGLE.md`)
- **Phần 1: Kiến trúc mô hình & Nguồn gốc Checkpoint chính thống**:
  - Model: Depth Anything V2 Metric Small (`vits`, `max_depth = 80.0m`).
  - Checkpoint: `depth_anything_v2_metric_vkitti_vits.pth` (~98.6 MB, chuẩn Outdoor/KITTI).
- **Phần 2: Bộ Master Notebook 7 Cells thực nghiệm thật trên Kaggle**:
  - **Cell 1**: Thiết lập môi trường, `sys.path` và các thư viện cần thiết.
  - **Cell 2**: Tự động clone repo Depth Anything V2, tải checkpoint chính thống và nạp model lên GPU.
  - **Cell 3**: Tự động quét và chuẩn bị dữ liệu KITTI Depth validation và chuỗi Tracking thật.
  - **Cell 4**: Chạy Standalone Depth Benchmark trên ảnh thật: đo `AbsRel`, `SqRel`, `RMSE`, `RMSE-log`, $\delta_1, \delta_2, \delta_3$, FPS và VRAM thực tế.
  - **Cell 5**: Trích xuất chuỗi khoảng cách có nhiễu thực tế từ Bounding Box và thực thi ma trận 4 thuật toán TTC (`finite_difference`, `linear_regression`, `theil_sen`, `kalman_constant_velocity`) cho ra 4 kết quả khác biệt rõ rệt.
  - **Cell 6**: Phân loại mức độ rủi ro cảnh báo va chạm (`WARNING`, `CAUTION`, `SAFE`) và tính Warning Lead Time.
  - **Cell 7**: Xuất file chuẩn hóa `summary.json`, `frames.csv` theo hợp đồng `FrameRecord v1` và nén zip bàn giao kèm SHA-256.

## 4. Xác minh
Kiểm tra cấu trúc Markdown, tính tương thích của mã nguồn Python với hệ thống hợp đồng hiện có (`adas_baselines.depth`), và các đường dẫn file.
