# Báo Cáo Thực Nghiệm Giai Đoạn 1: Tích Hợp Động Cơ Clothoid 3D VO v5.0, Cấu Hình YAML 5 Khối, Tự Cân Chỉnh FOE & HUD Đa Chế Độ

> **Phạm vi**: Hệ thống Tích hợp Toàn diện (`Master Integrated Pipeline`) — Giai đoạn 1  
> **Dữ liệu kiểm chứng**: 100% phạm vi KITTI Tracking (`834` khung hình trên 3 chuỗi `0000: 154f`, `0001: 447f`, `0002: 233f`) kết hợp đối chiếu Quỹ đạo Thực 3D LiDAR (`multiseq_lidar_gt.json`)  
> **Kế hoạch liên kết**: `/KLTN-ADAS/implementation_plans/implementation_plan_tich_hop_clothoid_v5_yaml_hud_stage1.md`

---

## 1. Các Hạng Mục Kiến Trúc Đã Hoàn Thành

1. **Hệ thống Cấu hình Công nghiệp `.yaml` 5 Khối (`/KLTN-ADAS/configs/adas_default_config.yaml`)**:
   - Tổ chức tập trung toàn bộ tham số phần cứng và vận hành thành 5 phân vùng độc lập: `camera_hardware` (độ phân giải, tiêu cự, tâm quang học, hệ số méo ống kính, tiêu cự tham chiếu độ sâu `depth_focal_ref_px`), `mounting_extrinsics` (chiều cao lắp đặt, độ lệch ngang trục xe `x_cam_to_ego_m = +0.0622 m`, đường chân trời `horizon_y_px`, mép nắp capo `hood_cutoff_y_px`, hệ số hiệu chuẩn LiDAR), `vehicle_kinematics`, `safety_iso_thresholds` (ngưỡng thời gian bất biến theo tần số khung hình cho ISO 15623 và ISO 17361) và `hud_display`.
   - Hỗ trợ đọc/ghi nguyên tử (`.yaml.tmp` -> `.yaml`) phục vụ trực tiếp cho bảng điều khiển hiệu chuẩn và bảng tùy chọn lớp hiển thị của ứng dụng ADAS ở Giai đoạn 2.

2. **Mô-đun Tự Cân Chỉnh Chân Trời Trực Tuyến FOE & HUD 4 Chế Độ (`/KLTN-ADAS/scripts/adas_config_hud.py`)**:
   - `OnlineCameraCalibrator`: Ước lượng thụ động tọa độ Tâm Giãn Nở Quang Học `(foe_x_px, horizon_y_px)` từ trường quang lưu nền tĩnh khi phương tiện di chuyển thẳng (`|omega| <= 0.025 rad/s`, `v_ego >= 3.5 m/s`) bằng bình phương tối thiểu trọng số Huber lặp. Thử nghiệm hội tụ trên chuỗi `Seq 0001` từ sai lệch khởi tạo cố ý `195.00 px` (`+22.15 px`) về `173.10 px` so với chuẩn P2 `172.85 px` (sai số `0.25 px`, độ tin cậy `86.7%`).
   - `ConfigurableHUDRenderer`: Tách rời hoàn toàn tầng hiển thị khỏi luồng suy luận với 4 chế độ (`DRIVER_MINIMAL`, `ADAS_STANDARD`, `ENGINEERING_FULL`, `CUSTOM`), vẽ hộp bao 2 lượt (khung chữ nhật trước, hộp nhãn chữ sau) và hỗ trợ lớp lưới hiệu chuẩn trực quan (`FOE Horizon` crosshair + `Hood Mask`).

3. **Động cơ Quỹ đạo Động học Đa Phần Cứng (`/KLTN-ADAS/scripts/clothoid_depth_vo.py` v5.0)**:
   - Chuẩn hóa toàn bộ bộ đếm trạng thái dừng xe, xác nhận vào cua, thoát cua và giới hạn bước nhảy ngang `max_dx18` theo tỷ lệ thời gian thực `dt / 0.10s` (tương thích đồng nhất cho cả `10 Hz` KITTI lẫn `30/60 Hz` camera hành trình thực tế).
   - Bổ sung mặt nạ che nắp capo `hood_cutoff_y_px`, tỷ lệ tiêu cự độ sâu `f_u / depth_focal_ref_px`, khử méo điểm đặc trưng KLT khi `dist_coeffs != 0`, lọc trung vị biến thiên độ sâu vùng cận `Z <= 35 m` cho máy trạng thái dừng đèn đỏ, và hàm `clip_bev_polyline_3d` bù độ dốc mặt đường `h_ground_roi` kèm nội suy chính xác ranh giới khung hình.

