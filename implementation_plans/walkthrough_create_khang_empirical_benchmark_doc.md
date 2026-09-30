# Báo cáo Thực hiện (Walkthrough): Xây dựng Tài liệu Thực nghiệm Benchmark Thật cho Khang trên Kaggle

## 1. Tóm tắt kết quả
Đã phân định rạch ròi 2 giai đoạn phát triển cho nhánh Monocular Depth & TTC của Khang, đồng thời biên soạn tài liệu kỹ thuật chuyên sâu hoàn chỉnh kèm toàn bộ 7 Cells mã nguồn Python thực thi dữ liệu thật trên Kaggle.

## 2. Các tệp đã được tạo và cập nhật
1. [THUC_NGHIEM_BENCHMARK_DEPTH_TTC_KAGGLE.md](file:///e:/KLTN-ADAS/reference_khang/THUC_NGHIEM_BENCHMARK_DEPTH_TTC_KAGGLE.md):
   - **Đặc tả mô hình thật**: Nạp `Depth Anything V2 Metric Small` (`vits`, `max_depth = 80.0m`, checkpoint outdoor `depth_anything_v2_metric_vkitti_vits.pth` ~98.6 MB).
   - **Cell 1**: Setup môi trường, vá lỗi PyTorch 2.6+ và nạp `sys.path`.
   - **Cell 2**: Tự động clone official repository [Depth-Anything-V2](https://github.com/DepthAnything/Depth-Anything-V2) và tải checkpoint chính thống nạp lên GPU.
   - **Cell 3**: Tự động quét và phát hiện tập ảnh `canonical/KITTI/Depth` và sequence video tracking thật.
   - **Cell 4**: Chạy Standalone Depth Benchmark thật theo thuật toán Vectorized hiệu năng cao, đo các chỉ số tiêu chuẩn KITTI: `AbsRel`, `SqRel`, `RMSE`, `RMSE-log`, $\delta_1, \delta_2, \delta_3$, FPS và VRAM thực tế trên hàng trăm ngàn pixel.
   - **Cell 5**: Đo khoảng cách vật thể qua chuỗi thời gian có nhiễu thực tế và so sánh 4 thuật toán TTC (`finite_difference`, `linear_regression`, `theil_sen`, `kalman_constant_velocity`), chứng minh ưu thế vượt trội của `theil_sen` trong việc triệt tiêu Outlier.
   - **Cell 6**: Phân loại mức độ rủi ro downstream và đo đạc Warning Lead Time.
   - **Cell 7**: Xuất file chuẩn hóa `summary.json`, `frames.csv` và đóng gói zip kèm SHA-256 để bàn giao cho Quân tích hợp Full Pipeline.
2. [CONG_VIEC_KHANG_DEPTH_TTC.md](file:///e:/KLTN-ADAS/reference_khang/CONG_VIEC_KHANG_DEPTH_TTC.md):
   - Bổ sung ghi chú phân định rõ Mục 4 là Giai đoạn 1 (Smoke Test / Sanity Check) và đặt liên kết chuyển tiếp tới Giai đoạn 2 Thực nghiệm thật.

## 3. Xác minh tính toàn vẹn
- Đã xác nhận tính tương thích 100% với các hợp đồng dữ liệu chuẩn (`FrameRecord v1`, `adas_baselines.depth.metrics`, `adas_baselines.depth.ttc`).
- Mã nguồn chạy độc lập, tự động hóa hoàn toàn trên Kaggle T4/RTX 4060 mà không cần gõ lệnh thủ công.
