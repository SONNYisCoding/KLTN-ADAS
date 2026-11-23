# BÁO CÁO NGHIỆM THU: CHỐNG RUNG HỆ 5 LÀN & TINH CHỈNH MASTER PIPELINE V3.1

> **Kế hoạch đối chiếu**: `/KLTN-ADAS/implementation_plans/implementation_plan_chong_rung_he_5_lan_va_tinh_chinh_master_v3.md`  
> **Tài liệu đã cập nhật**: `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md`  
> **Trạng thái kiểm toán**: `PASS` (Mã thoát `0` từ `scripts/audit_adas_rules.py`).

---

## 1. Tóm Tắt 4 Tinh Chỉnh Đã Áp Dụng

1. **Chống rung & khử nhảy múa Hệ 5 Làn (Cell 3 & Cell 4)**:
   - Bổ sung lớp **`CorridorTemporalSmoother`** áp dụng ngay sau `build_five_lane_system()` trong nhánh `synergistic_v3` (`CASE_3, CASE_4`):
     * Làm mượt không gian 1D (cửa sổ 7 điểm) xóa sạch các bậc răng cưa trên `Lane L, Lane C, Lane R` sau bước co ngót hành lang.
     * Làm mượt thời gian EMA (`alpha = 0.28`) kết hợp khóa tốc độ dịch chuyển ngang tối đa **`max_step_px = 15.0 px/frame`** — khống chế hoàn toàn hiện tượng nhảy ngang 183–445 px khi UFLDv2 chuyển trạng thái (`ModeFlip`).
     * Tự động reset trong `reset_sequence_state()` khi chuyển đổi chuỗi `0000 / 0001 / 0002`.
   - Hạ `alpha_temporal` trong `clean_and_filter_physical_lane()` từ `0.75` xuống `0.45` kèm làm mượt không gian 5 điểm trên vạch vật lý `Lane 1 / Lane 2`.

2. **Tự hiệu chuẩn góc chúi (Pitch) cho `FreeSpace` & chặn bó vỉa thấp (Cell 1 & Cell 4)**:
   - Hạ `curb_elevation_thresh_m` từ `0.18 m` xuống `0.14 m`.
   - Trong `ObjectMaskedRoadGeometryAnalyzer.analyze()`: tính cao độ tham chiếu mặt đường ngay trước mũi xe `h_ref` để tự bù góc chúi camera, và quét dải trung tâm `±15 px` quanh `mid_u` thay vì 1 pixel đơn lẻ -> khắc phục lỗi `FreeSpace` kẹt cứng `3.5 m` ở `Seq 0002`.

3. **Chặn cờ `NARROW` bật nhầm giữa ngã tư rộng (Cell 3)**:
   - Trong `clamp_safety_corridor_with_parked_obstacles()`: bổ sung điều kiện lọc khoảng cách ngang 3D `abs(lateral_x_m) <= 3.8 m` để loại bỏ các phương tiện ở làn rất xa khỏi nhóm xe đỗ sát lề đường.

4. **Nâng cấp độ sắc nét nhãn BBox trên Video HUD (Cell 5 — Pha 2)**:
   - Vẽ hộp nền tối `(18, 22, 30)` sau chữ nhãn, hiển thị đầy đủ `ID class Zm TTC [EGO]` cho xe trong làn chủ và rút gọn `ID:xx Zm` cho xe ngoài làn để triệt tiêu tình trạng chồng đè chữ trên nền sáng.

---

## 2. Kết Quả Kiểm Chứng Tĩnh & Kiểm Toán

| Hạng mục | Kết quả |
| :--- | :--- |
| **Python AST (8/8 Cells)** | **8/8 PASS** |
| **Biến/hàm chưa định nghĩa (Cross-cell Static Analysis)** | **0 lỗi (`Undefined: []`)** |
| **Kiểm toán quy tắc (`python scripts/audit_adas_rules.py`)** | **PASS (Mã thoát 0)** |
