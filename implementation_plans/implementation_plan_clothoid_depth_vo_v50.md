# Kế Hoạch Triển Khai `v5.0` — Thuật Toán Động Học Clothoid + Bộ Lọc 3D VO Bù Pitch + Không Gian Trống 3D (Đạt 7 Cổng G1–G7)

> **Tệp mã nguồn mục tiêu**: `/KLTN-ADAS/scripts/clothoid_depth_vo.py`  
> **Bộ công cụ tạo chuẩn LiDAR & kiểm định đa chuỗi**: `/KLTN-ADAS/scripts/build_multiseq_lidar_gt.py`, `/KLTN-ADAS/scripts/eval_v4_multiseq.py`, `/KLTN-ADAS/scripts/eval_clothoid_vs_lidar_gt.py`  
> **Tài liệu đặc tả kỹ thuật**: `/KLTN-ADAS/reference/THUAT_TOAN_DONG_HOC_CLOTHOID_DEPTH_3D.md`  
> **Quy tắc kiểm chứng bổ sung**: Nguyên tắc 6 trong `/KLTN-ADAS/AGENTS.md` (Kiểm chứng liên khung, kịch bản biên và chống hồi quy)  
> **Phạm vi khóa nguyên trạng**: Giữ nguyên 100% `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md`.

---

## 1. Bối Cảnh & Chuỗi Vấn Đề Phát Hiện Qua Phản Biện Thực Nghiệm (`v3.0 → v4.0`)

Qua quá trình kiểm tra tuần tự theo chuỗi khung hình đối chiếu trực tiếp với Ground-Truth LiDAR 3D (`2.57–3.29 cm`) và ảnh thực tế trên 834 khung hình KITTI (`Seq 0000: 154f`, `Seq 0001: 447f`, `Seq 0002: 233f`), bốn nhóm tồn tại gốc rễ đã được xác định làm cơ sở thiết kế `v5.0`:

1. **Lỗi nhảy vọt & vẫy đuôi liên khung ở `v3.0` / `v3.1`**:
   - Biến thiên `s_exit = -κ₀ / c_s` chứa đạo hàm góc quay nhiễu ở mẫu số khiến tại `f0232 → f0236` (`v3.0`) đường tâm bị đảo dấu từ lệch phải sang lệch trái (`2.3 m`), và tại `f0222 → f0223` (`v3.1`) độ giật ngang đạt `6.40 m/frame`.
2. **Sụp vận tốc `v_VO` tới `52%` khi tăng tốc thoát cua ở `v4.0` (`f0224–f0228`)**:
   - Khi xe đạp ga ra khỏi đỉnh cua (`v_GT: 3.6 → 5.95 m/s`), hệ thống treo làm mũi xe ngóc lên với tốc độ góc $\omega_{\text{pitch}} \approx -1.8^\circ/\text{s}$ đến $-2.0^\circ/\text{s}$. Mô hình 2-DOF cũ giả định $\omega_{\text{pitch}} = 0$ kết hợp bán kính KLT hạn chế và bộ lọc kẹp kép `alpha_v * max_dv` khiến $v_{\text{VO}}$ tụt còn `2.72–3.26 m/s`, phóng đại độ cong $\kappa_0 = \omega/v_{\text{VO}}$ gần `1.8x` và đẩy quỹ đạo lệch trái `3.73 m` tại `f0228` (`ADE = 2.22 m`).
3. **Ghép chéo sai số độ sâu đơn mục vào tốc độ góc quay tại `f0300` & gãy mút xa hậu kỳ tại `f0215`**:
   - Tại `f0300` ($v_{\text{GT}} = 10.46\,\text{m/s}$, $R_{\text{GT}} = 405.3\,\text{m}$), sai lệch tỷ lệ độ sâu đơn mục cộng hưởng với $v_{\text{VO}}$ thấp làm $R_{\text{VO}}$ co còn `75.6 m` (`X18 = +1.39 m`), biên phải tiến sát hàng xe đỗ bên lề phải.
   - Việc kẹp hậu kỳ mảng tọa độ $X(Z)$ sau tích phân Fresnel làm biến dạng đoạn cuối khi góc cua lớn (`> 45 deg` tại `f0215`) và làm lệch pháp tuyến biên trái/phải.
