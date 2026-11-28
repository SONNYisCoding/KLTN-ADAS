# Báo cáo Nghiệm thu v4.4 — Đường Tiệm cận `Virtual_Lane_2` từ Bản đồ Độ sâu, Co ngót Hành lang An toàn & Khôi phục Ổn định 834 Frames

> **Tệp mã nguồn cập nhật**: `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` (Cell 1, Cell 3, Cell 4, Cell 5)  
> **Bộ kiểm thử hồi quy cục bộ**: `/KLTN-ADAS/scripts/offline_replay_benchmark.py`  
> **Kế hoạch đối chiếu**: `/KLTN-ADAS/implementation_plans/implementation_plan_depth_virtual_lane2_v44.md`

---

## 1. Tóm tắt Các Hạng mục Đã Thực hiện

1. **Khôi phục nền tảng ổn định của `Pipeline_test_14` và giữ có chọn lọc cải tiến của `Pipeline_test_15`:**
   - Gỡ bỏ `build_virtual_lane2_from_objects()` (dựng từ BBox xe đậu) và ngắt `Virtual_Lane_2` khỏi bộ ước lượng độ cong toàn cục `RoadCurvatureEstimator.update()`, chấm dứt lỗi uốn cong giả trên đường thẳng (`Seq 0001 f132–f135`) và bước nhảy ngang `+84 px` tại `f136`.
   - Điều kiện hóa bộ lọc độ cao mặt đường theo tốc độ góc yaw (`|omega_rad_s| < 0.14 rad/s`):
     * Khi đi thẳng hoặc dừng chờ (`|omega_rad_s| < 0.14`): giữ ràng buộc bất đối xứng `(h_ground_roi <= tol_roi) & (h_ground_roi >= -0.85)` để không cắt cụt mặt đường có bóng cây (`Seq 0001 f005–f012, f060`, `Seq 0002 f001–f011`) và nhận diện đúng giao lộ rộng khi dừng chờ (`Seq 0001 f410–f435`).
     * Khi ôm cua (`|omega_rad_s| >= 0.14`): khôi phục ràng buộc đối xứng `|h_ground_roi| <= tol_roi` của `Pipeline_test_14`, khôi phục biên cắt vỉa hè khi cua trái (`Seq 0001 f218–f234`) và triệt tiêu dao động `y_top` trên `Seq 0000 f111–f118`.

2. **Xây dựng `Virtual_Lane_2` từ Bản đồ Độ sâu Đơn mục (`build_virtual_lane2_from_depth`, Cell 3):**
   - Chỉ kích hoạt khi `is_intersection_open == False` và vạch `Lane 2` từ UFLDv2 chưa đủ `2/3` dải neo (`< 35/53` điểm). Tại ngã ba và ngã tư mở, `Virtual_Lane_2` tự động tắt để hệ thống dẫn hướng theo Visual Odometry / bán kính vòng cua.
   - Tách ranh giới giữa mặt đường phẳng và vật cản nhô cao dương bên phải (`h_ground_roi > h_obs_thr` kết hợp chiếu chân tiếp đất của mặt đứng cho xe đậu gần / cọc tiêu), loại trừ xe dẫn đầu nằm trong tim làn chủ.
   - Khớp parabol tiệm cận biên trong theo tọa độ bám hướng đường $X_{\text{VL2}}(\Delta Z) = X_C(\Delta Z) + d_0 + d_1 \Delta Z + \frac{1}{2}\Delta\kappa \Delta Z^2$ bằng hồi quy trọng số bất đối xứng (Asymmetric IRLS, $|d_1| \le 0.035$, $|\Delta\kappa| \le 0.004$) kèm lọc mượt EMA theo thời gian, giúp đường `Virtual_Lane_2` bám dọc mép trong dãy xe đậu/bó vỉa mà không vắt chéo qua tâm đường ở xa.

3. **Co ngót Hành lang An toàn & Cảnh báo Xâm phạm Biên phải (Cell 3 & Cell 4):**
   - Áp dụng bề rộng an toàn tối thiểu $W_{\min} = W_{\text{ego}} + 2 m_{\text{safe}} = 1.82 + 2 \times 0.19 = 2.20\text{ m}$ và khoảng đệm mặt vật cản $0.25\text{ m}$.
   - Co biên phải `Lane R` theo giới hạn trong của `Virtual_Lane_2`, **không tự ý dịch biên trái `Lane L` sang trái** khi đường hẹp. Khi vật cản phải xâm phạm vùng an toàn cận cảnh ($Z \in [4.2\text{ m}, 12.5\text{ m}]$), kích hoạt cờ `vl2_encroachment` và phát cảnh báo `WARNING_RIGHT`.
   - Khôi phục độ sẵn sàng hoạt động (`SAFE`) cho LDW khi có vạch hoàn chỉnh hoặc có `Virtual_Lane_2` giám sát biên phải, khắc phục tình trạng `STANDBY` quá mức (`86.6%–98.7%`) của `Pipeline_test_15`.

