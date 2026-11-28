# Phân Tích Kiến Trúc Tích Hợp Động Học Clothoid `v5.0` Vào Hệ Thống Tích Hợp Toàn Diện, Cấu Hình `.yaml` Chuẩn Hóa, Tự Cân Chỉnh Camera & Định Hướng Ứng Dụng ADAS Thực Tế

> **Phạm vi tài liệu**: Lưu trữ đầy đủ cơ sở phân tích khoa học và kỹ thuật phục vụ đối chiếu học thuật trước khi nâng cấp Hệ thống Tích hợp Toàn diện (`/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md`) và định hướng phát triển ứng dụng ADAS thời gian thực trên máy tính Windows và máy tính nhúng NVIDIA Jetson.  
> **Các tài liệu & mã nguồn đối chiếu liên quan**:
> - Đặc tả thuật toán động học góc cua `v5.0`: `/KLTN-ADAS/reference/THUAT_TOAN_DONG_HOC_CLOTHOID_DEPTH_3D.md`
> - Nhật ký thực nghiệm loại trừ `v3.0 → v5.0`: `/KLTN-ADAS/reference/NHAT_KY_THUC_NGHIEM_CLOTHOID_V3_DEN_V5.md`
> - Mã nguồn độc lập `v5.0`: `/KLTN-ADAS/scripts/clothoid_depth_vo.py`
> - Mã nguồn Hệ thống Tích hợp Toàn diện (4 kịch bản): `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md`

---

## 1. Phân Tích Tích Hợp Không Trùng Lặp & Không Xung Đột Giữa `Clothoid v5.0` Và `Master Integrated Pipeline` (`Pipeline_test_18`)

### 1.1. Đánh Giá Thực Trạng `Pipeline_test_18`: Các Thành Phần Ổn Định Cần Bảo Toàn vs Các Nút Cổ Chai Cần Giải Quyết

#### 1.1.1. Các thành phần đã đạt chuẩn trong `Pipeline_test_18` (Khóa bảo toàn nguyên trạng)
Qua kiểm tra dữ liệu xuất thực tế trên 834 khung hình KITTI (`Seq 0000: 154f`, `Seq 0001: 447f`, `Seq 0002: 233f`), các mô-đun sau đây đã vận hành ổn định và không được làm suy giảm khi tích hợp:
1. **Phân hệ 1: Phát hiện & Bám vết Vật thể Thời gian thực (`DetectionTrackingAdapter` — Cell 3)**: YOLOv10s tinh chỉnh trên BDD100K 10 lớp kết hợp ByteTrack (`track_low_thresh = 0.30`) và cơ chế `reset_tracker()` giữa các chuỗi video (`det = 9.407 ms`, `byt = 2.939 ms`, mức tiêu thụ `VRAM = 575.92 MB`).
2. **Phân hệ 3: Ước lượng Độ sâu Đơn mục & Tính toán Thời gian Va chạm (`DepthTTCAdapter` — Cell 3)**: Depth Anything V2 Metric ViT-S FP16 (`518 px`), cắt lõi Adaptive ROI Inset 4 phía, hiệu chuẩn tuyến tính LiDAR, bộ lọc Kalman CV `2×2` thích nghi 3 vùng sai số và Optical Looming TTC (`FCW` phát hiện đúng `23` khung `CAUTION` cho người đi xe đạp trong làn trên `Seq 0000`, `0` báo giả trên `Seq 0001` và `Seq 0002`).
3. **Khử nhiễu điểm neo vạch vật lý 3D (`filter_raw_lanes_with_3d`) & Đường biên ảo `Virtual_Lane_2` (`build_virtual_lane2_from_depth`)**: Tách điểm neo UFLDv2 khỏi thân xe và vỉa hè cao; nối chân lốp dãy xe đỗ lề phải (`VL2` kích hoạt `61` khung ở `Seq 0000`, `149` khung ở `Seq 0001`, `2` khung ở `Seq 0002`), cắt tránh hộp bao người đi xe đạp tiền cảnh và đồng bộ cờ xâm phạm `vl2_encroachment` với cảnh báo chệch làn `LDW`.
4. **Cơ chế khóa đứng yên tại ngã tư đèn đỏ (`Seq 0002`, `73` khung `STATIONARY`)**: Giữ độ trôi dạt hành lang ở mức `0.000 px` khi có xe buýt lớn chạy cắt ngang trước mũi xe.
5. **Tính công bằng của ma trận đối chứng 4 kịch bản (`CASE_1..4`)**: Nhánh đối chứng `CASE_1` và `CASE_2` (`parallel_baseline`) giữ nguyên hoàn toàn cấu trúc gốc để đảm bảo tính minh bạch học thuật.

