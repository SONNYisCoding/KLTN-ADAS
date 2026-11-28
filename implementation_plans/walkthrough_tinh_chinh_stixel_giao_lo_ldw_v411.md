# Walkthrough Nghiệm thu v4.1.1 — Tinh chỉnh Stixel 1D, Bộ Nhận diện Giao lộ & Chống Báo giả LDW

> **Tệp mã nguồn đã cập nhật**: `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` (Cell 3 & Cell 4)  
> **Kế hoạch đối chiếu**: `/KLTN-ADAS/implementation_plans/implementation_plan_tinh_chinh_stixel_giao_lo_ldw_v411.md`

---

## 1. Tóm tắt 4 nhóm tinh chỉnh đã triển khai (Gộp theo thứ tự ưu tiên, không xung đột)

1. **Stixel 1D chống cắt cụt giữa mặt đường (`Cell 4`, `build_monocular_stixel_boundary`):**
   - Áp dụng đồng nhất điều kiện `is_static_obs = (~drivable_static) & (~obj_roi) & ((h_ground_roi > 0.20) | (ny_abs_roi < 0.70))`.
   - Loại bỏ cắt cụt giả trên vùng bóng râm/nhựa phẳng (`Seq 0001 f0167–f0173`, `h_ground < 0.12 m`), đồng thời giữ nguyên cắt biên sắc nét tại vỉa hè/bãi cỏ (`h_ground > 0.20 m`) và tường đứng (`ny_abs < 0.70`).
2. **Bộ nhận diện `INTERSECTION` chống báo giả (`Cell 4`, `ObjectMaskedRoadGeometryAnalyzer`):**
   - Nâng ngưỡng giao lộ lên `inter_thresh = 12.0 m` (xác nhận tức thì nếu `>= 15.0 m`, yêu cầu liên tiếp `>= 3` frames cho dải `12.0–15.0 m`).
   - Nâng `inter_release_thresh_m = 10.0 m`, giảm `inter_hold_frames = 4` và xóa bỏ hoàn toàn cơ chế tự nạp lại latch ở mức `6.5 m` (căn nguyên của `309/447` frames báo giả trên `Seq 0001` và `Seq 0000 f128–129`).
3. **Đo `meas_d` cận nắp capo (`Z <= 12 m`) & Ức chế LDW chuẩn ISO 17361:2019 (`Cell 3 & 4`):**
   - Chuyển `_estimate_bev_lane_offset_and_geometry()` sang tính `meas_d` bằng **trung vị hình học trên dải cận nắp capo (`Z <= 12.0 m`)**, bỏ `polyfit` trùng lặp khi đã có `curvature_info` (vừa chống văng `±0.95 m` ở `Seq 0001 f060` & `Seq 0000 f108`, vừa giảm độ trễ `Fus`).
   - Từ chối vạch đơn ảo nhảy sát tim đầu xe (`|X_near| < 0.70 m`, như `Seq 0000 f133`) và tự động chuyển LDW sang `STANDBY` trên phố hẹp không đủ 2 vạch vật lý (`is_narrow_street` hoặc `FreeSpace < 4.5 m`).
4. **Khóa co ngót xe đỗ trong giao lộ mở / cua gắt (`Cell 4`, `process_frame`):**
   - Chỉ bật `enable_clamp_3d` khi `(not is_inter) and (|kappa_ema| <= 0.04)`, xóa vết lõm trên biên `Lane L` quanh xe van đen `ID:83` tại `Seq 0001 f0216`.

---

## 2. Kết quả Xác thực & Kiểm toán Tĩnh
- **AST 8/8 Python Cells**: `PASS`.
- **Kiểm thử đơn vị `UT-01..UT-12`**: `12/12 PASS` (bao gồm `UT-12` xác thực trực tiếp cả 4 nhóm sửa đổi v4.1.1).
- **Kiểm toán quy tắc (`python scripts/audit_adas_rules.py`)**: `PASS` (thoát mã `0`).
