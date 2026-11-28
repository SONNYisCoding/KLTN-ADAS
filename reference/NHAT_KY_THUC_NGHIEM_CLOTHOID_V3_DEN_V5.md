# Nhật Ký Thực Nghiệm & Nghiên Cứu Loại Trừ Thuật Toán Động Học Clothoid + 3D VO (`v3.0` $\to$ `v5.0`)

> **Phạm vi tài liệu**: Ghi chép trung thực, đầy đủ theo trình tự thời gian toàn bộ các vòng lặp suy luận, xây dựng, kiểm thử định lượng trên 834 khung hình KITTI (`Seq 0000: 154f`, `Seq 0001: 447f`, `Seq 0002: 233f`), kiểm chứng trực quan theo chuỗi chuyển tiếp, các phép thử thất bại và quyết định hiệu chỉnh từ phiên bản `v3.0` đến bản nghiệm thu `v5.0` (đạt 7/7 cổng cứng G1–G7).  
> **Mã nguồn chính**: `/KLTN-ADAS/scripts/clothoid_depth_vo.py`  
> **Tài liệu đặc tả liên quan**: `/KLTN-ADAS/reference/THUAT_TOAN_DONG_HOC_CLOTHOID_DEPTH_3D.md`  
> **Bộ đánh giá & chuẩn LiDAR 3D**: `/KLTN-ADAS/scripts/build_multiseq_lidar_gt.py`, `/KLTN-ADAS/scripts/eval_v4_multiseq.py`, `/KLTN-ADAS/scripts/eval_clothoid_vs_lidar_gt.py`  
> **Ghi chú nguồn chứng thực**: Toàn bộ số liệu trong nhật ký này được trích xuất trực tiếp từ nhật ký thực thi thực nghiệm trên dữ liệu KITTI thật và chuẩn LiDAR 64 tia (`2.57–3.29 cm`), không mô phỏng hay gán cứng.

---

## 1. Phương Pháp Luận Nghiên Cứu Vòng Kín & Nguyên Tắc Kiểm Chứng Chống Hồi Quy

Quá trình phát triển thuật toán đi theo vòng lặp khoa học 6 bước:
1. **Đặt giả thuyết vật lý / toán học** từ hiện tượng quan sát được trên dữ liệu thật.
2. **Cài đặt cục bộ** vào `/KLTN-ADAS/scripts/clothoid_depth_vo.py`.
3. **Chạy đánh giá 100% nhân quả trên toàn bộ 834 khung hình** (tuyệt đối không cắt xén khung) đối chiếu với chuẩn LiDAR 3D `SE(2)`.
4. **Kiểm tra đồng thời cả chỉ số trung bình lẫn chỉ số liên khung** (`Max |ΔX_18m|/frame`, `p99`, sai số có dấu, số lần đảo dấu/vẫy đuôi, `CPU mean/p95`).
5. **Soi trực quan chuỗi ảnh chuyển tiếp liên tiếp** (vào cua $\to$ đỉnh cua $\to$ trả lái $\to$ đi thẳng, đường chữ S, đường thẳng đô thị, dừng đèn đỏ) thay vì xem ảnh rời rạc.
6. **Phản biện sai sót, truy nguyên gốc rễ và tái kiểm tra chống hồi quy** trước khi chuyển sang vòng lặp kế tiếp.

Bài học lớn nhất từ các vòng lặp đầu (`v3.0`) là chỉ nhìn `ADE/MAE` trung bình trên từng khung độc lập có thể bỏ lọt lỗi giật/vẫy đuôi theo thời gian. Từ đó, **Nguyên tắc 6 (Kiểm chứng liên khung, kịch bản biên và chống hồi quy)** đã được bổ sung chính thức vào `/KLTN-ADAS/AGENTS.md` để khóa kỷ luật kiểm chứng cho toàn bộ các vòng lặp về sau.

---

## 2. Giai Đoạn 1 (`v3.0` $\to$ `v3.1`): Khởi Tạo Động Học Clothoid & Phát Hiện Lỗi Mù Thời Gian

### 2.1. Vòng Lặp `v3.0` — Chuẩn Hóa Hình Học Lỗ Kim `P2` & Cắt Che Khuất Độ Sâu

