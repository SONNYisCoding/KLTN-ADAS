# Báo Cáo Kết Quả Thực Nghiệm (Walkthrough) — Tái Kiến Trúc Master Integrated Pipeline v5.1 Với 5 Chốt Chặn Kỹ Thuật

## 1. Bối Cảnh & Mục Tiêu Thực Nghiệm

Sau khi phân tích đối chứng toàn bộ 834 bản ghi JSONL và hình ảnh hiển thị giữa phiên chạy thử nghiệm `Pipeline_test_v5.0` trên GPU Kaggle và cột mốc tham chiếu `Pipeline_test_18`, nghiên cứu xác định 6 nguyên nhân kỹ thuật khiến phiên bản `v5.0` bị suy giảm chất lượng hiển thị và độ trễ:
1. Gốc tích phân Clothoid đặt tại $s = 0\text{ m}$ thay vì neo biên tại điểm chạm mặt đường $Z_{\text{hood}}$ của nắp capo, gây độ lệch tâm đáy hành lang tới $316.6\text{ px}$ khi đánh lái gắt.
2. Tách rời hoàn toàn quỹ đạo hình học vạch làn UFLDv2 / `Virtual_Lane_2` khỏi ước lượng động học VO, khiến hành lang cắt chéo qua vạch sơn và nhạy cảm với nhiễu quang lưu nền.
3. Cắt ngắt từng tia chiếu `L / C / R` độc lập và không dừng trước hộp bao phương tiện tiền cảnh, sinh ra 30 khung hình lệch cao độ biên và 71 lượt đường vẽ đè lên phương tiện gần.
4. Nới lỏng cổng lọc `in_ego_lane` mà không kẹp cứng theo vạch làn vật lý và trần cự ly $40.0\text{ m}$, phát sinh 143 trường hợp gán nhãn `[EGO]` ngoài làn hoặc quá xa.
5. Bỏ sót cờ `half=True` trong `YOLO.track()` và tiền xử lý CPU của mô hình độ sâu trên GPU Tesla T4, làm tổng độ trễ trung bình tăng lên $50.17\text{ ms}$.
6. Nhiễu tỷ lệ độ sâu toàn cục khi có dòng xe cắt ngang giao lộ làm mất khóa trạng thái đứng yên (`STAT`) tại chuỗi `0001` và trễ 2 khung khóa tĩnh tại chuỗi `0002`.

Mục tiêu của nhiệm vụ là triển khai đồng bộ **5 Chốt Chặn Kỹ Thuật (5 Engineering Guardrails)** lên kiến trúc `v5.1` trên `/KLTN-ADAS/scripts/clothoid_depth_vo.py`, `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` và bộ kiểm chuẩn `/KLTN-ADAS/scripts/offline_replay_benchmark.py` sao cho vượt qua đồng thời hệ cổng vi phân `H1–H5` (đối chiếu trực tiếp với `Pipeline_test_18`), hệ cổng động học LiDAR `G1–G6` và các bất biến an toàn trên toàn bộ 834 khung hình KITTI Tracking (`0000`, `0001`, `0002`).

---

## 2. Chi Tiết Triển Khai Kỹ Thuật Theo 5 Chốt Chặn

### 2.1. Chốt Chặn 1: Tích Phân Clothoid Fresnel Neo Cứng Nắp Capo Trên 53 Hàng Neo Chuẩn (`H1`)
- Bổ sung phương thức `ClothoidTrajectoryPlanner.integrate_hood_anchored_fresnel` tại `/KLTN-ADAS/scripts/clothoid_depth_vo.py` và Cell 4 của `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md`.
- Tích phân đường cong Euler-Fresnel suy giảm mũ xuất phát trực tiếp tại $Z = Z_{\text{hood}}$ với điều kiện biên $X_C(Z_{\text{hood}}) = 0.0\text{ m}$ trên đủ 53 hàng neo `GROUND_ROW_ANCHORS_Y`, đồng thời tách riêng trường `kinematic_bev_m` từ $s = 0\text{ m}$ phục vụ kiểm chứng quỹ đạo 3D LiDAR Odometry (`G1–G5`).

