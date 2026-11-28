# Kế hoạch Triển khai v4.2 — Ngoại suy Đường Vỉa hè Stixel 1D & Phân cấp Biên phải `Lane 2` (Tách rời từng Bước)

> **Tệp mục tiêu**: `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` (Cell 3 & Cell 4)  
> **Nguyên tắc kỷ luật (rút kinh nghiệm `Pipeline_test_13`)**: Triển khai **từng chức năng 1 bước tách rời**, kiểm chứng thực nghiệm xong Bước 1 mới sang Bước 2, tuyệt đối không gộp gây hồi quy dây chuyền.

---

## 1. Kiến trúc Tổng thể Đã Thống nhất (3 Bước Tách Rời)

1. **Bước 1 (Triển khai trong lượt này — Chỉ sửa `build_monocular_stixel_boundary`, `Cell 4`):**
   - Khôi phục độ nhạy Stixel gốc `~drivable_static` khi vào cua (`|omega| >= 0.06 rad/s`), chấm dứt ngay lỗi hồi quy `clip = 0/447` trên `Seq 0001` của `Test_13`.
   - Khi đi thẳng trên đường rộng/ngã ba mở (`free_w_m >= 8.5 m` & `|omega| < 0.06`), áp dụng `h_ground_roi > 0.25 m` để không cắt cụt mặt đường phẳng có bóng râm (`Seq 0001 f0167–f0173`).
   - Bổ sung **Ngoại suy Đường Vỉa hè 1D (`v_curb(c) = a * c + b`, 2-pass Inlier Robust Fit)** nối vỉa hè trái–phải băng qua lối dốc / lỗ hổng `obj_roi`:
     * **Trường hợp (a) — Đi thẳng (`|omega| < 0.06 rad/s`):** Không ép đường vỉa hè ảo qua lối dốc ở giữa → hành lang đi thẳng lên dốc tự nhiên.
     * **Trường hợp (b) — Ôm cua (`|omega| >= 0.06 rad/s`):** Ép cắt hành lang tại `max(stixel_y_orig, v_curb(c))` → kể cả khi có lỗ hổng lối dốc hay xe đậu kề vỉa hè che khuất (`ID:83`), hành lang vẫn dừng chính xác ngay tại mép vỉa hè.

2. **Bước 2 (Triển khai sau khi Bước 1 đạt thực nghiệm Kaggle):**
   - Phân cấp ưu tiên biên phải theo Luật Giao thông đi bên phải (Right-Edge-First Hierarchy):
     * Mức 1: `Lane 2` vật lý rõ ràng (`>= 2/3` số điểm neo liên tục).
     * Mức 2: `Virtual_Lane_2` dựng từ chuỗi object đậu lề phải (chỉ áp dụng trên đường thường, KHÔNG áp dụng khi ở ngã ba / ngã tư mở).
     * Mức 3 (Ngã ba / Ngã tư mở hoặc khi bên phải trống hoàn toàn): Dùng `Lane 1` (nếu có) kết hợp quỹ đạo Visual Odometry (`omega / kappa_ego`).

3. **Bước 3 (Triển khai sau khi Bước 2 đạt thực nghiệm Kaggle):**
   - Tinh chỉnh riêng ngưỡng cảnh báo LDW (`0.50 m -> 0.70 m`) cho đoạn `Seq 0001 f014–f039`.

---

## 2. Tiêu chí Nghiệm thu Bước 1
- `ast.parse()` hợp lệ `8/8` Python cells.
- Toàn bộ `UT-01..UT-12` + **`UT-13` (T-Junction Driveway Gap: đi thẳng không bị cắt cụt, cua trái bị cắt chính xác tại đường vỉa hè ngoại suy)** PASS 100%.
- `python scripts/audit_adas_rules.py` thoát mã `0` (`PASS`).