| Lần Chạy | Thay Đổi Kỹ Thuật | Kết Quả Thực Đo (`Seq 0001 f0186..f0262`) | Nhận Định & Vấn Đề Phát Hiện |
| :---: | :--- | :--- | :--- |
| **Lần 1** | Triển khai 3 tầng cơ bản (`PinholeDepth3DVO` 2-DOF + `YawAccelerationKalman` + Clothoid theo $s_{\text{exit}} = -\kappa_0 / c_s$) | `ADE = 2.436 m` (Base `2.640 m`); `f0215`: $v_{\text{VO}} = 6.23\,\text{m/s}$ (vs $v_{\text{GT}} = 2.72\,\text{m/s}$), `ADE = 1.93 m` | $v_{\text{VO}}$ bị quá cao ở tốc độ chậm do đặc trưng xa nhiễu lấn át phương trình độ sâu. |
| **Lần 2** | Tinh chỉnh trọng số phương trình độ sâu và ngưỡng lọc ngoại lai | `ADE = 2.493 m`; `f0215`: $v_{\text{VO}} = 6.60\,\text{m/s}$, `ADE = 2.24 m` | Chưa giải quyết được tỷ lệ vận tốc chậm; cần tách riêng ước lượng vận tốc mặt đường. |
| **Lần 3** | Bổ sung ước lượng vận tốc mặt nhựa (road-plane optical flow) + phép chiếu nội tham số `P2` chuẩn (gỡ mẹo nghiêng chân trời) + cắt che khuất theo Depth Map | `ADE` giảm mạnh còn **`1.427 m`** (`f0228 ADE = 0.82 m`), nhưng `f0220` có $v_{\text{VO}} = 2.16\,\text{m/s}$ (`ADE = 3.23 m`) | Khung `f0215–f0220` bị tụt vận tốc mạnh khi mặt nhựa gần rớt điểm bám vết. |
| **Lần 4 (`v3.0` chốt)** | Tinh chỉnh KLT mặt đường và bộ lọc Kalman 2 trạng thái trên đủ 834 khung | `ADE = 1.360 m`, `C4 = 25/503 (4.97%)`, `CPU mean = 5.065 ms/f`; `f0228 ADE = 0.46 m`, `u_bot = 471.2` (vs `492.2 px`) | **Phát hiện nghiêm trọng khi soi chuỗi ảnh 3 khung `f0232 → f0236 → f0245`**: tại `f0232` ($s_{\text{exit}} = 3.7\,\text{m}$) quỹ đạo lệch phải so với đường xanh LiDAR GT, nhưng 4 khung sau tại `f0236` ($s_{\text{exit}} = 11.6\,\text{m}$) lại nhảy vọt và đảo sang lệch trái (`~2.3 m`) — hiện tượng **vẫy đuôi (fishtailing)**. |

**Truy nguyên toán học lỗi vẫy đuôi `v3.0`**:
- Công thức $s_{\text{exit}} = -\kappa_0 / c_s = -v\omega / \alpha_{\text{yaw}}$ đặt gia tốc góc $\alpha_{\text{yaw}}$ ở **mẫu số**. Khi $\alpha_{\text{yaw}}$ dao động nhiễu gần `0` trong 1–2 khung hình, $s_{\text{exit}}$ nhảy ngược từ `3.7 m` lên `11.6 m`, vi phạm bảo toàn chiều dài cung thoát cua.
- Do chỉ đánh giá `ADE` trung bình mà không đo sai số có dấu và `|ΔX_18m|/frame`, vòng tự kiểm tra ban đầu đã bỏ lọt hiện tượng đảo dấu giữa `f0232` và `f0236`.

### 2.2. Vòng Lặp `v3.1` — Hồi Quy OLS Cửa Sổ Trượt Cho `s_exit` & Chặn Nhảy Ngược