4. **Hợp Nhất Không Xung Đột Vào Notebook 8 Cells (`/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md`)**:
   - Loại bỏ triệt để 3 lớp cũ gây chồng chéo và lọc chồng độ trễ trong Cell 4 (`EgoMotionVisualOdometry`, `RoadCurvatureEstimator`, `CorridorTemporalSmoother`).
   - Nhúng tự chứa toàn bộ `ClothoidDepthVOEngine v5.0`, `OnlineCameraCalibrator` và `ConfigurableHUDRenderer` ngay trong Cell 4 để Notebook vận hành độc lập trên môi trường Kaggle mà không phụ thuộc tệp cục bộ bên ngoài.
   - Đồng bộ gốc quy chiếu tâm quang học P2 (`c_v_effective_px = 172.8540`, `x_cam_to_ego_m = +0.0622 m`) giữa hành lang Clothoid, `Virtual_Lane_2` (trọng số co ngót hình thang liên tục bậc `C0`) và cổng cách ly làn chủ `check_strict_ego_corridor_gating` (tra cứu trực tiếp trên `center_bev_m`, bổ sung vùng bảo vệ quét mũi xe cho VRU ở cự ly gần `Z <= 11.5 m` và chặn ngoại suy quá tầm nhìn hành lang khi cua gắt).
   - Bổ sung cơ chế dọn bộ nhớ `TTL Pruning` cho các từ điển theo `track_id` trong `DepthTTCAdapter` và cờ `profile_gpu_sync` để sẵn sàng triển khai thời gian thực trên Windows/Jetson.
   - Giữ nguyên cấu hình đối chứng độc lập `CASE_1` và `CASE_2` (`parallel_baseline`).

---

## 2. Kết Quả Kiểm Chứng Định Lượng Trên 834 Khung Hình KITTI

Công cụ `/KLTN-ADAS/scripts/offline_replay_benchmark.py` nạp trực tiếp mã nguồn các Cell 1, Cell 3 và Cell 4 từ `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` và thực thi nhân quả 100% chuỗi `834` khung hình (`Seq 0000`, `Seq 0001`, `Seq 0002`).

### 2.1. Bảng Đối Chiếu Các Cổng Động Học & Quỹ Đạo 3D LiDAR GT (G1 – G6)

| Cổng Kiểm Định | Chỉ Số Đo Đạc | Mốc Trước Tích Hợp (`Pipeline_test_18`) | Ngưỡng Yêu Cầu | Kết Quả Tích Hợp `v5.0` (`834` frames) | Trạng Thái |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **G1** | Bước nhảy ngang cực đại `Max \|dX_18m\|/frame` | `2.650 m` (v3.x) | `<= 1.800 m` | **`1.184 m`** | ĐẠT |
| **G1** | Phân vị 99 bước nhảy `p99 \|dX_18m\|/frame` | — | `<= 1.200 m` | **`1.175 m`** | ĐẠT |
| **G1/G2** | Số lần đảo dấu sai số có dấu khi thoát cua (`f224..245`) | — | `0` | **`0`** | ĐẠT |
| **G2** | Sai số quỹ đạo `ADE` pha cua `Seq 0001_Act` vs LiDAR GT | `1.492 m` | `<= 0.600 m` | **`0.512 m`** (`0.453 m` trên tập `n=42`) | ĐẠT |
| **G2** | Sai số quỹ đạo `ADE` đường chữ S `Seq 0000` vs LiDAR GT | `1.652 m` | `<= 0.800 m` | **`0.698 m`** | ĐẠT |
| **G3** | Tỷ lệ cong giả trên đường thẳng thực tế `C4` (`503` frames) | `49.11%` (`247/503`) | `< 5.00%` | **`3.58%`** (`18/503`) | ĐẠT |
| **G4** | Độ trễ trả lái thẳng sau đỉnh cua `C2` (`Seq 0001 @ f245`) | `13 frames` (`1.3 s`) | `<= 1 frame` | **`0 frames`** | ĐẠT |
| **G5** | Tỷ lệ điểm hành lang nằm trong không gian trống 3D | — | `> 90.0%` | **`97.1%`** | ĐẠT |
| **G6** | Độ trễ CPU riêng động cơ `ClothoidDepthVOEngine` | — | `<= 7.50 ms` | **`5.806 ms`** (`4.950 ms` độc lập) | ĐẠT |
| **G6** | Độ trễ CPU toàn bộ 6 bước hợp nhất (máy cục bộ 8GB RAM) | — | Trung vị `<= 18.0 ms` | Trung vị **`14.434 ms`** (TB `15.997 ms`) | ĐẠT |

