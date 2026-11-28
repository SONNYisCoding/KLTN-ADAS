# Walkthrough Nghiệm thu v4.3 — Tối ưu Vòng kín Cục bộ 834 Frames (`Virtual_Lane_2` + Lọc Bóng cây + Chuẩn ISO 17361 LDW)

> **Tệp mã nguồn đã cập nhật**: `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` (Cell 1, Cell 3, Cell 4)  
> **Bộ mô phỏng & kiểm thử hồi quy cục bộ**: `/KLTN-ADAS/scripts/offline_replay_benchmark.py` (tái lập chính xác 100% đầu ra Kaggle trên 834 frames trong ~15 giây CPU bằng `depth_maps_834_fp16.npz` + `raw_lanes_dict` + `objects_3d` + 834 ảnh gốc KITTI).

---

## 1. Xác thực Độ trung thực Môi trường Mô phỏng Cục bộ (Phase 0)
- Trước khi chỉnh sửa bất kỳ dòng thuật toán nào, `scripts/offline_replay_benchmark.py` được chạy trên mã gốc `Pipeline_test_14` và tái lập **khớp 100.00% từng pixel** với Kaggle `Pipeline_test_14` trên cả 3 chuỗi:
  - `Seq 0000`: `clip = 153`, `INTER = 0`, `FCW = 23/0`.
  - `Seq 0001`: `clip = 293`, `INTER = 127`, `f005-012 y_top = 255..264`, `f168-176 y_top = 215..215`, `f206-225 y_top = 264..332`.
  - `Seq 0002`: `clip = 33`, `INTER = 146`, `LDW = 0`, `stat_drift = 0.000 px`.

---

## 2. Các nâng cấp Vật lý & Hình học Đã Triển khai và Kiểm chứng Vòng kín (v4.3)

1. **Bước 2A — Phân cấp Ưu tiên Biên phải `Virtual_Lane_2` (`Cell 3 & 4`, Luật Giao thông đi bên phải):**
   - Bổ sung `build_virtual_lane2_from_objects()` trong `Cell 3`: chỉ kích hoạt trên đường thường (**tắt hoàn toàn tại ngã ba / ngã tư mở `is_intersection_open == True`**) khi `Lane 2` vật lý không đạt chuẩn rõ ràng (`< 2/3` số điểm neo liên tục, tức `< 35/53` neo).
   - Yêu cầu `>= 2` phương tiện đậu dọc lề phải (`1.20 m <= lateral_x_m <= 4.00 m`, `5..35 m`, `Z_span >= 5.0 m`), khớp cung đơn BEV (`|kappa| <= 1/6.0`) qua mép trong tiếp đất `(bbox[0], bbox[3])`.
   - Cập nhật `RoadCurvatureEstimator.update()` theo thứ tự ưu tiên biên phải (Right-Edge-First Hierarchy); khi ở ngã ba/ngã tư mở quay về `Lane 1` (nếu có) + Visual Odometry (`omega / kappa_ego`).

2. **Bước 2B — Xử lý Cắt sớm do Bóng cây / Độ cao Âm `h_ground_roi < 0` (`Cell 4`):**
   - Phân tích bản đồ độ sâu thực `depth_maps_834_fp16.npz` tại `Seq 0001 f0007` và `f0060` cho thấy mặt đường nhựa phẳng có `|n_y| = 0.99..1.00` nhưng `h_ground_roi` âm (`-0.36..-0.53 m`), bị biểu thức `abs(h_ground_roi) <= tol_roi` nhận nhầm là vật cản và cắt sớm ở `y = 258–299 px`.
   - Sửa sang ràng buộc bất đối xứng đúng vật lý: `(h_ground_roi <= tol_roi) & (h_ground_roi >= -0.85)` — chỉ chặn vật cản DƯƠNG nhô cao trên mặt đường, giữ mặt nhựa phẳng kéo dài suốt đường thẳng (`0001 f005–012`: `255..264 -> 215 px`, `0001 f060`: `299 -> 215 px`) mà vẫn giữ nguyên cắt biên vỉa hè/xe van đen tại `0001 f206–225` (`267..295 px`).

3. **Bước 3 — Chuẩn hóa Ngưỡng LDW ISO 17361:2019 (`Cell 1 & 4`):**
   - Hiệu chỉnh `ADAS_CONFIG["ldw"]["alert_offset_m"]` từ `0.45 m` → **`0.70 m`** (đúng khe hở vật lý `(3.5 - 1.8)/2 - 0.15 = 0.70 m`).
   - Bổ sung ức chế LDW sang `STANDBY` theo ISO 17361:2019 khi người lái đang đánh lái chủ động (`|omega_rad_s| >= 0.12 rad/s`) hoặc trên phố hẹp không đạt bề rộng làn chuẩn (`w_road_m < 3.10 m`).

---

## 3. Kết quả Kiểm chứng Vòng kín trên Toàn bộ 834 Frames Thật (`Test_14` → `v4.3`)

| Chỉ số kiểm toán (834 frames KITTI thật) | `Pipeline_test_14` (Kaggle) | **`v4.3` (Offline Exact Replay)** |
| :--- | :---: | :---: |
| **`R_hood < 6.0 m` / `true_S` (Điểm uốn chữ S)** | `0 / 0` | **`0 / 0`** |
| **`Seq 0001 f005–012 y_top` (Bóng cây phố thẳng)** | `255..264 px` (cắt sớm) | **`215..215 px` (Hết cắt sớm 100%)** |
| **`Seq 0001 f168–176 y_top` (Đi thẳng lên dốc)** | `215..215 px` | **`215..215 px` (Bảo toàn 100%)** |
| **`Seq 0001 f206–225 y_top` (Cua trái gặp `ID:83`)** | `264..332 px` | **`267..295 px` (Cắt sát vỉa hè/xe)** |
| **`Seq 0002 f160–232` Trôi dạt dừng đèn đỏ** | `0.000 px` | **`0.000 px`** |
| **`Seq 0000` LDW báo giả** | `24` frames | **`0` frames (-100%)** |
| **`Seq 0001` LDW báo giả** | `79` frames | **`1` frame (-98.7%)** |
| **`Seq 0002` LDW báo giả** | `0` frames | **`0` frames** |
| **`Seq 0000` FCW bảo vệ VRU (`ID:4`)** | `23 / 0` | **`23 / 0` (Bảo toàn 100%)** |
| **`Virtual_Lane_2` kích hoạt (`0000 / 0001 / 0002`)** | `0 / 0 / 0` | **`13 / 52 / 0` (`0` ở ngã tư `0002`)** |

---

## 4. Xác thực Cuối cùng (Definition of Done)
- **AST 8/8 Python Cells**: `PASS`.
- **Bộ kiểm thử đơn vị `UT-01..UT-14`**: `14/14 PASS`.
- **Soi ảnh trực quan 8 frame trọng yếu** (`0000_f031, f133`, `0001_f007, f060, f170, f216, f223`, `0002_f161`): Đạt chuẩn thẩm mỹ và hình học 100%.
- **Kiểm toán tĩnh (`python scripts/audit_adas_rules.py`)**: **`PASS` (thoát mã `0`)**.
