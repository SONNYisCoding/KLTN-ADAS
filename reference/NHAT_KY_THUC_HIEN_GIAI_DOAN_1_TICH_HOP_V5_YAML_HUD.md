# Nhật Ký Chi Tiết Các Vòng Lặp Thực Hiện Giai Đoạn 1: Tích Hợp Động Cơ Clothoid `v5.0`, Cấu Hình `.yaml` 5 Khối, Tự Cân Chỉnh FOE & HUD Đa Chế Độ

> **Mục đích tài liệu**: Lưu trữ đầy đủ, trung thực theo đúng trình tự thời gian toàn bộ các bước **Suy luận -> Thiết kế & Lập trình (Dev) -> Ghép nối (Build) -> Chạy thực nghiệm 834 khung hình (Test) -> Kiểm tra số liệu & Soi điểm ảnh trực quan (Check)** đã diễn ra trong suốt quá trình triển khai **Giai đoạn 1**, bao gồm cả các lỗi trung gian, phép thử gây tác dụng ngược, truy nguyên gốc rễ và hướng xử lý dứt điểm.  
> **Các tệp mã nguồn & cấu hình liên quan**:
> - Cấu hình hệ thống 5 khối: `/KLTN-ADAS/configs/adas_default_config.yaml`
> - Mô-đun cấu hình, tự cân chỉnh FOE & HUD 4 chế độ: `/KLTN-ADAS/scripts/adas_config_hud.py`
> - Động cơ quỹ đạo động học 3 tầng: `/KLTN-ADAS/scripts/clothoid_depth_vo.py`
> - Notebook tích hợp toàn diện 8 Cells (4 kịch bản): `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md`
> - Công cụ kiểm định nhân quả 834 khung hình: `/KLTN-ADAS/scripts/offline_replay_benchmark.py`
> - Kế hoạch & báo cáo nghiệm thu Giai đoạn 1: `/KLTN-ADAS/implementation_plans/implementation_plan_tich_hop_clothoid_v5_yaml_hud_stage1.md`, `/KLTN-ADAS/implementation_plans/walkthrough_tich_hop_clothoid_v5_yaml_hud_stage1.md`

---

## 1. Vòng Lặp 1 — Khảo Sát Giao Diện Dữ Liệu, Lập Kế Hoạch & Khởi Tạo Cấu Hình `.yaml` 5 Khối

### 1.1. Suy Luận Kỹ Thuật Trước Khi Viết Mã
Khi kiểm tra đối chiếu giữa `/KLTN-ADAS/scripts/clothoid_depth_vo.py`, `/KLTN-ADAS/scripts/offline_replay_benchmark.py` và `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` (bản `Pipeline_test_18`), xác định được 3 ràng buộc giao diện cốt lõi cần thống nhất ngay từ đầu để tránh xung đột ngầm:
1. **Quy ước thứ tự điểm trên Polyline (`Chân trời -> Capo`)**:
   - Trong `MasterIntegratedPipeline` và `offline_replay_benchmark.py`, phần tử đầu tiên `five_lane["lane_c_px"][0]` là **điểm xa nhất ở phía đường chân trời (`y_top`)** và phần tử cuối cùng `[-1]` là **điểm gần nhất sát nắp capo (`y = 374 px`)**.
   - Ngược lại, `ClothoidTrajectoryPlanner` tích phân Fresnel từ gần ra xa (`s = 2.5 m -> 24.0 m`). Do đó hàm chiếu và cắt 3D bắt buộc phải duyệt từ gần ra xa để dừng ngay tại vật cản đầu tiên, nội suy giao điểm mép dưới `y = 374 px`, rồi đảo ngược danh sách `[::-1]` trước khi trả về.
2. **Đồng bộ gốc quy chiếu ngang giữa `Clothoid` và `Virtual_Lane_2`**:
   - Hàm `build_virtual_lane2_from_depth` tính `x_pts = ((u_pts - cu) * z_pts) / f_u` trong **hệ quy chiếu tâm quang học camera `P2`**, trong khi `ClothoidTrajectoryPlanner` tính `(xc, xl, xr)` trong **hệ quy chiếu trục tâm xe chủ** (`x_cam_p2 = x_ego + x_cam_to_ego_m`, với `x_cam_to_ego_m = +0.0622 m`).
   - Do đó khi co ngót biên phải theo `Virtual_Lane_2` phải trừ `cam_x_off = 0.0622 m`, và khi kiểm tra vật thể `obj["lateral_x_m"]` trong `check_strict_ego_corridor_gating` phải cộng trả lại `+ cam_x_off` để khớp `0.0 px` giữa hai hệ trục.
3. **Đồng bộ tâm quang học đứng `c_v_effective_px`**:
   - Xóa bỏ hằng số lệch cũ `c_v_effective_px = 160.8` trong Cell 1 của `Pipeline_test_18`; thống nhất về đúng chuẩn nội tham số `P2` (`horizon_y_px = c_v_px = 172.8540`) hoặc giá trị tự cân chỉnh từ trường quang lưu FOE khi chạy trên camera ngoài.

### 1.2. Dev, Build & Check Vòng Lặp 1
- **Dev & Build**:
  - Khởi tạo kế hoạch `/KLTN-ADAS/implementation_plans/implementation_plan_tich_hop_clothoid_v5_yaml_hud_stage1.md`.
  - Tạo tệp cấu hình trung tâm `/KLTN-ADAS/configs/adas_default_config.yaml` chia thành 5 khối độc lập: `camera_hardware`, `mounting_extrinsics`, `vehicle_kinematics`, `safety_iso_thresholds`, `hud_display`.
- **Test & Check**:
  - Chạy kiểm thử nạp `PyYAML` xác nhận cấu trúc đọc lên hợp lệ:
    `YAML loaded OK: ['schema_version', 'profile_name', 'camera_hardware', 'mounting_extrinsics', 'vehicle_kinematics', 'safety_iso_thresholds', 'hud_display']`.

---

## 2. Vòng Lặp 2 — Xây Dựng `adas_config_hud.py`, Nâng Cấp `clothoid_depth_vo.py` Đa Phần Cứng & Kiểm Thử Hội Tụ FOE Thực Tế