### 2.2. Chốt Chặn 2: Hợp Nhất Độ Cong Đa Nguồn & Làm Mượt Thích Nghi Pha (`H2`, `H5`)
- Trong `build_clothoid_five_lane_system` (Cell 3): kết hợp độ cong từ vạch vật lý hợp lệ nằm ngoài vùng mũi xe ($\pm 80\text{ px}$ quanh $c_u$), `Virtual_Lane_2` và động học VO `[omega, alpha_yaw]` theo trọng số độ tin cậy.
- Áp đặt bất biến đơn điệu góc hướng ($c_1 \cdot \kappa \ge 0$) triệt tiêu điểm uốn chữ S (`true_S = 0`) và thay thế phép khớp `np.polyfit` SVD bằng hệ phương trình chuẩn có trọng số đóng (`3x3` / `2x2`), giảm chi phí tính toán trên CPU.
- Xây dựng lớp `PhaseAwareCorridorSmoother` (Cell 4) duy trì bộ nhớ liên tục trên toàn bộ 53 hàng neo trước khi cắt, nới bước cập nhật có kiểm soát ở pha trả lái `EXITING` sau cua gắt (loại bỏ trễ pha tại `Seq 0001 Frame 0242`) và siết chặt biên độ bước tại đường thẳng/phố hẹp.
- Nâng cấp điều kiện khóa tĩnh quang lưu vi phân (`flow_med_px < 0.42` hoặc kết hợp `depth_delta_m`) kèm dung sai bước thời gian thực $10.1\text{ Hz}$ của KITTI, khôi phục khóa cứng `0.000 px` khi xe dừng đèn đỏ.

### 2.3. Chốt Chặn 3: Cắt Chắn Ngang Đồng Bộ Chân Trời & Chống Vẽ Đè Tiền Cảnh (`H3`)
- Đồng bộ một tung độ cắt duy nhất `y_clip_px = max(y_cutoff, y_stop_geom, y_stop_obj, y_stop_3d)` cho cả ba đường `Lane L / Lane C / Lane R` trong `PhaseAwareCorridorSmoother.smooth_and_clip` (`H3_asym_lr_frames = 0`).
- Tích hợp mặt nạ không đi được `~drivable_static` vào kiểm tra chắn ngang 3D khi xe vào cua ($|\omega| \ge 0.16\text{ rad/s}$, $Z \le 24.0\text{ m}$), giúp hành lang dừng ngay tại mép bó vỉa/thảm cỏ giao lộ (`Seq 0001 Frame 0207–0209`) và trước đảo bó vỉa (`Seq 0000 Frame 0095`).
- Bổ sung hàm `_mask_vl2_polyline_vru` và `_hold_vl2_with_vru_mask` cho cả đường `Virtual_Lane_2` mới sinh và đường giữ trạng thái ngắn hạn, đảm bảo `vru_draw_over = 0`.

### 2.4. Chốt Chặn 4: Cổng Lọc Cách Ly Làn Chủ Đa Tầng Nghiêm Ngặt (`H4`)
- Nâng cấp `check_strict_ego_corridor_gating` (Cell 4): chặn cứng cự ly $Z > 40.0\text{ m}$, chặn các đối tượng nằm phía trên mặt cắt vật cản `y_clip_px`, và loại trừ các phương tiện cơ giới có tâm đáy nằm ngoài biên vạch vật lý `Lane 1` hoặc `Lane 2` / `Virtual_Lane_2`.

### 2.5. Chốt Chặn 5: Suy Luận Thuần GPU Tensor FP16 & Dual CUDA Stream (`<= 35 ms`)
- Bổ sung `half=self.use_fp16` vào lời gọi `YOLO.track()` trong `DetectionTrackingAdapter.infer` (Cell 3).
- Chuyển tiền xử lý co giãn song tuyến tính `518px`, chuẩn hóa ImageNet và trích xuất độ sâu ROI sang Tensor GPU kèm `amp_autocast(enabled=self.use_fp16)` trong `DepthTTCAdapter`.
- Tách `enqueue_gpu` / `finish_ttc` và `enqueue_gpu` / `finish_decode` chạy song song trên hai luồng CUDA độc lập (`_dep_stream` và `_lan_stream`) trong `MasterIntegratedPipeline` (Cell 4), đo thời gian bằng `torch.cuda.Event(enable_timing=True)` và sửa thao tác đổi tên tệp MP4 sang `Path.replace` tương thích đa hệ điều hành tại Cell 5.

