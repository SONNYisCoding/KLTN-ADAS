# Báo Cáo Nghiệm Thu `v5.0` — Nhật Ký Phát Triển & Kiểm Chứng 7 Cổng G1–G7 Thuật Toán Clothoid + 3D VO Bù Pitch

> **Tệp mã nguồn triển khai**: `/KLTN-ADAS/scripts/clothoid_depth_vo.py`  
> **Bộ tạo chuẩn LiDAR & kiểm định đa chuỗi**: `/KLTN-ADAS/scripts/build_multiseq_lidar_gt.py`, `/KLTN-ADAS/scripts/eval_v4_multiseq.py`, `/KLTN-ADAS/scripts/eval_clothoid_vs_lidar_gt.py`  
> **Tài liệu đặc tả kỹ thuật đã cập nhật**: `/KLTN-ADAS/reference/THUAT_TOAN_DONG_HOC_CLOTHOID_DEPTH_3D.md` (Phần 7 & Phần 8)  
> **Quy tắc dự án đã bổ sung**: Nguyên tắc 6 trong `/KLTN-ADAS/AGENTS.md`

---

## 1. Nhật Ký Tiến Hóa Từng Bước Phát Triển Thuật Toán (`v3.0 → v5.0`)

| Giai Đoạn | Nội Dung Thực Hiện | Kết Quả Đo Được & Lỗi Phát Hiện | Quyết Định Xử Lý Bước Tiếp Theo |
| :---: | :--- | :--- | :--- |
| **Bước 1 (`v3.0 → v3.1`)** | Kiểm tra chuyển tiếp 3 khung thoát cua `f0232 → f0236 → f0245`; hồi quy OLS cho `s_exit`; bổ sung Nguyên tắc 6 vào `/KLTN-ADAS/AGENTS.md`. | Triệt tiêu đảo dấu phải→trái tại `f0232–f0236`, nhưng `v3.1` còn bước nhảy `6.40 m/f` tại `f0222 → f0223` và tỷ lệ trích xuất kênh trống 3D thấp (`~15%`). | Loại bỏ công thức phân đoạn theo `s_exit` chứa đạo hàm ở mẫu số; xây dựng bộ chuẩn LiDAR 3D đa chuỗi cho cả 3 chuỗi KITTI. |
| **Bước 2 (LiDAR GT & `v4.0`)** | Xây dựng `multiseq_lidar_gt.json` (`494` khung quỹ đạo trên `Seq 0000/0001/0002`, sai số `2.57–3.29 cm`); triển khai lưới Clothoid mũ `(k0, gamma)` + Ray-Ground 3D Free-Space (`v4.0`). | Đạt **3/7 cổng** (`G2, G4, G5 = 100%`). Phản biện trực tiếp ảnh và LiDAR GT chỉ ra **4 cổng chưa đạt**: `G1` (`2.50 m`), `G3` (`f0228 ADE = 2.22 m`), `G6` (`7.922 ms`), `G7` (`f0220, f0226, f0228, f0300`). | Truy nguyên nút cổ chai ở Tầng 1: phát hiện hiện tượng ngóc mũi xe `Camera Pitch Bounce` (`-1.8 → -2.0 deg/s`) làm sụp `v_VO` tới `52%` và rò rỉ độ sâu đơn mục tại `f0300`. |
| **Bước 3 (`v5.0` Tầng 1 3-DOF)** | Thử nghiệm `findEssentialMat` RANSAC 5 điểm (tốn `17.44 ms` khi nhiều ngoại lai) → chuyển sang giải **Far-Weighted 3-DOF Huber-IRLS `[v, ω_yaw, ω_pitch]`** + sửa dấu cột `ω_pitch` khớp `R_pit @ R_yaw` + bù Pitch 3D cho tốc độ mặt đường. | Vận tốc thoát cua phục hồi (`f0224–f0232: 4.08 → 5.02 m/s`); `ADE` cua thực tế `Seq 0001` giảm từ `1.492 m` (Base) xuống `0.37–0.45 m`. | Soi trực quan chuỗi ảnh phát hiện 2 lỗi còn sót: vết gãy móc đầu mút ở `f0215` (do kẹp hậu kỳ `xc` sau Fresnel) và `f0300` hơi liếm xe đỗ phải khi giảm xuống `stride=6, maxLevel=1`. |
| **Bước 4 (`v5.0` Tầng 3 Fresnel Thuần)** | Gỡ bỏ hoàn toàn kẹp hậu kỳ `xc`; thay bằng **khóa bước nhảy trong không gian tham số `(κ₀, γ)`** (chia đôi 6 bước với `max_dx18_step_m = 1.18 m`); khôi phục `stride=5, winSize=9, maxLevel=2` và tăng độ bền pha `EXITING` (`_reenter_count >= 3`). | Triệt tiêu hoàn toàn vết gãy mút `f0215` (`ADE = 0.25 m`); `f0226` giữ nguyên pha `EXITING`; `f0228` giảm `ADE` từ `2.22 m` xuống `0.40 m`; `f0300` tách hoàn toàn khỏi dãy xe đỗ phải (`X18 = +0.78 m`). | Kiểm tra hồ sơ CPU phát hiện `Planner` tốn `2.37 ms` do cấp phát mảng `float16` trong quét hộp bao và cắt che khuất. |
| **Bước 5 (`v5.0` Tối Ưu CPU & Nghiệm Thu)** | Chuyển quét hộp bao trong `_extract_ray_ground_corridor` sang chỉ số nguyên thuần Python và `_clip_projected` sang truy xuất vô hướng `.item(vd, ud)` (giữ nguyên 100% kết quả số học); soi toàn bộ 19 ảnh chuỗi chuyển tiếp và chạy kiểm toán quy tắc. | **Đạt 7/7 cổng cứng G1–G7** trên toàn bộ 834 khung hình với `CPU mean = 5.485 ms/frame` và `audit_adas_rules.py` thoát mã `0` (`PASS`). | Hoàn tất cập nhật đặc tả `/KLTN-ADAS/reference/THUAT_TOAN_DONG_HOC_CLOTHOID_DEPTH_3D.md` và bộ kế hoạch/báo cáo nhiệm vụ. |

