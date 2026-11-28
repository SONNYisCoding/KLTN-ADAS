# Kế hoạch Triển khai v4.1 — Hành lang Tham số Cung Đơn BEV & Ràng buộc Động học Ackermann

> **Tệp mục tiêu**: `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` (Cell 3 & Cell 4)  
> **Tiền đề thực nghiệm**: Kiểm toán 834 frames của `Pipeline_test_11` cho thấy 460/834 frames (55.2%) có điểm uốn chữ S trên `Lane C` và 108/834 frames (12.9%) có bán kính cục bộ sát nắp capo `R_hood < 5.5 m` (điển hình `Seq 0002 f159–f232` đạt `R_hood = 4.29 m`), cùng 27 lần nhảy ngang `> 15 px` khi chuyển mode `2 <-> 1 <-> 0` vạch.

---

## 1. Hợp đồng Vật lý & Hình học Bắt buộc

1. **Giới hạn bán kính cong tối thiểu Ackermann**: `R_min = 6.0 m` (`|kappa| <= 1 / 6.0 ≈ 0.166667 m^-1`).
2. **Neo gốc tại tâm đầu xe chủ (`c0 = 0.0 m`)**: Tim hành lang `Lane C` luôn xuất phát tại đúng giữa đầu xe (`X_C(Z_hood) = 0.0 m`), phản ánh quỹ đạo thực của xe chủ; độ lệch làn `d_stable` được ước lượng độc lập trong không gian BEV cho bộ phán quyết LDW (ISO 17361:2019).
3. **Phương trình Cung Đơn BEV (0 điểm uốn chữ S)**:
   - `X_C(Z) = c0 + c1 * (Z - Z_hood) + 0.5 * kappa * (Z - Z_hood)^2` với `c0 = 0.0 m`
   - `X_L(Z) = X_C(Z) - W_safe / 2`, `X_R(Z) = X_C(Z) + W_safe / 2` (`W_safe = 2.20 m`)
   - Chiếu phối cảnh Pinhole `u(y) = c_u + f_u * X(Z(y)) / Z(y)` xuống toàn bộ 53 hàng neo (`y = 215..375 px`).

---

## 2. Lộ trình Triển khai Theo Giai đoạn (Tránh Xung đột & Trùng lặp)

### Giai đoạn 1 — Chuẩn hóa Gốc BEV, `R_min = 6.0 m` & Dựng `Lane C/L/R` Tham số Cung Đơn
- **Cell 3 (`build_five_lane_system`)**:
  - Xóa bỏ `_interp_and_extrapolate_lane_x()` (loại bỏ kẹp phẳng `np.interp` ở mép dưới gây ngoặc `+7..+10 px`) và xóa bỏ phép kéo phi tuyến `d_ref_hood * sc_vec^1.15`.
  - Bổ sung hàm trợ giúp `_estimate_bev_lane_offset_and_geometry()` cắt nhiễu mép dưới (`y_norm <= 0.94`), chiếu lên BEV `(dZ = Z - Z_hood, X)` để tính `meas_d` (LDW) độc lập và `(c1, kappa)` khi chạy chế độ baseline.
  - Dựng `Lane C, L, R` hoàn toàn bằng phép chiếu tham số cung đơn BEV với `c0 = 0.0 m`, `|kappa| <= 1/6.0`, đồng thời xuất `corridor_params` (`c0_m`, `c1_rad`, `kappa_m_inv`, `r_min_m`) cho tầng lọc thời gian.
- **Cell 4 (`RoadCurvatureEstimator`, `EgoMotionVisualOdometry`, `MasterIntegratedPipeline`)**:
  - Đồng bộ `min_radius_m = 6.0` (`|kappa| <= 1/6.0`) trên cả `RoadCurvatureEstimator` và `EgoMotionVisualOdometry`.
  - Cắt nhiễu mép dưới `y_norm <= 0.94` trong `RoadCurvatureEstimator._project_pts_to_bev()` và khớp đa thức theo tọa độ dịch gốc `dZ = Z - Z_hood` để `c1` là tiếp tuyến chính xác tại nắp capo.
  - Trong `straight_intersection_guard` (`is_intersection_open` & `|omega| < 0.08`): giữ `kappa_raw = 0.0` (chống bẻ cong giả) nhưng cho phép ước lượng góc hướng thẳng bậc 1 `c1` khi có vạch dài (`>= 12` điểm) để hành lang song song mượt với `Lane 1`.

### Giai đoạn 2 — Lọc Thời gian trong Không gian 3 Tham số `(c0, c1, kappa)` (Lượt tiếp theo)
- Chuyển `CorridorTemporalSmoother` từ làm mượt 53 cột pixel rời rạc sang lọc EMA + Rate Limiter trực tiếp trên 3 tham số `(c0=0.0, c1, kappa)`, giữ nguyên Hard Lock `0.000 px` khi đứng yên và bộ cắt biên Monocular Stixel 1D.

### Giai đoạn 3 — Đường bao Co ngót Mượt cho Xe Đỗ Lề Đường (Lượt sau Giai đoạn 2)
- Chuyển `clamp_safety_corridor_with_parked_obstacles()` sang đường bao co ngót mượt theo `Z` thay vì cắt bậc thang vuông góc.

---

## 3. Tiêu chí Nghiệm thu Giai đoạn 1
1. `ast.parse()` hợp lệ 8/8 cells của `THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md`.
2. Toàn bộ bộ kiểm thử `UT-01..UT-08` + `UT-04B` + **`UT-09` (Parametric BEV Corridor: `c0 == 0.0 m`, 0 điểm uốn chữ S, `R_hood >= 6.0 m` ngay cả khi `Lane 1` có nhiễu ngoặc mép dưới)** PASS 100%.
3. `python scripts/audit_adas_rules.py` thoát mã `0` (`PASS`).
