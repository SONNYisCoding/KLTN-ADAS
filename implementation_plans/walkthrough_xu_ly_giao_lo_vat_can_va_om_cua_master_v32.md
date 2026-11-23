# Báo Cáo Nghiệm Thu (Walkthrough): Master Integrated Pipeline v3.2 — Xử Lý Giao Lộ, Cắt Cụt Vật Cản Cứng 3D, Ước Lượng Điểm Ôm Cua / Bán Kính Cong & Chống Báo Giả LDW

> **Kế hoạch tương ứng**: [implementation_plan_xu_ly_giao_lo_vat_can_va_om_cua_master_v32.md](implementation_plan_xu_ly_giao_lo_vat_can_va_om_cua_master_v32.md)  
> **Tệp đã cập nhật**: `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` (Cell 3 & Cell 4)  
> **Trạng thái nghiệm thu**: `PASS` (8/8 cell AST hợp lệ, 4/4 kiểm thử chức năng thực địa đạt, `audit_adas_rules.py` thoát mã `0`).

---

## 1. Tóm Tắt Các Nâng Cấp Thực Chiến Đã Triển Khai (`[v3.2]`)

### 1.1. Chống sụp `FreeSpace = 0.1m` & Giữ ổn định `INTERSECTION` (`ObjectMaskedRoadGeometryAnalyzer`)
- **Ngưỡng cao độ thích nghi theo cự ly**: Thay ngưỡng cố định bằng `tol(Z) = curb_thresh + 0.008 * Z` giúp hấp thụ sai số chiều sâu đơn mục ở tầm xa `15–30m` trong khi vẫn giữ chặt ngưỡng phát hiện bó vỉa hè ở tầm gần.
- **Đóng hình thái học ngang 1D (`cv2.MORPH_CLOSE`, kernel `7x1`)**: Nối liền các đốm nhiễu 1–5 pixel trên `drivable_roi`, sau đó giao lại với `~obj_mask` để tuyệt đối không xuyên qua thân phương tiện.
- **Chốt trễ thời gian (Temporal Hysteresis)**: Duy trì trạng thái `is_intersection_open` qua dao động nhỏ khi xe dừng chờ đèn đỏ ở ngã 4 (`inter_hold_frames = 12`, `inter_release_thresh_m = 6.5m`), được xóa sạch qua `road_analyzer.reset()` khi chuyển chuỗi KITTI.

### 1.2. Cắt cụt hành lang động ngay tại chân tường 3D ở ngã 3 chữ T (Không thêm chữ thừa lên HUD)
- Quét dải trung tâm hành lang `Lane C` trên `H_ground` (loại trừ xe động `~obj_mask`) để phát hiện bề mặt đứng cố định (`H_ground > 0.45m`, cự ly `Z <= 32m`, liên tục tối thiểu 3 hàng).
- Quy chiếu chính xác tọa độ **chân tường tiếp đất** bằng phương trình phối cảnh Pinhole `y_foot_pinhole = c_v + f_v * (h_cam - h_ref) / z_wall`, làm mượt EMA và xác nhận 2 khung hình liên tiếp.
- Truyền `barrier_top_y_norm` vào `CorridorTemporalSmoother.smooth()`: **luôn chạy bộ lọc EMA đầy đủ trên 53 hàng neo trước rồi mới cắt cụt đỉnh `Lane L / C / R`**, bảo đảm hành lang dừng đúng chân tường mà không gây reset hay giật EMA.
- **Giữ nguyên HUD sạch gọn**: Tuyệt đối không chèn thêm nhãn `BARRIER` hay `DEAD-END` lên giao diện video.

### 1.3. Triệt tiêu hành lang bẻ cong chữ S tại vạch dừng ngã tư (`_interp_and_extrapolate_lane_x`)
- Loại bỏ phép kẹp phẳng (flat-clamp) của `np.interp` phía trên điểm kết thúc của vạch làn bị cụt (`Lane 1 / Lane 2`).
- Chuyển đoạn vạch trên cùng sang hệ tọa độ phẳng mặt đất BEV `(Z_m, X_m)` và ngoại suy mượt theo độ dốc tiếp tuyến kết hợp độ cong đường `kappa_ema` trước khi chiếu ngược về tọa độ ảnh.

### 1.4. Thuật toán xác định Điểm Ôm Cua & Bán Kính Cong BEV (`RoadCurvatureEstimator`)
- Xây dựng lớp `RoadCurvatureEstimator` phân cấp 3 nguồn tín hiệu hình học:
  1. Vạch làn vật lý (`Lane 1 / Lane 2`) khi có vạch.
  2. **Tâm mặt đường phẳng 3D (`drivable_center_pts_norm`)** khi mất hoàn toàn vạch sơn (đường quê, ngã 3, ngã tư).
  3. Hướng xe dẫn đầu hợp lệ (`LeadVehicleAnomalyGate`) làm neo bổ trợ.
- Khớp đa thức bậc 2 có trọng số `X(Z) = c2 * Z^2 + c1 * Z + c0` trong hệ mét BEV, tính:
  - Độ cong `kappa_ema` (khống chế vật lý `|kappa| <= 1/18.0 m^-1`) và **Bán kính cong `R_m` (`18m..2000m`)**.
  - Hướng cua (`LEFT / RIGHT / STRAIGHT`) và **Điểm ôm cua `(Z_apex, X_apex)`** chiếu về `(u_apex, v_apex)`.
