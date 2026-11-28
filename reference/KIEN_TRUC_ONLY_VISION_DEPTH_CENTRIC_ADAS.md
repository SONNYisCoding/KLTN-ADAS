# Kiến Trúc Công Nghệ Lõi: Hệ Thống ADAS Thuần Thị Giác Lấy Bản Đồ Độ Sâu Làm Trung Tâm (Depth-Centric Only-Vision ADAS)

> **Mã tài liệu**: `KLTN-ADAS-ARCH-OVD-v1.0`  
> **Phạm vi**: Đặc tả khoa học, phân tích hiện trường và thiết kế hàm chức năng chi tiết cho tầng hợp nhất `1+3 -> 2 -> 4` của Master Integrated Pipeline (`/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md`).  
> **Tiêu chí cốt lõi**: Thuần thị giác (*Only-Vision* — không dùng LiDAR, Radar hay CAN-bus khi vận hành), lấy **Bản đồ Độ sâu Đơn mục Hệ Mét (`Metric Depth Map`)** làm đôi mắt hình học trung tâm, bảo toàn thời gian thực (`>= 20 FPS` trên GPU phổ thông, không cắt xén dữ liệu, không gán cứng số liệu).

---

## 1. Triết Lý Thiết Kế & Cơ Sở Khoa Học Hiện Đại

Trong các hệ thống ADAS truyền thống, phát hiện làn đường (2D Lane Detection) và phát hiện vật thể (2D Object Detection) thường vận hành song song độc lập trên mặt phẳng ảnh 2D. Cách tiếp cận này bộc lộ giới hạn nghiêm trọng khi ra thực địa: vạch sơn bị mờ, bóng râm gắt, đường dốc, ngã 3 thiếu vạch hoặc xe chạy ở làn kế bên/ngược chiều khi vào cua.

Kiến trúc **Depth-Centric Only-Vision ADAS** khắc phục triệt để các giới hạn trên bằng cách sử dụng **Metric Depth Map (`DepthAnythingV2`)** như nguồn chân lý hình học 3D trung tâm, kế thừa và tổng hợp 3 trụ cột khoa học từ các công trình uy tín (*IEEE IV/ITSC*, *CVPR/ICCV*):

1. **Bản đồ Pháp tuyến Bề mặt 3D (*3D Surface Normals* — theo hướng *NDDepth / Adaptive Surface Normal Constraints*)**: Tách mặt phẳng mặt đường đi được (*Drivable Surface*) khỏi bó vỉa hè, bãi cỏ, cây cối và tường chắn dựa trên hướng vector pháp tuyến bề mặt thay vì chỉ dùng ngưỡng cao độ cố định -> **bất biến trước độ dốc đường và bóng râm gắt**.
2. **Biểu diễn *Monocular Stixel World* (chuẩn *Daimler / IEEE IV*)**: Nén thông tin độ sâu 2D dày đặc thành một đường biên không gian tự do 1D `(y_stixel[u], Z_stixel[u])` dọc theo chiều ngang ảnh, cho phép cắt cụt hành lang an toàn chính xác tại mép vỉa hè, bãi cỏ hay vật cản tĩnh chỉ với chi phí tra cứu `O(1)`.
3. **Đo hành trình thị giác đơn mục (*Monocular Visual Odometry — Sparse Lucas-Kanade Optical Flow + Metric Depth*, chuẩn *UZH / CMU*)**: Khai thác dịch chuyển ngang có dấu (`du_static`) và biến thiên độ sâu (`dZ_static`) trên vùng nền tĩnh (`~obj_mask`) để đồng thời xác định trạng thái **xe chủ đứng yên (`STATIONARY`)** và **vận tốc góc quay đầu / bán kính cong quỹ đạo (`yaw_rate`, `kappa_ego`)** khi vào cua không vạch sơn.

---

## 2. Ba Biểu Diễn Hình Học Lõi Từ Bản Đồ Độ Sâu Hệ Mét

Cho ma trận nội tại camera Pinhole đã hiệu chuẩn `K = (f_u, f_v, c_u, c_v)`, chiều cao camera `h_cam` và bản đồ độ sâu gọn `Z(u, v)` kích thước `(dh, dw)` (với KITTI: `154 x 518` pixel, tỉ lệ `sx, sy`):

### 2.1. Đám mây điểm 3D & Bản đồ Pháp tuyến Bề mặt (*3D Surface Normals*)
- **Lọc khử nhiễu vi phân**: Làm mượt nhẹ `Z_s = GaussianBlur(Z, 3x3)` để triệt tiêu nhiễu vi phân ở tầm xa (`Z > 25m`) mà vẫn giữ sắc nét biên độ sâu của bó vỉa hè.
- **Chiếu ngược 3D (Back-projection)** từng pixel `(u, v)` sang hệ tọa độ camera `(X, Y, Z)` (trục `Y` hướng xuống dưới, trục `Z` hướng về trước):
  - `X(u, v) = ((u / sx - c_u) * Z_s(u, v)) / f_u`
  - `Y(u, v) = ((v / sy - c_v) * Z_s(u, v)) / f_v`
