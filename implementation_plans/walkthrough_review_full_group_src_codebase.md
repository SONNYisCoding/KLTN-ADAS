# Walkthrough: Hoàn tất Biên soạn Báo cáo Phân tích Toàn bộ Mã nguồn Nhóm `src/adas_baselines`

## 1. Tóm tắt Nội dung Thực hiện
Đã biên soạn và lưu trữ hoàn tất tài liệu tham chiếu kỹ thuật toàn diện [PHAN_TICH_CHI_TIET_MA_NGUON_SRC.md](file:///e:/KLTN-ADAS/reference/PHAN_TICH_CHI_TIET_MA_NGUON_SRC.md) giải mã $100\%$ các tệp mã nguồn của cả nhóm KLTN-ADAS:

1. **Khối Cốt lõi & Giao diện Hợp đồng (Core Framework)**:
   - `contracts.py`: Hợp đồng dữ liệu chuẩn v1.0 (`BBox`, `Detection`, `LanePoint`, `LaneEstimate`, `DepthArtifact`, `RiskAssessment`, `Timing`, `FrameRecord`).
   - `adapters.py`: Lớp trừu tượng `BaseAdapter` quản lý an toàn VRAM qua Context Manager.
   - `pipeline.py`: Bộ tích hợp đa nhiệm `IntegratedPipeline` và thuật toán gộp frame `merge_frame_records`.
   - `metrics.py` & `artifacts.py`: Đo đạc độ trễ $\text{p95 Latency}$, FPS, VRAM và xuất báo cáo JSONL/CSV.
   - `manifests.py`, `cli.py`, `notebook_smoke.py`: Quản lý danh mục dữ liệu và smoke test.
2. **Phân hệ 1: Detection & Tracking (Triết - `detection/`)**:
   - `config.py`: Khóa tham số thực nghiệm công bằng cho Screening và Confirmation.
   - `bdd100k.py`: Chuyển đổi nhãn BDD100K 10 classes và thuật toán chống rò rỉ dữ liệu `validate_disjoint_manifests`.
   - `external.py`: Adapter bọc Ultralytics YOLOv10 (NMS-free) và ByteTrack.
3. **Phân hệ 2: Lane Detection (Quân - `lane/`)**:
   - `canny_hough.py`: Baseline thị giác cổ điển lọc biên Canny + biến đổi Hough.
   - `culane.py`: Bộ nạp dữ liệu CULane và thuật toán chấm điểm $\text{F1-score}$ theo Line IoU.
   - `external.py`: Adapter bọc mô hình học sâu UFLDv2.
4. **Phân hệ 3: Depth Estimation & TTC (Khang - `depth/`)**:
   - `kitti.py` & `carla.py`: Nạp dữ liệu độ sâu LiDAR KITTI và ảnh mô phỏng CARLA.
   - `external.py`: Adapter bọc mô hình đơn ảnh Depth Anything V2.
   - `ttc.py`: Thuật toán tính toán Time-to-Collision ($TTC = \frac{Z}{v_z}$) và 3 cấp độ cảnh báo rủi ro (FCW).
   - `metrics.py`: Tính toán sai số độ sâu AbsRel, RMSE, $\delta < 1.25$.
5. **Cơ chế Tương tác Liên hoàn & Luồng Dữ liệu Đầu cuối**:
   - Phân tích chi tiết quy trình xử lý của một khung hình từ lúc camera thu nhận đến khi xuất cảnh báo FCW và hiển thị đa nhiệm.

## 2. Kết quả Đạt được
Tài liệu đáp ứng trọn vẹn yêu cầu của đồ án, đóng vai trò là tài liệu thuyết minh kỹ thuật kiến trúc phần mềm trung tâm cho toàn bộ nhóm nghiên cứu KLTN-ADAS.
