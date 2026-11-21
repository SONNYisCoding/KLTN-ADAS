# WALKTHROUGH: TRIỂN KHAI LUỒNG DỮ LIỆU PHÂN TẦNG HIỆP ĐỒNG MASTER PIPELINE V2.1

> **Kế hoạch tham chiếu**: `/KLTN-ADAS/implementation_plans/implementation_plan_thiet_ke_luong_du_lieu_master_pipeline_v2.md`  
> **Tệp mã nguồn đã cập nhật**: `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md`

---

## 1. Tổng Quan Các Thay Đổi Đã Thực Hiện Trực Tiếp

Toàn bộ 7 hạng mục rà soát và kiến trúc Phân tầng Hiệp đồng 4 Giai đoạn (`Stage 1 -> Stage 2 -> Stage 3 -> Stage 4`) đã được cập nhật trực tiếp bằng `edit_file` vào tài liệu thiết kế Notebook Master Integrated Pipeline:

1. **Cell 1 — Cấu hình động `ADAS_CONFIG` & Ma trận 4 Cases có kiểm soát**:
   - Bổ sung cờ `fusion_mode` vào `CASE_MATRIX`:
     * `CASE_1`, `CASE_2`: `parallel_baseline` (mốc đối chứng gốc).
     * `CASE_3`, `CASE_4`: `synergistic_v2` (kiến trúc hiệp đồng 4 giai đoạn).
   - Nạp động toàn bộ thông số camera/xe/hạ tầng (`spec_setup.yaml`, fallback bộ chuẩn KITTI VW Passat B6: `wheel_track_width_m = 1.82m`, `standard_lane_width_m = 3.50m`, clamping `[2.20m, 3.75m]`).
   - Đồng bộ ngưỡng cảnh báo ISO 15623 chuẩn Rule 03 (`FCW_CRITICAL_TTC_THRESHOLD = 1.6s`, `FCW_ALERT_TTC_THRESHOLD = 2.7s`, `v_rel < -0.5 m/s`).

2. **Cell 3 — Tái sử dụng chọn lọc 100% thành phần đã kiểm chứng của cả 3 Phân hệ**:
   - **Phân hệ 1 (`DetectionTrackingAdapter`)**: Bảo toàn đủ **10 lớp BDD100K** (Rule 01), tự động xuất cấu hình ByteTrack Pareto tối ưu **`track_low_thresh = 0.30`** từ Ablation Study, khóa `imgsz = 640` và `half = True` (FP16).
   - **Phân hệ 3 (`DepthTTCAdapter`)**: Tích hợp **Adaptive ROI Inset 20%** (`torch.median` trên GPU), **Hiệu chuẩn Tuyến tính LiDAR 64 tia thực đo (`alpha = 0.997823`, `beta = 0.059170` m)**, **1D Adaptive Kalman Filter** (`R(z)` từ `0.05` gần đến `3.39` xa, chặn gia tốc `<= 6.0 m/s^2`), và **Inertial State Latching (Coasting <= 3 frames)** chống rớt `TTC = None` khi che khuất.
   - **Phân hệ 2 (`LaneDetectionAdapter`)**: Bật Pure FP16 trên CUDA, bổ sung `infer_raw_dict()` giải mã chuẩn Rule 02 `{0, 1, 2, 3}` (`reverse=False`, 53 hàng neo `y >= 215px`), và kế thừa cơ chế **dự phòng Làn 0 / Làn 3** (`_select_ego_lanes_with_fallback`).
   - **Cell 2**: Xóa bỏ đường dẫn ổ đĩa cá nhân (Portable Paths 100%) và bổ sung fallback trọng số an toàn cho `depth_custom` / `lane_custom` trên Kaggle.

3. **Cell 4 — Hạt nhân Hiệp đồng `MasterIntegratedPipeline` v2.1**:
   - Triển khai `GroundFreeSpaceExtractor` (trích xuất biên mặt phẳng đường 3D từ `depth_map`, hỗ trợ fallback `confidence = 0.0` khi chạy chế độ Precomputed Cache).
   - Triển khai `LeadVehicleAnomalyGate` (Cổng kiểm duyệt 3 tầng: Bẫy đánh võng `ERRATIC_SWERVE`, Bẫy chuyển làn `LANE_DIVERGENCE`, Bẫy leo lề 3D `OUT_OF_ROAD`).
   - Triển khai `SynergisticLaneCorridorEngine` (Rào chắn 3D xe làn bên + Disambiguation `[2.20m, 3.75m]` + Bầu chọn Đa Giả thuyết `H1/H2/H3` + Pinhole Perspective Coupling `W_road = 3.50m` + Vệt bánh xe `1.82m` + LDW Gated Near-Zone 26 hàng + `TLC`).
   - Triển khai `check_3point_ground_patch_in_lane` (tỷ lệ chồng lấn đoạn đáy bánh xe $\ge 35\%$).
   - Giữ 100% tương thích ngược với `FrameRecord v1.0.0` cho Cell 6, 7, 8.

4. **Cell 5 — Tách rời tuyệt đối 2 Pha Replay (Rule 00 Mục 4)**:
   - **Pha 1 (Pure GPU Perception Stream)**: Chạy 100% khung hình trên GPU không vẽ đồ họa, đo latency thực và ghi `frame_records_<case>.jsonl`.
   - **Pha 2 (Async CPU Video Render)**: Đọc lại ảnh + metadata, tự động resize chống lỗi FFmpeg, vẽ đủ hệ thống 5 làn (`Safe Ribbon`, `Lane 1/2`, `Lane C`, `Lane L/R`), BBox và Banner HUD 2 tầng hiển thị rõ `active_mode` và `lead_vehicle_status`.
   - Hỗ trợ chuyển đổi linh hoạt giữa **Urban Baseline (834 frames: `0000, 0001, 0002`)** và **Highway Marked (1.409 frames: `0002, 0018, 0020`)**.

---

## 2. Kết Quả Kiểm Chứng Tự Động

- **Kiểm tra cú pháp Python (`ast.parse`)**: Toàn bộ 8/8 code cells trong `reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` đạt chuẩn cú pháp 100% (0 lỗi).
- **Kiểm toán tĩnh (`python scripts/audit_adas_rules.py`)**: Thoát mã `0` (`PASS`).
