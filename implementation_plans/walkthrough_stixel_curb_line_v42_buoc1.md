# Walkthrough Nghiệm thu v4.2 Bước 1 — Khôi phục Stixel 1D & Ngoại suy Đường Vỉa hè qua Lối dốc

> **Tệp mã nguồn đã cập nhật**: `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` (chỉ sửa duy nhất `build_monocular_stixel_boundary`, `Cell 4`)  
> **Kế hoạch đối chiếu**: `/KLTN-ADAS/implementation_plans/implementation_plan_stixel_curb_line_va_virtual_lane2_v42.md`

---

## 1. Thay đổi cô lập duy nhất Bước 1 (`Cell 4`, `build_monocular_stixel_boundary`)
1. **Khôi phục độ nhạy Stixel gốc khi vào cua (`|omega| >= 0.06 rad/s`):**
   - Dùng `is_static_obs = (~drivable_static) & (~obj_roi)` (xóa điều kiện toàn cục `h_ground_roi > 0.20` vốn làm mất cắt biên `430 -> 0` trên `Seq 0001` của `Test_13`).
   - Khi đi thẳng trên đường rộng/ngã ba mở (`|omega| < 0.06` & `free_w_m >= 8.5 m`): áp dụng `h_ground_roi > 0.25 m` để giữ mặt nhựa phẳng (`Seq 0001 f0167–f0173`) không bị cắt cụt giữa đường.
2. **Ngoại suy Đường Vỉa hè 1D (`v_curb(c) = a * c + b`, 2-pass Inlier Robust Fit):**
   - Khi cả hai nửa trái (`0..40%`) và phải (`60..100%`) đều có đủ cột vỉa hè thực (`>= 6%` mỗi bên), khớp đường thẳng 2 lượt loại ngoại lai (`|resid| <= 12 px`).
   - **Đi thẳng (`|omega| < 0.06`):** Không ép đường vỉa hè ảo qua lối dốc ở giữa → hành lang đi thẳng lên dốc.
   - **Ôm cua (`|omega| >= 0.06`):** Ép `stixel_y_orig = max(stixel_y_orig, v_curb(c))` → bắc cầu qua khoảng trống lối dốc và lỗ hổng `obj_roi` (như xe van đen `ID:83` đậu kề vỉa hè), cắt hành lang cong chính xác ngay tại đường vỉa hè.

---

## 2. Kết quả Xác thực & Kiểm toán Tĩnh
- **AST 8/8 Python Cells**: `PASS`.
- **Kiểm thử đơn vị `UT-01..UT-13`**: `13/13 PASS` (bao gồm `UT-13` kiểm chứng trực tiếp ngã ba có lối dốc ở giữa: đi thẳng giữ đủ `53` hàng neo, cua trái cắt chính xác tại `y_foot_14`).
- **Kiểm toán quy tắc (`python scripts/audit_adas_rules.py`)**: `PASS` (thoát mã `0`).
