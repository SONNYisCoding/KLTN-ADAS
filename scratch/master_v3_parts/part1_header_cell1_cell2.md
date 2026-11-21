# THIẾT KẾ KIẾN TRÚC & NOTEBOOK THỰC THI HỆ THỐNG TÍCH HỢP TOÀN DIỆN (MASTER INTEGRATED PIPELINE)
## Hỗ Trợ 4 Cấu Hình Thực Nghiệm Đối Chứng (Multi-Case Controlled Benchmark)

> **Thông tin Kiến trúc & Tiêu chuẩn Tuân thủ**:
> - **Phạm vi Phân hệ**: Hệ thống Tích hợp Toàn diện (Master Integrated Pipeline v3.0 — Kiến trúc Cộng hưởng Nối tầng `1 -> 3 -> (1+3 -> 2) -> 4`), kết nối đồng bộ 3 phân hệ đã được kiểm chứng thực nghiệm độc lập:
>   + *Phân hệ 1*: Phát hiện & Bám vết Vật thể Thời gian thực (YOLOv10s + ByteTrack)
>   + *Phân hệ 2*: Phát hiện Làn đường, Hệ 5 Làn Vật lý & Cảnh báo Chệch làn (Standalone UFLDv2-R18 FP16 + LDW ISO 17361)
>   + *Phân hệ 3*: Ước lượng Độ sâu Đơn mục & Động cơ Va chạm (Depth Anything V2 Metric ViT-S FP16 + LiDAR Calib + Kalman CV 2x2 + Optical Looming + ISO 15623)
> - **Tiêu chuẩn Thực nghiệm**: Tuân thủ nghiêm ngặt 5 Nguyên tắc Tối thượng trong `AGENTS.md`:
>   + Không cắt xén khung hình heuristic; chạy trọn vẹn 100% 834 khung hình trên cả 3 chuỗi KITTI Tracking (`0000`, `0001`, `0002`).
>   + Hỗ trợ cơ chế `DRY_RUN`: `True` cho kiểm thử thông suốt 30 giây (3 khung hình giả lập), `False` cho thực nghiệm chính thức 834 khung hình.
>   + Tách rời 2 Pha Replay (Pha 1 AI thuần GPU đo đạc trung thực; Pha 2 Render Video HUD tách biệt).
>   + Định dạng xuất chuẩn hóa: Hợp đồng dữ liệu `FrameRecord v1.0.0` và tệp niêm phong `run_manifest.json` đầy đủ 16 trường siêu dữ liệu.

---

## 1. Cơ Sở Phương Pháp Luận Khoa Học & Kiến Trúc Cộng Hưởng Nối Tầng

### 1.1. Luận chứng Khoa học về Kiến trúc Cộng hưởng Nối tầng (`1 -> 3 -> 2 -> 4`)
Trong các hệ thống Hỗ trợ Lái xe Nâng cao (ADAS) chỉ dựa trên thị giác (Only-Vision), việc vận hành 3 mô hình độc lập song song rồi ghép kết quả ở bước cuối dễ gặp hiện tượng **lan truyền và tích lũy sai số (Error Propagation)**:
1. Nếu Phân hệ 1 nhận diện hộp bao (Bounding Box) bị dính nhiều mặt đường hoặc bầu trời, Phân hệ 3 sẽ trích xuất sai độ sâu $Z$ và tính sai thời gian va chạm $TTC$.
2. Nếu Phân hệ 2 suy luận độc lập trên đường đô thị không vạch sơn hoặc bị xe phía trước che khuất, mạng UFLDv2 dễ bắt nhầm gầm xe/vỉa hè thành vạch làn, làm hỏng hành lang dẫn đường và gây cảnh báo giả (False FCW).

Để khắc phục triệt để, Master Integrated Pipeline áp dụng **Kiến trúc Cộng hưởng Nối tầng 4 Chặng (Cascaded Synergistic Pipeline)**:
- **Chặng 1 (Phân hệ 1)**: Phát hiện & bám vết 10 lớp giao thông -> xuất `tracks` (`bbox`, `track_id`, `class`).
- **Chặng 2 (Phân hệ 1 -> Phân hệ 3)**: Dùng `bbox` + `track_id` từ Phân hệ 1 để cắt vùng lõi **Adaptive ROI Inset 4 phía** trên bản đồ độ sâu GPU, hiệu chuẩn LiDAR 64 tia, lọc **Kalman CV 2x2** + **Optical Looming** -> xuất `objects_3d` (cự ly mét thực, vận tốc tương đối, TTC).
- **Chặng 3 (Phân hệ 1 + 3 -> Phân hệ 2)**: Dùng `bbox` của Phân hệ 1 kết hợp bản đồ độ sâu `Z(u, v)` của Phân hệ 3 để xây dựng **Bản đồ Độ sâu & Cao độ Mặt đường Đã Tách Vật Thể (Object-Masked Ground Elevation & Free-Space Map)**, bổ trợ trực tiếp cho Phân hệ 2 qua **4 cơ chế vật lý**:
  1. *Phân tách Mặt đường phẳng vs Lề đường / Vỉa hè (`Ground Elevation Masking`)*: Tính cao độ 3D so với mặt đường $H_{\text{ground}}(u, v) = h_{\text{cam}} - \frac{(v - c_v)\cdot Z(u,v)}{f_v}$ sau khi che mặt nạ BBox vật thể, loại bỏ các điểm neo UFLDv2 rơi lên vỉa hè/gờ đá ($H_{\text{ground}} > 0.18\text{ m}$).
  2. *Kháng nhiễu Bóng râm (`Depth-Plane Shadow Invariance`)*: Khai thác tính bất biến hình học của bản đồ độ sâu trước bóng cây/bóng nhà ($H_{\text{ground}} \approx 0\text{ m}$ liên tục) để không nhầm bóng râm với lề đường hay vạch kẻ.
  3. *Khử nhiễu Vật cản che khuất & Co ngót hành lang 3D*: Loại bỏ điểm neo UFLDv2 đè lên thân xe gần ($Z < 35\text{ m}$) và chỉ co ngót hành lang `Lane L / R` theo xe đỗ lề đường có $Z \le 35\text{ m}$.
  4. *Phát hiện Mở rộng Không gian Giao lộ (`Free-Space Expansion / Intersection Cue`) & Dẫn hướng Xe Dẫn Đầu*: Khi bề rộng mặt đường phẳng tự do đột ngột mở rộng ($> 9.0\text{ m}$) kèm mất vạch dọc, kích hoạt cờ `INTERSECTION_OPEN_SPACE` khóa hướng đi thẳng chống gập mỏ chim; khi mất hoàn toàn cả 2 vạch trên đường đô thị, dùng Xe dẫn đầu hợp lệ (qua `LeadVehicleAnomalyGate`) hỗ trợ dẫn hướng tâm hành lang `Lane C`.