---

## 3. Kết Quả Kiểm Chứng Thực Nghiệm Trên 834 Khung Hình KITTI Tracking

### 3.1. Bảng Đối Chiếu Định Lượng Giữa `Pipeline_test_18`, `Pipeline_test_v5.0` Và `Pipeline_v5.1`

Kết quả dưới đây được trích xuất trực tiếp từ bộ kiểm chuẩn `/KLTN-ADAS/scripts/offline_replay_benchmark.py` trên toàn bộ 834 khung hình (`0000`: 154 khung, `0001`: 447 khung, `0002`: 233 khung):

| Nhóm Tiêu Chí | Chỉ Số Đo Lường | `Pipeline_test_18` (Tham chiếu) | `Pipeline_test_v5.0` (Lỗi Kaggle) | `Pipeline_v5.1` (5 Chốt chặn) | Ngưỡng Cổng | Kết Quả |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Chốt chặn 1 (`H1`)** | Độ lệch tâm đáy nắp capo cực đại `max |x_bot - c_u|` | `0.44 px` | `316.60 px` | **`0.44 px`** | `<= 2.0 px` | ĐẠT |
| **Chốt chặn 1 (`H1`)** | Số điểm neo trung bình hành lang `Lane C` | `45.1 pts` | `24.1 pts` | **`48.7 pts`** | `>= 35.0 pts` | ĐẠT |
| **Chốt chặn 2 (`H2`)** | Rung giật `Seq 0000 |Δx(280)|` (Mean / P95 / Max) | `2.93 / 5.0 / 5.0 px` | `12.68 / 45.2 / 94.0 px` | **`1.93 / 6.0 / 13.0 px`** | Mean `<= 3.30`, P95 `<= 7.50` | ĐẠT |
| **Chốt chặn 2 (`H2`)** | Rung giật `Seq 0000 |Δx(340)|` (Mean / P95 / Max) | `0.88 / 2.0 / 4.0 px` | `9.16 / 34.4 / 73.0 px` | **`0.61 / 2.0 / 5.33 px`** | Mean `<= 1.20 px` | ĐẠT |
| **Chốt chặn 2 (`H2`)** | Rung giật `Seq 0001 |Δx(280)|` (Mean / P95 / Max) | `1.78 / 6.0 / 13.0 px` | `4.19 / 19.0 / 106.0 px` | **`1.01 / 3.0 / 15.0 px`** | P95 `<= 8.50 px` | ĐẠT |
| **Chốt chặn 2 (`H2`)** | Rung giật `Seq 0001 |Δx(340)|` (Mean / P95 / Max) | `0.72 / 2.33 / 4.0 px` | `3.32 / 14.0 / 88.0 px` | **`0.37 / 1.0 / 4.0 px`** | Mean `<= 0.95 px` | ĐẠT |
| **Chốt chặn 2 (`H2`)** | Rung giật `Seq 0002 |Δx(240)|` (Mean / P95 / Max) | `0.70 / 2.0 / 10.0 px` | `2.46 / 10.6 / 54.0 px` | **`0.43 / 2.0 / 7.0 px`** | Mean `<= 0.85`, Max `<= 12.5` | ĐẠT |
| **Chốt chặn 2 (`H2`)** | Số khung khóa tĩnh `STAT` (`0001`, `0002`) | `(38, 73)` | `(0, 69)` | **`(42, 101)`** | `>= (34, 69)` | ĐẠT |
| **Chốt chặn 3 (`H3`)** | Số khung lệch cao độ cắt biên `L / C / R` | `0` | `30` | **`0`** | `== 0` | ĐẠT |
| **Chốt chặn 3 (`H3`)** | Lượt hành lang đâm xuyên BBox phương tiện `<= 25m` | `0` (tổng `18`) | `71` | **`0` (tổng `0`)** | Xe `== 0`, Tổng `<= 12` | ĐẠT |
| **Chốt chặn 3 (`H3`)** | Số khung `Lane C` cắt qua vạch vật lý hợp lệ | `0` | `> 25` | **`0`** | `== 0` | ĐẠT |
| **Chốt chặn 4 (`H4`)** | Nhãn `[EGO]` giả ngoài `40m` / ngoài vạch vật lý | `1` (`0002 f110`) | `143` | **`0` / `0`** | `== 0 / 0` | ĐẠT |
| **Chốt chặn 5 (`H5`)** | Sai số trả lái sau cua `Seq 0001 f0242 |x_c(260) - c_u|` | `~95.0 px` (trễ pha) | `~18.0 px` | **`4.4 px`** | `<= 35.0 px` | ĐẠT |
| **An toàn & Bất biến** | `true_S` / `0002_stat_drift` / `desync` / `vru_draw_over` | `0 / 0.000px / 0 / 1` | `>0 / >0 / 0 / >0` | **`0 / 0.000px / 0 / 0`** | Tất cả `== 0` | ĐẠT |