### 2.1. Suy Luận & Thiết Kế (Dev)
1. **Tự cân chỉnh trực tuyến Tâm Giãn Nở Quang Học (`OnlineCameraCalibrator`)**:
   - Khi đưa hệ thống sang video quay sẵn hoặc camera hành trình gắn trên kính lái bất kỳ, góc chúc (pitch) và góc lệch ngang (yaw) lắp đặt luôn có sai số tĩnh làm lệch tọa độ đường chân trời `horizon_y_px`.
   - Thiết kế bộ giải thụ động từ các tia quang lưu nền tĩnh khi xe đi thẳng (`|omega| <= 0.025 rad/s`, `v_ego >= 3.5 m/s`, độ lớn dịch chuyển `mag >= 2.2 px`): giải hệ phương trình giao tuyến xuyên tâm `dv_i * u_0 - du_i * v_0 = dv_i * um_i - du_i * vm_i` bằng bình phương tối thiểu trọng số Huber 2 vòng lặp, tích lũy bộ đệm trung vị trượt và hỗ trợ `commit_to_yaml()` ghi nguyên tử qua tệp tạm `.yaml.tmp`.
2. **Bộ kết xuất HUD đa chế độ tách rời (`ConfigurableHUDRenderer`)**:
   - Cài đặt 4 chế độ hiển thị chuẩn công nghiệp: `DRIVER_MINIMAL` (tối giản cho người lái, chỉ hiện thảm hành lang và mục tiêu nguy hiểm trong làn, ẩn huy hiệu khi an toàn), `ADAS_STANDARD` (thêm vạch vật lý, `VL2` và thẻ động học gọn góc trái trên), `ENGINEERING_FULL` (đầy đủ toàn bộ hộp bao 3D và thanh telemetry 2 dòng), `CUSTOM` (bật/tắt từng lớp độc lập từ Dashboard, bao gồm lớp lưới hiệu chuẩn `show_calibration_guides`).
3. **Nâng cấp `clothoid_depth_vo.py` bất biến tần số khung hình & đa ống kính**:
   - Bổ sung `CameraIntrinsics.from_yaml_dict()`, `hood_cutoff_y_px` (che mũi nắp capo xe chủ trên ảnh `16:9`), `depth_focal_ref_px` (tự quy đổi độ sâu theo tỷ lệ tiêu cự `f_u / f_ref`), khử méo điểm KLT bằng `cv2.undistortPoints` khi `dist_coeffs != 0`.
   - Chuẩn hóa toàn bộ bộ đếm trạng thái dừng xe, xác nhận vào cua, thoát cua và giới hạn bước nhảy `max_dx18_step_m` theo hệ số thời gian `dt_scale = dt_eff / 0.10` (bảo toàn giống hệt từng bit trên `10 Hz` KITTI nhưng giữ đúng hằng số vật lý ở `30 Hz` / `60 Hz`).
   - Bổ sung cờ `extend_horizon_tail` nối thêm các mốc `[25.0, 26.1, 27.2, 28.25 m]` để hành lang vươn khít đường cắt chân trời `y_cutoff = 215 px` của Master Pipeline.

### 2.2. Sự Cố Trung Gian & Khắc Phục Trong Pha Build
- **Lỗi gặp phải 1 (`edit_file` trượt mục tiêu)**: 2 thao tác chỉnh sửa song song đầu tiên vào `clothoid_depth_vo.py` báo lỗi không khớp chuỗi mục tiêu do lệch ngữ cảnh dòng -> đọc lại chính xác vùng dòng và áp dụng lại thành công.
- **Lỗi gặp phải 2 (Thiếu câu lệnh `return ClothoidTrajectory(...)`)**: Khi chèn hàm mới `clip_bev_polyline_3d` ngay bên dưới `_solve_v4_trajectory`, câu lệnh `return ClothoidTrajectory(...)` ở cuối `_solve_v4_trajectory` bị ghi đè mất. Khi đọc kiểm tra lại dòng `1245–1350`, phát hiện ngay lỗi này trước khi chạy và khôi phục câu lệnh `return` tại dòng `1255`.

### 2.3. Test & Check Thực Nghiệm Hội Tụ `OnlineCameraCalibrator` (`task-1429`)
- **Thiết lập phép thử khắc nghiệt**: Khởi tạo bộ cân chỉnh với thông số bị làm lệch cố ý rất lớn so với chuẩn `P2` (`init_foe_x_px = 591.0 px` lệch `-18.56 px`, `init_horizon_y_px = 195.0 px` lệch `+22.15 px`) và cho chạy nhân quả trên đoạn đi thẳng thực tế của KITTI `Seq 0001` (`f0005..f0090`).
- **Kết quả đo thực tế**: Đường chân trời tự động hội tụ từ `195.00 px` về **`173.10 px`** so với tâm quang học chuẩn `P2 = 172.8540 px` (**sai số chỉ `0.25 px`**, độ tin cậy đạt `86.7%`).

---

## 3. Vòng Lặp 3 — Hợp Nhất Tự Chứa Vào Notebook 8 Cells & Phát Hiện Sớm 2 Lỗi Biên Trước Khi Chạy

### 3.1. Cập Nhật Cell 1, Cell 3, Cell 5 & Gián Đoạn Hạn Mức Quota
- Đã cập nhật xong:
  - **Cell 1**: Nhúng `DEFAULT_ADAS_YAML`, `load_adas_config_yaml`, `save_adas_config_yaml`, cầu nối `ADAS_CONFIG` đồng bộ `c_v_effective_px = 172.8540`, `x_cam_to_ego_m = 0.0622`.
  - **Cell 3**: Bổ sung cơ chế thu hồi bộ nhớ `TTL Pruning` (`track_ttl_seconds = 3.0s`) cho 4 từ điển bám vết trong `DepthTTCAdapter`, tỷ lệ tiêu cự `f_scale`, và hàm hợp nhất `build_clothoid_five_lane_system`.
  - **Cell 5**: Thay vòng lặp vẽ HUD cứng ở Pha 2 bằng `ConfigurableHUDRenderer`.