- **Chặng 4 (Hoàn thiện Hệ thống — Feedback Gating)**: Dùng hệ 5 làn hoàn chỉnh (`Lane 1, 2` vật lý + `Lane L, C, R` hành lang an toàn) để kiểm tra **3-Point Ground Patch In-Lane Gating** lên `objects_3d`, chốt cảnh báo **FCW (ISO 15623)** và **LDW (ISO 17361)**.

```mermaid
flowchart TD
    Frame["Khung Hình Video t (KITTI Tracking 834 frames)"]

    subgraph S1 ["Chặng 1: Phân hệ 1 (Detection & Tracking)"]
        Det["YOLOv10s (COCO / BDD100K 10 lớp)<br/>+ ByteTrack (Pareto low_thresh=0.30)"]
    end

    subgraph S2 ["Chặng 2: Phân hệ 3 (Depth & TTC — Nhận 1 -> 3)"]
        Dep["Depth Anything V2 Metric ViT-S (518px FP16)<br/>+ Adaptive ROI Inset 4 phía + LiDAR 64-beam Calib"]
        TTC["Kalman CV 2x2 (3 vùng R) + Optical Looming<br/>+ Theil-Sen Baseline -> objects_3d"]
    end

    subgraph S3 ["Chặng 3: Phân hệ 2 (Lane & LDW — Nhận 1+3 -> 2)"]
        UFLD["StandaloneUFLDv2 (Pure PyTorch FP16)<br/>+ Giải mã 91,224 logits -> Dict 4 làn"]
        Syn["Object-Masked Road Elevation & Free-Space (1+3 -> 2):<br/>1. Tách Mặt đường vs Vỉa hè (H_ground > 0.18m) & Kháng Bóng râm<br/>2. Obstacle Masking 3D & Co ngót hành lang xe đỗ (Z <= 35m)<br/>3. Dấu hiệu Giao lộ (Free-Space > 9m) & Lead Vehicle Guidance"]
        FiveLane["Lọc độ dốc/EMA + Adaptive Width<br/>+ Hệ 5 Làn (Lane 1,2 + Lane L,C,R)"]
    end

    subgraph S4 ["Chặng 4: Hoàn Thiện Hệ Thống (Feedback Gating & Output)"]
        Gate["3-Point Ground Patch In-Lane Gating"]
        FCW["Cảnh báo Va chạm FCW (ISO 15623)"]
        LDW["Cảnh báo Chệch làn LDW (ISO 17361)"]
        Out["Pha 1: FrameRecord v1.0.0 + Metrics<br/>Pha 2: Video HUD 2 tầng + Manifest SHA-256"]
    end

    Frame --> Det
    Frame --> Dep
    Frame --> UFLD
    Det -- "tracks (bbox, track_id)" --> Dep
    Dep --> TTC
    Det -- "bbox mask (tách vật thể / xe đỗ)" --> Syn
    Dep -- "depth_map Z(u,v)" --> Syn
    TTC -- "objects_3d (Z, vz, lead_vehicle)" --> Syn
    UFLD --> Syn
    Syn --> FiveLane
    FiveLane --> Gate
    TTC --> Gate
    Gate --> FCW
    FiveLane --> LDW
    FCW --> Out
    LDW --> Out
```

---

### 1.2. Ma Trận Cấu Hình Thực Nghiệm Đối Chứng (CASE_CONFIG Matrix)

Hệ thống cho phép chuyển đổi tức thời giữa 4 kịch bản đối chứng công bằng thông qua biến `ACTIVE_CASE`:

| Kịch Bản | Phân Hệ 1 (Detection & Tracking) | Phân Hệ 2 (Lane Detection & LDW) | Phân Hệ 3 (Depth & TTC) | Chế Độ Tích Hợp | Mục Đích Khoa Học |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`CASE_1`** | **Baseline Gốc** (`yolov10s.pt` COCO + ByteTrack mặc định) | **Baseline Gốc** (`StandaloneUFLDv2` thô, không lọc vật lý, không co ngót) | **Baseline Gốc** (`Z_raw` chưa hiệu chuẩn LiDAR + Theil-Sen cơ bản) | `parallel_baseline` | **Mốc Đối Chuẩn Tuyệt Đối**: Đánh giá trần hiệu năng và độ trễ khi tích hợp 100% mô hình gốc tác giả. |
| **`CASE_2`** | **Thực Nghiệm Nhóm** (`best.pt` BDD100K 10 lớp + ByteTrack `0.30`) | **Baseline Gốc** (`StandaloneUFLDv2` thô) | **Baseline Gốc** (`Z_raw` + Theil-Sen cơ bản) | `parallel_baseline` | **Cô Lập Phân Hệ 1**: Đo mức độ cải thiện cảnh báo vật thể khi nâng cấp Detection 10 lớp + Tracking Pareto. |
| **`CASE_3`** | **Thực Nghiệm Nhóm** (`best.pt` BDD100K 10 lớp + ByteTrack `0.30`) | **Thực Nghiệm Nhóm** (Lọc độ dốc/EMA + Adaptive Width + Hệ 5 Làn + Cộng hưởng `1+3 -> 2`) | **Baseline Gốc** (`Z_raw` + Theil-Sen cơ bản) | `synergistic_v3` | **Đánh Giá Tương Tác `1+3 -> 2`**: Đo hiệu quả của hệ 5 làn, co ngót hành lang và lọc vật thể trong làn `in_ego_lane`. |
| **`CASE_4`** | **Thực Nghiệm Nhóm** (`best.pt` BDD100K 10 lớp + ByteTrack `0.30`) | **Thực Nghiệm Nhóm** (Hệ 5 Làn + Cộng hưởng `1+3 -> 2` toàn diện) | **Thực Nghiệm Nhóm** (ROI 4 phía + LiDAR Calib + Kalman CV 2x2 + Optical Looming) | `synergistic_v3` | **Hệ Thống Đề Xuất Toàn Diện**: Đánh giá đầy đủ năng lực an toàn (FCW + LDW) và hiệu năng thời gian thực của toàn bộ giải pháp. |

---

### 1.3. Ngân Sách Thời Gian Thực (Real-time Latency Budget)
Để đảm bảo vận hành thời gian thực ($\ge 30\text{ FPS} \implies \text{Chu kỳ } \le 33.3\text{ ms}$, ngưỡng trần tích hợp $\le 35.0\text{ ms}$ trên GPU Tesla T4 / RTX 4060):

$$\text{Latency}_{\text{Total}} = t_{\text{Det}} + t_{\text{ByT}} + t_{\text{Depth}} + t_{\text{TTC}} + t_{\text{Lane}} + t_{\text{Fusion}} \le 35.0\text{ ms}$$

- $t_{\text{Det}} \approx 7.0\text{ ms}$ (YOLOv10s FP16 không NMS) + $t_{\text{ByT}} \approx 2.4\text{ ms}$ (ByteTrack 2 tầng).
- $t_{\text{Depth}} \approx 12.0\text{ ms}$ (Depth Anything V2 Metric ViT-S 518px Pure FP16) + $t_{\text{TTC}} \approx 0.2\text{ ms}$ (Kalman CV 2x2).
- $t_{\text{Lane}} \approx 4.7\text{ ms}$ (StandaloneUFLDv2 ResNet-18 Pure FP16).
- $t_{\text{Fusion}} \approx 0.8\text{ ms}$ (Hệ 5 làn + 3 điểm chạm `1+3 -> 2` + In-Lane Gating ISO).

---

### 1.4. Danh Mục Dataset Trọng Số Baseline Chuẩn (`kltn-adas-baseline-models`)

Toàn bộ 3 tệp trọng số Baseline gốc được tải một lần duy nhất và đóng gói thành Kaggle Dataset **`kltn-adas-baseline-models`** (~880 MB nén / ~957 MB giải nén, gồm 5 tệp phẳng: 3 trọng số + `dataset-metadata.json` + `SHA256SUMS.txt`):

| Phân Hệ ADAS | Mô Hình Học Thuật | Bài Báo & Tác Giả | Tên Tệp Trong Dataset | Dung Lượng Thực Tế | Nguồn Gốc Chính Thức |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **Phân hệ 1: Detection** | **YOLOv10s** | *YOLOv10: Real-Time End-to-End Object Detection* (Wang et al., 2024) | `yolov10s.pt` | 32.96 MB | `THU-MIG/yolov10` release v1.1 |
| **Phân hệ 2: Lane** | **UFLDv2 ResNet-18** | *Ultra Fast Lane Detection with Hybrid Anchor* (Qin et al., TPAMI 2022) | `culane_res18.pth` | 825.26 MB | Google Drive tác giả `cfzd` (128 keys chuẩn Hybrid Anchor) |
| **Phân hệ 3: Depth** | **Depth Anything V2 Metric ViT-S** | *Depth Anything V2* (Yang et al., 2024) | `depth_anything_v2_metric_vkitti_vits.pth` | 99.22 MB | HuggingFace `Depth-Anything-V2-Metric-VKITTI-Small` |

---

### 1.4.1. Bảng Đối Chiếu Các Cải Tiến Kỹ Thuật Kế Thừa Nguyên Bản Từ 3 Phân Hệ Độc Lập So Với Bản Gốc Tác Giả

Toàn bộ mã nguồn thực thi trong Cell 3 và Cell 4 **kế thừa trực tiếp các hàm và lớp đã chạy thực nghiệm thành công từ 3 phân hệ độc lập** (không tự viết lại sơ sài), giải quyết triệt để các điểm yếu của mã nguồn gốc tác giả:

| Phân Hệ | Hạn Chế Của Bản Gốc Tác Giả | Mã Nguồn Cải Tiến Kế Thừa Nguyên Bản Từ Phân Hệ Độc Lập | Vai Trò Trong Luồng Nối Tầng `1 -> 3 -> (1+3 -> 2) -> 4` |
| :--- | :--- | :--- | :--- |
| **Phân hệ 1 (Detection & Tracking)** | - YOLOv10 gốc huấn luyện trên COCO 80 lớp.<br>- ByteTrack mặc định `track_low_thresh = 0.10`, không tự reset giữa các chuỗi video. | 1. Fine-tune `yolov10s` trên **BDD100K 10 lớp giao thông** (`yolov10s_confirm_seed17/weights/best.pt`).<br>2. Tối ưu điểm Pareto Tracking `track_low_thresh = 0.30`.<br>3. Cơ chế `reset_tracker()` cô lập tuyệt đối giữa các sequence (`0000`, `0001`, `0002`). | **Chặng 1**: Cung cấp `tracks` (`bbox`, `track_id`, `class`) ổn định ID làm đầu vào cho cả Chặng 2 và Chặng 3. |
| **Phân hệ 3 (Depth & TTC)** | - Suy luận FP32 + resize `INTER_CUBIC` trên CPU gây độ trễ $25.5\text{ ms}$.<br>- Trôi dạt cự ly mét từ Virtual KITTI sang KITTI thực tế.<br>- Hoàn toàn không có ROI chống tràn nền, không có bộ lọc thời gian và không có động cơ TTC. | 1. **Tiền xử lý GPU 518px + `amp_autocast` Pure FP16**: Đưa độ trễ từ $25.5\text{ ms}$ xuống $\approx 12.0\text{ ms}$, tính ROI ngay trên GPU Tensor.<br>2. **Adaptive ROI Inset 4 phía**: Cắt lùi **20% cạnh ngang, 25% đáy hộp (tránh mặt đường), 10% đỉnh hộp (tránh bầu trời)**.<br>3. **Hiệu chuẩn OLS LiDAR 64 tia**: $Z_{\text{calib}} = 0.997823 \cdot Z_{\text{raw}} + 0.059170$.<br>4. **Kalman CV 1D Ma trận 2x2 thích nghi 3 vùng sai số LiDAR** (`R = 0.053 / 0.271 / 3.388`) + ràng buộc gia tốc $|a| \le 6.0\text{ m/s}^2$ + **Inertial Coasting Latch** + **Optical Looming TTC** (EMA diện tích bbox). | **Chặng 2 (`1 -> 3`)**: Chuyển hóa `tracks` 2D thành `objects_3d` (cự ly mét, vận tốc, TTC) chuẩn ISO 15623 và cung cấp chiều sâu 3D cho Chặng 3. |
| **Phân hệ 2 (Lane & LDW)** | - Repo gốc phụ thuộc C++/MMCV nặng nề, chỉ xuất file text benchmark C++.<br>- Không có API thời gian thực, rung giật mạnh (jitter), mất dấu khi vào đường không vạch sơn hoặc bị xe trước che khuất. | 1. **`StandaloneUFLDv2` + `load_ufld_model()`**: Kiến trúc thuần PyTorch 100% (Zero Git Clone, khớp 128/128 keys `culane_res18.pth`, FP16 $\approx 4.7\text{ ms}$).<br>2. **`decode_ufld_predictions_dict()`**: Giải mã 91,224 logits (72 hàng neo + 81 cột neo), cổng `exist_row > 0.50`, lọc trần chân trời $y \ge 215\text{px}$.<br>3. **`clean_and_filter_physical_lane()` & `select_best_reference_lane()`**: Khống chế độ dốc phối cảnh $|dx| \le |dy| \cdot 0.50$ + EMA ($\alpha = 0.75$) + chấm điểm chọn vạch mốc.<br>4. **`AdaptiveLaneWidthEstimator` & `build_five_lane_system()`**: Ước lượng bề rộng làn `[2.20m, 3.75m]` (3 subcase), tách bạch vạch vật lý (`Lane 1, 2`) và hành lang an toàn (`Lane L, C, R`).<br>5. **`clamp_safety_corridor_with_parked_obstacles()`**: Co ngót hành lang theo xe đỗ bên lề. | **Chặng 3 (`1+3 -> 2`)**: Kế thừa lõi 5 làn và mở rộng **3 điểm chạm cộng hưởng 3D**: (i) Obstacle Masking điểm neo UFLDv2 ($Z < 35\text{ m}$); (ii) Co ngót hành lang có lọc chiều sâu 3D ($Z \le 35\text{ m}$); (iii) Dẫn hướng tâm hành lang `Lane C` bằng Xe dẫn đầu qua `LeadVehicleAnomalyGate` khi mất cả 2 vạch sơn. |

---

### 1.5. Danh Mục 4 Datasets Đầu Vào Cốt Lõi Cho Master Pipeline (Gọn Nhẹ, Không Trùng Lặp)

Master Pipeline thực thi trên tập dữ liệu tích hợp chung **KITTI Tracking (834 frames / 3 sequences)**, do đó chỉ cần gắn đúng **4 Datasets** sau qua nút **`+ Add Input`** trên Kaggle:

| STT | Tên Dataset Trên Kaggle | Nguồn / Slug | Dung Lượng | Vai Trò & Tệp Cung Cấp | Mức Độ Bắt Buộc |
| :---: | :--- | :--- | :---: | :--- | :--- |
| **1** | **`kltn-adas-baseline-models`** | `sonnyiscoding/kltn-adas-baseline-models` | ~957 MB | Cung cấp 3 trọng số gốc: `yolov10s.pt`, `culane_res18.pth`, `depth_anything_v2_metric_vkitti_vits.pth` (Lưu ý: không chứa thư mục mã nguồn `Depth-Anything-V2`). | **Bắt buộc** (Mọi CASE) |
| **2** | **`kltn-adas-integration-data`** | `sonnyiscoding/kltn-adas-integration-data` | ~4.96 GB | Cung cấp 100% ảnh **KITTI Tracking (834 frames)** tại `canonical/KITTI/Tracking/` và **đã tích hợp sẵn** `canonical/Integration/kitti_tracking_full_cache.json`. | **Bắt buộc** (`DRY_RUN = False`) |
| **3** | **`kltn-adas-trained-artifacts`** | `sonnyiscoding/kltn-adas-trained-artifacts` | ~152 MB | Cung cấp trọng số tự huấn luyện của nhóm (`yolov10s_confirm_seed17/weights/best.pt`). | **Bắt buộc cho `CASE_2, 3, 4`** |
| **4** | **`kltn-adas-source-bundle`** | `sonnyiscoding/kltn-adas-source-bundle` | ~285 MB | Cung cấp `FULL_SOURCE_BUNDLE.md` chứa 73 tệp mã nguồn chuẩn hợp đồng (`src/adas_baselines/contracts.py`, `adapters.py`). | **Khuyến nghị** (Nạp hợp đồng chuẩn) |

