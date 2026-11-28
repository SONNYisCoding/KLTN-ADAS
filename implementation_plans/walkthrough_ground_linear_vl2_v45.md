# Báo cáo Nghiệm thu v4.5 — Chuẩn hóa `Virtual_Lane_2` Tiếp giáp Mặt nền, Ưu tiên Tuyến tính Cực đại & Kết nối Tối đa Vật cản Phải

> **Tệp mã nguồn cập nhật**: `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` (chỉ cập nhật Cell 3 & Cell 4; các Cell 1, 2, 5, 6, 7, 8 giữ nguyên so với `Pipeline_test_16`)  
> **Bộ mô phỏng & kiểm thử hồi quy cục bộ**: `/KLTN-ADAS/scripts/offline_replay_benchmark.py`  
> **Kế hoạch đối chiếu**: `/KLTN-ADAS/implementation_plans/implementation_plan_ground_linear_vl2_v45.md`

---

## 1. Các Nâng cấp Hình học Đã Thực hiện (Không trùng lặp, không xung đột)

1. **Đồng nhất Phép chiếu Mặt nền Pinhole & Trích xuất Giao tuyến Chân Lốp (`build_virtual_lane2_from_depth`, Cell 3):**
   - Khắc phục căn nguyên toán học khiến đường `VL2` ở `Pipeline_test_16` bị leo lên cửa hông xe đậu (`+135 px` ở `Seq 0000`, `+36 px` ở `Seq 0001`): đồng nhất hệ quy chiếu mặt phẳng đất $Z_{\text{flat}}(y) = \frac{f_v H_{\text{cam}}}{y - c_{v,\text{eff}}}$ cho cả chiều thuận và chiều nghịch (bảo đảm sai số chiếu ngược `0.00 px` ngay tại mặt đường bất kể độ dốc dọc của phố).
   - Loại trừ 100% người đi bộ và xe hai bánh (`person, rider, bicycle, motor`) cùng phần thân trên của xe đậu khỏi mặt nạ quét độ sâu; kết hợp giao tuyến mặt nhựa `drivable_static` với tọa độ tiếp đất chân lốp trái của các phương tiện tĩnh bên phải.

2. **Ưu tiên Đường thẳng Tuyến tính Cực đại (`0` điểm uốn, độ võng 2D `< 1 px` khi đi thẳng):**
   - Khi xe đi thẳng hoặc chuyển hướng nhẹ (`|omega_rad_s| < 0.14 rad/s`), khóa $\kappa_{\text{VL2}} = 0.0$ ($R = \infty$), khớp phương trình bậc nhất $X_{\text{VL2}}(\Delta Z) = c_0 + c_1 \Delta Z$ bằng hồi quy trọng số bất đối xứng (Asymmetric IRLS) để nối thẳng qua tối đa các vật cản bên phải mà không bị phình vào khe trống giữa hai xe đậu.
   - Gỡ bỏ lệnh kẹp `np.maximum` từng phần tử gây gãy góc tại khúc cua phải (`Seq 0000 f105`), thay bằng ngắt liên thông tự nhiên trước góc khuất.

3. **Kết nối Tối đa Tầm xa (tới `38 m`) & Xóa bỏ Hụt chân Lơ lửng (`Cell 3 & Cell 4`):**
   - Tách `virtual_lane2_px` khỏi `clip_y_px` của Stixel tâm đường trong `CorridorTemporalSmoother.smooth`, chấm dứt hiện tượng cắt cụt thành mẩu ngắn `1.8 m` trên `Seq 0000`.
   - Kéo dài đường `Virtual_Lane_2` từ vật cản xa nhất thực tế (`z_max_h + 1.8 m`, tối đa `38 m`) xuống chạm sát **đáy khung hình (`y = 374 px`)** hoặc nội suy đúng điểm cắt **biên phải khung hình (`x = 1241 px`)**, đưa số khung hình lơ lửng chân đường từ `261` frames về **`0` frames**.