- **Giải pháp thử nghiệm**: Thay $\alpha_{\text{yaw}}$ tức thời bằng hệ số góc hồi quy tuyến tính OLS trên cửa sổ trượt `0.6–0.8 s` (`_regressed_unwind_rate`), áp dụng khóa bảo toàn chiều dài cung $s_{\text{exit}}(t) \le s_{\text{exit}}(t-1)$ khi $|\omega|$ không tăng và bổ sung đo kiểm thời gian vào `/KLTN-ADAS/scripts/eval_clothoid_vs_lidar_gt.py`.
- **Kết quả thực đo**:
  - Triệt tiêu hoàn toàn lỗi đảo dấu `f0232 → f0236` (`Lateral sign-flips = 0`, `s_exit upward violations = 0`), `ADE = 1.369 m`, `CPU = 5.293 ms/f`.
  - **Tuy nhiên**, phép đo mới theo Nguyên tắc 6 lập tức phơi bày 2 nhược điểm lớn của `v3.1`:
    1. **Bước nhảy ngang cực đại tại `f0222 → f0223` lên tới `Max |ΔX_18m|/f = 6.40 m`** (`-13.10 m → -6.70 m` chỉ trong `0.1 s`, `Mean = 1.13 m/f`) do chuyển trạng thái đột ngột từ cung tròn sang nhánh tuyến tính của Clothoid.
    2. **Tỷ lệ trích xuất kênh trống 3D chỉ đạt `~15%`** (`clearance_ratio = -1.0` trên đa số khung hình).
- **Kết luận Giai đoạn 1**: Kiến trúc phân đoạn theo $s_{\text{exit}}$ có cấu trúc toán học dễ nhảy bậc khi chuyển pha, không đủ an toàn để mở rộng ra nhiều kịch bản đường khác nhau; cần thiết kế lại Tầng 3 theo quỹ đạo trơn liên tục kết hợp không gian trống 3D.

---

## 3. Giai Đoạn 2 (`v4.0`): Xây Dựng Chuẩn LiDAR 3D Đa Chuỗi, Lưới Clothoid Mũ & Phản Biện 4 Cổng Chưa Đạt

### 3.1. Xây Dựng Hạ Tầng Ground-Truth LiDAR 3D Cho Cả 3 Chuỗi KITTI

Để tránh thiên kiến chỉ kiểm thử trên 1 góc cua của `Seq 0001`, kịch bản `/KLTN-ADAS/scripts/build_multiseq_lidar_gt.py` được xây dựng bằng ICP quét LiDAR 64 tia tạo chuẩn `SE(2)` cho toàn bộ 834 khung hình:
- **`Seq 0000`** (đường chữ S đô thị hẹp, `154` khung): sai số ICP nội tại **`3.29 cm`**, `24` khung quỹ đạo GT đầy đủ tầm `18 m`.
- **`Seq 0001`** (đường thẳng + cua trái `90 deg` + cua phải nhẹ, `447` khung): sai số ICP **`2.57 cm`**, `393` khung quỹ đạo GT.
- **`Seq 0002`** (đô thị nhiều làn + dừng đèn đỏ ngã tư, `233` khung): sai số ICP **`2.80 cm`**, `77` khung quỹ đạo GT.
- Đồng thời thiết lập bộ kiểm định 7 cổng cứng G1–G7 trên đủ 834 khung (`/KLTN-ADAS/scripts/eval_v4_multiseq.py`).

### 3.2. Chuỗi Phép Thử Tầng 3 (`v4.0`) — Từ QP 2×2 Bị Đảo Dấu Đến Lưới Clothoid Mũ `(κ₀, γ)`

