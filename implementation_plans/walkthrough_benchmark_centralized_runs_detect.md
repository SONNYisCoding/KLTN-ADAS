# Walkthrough: Hoàn tất Cập nhật Mã nguồn Benchmark Notebook TR-07 & TR-08 Lưu trữ Tập trung trong `runs/detect/`

## 1. Tóm tắt Thay đổi
Đã cập nhật toàn bộ khối mã nguồn của Notebook Benchmark (`Cell 3`, `Cell 4`, `Cell 5`) trong tài liệu [CONG_VIEC_TRIET_DETECTION_TRACKING.md](file:///e:/KLTN-ADAS/reference/CONG_VIEC_TRIET_DETECTION_TRACKING.md) với các cải tiến trọng tâm:

1. **Lưu trữ Tập trung Chuẩn hóa**:
   - Tất cả các kết quả chạy benchmark detector, validation metrics, hình ảnh đánh giá (PR curve, F1 curve, confusion matrix) được tổ chức theo cấu trúc:
     ```
     [WORKSPACE]/runs/detect/
     ├── benchmark_yolov10n/
     │   ├── trajectories_yolov10n.jsonl
     │   └── (ultralytics val artifacts)
     ├── benchmark_yolov10s/
     │   ├── trajectories_yolov10s.jsonl
     │   └── (ultralytics val artifacts)
     ├── benchmark_yolov10m/
     │   ├── trajectories_yolov10m.jsonl
     │   └── (ultralytics val artifacts)
     └── pareto_screening_report.csv
     ```
2. **Đầy đủ Dữ liệu Nghiệm thu TR-07**:
   - Tách bạch 2 thước đo thời gian thực: `Det Latency (ms)` / `Det FPS` và `Track Latency (ms)` / `Track FPS`.
   - Bổ sung `p95 Latency (ms)`, `Peak VRAM (MB)`, `Total Tracks`, `Total Detections`.
   - Xuất file vết bám `trajectories_<model>.jsonl` chuẩn bị cho bước replay tích hợp hệ thống TR-11.
3. **Đầy đủ Dữ liệu Nghiệm thu TR-08**:
   - Bảng so sánh Pareto 4 chiều với 16 trường dữ liệu chi tiết.
   - Phân loại rõ ứng viên Fast (`YOLOv10n`), Balanced (`YOLOv10s`), Accurate (`YOLOv10m`).
4. **Đóng gói Toàn vẹn Cell 5**:
   - Nén toàn bộ cây thư mục `runs/` vào `KLTN_Detection_Benchmark_runs.zip` kèm mã băm SHA-256 niêm phong.

## 2. Kết quả Rà soát & Khắc phục Lỗi Thực thi
- **Sửa lỗi trích xuất BBox trong Cell 3**: Theo đúng data contract tại [contracts.py](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/contracts.py), đối tượng `Detection` trả về chứa trường `det.bbox` (thuộc kiểu `BBox` với 4 thuộc tính `xmin`, `ymin`, `xmax`, `ymax`), không phải `det.box`. Đã điều chỉnh việc tuần tự hóa JSONL sang `[det.bbox.xmin, det.bbox.ymin, det.bbox.xmax, det.bbox.ymax]`, đồng thời bổ sung `label`, `class_id`, `track_id` và `confidence` chuẩn xác.
- Mã nguồn Cell 3 hiện đã hoạt động trơn tru 100% khi chạy sau Cell 1 và Cell 2.
