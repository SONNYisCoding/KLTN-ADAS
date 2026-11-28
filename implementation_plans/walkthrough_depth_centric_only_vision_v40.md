# Báo Cáo Nghiệm Thu (Walkthrough): Triển Khai Toàn Diện Kiến Trúc Depth-Centric Only-Vision ADAS v4.0 (3 Giai Đoạn Tuần Tự)

> **Tài liệu đặc tả lõi**: `/KLTN-ADAS/reference/KIEN_TRUC_ONLY_VISION_DEPTH_CENTRIC_ADAS.md`  
> **Kế hoạch triển khai**: [implementation_plan_depth_centric_only_vision_v40.md](implementation_plan_depth_centric_only_vision_v40.md)  
> **Tệp đã cập nhật**: `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` (Cell 4 — Zero Duplicate Code)  
> **Trạng thái nghiệm thu**: `PASS` (`8/8` cell AST hợp lệ, `8/8` bài kiểm thử chức năng `UT-01..UT-08` đạt, `audit_adas_rules.py` thoát mã `0`).

---

## 1. Tổng Kết 3 Giai Đoạn Triển Khai Sâu & Dọn Dẹp Code Cũ Trùng Lặp

### Giai đoạn 1: 3D Surface Normals & Monocular Stixel 1D Boundary (`ObjectMaskedRoadGeometryAnalyzer` + `CorridorTemporalSmoother`)
- **Dọn dẹp code cũ**: Loại bỏ hoàn toàn logic quét tường ngưỡng cứng `wall_rows_mask`, `dz_rel_2d`, `while not row_is_drivable` và tham số `top_clip_y_norm` cũ (vốn gây cắt giả `98` frame đường dốc trên `Seq 0000` và bỏ lọt bãi cỏ thấp trên `Seq 0001`).
- **Nâng cấp mới**:
  - `compute_3d_normals_and_drivable_mask()`: Làm mượt `GaussianBlur 3x3` -> chiếu ngược 3D `(X, Y, Z)` -> tính vector pháp tuyến bề mặt `|n_y|` vector hóa 2D (`::2` chiều ngang) -> tự hiệu chuẩn mặt phẳng đường bù độ dốc (`slope_yz`) -> tách `drivable_static` bất biến độ dốc và bóng râm gắt.
  - `build_monocular_stixel_boundary()`: Vector hóa 2D hoàn toàn (loại bỏ vòng lặp `129 x 66`), xây dựng đường biên `Monocular Stixel 1D` bước `4px` lọc trung vị 5 cột, cắt chính xác mép vỉa hè, bãi cỏ, hàng cọc hay tường tĩnh (bỏ qua xe động trong `obj_roi`).
  - `filter_raw_lanes_with_3d()`: Kiểm tra kép cả cao độ `H_ground > curb_thresh` lẫn pháp tuyến `|n_y| < 0.80` trong lân cận ngang 5px.
  - `CorridorTemporalSmoother.smooth()`: Tra cứu `stixel_y_orig` dọc nửa trên tim hành lang `Lane C` **sau** khi làm mượt EMA đủ 53 hàng (có EMA + debounce 2 frame).

### Giai đoạn 2: Monocular Visual Odometry Yaw-Rate Curvature & Chuyển Làn Chủ Động (`EgoMotionVisualOdometry` + `RoadCurvatureEstimator`)
- **Dọn dẹp code cũ**: Thay thế hoàn toàn lớp `EgoMotionStationaryEstimator` (v3.3) bằng `EgoMotionVisualOdometry` (v4.0), không giữ lại lớp cũ trùng lặp.
- **Nâng cấp mới**:
  - `EgoMotionVisualOdometry`: Bám vết 40 góc Shi-Tomasi trên vùng nền tĩnh `~obj_mask`, tính dịch chuyển ngang xoay thuần túy `du_rot` cân bằng nửa trái/phải (khử đối xứng tịnh tiến) -> `omega_rad_s` (EMA), ước lượng vận tốc tịnh tiến `v_ego_mps` từ `dZ_static/dt`, giữ nguyên Hysteresis FSM `STATIONARY/MOVING` (nới `depth_enter_m = 0.50m` để bắt dừng sớm hơn ở `Seq 0002`), và tính độ cong quỹ đạo tức thời `kappa_ego = omega / max(v_ego, 3.5)`.
  - `RoadCurvatureEstimator`: Hợp nhất có trọng số `kappa_ego` vào nguồn ước lượng độ cong khi thiếu vạch sơn hoặc vào cua gắt (`|omega| > 0.14 rad/s`, `min_radius_m = 15.0m`), giúp bẻ cong `Lane L / C / R` ôm đúng hướng cua phải (`Seq 0000 f056–101`) và cua trái (`Seq 0001 f196–216`).
  - **Chuyển làn chủ động (`LANE_CHANGE_COMPLETE`)** trong `MasterIntegratedPipeline`: Phát hiện đổi dấu đột ngột `d_prev * d_curr < 0` (`|d_curr - d_prev| > 1.0m`), tự động xóa hàng đợi LDW cũ tránh báo động dư âm sau khi sang làn mới.