> [!NOTE]
> **Minh bạch về các dataset KHÔNG cần gắn vào Master Pipeline và yêu cầu mạng cho `Depth-Anything-V2`**:
> - **Không cần gắn `kltn-adas-integration-metadata-cache`**: Vì tệp `kitti_tracking_full_cache.json` đã nằm sẵn bên trong `kltn-adas-integration-data/canonical/Integration/`.
> - **Không cần gắn `kltn-adas-merged-data-depth` (13.49 GB) và `kltn-adas-depth-metadata-cache` (50 KB)**: Hai bộ này chỉ phục vụ benchmark độc lập 1.000 ảnh KITTI Depth Val và 1.500 video CCD của Phân hệ 3.
> - **Về mã nguồn `Depth-Anything-V2`**: Vì `kltn-adas-baseline-models` và `kltn-adas-source-bundle` không chứa sẵn thư mục `Depth-Anything-V2/metric_depth`, Cell 1 sẽ ưu tiên tìm ở đường dẫn offline cục bộ trước; nếu chưa có và đang chạy trên Kaggle với `Internet: ON`, Cell 1 tự động `git clone` 1 lần duy nhất (giống hệt Cell 2 đã kiểm chứng của Phân hệ 3). Nếu muốn chạy 100% `Internet: OFF`, chỉ cần bổ sung thư mục `Depth-Anything-V2` vào một Kaggle Input Dataset.

---

## 2. Mã Nguồn Notebook Thực Thi Toàn Diện (8 Cells Executable)

