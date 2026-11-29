# Kế Hoạch Triển Khai (`implementation_plan`) — Bước 4 / Chặng M3: Đường Ống Nhận Thức & Động Học Thời Gian Thực (`adas_app/core/perception_pipeline.py` & `adas_app/main.py`)

> **Đặc tả tham chiếu**:
> - `/KLTN-ADAS/reference/DAC_TA_UNG_DUNG_ADAS_WINDOWS_VA_NVIDIA_JETSON.md` (Mục 2, 3, 4.1.4, 6, 9 — Chặng M3, 10 — Cổng 1..6)
> - `/KLTN-ADAS/reference/DAC_TA_KIEN_TRUC_TANG_TOC_ONNX_TENSORRT_DA_NEN_TANG.md` (Mục 3.4, 4.1, 4.3, 7.4 `v5.4`)
> - `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` (Cell 1, Cell 3, Cell 4)

---

## 1. Mục Tiêu Kỹ Thuật Chặng M3

Đưa toàn bộ chuỗi toán học hợp nhất `v5.4` vào bên trong gói tự chủ `/KLTN-ADAS/adas_app/` mà **không phụ thuộc vào tệp Markdown đặc tả khi đóng gói ứng dụng**, đồng thời bảo toàn **độ chính xác toán học khớp tuyệt đối 100%** với bộ chuẩn 834 khung hình KITTI (`H1–H5`, `G1–G6`, `0002_stat_drift == 0.000 px`, `desync == 0`, `vru_draw_over == 0`):

1. **`/KLTN-ADAS/adas_app/core/corridor_geometry.py`**:
   - Đóng gói độc lập, tham số hóa theo `cfg` (không dùng biến toàn cục):
     - Giải mã UFLDv2 thuần NumPy `decode_ufld_predictions_dict` (`91,224` logits -> từ điển 4 làn `{0, 1, 2, 3}` neo từ chân trời tới nắp capo).
     - Chọn lọc & làm sạch vạch vật lý: `select_best_ego_lanes_from_dict`, `clean_and_filter_physical_lane`, `AdaptiveLaneWidthEstimator`, `clamp_safety_corridor_with_parked_obstacles`.
     - Phân tích hình học mặt đường 3D & đường biên ảo: `ObjectMaskedRoadGeometryAnalyzer`, `build_virtual_lane2_from_depth`.
     - Hợp nhất hệ 5 làn Clothoid 5-Guardrail & lọc làn chủ chặt: `build_clothoid_five_lane_system`, `PhaseAwareCorridorSmoother`, `check_strict_ego_corridor_gating`.
2. **`/KLTN-ADAS/adas_app/core/perception_pipeline.py`**:
   - `DepthTTCExtractor`: trích xuất ROI co ngót 4 phía `(20%, 10%, 25%)`, hiệu chuẩn tuyến tính LiDAR `(alpha, beta) * (f_u / f_ref)`, bộ lọc Kalman CV `2x2` thích nghi 3 vùng `R(z)`, `Optical Looming TTC`, thu hồi bộ nhớ `TTL = 3.0 s` và quy chiếu ngược chính xác dải cắt `Active Driving ROI Band` (`[y_top:y_bottom]`) về hệ tọa độ khung gốc trên camera `16:9`.
   - `ADASPerceptionPipeline`:
     - Liên kết trực tiếp với `ADASConfigManager` để đọc không khóa `ConfigSnapshot` đầu mỗi khung hình (`Zero-Restart Hot-Reload` cho `horizon_y_px`, `calibrated_foe_x_px`, `h_cam_m`, `hood_cutoff_y_px`, ngưỡng `FCW / LDW`).
     - Hỗ trợ chồng lấn **CPU (`StandaloneByteTracker`) song song với GPU/DirectML (`DepthAnythingV2 + StandaloneUFLDv2`)** qua `ThreadPoolExecutor(max_workers=1)` hoặc 1 luồng CUDA tuần tự + tải ảnh GPU 1 lần khi có `torch.cuda`.
     - Tích hợp `OnlineCameraCalibrator` (`start_foe_calibration()`, cập nhật tự động `horizon_y_px` & `calibrated_foe_x_px` khi `v_ego >= 3.5 m/s` trên đường thẳng).
     - Hàm `warmup(num_iterations=10)` làm nóng toàn tuyến và `reset_sequence_state()` khử sạch gai khung đầu tiên.
     - Xuất trực tiếp đối tượng hợp đồng chuẩn `FramePerceptionResult` (`FrameRecord v1.0.0`).
3. **`/KLTN-ADAS/adas_app/main.py`**:
   - Điểm vào chính hỗ trợ chế độ `--headless` ngay ở Chặng M3 (và mở rộng nối giao diện `PySide6` ở Chặng M5):
     - Chạy suy luận AI đầu-cuối trực tiếp (`--headless --source <thư_mục_ảnh_hoặc_video>`) sinh `pipeline_replay_frames.jsonl` (100% khung hình đầu vào, 0 cắt xén heuristic).
     - Chạy chế độ kiểm định chuẩn 834 khung KITTI (`--headless --verify-kitti-replay`) xuất `pipeline_replay_frames.jsonl` để kiểm định độc lập qua `/KLTN-ADAS/scripts/offline_replay_benchmark.py --eval-emitted-jsonl <tệp_jsonl>`.

---

## 2. Kế Hoạch Kiểm Chứng (Zero Mock)

1. Kiểm định Cổng Chặng M3 bắt buộc (Mục 9 — Chặng M3):
   - Chạy `python -m adas_app.main --headless --verify-kitti-replay --out-jsonl <tệp_jsonl>` trên đủ **834 khung KITTI (`0000 / 0001 / 0002`)**.
   - Đưa `<tệp_jsonl>` vào `python scripts/offline_replay_benchmark.py --eval-emitted-jsonl <tệp_jsonl> --out-img=` -> bắt buộc đạt **`UNIFIED MASTER ALL_PASS (H1-H5 + G1-G6 + SAFETY): True`**.
2. Viết bộ kiểm thử `/KLTN-ADAS/adas_app/tests/test_perception_pipeline_m3.py`:
   - Chạy suy luận AI đầu-cuối thật (`YOLOv10s + ByteTrack + DepthAnythingV2 + UFLDv2 + Clothoid v5.1`) qua `ADASPerceptionPipeline` và `adas_app/main.py --headless --source <kitti_snippet_dir>` trên chuỗi khung KITTI thật (`Seq 0000` có người đi xe đạp trong làn), xác nhận sinh đúng `FrameRecord v1.0.0`, đối tượng trong làn và vẽ HUD sạch.
   - Kiểm tra cắt dải `Active Driving ROI Band` trên khung hình `1920x1080` (`usb_dashcam_1080p_sedan.yaml`), cập nhật nóng `ConfigSnapshot` không khởi động lại pipeline, và hội tụ `OnlineCameraCalibrator`.
3. Chạy toàn bộ `pytest adas_app/tests/ -v` và kiểm toán tĩnh `python scripts/audit_adas_rules.py` thoát mã `0`.
