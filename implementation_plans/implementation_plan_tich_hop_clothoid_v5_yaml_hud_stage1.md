# Kế Hoạch Triển Khai Giai Đoạn 1 — Tích Hợp Động Học Clothoid `v5.0`, Cấu Hình Chuẩn `.yaml` 5 Khối, Tự Cân Chỉnh `FOE` & Bộ Kết Xuất `HUD` Đa Chế Độ Vào Hệ Thống Tích Hợp Toàn Diện

> **Tài liệu cơ sở lý thuyết**: `/KLTN-ADAS/reference/KIEN_TRUC_TICH_HOP_CLOTHOID_V5_YAML_CALIB_HUD_APP_ADAS.md` và `/KLTN-ADAS/reference/THUAT_TOAN_DONG_HOC_CLOTHOID_DEPTH_3D.md`  
> **Các tệp mã nguồn & cấu hình mục tiêu**:
> - `/KLTN-ADAS/configs/adas_default_config.yaml` (Tệp cấu hình hệ thống 5 khối chuẩn hóa)
> - `/KLTN-ADAS/scripts/adas_config_hud.py` (Bộ quản lý `.yaml`, tự cân chỉnh `OnlineCameraCalibrator` và bộ vẽ `ConfigurableHUDRenderer`)
> - `/KLTN-ADAS/scripts/clothoid_depth_vo.py` (Nâng cấp chuẩn hóa `dt` bất biến FPS, che nắp capo `hood_cutoff_y_px`, bù tiêu cự độ sâu & khử méo điểm KLT)
> - `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` (Hợp nhất không trùng lặp vào Cell 1, Cell 3, Cell 4, Cell 5)
> - `/KLTN-ADAS/scripts/offline_replay_benchmark.py` (Bộ kiểm định tích hợp ngoại tuyến 834 khung hình cho cả 7 cổng G1–G7 lẫn toàn bộ bất biến an toàn `FCW / LDW / VL2 / STATIONARY`)

---

## 1. Mục Tiêu Kỹ Thuật & Nguyên Tắc Chống Trùng Lặp / Chống Hồi Quy

1. **Xóa bỏ triệt để 6 xung đột kiến trúc giữa `Pipeline_test_18` và `Clothoid v5.0`**:
   - Đồng nhất hệ quy chiếu quang học `P2` thực (`horizon_y_px = 172.8540`, `x_cam_to_ego_m = +0.0622 m`) giữa hành lang Clothoid và đường `Virtual_Lane_2`.
   - Xóa hoàn toàn `EgoMotionVisualOdometry` cũ (`C4 = 49.11%`, `C2 Exit Lag = 13f`), thay thế 1-đổi-1 bằng `PinholeDepth3DVO + YawAccelerationKalman` của `v5.0`.
   - Loại bỏ xấp xỉ parabol bậc 2 và bộ lọc chồng 3 tầng trong `CorridorTemporalSmoother` đối với nhánh `synergistic_v3` (`CASE_3, CASE_4`); sử dụng trực tiếp chuỗi tọa độ tích phân Fresnel thuần túy + khóa bước nhảy tham số `(κ₀, γ)` của `v5.0` (chỉ đóng băng tọa độ `0.000 px` khi `is_stationary == True` và giữ thứ tự điểm `Chân trời → Capo`).
   - Rút gọn `ObjectMaskedRoadGeometryAnalyzer`: giữ nguyên lọc điểm neo vạch sơn 3D (`filter_raw_lanes_with_3d`), dữ liệu mặt nền cho `Virtual_Lane_2` và phát hiện giao lộ mở rộng (`is_intersection_open`); bỏ vòng lặp sinh `drivable_center_pts_norm` và cắt ngang `clip_y_px` phẳng gây xung đột với `_clip_projected` 3D.
   - Đồng bộ hóa cổng lọc mục tiêu trong làn `check_strict_ego_corridor_gating` bằng nội suy trực tiếp `x_ego_at_z` trên `center_bev` của hành lang thực tế.
   - Bảo toàn nguyên trạng 100% nhánh đối chứng `CASE_1` và `CASE_2` (`parallel_baseline`).