#### 1.1.2. Ba hạn chế thực tế của `Pipeline_test_18` được giải quyết trực tiếp bởi `Clothoid v5.0`
1. **Sai số vật lý ở `EgoMotionVisualOdometry` cũ (Cell 4, dòng 2810–2974)**:
   - Gọi lại `cv2.goodFeaturesToTrack` ở từng khung hình riêng lẻ, ước lượng tốc độ góc bằng công thức xấp xỉ phẳng $\omega = -\Delta u_{\text{rot}} / (f_u \Delta t)$ (bỏ qua hệ số phi tuyến lỗ kim $1 + x^2$ và không khử chuyển động ngóc/chúc mũi xe `Camera Pitch Bounce`), đồng thời đặt sàn cứng vận tốc $\max(v_{\text{ego}}, 3.5\,\text{m/s})$.
   - Hệ quả thực đo trên `Pipeline_test_18`: uốn cong giả hành lang trên **`247 / 503` khung đường thẳng (`C4 = 49.11%`)**; sai số `BEV ADE` tại khúc cua `90 deg` `Seq 0001` cao (`2.640 m` trên `f0186–f0262`, `1.492 m` trên đoạn cua hoạt động `f0212–f0262`) và trễ trả lái thẳng **`13` khung (`C2 Exit Lag = 13f`)** sau `f0245`.
2. **Mô hình hành lang bậc 2 độ cong hằng số $X(Z) = c_1 \Delta Z + \frac{1}{2}\kappa \Delta Z^2$ (`build_five_lane_system` & `CorridorTemporalSmoother`)**:
   - Biểu thức parabol bậc 2 không có hàm suy giảm độ cong dọc theo cung đường $\kappa(s) = \kappa_0 e^{-\gamma s}$ và không giới hạn góc phương vị $\sin\theta(s)$ như tích phân Fresnel, dẫn đến hiện tượng văng ngang mạnh ở tầm trung–xa khi xe đang thoát cua (`ADE = 3.33–4.36 m` tại `f0240–f0244`).
3. **Chi phí CPU tầng hợp nhất `fus` cao (`mean = 7.734 ms`, `p95 = 10.706 ms` trên hệ thống Kaggle)**:
   - Xuất phát từ việc chạy song trùng nhiều phép quét ảnh 2D trên CPU (`GaussianBlur`, pháp tuyến bề mặt, gom `drivable_center_pts_norm`, khớp đường vỉa hè Stixel bậc 1, `goodFeaturesToTrack` mỗi khung và nội suy lại mặt nạ độ sâu).

---

### 1.2. Bảng Rà Soát 6 Điểm Trùng Lặp & Xung Đột Ngầm Cần Xử Lý Triệt Để

Việc đưa động cơ `v5.0` vào `MasterIntegratedPipeline` nếu chỉ ghép nối cơ học sẽ gây ra 6 xung đột toán học và kiến trúc sau đây:

| STT | Vị Trí Mã Nguồn Hiện Tại | Bản Chất Trùng Lặp / Xung Đột | Giải Pháp Hợp Nhất Sạch (Zero-Conflict) |
| :---: | :--- | :--- | :--- |
| **1** | `ADAS_CONFIG["camera"]` (Cell 1): `c_v_effective_px = 165.0` vs `c_v_px = 172.8540` | **Lệch gốc quy chiếu dọc Pinhole**: Hệ thống cũ dùng `c_v_eff = 165.0` (dịch chân trời giả lập `7.85 px` và bỏ qua độ lệch ngang camera–tâm xe `x_cam_to_ego_m = +0.0622 m`), trong khi `v5.0` dùng chuẩn hiệu chuẩn quang học `P2` thực (`172.8540`, đã đối chứng khớp LiDAR 3D GT `2.57 cm`). Nếu trộn lẫn hai giá trị này, biên phải `Lane R` của `v5.0` và đường `Virtual_Lane_2` sẽ bị vênh dọc `~8 px` (tương đương lệch `~12%` cự ly `Z`). | Chuẩn hóa thống nhất về nội/ngoại tham số `P2` thực (`c_v = 172.8540`, `x_cam_to_ego_m = +0.0622 m`, hoặc `horizon_y_px` từ cấu hình `.yaml`) cho toàn bộ phép chiếu BEV $\leftrightarrow$ Pixel của hành lang và `Virtual_Lane_2`. |
| **2** | `EgoMotionVisualOdometry` (Cell 4) vs `PinholeDepth3DVO + YawAccelerationKalman` (`v5.0`) | **Trùng lặp 100% chức năng ước lượng chuyển động xe chủ**: Cả hai đều đọc `(frame_bgr, depth_map, objects_3d, dt)` để sinh `(is_stationary, v_ego, omega, kappa_0)`. Giữ cả hai gây tốn gấp đôi thời gian KLT và sinh hai cờ đứng yên không đồng nhất. *(Lưu ý kỹ thuật: `depth_adapter.last_depth_map` hiện xuất `d_compact` thô chưa nhân `lidar_alpha/beta`, khớp đúng đầu vào `depth_already_calibrated = False` của `v5.0`)*. | **Loại bỏ hoàn toàn lớp `EgoMotionVisualOdometry` cũ**, thay thế trực tiếp 1-đổi-1 bằng Tầng 1 và Tầng 2 của `v5.0` (chỉ áp dụng hệ số hiệu chuẩn LiDAR trong VO khi `config["depth"] == "custom"` để bảo toàn tính tách biệt giữa `CASE_3` và `CASE_4`). |
| **3** | `RoadCurvatureEstimator` + `build_five_lane_system` (Parabol) + `CorridorTemporalSmoother` vs `ClothoidTrajectoryPlanner` (`v5.0`) | **Xung đột mô hình đường cong & lọc trễ pha 3 tầng**: Nếu quy đổi ngược quỹ đạo Clothoid mũ của `v5.0` về `(c1, kappa)` của parabol rồi tiếp tục lọc qua `RoadCurvatureEstimator` (`EMA 0.25`) và `CorridorTemporalSmoother` (`EMA 0.28`), đặc tính mở cua $\exp(-\gamma s)$ sẽ bị xóa bỏ và độ trễ trả lái `Exit Lag` sẽ tăng ngược lên `8–12` khung. | **Thay thế mô hình parabol và bộ lọc kép `(c1, kappa)`** ở `CASE_3/4` bằng tích phân Fresnel thuần túy + khóa bước nhảy tham số `(κ₀, γ)` của `v5.0`; chỉ giữ lại cơ chế đóng băng tọa độ pixel `0.000 px` khi `is_stationary == True`. |
| **4** | Quỹ đạo động học thân xe (`v5.0`) vs Vạch sơn vật lý `Lane 1, Lane 2` (`UFLDv2`) trên phố thẳng | **Phân quyền giữa Hạ tầng giao thông & Động học xe chủ**: Trên đường thẳng có vạch sơn rõ (`Seq 0002`, đầu/cuối `Seq 0001`), thân xe có thể tạo góc lệch nhỏ `c1_lane` (`<= 0.06 rad`) so với vạch sơn. Nếu bỏ hẳn góc hướng vạch khi đi thẳng, hành lang `X = 0` có thể không song song tự nhiên với vạch kẻ đường. | Phân tách rõ vai trò: **(a)** `Lane 1, Lane 2` luôn giữ nguyên để đo `LDW lateral_offset_meters`; **(b)** Khi `v5.0` ở trạng thái `STRAIGHT` và có vạch sơn dài tin cậy, cộng bù góc hướng nhỏ `theta_0 = c1_lane_ema` (`|theta_0| <= 0.06 rad`); **(c)** Khi vào/thoát cua (`turn_dir != "STRAIGHT"`), `v5.0` điều khiển hoàn toàn độ cong và tắt hẳn nguồn `drivable_center_pts_norm` gây cong giả. |
| **5** | Cắt đỉnh hành lang phẳng `clip_y_px` theo `stixel_y_orig` vs `_clip_projected` 3D theo tia (`v5.0`) | **Cắt che khuất kép (Double Clipping)**: `stixel_y_orig` cắt bằng phẳng cả 3 đường `Lane L/C/R` tại một tung độ `clip_y_px`, trong khi `_clip_projected` của `v5.0` cắt riêng từng biên tại đúng điểm khuất độ sâu 3D (`zb > zd + 1.5 m`). Áp dụng chồng hai bước cắt sẽ làm cụt ngắn hành lang khi xe nghiêng vào cua. | Ngưng dùng `clip_y_px` phẳng trong `CorridorTemporalSmoother`; thống nhất dùng **`_clip_projected` 3D theo từng tia của `v5.0`** (kết hợp dừng tia khi chạm vùng vỉa hè/bờ cỏ cao `h_ground_roi > 0.25 m`). |
| **6** | `check_strict_ego_corridor_gating` (Cell 4, dòng 2777): `x_ego_at_z = heading * z + 0.5 * kappa * z^2` | **Lệch pha giữa hiển thị HUD và cổng lọc va chạm 3D**: Nếu đa giác `lane_l_px, lane_r_px` vẽ theo Clothoid `v5.0` nhưng hàm lọc mục tiêu 3D vẫn tính `x_ego_at_z` theo parabol cũ, tại pha thoát cua (`f0226–f0240`) kết quả xét thẻ `[EGO]` sẽ lệch khỏi hành lang hiển thị. | Thay thế biểu thức bậc 2 ở dòng 2777 bằng phép nội suy tuyến tính trực tiếp trên đường tâm BEV thực tế của `v5.0`: `x_ego_at_z = float(np.interp(z_m, center_bev[:, 1], center_bev[:, 0]))`. |

### 1.3. Đánh Giá Minh Bạch Về Ngân Sách Độ Trễ Toàn Hệ Thống
- Trong `Pipeline_test_18` chạy trên GPU **Tesla T4**, tổng độ trễ trung bình là `50.976 ms` (`det = 9.407 ms`, `byt = 2.939 ms`, `dep = 21.413 ms`, `ttc = 0.800 ms`, `lan = 8.682 ms`, `fus = 7.734 ms`).
- Khi thay thế các mô-đun cũ ở tầng hợp nhất bằng `v5.0` đã tối ưu và lược bỏ phép quét `drivable_center_pts_norm` / `goodFeaturesToTrack` dư thừa, thời gian CPU của tầng `fus` giảm về khoảng `5.8 – 6.5 ms` (không làm tăng độ trễ hệ thống).
- Tuy nhiên, phần thời gian chạy tuần tự 3 mạng nơ-ron trên Tesla T4 (`dep + det + lan = 39.502 ms`) vốn đã vượt ngưỡng `35.0 ms` trên phần cứng T4 đời cũ. Để đạt `<= 35.0 ms` ngay trên T4 (hoặc máy tính nhúng), cần kết hợp chạy song song **CUDA Streams** (vì `DepthAnythingV2` và `UFLDv2` chỉ phụ thuộc `frame_bgr` gốc, hoàn toàn có thể thực thi song song với `YOLOv10s`) hoặc biên dịch sang **TensorRT FP16**.