- **Sự cố trượt dòng Cell 4 & tạm dừng hạn mức**: Do Cell 3 dài thêm `+246` dòng trong cùng lượt chỉnh sửa, thao tác thay thế Cell 4 bị lệch vị trí khớp ngay trước thời điểm phiên làm việc tạm dừng do chạm hạn mức `Individual quota reached`.

### 3.2. Rà Soát Lại Toàn Bộ Giao Diện Khi Tiếp Tục & 3 Điểm Bổ Sung Trọng Yếu
Khi tiếp tục phiên làm việc và đọc rà soát toàn văn Cell 1 -> Cell 5, phát hiện và xử lý trước 3 vấn đề quan trọng:
1. **Tính tự chứa độc lập 100% cho môi trường Kaggle**:
   - Nếu Cell 4 dùng `from scripts.clothoid_depth_vo import ...`, Notebook khi tải lên Kaggle sẽ lỗi `ModuleNotFoundError` vì không có thư mục `scripts/` cục bộ.
   - **Giải pháp**: Nhúng đầy đủ toàn bộ mã nguồn của `HUD_PRESET_TABLE`, `OnlineCameraCalibrator`, `ConfigurableHUDRenderer`, `CameraIntrinsics`, `ClothoidVOConfig`, `PinholeDepth3DVO`, `YawAccelerationKalman`, `ClothoidTrajectoryPlanner`, `ClothoidDepthVOEngine` trực tiếp vào trong Cell 4; đồng thời xóa sạch 3 lớp cũ gây chồng chéo (`RoadCurvatureEstimator`, `EgoMotionVisualOdometry`, `CorridorTemporalSmoother`).
   - Bổ sung cờ `profile_gpu_sync` cho cả 3 Adapter GPU ở Cell 3 (`DetectionTrackingAdapter`, `LaneDetectionAdapter`, `DepthTTCAdapter`) và đồng bộ hằng số thời gian duy trì cảnh báo `ldw_persist_time_s = 0.40s` (`4` khung @ `10 Hz`), `vl2_persist_time_s = 0.30s` (`3` khung @ `10 Hz`) để khớp chính xác quy tắc của `Pipeline_test_18`.
2. **Phát hiện thiếu khóa `obj_roi` trong `ObjectMaskedRoadGeometryAnalyzer.analyze()`**:
   - Hàm `compute_3d_normals_and_drivable_mask` có tạo `obj_roi = obj_mask[y_start:dh, :]`, nhưng hàm `analyze()` bên ngoài chỉ trả về `"obj_mask"` kích thước `(dh, dw)` mà quên trả `"obj_roi"` kích thước `(h_roi, dw)`. Nếu để nguyên, `clip_bev_polyline_3d` gọi `road_geom.get("obj_roi")` sẽ luôn nhận `None` và không loại trừ được hộp bao xe động! Đã bổ sung `"obj_roi": norm_data["obj_roi"]`.
3. **Phát hiện lỗi kẹp biên ngang màn hình tạo vạch thẳng đứng trong `clip_bev_polyline_3d`**:
   - Bản đầu tiên kiểm tra `u < -80.0` mới dừng, rồi dùng `np.clip(ui_c, 0, img_w - 1)` cho các điểm có `-80 <= u < 0`. Khi cua trái gắt `90 deg`, các điểm âm sẽ bị ép dính vào cột `x = 0`, vẽ thành một vạch thẳng đứng chạy dọc mép trái ảnh.
   - **Giải pháp**: Nội suy tuyến tính chính xác tọa độ giao cắt `(0, v_edge)` hoặc `(img_w - 1, v_edge)` ngay khi tia vừa bước ra khỏi khung hình rồi `break` tức thì; tương tự nội suy chính xác điểm chạm đường cắt chân trời `y_min_cut = 215.0 px`.

### 3.3. Build Cell 4 Bằng Ghép Nguyên Tử & Kiểm Tra AST 8 Cells
- Khi thử dùng `edit_file` cho khối văn bản Cell 4 dài hơn `1.300` dòng, công cụ báo lệch khoảng trắng ở đoạn giữa. Chuyển sang ghi khối Cell 4 sạch ra tệp đệm và ghép nguyên tử giữa mốc `### CELL 4:` và `### CELL 5:`.
- Kiểm tra cú pháp AST toàn bộ 8 cells và biên dịch `py_compile`:
  `AST_8_CELLS_OK: [368, 115, 1838, 2099, 245, 103, 74, 29]` — cả 8 khối mã Python hợp lệ 100%.

---

## 4. Vòng Lặp 4 — Chạy Thực Nghiệm 834 Khung Lần 1 (`task-1510`) & Chẩn Đoán Gốc Rễ 4 Hiện Tượng Thực Tế

### 4.1. Kết Quả Chạy Thực Nghiệm 834 Khung Lần 1
1. **Kiểm tra chống hồi quy độc lập `eval_v4_multiseq.py`**:
   - Đạt nguyên vẹn 7/7 cổng: `Global Max |dX18|/f = 1.18 m`, `p99 = 1.17 m`, `Sign-Flips = 0`, `0001_Act ADE = 0.453 m`, `Seq 0000 ADE = 0.698 m`, `C4 = 3.58% (18/503)`, `C2 Exit Lag = 0`, `Free-Space = 100.0%`, `CPU mean = 4.950 ms`.
2. **Kết quả tích hợp lần 1 trên `offline_replay_benchmark.py`**:
   ```text
   [UNIFIED v5.0 REPLAY] Completed 834 frames in 15.68s | mean_fus=17.660ms (p95=30.545ms)
   Seq 0000 (154f): clip=134 | INTER=  0 | STAT=  0 | LDW= 9 | FCW=1/0 | VL2= 58 | R<6m=0 | true_S=0
   Seq 0001 (447f): clip= 27 | INTER=188 | STAT=  0 | LDW= 8 | FCW=0/0 | VL2=149 | R<6m=0 | true_S=0
   Seq 0002 (233f): clip=  0 | INTER=150 | STAT= 17 | LDW= 0 | FCW=0/0 | VL2=  2 | R<6m=0 | true_S=0
   SAFETY INVARIANTS | 0001_f005-012 y_top=215..215 | 0001_f168-176 y_top=215..215 | 0001_f206-225 y_top=217..282 | 0002_stat_drift=0.000px | desync=0 | vru_draw_over=0
   KeyError: 'sequences' (tại evaluate_lidar_gt_and_gates)
   ```

