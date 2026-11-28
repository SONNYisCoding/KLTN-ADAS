# Kế Hoạch Triển Khai (Implementation Plan): Kiến Trúc Depth-Centric Only-Vision ADAS v4.0 (Triển Khai Tuần Tự 3 Giai Đoạn Sâu)

> **Tài liệu đặc tả lõi**: `/KLTN-ADAS/reference/KIEN_TRUC_ONLY_VISION_DEPTH_CENTRIC_ADAS.md`  
> **Tệp mục tiêu**: `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` (Cell 4)  
> **Nguyên tắc thực hiện**: Triển khai tuần tự 3 giai đoạn sâu, rà soát và thay thế triệt để code cũ trùng lặp trước mỗi bước, kiểm thử đơn vị + kiểm toán `audit_adas_rules.py` đầy đủ sau từng giai đoạn.

---

## Giai Đoạn 1: Nền Tảng Hình Học 3D Surface Normals & Monocular Stixel 1D Boundary
- **Rà soát & loại bỏ code cũ**: Xóa bỏ hoàn toàn logic quét tường theo ngưỡng cứng `wall_rows_mask` / `dz_rel_2d` / `while not row_is_drivable` trong `ObjectMaskedRoadGeometryAnalyzer` (vốn gây cắt giả trên đường dốc `Seq 0000` và bỏ sót bó vỉa hè/bãi cỏ thấp `Seq 0001`).
- **Triển khai mới**:
  1. `ObjectMaskedRoadGeometryAnalyzer.compute_3d_normals_and_drivable_mask()`: GaussianBlur `3x3` -> chiếu ngược đám mây điểm 3D `(X, Y, Z)` -> tích có hướng gradient 2D vector hóa tính `ny_abs = |n_y|` -> tách mặt đường đi được tĩnh `drivable_static` bất biến độ dốc đường và bóng râm gắt.
  2. `ObjectMaskedRoadGeometryAnalyzer.build_monocular_stixel_boundary()`: gom cột Stixel bước 4px (`~129` cột), quét từ đáy lên bỏ qua xe động `obj_roi`, bắt chính xác ranh giới đầu tiên gặp vỉa hè / bãi cỏ / cọc chắn / tường tĩnh (`>= 3` hàng liên tiếp), lọc trung vị 1D 5 cột, xuất `stixel_y_orig`, `stixel_z_m`, `free_space_width_m` và `drivable_center_pts_norm`.
  3. Nâng cấp `filter_raw_lanes_with_3d()`: kiểm tra đồng thời `H_ground > curb_thresh` và `ny_abs < 0.80` (lân cận ngang 5px).
  4. Nâng cấp `CorridorTemporalSmoother.smooth()`: nhận trực tiếp `stixel_y_orig` (thay thế `top_clip_y_norm` cũ), tra cứu biên Stixel dọc theo tim hành lang `Lane C` **sau** khi đã làm mượt EMA 53 hàng, có EMA + debounce 2 frame để cắt đỉnh `Lane L / C / R` đúng mép vỉa hè/bãi cỏ/tường.
- **Kiểm thử Giai đoạn 1**: `UT-01` (đường thẳng & đường dốc 3.5°–6° -> 0% cắt giả), `UT-02` (bó vỉa hè 20cm & bãi cỏ đối diện -> cắt đúng mép), `UT-05` (ngã 4 rộng), `UT-06` (bóng râm gắt) + benchmark tốc độ + `audit_adas_rules.py`.

## Giai Đoạn 2: Monocular Visual Odometry Yaw-Rate Curvature & Chuyển Làn Chủ Động
- **Rà soát & thay thế code cũ**: Nâng cấp trực tiếp `EgoMotionStationaryEstimator` -> `EgoMotionVisualOdometry` (loại bỏ lớp cũ tránh trùng lặp), tích hợp `omega_rad_s`, `v_ego_mps`, `kappa_ego` (tính từ `du_rot` cân bằng trái/phải) vào `RoadCurvatureEstimator` và cơ chế `LANE_CHANGE_COMPLETE` vào `MasterIntegratedPipeline`.
- **Kiểm thử Giai đoạn 2**: `UT-03` (cua phải `du < 0` & cua trái `du > 0` không vạch -> bẻ cong đúng hướng), `UT-04` (dừng đèn đỏ + xe buýt + đổi phơi sáng -> `STATIONARY`, neo `<= 1px`), chuyển làn chủ động + `audit_adas_rules.py`.

## Giai Đoạn 3: Strict Ego-Corridor Isolation (Loại Trừ Xe Đậu, Xe Làn Kế Bên, Xe Ngược Chiều & VRU)
- **Rà soát & thay thế code cũ**: Thay thế `check_3point_ground_patch_in_lane()` bằng `check_strict_ego_corridor_gating()` (3 điểm tiếp đất + độ lệch ngang 3D theo đường cong `X_rel_curve` + chặn xe ngược chiều/xe đậu/xe làn kế bên + vận tốc ngang `v_lat` cho VRU); siết chặt `LeadVehicleAnomalyGate`.
- **Kiểm thử Giai đoạn 3**: `UT-07` (xe đậu 2 bên, xe làn kế bên khi vào cua, xe ngược chiều -> 0% báo giả FCW), `UT-08` (VRU băng ngang -> kích hoạt `FCW:CAUTION` kịp thời) + Full AST 8/8 + `audit_adas_rules.py` + Walkthrough tổng hợp.
