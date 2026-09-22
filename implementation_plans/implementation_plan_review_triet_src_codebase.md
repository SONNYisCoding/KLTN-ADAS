# Implementation Plan: Rà soát & Phân tích Chi tiết Toàn bộ Cấu trúc Mã nguồn `Phân chia/Triết/src`

## 1. Mục tiêu và Bối cảnh
- Rà soát toàn diện $100\%$ các tệp mã nguồn bên trong thư mục [Phân chia/Triết/src](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src).
- Giải thích chi tiết bản chất, ý nghĩa kỹ thuật, vai trò chức năng và mối quan hệ ràng buộc giữa các module trong gói `adas_baselines`.
- Phân tích sự liên kết giữa phân hệ của Triết (Object Detection & ByteTrack) với hệ thống tích hợp chung (Quân - Lane Detection, Khang - Depth/TTC).

## 2. Danh mục Các Module Được Rà soát & Phân tích
1. **Module Cốt lõi Giao diện & Ràng buộc (Core Contracts & Lifecycle)**:
   - `contracts.py`: Định nghĩa hợp đồng dữ liệu chuẩn hóa v1.0 (`BBox`, `Detection`, `LanePoint`, `LaneEstimate`, `DepthArtifact`, `RiskAssessment`, `FrameRecord`, `Timing`, `RunManifest`).
   - `adapters.py`: Lớp cơ sở trừu tượng `BaseAdapter` quản lý vòng đời mô hình (load, predict, evaluate, close) và cơ chế bắt lỗi phụ thuộc.
   - `pipeline.py`: Lớp tích hợp `IntegratedPipeline` và hàm gộp dữ liệu khung hình `merge_frame_records`.
2. **Module Phân hệ Detection & Tracking của Triết (`detection/`)**:
   - `detection/config.py`: Bộ kiểm thử và xác thực cấu hình thực nghiệm khóa (`screening.yaml`, `confirmation.yaml`).
   - `detection/bdd100k.py`: Bộ nạp và chuyển đổi dữ liệu BDD100K 10 classes sang định dạng YOLO chuẩn, chống rò rỉ dữ liệu (data leakage).
   - `detection/external.py`: Lớp chuyển đổi `UltralyticsDetectorAdapter` và `UltralyticsByteTrackAdapter` kết nối với `ultralytics`.
3. **Module Tiện ích Nghiệm thu & Giám sát (`metrics.py`, `artifacts.py`, `manifests.py`, `cli.py`, `notebook_smoke.py`)**:
   - `metrics.py`: Tính toán các chỉ số độ trễ trung bình, $\text{p95 Latency}$, FPS, VRAM và mức độ rủi ro TTC.
   - `artifacts.py`: Xuất các tệp nghiệm thu chuẩn hóa (`frames.jsonl`, `summary.json`, `frames.csv`).
   - `manifests.py`: Xác thực tính toàn vẹn và khớp nối của tệp manifest dữ liệu.
   - `cli.py` & `notebook_smoke.py`: Giao diện dòng lệnh và kiểm thử nhanh (Smoke Test) trong notebook.
4. **Module Giao tiếp với Đồng đội (`lane/` & `depth/`)**:
   - Giữ các lớp adapter của Lane và Depth để hỗ trợ chạy thử nghiệm tích hợp đầu cuối Replay.

## 3. Kế hoạch Kiểm tra & Xác minh
- Trực tiếp đối chiếu từng dòng code trong mã nguồn thực tế.
- Trình bày mạch lạc, cấu trúc rõ ràng, hỗ trợ làm tài liệu thuyết minh đồ án.