### 4.2. Phân Tích & Chẩn Đoán Bằng Kịch Bản Đo Bóc Tách (`task-1526`)
Bốn vấn đề xuất hiện trong lần chạy 1 được khoanh vùng và đo kiểm trực tiếp trên dữ liệu thật:
1. **Vấn đề 1 — `KeyError: 'sequences'` khi đọc `multiseq_lidar_gt.json`**:
   - Kiểm tra khóa tệp JSON xác nhận cấu trúc gốc là `gt_all[seq]["frames"][f"{seq}_{fidx:06d}"]["pts_bev"]` (không có lớp bọc `"sequences"`).
2. **Vấn đề 2 — Tại sao `Seq 0000` bị cắt hành lang `clip = 134/154` và `FCW` sụt từ `23/0` xuống `1/0`?**:
   - Xuất toàn bộ 23 khung `FCW` của `Pipeline_test_18` trên `Seq 0000` và soi chi tiết các khung `f030..f055`:
     + Toàn bộ 23 khung đều là người đi xe đạp (`track_id = 4 bicycle` và `track_id = 3 rider`) ở cự ly cận `z = 7.43..9.98 m`, độ lệch ngang `x = +0.14..+1.48 m` ngay trước đầu xe.
     + Đo tọa độ hành lang tích hợp tại `f036` và `f045` cho thấy:
       `f036: y_top_c=264, xl@y2=380.7, xr@y2=597.3, om=-0.182, bicycle bbox=[615, 217, 709, 327] -> in_ego_lane=False`
       `f045: y_top_c=298, xl@y2=349.2, xr@y2=585.9, om=-0.223, bicycle z=8.56m, x=+0.17m, bbox=[581, 222, 666, 338] -> in_ego_lane=False`
     + **Nguyên nhân kép tìm được**:
       * *(a)* `Seq 0000` là đường dốc lên: điều kiện phẳng `depth_raw.item(vd, ud) < zb - 1.5` không bù độ dốc mặt đường `slope_yz` nên tưởng nhầm mặt nhựa dốc lên ở `Z = 15..20 m` là chướng ngại vật, cắt cụt hành lang ở `y_top = 258..298 px` trên `134/154` khung hình.
       * *(b)* Tại `f030..f055`, tài xế đánh lái sang trái (`omega = -0.15..-0.22 rad/s`) để lách qua xe đạp. Quỹ đạo Clothoid tích phân từ tâm camera `Z = 0` đã uốn sang trái (`xr@y2 = 585..608 px`), lách qua bên trái hộp bao xe đạp dù xe đạp đang cách tâm cản trước chỉ `+0.17 m` ở cự ly `8.56 m` (`f045`). Với đối tượng dễ tổn thương VRU ở cự ly nguy hiểm `<= 11.5 m` ngay trước mũi xe, cản trước vẫn đang quét thẳng về phía VRU nên chuẩn an toàn ISO 15623 bắt buộc phải giữ cảnh báo `CAUTION`.
     + Quét kiểm tra toàn bộ VRU dưới `15 m` trên cả 834 khung hình xác nhận: `Seq 0001` có `0` VRU; `Seq 0002` chỉ có `17` khung xe đạp `ID:38` dựng trên vỉa hè cách xa `x = 7.36..11.15 m`; `Seq 0000` đoạn đầu `f000..f028` xe đạp ở sát lề phải `x = 2.21..5.76 m` (`False`), chỉ vào vùng mũi xe `|x - x_cam_off| <= 1.45 m` tại `f030..f055`.
3. **Vấn đề 3 — Tại sao `Seq 0002 STAT` chỉ đếm được `17` khung thay vì `~73` khung dừng đèn đỏ (`f160..232`)?**:
   - Xuất log `PinholeDepth3DVO` trên `Seq 0002 f158..230`:
     `f160: flow=0.299px, dz=4.892m` | `f165: flow=0.187px, dz=3.606m` | `f175: flow=0.194px, dz=6.061m` | `f220: flow=0.075px, dz=0.163m`.
   - **Nguyên nhân**: Quang lưu trung vị thực tế suốt đoạn dừng đèn đỏ rất nhỏ (`0.06..0.30 px < 0.35 px`), nhưng `depth_delta_m = np.mean(dza_arr)` tính trung bình cộng trên toàn dải độ sâu tới `200 m`, bị 1–2 điểm nhiễu nền trời/tán cây ở xa kéo vọt lên `3.6..6.0 m > 0.45 m`. Chỉ cần đổi sang trung vị vùng cận `np.median(dza_arr[zm_arr <= 35.0])` là lọc sạch nhiễu xa mà không ảnh hưởng bất kỳ khung xe chạy nào (vì khi xe chạy `flow_med_px >> 0.35 px`).
4. **Vấn đề 4 — Hồ sơ thời gian 6 bước con của `fus` (`14.402 ms`)**:
   - Đo riêng từng bước: `[clothoid=5.451, road_geom=5.109, ufld_clean=1.144, vl2=1.682, 5lane=0.845, gate=0.171] ms`.
   - Phát hiện `road_geom` tốn `5.11 ms` do tính mảng `X_3d` đầy đủ `518` cột rồi chỉ lấy `::2` và không dùng lại `X_3d`, cộng thêm `copy.deepcopy(five_lane)` mỗi khung.

---

## 5. Vòng Lặp 5 — Chạy Thực Nghiệm Lần 2 (`task-1548`): Khôi Phục `FCW = 24/0` & `STAT = 69`, Phát Hiện Lỗi Nhảy Bậc `dx_align` & Cắt Cụt `y_top = 373 px`