### CELL 1: Cấu Hình Hệ Thống, Chọn Kịch Bản (`CASE_1..4`), Bung Bundle & Liên Kết Runtime
```python
# ==============================================================================
# CELL 1: CẤU HÌNH HỆ THỐNG, TOÀN VẸN SEED & BỘ CHỌN KỊCH BẢN THỰC NGHIỆM (4 CASES)
# ==============================================================================
import os
import sys
import time
import json
import random
import hashlib
import subprocess
import warnings
from pathlib import Path
import numpy as np
import cv2
import torch
import torch.nn as nn

warnings.filterwarnings("ignore", category=SyntaxWarning)

print("=" * 90)
print("🚀 [CELL 1] CẤU HÌNH HỆ THỐNG, TOÀN VẸN SEED & BỘ CHỌN KỊCH BẢN (MASTER PIPELINE V3.0)")
print("=" * 90)

# ------------------------------------------------------------------------------
# 1. CỜ ĐIỀU KHIỂN CHÍNH & BỘ CHỌN KỊCH BẢN (QUY ĐỊNH BẮT BUỘC THEO AGENTS.md)
# DRY_RUN = True  : Kiểm thử cú pháp nhanh (3 khung hình giả lập) trong ~30 giây.
# DRY_RUN = False : Thực nghiệm chính thức 100% trên 834 khung hình KITTI Tracking.
# ------------------------------------------------------------------------------
DRY_RUN = False
ACTIVE_CASE = "CASE_4"  # Lựa chọn: "CASE_1", "CASE_2", "CASE_3", "CASE_4"
ACTIVE_SEQUENCES = ["0000", "0001", "0002"]  # Trọn vẹn 3 chuỗi KITTI Tracking (834 frames)

CASE_MATRIX = {
    "CASE_1": {
        "det": "baseline", "depth": "baseline", "lane": "baseline",
        "fusion_mode": "parallel_baseline",
        "desc": "Toàn bộ Baseline SOTA gốc (Parallel Gating)"
    },
    "CASE_2": {
        "det": "custom", "depth": "baseline", "lane": "baseline",
        "fusion_mode": "parallel_baseline",
        "desc": "Nâng cấp Phân hệ 1 (YOLOv10s BDD100K 10 lớp + ByteTrack 0.30)"
    },
    "CASE_3": {
        "det": "custom", "depth": "baseline", "lane": "custom",
        "fusion_mode": "synergistic_v3",
        "desc": "Nâng cấp Phân hệ 1 + 2 (Hệ 5 Làn + Cộng hưởng 1+3 -> 2)"
    },
    "CASE_4": {
        "det": "custom", "depth": "custom", "lane": "custom",
        "fusion_mode": "synergistic_v3",
        "desc": "Hệ Thống Đề Xuất Toàn Diện (1 -> 3 -> 2 -> 4 Synergistic Master v3.0)"
    }
}
assert ACTIVE_CASE in CASE_MATRIX, f"Kịch bản không hợp lệ: {ACTIVE_CASE}"
CURRENT_CONFIG = CASE_MATRIX[ACTIVE_CASE]

# Khóa Random Seed tái lập 100%
GLOBAL_SEED = 42
random.seed(GLOBAL_SEED)
np.random.seed(GLOBAL_SEED)
torch.manual_seed(GLOBAL_SEED)
if torch.cuda.is_available():
    torch.cuda.manual_seed_all(GLOBAL_SEED)

# Khắc phục tương thích weights_only trên PyTorch 2.6+ (Chống RecursionError khi chạy lại Cell)
import torch.serialization
_orig_unpatched_load = torch.serialization.load
if not getattr(torch, "_is_safe_patched", False):
    def _safe_torch_load(*args, **kwargs):
        if "weights_only" not in kwargs:
            kwargs["weights_only"] = False
        return _orig_unpatched_load(*args, **kwargs)
    torch.load = _safe_torch_load
    torch._is_safe_patched = True

# Thiết lập thư mục làm việc tập trung (Portable Paths)
WORKSPACE = Path("/kaggle/working/KLTN_MasterPipeline") if os.path.exists("/kaggle") else Path("./runs/master_pipeline")
WORKSPACE.mkdir(parents=True, exist_ok=True)
RUN_DIR = WORKSPACE / f"run_{ACTIVE_CASE.lower()}"
RUN_DIR.mkdir(parents=True, exist_ok=True)
(RUN_DIR / "visualizations").mkdir(exist_ok=True)
(RUN_DIR / "logs").mkdir(exist_ok=True)

# ------------------------------------------------------------------------------
# 2. KIỂM TRA THƯ VIỆN PHÂN HỆ 1 (ultralytics, lap) & BUNG MÃ NGUỒN BUNDLE
# ------------------------------------------------------------------------------
try:
    import ultralytics
    import lap
    print(f"[CELL 1] ✅ Đã sẵn sàng ultralytics v{ultralytics.__version__} và lap (ByteTrack).")
except ImportError:
    print("[CELL 1] ⏳ Đang cài đặt ultralytics và lap>=0.5.12 cho Phân hệ 1...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "ultralytics", "lap>=0.5.12"])
        import ultralytics
        print(f"[CELL 1] ✅ Cài đặt thành công ultralytics v{ultralytics.__version__}!")
    except Exception as e:
        print(f"[CELL 1 ⚠️] Không thể cài đặt trực tuyến ({e}). Kiểm tra Internet hoặc gói có sẵn.")

# Bung mã nguồn chuẩn hợp đồng từ FULL_SOURCE_BUNDLE.md (kltn-adas-source-bundle)
BUNDLE_CANDIDATES = [
    Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-source-bundle/FULL_SOURCE_BUNDLE.md"),
    Path("/kaggle/input/kltn-adas-source-bundle/FULL_SOURCE_BUNDLE.md"),
    WORKSPACE / "FULL_SOURCE_BUNDLE.md",
    Path("./FULL_SOURCE_BUNDLE.md")
]
bundle_file = next((p for p in BUNDLE_CANDIDATES if p.exists()), None)
if bundle_file and not (WORKSPACE / "src" / "adas_baselines").exists():
    try:
        content = bundle_file.read_text(encoding="utf-8").replace("\r\n", "\n")
        repo_marker = "==== REPOSITORY_PAYLOAD_START ===="
        if repo_marker in content:
            blocks = content.split(repo_marker)[-1].split("=== START FILE: ")[1:]
            for b in blocks:
                rel_path = b.split(" ===")[0].strip()
                raw_content = b.split("--- RAW CONTENT BEGIN ---\n")[1].split("\n--- RAW CONTENT END ---")[0]
                target_path = WORKSPACE / rel_path
                target_path.parent.mkdir(parents=True, exist_ok=True)
                target_path.write_text(raw_content, encoding="utf-8")
            print(f"[CELL 1] 📦 Đã phục dựng {len(blocks)} tệp mã nguồn chuẩn hợp đồng vào {WORKSPACE}!")
    except Exception as e:
        print(f"[CELL 1 ℹ️] Thông báo khi giải nén bundle: {e}")

for p_sys in [WORKSPACE, WORKSPACE / "src", Path("./src"), Path(".")]:
    if p_sys.exists() and str(p_sys.resolve()) not in sys.path:
        sys.path.insert(0, str(p_sys.resolve()))

# ------------------------------------------------------------------------------
# 3. LIÊN KẾT MODULE DEPTH-ANYTHING-V2 (PHÂN HỆ 3 — KẾ THỪA CELL 2 PHÂN HỆ 3)
# ------------------------------------------------------------------------------
depth_imported = False
try:
    from depth_anything_v2.dpt import DepthAnythingV2
    depth_imported = True
    print("[CELL 1] ✅ Đã tìm thấy module DepthAnythingV2 trong runtime hiện tại.")
except ImportError:
    pass

if not depth_imported:
    DEPTH_REPO_CANDIDATES = [
        Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-source-bundle/Depth-Anything-V2"),
        Path("/kaggle/input/kltn-adas-source-bundle/Depth-Anything-V2"),
        Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-baseline-models/Depth-Anything-V2"),
        Path("/kaggle/input/kltn-adas-baseline-models/Depth-Anything-V2"),
        WORKSPACE / "Depth-Anything-V2",
        Path("/kaggle/working/Depth-Anything-V2"),
        Path("./Depth-Anything-V2")
    ]
    repo_found = next((p for p in DEPTH_REPO_CANDIDATES if p.exists()), None)
    if repo_found:
        m_path = repo_found / "metric_depth"
        target_p = m_path if m_path.exists() else repo_found
        sys.path.insert(0, str(target_p.resolve()))
        try:
            from depth_anything_v2.dpt import DepthAnythingV2
            depth_imported = True
            print(f"[CELL 1] 📦 Đã liên kết module DepthAnythingV2 offline từ: {repo_found}")
        except ImportError:
            pass

if not depth_imported and not DRY_RUN:
    DEPTH_CLONE_DIR = Path("/kaggle/working/Depth-Anything-V2") if os.path.exists("/kaggle") else (WORKSPACE / "Depth-Anything-V2")
    if not DEPTH_CLONE_DIR.exists():
        print("[CELL 1] ⏳ Chưa thấy thư mục offline, đang clone official repo Depth-Anything-V2...")
        try:
            subprocess.check_call(["git", "clone", "-q", "https://github.com/DepthAnything/Depth-Anything-V2.git", str(DEPTH_CLONE_DIR)])
        except Exception as e:
            print(f"[CELL 1 ⚠️] Không thể clone Depth-Anything-V2 ({e}). Cần bật Internet: ON hoặc đính kèm repo offline.")
    m_path = DEPTH_CLONE_DIR / "metric_depth"
    if m_path.exists() and str(m_path.resolve()) not in sys.path:
        sys.path.insert(0, str(m_path.resolve()))
    try:
        from depth_anything_v2.dpt import DepthAnythingV2
        depth_imported = True
        print("[CELL 1] ✅ Đã nạp thành công module DepthAnythingV2!")
    except ImportError as e:
        print(f"[CELL 1 ⚠️] Chưa nạp được DepthAnythingV2: {e}")

print("[CELL 1] ✅ Phân hệ 2 (StandaloneUFLDv2) sử dụng kiến trúc Pure PyTorch tự túc (Zero Git Clone).")

# ------------------------------------------------------------------------------
# 4. THÔNG SỐ VẬT LÝ CAMERA PINHOLE KITTI & NGƯỠNG CHUẨN ISO 15623 / ISO 17361
# ------------------------------------------------------------------------------
ADAS_CONFIG = {
    "camera": {
        "f_u_px": 721.5377, "f_v_px": 721.5377,
        "c_u_px": 609.5593, "c_v_px": 172.8540,
        "c_v_effective_px": 165.0, "h_cam_m": 1.65
    },
    "image": {
        "raw_width": 1242, "raw_height": 375,
        "crop_top_y_px": 150, "ground_horizon_cutoff_y_px": 215.0
    },
    "vehicle": {
        "vehicle_width_m": 1.82, "safe_clearance_m": 0.45
    },
    "infrastructure": {
        "standard_lane_width_m": 3.50,
        "min_valid_lane_width_m": 2.20,
        "max_valid_lane_width_m": 3.75
    },
    "tracking": {
        "imgsz": 640, "conf": 0.25, "iou": 0.45,
        "bytetrack_low_thresh": 0.30
    },
    "depth_calibration": {
        "lidar_alpha": 0.997823,        # Hồi quy OLS 4.294 mẫu LiDAR 64 tia
        "lidar_beta": 0.059170,         # Hệ số bù tuyến tính (mét)
        "roi_inset_x": 0.20,            # Cắt lùi 20% mỗi cạnh ngang
        "roi_inset_top": 0.10,          # Cắt lùi 10% đỉnh hộp (tránh bầu trời)
        "roi_inset_bottom": 0.25,       # Cắt lùi 25% đáy hộp (tránh mặt đường)
        "max_accel_mps2": 6.0,          # Ràng buộc gia tốc vật lý ô tô
        "max_coast_frames": 3,          # Inertial State Latching (coast < 4)
        "closing_speed_thresh_mps": -0.50
    },
    "synergy": {
        "obstacle_mask_max_z_m": 35.0,     # Ngưỡng chiều sâu khử nhiễu điểm neo & co ngót hành lang
        "curb_elevation_thresh_m": 0.18,   # Ngưỡng cao độ H_ground tách vỉa hè/lề đường vs mặt đường phẳng
        "intersection_width_thresh_m": 9.0,# Ngưỡng bề rộng Free-Space phát hiện mở rộng giao lộ (ngã 3/ngã 4)
        "lead_guide_min_z_m": 5.0,
        "lead_guide_max_z_m": 45.0
    },
    "ldw": {
        "alert_offset_m": 0.45,         # Ngưỡng ISO 17361
        "tlc_alert_s": 1.20
    }
}

CAMERA_IMG_W = int(ADAS_CONFIG["image"]["raw_width"])
CAMERA_IMG_H = int(ADAS_CONFIG["image"]["raw_height"])
FCW_ALERT_TTC_THRESHOLD = 2.7     # ISO 15623 Level 1 Caution <= 2.7s
FCW_CRITICAL_TTC_THRESHOLD = 1.6  # ISO 15623 Level 2 Critical Brake <= 1.6s
FCW_CLOSING_SPEED_MPS = float(ADAS_CONFIG["depth_calibration"]["closing_speed_thresh_mps"])
LDW_ALERT_OFFSET_THRESHOLD = float(ADAS_CONFIG["ldw"]["alert_offset_m"])

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"[CELL 1] Thiết bị thực thi: {DEVICE}")
if torch.cuda.is_available():
    print(f"[CELL 1] GPU Model: {torch.cuda.get_device_name(0)} | VRAM: {torch.cuda.get_device_properties(0).total_memory / (1024**2):.1f} MB")
print(f"[CELL 1] Kịch bản: {ACTIVE_CASE} — {CURRENT_CONFIG['desc']}")
print(f"[CELL 1] Cấu hình: Det={CURRENT_CONFIG['det']} | Depth={CURRENT_CONFIG['depth']} | Lane={CURRENT_CONFIG['lane']} | Fusion={CURRENT_CONFIG['fusion_mode']}")
print(f"[CELL 1] Thư mục kết quả: {RUN_DIR.resolve()} | DRY_RUN = {DRY_RUN}")
```