- **Tính vector pháp tuyến đơn vị** `n(u, v) = (n_x, n_y, n_z)` bằng tích có hướng của 2 vector tiếp tuyến cục bộ:
  - `t_u = P(u+1, v) - P(u-1, v)`
  - `t_v = P(u, v+1) - P(u, v-1)`
  - `n = normalize(t_u × t_v)`
- **Ý nghĩa vật lý**:
  - Mặt đường nhựa phẳng hoặc **đường dốc lên/xuống hợp lệ** (`<= 12°`): vector pháp tuyến hướng thẳng đứng (`|n_y| >= 0.88`).
  - **Tường chắn, hàng cọc, gốc cây, tòa nhà**: mặt phẳng đứng (`|n_y| <= 0.45`).
  - **Bó vỉa hè thấp (`15–25cm`) & mép bãi cỏ**: độ lệch pháp tuyến cục bộ (`|n_y| < 0.82`) kết hợp bước nhảy cao độ `H_ground > curb_thresh`.

### 2.2. Biểu diễn Biên Không Gian Tự Do *Monocular Stixel 1D*
- Xây dựng mặt nạ mặt đường đi được tĩnh `drivable_static(u, v)` thỏa mãn đồng thời:
  1. Pháp tuyến hướng mặt đường: `|n_y(u, v)| >= 0.85`.
  2. Cao độ sau tự hiệu chuẩn góc chúi (*pitch self-calibration*): `|H_ground(u, v)| <= curb_thresh + 0.008 * Z(u, v)`.
  3. Loại trừ mặt nạ BBox vật thể động `~obj_mask(u, v)` và giới hạn tầm nhìn hiệu dụng `Z(u, v) <= 50.0m`.
  4. Đóng hình thái học ngang 1D (`MORPH_CLOSE`, kernel `7x1`) rồi giao lại với `~obj_mask` để nối liền các đốm nhiễu đơn lẻ mà không xuyên qua thân xe.
- **Trích xuất đường biên Stixel 1D `(y_stixel[u], Z_stixel[u])`**:
  - Tại mỗi cột `u` (nhóm theo cột Stixel rộng `4px` để tăng tốc và chống nhiễu), quét từ đáy ảnh (mũi capo) đi lên trên: điểm **đầu tiên** gặp dải liên tục `>= 3` hàng không-đi-được tĩnh (vỉa hè, bãi cỏ, tường, cọc chắn — **không tính xe động trong `obj_mask`**) chính là tọa độ biên `y_stixel[u]` và độ sâu `Z_stixel[u]`.
  - Làm mượt `y_stixel[u]` theo không gian 1D (median 5 cột) và EMA theo thời gian.

### 2.3. Đo Hành Trình Thị Giác Đơn Mục (*Visual Odometry*: `v_ego`, `yaw_rate`, `STATIONARY`, `kappa_ego`)
- Lấy mẫu nhanh ảnh cường độ bước nhảy 4 (`310 x 94`), tạo mặt nạ nền tĩnh loại bỏ 20% bầu trời và toàn bộ BBox vật thể động (giãn nở `6px` để loại bóng đổ).
- Bám vết tối đa 35–40 góc đặc trưng Shi-Tomasi bằng Lucas-Kanade (`cv2.calcOpticalFlowPyrLK`) trên nền tĩnh, thu được tập vector dịch chuyển quy đổi về độ phân giải gốc `(du_i, dv_i)`:
  1. **Vận tốc góc quay đầu (*Yaw Rate*, rad/s)**:
     - Để tách thành phần xoay khỏi thành phần tịnh tiến (vốn đối xứng trái/phải quanh tâm ảnh), tính trung vị dịch chuyển ngang cân bằng giữa nửa trái và nửa phải (ưu tiên dải gần đường chân trời):
     - `du_rot = 0.5 * (median(du_left) + median(du_right))` (hoặc `median(du)` nếu một bên bị che khuất).
     - `d_yaw (rad/frame) = -du_rot / f_u` -> `omega (rad/s) = d_yaw / dt`.
     - Quy ước dấu nhất quán hệ BEV: `du_rot > 0` (cảnh trôi sang phải -> xe rẽ **TRÁI**, `omega < 0`, `kappa_ego < 0`); `du_rot < 0` (cảnh trôi sang trái -> xe rẽ **PHẢI**, `omega > 0`, `kappa_ego > 0`).
  2. **Vận tốc tịnh tiến tương đối (`v_ego`, m/s)** & **Độ ổn định chiều sâu (`static_depth_delta_m`)**:
     - Tính từ phân bố độ sâu thay đổi `dZ_static = Z_{t-1} - Z_t` trên vùng nền tĩnh trung tâm và độ lớn dịch chuyển toàn cục `flow_med_px = median(hypot(du_i, dv_i))`.
  3. **Máy trạng thái đứng yên (`MOVING <-> STATIONARY`)**:
     - Vào `STATIONARY` khi `flow_med_px < 1.25 px` VÀ `static_depth_delta_m < 0.45 m` liên tục `>= 3` frame; thoát tức thì khi `flow_med_px > 2.20 px` (1 frame) hoặc `> 1.60 px` (2 frame).
  4. **Độ cong quỹ đạo tức thời xe chủ (`kappa_ego`)**:
     - Khi xe đang di chuyển và `|omega| > 0.06 rad/s`: `kappa_ego = clip(omega / max(v_ego, 3.5), -1/15.0, +1/15.0)`, làm mượt EMA liên khung hình.