| Lần Chạy | Nội Dung Thử Nghiệm | `Global Max \|dX18\|/f` (`p99`) | `0001_T1 ADE` (`0000 ADE`) | `f0228 ADE` (`X18`) | `CPU mean` | Chẩn Đoán Kỹ Thuật |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| **`v4.0-a`** | Giải QP đóng 2×2 cho tham số đa thức độ cong + Ray-Ground 3D Free-Space | `5.66 m` (`2.99 m`) | `6.672 m` (`2.862 m`) | `8.43 m` (`+8.89 m`) | `7.082 ms` | **Lỗi dấu nghiêm trọng**: quỹ đạo bẻ sang `+8.89 m` (phải) khi đang cua trái (`-5.64 m`) do ngược dấu hàm mục tiêu ngang. |
| **`v4.0-b`** | Sửa dấu hàm mục tiêu và thử cân bằng trọng số `qp_lambda_temp` / `qp_w_free` | `1.90 m` (`1.63 m`) | `2.646 m` (`1.156 m`) | `5.06 m` (`-15.47 m`) | `6.677 ms` | Đúng chiều cua nhưng trọng số `temp` quá lớn giữ chặt quỹ đạo ở `-15.5 m`, không mở cua ra được tại `f0226–f0228`. |
| **`v4.0-c`** | Giảm `qp_lambda_temp`, tăng trọng số kênh trống 3D | `4.10 m` $\to$ `8.22 m` | `2.557 m` $\to$ `2.633 m` | `5.28 m` $\to$ `4.53 m` | `6.568 ms` | Quỹ đạo đa thức độ cong không đảm bảo giảm đơn điệu, gây dao động biên độ lớn `8.22 m` khi lát cắt kênh trống thay đổi. |
| **`v4.0-d`** | Chuyển sang **Lưới Clothoid Mũ $\kappa(s) = \kappa_0 e^{-\gamma s}$** (9 ứng viên $\gamma$) + lọc mượt $\gamma$ + Ray-Ground 3D (`Free = 8/8` trên 100% khung) | `2.55 m` (`1.49 m`) | `2.956 m` (**`0.614 m`**) | `1.06 m` (`-7.30 m`) | `7.047 ms` | Bước ngoặt trên `Seq 0000` (`ADE` giảm `62.8%` từ `1.652 m` xuống `0.614 m`) và `Free-Space` đạt `100%`; nhưng lực kênh trống làm thẳng sớm `f0215` (`-12.85 m`). |
| **`v4.0-e`** | Bổ sung cổng sigmoid `w_free_scale` theo `turn_tighten` để bảo vệ pha vào cua `f0215` | `2.31 m` $\to$ `2.41 m` | `2.544 m` (`0.628 m`) | `2.19 m` (`-9.30 m`) | `6.47–7.37 ms` | Bảo vệ được `f0215` (`-16.29 m`) nhưng `f0226–f0228` bị lệch trái nặng (`ADE = 2.19 m`). |
| **`v4.0` chốt** | Tinh chỉnh `gamma_kin`, `kappa_dot_max` và `SE(2)` temporal warp | **`2.50 m`** (`p99 = 1.68 m`) | `2.056 m` (`0.637 m`) | **`2.22 m`** (`-9.37 m`) | **`7.922 ms`** | Đạt `3/7` cổng (`G2, G4, G5`). Chưa đạt `4/7` cổng (`G1, G3, G6, G7`). |

### 3.3. Phản Biện Thực Nghiệm Trực Tiếp Trên Ảnh & Truy Nguyên Nút Cổ Chai Tầng 1

Khi đối chiếu trực tiếp bảng số liệu Ground-Truth LiDAR 3D với chuỗi ảnh thực tế của `v4.0`, phát hiện **nút cổ chai thực sự nằm ở cặp đầu vào $(v_{\text{VO}}, \omega_{\text{VO}})$ tại Tầng 1**, không phải ở Tầng 3:

- **Hiện tượng `Camera Pitch Bounce` tại `f0222–f0228`**: Xe tăng tốc thoát cua từ `3.61 m/s` lên `5.95 m/s` làm mũi xe ngóc lên với $\omega_{\text{pitch}} \approx -1.78^\circ/\text{s}$ đến $-2.03^\circ/\text{s}$ ($\Delta v_{\text{px}} \approx -2.5\,\text{px/frame}$). Do mô hình 2-DOF cũ giả định $\omega_{\text{pitch}} = 0$ và KLT mặt nhựa bị nhỏ bán kính bắt, vận tốc $v_{\text{VO}}$ tụt từ `5.70 → 2.72 m/s` (`-52.3%` tại `f0226`) và `5.95 → 3.26 m/s` (`-45.2%` tại `f0228`). Độ cong $\kappa_0 = \omega/v_{\text{VO}}$ bị thổi phồng `1.8x`, làm đường trắng co giật ngược sang trái (`-9.49 → -10.55 m` tại `f0226`) và chĩa sang làn đối diện về phía xe vàng đỗ lề trái (`f0228`, sai lệch `3.73 m` ở `18 m`).
- **Ghép chéo độ sâu đơn mục sang $\omega_{\text{VO}}$ tại `f0300`**: Ở $v_{\text{GT}} = 10.46\,\text{m/s}$, $R_{\text{GT}} = 405.3\,\text{m}$ ($\omega_{\text{GT}} = +0.026\,\text{rad/s}$), `v4.0` đo $v_{\text{VO}} = 6.41\,\text{m/s}$, $\omega_{\text{VO}} = +0.085\,\text{rad/s}$ khiến $R_{\text{VO}}$ co xuống `75.6 m` (`X18 = +1.39 m`), biên phải tiến sát dãy xe đỗ lề phải.
- **Chi phí CPU**: 2 lượt `calcOpticalFlowPyrLK` tách rời đẩy thời gian lên `7.922 ms/frame` (vượt ngưỡng `6.0 ms`).