---

## 2. Phân Tích Khoa Học Khả Năng Tổng Quát Hóa Sang Video Bất Kỳ / Camera Live & Triển Khai Ứng Dụng Trên Windows / NVIDIA Jetson

### 2.1. Khả Năng Vận Hành Khi Không Có Dữ Liệu Thực Nghiệm LiDAR (Video Quay Sẵn Hoặc Camera Live)

#### 2.1.1. Sự độc lập hoàn toàn với cảm biến LiDAR ở thời điểm chạy thực tế
Trong suốt pha suy luận (`Inference Runtime`), hệ thống **không sử dụng bất kỳ điểm quét LiDAR, IMU hay GPS nào**. Trên tập KITTI, dữ liệu LiDAR chỉ đóng vai trò ngoại tuyến: (i) tạo quỹ đạo chuẩn đối chứng độc lập (`Ground-Truth`), và (ii) xác định cặp hệ số hiệu chuẩn tĩnh `(lidar_alpha = 0.997823, lidar_beta = 0.059170)` — cặp số này chỉ lệch `0.22%` và `5.9 cm` so với `(1.0, 0.0)`. Do đó, việc vắng mặt LiDAR trên xe thương mại không gây trở ngại cho thuật toán.

#### 2.1.2. Năm điều kiện vật lý bắt buộc phải chuẩn hóa khi chuyển sang camera/video ngoài tập KITTI
Nếu giữ nguyên bộ hằng số cứng của camera KITTI `P2` rồi đưa một video bất kỳ hoặc luồng webcam/dashcam vào, độ chính xác đơn vị mét sẽ suy giảm do **5 yếu tố hình học phối cảnh**:

1. **Nội tham số tiêu cự `(f_u, f_v)` & Hệ số quy đổi tiêu cự của Depth Anything V2 Metric**:
   - Trọng số `Depth Anything V2 Metric VKITTI` được huấn luyện trên tiêu cự chuẩn Virtual KITTI ($f_{\text{ref}} \approx 725\,\text{px}$ ở bề rộng $1242\,\text{px}$, tương ứng góc mở ngang $\text{HFOV} \approx 81^\circ$).
   - Khi dùng camera hành trình góc rộng ($\text{HFOV} = 115^\circ\text{–}130^\circ$, tiêu cự quy đổi nhỏ hơn), ảnh thu nhỏ vật thể ở cùng khoảng cách khiến mạng dự đoán độ sâu xa hơn thực tế theo tỷ lệ $f_{\text{ref}} / f_{\text{cam}}$. Hệ thống bắt buộc phải nhân bù tỷ lệ tiêu cự $Z_{\text{metric}} = Z_{\text{pred}} \cdot (f_{\text{cam,scaled}} / f_{\text{ref}})$.
2. **Ngoại tham số lắp đặt: Chiều cao `h_cam` & Góc chúc tĩnh (`pitch_0` / Tung độ đường chân trời `horizon_y_px`)**:
   - Quan hệ mặt đường lỗ kim $Z_0 = \frac{f_v h_{\text{cam}}}{v - v_{\text{horizon}}}$ tỉ lệ thuận tuyến tính với $h_{\text{cam}}$ (xe sedan khoảng `1.20–1.35 m`, SUV/tải nhẹ `1.75–2.20 m`) và nhạy cảm phi tuyến mạnh với tung độ đường chân trời thực tế $v_{\text{horizon}} = c_v - f_v \tan(\theta_{\text{pitch0}})$.
   - Thực tế người dùng gắn camera trên kính chắn gió thường xoay chúc xuống `3–8 deg`, làm $v_{\text{horizon}}$ dịch chuyển hàng chục pixel. Do đó bắt buộc phải có bước **Hiệu chuẩn đường chân trời (tự động qua điểm tụ `FOE` hoặc thanh trượt trực quan)** lưu vào cấu hình `.yaml`.
3. **Vùng che nắp capo xe chủ (`hood_cutoff_y_px`) trên khung hình `16:9`**:
   - Khác với ảnh KITTI (`1242 × 375`, tỷ lệ `3.31:1` đã cắt gọn), video camera hành trình phổ thông (`1920 × 1080` hoặc `1280 × 720`, tỷ lệ `16:9`) thường chứa **15–25% diện tích nắp capo / mặt táp-lô đứng yên của chính xe chủ** ở đáy khung hình.
   - Nếu không cấu hình `hood_cutoff_y_px` để loại vùng này khỏi mặt nạ KLT mặt đường, các điểm bám vết sẽ dính chặt vào nắp capo xe chủ (`optical flow = 0 px`), dẫn tới kết luận sai lầm `v_ego = 0 m/s` và khóa trạng thái `STATIONARY` ngay khi xe đang lưu thông.