---

### CELL 2: Định Tuyến 4 Datasets Đầu Vào & Xác Thực Trọng Số O(1)
```python
# ==============================================================================
# CELL 2: ĐỊNH TUYẾN 4 DATASETS ĐẦU VÀO & XÁC THỰC TRỌNG SỐ O(1) (OFFLINE READY)
# ==============================================================================
print("=" * 90)
print("📦 [CELL 2] ĐỊNH TUYẾN 4 DATASETS & XÁC THỰC TRỌNG SỐ CHO KỊCH BẢN", ACTIVE_CASE)
print("=" * 90)

def resolve_model_path(filename, custom_rel_path=None):
    """Tra cứu đường dẫn tệp trọng số theo danh sách cố định O(1) (tuyệt đối không quét đệ quy)."""
    candidate_paths = []
    if custom_rel_path:
        candidate_paths.extend([
            Path(f"/kaggle/input/datasets/sonnyiscoding/kltn-adas-trained-artifacts/{custom_rel_path}"),
            Path(f"/kaggle/input/kltn-adas-trained-artifacts/{custom_rel_path}"),
            Path(f"/kaggle/working/KLTN_Detection/runs/detect/{custom_rel_path}"),
            Path(f"/kaggle/working/{custom_rel_path}"),
            Path(f"./kltn-adas-trained-artifacts/{custom_rel_path}"),
            Path(f"./{custom_rel_path}"),
            Path(custom_rel_path)
        ])

    candidate_paths.extend([
        Path(f"/kaggle/input/datasets/sonnyiscoding/kltn-adas-baseline-models/kltn-adas-baseline-models/{filename}"),
        Path(f"/kaggle/input/kltn-adas-baseline-models/kltn-adas-baseline-models/{filename}"),
        Path(f"/kaggle/input/datasets/sonnyiscoding/kltn-adas-baseline-models/{filename}"),
        Path(f"/kaggle/input/kltn-adas-baseline-models/{filename}"),
        Path(f"/kaggle/input/datasets/sonnyiscoding/kltn-adas-trained-artifacts/{filename}"),
        Path(f"/kaggle/input/kltn-adas-trained-artifacts/{filename}"),
        Path(f"./checkpoints/baselines/{filename}"),
        Path(f"./checkpoints/{filename}"),
        Path(f"./Data/models/{filename}"),
        Path(f"./{filename}")
    ])

    for p in candidate_paths:
        try:
            if p.is_file() and p.stat().st_size > 1024:
                return p.resolve()
        except Exception:
            pass

    target_name = custom_rel_path if custom_rel_path else filename
    return Path("/kaggle/input/kltn-adas-baseline-models") / target_name

# Định tuyến trọng số cho 4 CASES:
# Lưu ý: Với Phân hệ 2 và Phân hệ 3, bản 'custom' kế thừa cùng checkpoint nền (culane_res18.pth,
# depth_anything_v2_metric_vkitti_vits.pth) và tạo khác biệt khoa học bằng thuật toán xử lý vật lý
# (Hệ 5 làn + Lọc độ dốc/EMA + LiDAR Calib + Kalman CV 2x2 + Optical Looming + Cộng hưởng 1+3->2).
_det_base = resolve_model_path("yolov10s.pt")
_det_cust = resolve_model_path("yolov10s_bdd100k_best.pt", "yolov10s_confirm_seed17/weights/best.pt")
_dep_base = resolve_model_path("depth_anything_v2_metric_vkitti_vits.pth")
_lan_base = resolve_model_path("culane_res18.pth")

MODEL_CATALOG = {
    "det_baseline":   _det_base,
    "det_custom":     _det_cust,
    "depth_baseline": _dep_base,
    "depth_custom":   _dep_base,
    "lane_baseline":  _lan_base,
    "lane_custom":    _lan_base
}

ACTIVE_MODEL_PATHS = {
    "det":   MODEL_CATALOG[f"det_{CURRENT_CONFIG['det']}"],
    "depth": MODEL_CATALOG[f"depth_{CURRENT_CONFIG['depth']}"],
    "lane":  MODEL_CATALOG[f"lane_{CURRENT_CONFIG['lane']}"]
}

# 1. Kiểm tra trạng thái 4 Datasets cốt lõi của Master Pipeline
CORE_DATASETS_CHECK = {
    "kltn-adas-baseline-models": [
        Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-baseline-models"),
        Path("/kaggle/input/kltn-adas-baseline-models")
    ],
    "kltn-adas-integration-data": [
        Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-integration-data"),
        Path("/kaggle/input/kltn-adas-integration-data")
    ],
    "kltn-adas-trained-artifacts": [
        Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-trained-artifacts"),
        Path("/kaggle/input/kltn-adas-trained-artifacts")
    ],
    "kltn-adas-source-bundle": [
        Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-source-bundle"),
        Path("/kaggle/input/kltn-adas-source-bundle")
    ]
}

print("\n[CELL 2] Trạng thái 4 Datasets đầu vào cốt lõi:")
for ds_name, ds_cands in CORE_DATASETS_CHECK.items():
    found_dir = next((p for p in ds_cands if p.exists()), None)
    status = f"✅ SẴN SÀNG ({found_dir})" if found_dir else "ℹ️ CHƯA GẮN"
    print(f"  • {ds_name:<30}: {status}")

# 2. Kiểm tra tính toàn vẹn tệp trọng số cho kịch bản hiện tại
all_weights_found = True
print(f"\n[CELL 2] Bảng xác thực trọng số cho {ACTIVE_CASE}:")
for subsystem, path in ACTIVE_MODEL_PATHS.items():
    exists = path.exists() if path else False
    mode = CURRENT_CONFIG[subsystem]
    size_str = f"({path.stat().st_size / (1024**2):.2f} MB)" if exists else "(CHƯA TÌM THẤY)"
    print(f"  • {subsystem.upper():<6} [{mode:<8}]: {path} {size_str}")
    if not exists:
        all_weights_found = False

if not all_weights_found and not DRY_RUN:
    print("\n[CELL 2 ⚠️] Thiếu tệp trọng số khi DRY_RUN = False! Vui lòng gắn đủ Dataset theo Mục 1.5.")
elif not all_weights_found:
    print("\n[CELL 2 ℹ️] Chế độ DRY_RUN = True: Bỏ qua yêu cầu trọng số thực để kiểm thử cú pháp.")
else:
    print("\n🎉 [CELL 2 SUCCESS] Toàn bộ trọng số của kịch bản đã sẵn sàng trên đĩa!")
```