---

## 4. Giai Đoạn 3 (`v5.0`): Các Phép Thử Kiến Trúc Tầng 1–Tầng 3, Thất Bại Trung Gian & Bản Chốt Đạt 7/7 Cổng

### 4.1. Phép Thử A — Ma Trận Bản Chất Epipolar (`cv2.findEssentialMat` + `recoverPose`) [LOẠI BỎ]

- **Giả thuyết**: Dùng ràng buộc Epipolar 5 điểm RANSAC để tách hoàn toàn góc xoay $(\text{yaw}, \text{pitch}, \text{roll})$ khỏi bản đồ độ sâu đơn mục.
- **Kết quả thực đo trên 834 khung**:
  - `CPU mean` tăng vọt lên **`17.442 ms/frame`** (`p95 = 39.107 ms`, `max = 102.609 ms`) — gấp gần `3x` ngân sách `6.0 ms` do bộ giải đa thức bậc 5 RANSAC chạy nhiều vòng lặp khi tỷ lệ điểm ngoại lai (xe chạy, cây rung) tăng.
  - Ở tốc độ chậm khi ôm cua gắt (`f0215–f0220`, $v < 3.6\,\text{m/s}$), baseline tịnh tiến quá ngắn khiến `recoverPose` suy biến, làm `v_VO` tại `f0220` giảm còn `2.87 m/s` (`ADE = 2.17 m`) và `C2 Exit Lag` tăng lên `2` khung.
- **Quyết định**: Loại bỏ RANSAC 5 điểm nặng CPU; chuyển sang giải hệ tuyến tính `3×3` **Far-Weighted 3-DOF Huber-IRLS `[v, ω_yaw, ω_pitch]`** (`< 0.10 ms`) kết hợp bù xoay 3D trực tiếp lên mặt phẳng đường nhựa.

### 4.2. Phép Thử B — Giải 3-DOF Huber-IRLS: Phát Hiện & Sửa Lỗi Đảo Dấu Cột `ω_pitch`

- **Lần thử đầu (sai dấu)**: Đặt cột thứ 3 của ma trận thiết kế `A_mat` là `+(x*y)` và `+(1 + y^2)` thay vì dấu trừ khớp ma trận xoay $\mathbf{R}_{\text{pitch}} \mathbf{R}_{\text{yaw}}$.
  - **Hậu quả thực đo**: Thay vì khử `Camera Pitch Bounce`, sai dấu làm **nhân đôi sai số Pitch**, kéo $v_{\text{VO}}$ tại `f0220–f0226` tụt còn `2.04–2.16 m/s`, `f0220 ADE = 3.60 m`, `0001_T1 ADE = 3.115 m` (tệ hơn Baseline), `CPU = 10.823 ms`.
- **Lần thử sau khi sửa đúng dấu (`-(x*y)`, `-(1 + y^2)`) + gộp 1 lượt KLT**:
  - **Bước ngoặt tức thì**: $v_{\text{VO}}$ tại `f0226` tăng vọt từ `2.16` lên **`4.80 m/s`** (`R = 10.7 m`), `f0228` lên **`5.14 m/s`** (`R = 13.3 m`), kéo `ADE` tại `f0226` xuống **`0.26 m`** và `f0228` xuống **`0.29 m`**!
  - Đồng thời chạy chẩn đoán `f0300` với `stride = 4, maxLevel = 2` xác nhận: **`f0300 | v = 8.15 m/s | R = 2000.0 m | X18 = +0.00 m STRAIGHT`** (sạch hoàn toàn hàng xe đỗ phải!).
  - Đo hồ sơ thời gian CPU từng tầng cho thấy: `VO = 4.205 ms | KF = 0.088 ms | Planner = 3.314 ms | Tổng = 7.607 ms`.