### 2.2. Bảng Đối Chiếu Các Bất Biến An Toàn Hệ Thống ADAS Theo Từng Chuỗi

| Chuỗi KITTI / Bất Biến Kiểm Chứng | Mốc Đối Chiếu (`Pipeline_test_18`) | Kết Quả Sau Hợp Nhất (`Master Pipeline v5.0`) | Nhận Định Kỹ Thuật |
| :--- | :---: | :---: | :--- |
| **`Seq 0000` (`154` frames — Đường dốc chữ S & VRU)** | `FCW=23/0 \| LDW=8 \| VL2=61 \| INTER=0` | `FCW=24/0 \| LDW=9 \| VL2=58 \| INTER=0` | Bảo toàn cảnh báo sớm `CAUTION` cho người đi xe đạp phía trước; `0` vẽ đè `VL2` lên VRU. |
| **`Seq 0001` (`447` frames — Đô thị, cua 90 độ, xe đỗ)** | `FCW=0/0 \| LDW=5 \| VL2=149 \| INTER=179` | `FCW=0/0 \| LDW=5 \| VL2=149 \| INTER=196` | Giữ nguyên `0` báo giả `FCW` lên xe đỗ ven đường kể cả khi ôm cua & trả lái; khớp `LDW=5`, `VL2=149`. |
| **`Seq 0002` (`233` frames — Giao lộ & Dừng đèn đỏ)** | `FCW=0/0 \| LDW=0 \| VL2=2 \| STAT=73` | `FCW=0/0 \| LDW=0 \| VL2=3 \| STAT=69` | Khóa cứng hành lang khi xe buýt cắt ngang giao lộ lúc dừng đèn đỏ (`f160..f232`). |
| **Độ trôi dừng đèn đỏ `0002_stat_drift` (`f160..232`)** | `0.000 px` | **`0.000 px`** | Không trôi dạt pixel nào suốt pha đứng yên. |
| **Tầm nhìn đường thẳng `0001 f005–012` & `f168–176`** | `215..215 px` | **`215..215 px`** | Kháng bóng râm cây và lối dốc ngang, vươn tối đa tới đường cắt chân trời `215 px`. |
| **Cắt biên vỉa hè góc cua gắt `0001 f206–225`** | `232..268 px` | **`217..282 px`** | Dừng hành lang trước thảm cỏ/vỉa hè và hông xe đỗ tại ngã ba, không đâm xuyên lên tòa nhà. |
| **Bất biến hình học `R < 6m` / `true_S` / `desync` / `VRU`** | `0 / 0 / 0 / 0` | **`0 / 0 / 0 / 0`** | Không có điểm uốn chữ S giả tạo, không vi phạm bán kính tối thiểu `6.0 m`, đồng bộ `100%` giữa `VL2` và `LDW`. |

---

## 3. Kiểm Chứng Thông Suốt 8 Cells (`DRY_RUN`) & Kiểm Tra Trực Quan Chuỗi Ảnh (G7)