---

## 2. Kết Quả Kiểm Chứng Thực Đo 7 Cổng Cứng G1–G7 Trên Toàn Bộ 834 Khung Hình

Nguồn đo thực nghiệm trực tiếp từ `/KLTN-ADAS/scripts/eval_v4_multiseq.py` và `/KLTN-ADAS/scripts/eval_clothoid_vs_lidar_gt.py` (100% nhân quả, không cắt xén khung hình):

| Cổng | Chỉ Số Kiểm Chứng & Ngưỡng Cứng | Baseline / `v4.0` | **`v5.0` Thực Đo (834 Khung)** | Kết Quả |
| :---: | :--- | :---: | :---: | :---: |
| **G1** | `Global Max \|ΔX_18m\|/f <= 1.80 m`, `p99 <= 1.20 m` | `v3.1: 6.40 m`; `v4.0: 2.50 / 1.68 m` | **`Max = 1.18 m`**, **`p99 = 1.17 m`**, `Mean = 0.157 m/f` (`0000: 1.18m`, `0001: 1.18m`, `0002: 1.16m`) | **ĐẠT** |
| **G2** | `0` lần đảo dấu ngang (`> 0.50 m`) & `0` lỗi `s_exit` | `v3.0`: đảo `2.3 m` | **`0` lần đảo dấu**, **`0` vi phạm đơn điệu `s_exit`** | **ĐẠT** |
| **G3** | `BEV ADE / FDE` vs LiDAR 3D GT (`2.57–3.29 cm`) | Base `0001_Act`: `1.492 / 2.893 m`; `v4.0 f0228`: `2.22 / 3.73 m`; Base `0000`: `1.652 / 3.710 m` | **`0001_Act (f0212–f0262, 42f)`**: **`0.453 / 0.861 m`** (`-69.6% / -70.2%`), `u_bot median = 12.6 px`; **`0000 (24f)`**: **`0.698 / 1.248 m`** (`-57.7% / -66.4%`); **`0001 Full (384f)`**: **`1.240 / 2.117 m`**; **`0002 (77f)`**: **`1.145 / 0.985 m`** | **ĐẠT** |
| **G4** | `C4 < 5.0%` (503 khung thẳng) & `C2 Exit Lag <= 1f` | Base `49.11% / 13f`; `v4.0: 4.97% / 0f` | **`C4 = 18 / 503 (3.58%)`**, **`C2 Exit Lag = 0 khung`** tại `f0245` | **ĐẠT** |
| **G5** | Tỷ lệ trích xuất kênh trống 3D Ray-Ground `> 90%` | `v3.1`: `~15%` | **`834 / 834 khung (100.0%)`** | **ĐẠT** |
| **G6** | `CPU Mean <= 6.0 ms/frame` trên 834 khung | `v4.0`: `7.922 ms` (`p95 = 12.33 ms`) | **`Mean = 5.485 ms/frame`** (`p95 = 8.377 ms`, giảm `30.8%`) | **ĐẠT** |
| **G7** | Soi trực quan 19 khung chuỗi chuyển tiếp (3 chuỗi) | `v4.0`: lỗi `f0220, f0226, f0228, f0300` | **`19 / 19 khung đạt chuẩn`** trên `Seq 0001` (`f0215..f0245, f0300`), `Seq 0000` (`f0020..f0130`) và `Seq 0002` (`f0040..f0200`) | **ĐẠT** |