4. **Chi phí CPU của `v4.0` vượt ngưỡng mục tiêu (`7.922 ms/frame > 6.0 ms/frame`)**:
   - Do chạy 2 lượt bám vết KLT tách rời ở Tầng 1 và cấp phát nhiều mảng trung gian `float16` trong bước trích xuất hành lang 3D và cắt che khuất.

---

## 2. Phương Án Bổ Sung Quy Tắc Kiểm Chứng & Hạ Tầng Đánh Giá

1. **Bổ sung Nguyên tắc 6 vào `/KLTN-ADAS/AGENTS.md`**:
   - Bắt buộc đo tính liên tục theo thời gian (`|ΔX_18m|/frame`, phân vị `p99`, sai số có dấu, số lần đảo dấu/vẫy đuôi) thay vì chỉ nhìn trung bình `ADE/MAE` độc lập từng khung.
   - Bắt buộc soi ảnh theo trình tự chuyển tiếp liên tiếp trên đầy đủ kịch bản biên (vào cua → đỉnh cua → trả lái → đi thẳng, đường chữ S, đường thẳng đô thị, dừng đèn đỏ) và tái kiểm tra chống hồi quy sau mỗi lần chỉnh sửa.
2. **Xây dựng bộ Ground-Truth LiDAR 3D đa chuỗi (`/KLTN-ADAS/scripts/build_multiseq_lidar_gt.py`)**:
   - Trích xuất quỹ đạo thực tế `SE(2)` bằng ICP quét LiDAR 64 tia trên toàn bộ 3 chuỗi KITTI (`Seq 0000`: sai số `3.29 cm`, `24` khung; `Seq 0001`: `2.57 cm`, `393` khung; `Seq 0002`: `2.80 cm`, `77` khung; tổng cộng `494` khung quỹ đạo chuẩn).
3. **Xây dựng bộ kiểm định 7 cổng cứng (`/KLTN-ADAS/scripts/eval_v4_multiseq.py`)**:
   - Đánh giá đồng bộ 100% nhân quả trên toàn bộ 834 khung hình không cắt xén, xuất chuỗi 19 ảnh kiểm chứng trực quan trên cả 3 chuỗi.

---

## 3. Thiết Kế Kỹ Thuật Chi Tiết 4 Trụ Cột Của `v5.0`

### 3.1. Trụ Cột 1 (Tầng 1): Hệ 3-DOF Huber-IRLS Trọng Số Tầm Xa `[v, ω_yaw, ω_pitch]`
- Giải trực tiếp hệ tuyến tính `3×3` cho $\boldsymbol{\theta} = [v, \omega_{\text{yaw}}, \omega_{\text{pitch}}]^\top$ với dấu chuẩn khớp ma trận xoay $\mathbf{R}_{\text{cam}} = \mathbf{R}_{\text{pitch}}(\Delta\phi)\,\mathbf{R}_{\text{yaw}}(-\Delta\psi)$:
  $$\dot{x} = \frac{x}{Z}v - (1 + x^2)\omega_{\text{yaw}} - xy\omega_{\text{pitch}}, \qquad \dot{y} = \frac{y}{Z}v - xy\omega_{\text{yaw}} - (1 + y^2)\omega_{\text{pitch}}$$
- Áp dụng trọng số ưu tiên nền tĩnh xa $w_{\text{far}}(Z) = 1 + 3\,\text{clip}\big((Z - 15)/25,\, 0,\, 1\big)$ để tách sạch $(\omega_{\text{yaw}}, \omega_{\text{pitch}})$ khỏi sai số tỷ lệ độ sâu đơn mục với thời gian tính `< 0.10 ms`.