---

## 3. Phân Tích & Giải Pháp Chi Tiết Cho 10 Kịch Bản Hành Trình ADAS Cơ Bản

### Kịch bản 1: Đường thẳng & Đường dốc lên/xuống (ví dụ `KITTI Seq 0000 f000–054`)
- **Đặc điểm & Vấn đề**: Mặt đường nghiêng dốc làm độ cao tương đối `H_ground` ở tầm trung tăng vượt `0.45m`, dễ bị bộ cắt tường thuần cao độ hiểu nhầm là vật cản cứng và cắt cụt hành lang giữa đường trống.
- **Giải pháp vật lý**: Kết hợp **Pháp tuyến 3D (`|n_y| >= 0.85`)** với tự hiệu chuẩn góc chúi (`h_ref`). Mặt đường dốc vẫn giữ pháp tuyến hướng lên đồng nhất nên được phân loại 100% là `drivable_static`, **triệt tiêu hoàn toàn cắt cụt giả**.
- **Giới hạn**: Độ dốc đột ngột rất lớn (`> 15°`, ví dụ ram dốc hầm gửi xe) cần nới tạm ngưỡng `|n_y|` theo góc nghiêng cục bộ `h_ref`.

### Kịch bản 2: Đô thị hẹp có vỉa hè, hàng cọc chắn & bó vỉa thấp (ví dụ `Seq 0000`, `Seq 0001`)
- **Đặc điểm & Vấn đề**: Lòng đường hẹp, bó vỉa hè màu vàng/đá sáng dễ bị UFLDv2 nhận nhầm thành vạch làn `Lane 2`, gây báo giả `LDW_WARN`.
- **Giải pháp vật lý**:
  - Lọc điểm neo UFLDv2 bằng lân cận ngang `5px` trên `H_ground` và pháp tuyến `|n_y|` trong `filter_raw_lanes_with_3d()`.
  - Áp dụng **LDW Persistence Debounce (`>= 4` frame liên tiếp)** kèm điều kiện độ dài vạch tin cậy (`lane_span_max >= 0.14`).
  - Dùng biên Stixel `y_stixel[u]` tách rõ ranh giới lòng đường với vỉa hè/hàng cọc.

### Kịch bản 3: Ngã 3 chữ T & Vào cua 90° thiếu vạch sơn (ví dụ `Seq 0000 f055–101`, `Seq 0001 f196–216`)
- **Đặc điểm & Vấn đề**: Khi tiến vào ngã 3 hoặc cua 90° không vạch sơn, phía trước mặt là bó vỉa hè, bãi cỏ, cọc chắn hoặc ki-ốt. Bộ ước lượng đường cong đơn khung hình không thấy vạch nên trả về `STRAIGHT`, khiến `Lane L / R` chỉa thẳng lên vỉa hè (`0000 f075–090`) hoặc đâm lên bãi cỏ vào xe đỗ ngoài lề (`0001 f206–215`).
- **Giải pháp vật lý 2 pha liên hoàn**:
  1. *Pha tiền-cua (trước khi xoay vô-lăng)*: Biên **Monocular Stixel 1D** phát hiện chính xác ranh giới mặt đường tiếp xúc với mép vỉa hè / bãi cỏ / tường đối diện -> **cắt cụt đỉnh `Lane L / C / R` dừng gọn ngay tại mép vỉa hè/bãi cỏ**.
  2. *Pha ôm cua (ngay khi xe bắt đầu xoay đầu, `|omega| > 0.06 rad/s`)*: **`EgoMotionVisualOdometry`** đo `du_rot` có dấu (`du < 0` rẽ phải ở `Seq 0000 f060–095`; `du > 0` rẽ trái ở `Seq 0001 f200–220`) -> tính độ cong quỹ đạo `kappa_ego` -> **tự động bẻ cong hành lang `Lane L / C / R` ôm theo đường nhánh**, không chỉa lên vỉa hè hay bãi cỏ.
- **Giới hạn khách quan**: Trước thời điểm đầu xe bắt đầu xoay (khi vẫn đi thẳng tuyệt đối), camera không có GPS nên chưa thể đoán trước ý định rẽ trái/phải; pha tiền-cua được bảo vệ an toàn bởi cơ chế cắt biên Stixel.

### Kịch bản 4: Ngã 4 mở rộng & Dừng chờ đèn đỏ có xe cắt ngang (ví dụ `Seq 0002 f102–232`, `Seq 0001 f397–446`)
- **Đặc điểm & Vấn đề**: Qua vạch dừng không còn vạch kẻ đường khiến `np.interp` kẹp phẳng tạo khúc gãy chữ S; xe buýt/xe tải cắt ngang tạo nhiễu bóng đổ làm 5 làn nhảy múa dù xe đang đứng yên; sai số độ sâu tầm xa làm sụp `FreeSpace`.
- **Giải pháp vật lý**:
  - `tol(Z) = curb_thresh + 0.008 * Z` + đóng hình thái học 1D + Hysteresis 10 frame giữ vững `FreeSpace` và `INTERSECTION`.
  - Ngoại suy tiếp tuyến BEV (`_interp_and_extrapolate_lane_x`) xóa bỏ 100% khúc gãy chữ S.
  - Khi `EgoMotionVisualOdometry` xác nhận `STATIONARY`: kích hoạt **Stationary Anchor** (`alpha = 0.04`, `max_step = 1.0 px/frame`), khóa mềm độ cong (`alpha = 0.02`) và chuyển `LDW -> STANDBY` (đúng chuẩn ISO 17361:2019).

