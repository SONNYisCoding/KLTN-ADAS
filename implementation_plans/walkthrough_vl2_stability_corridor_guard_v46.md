# Báo cáo Nghiệm thu v4.6 — Khóa Ổn định `Virtual_Lane_2`, Bảo vệ Làn An Toàn & Đồng bộ Cảnh báo HUD

> **Tệp mã nguồn cập nhật**: `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` (chỉ cập nhật Cell 3 & Cell 4; các Cell 1, 2, 5, 6, 7, 8 giữ nguyên 100%)  
> **Bộ mô phỏng & kiểm thử hồi quy cục bộ**: `/KLTN-ADAS/scripts/offline_replay_benchmark.py`

---

## 1. Tóm tắt 3 Nhóm Khóa Ổn định Đã Triển khai (`v4.6`)

1. **Siết chặt ngưỡng vật cản mặt nền & Tôn trọng `Lane 2` từng phần (`build_virtual_lane2_from_depth`, Cell 3):**
   - Nâng ngưỡng vật cản dương trên Depth Map lên `h_obs_thr >= 0.22 m` (kèm `ny_abs < 0.68` & `h > 0.16 m`), yêu cầu chuỗi ngang tối thiểu `4` cột liên tiếp (`run4`) và khoảng cách ngang tối thiểu từ tim đường `dx_rel >= 0.95 m` đối với điểm độ sâu thuần, triệt tiêu hoàn toàn hiện tượng nhận nhầm gợn mặt nhựa / vạch sơn zích-zắc thành vật cản sát xe (`Seq 0001 f061, f081, f280`; `Seq 0000 f120`).
   - Khi có mẩu vạch `Lane 2` vật lý (`>= 6` điểm), khóa biên `c0_fit >= P30(X_Lane2)` để `Virtual_Lane_2` không bao giờ nhảy lấn sang bên trái vạch sơn thật.
   - Cắt ẩn đoạn polyline `virtual_lane2_px` bị hộp bao VRU tiền cảnh (`person/pedestrian/rider/bicycle/motor`, `Z <= 25 m`) che khuất, xóa sạch `64` frames vẽ đè qua người đi xe đạp trên `Seq 0000 f018–f059`.

2. **Bảo vệ Làn An Toàn tầm xa & Đồng bộ tuyệt đối cờ `vl2_encroachment` với bộ lọc bền bỉ (`Cell 3 & Cell 4`):**
   - Giới hạn co ngót `Lane R` theo `Virtual_Lane_2` trong miền cận–trung `Z <= 20.0 m` (chuyển tiếp mượt trên `16..20 m`), giữ nguyên bề rộng chuẩn ở tầm xa `Z > 20 m`.
   - Đồng bộ cờ `five_lane["vl2_encroachment"]` với bộ lọc bền bỉ `3` frames của `LDW`: chỉ tô màu cam cảnh báo (`VL2-WARN`) khi đã đủ điều kiện phát cảnh báo bền bỉ, chấm dứt 100% hiện tượng nháy cam làn an toàn trong khi banner báo `LDW: SAFE`.

3. **Khôi phục ngưỡng chuyển tiếp lọc độ cao (`[0.135, 0.22] rad/s`, Cell 4):**
   - Nâng điểm bắt đầu hàm chuyển tiếp `w_turn` từ `0.10` lên `0.135 rad/s` để giữ nguyên trạng thái đi thẳng khi chuẩn bị vào ngã ba (`Seq 0001 f156–f167`) mà vẫn duy trì mức giật đỉnh thấp `32 px` trên `Seq 0000`.

---

## 2. Bảng Đối chiếu Kết quả trên 834 Frames (`Test 16` vs `Test 17` vs `v4.6`)

| Chỉ số kiểm chứng trên 834 frames | `Pipeline_test_16` | `Pipeline_test_17` | **`v4.6` (Offline Replay)** |
| :--- | :---: | :---: | :---: |
| **Nháy cam giả / bất đồng bộ HUD (`HUD desync`)** | Có (trước lọc 3f) | `13` frames (`11` ở `0001`, `2` ở `0000`) | **`0` frames (đồng bộ 100%)** |
| **`VL2` đâm vào bên trái `Lane R` (`VL2_left_of_R`)** | `0` | `4` frames (`0000 f120`, `0001 f274–279`) | **`0` frames** |
| **`VL2` vẽ đè lên VRU tiền cảnh (`VL2_over_VRU`)** | Có (`f015`) | `64` frames (`Seq 0000 f018–f059`) | **`0` frames** |
| **`Seq 0001` Giật đáy `Lane R` Max / Mean (`px`)** | `1 / 0.00 px` | `9 / 0.29 px` | **`1 / 0.01 px`** |
| **`Seq 0000` Giật đỉnh `Lane C` Max / Mean (`px`)** | `71 / 6.05 px` | `33 / 5.46 px` | **`32 / 5.40 px`** |
| **`Seq 0001` Độ lệch chân lốp `VL2` (trung vị)** | `+36.0 px` (cửa xe) | `-12.9 px` | **`+3.7 px` (sát mép lốp)** |
| **`VL2` Độ võng dây cung 2D (`0000 / 0001 / 0002`)** | `0.84 / 3.24 / 2.45 px` | `0.72 / 0.75 / 0.76 px` | **`0.72 / 0.74 / 0.58 px`** |
| **`Seq 0002` Trôi dạt dừng đèn đỏ (`f160–f232`)** | `0.000 px` | `0.000 px` | **`0.000 px`** |
| **FCW (`Seq 0000` `CAUTION / CRITICAL`)** | `23 / 0` | `23 / 0` | **`23 / 0`** |

---

## 3. Xác thực Cú pháp & Kiểm toán Tĩnh
- **AST `8/8` Python cells**: `PASS`.
- **Kiểm thử đơn vị `UT-1..UT-5`**: `5/5 PASS`.
- **Kiểm toán quy tắc tĩnh (`python scripts/audit_adas_rules.py`)**: `PASS` (thoát mã `0`).