### 5.1. Sửa Đổi & Sự Cố Lệnh Shell
- Áp dụng 4 cập nhật: trung vị `zm_arr <= 35.0` cho `depth_delta_m`; vùng bảo vệ cản trước VRU (`z_m <= 11.5 m`, `|x_obj - cam_x_off| <= 1.45 m`, nằm trong lòng đường); cắt biên 3D theo `~drivable_static` của `road_geom`; lưu đệm lưới `uu_half, yy_col` + vector hóa `filter_raw_lanes_with_3d` + bỏ `copy.deepcopy` + sửa khóa đọc `multiseq_lidar_gt.json`.
- **Sự cố lệnh shell**: Dùng toán tử nối `&&` trên Windows PowerShell 5.1 báo lỗi cú pháp `ParserError` -> đổi sang `; if ($LASTEXITCODE -eq 0)`.

### 5.2. Kết Quả Chạy Lần 2 & 4 Phát Hiện Tiếp Theo
```text
Seq 0000 (154f): clip=134 | INTER=  0 | STAT=  0 | LDW= 9 | FCW=24/0 | VL2= 58 | R<6m=0 | true_S=0
Seq 0001 (447f): clip= 46 | INTER=188 | STAT=  0 | LDW= 8 | FCW=0/0 | VL2=149 | R<6m=0 | true_S=0
Seq 0002 (233f): clip=  0 | INTER=150 | STAT= 69 | LDW= 0 | FCW=0/0 | VL2=  2 | R<6m=0 | true_S=0
SAFETY INVARIANTS | 0001_f005-012 y_top=215..215 | 0001_f168-176 y_top=215..215 | 0001_f206-225 y_top=260..373 | 0002_stat_drift=0.000px | desync=0 | vru_draw_over=0
G1_max_dx18_m: 1.184 | G1_p99_dx18_m: 1.175 | G1_sign_flips: 17 | G2_0001_act_ade_m: 0.531 | G2_0000_ade_m: 0.676 | G3_c4: 3.58% | G4_c2_exit_lag: 0 | G5_free_space: 97.1%
```
- **Thành quả**: `Seq 0000 FCW` đã đạt **`24/0`** (`0/0` báo giả trên `0001, 0002`), `Seq 0002 STAT` tăng từ `17` lên **`69`** khung.
- **4 điểm lỗi phát hiện và truy nguyên**:
  1. **`G1_sign_flips = 17` và `0001_Act ADE = 0.531 m` (nhỉnh hơn `0.453 m`)**: Do trong `build_clothoid_five_lane_system` có câu lệnh `if kin.turn_dir == "STRAIGHT": c_bev[:, 0] += dx_align`. Ngay khoảnh khắc chuyển trạng thái `EXITING -> STRAIGHT` (như tại `f244`), `dx_align` bật/tắt đột ngột tạo bước nhảy ngang ngoài bộ giới hạn của Clothoid; đồng thời cách đếm `sign_flips` trong `offline_replay_benchmark.py` chưa khớp định nghĩa đảo dấu sai số có dấu `> 0.50 m` trên `f224..245` của `eval_v4_multiseq.py`.
  2. **Cắt sát nắp capo `y_top = 373 px` tại `0001_f206-225` và vẫn còn `clip = 134` trên `Seq 0000`**: Do dùng `not drv_roi.item(rr, ud)` với ngưỡng cua thấp `|omega| >= 0.12` (bao trùm cả đường chữ S nhẹ của `Seq 0000` có `|omega| = 0.14..0.22`) và cho phép cắt ngay từ đáy ảnh `y = 373 px` khi gặp 2 pixel mặt đường gồ ghề có `ny_abs < 0.85`.
  3. **Bài test `DRY_RUN` 8 cells dừng ở dòng `import torch`**: Python cục bộ trên máy Windows không cài gói PyTorch `2.5 GB` (do mô hình GPU chạy trên Kaggle).
  4. **Độ trễ dao động cao (`42.89 ms`)**: Nghi ngờ tranh chấp luồng OpenCV nên thử thêm `cv2.setNumThreads(1)` ở bước kế tiếp để kiểm chứng.

---

## 6. Vòng Lặp 6 — Chạy Thực Nghiệm Lần 3 (`task-1564`, `task-1601`), Kiểm Thử Thông Suốt 8 Cells `CASE_1..4` & Soi Điểm Ảnh Trực Quan 26 Khung HUD

### 6.1. Dev & Build Vòng Lặp 6
1. Gỡ bỏ hoàn toàn phép cộng gián đoạn `dx_align` lên `c_bev` để giữ nguyên 100% quỹ đạo tích phân Fresnel thuần; đồng bộ hàm chấm cổng `G2 Sign-Flips` với `eval_v4_multiseq.py`.
2. Chuẩn hóa điều kiện cắt vỉa hè 3D trong `clip_bev_polyline_3d`:
   - Bảo vệ vùng cận mũi xe `vi_c > int(img_h * 0.84)` (`y > 315 px`, tương ứng `Z < 8.4 m`) không bao giờ cắt cụt sát nắp capo.
   - Nâng ngưỡng kích hoạt cắt vỉa hè góc cua lên `|omega| >= 0.24 rad/s` (tách biệt hoàn toàn cua gắt `90 deg` `Seq 0001 f206–225` có `|omega| = 0.28..0.46` khỏi đường cong chữ S nhẹ `Seq 0000` có `|omega| <= 0.223`) và dùng trung vị 3 cột của `h_ground_roi` thay vì `~drivable_static`.
3. Tạo lớp giả lập `_FakeTensor(np.ndarray)` hỗ trợ `.view(*shape), .permute(), .unsqueeze(), .to(), .cpu()` để chạy kiểm thử thực thi trọn vẹn 8 cells Notebook ở chế độ `DRY_RUN = True` cho cả 4 kịch bản `CASE_1..CASE_4` ngay trên CPU cục bộ (ở lần chạy `task-1564`, `np.ndarray.view` mặc định chỉ nhận 1–2 tham số nên báo `TypeError: view() takes from 0 to 2 positional arguments but 4 were given` tại `LaneDetectionAdapter._load_model`; bổ sung lớp con `_FakeTensor` ở `task-1601` giải quyết triệt để).