4. **Méo quang học ống kính góc rộng (`Radial/Tangential Distortion`)**:
   - Ảnh `image_02` của KITTI đã được nắn thẳng (`rectified`). Với ống kính góc rộng có hệ số méo `dist_coeffs = [k1, k2, p1, p2, k3]` đáng kể, cần khử méo tọa độ điểm KLT bằng `cv2.undistortPoints` (`< 0.05 ms`) hoặc bảng ánh xạ `cv2.remap` cố định để giữ đúng phương trình xoay lỗ kim $1 + x^2$ ở rìa khung hình.
5. **Tần số khung hình biến thiên (`FPS-Invariance`) & Màn trập cuốn (`Rolling Shutter`)**:
   - KITTI thu ở `10.0 Hz` cố định (`dt = 0.10 s`) với màn trập toàn cục (`Global Shutter`). Video thực tế hoặc camera trực tiếp chạy ở `25 / 30 / 60 FPS` (và có thể sụt khung tạm thời làm `dt` dao động).
   - Mọi giới hạn bước nhảy, bộ đếm xác nhận trạng thái (`turn_entry_persist`, `ldw_persist`, `stationary_confirm`) và hệ số làm mượt `EMA` bắt buộc phải quy đổi từ đơn vị **`/khung hình`** sang đơn vị vật lý **`/giây`** dựa trên `dt` thực đo ($\alpha_{\text{EMA}}(\Delta t) = 1 - e^{-\Delta t / \tau}$, $\Delta X_{\max} = \dot{X}_{\max} \cdot \Delta t$).

---

### 2.2. Bảy Rào Cản Kỹ Thuật & Giải Pháp Khi Đóng Gói Ứng Dụng ADAS Trên Windows PC & NVIDIA Jetson

Khi chuyển giao từ môi trường Notebook sang ứng dụng thực tế trên **Windows x64** và máy tính nhúng **NVIDIA Jetson (`Orin Nano / Orin NX / AGX Orin` — Linux `aarch64`)**, cần giải quyết 7 vấn đề kỹ thuật cốt lõi:

| STT | Hạng Mục Kỹ Thuật | Hiện Trạng Trong Notebook Thực Nghiệm | Giải Pháp Kiến Trúc Cho Ứng Dụng Windows & Jetson |
| :---: | :--- | :--- | :--- |
| **1** | **Kiến trúc luồng xử lý video** | Xử lý theo lô 2 pha trên RAM (`PRELOADED_FRAMES_CACHE` nạp trước 834 ảnh, chạy xong Pha 1 mới xuất video Pha 2). | Chuyển sang **Kiến trúc 3 luồng bất đồng bộ nối bằng hàng đợi `maxsize = 1` (Drop-Oldest / Latest-Frame-Only)**: *(1) Luồng đọc Camera* $\to$ *(2) Luồng AI + Động học `v5.0`* $\to$ *(3) Luồng Hiển thị HUD + Âm thanh cảnh báo*, chống trễ tích lũy bộ đệm camera. |
| **2** | **Tốc độ suy luận trên phần cứng nhúng** | PyTorch Eager Mode FP16 tuần tự tốn `50.98 ms` trên Tesla T4 (trên Jetson Orin Nano 8GB sẽ rơi xuống `8–13 FPS` và chiếm `> 3 GB` bộ nhớ chung). | Hỗ trợ nạp đa hậu cần (**Backend Abstraction**): PyTorch (mặc định nghiên cứu) $\to$ **ONNXRuntime / TensorRT FP16 `.engine`** cho triển khai thực tế (`2.5–3.5x` nhanh hơn). **Lưu ý quan trọng**: Khi biên dịch `Depth Anything V2 ViT-S` sang TensorRT FP16, bắt buộc giữ các tầng `LayerNorm / Softmax` ở `FP32` (Mixed Precision) để tránh tràn số `FP16 > 65504` sinh `NaN`. |
| **3** | **Lãng phí chờ tuần tự & Đồng bộ GPU** | `DepthAnythingV2` đang chờ `YOLOv10s` chạy xong mới bắt đầu; gọi `torch.cuda.synchronize()` 6 lần/khung và tải ảnh CPU $\to$ GPU 3 lần. | Bổ sung cờ tắt `synchronize()` trung gian ở chế độ vận hành thực tế (`profile_subsystems = False`); hỗ trợ chạy song song `YOLOv10s` và `DepthAnythingV2 + UFLDv2` trên 2 **CUDA Streams** để cắt giảm `10–12 ms/frame`. |
| **4** | **Quản lý bộ nhớ chạy dài hạn nhiều giờ** | Các từ điển `kalman_trackers`, `area_ema`, `area_history`, `theil_history`, `_prev_obj_lat_map` lưu theo `track_id` chưa có cơ chế tự thu hồi. | Bổ sung cơ chế **Thu hồi trạng thái hết hạn (`TTL Pruning`)**: tự động xóa các `track_id` vắng mặt quá `3.0 giây`, giữ mức tiêu thụ RAM phẳng tuyệt đối suốt nhiều giờ vận hành liên tục, kèm `Auto-Reconnect` khi lỏng cáp camera. |
| **5** | **Tương thích thư viện & Giải mã phần cứng** | Gói `lap` dễ lỗi biên dịch C++ trên Windows thiếu MSVC và Linux `aarch64`; `cv2.VideoCapture` mặc định giải mã bằng CPU. | Ưu tiên gói nhị phân dựng sẵn **`lapx`** tương thích đa nền tảng; hỗ trợ chuỗi **`GStreamer` phần cứng (`nvarguscamerasrc / nvv4l2decoder / nvvidconv`)** trên Jetson và **`CAP_DSHOW / CAP_MSMF`** trên Windows. |
| **6** | **Hạ xung nhiệt độ (`Thermal Throttling`)** | Môi trường máy chủ có xung ổn định, giả định `dt = 0.1 s` đều đặn. | Trên Jetson lắp trong cabin xe nóng cần khóa chế độ nguồn (`nvpmodel` + `jetson_clocks`), quạt PWM và luôn đọc `dt` thực từ đồng hồ đơn điệu `time.perf_counter()` để phép tính vận tốc & `TTC` không bị méo khi FPS biến động theo nhiệt độ. |
| **7** | **Cấu hình phần cứng & Tùy biến giao diện** | Các hằng số đang đặt trực tiếp trong mã Python; phần vẽ HUD đang cố định trong vòng lặp Cell 5. | Thiết kế **Hệ thống cấu hình `.yaml` 5 khối + Bộ tự cân chỉnh `FOE` + Lớp `ConfigurableHUDRenderer` 4 chế độ** ngay từ bước tích hợp. |