---

## 3. Đối Chiếu Chi Tiết Chuỗi Thoát Cua `Seq 0001` (`v4.0` $\to$ `v5.0` vs LiDAR 3D GT)

| Khung | $v_{\text{GT}}$ (m/s) | $v_{\text{VO}}$ (`v4.0 → v5.0`) | $\omega_{\text{GT}} \to \omega_{\text{v5}}$ | $X_{18,\text{GT}}$ (m) | $X_{18}$ (`v4.0 → v5.0`) | ADE (`v4.0 → v5.0`) | $u_{\text{bot}}$ GT $\to$ `v5.0` (px) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `f0215` | 2.72 | `2.68 → 2.53` | `-0.426 → -0.455` | -16.48 | `-15.20 → -15.37` | `0.68 → 0.25 m` | `324.0 → 314.0` |
| `f0220` | 3.61 | `3.85 → 3.73` | `-0.429 → -0.445` | -11.15 | `-14.04 → -12.87` | `1.08 → 0.36 m` | `399.2 → 402.0` |
| `f0224` | 4.87 | `2.95 → 4.08` | `-0.394 → -0.421` | -8.32 | `-9.49 → -9.74` | `0.58 → 0.59 m` | `440.0 → 440.0` |
| `f0226` | 5.70 | `2.72 → 4.37` | `-0.456 → -0.454` | -6.92 | `-10.55 → -8.52` | `2.11 → 0.85 m` | — |
| `f0228` | 5.95 | `3.26 → 4.93` | `-0.402 → -0.388` | -5.64 | `-9.37 → -6.48` | `2.22 → 0.40 m` | `492.2 → 484.0` |
| `f0232` | 6.50 | `4.34 → 5.02` | `-0.279 → -0.285` | -3.77 | `-4.93 → -4.13` | `0.71 → 0.16 m` | `524.5 → 527.0` |
| `f0236` | 7.29 | `5.16 → 5.34` | `-0.249 → -0.270` | -2.22 | `-2.73 → -2.93` | `0.26 → 0.36 m` | `547.6 → 546.0` |
| `f0240` | 7.20 | `5.75 → 5.30` | `-0.163 → -0.163` | -0.96 | `-1.30 → -1.27` | `0.18 → 0.17 m` | `583.2 → 581.0` |
| `f0245` | 8.14 | `6.03 → 6.34` | `-0.036 → -0.039` | -0.14 | `+0.00 → +0.00` | `0.14 → 0.14 m` | `610.3 → 617.0` |
| `f0300` | 10.46 | `6.41 → 7.97` | `+0.026 → +0.076` | +0.37 | `+1.39 → +0.78` | `0.62 → 0.24 m` | — |

---

## 4. Ghi Nhận Giới Hạn Khoa Học & Xác Thực Kiểm Toán Tĩnh

- **Giới hạn nhân quả trước góc khuất (`Seq 0001 f0190–f0210`)**: Trên cửa sổ mở rộng `f0186–f0262`, đoạn `f0190–f0210` xe vẫn đang chạy thẳng tiếp cận ngã rẽ bị tòa nhà che khuất tầm nhìn trái nên mọi hệ thống nhân quả không bản đồ HD đều chưa thể rẽ trước khi người lái đánh vô-lăng; tính chung toàn cửa sổ `f0186–f0262`, `v5.0` vẫn giảm `ADE / FDE` so với Baseline từ `2.640 / 4.780 m` xuống `2.019 / 3.793 m`.
- **Kiểm tra cú pháp Python (`py_compile`)**: `PASS` trên toàn bộ 4 tệp kịch bản (`clothoid_depth_vo.py`, `build_multiseq_lidar_gt.py`, `eval_v4_multiseq.py`, `eval_clothoid_vs_lidar_gt.py`).
- **Kiểm toán quy tắc tĩnh (`python scripts/audit_adas_rules.py`)**: `PASS` (mã thoát `0`), không vi phạm đường dẫn khả chuyển hay ẩn danh học thuật.