2. **Chuẩn hóa nền tảng hướng sản phẩm (Production-Ready cho Video bất kỳ, Windows PC & NVIDIA Jetson)**:
   - Thiết lập tệp `/KLTN-ADAS/configs/adas_default_config.yaml` gồm 5 khối độc lập (`camera_hardware`, `mounting_extrinsics`, `vehicle_kinematics`, `safety_iso_thresholds`, `hud_display`) kèm hàm đọc/lưu nguyên tử `load_adas_yaml` / `save_adas_yaml`.
   - Quy đổi mọi tốc độ giới hạn, cửa sổ xác nhận trạng thái và hằng số làm mượt theo `dt` thực tế (bất biến với `10 / 25 / 30 / 60 FPS`, đồng thời khớp 100% tại `dt = 0.10 s` của KITTI).
   - Bổ sung tham số cắt nắp capo `hood_cutoff_y_px`, hệ số bù tiêu cự độ sâu `depth_focal_ref_px`, khử méo điểm KLT tùy chọn `dist_coeffs` và bộ tự cân chỉnh đường chân trời `OnlineCameraCalibrator` từ điểm tụ luồng quang học (`FOE`).
   - Bổ sung cơ chế thu hồi bộ nhớ `TTL Pruning` (`track_ttl_seconds = 3.0 s`) cho toàn bộ các từ điển theo `track_id` trong `DepthTTCAdapter` và `MasterIntegratedPipeline` + cờ `profile_gpu_sync` để tắt các lệnh `cuda.synchronize()` trung gian khi chạy ứng dụng thực tế.
   - Tách rời bộ kết xuất giao diện `ConfigurableHUDRenderer` hỗ trợ 4 chế độ (`DRIVER_MINIMAL`, `ADAS_STANDARD`, `ENGINEERING_FULL`, `CUSTOM`) và công tắc bật/tắt riêng lẻ từng đường làn / lớp thông tin.

---

## 2. Phân Rã Chi Tiết Các Hạng Mục Thực Thi

### Hạng mục 1: Tệp cấu hình `/KLTN-ADAS/configs/adas_default_config.yaml` & `/KLTN-ADAS/scripts/adas_config_hud.py`
- Định nghĩa đầy đủ 5 khối cấu hình chuẩn công nghiệp, hỗ trợ nạp/ghi tệp `.yaml` (dùng `PyYAML` kèm bộ đọc/ghi dự phòng thuần Python để chạy tự túc 100% trên mọi môi trường).
- Cài đặt `OnlineCameraCalibrator`: tích lũy giao điểm luồng quang học nền tĩnh khi xe đi thẳng (`v_ego >= 3.5 m/s`, `|omega| < 0.025 rad/s`, `n_inliers >= 14`), ước lượng trung vị bền vững `(foe_u_px, foe_v_px)` và phần trăm hội tụ `0..100%`, hỗ trợ ghi cập nhật `horizon_y_px` trực tiếp vào tệp `.yaml`.
- Cài đặt `ConfigurableHUDRenderer`: quản lý bảng công tắc hiển thị theo `preset_mode` hoặc `CUSTOM`, kết xuất sạch từng lớp (`Lane 1`, `Lane 2`, `Virtual_Lane_2`, thảm & biên hành lang `Lane L/R`, đường tâm `Lane C`, hộp bao theo chế độ `OFF / IN_PATH_ONLY / ALL_OBJECTS`, Banner kỹ thuật, thông số động học, huy hiệu cảnh báo ISO `FCW / LDW` và lưới hướng dẫn hiệu chuẩn `Calibration Guides`).

### Hạng mục 2: Nâng cấp `/KLTN-ADAS/scripts/clothoid_depth_vo.py`
- Mở rộng `CameraIntrinsics` và `ClothoidVOConfig` nhận cấu hình trực tiếp từ `adas_config.yaml` (`horizon_y_px`, `hood_cutoff_y_px`, `depth_focal_ref_px`, `dist_coeffs`, `max_dx18_rate_mps`).
- Chuẩn hóa thời gian liên tục theo `dt` (với mốc tham chiếu `0.10 s` bảo toàn chính xác tuyệt đối kết quả thực nghiệm 834 khung KITTI).
- Mở rộng dải tích phân cung `s` ở đuôi xa lên `28.25 m` (bổ sung 4 điểm sau mốc `24.0 m`, giữ nguyên vẹn 24 bước đầu `[2.5 .. 24.0 m]`) để trên đường thẳng thông thoáng đỉnh hành lang chạm đúng trần chân trời mặt đất `y = 215 px`.