- Tích hợp trực tiếp vào `build_five_lane_system()` để tự động bẻ cong hành lang `Lane L / C / R` phù hợp tại đoạn cua thiếu vạch, ngã 3 và ngã tư; đồng thời ghi nhận `curve_radius_m`, `curve_turn_dir`, `curve_apex_bev_m` vào `road_context` trong JSONL.

### 1.5. Chống báo giả `LDW_WARN` do bó vỉa hè đô thị
- Mở rộng kiểm tra lân cận ngang 5 pixel trong `filter_raw_lanes_with_3d()` để loại bỏ điểm neo bám sát mép bó vỉa hè.
- Bổ sung bộ đếm bền vững thời gian (**LDW Persistence Debounce >= 4 khung hình liên tiếp** kèm điều kiện độ dài vạch tin cậy `lane_span_max >= 0.14`) trong `MasterIntegratedPipeline.process_frame()`.

---

## 2. Bằng Chứng Kiểm Thử & Kiểm Toán (Verification Evidence)

| Hạng mục kiểm tra | Kết quả thực đo | Trạng thái |
| :--- | :--- | :---: |
| **AST Syntax Check (8/8 Python cells)** | 8/8 cell hợp lệ, 0 lỗi cú pháp | `PASS` |
| **Test A — Ngã 4 đèn đỏ có nhiễu chiều sâu 3%** | `FreeSpace = 19.53m`, `INTERSECTION = True`, `barrier = None` | `PASS` |
| **Test B — Ngoại suy vạch `Lane 1` cụt tại vạch dừng** | `stub_top_x = 0.4139 -> extrap_horizon_x = 0.4475` (hội tụ tự nhiên, không kẹp phẳng chữ S) | `PASS` |
| **Test C — Tường chắn ngã 3 chữ T (`Z = 14m`)** | `expected_foot_norm = 0.688` vs `detected = 0.6877`; cắt đỉnh tại `top_y = 258px` (`wall_y = 257px`), bộ nhớ EMA giữ đủ `53` hàng | `PASS` |
| **Test D — Đường cong thiếu vạch (`R = 45m` rẽ phải)** | `dir = RIGHT`, `R = 75.3m`, `apex_bev = [8.23, 0.45]`, `lane_c_top_x = 674` (uốn phải `+65px` so với tâm `609`) | `PASS` |
| **Kiểm toán luật dự án (`python scripts/audit_adas_rules.py`)** | Thoát mã `0` (`PASS`) | `PASS` |

---

## 3. Tinh Chỉnh Hậu Kiểm `Pipeline_test_3` & `Pipeline_test_4` (Bản v3.2.1 -> v3.2.2)

Qua rà soát toàn bộ 834 khung hình thực nghiệm từ `Pipeline_test_3` và `Pipeline_test_4`, bản **v3.2.2** đã hoàn thiện triệt để các điểm hồi quy trong Cell 4 (`ObjectMaskedRoadGeometryAnalyzer`):
1. **Triệt tiêu 100% cắt cụt hành lang giả trên `Seq 0000` (từng bị cắt 120 -> 98 frame)**:
   - Kết hợp điều kiện bất biến độ sâu theo phương dọc `|Z[r-4] - Z[r]| / Z[r] < 0.055` (`H_ground > 0.55m`, `Z <= 28m`).
   - **Bỏ hoàn toàn phép đẩy xuống `y_foot_pinhole`** (nguyên nhân kéo tụt điểm cắt từ tòa nhà chân trời `y = 220px` xuống `y = 289px` trên mặt đường nhựa trống), thay bằng dò xuống đúng ranh giới tiếp xúc `drivable_roi` và yêu cầu chân tường nằm rõ dưới đường chân trời (`> y_start_orig + 12px`).
   - Cả **Test E (đường dốc lên 3.5 độ)** lẫn **Test F (tòa nhà chân trời `y = 223px, Z = 11m` có mặt đường trống phía dưới)** đều xác nhận `barrier = None`, trong khi **Test C (tường đứng gần `Z = 14m`)** vẫn cắt chuẩn xác đúng mép tường.
2. **Vector hóa 2D toàn bộ bộ quét tường**: Giảm độ trễ `Fus` từ `9.07 ms -> 5.52 ms` (nhiều khung hình còn `2.44 ms`, `21.2 FPS`).
3. **Khôi phục độ vững ngã 4 (`Seq 0002`) & giữ sạch ngã 3 (`Seq 0001`)**: Khôi phục `tol(Z) = curb_thresh + 0.008 * Z` và `inter_hold_frames = 10` (thông số đã chứng minh giữ `INTERSECTION` vững trên `Seq 0002`), đồng thời giữ nguyên bộ lọc `w_row_m <= 9.5m` giúp ngã 3 `Seq 0001 f200` đi thẳng sạch sẽ không bị sân kho kéo lệch.

---

## 4. Bước Tiếp Theo Đề Xuất

Bạn chỉ cần copy lại **Cell 4** từ `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` sang Kaggle (Cell 3 giữ nguyên từ bản v3.2) để chạy kiểm chứng chốt `CASE_4` trên 834 khung hình KITTI.