### Kịch bản 5: Đường cong liên tục (có vạch sơn & thiếu vạch sơn)
- **Đặc điểm & Vấn đề**: Hành lang phẳng cứng dạng hình thang sẽ cắt góc trong đường cong, làm lọt xe đi trước ở đoạn cua ra ngoài làn hoặc bắt nhầm xe làn bên cạnh vào làn chủ.
- **Giải pháp vật lý**: `RoadCurvatureEstimator` hợp nhất có trọng số 3 nguồn theo thứ tự ưu tiên:
  1. Vạch làn vật lý (`Lane 1 / Lane 2`) quy chiếu về hệ mét BEV `(Z_m, X_m)`.
  2. Tâm đường đi được 3D từ biên Stixel (chỉ lấy các hàng có bề rộng hợp lý `<= 9.5m` để không bị sân rộng bên lề kéo lệch).
  3. Độ cong quỹ đạo xe chủ `kappa_ego` từ Visual Odometry (khi mất vạch hoặc vào cua gắt).
  - Xuất ra bán kính cong `R_m`, hướng cua (`LEFT / RIGHT / STRAIGHT`) và tọa độ điểm ôm cua `(Z_apex, X_apex)` để uốn cong mượt `Lane L / C / R`.

### Kịch bản 6: Bóng râm gắt, chói nắng & tương phản mạnh (*Shadow & Glare Invariance*)
- **Đặc điểm & Vấn đề**: Bóng cây, bóng tòa nhà hoặc vệt chói nắng mặt đường tạo ra biên cường độ sáng 2D rất sắc, dễ làm UFLDv2 bắt nhầm mép bóng râm thành vạch làn ảo hoặc làm mất vạch sơn trắng dưới ánh nắng gắt.
- **Giải pháp vật lý**:
  - **Bất biến hình học 3D đối với bóng râm**: Mặt đường nằm trong bóng râm hay nắng gắt đều có cùng mặt phẳng 3D (`|n_y| >= 0.85` và `|H_ground| <= tol(Z)`). Do đó bản đồ `drivable_static` và biên Stixel 1D **không bị phá vỡ bởi bóng râm**.
  - **Chống nhiễu vạch làn do bóng râm/chói nắng**: Khi vệt bóng râm tạo ra đường biên chéo phi vật lý, bộ lọc độ dốc phối cảnh (`clean_and_filter_physical_lane`, `|dx| <= 0.50 |dy|`) kết hợp `AdaptiveLaneWidthEstimator` (3 subcase `[2.20m, 3.75m]`) và kiểm tra nhất quán độ cong liên khung hình sẽ tự động loại bỏ vạch giả; khi vạch thật bị chói trắng mất tín hiệu, hệ thống tự chuyển mượt sang dẫn hướng bằng Tâm Stixel 3D + `kappa_ego`.

### Kịch bản 7: Chuyển làn chủ động (*Intentional Lane Change / Overtaking*)
- **Đặc điểm & Vấn đề**: Khi tài xế chủ động đánh lái chuyển làn, vạch `Lane 1` và `Lane 2` đổi vai trò đột ngột (ví dụ vạch phải cũ trở thành vạch trái mới — *ModeFlip*), dễ gây nhảy hành lang mạnh và báo động `LDW_WARN` kéo dài phiền nhiễu sau khi xe đã vào giữa làn mới.
- **Giải pháp vật lý**:
  - **Phát hiện chuyển làn chủ động (`detect_lane_change_transition`)**: Theo dõi đồng thời độ lệch ngang `d_stable`, tốc độ dịch chuyển ngang `v_lat_ego = d(d_stable)/dt` và `yaw_rate`. Khi `|d_stable|` vượt qua ranh giới `0.85m` rồi đổi dấu đột ngột (`d_prev * d_curr < 0` với `|d_curr - d_prev| > 1.0m`), hệ thống nhận diện đây là sự kiện **hoàn tất vượt vạch sang làn mới (`LANE_CHANGE_COMPLETE`)**.
  - **Xử lý mượt**: Tự động đặt lại hàng đợi `ldw_history_queue` và `_ldw_persist_count = 0` tại thời điểm sang làn mới để không kéo dư âm cảnh báo cũ, đồng thời giữ `CorridorTemporalSmoother` (`max_step = 15px/frame`) giúp khung hành lang trượt êm sang làn mới mà không bị giật chớp.

