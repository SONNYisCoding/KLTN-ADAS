# KẾ HOẠCH TRIỂN KHAI: TÁI CẤU TRÚC TOÀN DIỆN MASTER INTEGRATED PIPELINE V3.0
## Kế Thừa Nguyên Bản 3 Phân Hệ Độc Lập & Kiến Trúc Cộng Hưởng Nối Tầng (`1 -> 3 -> (1+3 -> 2) -> 4`)

> **Tài liệu mục tiêu**: `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md`  
> **Tiêu chuẩn tuân thủ**: `AGENTS.md` (5 Nguyên tắc Tối thượng) & Rules `00`–`04` trong `.agents/rules/`.

---

## 1. Bối Cảnh & Chẩn Đoán Kỹ Thuật

Qua rà soát toàn diện mã nguồn của Master Pipeline phiên bản cũ so với 3 phân hệ độc lập đã chạy thực nghiệm thành công, hệ thống ghi nhận 4 vấn đề cốt lõi cần tái cấu trúc triệt để:

1. **Tồn tại mã nguồn trùng lặp 2 phiên bản**: `LaneDetectionAdapter` chứa đồng thời `infer()` (`np.polyfit` cũ) và `infer_raw_dict()`; Cell 4 chứa lẫn lộn `TemporalLaneSmoother` cũ và `SynergisticLaneCorridorEngine` mới.
2. **Tự viết lại sơ sài thay vì kế thừa nguyên bản mã đã kiểm chứng**:
   - Chưa kế thừa trọn vẹn bộ hàm vật lý của Phân hệ 2 (`StandaloneUFLDv2`, `decode_ufld_predictions_dict`, `clean_and_filter_physical_lane`, `AdaptiveLaneWidthEstimator`, `clamp_safety_corridor_with_parked_obstacles`, `build_five_lane_system`).
   - Bị rút gọn sai lệch ở Phân hệ 3 (chỉ cắt ROI 20% ngang, bỏ quên 10% đỉnh & 25% đáy; rút gọn Kalman CV 2x2 thành biến vô hướng 1 chiều; bỏ mất Optical Looming TTC).
3. **Thiếu cơ chế tách Mặt đường vs Vỉa hè / Bóng râm / Dấu hiệu Giao lộ từ `BBox (1) + Depth Map (3) -> Phân hệ 2`**: Cần bổ sung lớp `ObjectMaskedRoadGeometryAnalyzer` dùng phép chiếu ngược Pinhole $H_{\text{ground}}(u, v)$ để lọc điểm neo vỉa hè ($H_{\text{ground}} > 0.18\text{ m}$), kháng nhiễu bóng râm và phát hiện mở rộng giao lộ (`free_space_width_m >= 9.0 m`).
4. **Chuẩn hóa danh mục Dataset đầu vào**: Tinh gọn còn đúng **4 Datasets cốt lõi** (`kltn-adas-baseline-models`, `kltn-adas-integration-data`, `kltn-adas-trained-artifacts`, `kltn-adas-source-bundle`), loại bỏ 3 dataset trùng lặp/không phục vụ Master Pipeline (`kltn-adas-integration-metadata-cache`, `kltn-adas-merged-data-depth`, `kltn-adas-depth-metadata-cache`), và minh bạch yêu cầu liên kết `Depth-Anything-V2`.

---

## 2. Bảng Ánh Xạ Kế Thừa Mã Nguồn Từ 3 Phân Hệ Độc Lập

