# Walkthrough Nghiệm thu v4.1 — Hành lang Tham số Cung Đơn BEV & Ràng buộc Ackermann (3 Giai đoạn)

> **Tệp mã nguồn đã cập nhật**: `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` (Cell 3 & Cell 4)  
> **Kế hoạch đối chiếu**: `/KLTN-ADAS/implementation_plans/implementation_plan_hanh_lang_tham_so_bev_ackermann_v41.md`

---

## 1. Căn nguyên đã xử lý (từ Kiểm toán 834 frames `Pipeline_test_11`)
- Trước v4.1, kiểm toán định lượng trên toàn bộ 834 frames của `Pipeline_test_11` ghi nhận:
  - **460 / 834 frames (55.2%)** xuất hiện điểm uốn chữ S trên `Lane C`.
  - **108 / 834 frames (12.9%)** có bán kính cong cục bộ sát nắp capo `R_hood < 5.5 m` (điển hình `Seq 0002 f159–f232` bị kẹt `R_hood = 4.29 m` do `np.interp` kẹp phẳng mép dưới cộng với `w_half_vec` phình to và phép kéo phi tuyến `d_ref_hood * sc_vec^1.15`).
  - **27 lần** bay nhảy ngang `> 15 px` (max `35.0 px`) khi UFLDv2 chuyển trạng thái `2 <-> 1 <-> 0` vạch.

---

## 2. Tổng hợp các nâng cấp đã triển khai (Không trùng lặp, Không xung đột)

### Giai đoạn 1 — Chuẩn hóa Gốc BEV, `R_min = 6.0 m` & Dựng `Lane C/L/R` Tham số Cung Đơn
- **Xóa bỏ hoàn toàn** `_interp_and_extrapolate_lane_x()` và phép kéo `d_ref_hood * sc_vec^1.15` trong `Cell 3`.
- **Tách biệt LDW và Hành lang**: `_estimate_bev_lane_offset_and_geometry()` cắt nhiễu mép dưới (`y_norm <= 0.94`), đo độc lập `meas_d` (LDW) trong không gian BEV.
- **Phương trình Cung Đơn BEV**: `build_five_lane_system()` dựng `Lane C, L, R` bằng phép chiếu Pinhole đồng nhất từ `X_C(Z) = 0.0 + c1 * (Z - Z_hood) + 0.5 * kappa * (Z - Z_hood)^2` với **`c0 = 0.0 m`** (luôn xuất phát tại đúng tâm nắp capo xe chủ) và **`|kappa| <= 1 / 6.0`** (`R_min = 6.0 m`).
- **Đồng bộ `RoadCurvatureEstimator` & `EgoMotionVisualOdometry` (`Cell 4`)**: đồng nhất `min_radius_m = 6.0`, cắt nhiễu mép dưới `y_norm <= 0.94`, khớp theo tọa độ dịch gốc `dZ = Z - Z_hood`, và giữ `straight_intersection_guard` với `kappa = 0.0` kèm hướng thẳng bậc 1 `c1` khi có vạch dài `>= 12` điểm.

### Giai đoạn 2 — Lọc Thời gian trong Không gian 3 Tham số `(c0 = 0.0, c1, kappa)`
- **Xóa bỏ hoàn toàn** bộ lọc tích chập 7 điểm & EMA 53 cột pixel 2D rời rạc trong `CorridorTemporalSmoother` (`Cell 4`).
- Chuyển sang lọc **EMA (`alpha = 0.28`) + Rate Limiter vật lý** (`|Δc1| <= 0.035 rad/frame`, `|Δkappa| <= 0.015 m^-1/frame`) trực tiếp trên `(0.0, c1, kappa)`, sau đó chiếu ngược Pinhole xuống đủ 53 hàng neo.
- Bảo toàn **Hard Lock `0.000 px`** khi `is_stationary == True`, bảo toàn EMA mượt phần co ngót biên xe đỗ `dl_s / dr_s`, và giữ nguyên bộ cắt biên **Monocular Stixel 1D**.

### Giai đoạn 3 — Đường bao Co ngót Mượt Raised-Cosine cho Xe Đỗ Lề Đường
- Nâng cấp `clamp_safety_corridor_with_parked_obstacles()` (`Cell 3`) từ cắt bậc thang vuông góc (`if p_ymin <= y <= p_ymax`) sang **đường bao Raised-Cosine mượt `C¹`** (`pad_y = 0.095`, ~36 px) kết hợp làm mượt 5 điểm trên biên độ đẩy vào trong `push_l / push_r`, đảm bảo 100% khoảng hở an toàn quanh thân xe đỗ mà không tạo vết khía góc vuông trên `Lane L / R`.

---

## 3. Kết quả Xác thực & Kiểm toán Tĩnh
- **Cú pháp AST**: `8/8` Python cells hợp lệ (`PASS`).
- **Kiểm thử đơn vị toàn diện (`UT-01..UT-11`)**: `11/11 PASS`, bao gồm:
  - `UT-09`: Vạch `Lane 1` ngoặc mép dưới (`Seq 0002 f159`) → `x_hood = 609 px (c_u = 610 px)`, `sign_flips = 0`, `R_min = 6.00 m >= 6.0 m`, `c0 = 0.0 m`.
  - `UT-10`: Nhảy mode đột ngột `(0, 0) -> (0.30, 0.15)` → giới hạn mượt `dc1 = 0.0350`, `dk = 0.0150`, `sign_flips = 0`.
  - `UT-11`: Xe đỗ lề đường ép vào `Lane R` → giữ nguyên biên độ đẩy `> 20 px` nhưng bước chuyển hàng-kề-hàng `<= 12 px` (xóa vết khía bậc thang).
- **Kiểm toán quy tắc (`python scripts/audit_adas_rules.py`)**: **`PASS` (thoát mã `0`)**.
