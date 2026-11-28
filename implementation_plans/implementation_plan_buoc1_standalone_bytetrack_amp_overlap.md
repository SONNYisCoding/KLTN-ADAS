# Kế Hoạch Thực Hiện — Bước 1: `StandaloneByteTracker` Chuẩn Pareto `0.30`, Gỡ Xung Đột AMP, Tải Ảnh GPU 1 Lần & Chồng Lấn CPU–GPU

## 1. Phạm Vi & Cơ Sở Đặc Tả
Triển khai đúng Bước 1 trong `/KLTN-ADAS/reference/DAC_TA_KIEN_TRUC_TANG_TOC_ONNX_TENSORRT_DA_NEN_TANG.md` (Mục 3 & Mục 6) nhằm:
1. Cài đặt lớp `StandaloneByteTracker` chuẩn Pareto `0.30` thuần NumPy (`scipy.optimize.linear_sum_assignment` / `lap` tùy chọn) tại `/KLTN-ADAS/scripts/standalone_bytetrack.py` và đồng bộ vào Cell 3 của `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md`.
2. Gỡ xung đột ép kiểu kép `.half() + amp_autocast` trong `DepthTTCAdapter` và `LaneDetectionAdapter`; bỏ `half=True` gây overhead trên ảnh NumPy ở nhánh PyTorch của `YOLOv10s`.
3. Chuyển sang lịch biểu **1 CUDA Stream tuần tự (Zero SM Contention) + Tải `frame_bgr` lên GPU 1 lần duy nhất + Chồng lấn `StandaloneByteTracker` trên CPU song song với `Depth + Lane` trên GPU**.
4. Nâng `Warmup` lên `10` vòng toàn tuyến (làm nóng cả GPU lẫn `ByteTrack`, `RoadAnalyzer`, `ClothoidVO` rồi `reset_sequence_state()`) để khử gai trễ khung đầu tiên (`217 ms` / `171 ms`).
5. Đồng bộ khối cấu hình thứ 6 `inference_acceleration` vào `/KLTN-ADAS/configs/adas_default_config.yaml`, `/KLTN-ADAS/scripts/adas_config_hud.py` và Cell 1 (tương thích ngược 100%).

## 2. Cổng Nghiệm Thu Bước 1
1. Kiểm thử đơn vị `StandaloneByteTracker` (giữ ID ổn định qua che khuất, ghép 2 tầng `high >= 0.50` / `low >= 0.30`, `reset()` sạch giữa chuỗi, độ trễ `< 1.0 ms/khung`).
2. Chạy đối chuẩn ngoại tuyến đủ 834 khung hình (`python scripts/offline_replay_benchmark.py`): giữ vững `UNIFIED MASTER ALL_PASS: True` (`H1–H5`, `G1–G6`, `0002_stat_drift = 0.000 px`, `vru_draw_over = 0`, `true_S = 0`).
3. Kiểm thử `ast.parse` 8/8 Cell và thực thi `DRY_RUN = True` cho đủ 4 kịch bản `CASE_1..CASE_4` (giữ nguyên `DRY_RUN = False`, `ACTIVE_CASE = "CASE_4"`).
4. Chạy `python scripts/audit_adas_rules.py` đạt mã thoát `0` (`PASS`).