4. **Làm mượt Chuyển tiếp Lọc Độ cao theo Tốc độ Góc (`Cell 4`):**
   - Thay ngưỡng đóng/ngắt cứng tại `|omega| = 0.14 rad/s` bằng hàm chuyển tiếp tuyến tính liên tục trên `[0.10, 0.22] rad/s`, giảm bước nhảy đỉnh hành lang cực đại trên `Seq 0000` từ `71 px` xuống **`33 px`**.

---

## 2. Bảng Đối chiếu Định lượng trên 834 Khung hình KITTI (`Pipeline_test_16` vs `v4.5`)

| Chỉ số kiểm chứng trên 834 frames | `Pipeline_test_16` (`v4.4`) | **`v4.5` (Offline Replay)** |
| :--- | :---: | :---: |
| **Độ lệch ngang chân lốp `Seq 0000` (trung vị có dấu)** | `+135.0 px` (leo lên thùng/cửa xe) | **`+1.3 px` (bám sát mép lốp mặt nền)** |
| **Độ lệch ngang chân lốp `Seq 0001` (trung vị có dấu)** | `+36.0 px` (cắt qua hông xe) | **`-12.9 px` (nằm trên mặt nhựa sát lốp)** |
| **Số điểm uốn chữ S của `VL2` (`2D_inflect`)** | `0` | **`0`** |
| **Độ võng dây cung 2D `Seq 0001` (trung vị / P95)** | `3.24 px / 9.81 px` (`73` frames `>= 4 px`) | **`0.75 px / 0.98 px` (`0` frame thẳng bị cong, `2` frame thoát cua)** |
| **Độ võng dây cung 2D `Seq 0002` (trung vị / Max)** | `2.45 px / 2.98 px` | **`0.76 px / 0.92 px` (`0` frame `>= 4 px`)** |
| **Độ dài `VL2` trên `Seq 0000` (trung vị điểm / pixel / mét)** | `15 pts / 42 px / 1.8 m` | **`44 pts / 132 px / 9.6 m` (tăng `5.3x`)** |
| **Độ dài `VL2` trên `Seq 0001` (trung vị điểm / pixel / mét)** | `39 pts / 116 px / 13.6 m` | **`51 pts / 153 px / 15.2 m`** |
| **Số frame `VL2` kích hoạt (`0000 / 0001 / 0002`)** | `83 / 198 / 8` (`289` frames) | **`116 / 229 / 11` (`356` frames)** |
| **Số mẩu vụn `< 15 pts` (`Short stubs`)** | `41` frames (`38` ở `0000`, `3` ở `0001`) | **`0` frames (xóa sạch 100%)** |
| **Số frame lơ lửng chân đường (`Floating bottom`)** | `261` frames (`64` ở `0000`, `190` ở `0001`, `7` ở `0002`) | **`0` frames (chạm sát đáy/biên ảnh 100%)** |
| **`Seq 0000` Bước nhảy đỉnh `Lane C` Max / Mean (`px`)** | `71 / 6.05 px` | **`33 / 5.39 px` (giảm 53.5% biên độ giật)** |
| **`Seq 0001` Bước nhảy đỉnh `Lane C` Max / Mean (`px`)** | `48 / 2.91 px` | **`48 / 3.02 px`** |
| **`Seq 0002` Bước nhảy đỉnh `Lane C` Max / Mean (`px`)** | `12 / 1.11 px` (`0.000 px` đèn đỏ) | **`12 / 1.10 px` (`0.000 px` đèn đỏ)** |
| **LDW `SAFE` hoạt động (`0000 / 0001 / 0002`)** | `76 / 242 / 87` | **`98 / 241 / 87`** |
| **FCW (`Seq 0000` `CAUTION / CRITICAL`)** | `23 / 0` | **`23 / 0` (bảo toàn 100%)** |

---

## 3. Xác thực Cú pháp & Kiểm toán Tĩnh
- **Kiểm tra cú pháp AST (`8/8` Python cells)**: `PASS`.
- **Bộ kiểm thử đơn vị `UT-1..UT-5`**: `5/5 PASS`.
- **Kiểm toán quy tắc tĩnh (`python scripts/audit_adas_rules.py`)**: `PASS` (thoát mã `0`).