### Kịch bản 8: Người đi bộ & Xe đạp băng ngang / đi sát lề (*Vulnerable Road Users — VRU*)
- **Đặc điểm & Vấn đề**: Người đi bộ (`person`), người đi xe đạp (`rider`, `bicycle`) có hộp bao BBox hẹp, tốc độ tiến dọc nhỏ nhưng **vận tốc ngang `v_lat` hướng vào lòng đường rất nguy hiểm**; ngoài ra ROI độ sâu quá hẹp dễ lấy nhầm nền phía sau làm sai khoảng cách `Z`.
- **Giải pháp vật lý**:
  - **Mở rộng vùng giám sát biên VRU**: Đối với lớp `{person, rider, bicycle, motor}` ở cự ly gần `Z <= 20.0m`, nới dung sai ngang của In-Lane Gating thêm `+18px` (hoặc `+0.35m`) **chỉ khi** vận tốc ngang ước lượng của VRU (`dX_obj / dt` từ track liên khung hình) đang **hướng vào tâm làn chủ `Lane C`** (`X_obj * v_lat_obj < 0`, dự báo cắt quỹ đạo trong `<= 1.5s`).
  - **An toàn cự ly gần**: Kết hợp **Optical Looming TTC** song song với Kalman CV 2x2 và ngưỡng khoảng cách cận nguy hiểm (`Z <= 10.0m` -> `CAUTION`, `Z <= 3.5m` -> `CRITICAL_BRAKE`) để không bỏ sót VRU di chuyển cùng tốc độ thấp sát mũi xe (như xe đạp `ID:4` trên `Seq 0000`).

### Kịch bản 9 (Trọng Tâm): Loại Trừ Xe Đậu 2 Bên Đường, Xe Làn Kế Bên & Xe Làn Ngược Chiều (*Strict Ego-Corridor Isolation*)
Đây là tiêu chí sống còn để một hệ thống ADAS thực tế có **tỷ lệ báo giả FCW tiến về 0%** trong đô thị đông đúc:

1. **Loại trừ Xe đậu 2 bên đường phố (*Parked Roadside Vehicles*)**:
   - *Đặc trưng vật lý*: Đứng yên so với mặt đất (`v_world ≈ 0`, tức `v_rel ≈ -v_ego`), nằm sát lề ngoài hành lang thân xe (`|X_rel_curve| > 1.30m`).
   - *Cơ chế xử lý*:
     - Không đưa vào danh sách mục tiêu FCW nhờ bộ lọc 2 lớp: (a) **Kiểm tra 3 điểm tiếp đất đáy BBox [25%, 50%, 75%]** phải có tối thiểu 2/3 điểm nằm trong hành lang cong `[Lane L, Lane R]`, VÀ (b) **Kiểm tra độ lệch ngang 3D theo đường cong** `|X_rel_curve| <= 1.25m` (với thân xe chủ rộng `1.82m`, bán rộng `0.91m` + biên an toàn `0.34m`).
     - Chỉ dùng xe đậu hợp lệ (`Z <= 35m`, `|X_lat| <= 3.8m`) để **co ngót mềm biên hành lang `Lane L / R`** (`clamp_safety_corridor_with_parked_obstacles`) nhằm cảnh báo ngữ cảnh đường hẹp (`NARROW`), tuyệt đối không phát báo động phanh khẩn cấp `FCW` nếu xe đậu không chắn lòng đường.

2. **Loại trừ Xe đang chạy ở làn kế bên cùng chiều (*Adjacent-Lane Vehicles*)**:
   - *Vấn đề điển hình*: Khi đường cong hoặc vào cua, xe chạy ở làn bên cạnh (cách tâm làn `3.0–3.5m`) nếu chiếu thẳng theo tọa độ ảnh 2D rất dễ rơi vào hình thang thẳng của làn chủ.
   - *Cơ chế xử lý*:
     - Tính **tọa độ ngang 3D tương đối theo quỹ đạo cong thực của xe chủ**:
       `X_ego_at_Z = c0 + c1 * Z_obj + 0.5 * kappa_eff * (Z_obj ** 2)`
       `X_rel_curve = X_obj - X_ego_at_Z`
     - Yêu cầu bắt buộc để gắn nhãn `[EGO]`: thỏa mãn đồng thời **3-Point Ground-Patch In-Lane** trên hành lang `Lane L / R` (đã uốn theo `kappa_eff`) **VÀ** `|X_rel_curve| <= 1.25m` (nới `1.45m` cho xe tải/buýt rộng). Xe chạy làn kế bên (`|X_rel_curve| >= 2.2m`) bị loại trừ 100% kể cả trên đường cong gắt!

3. **Loại trừ Xe đang chạy ở làn ngược chiều (*Oncoming Opposite-Lane Vehicles*)**:
   - *Đặc trưng vật lý*: Nằm ở phía trái tim làn chủ (`X_rel_curve < -1.35m` theo luật giao thông đi bên phải) và có vận tốc tiến lại rất lớn (`v_rel < -(v_ego + 3.0 m/s)`).
   - *Cơ chế xử lý*:
     - Chặn tuyệt đối khỏi `LeadVehicleAnomalyGate` (không bao giờ lấy xe ngược chiều làm mốc dẫn hướng `Lane C`).
     - Đối với FCW: loại bỏ hoàn toàn các xe ngược chiều có `X_rel_curve < -1.30m` (đang đi đúng làn ngược chiều của họ). **Chỉ kích hoạt cảnh báo `FCW_CRITICAL`** nếu xe ngược chiều thực sự **lấn sang làn chủ** (`|X_rel_curve| <= 1.20m` VÀ 2/3 điểm tiếp đất đáy BBox nằm trong `[Lane L, Lane R]`, tức nguy cơ đấu đầu trực diện có thật).