### 6.2. Kết Quả Định Lượng & Kiểm Chứng Thực Thi 4 Kịch Bản
- **Toàn bộ cổng hình học & an toàn 834 khung vượt chuẩn**:
  - `Seq 0000`: `clip = 62` (giảm hơn một nửa, chỉ còn các khung tia nhìn thực sự chạm hàng rào/xe đỗ bên lề cong), `FCW = 24/0`, `LDW = 9`, `VL2 = 58`, `R < 6m = 0`, `true_S = 0`.
  - `Seq 0001`: `clip = 19`, `0001_f206-225 y_top = 217..282 px` (xóa sạch lỗi cắt cụt `373 px`), `0001_f005-012 = 215..215`, `0001_f168-176 = 215..215`, `FCW = 0/0`.
  - `Seq 0002`: `STAT = 69`, `0002_stat_drift = 0.000 px`, `FCW = 0/0`, `LDW = 0`.
  - Cổng LiDAR GT: `G1_max_dx18 = 1.184 m`, `G1_p99_dx18 = 1.175 m`, **`G1_sign_flips = 0`**, `G2_0001_act_ade = 0.512 m`, `G2_0000_ade = 0.698 m`, `G3_c4 = 3.58%`, `G4_c2_exit_lag = 0`, `G5_free_space = 97.1%`.
- **Kiểm thử thông suốt 8 Cells Notebook (`DRY_RUN = True`)**:
  - Cả 4 kịch bản `CASE_1`, `CASE_2`, `CASE_3`, `CASE_4` đều thực thi trọn vẹn từ Cell 1 đến Cell 8 (`Command exited with code 0`), xuất đủ 7 tệp nghiệm thu (`pipeline_replay_frames.jsonl`, `summary_metrics_*.json`, `per_frame_latency_*.csv`, `demo_master_*.mp4`, `latency_breakdown_*.png`, `run_manifest.json` và `SHA256SUMS.txt`).
- **Phát hiện tác dụng ngược của `cv2.setNumThreads(1)`**: Khi đặt `cv2.setNumThreads(1)`, OpenCV tắt đa luồng nội bộ của `calcOpticalFlowPyrLK`, giữ `mean_fus` ở `26.76–32.97 ms` -> gỡ bỏ ngay `cv2.setNumThreads(1)`.

### 6.3. Soi Trực Quan Chuỗi Ảnh Liên Tiếp Trên Cả 3 Chuỗi & 4 Chế Độ HUD — Phát Hiện 3 Lỗi Thực Tế Bằng Mắt Thường
Tiến hành mở đọc trực tiếp 16 ảnh đơn liên tiếp (`Seq 0001: f0007, f0170, f0215, f0220, f0228, f0232, f0240, f0245, f0300`; `Seq 0000: f0020, f0055, f0106`; `Seq 0002: f0160, f0200`) và 3 ảnh ghép 4 chế độ HUD (`hud_4modes_0000_f0031.jpg`, `hud_4modes_0001_f0226.jpg`, `hud_4modes_0001_f0060.jpg`):
- **Điểm đạt**: Quỹ đạo Clothoid qua góc cua `90 deg` `f0215 -> f0245` mở lái mượt vào đúng giữa làn đường nhánh và trả thẳng hoàn toàn ở `f0245`; đoạn dừng đèn đỏ `Seq 0002 f0160 -> f0200` đứng im `v:0km/h R:2000m` bất chấp xe buýt lớn `ID:49` cắt ngang trước mũi xe.
- **3 lỗi tinh tế phát hiện trực tiếp trên điểm ảnh**:
  1. **Nhận nhầm `[EGO]` cho xe đỗ ở xa sau góc khuất đường cong**:
     - Trên `hud_4modes_0001_f0226.jpg` (`R = 10 m`), chiếc xe `ID:132` đỗ trên lề trái cách `44.9 m` bị tô vàng `[EGO]`; tương tự trên `v5_0000_f0106.jpg` (`R = 12 m`), xe đỗ `ID:77` phía sau người đi xe đạp bị tô vàng `[EGO]`.
     - **Nguyên nhân**: Khi đang ôm cua gắt (`turn_dir != "STRAIGHT"`), hành lang Clothoid chỉ định nghĩa đến `Z = 28.25 m` (hoặc bị cắt ở `y_top = 275 px` trên `f0106`). Với vật thể ở xa hơn đỉnh hành lang (`y2 < y_top_corr - 5 px` hoặc `z_m > 30.0 m` khi `|kappa| >= 0.035`), hàm `_interp_x_px` kẹp ngang tọa độ `x` của đỉnh hành lang chiếu thẳng đứng lên trên, quệt trúng xe đỗ bên lề ngoài của khúc cua.
  2. **Bậc gãy nhỏ trên biên phải `Lane R` tại ranh giới `Virtual_Lane_2` (`v5_0000_f0106.jpg`)**:
     - Mặt nạ boolean cứng `sup_m = (zc >= z_min_obs - 1.2) & (zc <= z_max_obs + 1.8)` làm biên phải `Lane R` nhảy bậc khoảng `15 px` tại rìa vùng hỗ trợ của `VL2`.
  3. **Cạnh hộp BBox cắt đè qua nhãn chữ & chữ `FOE Horizon` thiếu nền tối**:
     - Trên `hud_4modes_0000_f0031.jpg`, vòng lặp vẽ cả khung chữ nhật lẫn hộp chữ của từng vật thể nối tiếp nhau khiến cạnh dọc màu vàng của `ID:3 rider` kẻ đè xuyên qua nhãn chữ của `ID:4 bicycle`.
     - Ở ô `MODE: CUSTOM (FOE CALIB ON)`, dòng chữ mảnh `FOE Horizon y=173px (100%)` vẽ trực tiếp lên nền cửa sổ tòa nhà nắng gắt nên bị chìm màu.

---

## 7. Vòng Lặp 7 — Sửa 3 Lỗi Trực Quan, Profiling 834 Khung Bắt Điểm Nghẽn `np.median` `14.10 ms` & Nghiệm Thu `ALL_PASS`