---

## 3. Khảo Sát Các Hệ Thống ADAS SOTA & Thiết Kế Kiến Trúc `.yaml` + `Calibration` + `HUD` Hiện Đại

### 3.1. Đối Sánh 4 Hệ Thống ADAS / Tự Hành Tham Chiếu Hàng Đầu

1. **`comma.ai openpilot` (`comma 3X`)**:
   - *Điểm mạnh chọn lọc*: Tiến trình `calibrationd` tự động ước lượng góc xoay gắn camera `(pitch, yaw, roll)` trực tuyến từ điểm tụ luồng quang học (`Focus of Expansion — FOE`) khi xe chạy thẳng đều, hiển thị phần trăm hội tụ `0–100%` và lưu bền vững vào bộ nhớ cấu hình; giao diện người lái tối giản tập trung vào thảm quỹ đạo dự báo (`Path Ribbon`), xe dẫn đầu trong làn và viền cảnh báo.
   - *Điểm không sao chép*: Không bê hệ thống truyền thông nội bộ `cereal` đặc thù phần cứng riêng của họ để giữ tính gọn nhẹ đa nền tảng.
2. **`Mobileye 8 Connect` (`EyeWatch`)**:
   - *Điểm mạnh chọn lọc*: Quy trình thiết lập lắp đặt vật lý 2 bước rất thực tiễn (`chiều cao camera`, `bề rộng xe`, `độ lệch ngang camera so với tim xe`, `vạch nắp capo`, `tâm chân trời FOE`) lưu vào tệp cấu hình phần cứng; chuẩn hóa nghiêm ngặt thang cảnh báo thị giác & âm thanh theo ISO 15623 / ISO 17361 (Xanh lá $\to$ Vàng Hổ phách $\to$ Đỏ khẩn cấp).
3. **`Autoware Universe`**:
   - *Điểm mạnh chọn lọc*: Kiến trúc phân tách tệp `.yaml` rõ ràng giữa **thông số cảm biến** (`sensor_calibration`), **thông số hình học xe** (`vehicle_info`), **ngưỡng an toàn thuật toán** (`safety_params`) và **cấu hình hiển thị** (`hud_display`), giúp thay đổi phần cứng không chạm tới mã nguồn thuật toán.
   - *Điểm không sao chép*: Không phụ thuộc hệ sinh thái ROS 2 nặng nề (`> 2 GB` RAM) nhằm bảo đảm chạy mượt trên Jetson Orin Nano 8GB và máy Windows phổ thông.
4. **`Baidu Apollo Dreamview` & `Foxglove Studio`**:
   - *Điểm mạnh chọn lọc*: Bảng công tắc bật/tắt độc lập từng lớp đồ họa (`Layer Toggles`: vạch làn vật lý, biên ảo, thảm hành lang, đường tâm quỹ đạo, hộp bao ngoài làn vs trong làn, thông số kỹ thuật) kết hợp các cấu hình dựng sẵn (`Preset Modes` + `Custom`).

### 3.2. Lựa Chọn Công Nghệ Giao Diện Cho Ứng Dụng Đa Nền Tảng (Windows + Jetson)