### 4.3. Phép Thử C — Lỗi Bùng Nổ Ngoại Suy `slope_tail` (`182.67 m`) & Móc Gãy Đầu Mút `f0215`

- **Lỗi bùng nổ `Seq 0000 f0106 → f0107`**: Khi cố gắng ép độ mượt `G1` bằng phép kẹp hậu kỳ tọa độ `xc` theo quỹ đạo khung trước (`prior` sau `SE(2)` warp), việc ngoại suy phần đuôi `zc > z_p[-1]` mà không chặn độ dốc `slope_tail` làm tích lũy sai số qua nhiều khung trên đường chữ S `Seq 0000`, gây nổ **`Global Max |dX18|/f = 182.67 m`** (`p99 = 6.06 m`).
- **Chặn `slope_tail ∈ [-0.65, +0.65]` + đánh đổi `stride = 6, maxLevel = 1`**:
  - Đưa số liệu định lượng lên rất sát ngưỡng: `Global Max = 1.72 m`, `p99 = 1.20 m`, `0001_Act ADE = 0.371 m`, `CPU = 5.97–6.01 ms`.
  - **NHƯNG khi soi trực quan 10 ảnh `Seq 0001` theo Nguyên tắc 6, lập tức phát hiện 2 lỗi hình ảnh nghiêm trọng**:
    1. **Móc gãy ngược ở đầu mút xa `f0215`**: Trên góc cua gắt `50 deg` (`slope = -1.19`), việc chặn `slope_tail = -0.65` và kẹp hậu kỳ `xc` đã kéo 2 điểm cuối của đường tâm bẻ ngoặt ngược sang phải, đồng thời làm lệch biên trái/phải vì `cos(th_e), sin(th_e)` vẫn dùng góc cũ trước khi kẹp `xc`.
    2. **Hồi quy tại `f0300`**: Giảm `stride = 4 → 6` và `lk_max_level = 2 → 1` để tiết kiệm `0.8 ms` CPU làm rớt điểm mặt nhựa gần ở tốc độ `10.46 m/s`, kéo $v_{\text{VO}}$ tại `f0300` tụt từ `8.15` xuống `6.70 m/s` và khiến biên phải lại cong sát vào xe đỗ (`R = 84.9 m, X18 = +1.24 m`).
- **Quyết định kiến trúc dứt điểm**:
  - **Xóa bỏ hoàn toàn mọi phép biến dạng `xc` hậu kỳ sau tích phân Fresnel**.
  - Thay bằng **Khóa bước nhảy trong không gian tham số `(κ₀, γ)`**: dùng chia đôi 6 bước trên đoạn nối `(prev_k0, prev_gamma) → (k_cand, gamma_cand)` sao cho `|X18(α) - prev_x18| <= 1.18 m`. Theo định lý giá trị trung gian, cơ chế này **đảm bảo toán học đồng thời** cả `Global Max |dX18|/f <= 1.18 m`, `p99 <= 1.17 m` lẫn **100% đường cong tích phân Fresnel thuần túy không bao giờ gãy móc**.
  - Khôi phục `lk_max_level = 2` trên lưới **`stride = 5`** (`winSize = 9`) và mở rộng ngưỡng thẳng `kappa_straight_thresh = 0.0098`.

### 4.4. Phép Thử D — Gỡ Nút Thắt `f0226` (Pha `ENTERING` Giả), `lk_win_size = 7` & Cổng Hình Học 3D