### Kịch bản 10: Phán Quyết Cảnh Báo Kép Đồng Bộ FCW (ISO 15623) & LDW (ISO 17361)
- Hợp nhất kết quả từ Kịch bản 1–9:
  - **FCW**: Chỉ xét tập đối tượng đã vượt qua cổng lọc *Strict Ego-Corridor Isolation* (Kịch bản 8 & 9), chọn mục tiêu gần nhất / nguy hiểm nhất theo `TTC` (Kalman CV 2x2 + Optical Looming) và cự ly `Z`.
  - **LDW**: Tự động `STANDBY` khi xe đứng yên (`STATIONARY`), đang ở trong giao lộ (`INTERSECTION`), mất cả 2 vạch, hoặc vừa hoàn tất chuyển làn chủ động; chỉ kích hoạt `WARNING_LEFT / RIGHT` khi độ lệch ngang vượt ngưỡng `0.70m` bền vững `>= 4` frame trên vạch tin cậy (`span >= 0.14`).

---

## 4. Đặc Tả Chi Tiết Từng Hàm & Lớp Chức Năng Chuyên Biệt

### 4.1. `compute_3d_normals_and_drivable_mask(depth_map, obj_mask, img_w, img_h)`
- **Mục tiêu**: Biến `DepthMap` thành bản đồ pháp tuyến 3D `(nx, ny, nz)`, cao độ `H_ground` tự hiệu chuẩn pitch và mặt nạ mặt đường đi được tĩnh `drivable_static` (bất biến độ dốc & bóng râm).
- **Đầu vào**: `depth_map (dh, dw)`, `obj_mask (dh, dw) bool`, `img_w`, `img_h`.
- **Thuật toán**:
  1. `z_smooth = cv2.GaussianBlur(depth_map, (3, 3), 0)` trên vùng ROI mặt đất `[y_start:dh, :]`.
  2. Tính `X, Y` từ Pinhole `K`; tính đạo hàm sai phân trung tâm `dP_u`, `dP_v` bằng vector hóa NumPy 2D; tính `ny_abs = |n_y|` từ tích có hướng chuẩn hóa.
  3. Tự hiệu chuẩn `h_ref = median(near_patch)` và tính `h_ground_roi`.
  4. `drivable_raw = (ny_abs >= 0.85) & (|h_ground_roi| <= curb_thresh + 0.008 * z_roi) & (~obj_roi) & (z_roi <= 50.0)`.
  5. `drivable_static = MORPH_CLOSE(drivable_raw, 7x1) & (~obj_roi)`.
- **Đầu ra**: Dict `{h_ground_roi, ny_abs_roi, drivable_static, z_roi, y_start, sx, sy}`.

### 4.2. `build_monocular_stixel_boundary(drivable_static, obj_roi, z_roi, y_start, sy, img_h)`
- **Mục tiêu**: Tạo đường biên không gian tự do 1D *Monocular Stixel* `(y_stixel_px[u], z_stixel_m[u])` cắt chính xác tại mép vỉa hè, bãi cỏ, hàng cọc hay tường chắn (bỏ qua xe động trong `obj_roi`).
- **Thuật toán**:
  1. Gom cột Stixel bước 4 pixel (từ `dw = 518` -> `~129` cột Stixel).
  2. Với mỗi cột Stixel `c`, quét từ đáy `h_roi_rows - 1` lên trên: bỏ qua các pixel thuộc `obj_roi` (xe động), ghi nhận hàng đầu tiên bắt đầu chuỗi `>= 3` hàng liên tiếp mà `drivable_static == False` và `~obj_roi == True` (vật cản tĩnh / vỉa hè / bãi cỏ).
  3. Lọc trung vị 1D (cửa sổ 5 cột Stixel) để khử gai nhiễu đơn lẻ và quy đổi về tọa độ pixel ảnh gốc `y_stixel_orig[c]`.
- **Đầu ra**: Mảng 1D `stixel_y_orig (N_cols,)`, `stixel_z_m (N_cols,)` + trích xuất `free_space_width_m` và `drivable_center_pts_norm` (chỉ lấy hàng có bề rộng `<= 9.5m`).

### 4.3. `EgoMotionVisualOdometry.update(frame_bgr, depth_map, objects_3d, dt=0.1)`
- **Mục tiêu**: Nâng cấp từ `EgoMotionStationaryEstimator` (v3.3) thành bộ đo hành trình thị giác đầy đủ: trả về đồng thời trạng thái `STATIONARY/MOVING`, vận tốc góc xoay `omega_rad_s`, vận tốc tiến `v_ego_mps` và độ cong quỹ đạo tức thời `kappa_ego`.
- **Thuật toán**:
  1. Lấy mẫu kênh G bước nhảy 4 (`310 x 94`), che 20% vùng trời và toàn bộ `objects_3d` BBox (giãn nở `6px`).
  2. Bám vết tối đa 40 điểm Shi-Tomasi bằng Lucas-Kanade (`winSize=(11,11)`, `maxLevel=1`).
  3. Tách tập điểm theo nửa trái (`u < sw/2`) và nửa phải (`u >= sw/2`) để khử đối xứng tịnh tiến khi tính `du_rot`:
     - Nếu cả 2 nửa đều có `>= 4` điểm: `du_rot = 0.5 * (median(du_left) + median(du_right))`.
     - Ngược lại: `du_rot = median(du_all)`.
  4. Tính `omega_raw = -(du_rot * stride) / (f_u * dt)`; làm mượt EMA `omega_ema = 0.35 * omega_raw + 0.65 * omega_ema`.
  5. Ước lượng `v_ego_mps` từ phân vị thay đổi độ sâu `dZ_static / dt` (ràng buộc vật lý `[0.0, 35.0] m/s`, EMA mượt).
  6. Cập nhật Hysteresis FSM `MOVING <-> STATIONARY`.
  7. Khi `not is_stationary` và `|omega_ema| > 0.06 rad/s`: tính `kappa_ego = clip(omega_ema / max(v_ego_mps, 3.5), -1/15.0, 1/15.0)`.