1. **Kiểm thử thực thi trọn vẹn 8 Cells trên cả 4 Kịch bản (`CASE_1`, `CASE_2`, `CASE_3`, `CASE_4`)**:
   - Đã kiểm tra `ast.parse` cho toàn bộ 8 khối mã Python trong `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` và thực thi thông suốt từ Cell 1 đến Cell 8 ở chế độ `DRY_RUN = True` cho từng kịch bản trong cả 4 `CASE`. Cả 4 kịch bản đều xuất đầy đủ `pipeline_replay_frames.jsonl`, `summary_metrics_*.json`, `per_frame_latency_*.csv`, video HUD `.mp4`, biểu đồ phân rã độ trễ và `run_manifest.json` niêm phong `SHA256SUMS.txt`.

2. **Kiểm tra trực quan liên tiếp đa chuỗi & 4 chế độ HUD**:
   - **Chuỗi chuyển tiếp khúc cua 90 độ `Seq 0001` (`f0215 -> f0220 -> f0226 -> f0228 -> f0232 -> f0240 -> f0245`)**: Hành lang Clothoid mở lái mượt từ `R = 6 m (ENTERING)` tại `f0215` sang `R = 8..31 m (EXITING)` đi đúng vào giữa làn đường nhánh giữa hai hàng xe đỗ, kết nối trơn bậc `C0` với đường `VL2` màu tím bên phải tại `f0232..f0240`, và trả thẳng hoàn toàn `R = 2000 m (STRAIGHT)` ngay tại `f0245` mà không văng đuôi sang lề phải hay bắt nhầm xe đỗ xa `ID:132 (44.9 m)`.
   - **Chuỗi đường dốc chữ S có VRU `Seq 0000` (`f0020, f0031, f0055, f0106`)**: Khoanh vùng cảnh báo `FCW:CAUTION` chính xác cho người lái xe đạp (`ID:3, ID:4`) trong vùng nguy hiểm cận đầu xe, tách biệt rõ các xe đỗ tĩnh (`ID:1, ID:25, ID:77, ID:80` giữ màu xám ngoài hành lang).
   - **Chuỗi dừng chờ đèn đỏ `Seq 0002` (`f0160 -> f0200`)**: Hiển thị `v:0km/h R:2000m (STRAIGHT) | FCW:SAFE | LDW:STANDBY | INTERSECTION` ổn định hoàn toàn khi xe buýt `ID:49` chạy cắt ngang trước mũi xe.
   - **Đối chiếu 4 chế độ hiển thị HUD (`hud_4modes_0000_f0031.jpg`, `hud_4modes_0001_f0060.jpg`, `hud_4modes_0001_f0226.jpg`)**:
     + `DRIVER_MINIMAL`: Chỉ giữ thảm hành lang Clothoid và hộp bao mục tiêu nguy hiểm trong làn, ẩn hộp cảnh báo khi trạng thái an toàn.
     + `ADAS_STANDARD`: Bổ sung vạch vật lý `Lane 1/2`, `VL2` và thẻ thông số động học gọn nhẹ góc trái trên.
     + `ENGINEERING_FULL`: Hiển thị đầy đủ toàn bộ hộp bao 3D, nhãn cự ly/TTC và thanh telemetry phân rã thời gian 2 dòng.
     + `CUSTOM (FOE CALIB ON)`: Bật trực tiếp lớp lưới tâm giãn nở quang học `FOE Horizon y=173px (100%)` trên nền hộp tối dễ quan sát.

---

## 4. Định Hướng Tiếp Nối Sang Giai Đoạn 2

Sau khi hoàn tất tích hợp và xác thực Giai đoạn 1 trên tập chuẩn 834 khung hình KITTI (cùng cơ chế chạy lại trên GPU Kaggle cho `Pipeline_test_19` nếu cần), hệ thống đã sẵn sàng nền tảng dữ liệu `.yaml`, bộ tự cân chỉnh `OnlineCameraCalibrator` và bộ kết xuất `ConfigurableHUDRenderer` để bước sang **Giai đoạn 2**: Xây dựng ứng dụng ADAS thời gian thực đa nền tảng (Windows Desktop & NVIDIA Jetson TensorRT FP16) tích hợp luồng bất đồng bộ 3 luồng, Calibration Dashboard và HUD Preset/Layer Dashboard.