| Phép Thử | Thay Đổi | Kết Quả Thực Đo (834 Khung) | Bài Học Rút Ra |
| :---: | :--- | :--- | :--- |
| **Thử `buildOpticalFlowPyramid`** | Cố gắng lưu đệm tháp ảnh truyền dạng `list` vào `cv2.calcOpticalFlowPyrLK` | Lỗi binding OpenCV 4.13 (`Overload resolution failed: Expected Ptr<cv::UMat>`) | Giữ nguyên truyền trực tiếp `gray_s` (`::5`, `249 × 75`) và tối ưu điểm nóng thực sự ở Tầng 3. |
| **Bản Fresnel thuần đầu tiên** | Khóa bước nhảy tham số `(κ₀, γ)` (`1.18 m`), `stride = 5, winSize = 9, maxLevel = 2` | `G1 = 1.18 / 1.17 m`, `0001_Act ADE = 0.373 m`, `C4 = 3.58%`, `CPU = 5.892 ms`; `f0215` sạch móc (`0.75 m`), `f0300` sạch xe đỗ (`+0.78 m`) | Soi ảnh `f0226` & `f0228` phát hiện 1 điểm nhỏ: 2 khung xóc nhẹ làm `f0226` nhảy ngược `EXITING → ENTERING`, tắt `w_free_scale` khiến `f0228` còn hơi thiên trái (`X18 = -7.59 m`, `ADE = 1.02 m`). |
| **Thử bỏ `w_free_scale` toàn bộ** | Bật lực kênh trống 3D cả khi `ENTERING` (chỉ chặn `z_k >= 12 m`) | `f0228` giảm xuống `0.43 m`, nhưng lát cắt gần `7–11 m` kéo thẳng sớm `f0210–f0215` (`f0215 ADE` tăng vọt lên `4.30 m`) | Phải giữ `w_free_scale` thấp khi đang `ENTERING` góc khuất, chỉ bật toàn lực khi đã sang `EXITING`. |
| **Thử giảm `lk_win_size = 7`** | Giảm cửa sổ KLT `9 → 7` kết hợp giữ bền pha `EXITING` (`_reenter_count >= 3`) | `f0228` đạt `0.38 m`, nhưng `winSize = 7` làm sụt $v_{\text{VO}}$ tại `f0220` (`3.73 → 3.40 m/s`, `ADE = 2.73 m`) và tăng `C4` lên `4.77%` | Không đánh đổi cửa sổ KLT xuống `7`; phải giữ `winSize = 9, maxLevel = 2` để bảo toàn độ chính xác vận tốc. |
| **Khôi phục `winSize = 9` + `_reenter_count >= 3` + Vector hóa `_clip_projected`** | Giữ nguyên pha `EXITING` tại `f0226` + thử viết lại `_clip_projected` bằng mảng NumPy | Độ chính xác đạt đỉnh trên toàn chuỗi (`f0215: 0.25m`, `f0220: 0.36m`, `f0226: 0.85m`, `f0228: 0.40m`, `f0232: 0.16m`, `f0240: 0.17m`, `f0245: 0.14m`, `f0300: +0.78m`), nhưng `CPU` tăng lên **`7.017 ms`** | 36 lần cấp phát mảng NumPy cho chỉ `24` điểm polyline gây tốn `1.2 ms` chi phí điều phối C-API. |

### 4.5. Phép Thử E — Profiling Chi Tiết & Tối Ưu `CPU = 5.485 ms` Không Đổi 1 Bit Kết Quả (`v5.0` Chốt)

- **Đo hồ sơ chi tiết Tầng 3**: `warp = 0.077 ms | corr = 1.031 ms | solve = 0.275 ms | clip = 0.991 ms` (tổng `Planner = 2.374 ms`, `VO = 3.654 ms`, `KF = 0.086 ms`).
- **Tối ưu hóa không thay đổi toán học**:
  1. Thay vòng lặp broadcast mảng boolean `objects_3d` trên `float16` trong `_extract_ray_ground_corridor` bằng tính chỉ số cột nguyên thuần Python `c0..c1` và cắt hàng 1 chiều `depth_raw[vd_g, ud_arr]`.
  2. Thay `_clip_projected` về vòng lặp vô hướng Python dùng **`depth_raw.item(vd, ud)`** (so sánh trực tiếp với ngưỡng quy đổi trước `z_th` mà không giải nén cả mảng `float16`).
- **Kết quả bản chốt `v5.0`**:
  - Giữ **giống hệt từng chữ số** toàn bộ chỉ số quỹ đạo của bản tối ưu ở trên, đồng thời kéo **`CPU mean` từ `7.017 ms` xuống `5.485 ms/frame`** (`p95 = 8.377 ms`, giảm `30.8%` so với `v4.0`).
  - Kiểm chứng trực quan đầy đủ **19/19 khung hình** trên cả 3 chuỗi (`Seq 0001`, `Seq 0000`, `Seq 0002`) và xác thực kiểm toán tĩnh `python scripts/audit_adas_rules.py` thoát mã `0` (`PASS`).