- **Đầu ra**: Dict `{state, is_stationary, static_flow_px, static_depth_delta_m, omega_rad_s, v_ego_mps, kappa_ego, tracked_bg_pts}`.

### 4.4. `RoadCurvatureEstimator.update(..., ego_motion=None)`
- **Mục tiêu**: Ước lượng thống nhất độ cong `kappa_ema`, bán kính cong `R_m`, hướng cua và điểm ôm cua `(Z_apex, X_apex)` bằng cách kết hợp 3 nguồn:
  1. Vạch làn vật lý (`Lane 1 / Lane 2`) khi đủ dài (`>= 5` điểm).
  2. Tâm đường phẳng 3D (`drivable_center_pts_norm`) khi mất vạch trên đoạn đường dài.
  3. **Độ cong Visual Odometry (`kappa_ego`)** khi vào cua gắt / ngã 3 / ngã tư không có vạch sơn (hoặc hòa trộn có trọng số khi `|omega_ema| > 0.10 rad/s` để phản ứng bẻ cua tức thì).

### 4.5. `clip_corridor_to_stixel_boundary(five_lane, stixel_y_orig, img_w, img_h)`
- **Mục tiêu**: Cắt cụt đỉnh `Lane L`, `Lane C`, `Lane R` theo đúng đường biên Stixel 1D **SAU** khi `CorridorTemporalSmoother` đã làm mượt đủ 53 hàng neo (bảo toàn 100% tính liên tục EMA).
- **Thuật toán**: Với mỗi điểm `(x_px, y_px)` trên đường `Lane C` (từ dưới lên), tra cứu biên Stixel tại cột tương ứng `y_limit = stixel_y_orig[col(x_px)]`; tìm ngưỡng cắt chung `y_clip` (làm mượt EMA và yêu cầu xác nhận 2 frame liên tiếp, chỉ cắt khi `y_clip > y_horizon + 12px` và giữ tối thiểu 6 hàng gần capo).

### 4.6. `check_strict_ego_corridor_gating(obj, lane_l_px, lane_r_px, curve_info, ego_motion)`
- **Mục tiêu**: Hiện thực hóa Kịch bản 8 & Kịch bản 9 — lọc chính xác mục tiêu `[EGO]`, loại bỏ 100% xe đậu 2 bên đường, xe làn kế bên và xe làn ngược chiều.
- **Thuật toán**:
  1. Tính độ lệch ngang 3D theo quỹ đạo cong: `X_rel_curve = obj.lateral_x_m - (heading_ema * Z + 0.5 * kappa_ema * Z^2)`.
  2. Kiểm tra **3-Point Ground-Patch** trên `[Lane L, Lane R]` đã uốn cong & cắt Stixel.
  3. **Nhánh VRU (`person / rider / bicycle / motor`, `Z <= 20m`)**: Kiểm tra thêm xu hướng vận tốc ngang hướng vào làn chủ (`X_rel_curve * v_lat_obj < 0`) để cho phép dung sai mở rộng `+18px`.
  4. **Nhánh Phương tiện (`car / truck / bus / van`)**:
     - Loại bỏ **xe ngược chiều đi đúng làn**: nếu `X_rel_curve < -1.30m` và `v_rel < -(v_ego + 3.0)` -> `False`.
     - Loại bỏ **xe đậu 2 bên đường & xe làn kế bên**: yêu cầu đồng thời `hits >= 2/3` điểm tiếp đất trong `[Lane L, Lane R]` **VÀ** `|X_rel_curve| <= lat_gate_m` (`1.25m` cho xe con, `1.45m` cho xe tải/buýt).

---

## 5. Sơ Đồ Kiến Trúc Tích Hợp & Ngân Sách Độ Trễ Mục Tiêu