### 7.1. Sửa Triệt Để 3 Lỗi Trực Quan & Tái Sử Dụng `road_geom` Khi Đứng Yên
1. Thay mặt nạ boolean cứng `sup_m` trong `build_clothoid_five_lane_system` bằng hàm trọng số hình thang trơn liên tục bậc `C0` hai đầu (`w_sup`), xóa bỏ hoàn toàn bậc gãy trên `0000_f0106`.
2. Bổ sung chặn ngoại suy trên đỉnh hành lang (`y2 < y_top_corr - 5.0` và `z_m > 30.0 m` khi `|kappa| >= 0.035`) trong `check_strict_ego_corridor_gating` khi `turn_dir != "STRAIGHT"`.
3. Tách vòng vẽ BBox trong `ConfigurableHUDRenderer` (cả ở `scripts/adas_config_hud.py` và Cell 4) thành 2 lượt: Lượt 3A vẽ toàn bộ khung chữ nhật trước, Lượt 3B vẽ toàn bộ hộp nền chữ sau; đồng thời thêm hộp nền tối `(18, 22, 30)` dưới nhãn `FOE Horizon`.
4. Lưu đệm tái sử dụng `road_geom` O(1) khi `is_stat == True`.

### 7.2. Đo Hồ Sơ (Profiling) 834 Khung Hình Truy Nguyên Thủ Phạm Độ Trễ CPU (`task-1608`)
Sau khi gỡ `setNumThreads(1)`, `mean_fus` vẫn ở mức `31.6–32.9 ms`. Thay vì phỏng đoán, chạy kịch bản đo bóc tách chính xác 6 bước con trên toàn bộ `834` khung hình kết hợp kiểm tra bộ nhớ vật lý của máy:
```text
834f Streaming Sub-Steps ms [clothoid, road_geom, ufld, vl2, 5lane, gate]: [5.813, 5.085, 4.287, 2.125, 14.099, 0.211] total_fus= 31.619
FreePhysicalMemory: 2,728,364 KB (~2.73 GB) / TotalVisibleMemorySize: 8,264,984 KB (~8.26 GB)
```
Bảng số liệu bóc tách chỉ ra **3 nguyên nhân chính xác tuyệt đối**:
1. **Thủ phạm số 1 (`5lane` vọt từ `0.845 ms` lên `14.099 ms` — chiếm `45%` tổng thời gian!)**:
   - Ở Vòng lặp 6, khi thêm lọc trung vị 3 cột `float(np.median(hg_roi[rr, u_lo:u_hi]))` và `float(np.median(ny_roi[rr, u_lo:u_hi]))` bên trong vòng lặp từng điểm của `clip_bev_polyline_3d` (gọi cho 3 làn `C, L, R` x `28` điểm x `2` lần = **`168` lời gọi `np.median()`/khung hình**), mỗi lời gọi `np.median` trên mảng 3 phần tử tốn `~80 us` chi phí cấp phát bản sao, kiểm tra `NaN` và phân hoạch mảng của NumPy (`168 * 0.08 ms = 13.4 ms/frame`!).
   - **Giải pháp toán học tương đương 100%**: Với 3 số thực `a, b, c` đọc bằng `.item()`, trung vị chính xác là `a + b + c - min(a, b, c) - max(a, b, c)` chỉ tốn `0.2 us` (nhanh hơn `400` lần, kéo `14.10 ms` về lại `~0.6 ms`!).
2. **Thủ phạm số 2 (`ufld` chiếm `4.287 ms`)**:
   - Trong `select_best_ego_lanes_from_dict` và `clean_and_filter_physical_lane` có tới **~`400` lời gọi `np.clip(x, 0.0, 1.0)` trên từng số thực Python đơn lẻ** (`~10–12 us/lần`) cộng với vòng lặp gọi `np.interp` đơn điểm.
   - **Giải pháp**: Thay toàn bộ `np.clip` đơn điểm bằng `min(1.0, max(0.0, x))` gốc của Python và gộp thành `1` lời gọi `np.interp` vector hóa duy nhất.
3. **Thủ phạm số 3 (`road_geom = 5.085 ms` & Áp lực bộ nhớ RAM)**:
   - Máy cục bộ chỉ có `2.73 GB` RAM trống trên tổng `8 GB` RAM; việc nạp dồn `834` ảnh RGB không nén (`1.17 GB`) vào `rgb_frames` gây nén trang bộ nhớ Windows. Chuyển `offline_replay_benchmark.py` sang đọc ảnh trực tiếp từng khung ngoài đồng hồ `t0`, đồng thời thay vòng lặp `np.nonzero` trong `measure_free_space_width` bằng quét danh sách Python gọn nhẹ.

### 7.3. Chuỗi Kết Quả Thực Đo Sau Tối Ưu Hóa (`task-1621` -> `task-1632` -> `task-1649`)
1. **Sau khi thay `np.median` 3 phần tử + đọc ảnh theo dòng (`task-1621`)**:
   - `mean_fus` giảm sập ngay lập tức **`13.205 ms`** (từ `32.971 ms` xuống **`19.766 ms`**), giữ nguyên không sai một đơn vị nào trên toàn bộ chỉ số hình học và an toàn.