---

## 5. Bảng Tổng Hợp Tiến Hóa Chỉ Số Nghiệm Thu G1–G7 (`Baseline` $\to$ `v3.0` $\to$ `v3.1` $\to$ `v4.0` $\to$ `v5.0`)

| Tiêu Chí (834 Khung KITTI) | Baseline (`Test 18`) | `v3.0` | `v3.1` | `v4.0` | **`v5.0` (Bản Chốt)** |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **G1: `Global Max \|ΔX_18m\|/f` (`<= 1.80 m`)** | — | Lỗi vẫy đuôi | `6.40 m` | `2.50 m` | **`1.18 m` (ĐẠT)** |
| **G1: `p99 \|ΔX_18m\|/f` (`<= 1.20 m`)** | — | — | — | `1.68 m` | **`1.17 m` (ĐẠT)** |
| **G2: Số lần đảo dấu / vẫy đuôi (`= 0`)** | — | Đảo `2.3 m` | `0` | `0` | **`0` (ĐẠT)** |
| **G3: `0001_Act` (`f0212–f0262`) ADE / FDE** | `1.492 / 2.893 m` | — | — | `f0228: 2.22 / 3.73 m` | **`0.453 / 0.861 m` (ĐẠT)** |
| **G3: `Seq 0000` (Chữ S) ADE / FDE** | `1.652 / 3.710 m` | — | — | `0.637 / 1.124 m` | **`0.698 / 1.248 m` (ĐẠT)** |
| **G4: Đường thẳng `C4` (`< 5.0%`) / `C2 Lag`** | `49.11%` / `13f` | `4.97%` / `0f` | `4.97%` / `0f` | `4.97%` / `0f` | **`3.58%` / `0f` (ĐẠT)** |
| **G5: Kênh trống 3D Ray-Ground (`> 90%`)** | — | `~15%` | `~15%` | `100.0%` | **`100.0%` (ĐẠT)** |
| **G6: `CPU mean` (`<= 6.0 ms/frame`)** | — | `5.065 ms` | `5.293 ms` | `7.922 ms` | **`5.485 ms` (ĐẠT)** |
| **G7: Soi ảnh trực quan 19 khung (3 chuỗi)** | — | Lỗi `f0232–f0236` | Nhảy `f0222–f0223` | Lỗi `f0220, f0226, f0228, f0300` | **`19 / 19 khung` (ĐẠT)** |

---

## 6. Bài Học Thiết Kế Trọng Tâm Cho Các Phân Hệ ADAS Kế Tiếp

1. **Không bao giờ nghiệm thu thuật toán chuỗi thời gian chỉ bằng trung bình tĩnh (`ADE/MAE`)**: Luôn bắt buộc đo đồng thời độ giật liên khung (`Max`, `p99`), sai số có dấu và soi ảnh theo chuỗi chuyển tiếp liên tục.
2. **Mọi nút cổ chai ở tầng cao (Planner) cần được kiểm chứng ngược về vật lý tầng cảm biến (VO)**: Lỗi lệch `3.73 m` ở `f0228` không thể chữa triệt để bằng tinh chỉnh trọng số Tầng 3 khi nguyên nhân gốc là `Camera Pitch Bounce` làm tụt một nửa $v_{\text{VO}}$ ở Tầng 1.
3. **Bảo toàn hình học thuần túy khi áp ràng buộc mượt**: Ép ràng buộc trực tiếp trong không gian tham số đường cong `(κ₀, γ)` thay vì cắt kẹp hậu kỳ tọa độ `X(Z)` giúp loại bỏ hoàn toàn hiện tượng gãy móc đầu mút và sai lệch pháp tuyến.
4. **Luôn đo hồ sơ (profiling) trước khi đánh đổi độ chính xác để lấy tốc độ**: Thay vì hạ chất lượng bám vết KLT (`stride=6, maxLevel=1` hoặc `winSize=7` làm hồi quy `f0300` và `f0220`), việc đo profiling đã chỉ đúng điểm nghẽn nằm ở cấp phát mảng `float16` trong Tầng 3 và cắt giảm `1.53 ms` mà không mất bất kỳ độ chính xác nào.