```mermaid
flowchart TD
    IN["Khung hình RGB (1242x375)"] --> DET["Chặng 1: YOLOv10s + ByteTrack"]
    IN --> DEP["Chặng 2: DepthAnythingV2 FP16 (154x518)"]
    IN --> LAN["Chặng 3A: StandaloneUFLDv2 FP16"]

    DET -->|"BBox + Track ID"| DEP
    DET -->|"Dynamic obj_mask"| NORM["3D Surface Normals + H_ground Pitch-Calib"]
    DEP -->|"Metric Depth Map"| NORM
    DEP -->|"Objects 3D + Kalman TTC"| GATE["Chặng 4: Strict Ego-Corridor Gating & Dual ISO"]

    IN -->|"G-channel ::4 + LK Flow"| VO["EgoMotionVisualOdometry (v_ego, omega, STATIONARY, kappa_ego)"]
    DEP -->|"Static dZ ::4"| VO
    DET -->|"Dynamic obj_mask"| VO

    NORM -->|"drivable_static"| STIX["Monocular Stixel 1D Boundary (y_stixel, FreeSpace)"]
    LAN -->|"Raw 4 Lanes Dict"| FILT["3D Lane Filter (Normals + Curb + Shadow Invariant)"]
    NORM --> FILT

    FILT -->|"Lane 1 & Lane 2"| CURV["RoadCurvatureEstimator (Lanes + Stixel + kappa_ego)"]
    STIX -->|"3D Centerline"| CURV
    VO -->|"omega, kappa_ego, is_stationary"| CURV

    CURV -->|"kappa, R_m, Apex"| FIVE["build_five_lane_system (BEV Extrap + Curved Corridor)"]
    VO -->|"is_stationary"| SMOOTH["CorridorTemporalSmoother (Dynamic vs Stationary Anchor)"]
    FIVE --> SMOOTH
    STIX -->|"y_stixel_orig"| CLIP["clip_corridor_to_stixel_boundary (Sau EMA 53 hàng)"]
    SMOOTH --> CLIP

    CLIP -->|"Lane L / C / R đã uốn & cắt"| GATE
    CURV -->|"X_rel_curve"| GATE
    VO -->|"is_stationary, v_ego"| GATE
    GATE --> OUT["Cảnh báo kép FCW (ISO 15623) & LDW (ISO 17361) + JSONL"]
```

### Ngân sách độ trễ tính toán mục tiêu cho tầng hợp nhất (`Fus`)
| Thành phần trong tầng Hợp nhất (`Fus`) | Kỹ thuật tối ưu | Ngân sách mục tiêu |
| :--- | :--- | :---: |
| `compute_3d_normals_and_drivable_mask` | GaussianBlur `3x3` + Sai phân NumPy 2D trên `66 x 518` | `~0.9 – 1.2 ms` |
| `build_monocular_stixel_boundary` | Gom cột Stixel bước 4 (`129` cột) vector hóa | `~0.6 – 0.9 ms` |
| `EgoMotionVisualOdometry` | Stride 4 kênh G + 40 điểm LK (`maxLevel=1`) | `~1.8 – 2.3 ms` |
| `RoadCurvatureEstimator` + `build_five_lane_system` + `Smoother` + `Stixel Clip` | Vector hóa 1D trên 53 hàng neo | `~0.7 – 1.0 ms` |
| `Strict Ego-Corridor Gating` & `Dual ISO` | Hình học đại số trên `N_obj <= 20` | `~0.2 – 0.3 ms` |
| **Tổng tầng Hợp nhất (`Fus`)** | **Thuần NumPy / OpenCV C++** | **`~4.2 – 5.7 ms`** (Giữ vững E2E `~48–50 ms` / `>= 20 FPS` trên T4) |

---

## 6. Ma Trận Kiểm Thử Đơn Vị & Tiêu Chí Nghiệm Thu (Verification Matrix)

Trước khi thực thi trên 100% tập KITTI Tracking (834 frames), toàn bộ các hàm mới bắt buộc phải vượt qua bộ kiểm thử định lượng cục bộ và kiểm toán tĩnh:

| Mã Test | Kịch bản kiểm chứng | Tiêu chí đạt (`PASS`) |
| :--- | :--- | :--- |
| **UT-01** | Đường thẳng & Đường dốc lên `3.5° – 6.0°` | `ny_abs >= 0.88`, `stixel_clip = None` (0% cắt giả) |
| **UT-02** | Bó vỉa hè `20cm` & Bãi cỏ đối diện (ngã 3 `Seq 0001 f206`) | `stixel_y` cắt chính xác tại mép vỉa hè/bãi cỏ (sai số `<= 8px`) |
| **UT-03** | Cua phải 90° (`du < 0`) & Cua trái 90° (`du > 0`) không vạch | `omega` đúng dấu, `kappa_ego` bẻ cong `Lane L / C / R` đúng hướng cua |
| **UT-04** | Dừng đèn đỏ + Xe buýt cắt ngang + Đổi phơi sáng `+16` | `STATIONARY = True`, độ trôi `Lane C <= 1px`, `LDW = STANDBY` |
| **UT-05** | Ngã 4 rộng + Vạch `Lane 1` cụt giữa ảnh | `FreeSpace >= 12m`, `INTERSECTION = True`, ngoại suy BEV hết chữ S |
| **UT-06** | Bóng râm gắt trên mặt đường phẳng | `drivable_static` bảo toàn `>= 95%` diện tích mặt đường |
| **UT-07** | Xe đậu 2 bên đường, xe làn kế bên (khi vào cua) & xe ngược chiều | `in_ego_lane == False` (0% báo giả FCW), xe ngược chiều bị loại khỏi `LeadGate` |
| **UT-08** | VRU (người đi bộ / xe đạp) có `v_lat` băng vào làn chủ ở `Z = 10m` | `in_ego_lane == True`, kích hoạt `FCW:CAUTION` kịp thời |
| **AUDIT** | Kiểm toán tĩnh quy tắc dự án (`python scripts/audit_adas_rules.py`) | Thoát mã `0` (`PASS`), 8/8 cell AST hợp lệ |