- **Khuyến nghị chính: `PySide6 / PyQt6` (Qt6 C++ Hardware-Accelerated Native GUI) tách rời hoàn toàn khỏi Lõi Suy Luận**:
  - Tương thích gốc trên cả Windows x64 và Ubuntu ARM64 (`aarch64` của Jetson), thời gian kết xuất khung hình `< 2.0 ms`, tiêu thụ bộ nhớ thấp (`< 90 MB` RAM so với `500–900 MB` của `Electron/Chromium`), hỗ trợ ngăn kéo điều khiển (`Control Sidebar`) chỉnh thanh trượt hiệu chuẩn, tích chọn bật/tắt đường làn và lưu trực tiếp ra tệp `.yaml` theo thời gian thực.
  - Nhờ lớp vẽ `ConfigurableHUDRenderer` được viết bằng OpenCV/NumPy độc lập với GUI, cùng một bộ vẽ này chạy đồng nhất trên: *(i)* Pha 2 xuất video `.mp4` của Notebook Kaggle, *(ii)* cửa sổ trực tiếp `PySide6` trên màn hình xe, và *(iii)* luồng `FastAPI MJPEG/WebSocket` nếu gắn Jetson chạy ngầm (headless) xem qua máy tính bảng.

---

### 3.3. Thiết Kế Cấu Trúc Chuẩn Hóa Của Tệp `adas_config.yaml` (5 Khối Chức Năng)

```yaml
schema_version: "1.0.0"
profile_name: "kitti_p2_benchmark"

# 1. THÔNG SỐ PHẦN CỨNG CAMERA (Thay đổi khi đổi cảm biến / độ phân giải video)
camera_hardware:
  img_w: 1242
  img_h: 375
  fps_nominal: 10.0
  f_u_px: 721.5377
  f_v_px: 721.5377
  c_u_px: 609.5593
  c_v_px: 172.8540
  depth_focal_ref_px: 721.5377
  dist_coeffs: [0.0, 0.0, 0.0, 0.0, 0.0]

# 2. NGOẠI THAM SỐ LẮP ĐẶT & TỰ CÂN CHỈNH (Dashboard Calibration đọc/ghi trực tiếp)
mounting_extrinsics:
  h_cam_m: 1.65
  x_cam_to_ego_m: 0.0622
  horizon_y_px: 172.8540          # Tung độ đường chân trời thực tế (FOE_y)
  sky_cutoff_y_px: 150
  ground_horizon_cutoff_y_px: 215.0
  hood_cutoff_y_px: 375           # Cắt vùng nắp capo xe chủ ở đáy ảnh (ví dụ 920 với ảnh 1080p)
  auto_calibrate_horizon: false   # Khóa false khi chạy đối chứng KITTI; bật true khi hiệu chuẩn xe mới
  lidar_alpha: 0.997823
  lidar_beta: 0.059170

# 3. HÌNH HỌC & ĐỘNG HỌC PHƯƠNG TIỆN (Thay đổi khi lắp sang dòng xe khác)
vehicle_kinematics:
  vehicle_width_m: 1.82
  min_side_margin_m: 0.19
  safe_clearance_m: 0.45
  obs_surface_buffer_m: 0.25
  standard_lane_width_m: 3.50
  min_valid_lane_width_m: 2.20
  max_valid_lane_width_m: 3.75
  min_turn_radius_m: 6.0
  max_accel_mps2: 6.0
  max_dx18_rate_mps: 11.8         # Tốc độ quét ngang tối đa tại 18m theo giây (bất biến FPS)

# 4. NGƯỠNG AN TOÀN CHUẨN QUỐC TẾ ISO 15623 (FCW) & ISO 17361 (LDW) (Đơn vị giây & mét)
safety_iso_thresholds:
  fcw_ttc_caution_s: 2.70
  fcw_ttc_critical_s: 1.60
  fcw_closing_speed_mps: -0.50
  ldw_offset_thresh_m: 0.70
  ldw_persist_time_s: 0.30
  stationary_confirm_time_s: 0.30
  track_ttl_seconds: 3.00
  obstacle_mask_max_z_m: 35.0
  curb_elevation_thresh_m: 0.14
  intersection_width_thresh_m: 12.0

# 5. CẤU HÌNH HIỂN THỊ HUD & BẬT/TẮT TỪNG LỚP (Dashboard Display đọc/ghi trực tiếp)
hud_display:
  preset_mode: "ENGINEERING_FULL"  # DRIVER_MINIMAL | ADAS_STANDARD | ENGINEERING_FULL | CUSTOM
  layers:
    show_physical_lane_1: true
    show_physical_lane_2: true
    show_virtual_lane_2: true
    show_ego_corridor_fill: true
    show_ego_corridor_borders: true
    show_clothoid_centerline: true
    bbox_mode: "ALL_OBJECTS"       # OFF | IN_PATH_ONLY | ALL_OBJECTS
    show_object_distance_ttc: true
    show_top_telemetry_banner: true
    show_kinematics_overlay: true
    show_iso_warning_badges: true
    show_calibration_guides: false
    enable_audio_alerts: true
```

### 3.4. Đặc Tả 4 Chế Độ Hiển Thị Của `ConfigurableHUDRenderer`