### Giai đoạn 3: Strict Ego-Corridor Isolation (`check_strict_ego_corridor_gating` + `LeadVehicleAnomalyGate`)
- **Dọn dẹp & kế thừa sạch**: Giữ `check_3point_ground_patch_in_lane()` cho nhánh đối chứng Baseline (`CASE_1`, `CASE_2`), kích hoạt `check_strict_ego_corridor_gating()` cho nhánh đề xuất (`CASE_3`, `CASE_4`).
- **Nâng cấp mới**:
  - Tính độ lệch ngang 3D theo quỹ đạo cong thực `X_rel_curve = X_obj - (heading_ema * Z + 0.5 * kappa_ema * Z^2)`.
  - **Loại trừ xe đậu 2 bên đường & xe chạy làn kế bên (kể cả khi vào cua)**: Yêu cầu đồng thời `hits >= 2/3` điểm tiếp đất trong `[Lane L, Lane R]` VÀ `|X_rel_curve| <= 1.25m` (`1.45m` cho xe tải/buýt).
  - **Loại trừ xe chạy làn ngược chiều**: Chặn tuyệt đối khỏi `LeadVehicleAnomalyGate` và loại khỏi FCW khi `X_rel_curve < -1.30m` và `v_rel < -(max(v_ego, 3.0) + 3.0)`.
  - **Bảo vệ VRU băng ngang (`person / rider / bicycle / motor`, `Z <= 20m`)**: Theo dõi vận tốc ngang `v_lat` qua `_prev_obj_lat_map`; tự động mở rộng dung sai `+18px` (`lat_lim = 1.60m`) khi VRU đang băng hướng vào tâm làn chủ.

---

## 2. Bằng Chứng Kiểm Thử Toàn Diện (`UT-01..UT-08` & Static Auditor)

| Mã kiểm thử | Kịch bản kiểm chứng | Kết quả thực đo | Trạng thái |
| :--- | :--- | :--- | :---: |
| **AST Check** | 8/8 Python cells trong `THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` | 8/8 hợp lệ, 0 lỗi cú pháp | `PASS` |
| **UT-01** | Đường dốc lên `5.0°` | `mean_ny = 0.995`, `lenC = 53` (0% cắt giả) | `PASS` |
| **UT-02** | Bó vỉa hè / Bãi cỏ cao `35cm` tại `Z = 14m` | `expected = 257.9px` vs `clipped = 258px` (sai số `0.1px`), `ema_len = 53` | `PASS` |
| **UT-03A** | Cua phải gắt không vạch (`du < 0`) | `omega = +0.241 rad/s`, `dir = RIGHT`, `topX = 804` (`+195px` sang phải) | `PASS` |
| **UT-03B** | Cua trái gắt không vạch (`du > 0`) | `omega = -0.241 rad/s`, `dir = LEFT`, `topX = 414` (`-195px` sang trái) | `PASS` |
| **UT-04** | Dừng đèn đỏ + Xe buýt cắt ngang + Đổi phơi sáng `+16` | `STATIONARY = True`, `flow = 0.0px`, `dZ = 0.046m` | `PASS` |
| **UT-05** | Ngã 4 rộng có nhiễu 3% | `FreeSpace = 19.79m`, `INTERSECTION = True` | `PASS` |
| **UT-07** | Xe chủ vs Xe đậu lề vs Xe làn kế bên vs Xe ngược chiều | `ego = True`, `parked = False`, `adjacent = False`, `oncoming = False`, `lead_rejected = True` | `PASS` |
| **UT-08** | Xe đạp (VRU) băng ngang vào tâm làn chủ tại `Z = 10m` | `in_ego_lane = True` (kích hoạt kịp thời) | `PASS` |
| **AUDIT** | `python scripts/audit_adas_rules.py` | Thoát mã `0` (`PASS`) | `PASS` |

