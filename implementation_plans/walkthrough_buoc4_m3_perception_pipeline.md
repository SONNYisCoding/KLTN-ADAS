# Báo Cáo Nghiệm Thu (`walkthrough`) — Bước 4 / Chặng M3: Đường Ống Nhận Thức & Động Học Thời Gian Thực (`adas_app/core/perception_pipeline.py` & `adas_app/main.py`)

> **Tệp kế hoạch liên kết**: `/KLTN-ADAS/implementation_plans/implementation_plan_buoc4_m3_perception_pipeline.md`  
> **Đặc tả tham chiếu**:
> - `/KLTN-ADAS/reference/DAC_TA_UNG_DUNG_ADAS_WINDOWS_VA_NVIDIA_JETSON.md` (Mục 2, 3, 4.1.4, 6, 9 — Chặng M3, 10 — Cổng 1..6)
> - `/KLTN-ADAS/reference/DAC_TA_KIEN_TRUC_TANG_TOC_ONNX_TENSORRT_DA_NEN_TANG.md` (Mục 3.4, 4.1, 4.3, 7.4 `v5.4`)

---

## 1. Các Mô-Đun Đã Hoàn Thiện Trong Chặng M3

1. **`/KLTN-ADAS/adas_app/core/corridor_geometry.py`**:
   - Tách rời hoàn toàn toàn bộ chuỗi toán học hình học 3D & hợp nhất hành lang 5 làn `v5.4` thành gói Python/NumPy độc lập bên trong `adas_app/` (0 phụ thuộc thực thi tệp Markdown đặc tả, 0 phụ thuộc `torch` hay `ultralytics`):
     - `decode_ufld_predictions_dict` (`91,224` logits -> từ điển 4 làn `{0, 1, 2, 3}` neo từ chân trời tới nắp capo).
     - `select_best_ego_lanes_from_dict`, `clean_and_filter_physical_lane`, `AdaptiveLaneWidthEstimator`, `clamp_safety_corridor_with_parked_obstacles`.
     - `ObjectMaskedRoadGeometryAnalyzer`, `build_virtual_lane2_from_depth`.
     - `build_clothoid_five_lane_system`, `PhaseAwareCorridorSmoother`, `check_strict_ego_corridor_gating`.
2. **`/KLTN-ADAS/adas_app/core/perception_pipeline.py`**:
   - `remap_cropped_depth_to_full_frame`: nhúng chính xác dải cắt `Active Driving ROI Band` (`[y_top:y_bottom]`) trên khung hình `16:9` (`1920x1080`, `1280x720`) về bản đồ độ sâu toàn khung `(dh_full, 518)`, đồng thời giữ nguyên không sao chép (`0.00 ms`) trên chuẩn KITTI (`1242x375`).
   - `DepthTTCExtractor`: trích xuất ROI co ngót 4 phía `(20%, 10%, 25%)`, hiệu chuẩn LiDAR `(alpha, beta) * (f_u / f_ref)`, bộ lọc Kalman CV `2x2` thích nghi 3 vùng `R(z)`, `Optical Looming TTC` và thu hồi bộ nhớ `TTL = 3.0 s`.
   - `ADASPerceptionPipeline`:
     - Đọc không khóa `ConfigSnapshot` đầu mỗi khung hình (`< 0.01 ms`), hỗ trợ cập nhật nóng không khởi động lại (`Zero-Restart Hot-Reload`) cho `horizon_y_px`, `hood_cutoff_y_px`, `h_cam_m`, `vehicle_width_m`, ngưỡng `FCW / LDW`.
     - Chồng lấn song song `StandaloneByteTracker` trên CPU trong lúc GPU/DirectML thực thi `DepthAnythingV2 + StandaloneUFLDv2`.
     - Tích hợp `OnlineCameraCalibrator` (`start_foe_calibration()`) tự động ghi nhận `horizon_y_px` & `calibrated_foe_x_px` khi đạt `100%` độ tin cậy.
     - Làm nóng toàn tuyến `warmup(num_iterations=10)` và xuất đối tượng hợp đồng chuẩn `FramePerceptionResult` (`FrameRecord v1.0.0`).
3. **`/KLTN-ADAS/adas_app/main.py` & Mở rộng `/KLTN-ADAS/scripts/offline_replay_benchmark.py`**:
   - Triển khai chế độ `--headless` hỗ trợ cả suy luận trực tiếp đầu-cuối (`--source <thư_mục_ảnh_hoặc_video>`) lẫn kiểm định toàn tuyến 834 khung KITTI (`--verify-kitti-replay`).
   - Bổ sung cờ `--eval-emitted-jsonl` vào `offline_replay_benchmark.py` để kiểm định độc lập tệp `.jsonl` do `adas_app/main.py` sinh ra.

---

## 2. Kết Quả Kiểm Chứng Chặng M3 (Zero Mock)

1. **Cổng Đối Chiếu Toán Học 834 Khung Hình KITTI (Cổng Nghiệm Thu Bắt Buộc Chặng M3)**:
   - Chạy `python -m adas_app.main --headless --verify-kitti-replay --out-jsonl runs/m3_verify_834.jsonl` rồi kiểm định bằng `python scripts/offline_replay_benchmark.py --eval-emitted-jsonl runs/m3_verify_834.jsonl`:
   - **Đạt khớp số học bit-exact 100%**:
     - `SAFETY INVARIANTS`: `0002_stat_drift = 0.000 px`, `desync = 0`, `vru_draw_over = 0`.
     - `H1–H5`: `H_ALL_PASS = True` (`H1_max_hood_drift_px = 0.44`, `H3_asym_lr_frames = 0`, `H3_total_bbox_penetrations = 0`, `H4_false_ego = 0`, `H5_0001_f242_unwind_err_px = 4.4`).
     - `G1–G6`: `G_ALL_PASS = True` (`G1_max_dx18_m = 1.179`, `G1_sign_flips = 0`, `G2_0001_act_ade_m = 0.513`, `G2_0000_ade_m = 0.698`, `G3_c4_false_bend_pct = 3.18%`, `G4_c2_exit_lag_frames = 0`, `G5_free_space_pct = 97.1%`, `G6_clothoid_vo_mean_ms = 6.02 ms`, `G6_full_fus_median_ms = 14.871 ms`).
     - Kết luận tổng: **`UNIFIED MASTER ALL_PASS (H1-H5 + G1-G6 + SAFETY): True`**.
2. **Kiểm Thử Tự Động M1 + M2 + M3 (`pytest adas_app/tests/ -v`)**:
   - **18/18 bài kiểm thử PASS 100%** (bao gồm chạy suy luận AI đầu-cuối qua `adas_app/main.py --headless --source` trên chuỗi khung KITTI thật `Seq 0000` có người đi xe đạp trong làn, xuất `.jsonl` + `.mp4` HUD hợp lệ).
3. **Kiểm Toán Quy Tắc Tĩnh (`python scripts/audit_adas_rules.py`)**:
   - **PASS (Thoát mã `0`)**.
