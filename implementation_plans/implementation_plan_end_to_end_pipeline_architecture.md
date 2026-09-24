# Implementation Plan: End-to-End AI Pipeline Architecture (Interactive Horizontal Panoramic View)

## 1. Mục tiêu & Yêu cầu
Xây dựng một trang kiến trúc hệ thống độc lập, chuyên sâu `reference/adas_pipeline_architecture.html` hiển thị lưu đồ AI Pipeline theo chiều ngang từ trái sang phải (Left-to-Right Panoramic Flow), với đầy đủ chi tiết kỹ thuật từng bước từ Camera Ingestion đến HUD Display, bao gồm chi tiết 3 luồng Baseline chạy song song và hiệu ứng chuyển động luồng tín hiệu (Animated Signal Flow). Đồng thời tích hợp liên kết 1 click từ Slide 03 của cả hai bản thuyết trình tiếng Việt và tiếng Anh.

## 2. Các thành phần kỹ thuật của Lưu đồ Ngang
- **Trạm 1: Input Stream & Camera Ingestion**:
  - Monocular RGB Camera 720p @ 30 FPS, OpenCV/V4L2 VideoCapture, Timestamping & Frame Indexing.
- **Trạm 2: Preprocessing & Tensor Dispatcher**:
  - Color normalization $[0.0, 1.0]$, RGB Tensor $[1 \times 3 \times 720 \times 1280]$, Zero-copy shared memory buffer queue, `torch.no_grad()`.
- **Trạm 3: Bộ 3 Luồng Baseline Hoạt động Song Song (Parallel Execution)**:
  - **Track 1 (Quân) - Lane Perception**: UFLDv2 ResNet-18 ➔ Row Anchor Classification ($72 \times 100$) ➔ B-Spline Curve Smoothing ➔ Lane Boundaries $(x_L, y_L), (x_R, y_R)$ & Lateral Offset.
  - **Track 2 (Triết) - Object Detection & Tracking**: YOLOv10s NMS-Free (Dual Label Assignment) ➔ 10 Classes BBox & Conf ➔ Two-stage Association ($conf \ge 0.25$ vs $0.1 \le conf < 0.25$) ➔ ByteTrack (Kalman + Hungarian IoU) ➔ Stable Track IDs & Velocity Vectors.
  - **Track 3 (Khang) - Monocular Metric Depth & TTC**: Depth Anything V2 ViT-S ➔ Relative Depth $d \in [0, 1]$ ➔ Metric Calibration ($Z = s \cdot d + t$) ➔ Object Median Depth $Z_{obj} = \text{median}(Z[bbox])$ ➔ Approach Velocity $v_z = dZ/dt$ (Moving Avg) ➔ $TTC = Z_{obj} / v_z$.
- **Trạm 4: Immutable Data Contract Fusion Layer**:
  - Cấu trúc dữ liệu chuẩn `FrameRecord contract v1.0`.
  - Context Manager dọn rác VRAM GPU (`torch.cuda.empty_cache()`), khóa mức trần Peak VRAM < 2.5 GB.
- **Trạm 5: Decision & Risk Assessment Logic (ISO 15623)**:
  - FCW 3-level Threshold: SAFE ($TTC > 3.0s$ / $Z > 30m$), WARN ($1.5s < TTC \le 3.0s$), CRITICAL ($TTC \le 1.5s$).
  - Thuật toán kích hoạt cảnh báo chệch làn LDW.
- **Trạm 6: Real-time Cockpit HUD & Telemetry**:
  - AR Overlays: Làn đường B-Spline neon, Bounding Box 3D, Distance (m), TTC (s), Alert Banners.
  - Đồng hồ Telemetry: End-to-end $p95 < 33\text{ ms}$, Throughput $\ge 30\text{ FPS}$, Edge Deployment trên NVIDIA Jetson Orin Nano (< $800 phần cứng).

## 3. Hiệu ứng & Tương tác
- SVG Animated Signal Flow: Các xung ánh sáng / luồng hạt photon chạy tuần tự từ Camera ➔ 3 luồng song song ➔ Merge ➔ HUD.
- Điều khiển: Nút Play/Pause Flow Animation, Nút Bật/Tắt chú thích thông số chi tiết (Tensor Shape, File source, Latency budget).
- Drawer xem chi tiết mã nguồn và thuật toán khi bấm vào từng trạm.

## 4. Các tệp cần tạo / chỉnh sửa
1. `reference/adas_pipeline_architecture.html` (Mới)
2. `reference/adas_review_1_presentation.html` (Gắn badge link trên Slide 03)
3. `reference/adas_review_1_presentation_en.html` (Gắn badge link trên Slide 03)
4. `implementation_plans/walkthrough_end_to_end_pipeline_architecture.md` (Ghi nhận kết quả)