### Hạng mục 3: Tích hợp vào `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` & `/KLTN-ADAS/scripts/offline_replay_benchmark.py`
- **Cell 1**: Nạp (hoặc tự khởi tạo nếu chạy độc lập trên Kaggle) `adas_config.yaml`, ánh xạ đồng bộ sang `ADAS_CONFIG` và các hằng số toàn cục.
- **Cell 3**: Bổ sung `TTL Pruning` trong `DepthTTCAdapter`; đồng bộ chuẩn `P2` cho `build_virtual_lane2_from_depth`; bổ sung hàm dựng Hệ 5 Làn tích hợp Clothoid `v5.0` (`build_clothoid_five_lane_system`) kết hợp co ngót biên phải theo `Virtual_Lane_2` & xe đỗ 3D trong miền `Z <= 20 m`.
- **Cell 4**: Tích hợp động cơ `ClothoidDepthVOEngine` + `OnlineCameraCalibrator` + `ConfigurableHUDRenderer`, rút gọn phần dư thừa trong `ObjectMaskedRoadGeometryAnalyzer`, xóa `EgoMotionVisualOdometry` cũ và cập nhật nội suy `center_bev` trong `check_strict_ego_corridor_gating`.
- **Cell 5**: Chuyển Pha 2 sang gọi `ConfigurableHUDRenderer` đọc cấu hình từ `adas_config.yaml` và dùng `timestamp` thực của khung hình.

---

## 3. Cổng Kiểm Chứng Nghiệm Thu Tổng Hợp (Chống Hồi Quy 100%)

1. **7 Cổng Cứng Động Học Clothoid (G1–G7 trên 834 khung hình KITTI vs LiDAR 3D GT)**:
   - **G1**: `Global Max |ΔX_18m|/f <= 1.80 m`, `p99 <= 1.20 m` trên toàn bộ 834 khung.
   - **G2**: `0` lần đảo dấu ngang (`> 0.50 m`) khi cua/thoát cua.
   - **G3**: `Seq 0001` vùng cua hoạt động (`f0212–f0262`) đạt `BEV ADE <= 0.60 m, FDE <= 1.10 m`; `Seq 0000` đạt `ADE <= 0.80 m`.
   - **G4**: Đường thẳng `C4 < 5.0%` (giảm từ `49.11%` của `Test 18`) và `C2 Exit Lag <= 1` khung tại `f0245` (giảm từ `13` khung).
   - **G5**: Trích xuất kênh trống 3D hợp lệ `> 90%`.
   - **G6**: Tổng thời gian CPU tầng hợp nhất toàn diện (`Road Normals + Filter Lanes + VL2 + Clothoid VO v5.0 + Gating`) nhanh và gọn nhẹ.
   - **G7**: Soi trực quan chuỗi ảnh đầy đủ 5 làn + `VL2` + `[EGO]` + 4 chế độ `HUD Preset / Custom`.
2. **Bất biến An toàn Hệ thống Tích hợp (`Master Pipeline Safety Invariants`)**:
   - `Seq 0000`: Bảo toàn cảnh báo `FCW` người đi xe đạp trong làn (`0` vẽ `VL2` đè lên VRU).
   - `Seq 0001 & 0002`: `0` cảnh báo `FCW` giả từ xe đỗ hai bên đường hoặc xe làn kế bên; `0` bất đồng bộ màu `LDW / VL2`.
   - `Seq 0002`: Đứng yên chờ đèn đỏ (`f0160–f0232`) đạt `0.000 px` trôi dạt hành lang.
   - Kiểm thử tự động `OnlineCameraCalibrator` (hội tụ `FOE` trên đoạn đi thẳng `Seq 0001` sai lệch `< 3.5 px`), đọc/ghi `.yaml`, `TTL Pruning`, cú pháp AST 8/8 Cell và `python scripts/audit_adas_rules.py` thoát mã `0` (`PASS`).
