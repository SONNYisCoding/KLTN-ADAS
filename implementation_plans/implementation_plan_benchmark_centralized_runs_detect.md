# Implementation Plan: Cập nhật Mã nguồn Benchmark Notebook TR-07 & TR-08 với Đường dẫn Lưu trữ Tập trung trong `runs/detect/`

## 1. Mục tiêu và Bối cảnh
- Rà soát và hoàn thiện mã nguồn Benchmark Notebook (`Cell 3`, `Cell 4`, `Cell 5`) trong `reference/CONG_VIEC_TRIET_DETECTION_TRACKING.md`.
- Đảm bảo toàn bộ kết quả thẩm định và đánh giá của các bước TR-07 và TR-08 được lưu trữ tập trung, đồng bộ và khoa học bên trong thư mục `[WORKSPACE]/runs/detect/`.
- Xuất đầy đủ các chỉ số đánh giá 4 chiều theo chuẩn đồ án ADAS (Params, FLOPs, Size, Precision, Recall, Detector Latency/FPS, ByteTrack Latency/FPS, p95 Latency, Peak VRAM, Total Tracks, Total Detections, Trajectories JSONL).

## 2. Các Thay đổi Đã thực hiện
- **Cell 3 (`TR-07`)**:
  - Khởi tạo thư mục chạy riêng biệt cho từng mô hình: `[WORKSPACE]/runs/detect/benchmark_<model>/`.
  - Thiết lập tham số validation Ultralytics: `project=f"{WORKSPACE}/runs/detect"`, `name=f"benchmark_{model_name.lower()}"`.
  - Tách bạch độ trễ Detector-only (`det_latency_ms`) và độ trễ ByteTrack Pipeline (`avg_track_latency`).
  - Ghi file quỹ đạo vết bám `trajectories_<model>.jsonl` trực tiếp vào thư mục `benchmark_<model>/`.
- **Cell 4 (`TR-08`)**:
  - Lưu bảng tổng hợp Pareto 16 cột `pareto_screening_report.csv` vào `[WORKSPACE]/runs/detect/`.
  - Tạo bản sao tại `/kaggle/working/pareto_screening_report.csv` phục vụ việc tải trực tiếp.
  - Phân loại 3 pipeline (`Fast`, `Balanced`, `Accurate`).
- **Cell 5**:
  - Đóng gói toàn bộ cây thư mục `runs/` vào `KLTN_Detection_Benchmark_runs.zip`.
  - Tính mã băm SHA-256 niêm phong toàn vẹn.

## 3. Kế hoạch Kiểm tra & Xác minh
- Kiểm tra cú pháp mã nguồn Python trong `reference/CONG_VIEC_TRIET_DETECTION_TRACKING.md`.
- Kiểm tra các đường dẫn thư mục và liên kết markdown, đảm bảo không có ký tự percent-encoding bị lỗi.