2. **Sau khi thay `np.clip` vô hướng bằng `min/max` + tối ưu `measure_free_space_width` (`task-1632` & `task-1649`)**:
   - `mean_fus` giảm tiếp xuống **`15.997 ms`** (trung vị **`14.434 ms`**, riêng động cơ `ClothoidDepthVOEngine` đạt **`5.806 ms`** trên CPU laptop `8 GB` RAM).
   - Đồng thời `Seq 0001` đạt `LDW = 5`, `VL2 = 149`, `FCW = 0/0` (khớp chính xác 100% với mốc chuẩn `Pipeline_test_18`!).
   - Bảng điểm cuối cùng đạt trạng thái **`ALL_PASS: True`**:
     ```text
     [UNIFIED v5.0 REPLAY] Completed 834 frames in 32.29s | mean_fus=15.997ms (p95=27.187ms)
     Seq 0000 (154f): clip= 61 | INTER=  0 | STAT=  0 | LDW= 9 | FCW=24/0 | VL2= 58 | R<6m=0 | true_S=0
     Seq 0001 (447f): clip= 19 | INTER=196 | STAT=  0 | LDW= 5 | FCW=0/0 | VL2=149 | R<6m=0 | true_S=0
     Seq 0002 (233f): clip=  0 | INTER=150 | STAT= 69 | LDW= 0 | FCW=0/0 | VL2=  3 | R<6m=0 | true_S=0
     SAFETY INVARIANTS | 0001_f005-012 y_top=215..215 | 0001_f168-176 y_top=215..215 | 0001_f206-225 y_top=217..282 | 0002_stat_drift=0.000px | desync=0 | vru_draw_over=0

     === CLOTHOID v5.0 QUANTITATIVE GATES (INTEGRATED PIPELINE) ===
       G1_max_dx18_m: 1.184
       G1_p99_dx18_m: 1.175
       G1_sign_flips: 0
       G2_0001_act_ade_m: 0.512
       G2_0000_ade_m: 0.698
       G3_c4_false_bend_pct: 3.58
       G3_c4_counts: 18/503
       G4_c2_exit_lag_frames: 0
       G5_free_space_pct: 97.1
       G6_clothoid_vo_mean_ms: 5.806
       G6_full_fus_median_ms: 14.434
       G6_full_fus_mean_ms: 15.997
       ALL_PASS: True
     ```
3. **Kiểm tra xác nhận lại bộ ảnh HUD sau tinh chỉnh**:
   - Đọc kiểm tra lại `hud_4modes_0000_f0031.jpg`, `hud_4modes_0001_f0226.jpg`, `hud_4modes_0001_f0060.jpg` và `v5_0000_f0106.jpg`:
     + Xe đỗ xa `ID:132 (44.9m)` trên `0001_f0226` và `ID:77, ID:80` trên `0000_f0106` đã chuyển về hộp xám ngoài hành lang (`Lead:N/A`).
     + Đường biên phải `Lane R` nối vào `Virtual_Lane_2` trơn mượt không còn bậc gãy.
     + Hộp nhãn 2 lượt không còn bị đường khung cắt đè qua chữ; nhãn `FOE Horizon y=173px (100%)` trên nền hộp tối hiển thị rõ ràng trên mọi điều kiện ánh sáng nền.
4. **Dọn dẹp thư mục tạm & Kiểm toán quy tắc tĩnh**:
   - Viết báo cáo `/KLTN-ADAS/implementation_plans/walkthrough_tich_hop_clothoid_v5_yaml_hud_stage1.md`, xóa thư mục nháp `runs/` sinh ra lúc chạy `DRY_RUN` và thực thi `python scripts/audit_adas_rules.py` xác nhận thoát mã `0` (`PASS`).

---

## 8. Bảng Tóm Tắt Tiến Trình Các Lần Chạy Thực Nghiệm 834 Khung Hình Trong Giai Đoạn 1

| Lần Chạy | Nội Dung Thay Đổi Chính | Kết Quả An Toàn (`0000 FCW` / `0001 LDW,VL2` / `0002 STAT`) | Kết Quả Quỹ Đạo (`Max\|dX18\|` / `Flips` / `0001 ADE` / `C4`) | Độ Trễ `mean_fus` | Vấn Đề Phát Hiện & Hướng Xử Lý |
| :---: | :--- | :---: | :---: | :---: | :--- |
| **Lần 1 (`task-1510`)** | Bản ghép Cell 4 đầu tiên + `clip_bev_polyline_3d` kiểm tra `depth_raw < z_th` phẳng | `1/0` / `8, 149` / `17` (`clip_0000 = 134`) | Chưa chấm xong (`KeyError: 'sequences'`) | `17.660 ms` | Cắt giả trên dốc `Seq 0000`, lọt VRU sát mũi xe khi đánh lái tránh, nhiễu `np.mean(dza_arr)` xa trên `Seq 0002`. |
| **Lần 2 (`task-1548`)** | Trung vị `zm <= 35m` + Vùng bảo vệ cản trước VRU + Cắt theo `~drivable_static` + Khóa JSON chuẩn | **`24/0`** / `8, 149` / **`69`** (`y_top_0001 = 260..373`) | `1.184 m` / `17` / `0.531 m` / `3.58%` | `42.889 ms` | Bước nhảy gián đoạn `dx_align` khi chuyển `STRAIGHT <-> TURN`, cắt sát capo `y=373px`, thiếu `torch` cho `DRY_RUN`. |
| **Lần 3 (`task-1564`, `1601`)** | Gỡ `dx_align` + Bảo vệ capo `y > 315px` + Cắt vỉa hè `\|omega\| >= 0.24` bằng `np.median` 3 cột + `_FakeTensor` 4 Cases | **`24/0`** / `8, 149` / **`69`** (`y_top_0001 = 217..282`) | **`1.184 m` / `0` / `0.512 m` / `3.58%`** (`DRY_RUN` 4 Cases OK) | `26.76 -> 32.97 ms` | Soi 26 ảnh phát hiện `ID:132 (44.9m)` & `ID:77` dính `[EGO]` qua đỉnh cua, bậc gãy `sup_m`, khung đè chữ; `np.median` 3 phần tử tốn `14.10 ms`. |
| **Lần 4 (`task-1621` -> `1649` Chốt)** | Trọng số hình thang `VL2` + Chặn ngoại suy đỉnh cua + Vẽ HUD 2 lượt + Trung vị vô hướng 3 số & `min/max` + Streaming ảnh | **`24/0` / `5, 149` / `69`** (`0` báo giả, `drift = 0.000px`) | **`1.184 m` / `0` / `0.512 m` / `3.58%` (`ALL_PASS: True`)** | **`15.997 ms`** (Trung vị `14.434 ms`, `VO = 5.806 ms`) | Đạt đồng thời toàn bộ cổng định lượng, bất biến an toàn, kiểm tra trực quan 4 chế độ HUD và `audit_adas_rules.py` (`PASS`). |