### 3.2. Trụ Cột 2 (Tầng 1 + Tầng 2): Tỷ Lệ Vận Tốc Mặt Đường 3D Bù Pitch & KLT Một Lượt `::5`
- Khử xoay 3D $(\text{yaw}, \text{pitch})$ trên tọa độ lỗ kim mặt đường $\mathbf{P}_0' = \mathbf{R}_{\text{cam}}\mathbf{P}_0$, giải vận tốc mặt nhựa $v_i = \big((\mathbf{R}_{\text{cam}}\mathbf{P}_0)_z - (\mathbf{R}_{\text{cam}}\mathbf{P}_0)_y / y_{1,n}\big) / \Delta t$ và lấy trung vị.
- Gộp toàn bộ `39` điểm góc `FAST` chia 3 vùng ngang và `18` điểm lưới mặt nhựa cố định vào **1 lượt `cv2.calcOpticalFlowPyrLK` duy nhất** trên kênh xanh lá `::5` (`winSize=(9,9), maxLevel=2`), cho tầm bắt quy đổi `~180 px` trên ảnh gốc.
- Loại bỏ nghẽn kép `alpha_v * max_dv` ở Tầng 2, chỉ kẹp theo gia tốc dọc vật lý tối đa $6.0\,\text{m/s}^2$; tăng độ bền pha `EXITING` (`_reenter_count >= 3`) để tránh nhiễu xóc mặt đường làm nhảy ngược về `ENTERING` tại `f0226`.

### 3.3. Trụ Cột 3 (Tầng 3): Tích Phân Fresnel Thuần Túy + Khóa Bước Nhảy Trong Không Gian Tham Số `(κ₀, γ)`
- Loại bỏ hoàn toàn bước cắt kẹp hậu kỳ mảng `X(Z)` sau tích phân Fresnel để triệt tiêu vết gãy đầu mút ở `f0215` và giữ pháp tuyến biên trái/phải trực giao chính xác.
- Thực thi giới hạn độ giật liên khung $|\Delta X_{18\text{m}}| \le 1.18\,\text{m/frame}$ bằng chia đôi 6 bước trên đoạn nội suy tham số $(\kappa_0, \gamma)$ giữa khung trước và khung hiện tại.
- Giữ trọng số dẫn hướng không gian trống 3D toàn phần trong pha `EXITING` (và chặn lát cắt mù góc tường khi vào cua gắt) để giữ quỹ đạo bám chính tâm làn giữa hai hàng xe đỗ tại `f0220–f0232` và cách an toàn dãy xe đỗ phải tại `f0300`.

### 3.4. Trụ Cột 4 (Tối Ưu Hóa CPU): Loại Bỏ Cấp Phát Mảng `float16`
- Chuyển bước quét hộp bao vật thể trong `_extract_ray_ground_corridor` sang chỉ số nguyên thuần Python và bước cắt che khuất `_clip_projected` sang truy xuất vô hướng `depth_raw.item(vd, ud)`, kéo CPU xuống dưới trần `6.0 ms/frame`.

---

## 4. Tiêu Chí Nghiệm Thu 7 Cổng Cứng (G1–G7)

1. **G1 (Độ mượt liên khung trên 834 khung)**: `Global Max |ΔX_18m|/frame <= 1.80 m`, `p99 <= 1.20 m`, mở cua đơn điệu `f0220 → f0245`.
2. **G2 (Chống vẫy đuôi)**: `0` lần đảo dấu ngang (`> 0.50 m`) và `0` lần vi phạm đơn điệu `s_exit`.
3. **G3 (Chính xác BEV vs LiDAR 3D GT)**: `Seq 0001` cua và thoát cua (`f0212–f0262`) đạt `ADE <= 1.10 m, FDE <= 2.10 m`; cải thiện rõ rệt so với Baseline trên `Seq 0000` và `Seq 0001`.
4. **G4 (Đường thẳng & Độ trễ thoát cua)**: `C4 < 5.0%` trên 503 khung đường thẳng và `C2 Exit Lag <= 1` khung tại `f0245`.
5. **G5 (Độ phủ kênh trống 3D Ray-Ground)**: Tỷ lệ trích xuất hợp lệ `> 90%` trên 834 khung.
6. **G6 (Hiệu năng thời gian thực CPU)**: `CPU mean <= 6.0 ms/frame` trên toàn bộ 834 khung.
7. **G7 (Kiểm chứng trực quan 19 khung liên tiếp)**: Đạt yêu cầu trên toàn bộ 19 khung chuyển tiếp ở cả 3 chuỗi (`Seq 0001`, `Seq 0000`, `Seq 0002`), đồng thời `python scripts/audit_adas_rules.py` thoát mã `0` (`PASS`).