1. **`DRIVER_MINIMAL` (Chế độ Vận hành Lái xe — chống gây mất tập trung)**:
   - Chỉ hiển thị thảm hành lang quỹ đạo Clothoid mượt (`show_ego_corridor_fill`, `show_ego_corridor_borders`), đường tâm mảnh, phương tiện nguy hiểm nằm trong làn chủ (`bbox_mode = "IN_PATH_ONLY"`) và huy hiệu cảnh báo lớn `FCW / LDW` khi có rủi ro.
2. **`ADAS_STANDARD` (Chế độ Giám sát ADAS Thương mại)**:
   - Hiển thị thêm vạch sơn vật lý `Lane 1 / Lane 2`, đường biên vật cản phải `Virtual_Lane_2`, tốc độ xe chủ `v_ego`, cự ly/TTC xe dẫn đầu và trạng thái `FCW / LDW` liên tục; ẩn các hộp bao xám ngoài làn và bảng phân rã mili-giây kỹ thuật.
3. **`ENGINEERING_FULL` (Chế độ Thực nghiệm Học thuật — Mặc định cho `CASE_1..4`)**:
   - Hiển thị đầy đủ toàn bộ 5 làn + `VL2` + tất cả đối tượng `ALL_OBJECTS` + Banner kỹ thuật 2 tầng phân rã độ trễ thực đo (`Det / ByT / Dep / TTC / Lan / Fus / UI`), đảm bảo tính liên tục 100% với báo cáo khóa luận.
4. **`CUSTOM` (Chế độ Tùy chọn Người dùng)**:
   - Áp dụng trực tiếp từng công tắc boolean riêng lẻ trong nhánh `hud_display.layers` do người dùng bật/tắt trên Dashboard và lưu trong tệp `.yaml`.

---

## 4. Lộ Trình Triển Khai Hai Giai Đoạn Rõ Ràng & Kiểm Chứng Chống Hồi Quy

### Giai Đoạn 1 (Triển khai ngay trong bước kế tiếp): Nâng Cấp Lõi Tích Hợp `v5.0` + Cấu Hình `.yaml` + `OnlineCameraCalibrator` + `ConfigurableHUDRenderer`
1. Lập kế hoạch chi tiết tại `/KLTN-ADAS/implementation_plans/` và tạo tệp cấu hình chuẩn `/KLTN-ADAS/configs/adas_default_config.yaml`.
2. Chuẩn hóa các hằng số theo thời gian thực `dt` (bất biến FPS), hỗ trợ `hood_cutoff_y_px`, bù tỷ lệ tiêu cự độ sâu, dọn rác `TTL` cho `track_id`, mô-đun `OnlineCameraCalibrator` (tự tìm `horizon_y_px` qua điểm tụ `FOE` khi bật) và bộ vẽ `ConfigurableHUDRenderer`.
3. Kiểm chứng ngoại tuyến trên đủ **834 khung hình KITTI** trước khi cập nhật vào `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md`, xác nhận đồng thời:
   - Đạt trọn 7 cổng cứng **G1–G7** của thuật toán Clothoid `v5.0` (`C4` giảm từ `49.11%` xuống `~3.6%`, `Exit Lag = 0`, `ADE` cua hoạt động `Seq 0001` giảm `~70%`).
   - Bảo toàn 100% các chỉ số an toàn của `Pipeline_test_18` (`FCW = 23/0` trên `Seq 0000`, `0` báo giả trên `Seq 0001/0002`, `VL2` tiếp đất chân lốp, `0.000 px` đứng yên trên `Seq 0002`, cú pháp AST 8/8 Cell hợp lệ và `audit_adas_rules.py` thoát mã `0`).

### Giai Đoạn 2 (Phát triển Ứng dụng Đa nền tảng sau khi khóa Lõi): Xây Dựng App ADAS Trên Windows & NVIDIA Jetson
1. Xây dựng ứng dụng `PySide6 / Qt6` đa luồng (`Capture` $\to$ `Perception` $\to$ `HUD & Audio`) dùng trực tiếp tệp `adas_config.yaml` và lõi của Giai đoạn 1.
2. Tích hợp màn hình **Calibration Dashboard** (tự cân chỉnh `FOE` + thanh trượt `Horizon / Hood` ghi thẳng xuống `.yaml`), **Display Customizer Dashboard** (công tắc bật/tắt từng đường làn & thông số HUD) và công cụ xuất/chạy **TensorRT FP16 Mixed-Precision**.
3. **Tài liệu đặc tả thiết kế chi tiết cho Giai đoạn Tăng tốc & Ứng dụng Đa nền tảng**:
   - Đặc tả tăng tốc suy luận đa nền tảng `ONNX + TensorRT / ORT` (`<= 35 ms`): `/KLTN-ADAS/reference/DAC_TA_KIEN_TRUC_TANG_TOC_ONNX_TENSORRT_DA_NEN_TANG.md`
   - Đặc tả chi tiết Ứng dụng ADAS trên Windows & NVIDIA Jetson (Hợp đồng I/O, Cấu trúc thư mục, Wireframe UI & Trình tự xây dựng `M1..M6`): `/KLTN-ADAS/reference/DAC_TA_UNG_DUNG_ADAS_WINDOWS_VA_NVIDIA_JETSON.md`