| Phân hệ nguồn | Các lớp / hàm kế thừa nguyên bản vào Master Pipeline v3.0 | Vai trò trong luồng nối tầng |
| :--- | :--- | :--- |
| **Phân hệ 1 (Detection & Tracking)** | `DetectionTrackingAdapter` (YOLOv10s COCO / BDD100K 10 lớp + ByteTrack `track_low_thresh = 0.30` + `reset_tracker()`) | **Chặng 1**: Cung cấp `tracks` (`bbox`, `track_id`, `class`) ổn định ID. |
| **Phân hệ 3 (Depth & TTC)** | `amp_autocast`, `DepthTTCAdapter` (518px GPU Pure FP16, Adaptive ROI Inset 4 phía `20% / 10% / 25%`, LiDAR OLS `0.997823 * Z + 0.059170`, Kalman CV 2x2 với 3 vùng `R = 0.053 / 0.271 / 3.388`, Inertial Coasting, Optical Looming TTC, Theil-Sen Baseline) | **Chặng 2 (`1 -> 3`)**: Tạo `objects_3d` (cự ly mét, vận tốc, TTC) + `depth_map`. |
| **Phân hệ 2 (Lane & LDW)** | `StandaloneUFLDv2`, `load_ufld_model`, `decode_ufld_predictions_dict`, `pixel_to_ground_meter`, `get_interp_x`, `clean_and_filter_physical_lane`, `select_best_reference_lane`, `AdaptiveLaneWidthEstimator`, `clamp_safety_corridor_with_parked_obstacles` (nâng cấp lọc `Z <= 35m`), `build_five_lane_system` | **Chặng 3 (`1+3 -> 2`)**: Dựng Hệ 5 Làn (`Lane 1, 2` + `Lane L, C, R`) & LDW ISO 17361:2019. |
| **Tầng Cộng hưởng & Quyết định (Master Fusion)** | `ObjectMaskedRoadGeometryAnalyzer` (`H_ground` tách vỉa hè/bóng râm/giao lộ + `filter_raw_lanes_with_3d`), `LeadVehicleAnomalyGate`, `check_3point_ground_patch_in_lane`, `MasterIntegratedPipeline` | **Chặng 3 & Chặng 4**: Cầu nối 3D `1+3 -> 2` và Feedback In-Lane Gating 3 điểm tiếp đất -> FCW ISO 15623. |

---

## 3. Lộ Trình Thực Thi Từng Phần (Modular Staging trong `/KLTN-ADAS/scratch/master_v3_parts/`)

Để bảo toàn chất lượng từng dòng mã nguồn và kiểm chứng AST độc lập trước khi ghép nối:

- [x] **Phần 1 / 4 (`part1_header_cell1_cell2.md`)**: Phần I (Kiến trúc nối tầng + Mermaid + Ma trận 4 Cases + Mục 1.4.1 Đối chiếu cải tiến + Mục 1.5 Danh mục 4 Datasets) + **CELL 1** + **CELL 2**. *(Đã kiểm chứng AST VALID)*.
- [x] **Phần 2 / 4 (`part2_cell3_adapters.md`)**: **CELL 3** — Tầng Adapter 3 phân hệ kế thừa nguyên bản (xóa bỏ toàn bộ code trùng lặp). *(Đã kiểm chứng AST VALID & 0 Undefined Names)*.
- [x] **Phần 3A / 4 (`part3a_cell4_fusion.md`)**: **CELL 4** — `ObjectMaskedRoadGeometryAnalyzer` + `LeadVehicleAnomalyGate` + `check_3point_ground_patch_in_lane` + `MasterIntegratedPipeline`. *(Đã kiểm chứng AST VALID & 0 Undefined Names)*.
- [x] **Phần 3B / 4 (`part3b_cell5_replay_2phase.md`)**: **CELL 5** — Thực thi Replay tách rời 2 Pha trên 100% KITTI Tracking (834 frames) + Xuất `FrameRecord v1.0.0` + Render Video MP4 H.264 với HUD 2 tầng.
- [x] **Phần 4 / 4 (`part4_cell6_7_8_reporting_manifest.md`)**: **CELL 6** (Báo cáo & Biểu đồ thực đo 100%) + **CELL 7** (`run_manifest.json` 16 trường & `SHA256SUMS.txt`) + **CELL 8** (Đóng gói `artifacts_master_{ACTIVE_CASE}.zip`).
- [x] **Chặng Nghiệm Thu Cuối**: Ghép trọn bộ 4 phần vào `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md`, chạy AST + Undefined Names 8/8 cells, chạy `python scripts/audit_adas_rules.py` (`PASS - code 0`), và xuất biên bản nghiệm thu `walkthrough_tai_cau_truc_master_pipeline_v3_ke_thua_3_phan_he.md`.