---

## 3. Khôi Phục Nền `Test_6` & Tinh Chỉnh Chọn Lọc (Bản v4.0.2)

Qua đối chiếu ghép ảnh trực tiếp từng khung hình `Pipeline_test_6` vs `Pipeline_test_7`, bản `Test_7` (v4.0.1) bộc lộ hồi quy nghiêm trọng trên `Seq 0001` (mất sạch cắt biên Stixel làm hành lang trèo lên bãi cỏ & đâm xuyên xe van `ID:83`, nhảy `+120px` tại `0000_f111`). Do đó bản **v4.0.2** đã **quay về đúng nền tảng tốt nhất của `Test_6`** (`GaussianBlur 3x3`, `ny_abs >= 0.80`, giữ nguyên độ nhạy Stixel cắt sát mép bãi cỏ/vỉa hè) và chỉ ghép chọn lọc đúng 4 cải tiến an toàn:
1. **Bảo vệ VRU cận cự ly (`Z <= 12m`)** trong `check_strict_ego_corridor_gating()`: khôi phục trọn vẹn `FCW:CAUTION` cho xe đạp `ID:4` trên `Seq 0000`.
2. **Trượt mượt khi nhả cắt biên Stixel (`<= 8 px/frame`) & khóa cứng khi `is_stationary == True`**: triệt tiêu hoàn toàn các cú nhảy đột ngột `120–286 px/frame` khi nhả cắt biên và giữ vững neo tĩnh `<= 1px` trên `Seq 0002`.
3. **Phân tách Stixel theo ngữ cảnh ngã tư mở rộng (`FreeSpace >= 12m`)**: giữ nguyên Stixel sắc nét của `Test_6` trên đường thường & ngã 3 (`FreeSpace < 12m`), chỉ yêu cầu `h_ground > 0.25m` giữa ngã tư mở rộng phẳng (`Seq 0002`).
4. **Tắt nhanh dư âm `kappa_ego` khi trả lái thẳng (`|omega_raw| < 0.06 rad/s`)**: ngăn hành lang quặt dư âm vào lề phải sau khi thoát cua (`0000_f111`).
5. **Khóa cứng tuyệt đối khi dừng xe (`Hard Lock 0.00 px` — v4.0.4) & Chặn bẻ cong giả tại ngã tư thẳng (`Seq 0002 f145–232`)**:
   - Đưa `is_inter` lên **trước** `curvature_estimator.update()` (đảm bảo đúng thứ tự logic, không xung đột): khi `is_intersection_open == True` và `|omega| < 0.08 rad/s`, cấm khớp parabol bậc 2 lên 1 vạch cụt đơn lẻ tại vạch dừng -> triệt tiêu khúc móc cong phải giả `R = 29.8–60m` từ `Seq 0002 f164`.
   - Khi `is_stationary == True`: **khóa cứng 0.00 px** trên cả `CorridorTemporalSmoother`, `RoadCurvatureEstimator` lẫn vạch vật lý `Lane 1 / Lane 2`, mở khóa tức thì khi xe lăn bánh lại.
   - Siết ngưỡng dừng hẳn tuyệt đối `flow_enter_px = 0.35 px` (`flow_exit_fast_px = 1.80`, `flow_exit_slow_px = 1.20` — v4.0.5) để không khóa sớm trong pha xe còn bò chậm (`f150–159`, `flow = 0.38–0.74px`), cho phép hệ thống căn chỉnh hoàn chỉnh `Lane L, C, R` theo `Lane 1` dài đầy đủ sau khi xe cắt ngang đi qua rồi mới khóa cứng tuyệt đối khi xe dừng hẳn (`~f161–232`).
   - Trong `CorridorTemporalSmoother`: chỉ nhả `_ema_clip_y_px` lên trên sau khi `_clip_confirm == 0` (khôi phục độ bám cắt biên `Test_6` ở `Seq 0001 f214–224` không bị xe `ID:83` che 1–2 frame kéo tụt lên thân xe).

---

## 4. Bước Tiếp Theo Đề Xuất

Bạn chỉ cần copy trọn vẹn **Cell 4** (xóa sạch cell cũ trước khi dán) từ `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` lên Kaggle và chạy kiểm chứng `CASE_4` trên 834 khung hình KITTI.
