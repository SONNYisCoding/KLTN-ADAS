# Implementation Plan: Biên soạn Báo cáo Phân tích Chuyên sâu Toàn bộ Mã nguồn Nhóm `src/adas_baselines`

## 1. Mục tiêu và Bối cảnh
- Biên soạn tài liệu [PHAN_TICH_CHI_TIET_MA_NGUON_SRC.md](file:///e:/KLTN-ADAS/reference/PHAN_TICH_CHI_TIET_MA_NGUON_SRC.md) phân tích $100\%$ toàn bộ mã nguồn của nhóm đồ án KLTN-ADAS trong gói `adas_baselines`.
- Bao quát toàn diện cả 3 phân hệ chuyên sâu của 3 thành viên:
  1. Phân hệ Object Detection & Tracking (Triết - BDD100K, YOLOv10, ByteTrack).
  2. Phân hệ Lane Detection (Quân - CULane, UFLDv2, Canny-Hough).
  3. Phân hệ Metric Depth Estimation & Time-to-Collision (Khang - Depth Anything V2, KITTI/CARLA, TTC & FCW).
  4. Hệ thống Core & Tích hợp Đa nhiệm (Contracts v1.0, BaseAdapter, IntegratedPipeline, Metrics, Artifacts, Manifests, CLI).

## 2. Cấu trúc Tài liệu Chi tiết
- **Phần 1: Kiến trúc Tổng thể & Nguyên lý Hướng Hợp đồng (Contract-driven Clean Architecture)**.
- **Phần 2: Khối Cốt lõi & Ràng buộc Giao diện Chung (Core & Integration Framework)** (`contracts.py`, `adapters.py`, `pipeline.py`, `metrics.py`, `artifacts.py`, `manifests.py`, `cli.py`, `notebook_smoke.py`).
- **Phần 3: Phân hệ Phát hiện Vật thể & Bám vết Đa Đối tượng (Triết - `detection/`)** (`config.py`, `bdd100k.py`, `external.py`).
- **Phần 4: Phân hệ Phát hiện Làn đường (Quân - `lane/`)** (`canny_hough.py`, `culane.py`, `external.py`).
- **Phần 5: Phân hệ Ước lượng Độ sâu & Cảnh báo Va chạm (Khang - `depth/`)** (`kitti.py`, `carla.py`, `external.py`, `ttc.py`, `metrics.py`).
- **Phần 6: Cơ chế Tương tác & Luồng Dữ liệu Liên hoàn giữa 3 Phân hệ trong Full Pipeline ADAS**.
- **Phần 7: Bảng Ma trận Tổng hợp $100\%$ Các Tệp Mã nguồn Toàn Nhóm**.

## 3. Kế hoạch Thực hiện
- Trực tiếp đối chiếu toàn bộ các tệp mã nguồn thực tế.
- Đảm bảo tính học thuật, chính xác kỹ thuật $100\%$ và có liên hệ chặt chẽ với bài toán ADAS.