4. **Hiển thị trực quan `Virtual_Lane_2` trên HUD (Cell 5 & `offline_replay_benchmark.py`):**
   - Vẽ trực tiếp đường `Virtual_Lane_2` (màu tím Magenta `(255, 0, 255)` khi an toàn, chuyển sang Đỏ-Cam `(0, 50, 255)` kèm nhãn `VL2-WARN` khi xâm phạm biên phải) và hiển thị thẻ `| VL2` trên hộp trạng thái HUD.

---

## 2. Bảng Đối chiếu Định lượng trên 834 Khung hình KITTI Thực tế

| Chỉ số kiểm chứng (834 frames KITTI) | `Pipeline_test_14` | `Pipeline_test_15` (`v4.3`) | **`v4.4` (Offline Replay)** |
| :--- | :---: | :---: | :---: |
| **`Seq 0001 f132–f135` Bán kính cong `R` (đường thẳng)** | `53.9..2000.0 m` | `30.1..38.0 m` (cong giả) | **`125.2..441.5 m` (thẳng)** |
| **`Seq 0001` Bước nhảy đỉnh tối đa / trung bình (`px`)** | `48 / 3.19 px` | `84 / 4.18 px` (giật tại `f136`) | **`48 / 3.02 px`** |
| **`Seq 0002` Bước nhảy đỉnh tối đa / trung bình (`px`)** | `26 / 1.13 px` | `13 / 1.09 px` | **`12 / 1.10 px`** |
| **`Seq 0001 f218–f234` Cua trái (`y_top` / `cx_top`)** | `289..332` / `485..563` | `261..295` / `368..480` (lấn làn) | **`289..332` / `485..563`** |
| **`Seq 0001 f005–f012` & `f060` Bóng cây (`y_top`)** | `255..301 px` (cắt sớm) | `215..215 px` | **`215..215 px`** |
| **`Seq 0001 f410–f435` Dừng ngã tư (`R` / `cx_top`)** | Uốn chữ S (`cx_top` lệch) | `2000.0 m` / `610 px` | **`2000.0 m` / `610 px`** |
| **`Seq 0002 f001–f011` Bóng cây (`y_top`)** | `240..276 px` | `215..215 px` | **`215..215 px`** |
| **`Seq 0002 f160–f232` Trôi dạt khi dừng đèn đỏ** | `0.000 px` | `0.000 px` | **`0.000 px`** |
| **`Virtual_Lane_2` kích hoạt (`0000 / 0001 / 0002`)** | `0 / 0 / 0` | `13 / 52 / 0` (từ BBox) | **`85 / 196 / 8` (từ Depth)** |
| **`Virtual_Lane_2` rò rỉ trong giao lộ (`INTER == True`)** | `0` | `0` | **`0`** |
| **LDW `SAFE` hoạt động (`0000 / 0001 / 0002`)** | `27 / 131 / 87` | `2 / 59 / 87` (mù ~90%) | **`80 / 243 / 87`** |
| **LDW Cảnh báo (`0000 / 0001 / 0002`)** | `24 / 79 / 0` | `0 / 1 / 0` | **`2 / 0 / 0`** |
| **FCW (`CAUTION / CRITICAL` trên `Seq 0000`)** | `23 / 0` | `23 / 0` | **`23 / 0`** |
| **Vi phạm hình học (`R_hood < 6.0 m` / `true_S`)** | `0 / 0` | `0 / 0` | **`0 / 0`** |

---

## 3. Xác thực Cú pháp & Kiểm toán Quy tắc
- **Kiểm tra cú pháp AST (`8/8` Python cells)**: `PASS`.
- **Kiểm chứng trực quan trên ảnh xuất thực tế**: Đường `Virtual_Lane_2` màu tím bám dọc mép trong dãy xe đậu và bó vỉa phải (`0000_f0112`, `0000_f0148`, `0001_f0006`, `0001_f0104`, `0001_f0133`), tự động ngắt sạch tại ngã ba và ngã tư mở (`0001_f0170`, `0001_f0228`, `0001_f0415`).
- **Kiểm toán quy tắc tĩnh (`python scripts/audit_adas_rules.py`)**: `PASS` (thoát mã `0`).