### 3.2. Kết Quả Cổng Động Học Quỹ Đạo 3D LiDAR (`G1–G6`) & Kiểm Thử 8 Cell `DRY_RUN`
- **`G1` (Liên tục liên khung tại $Z = 18\text{ m}$)**: `max |ΔX_18| = 1.179 m <= 1.80 m`, `P99 = 1.175 m <= 1.20 m`, `sign_flips = 0` — **ĐẠT**.
- **`G2` (Độ bám quỹ đạo thực LiDAR Odometry)**: `ADE_0001_active = 0.513 m <= 0.60 m`, `ADE_0000 = 0.698 m <= 0.80 m` — **ĐẠT**.
- **`G3` (Chống uốn cong giả trên đoạn thẳng `C4`)**: `3.18% (16/503) < 5.0%` — **ĐẠT**.
- **`G4` (Độ trễ thoát cua `C2`)**: `0 frames <= 1 frame` — **ĐẠT**.
- **`G5` (Tỷ lệ nằm trong hành lang mặt đường trống 3D)**: `97.1% > 90.0%` — **ĐẠT**.
- **`G6` (Độ trễ CPU động cơ Clothoid VO & Hợp nhất)**: `Clothoid VO mean = 5.454 ms <= 7.50 ms`, `Full Fusion median = 15.619 ms <= 18.0 ms` (`mean = 16.574 ms`) trên CPU máy trạm kiểm thử — **ĐẠT**.
- **Tổng hợp toàn cục**: `UNIFIED MASTER ALL_PASS (H1-H5 + G1-G6 + SAFETY): True`.
- **Kiểm thử tự động 8 Cell Notebook**: Toàn bộ 8 cell Python trong `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` vượt qua kiểm tra cú pháp `ast.parse` và chạy thông suốt từ Cell 1 đến Cell 8 ở chế độ `DRY_RUN = True` cho cả 4 kịch bản `CASE_1`, `CASE_2`, `CASE_3`, `CASE_4` (xuất đủ JSONL, CSV, biểu đồ PNG, MP4, `run_manifest.json` 17 trường, `SHA256SUMS.txt` và gói nén `.zip`), sau đó giữ nguyên cấu hình sản xuất `DRY_RUN = False` và `ACTIVE_CASE = "CASE_4"`.

---

## 4. Danh Mục Tệp Đã Cập Nhật
1. `/KLTN-ADAS/implementation_plans/implementation_plan_tai_kien_truc_clothoid_v51_5_chot_chan.md`: Kế hoạch tái kiến trúc hệ thống theo 5 chốt chặn kỹ thuật.
2. `/KLTN-ADAS/scripts/clothoid_depth_vo.py`: Bổ sung tích phân Fresnel neo nắp capo 53 hàng neo, giảm chấn phanh chúi mũi và khóa tĩnh quang lưu vi phân.
3. `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md`: Đồng bộ toàn bộ 8 cell thực thi độc lập (`v5.1`) sẵn sàng chạy trực tiếp trên Kaggle GPU Tesla T4.
4. `/KLTN-ADAS/scripts/offline_replay_benchmark.py`: Mở rộng thành bộ kiểm chuẩn đối chiếu vi phân 834 khung hình (`H1–H5` + `G1–G6` + Safety Invariants) và xuất video đối chiếu trực quan Side-by-Side 834 khung hình.
5. `/KLTN-ADAS/implementation_plans/walkthrough_tai_kien_truc_clothoid_v51_5_chot_chan.md`: Báo cáo nghiệm thu kết quả thực nghiệm của nhiệm vụ.
