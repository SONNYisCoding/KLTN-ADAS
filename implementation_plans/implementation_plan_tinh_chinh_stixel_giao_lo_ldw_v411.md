# Kế hoạch Triển khai v4.1.1 — Tinh chỉnh Stixel 1D, Bộ Nhận diện Giao lộ & Chống Báo giả LDW

> **Tệp mục tiêu**: `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` (Cell 3 & Cell 4)  
> **Cơ sở thực nghiệm**: Kiểm toán định lượng 834 frames + soi trực quan video `Pipeline_test_12` (`demo_master_case_4.mp4`, `pipeline_replay_frames.jsonl`, `per_frame_latency_case_4.csv`).

---

## 1. Phân tích Thực nghiệm từ `Pipeline_test_12` (834 frames)

### A. Các thành quả v4.1 đã đạt vững chắc (Giữ nguyên 100%)
- Bán kính nắp capo phi vật lý (`R_hood < 5.5 m` & `< 6.0 m`): **`118/834 -> 0/834`** (`0.0%`).
- Điểm uốn chữ S thực (`>= 2` lần đổi chiều `u(v)`): **`190/834 -> 0/834`** (`0.0%`).
- Ngã tư dừng đèn đỏ `Seq 0002 f153–f232`: thẳng mượt `R_hood = 77.5–468.2 m`, `S = 0`, neo đúng tâm nắp capo (`c0 = 0.0 m`), khóa cứng **`0.000 px`** suốt 73 frames `f160–f232`.
- Bảo vệ VRU / FCW (`Seq 0000 f031`): giữ nguyên `23/0` trên `Seq 0000`, `0/0` trên `Seq 0001` & `0002`.

### B. 4 nhóm lỗi thực tế phát hiện trong `Pipeline_test_12` & Căn nguyên
1. **Cắt cụt hành lang giữa mặt đường (`Seq 0001 f0167–f0173`, `y_top = 252–255 px`):**
   - Khi `FreeSpace` tụt tạm xuống `9.96–11.48 m` (`< 12.0 m`), nhánh `else` của `build_monocular_stixel_boundary()` bỏ qua điều kiện độ cao `h_ground_roi > 0.25 m`, khiến nhiễu pháp tuyến `|n_y|` trên vùng bóng râm mặt nhựa phẳng kích hoạt cắt biên Stixel và giữ biên suốt 4–5 frame tiếp theo.
2. **Báo giả `INTERSECTION` hàng loạt (`Seq 0001: 309/447`, `Seq 0000: 16/154`, điển hình `0001 f000–f010`, `0000 f128–129`):**
   - Không có debounce đầu vào (`inter_thresh = 9.5 m` chỉ cần 1 frame `11.9 m` tại `f000` đã chốt `_inter_latch = 10` frames).
   - Ngưỡng tự nạp lại latch `inter_release_thresh_m = 6.5 m` thấp hơn cả bề rộng phố 2 làn bình thường (`7.1–8.5 m`), khiến cờ `INTERSECTION` tự nuôi sống chính nó suốt hàng trăm frame.
3. **Báo giả `LDW: WARNING_LEFT / RIGHT` (`Seq 0000 f108, f133–153`; `Seq 0001: 19 -> 67 frames`, điển hình `0001 f060`):**
   - `_estimate_bev_lane_offset_and_geometry()` ngoại suy `meas_d = -c0_road` bằng đa thức bậc 2 trên dải `4..45 m`, làm văng `Offset` tới biên `±0.95 m` dù xe đi giữa 2 vạch (đồng thời gọi `polyfit` trùng lặp làm tăng `Fus` thêm `~1.5 ms`).
   - Trên phố hẹp không vạch sơn (`NARROW = True`, `FreeSpace = 2.2–2.7 m` tại `Seq 0000 f133–153`), UFLDv2 vẽ ảo 1 vạch đơn sát giữa đường (`x = 657 px`) hoặc mép xe đỗ nhưng hệ thống chưa đưa LDW về `STANDBY` theo ISO 17361:2019.
4. **Vết lõm nhẹ trên biên `Lane L` tại `Seq 0001 f0216`:**
   - `clamp_safety_corridor_with_parked_obstacles()` vẫn chạy trong giao lộ mở đang cua trái quanh xe van đen `ID:83`, hiểu nhầm `ID:83` là xe đỗ lề trái.

---

## 2. Phương án Triển khai Gộp Theo Thứ tự Ưu tiên (Không Xung đột)

Cả 4 nhóm sửa đổi tác động lên 4 tầng độc lập và tương hỗ nhau, triển khai gộp theo thứ tự ưu tiên:

1. **Ưu tiên 1 — Stixel 1D (`Cell 4`, `build_monocular_stixel_boundary`):**
   - Áp dụng đồng nhất điều kiện vật cản tĩnh có độ cao/dốc thực: `is_static_obs = (~drivable_static) & (~obj_roi) & ((h_ground_roi > 0.20) | (ny_abs_roi < 0.70))`.
   - Loại bỏ cắt cụt trên bóng râm/nhựa phẳng (`h_ground < 0.12 m`), đồng thời bảo toàn 100% cắt biên tại vỉa hè/bãi cỏ (`h_ground > 0.20 m`) và tường đứng (`ny_abs < 0.70`).
2. **Ưu tiên 2 — Bộ nhận diện Giao lộ (`Cell 4`, `ObjectMaskedRoadGeometryAnalyzer`):**
   - Nâng ngưỡng giao lộ lên `inter_thresh = 12.0 m`; xác nhận tức thì nếu `free_w_m >= 15.0 m` (ngã tư rộng thực sự), còn dải `12.0–15.0 m` yêu cầu liên tiếp `>= 3` frames (`_inter_enter_count >= 3`).
   - Nâng `inter_release_thresh_m = 10.0 m`, giảm `inter_hold_frames = 4` và **xóa cơ chế tự nạp lại latch dưới `10.0 m`**.
3. **Ưu tiên 3 — Chuẩn hóa `meas_d` LDW cận nắp capo & Ức chế ISO 17361:2019 (`Cell 3 & 4`):**
   - Tính `meas_d` bằng trung vị hình học trên dải cận nắp capo (`Z <= 12.0 m`, đã cắt nhiễu mép dưới `y_norm <= 0.94`), tắt `polyfit` trùng lặp khi `curvature_info is not None`.
   - Với vạch đơn lẻ, từ chối tính `meas_d` nếu vạch nhảy sát tim đầu xe (`|x_near| < 0.70 m`).
   - Trên đường hẹp (`is_narrow_street` hoặc `free_space_width_m < 4.5 m`) mà thiếu đồng thời cả 2 vạch vật lý (`v_l1 is None or v_l2 is None`), chuyển LDW sang `STANDBY`.
4. **Ưu tiên 4 — Khóa co ngót xe đỗ trong giao lộ / cua gắt (`Cell 4`, `process_frame`):**
   - Truyền `enable_clamp_3d=(not is_inter) and (abs(float(curve_info.get("kappa_ema", 0.0))) <= 0.04)`.

---

## 3. Tiêu chí Nghiệm thu
- `ast.parse()` hợp lệ `8/8` Python cells.
- Toàn bộ `UT-01..UT-11` + **`UT-12` (kiểm chứng trực tiếp cả 4 nhóm sửa đổi v4.1.1)** PASS 100%.
- `python scripts/audit_adas_rules.py` thoát mã `0` (`PASS`).
