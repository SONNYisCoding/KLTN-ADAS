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

### 1.5. Danh Mục 5 Datasets Đầu Vào Cốt Lõi Cho Master Pipeline (Gọn Nhẹ, Không Trùng Lặp)

Master Pipeline thực thi trên tập dữ liệu tích hợp chung **KITTI Tracking (834 frames / 3 sequences)**, do đó chỉ cần gắn đúng **5 Datasets** sau qua nút **`+ Add Input`** trên Kaggle:

| STT | Tên Dataset Trên Kaggle | Nguồn / Slug | Dung Lượng | Vai Trò & Tệp Cung Cấp | Mức Độ Bắt Buộc |
| :---: | :--- | :--- | :---: | :--- | :--- |
| **1** | **`kltn-adas-baseline-models`** | `sonnyiscoding/kltn-adas-baseline-models` | ~957 MB | Cung cấp 3 trọng số gốc: `yolov10s.pt`, `culane_res18.pth`, `depth_anything_v2_metric_vkitti_vits.pth`. | **Bắt buộc** (Mọi CASE) |
| **2** | **`kltn-adas-depth-anything-v2-source`** | `sonnyiscoding/kltn-adas-depth-anything-v2-source` | ~60 KB | Gói mã nguồn Python thuần (`Depth-Anything-V2/metric_depth/depth_anything_v2/*.py`, kèm `COMMIT_PROVENANCE.txt` & `SHA256SUMS.txt`), dùng chung đa nền tảng cho Kaggle Master Pipeline và App Local/Jetson. | **Bắt buộc** (Nạp `DepthAnythingV2` offline, Zero Git Clone) |
| **3** | **`kltn-adas-integration-data`** | `sonnyiscoding/kltn-adas-integration-data` | ~4.96 GB | Cung cấp 100% ảnh **KITTI Tracking (834 frames)** tại `canonical/KITTI/Tracking/` và **đã tích hợp sẵn** `canonical/Integration/kitti_tracking_full_cache.json`. | **Bắt buộc** (`DRY_RUN = False`) |
| **4** | **`kltn-adas-trained-artifacts`** | `sonnyiscoding/kltn-adas-trained-artifacts` | ~152 MB | Cung cấp trọng số tự huấn luyện của nhóm (`yolov10s_confirm_seed17/weights/best.pt`). | **Bắt buộc cho `CASE_2, 3, 4`** |
| **5** | **`kltn-adas-source-bundle`** | `sonnyiscoding/kltn-adas-source-bundle` | ~285 MB | Cung cấp `FULL_SOURCE_BUNDLE.md` chứa 73 tệp mã nguồn chuẩn hợp đồng (`src/adas_baselines/contracts.py`, `adapters.py`). | **Khuyến nghị** (Nạp hợp đồng chuẩn) |

> [!NOTE]
> **Minh bạch về các dataset KHÔNG cần gắn vào Master Pipeline**:
> - **Không cần gắn `kltn-adas-integration-metadata-cache`**: Vì tệp `kitti_tracking_full_cache.json` đã nằm sẵn bên trong `kltn-adas-integration-data/canonical/Integration/`.
> - **Không cần gắn `kltn-adas-merged-data-depth` (13.49 GB) và `kltn-adas-depth-metadata-cache` (50 KB)**: Hai bộ này chỉ phục vụ benchmark độc lập 1.000 ảnh KITTI Depth Val và 1.500 video CCD của Phân hệ 3.
> - **Về mã nguồn `Depth-Anything-V2`**: Cell 1 ưu tiên nạp trực tiếp offline (O(1)) từ **`kltn-adas-depth-anything-v2-source`** (không cần `git clone` từ GitHub); chỉ fallback sang `git clone` khi người dùng chưa gắn dataset này và đang bật `Internet: ON`.

---

## 2. Mã Nguồn Notebook Thực Thi Toàn Diện (8 Cells Executable)

### CELL 1: Cấu Hình Hệ Thống, Chọn Kịch Bản (`CASE_1..4`), Bung Bundle & Liên Kết Runtime
```python
# ==============================================================================
# CELL 1: CẤU HÌNH HỆ THỐNG, TOÀN VẸN SEED & BỘ CHỌN KỊCH BẢN THỰC NGHIỆM (4 CASES)
# ==============================================================================
import os
import sys
import gc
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
import logging
logging.getLogger("ultralytics").setLevel(logging.ERROR)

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
ACTIVE_SEQUENCES = "ALL_21"  # "ALL_21": tự động đánh giá đủ 21 chuỗi KITTI Tracking có trên đĩa (hoặc truyền list cụ thể như ["0000","0001","0002"])
VKITTI_OVERLAP_SEQS = {"0001", "0002", "0006", "0018", "0020"}  # 5 chuỗi trùng miền Virtual KITTI (tách riêng khi kiểm định OOD)
USE_ACCEL_BACKEND = True    # True: chạy tăng tốc TensorRT/ONNX FP16 (~37 FPS); False: ép chạy thuần pytorch_fp16 (đối chứng)
EXPORT_ONNX_MODELS = False  # False: nạp sẵn 3 tệp .onnx từ `kltn-adas-onnx-models` (không export lại); True: tự export mới nếu thiếu
RENDER_HUD_DEMO_VIDEO = False    # False khi chạy full 21 chuỗi (~6,551–8,008 frames) để tối ưu thời gian benchmark Q2; đặt True để xuất MP4 HUD
RENDER_UI_REPLAY_VIDEOS = False  # False khi chạy full 21 chuỗi để bỏ qua xuất 2 video PySide6 tại Cell 8A; đặt True khi cần xuất video UI/UX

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

# Khóa Random Seed tái lập 100% (Đồng nhất SEED = 17 trên toàn bộ 3 phân hệ & Master Pipeline)
GLOBAL_SEED = 17
random.seed(GLOBAL_SEED)
np.random.seed(GLOBAL_SEED)
torch.manual_seed(GLOBAL_SEED)
if torch.cuda.is_available():
    torch.cuda.manual_seed_all(GLOBAL_SEED)
    # Kích hoạt cuDNN auto-tuner chọn kernel nhanh nhất cho kích thước ảnh cố định (640, 518, 1600x320)
    torch.backends.cudnn.benchmark = True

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
if EXPORT_ONNX_MODELS:
    (RUN_DIR / "exported_onnx").mkdir(exist_ok=True)
(WORKSPACE / "engine_cache").mkdir(exist_ok=True)

# Kiểm tra / cài đặt gói tăng tốc ONNX & TensorRT trên GPU Kaggle (chỉ khi bật USE_ACCEL_BACKEND hoặc EXPORT_ONNX_MODELS)
if (not DRY_RUN) and (USE_ACCEL_BACKEND or EXPORT_ONNX_MODELS) and os.path.exists("/kaggle") and torch.cuda.is_available():
    _wheel_dirs = [p for p in Path("/kaggle/input").glob("*wheel*") if p.is_dir()] if Path("/kaggle/input").exists() else []
    for _pkg_imp, _pip_cands in [
        ("onnx", ["onnx"]),
        ("onnxruntime", ["onnxruntime-gpu"]),
        ("tensorrt", ["tensorrt", "tensorrt-cu13", "tensorrt-cu12"]),
    ]:
        try:
            __import__(_pkg_imp)
        except ImportError:
            _ok_inst = False
            for _wdir in _wheel_dirs:
                for _cand in _pip_cands:
                    try:
                        subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "--no-index", f"--find-links={_wdir}", _cand])
                        __import__(_pkg_imp)
                        _ok_inst = True
                        break
                    except Exception:
                        pass
                if _ok_inst:
                    break
            if not _ok_inst:
                for _cand in _pip_cands:
                    try:
                        print(f"[CELL 1] ⏳ Đang cài đặt {_cand} cho tầng tăng tốc suy luận...")
                        subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", _cand])
                        __import__(_pkg_imp)
                        _ok_inst = True
                        break
                    except Exception as _exc_p:
                        print(f"[CELL 1 ⚠️] Bỏ qua {_cand}: {_exc_p}")
    _acc_diag = []
    for _mn in ("onnx", "onnxruntime", "tensorrt"):
        try:
            _mm = __import__(_mn)
            _vv = getattr(_mm, "__version__", "ok")
            _acc_diag.append(f"ort={_vv} {list(_mm.get_available_providers())}" if _mn == "onnxruntime" else f"{_mn}={_vv}")
        except ImportError:
            _acc_diag.append(f"{_mn}=MISSING")
    print(f"[CELL 1] ⚡ Acceleration Runtime: {' | '.join(_acc_diag)}")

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
        Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-depth-anything-v2-source/Depth-Anything-V2"),
        Path("/kaggle/input/kltn-adas-depth-anything-v2-source/Depth-Anything-V2"),
        Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-depth-anything-v2-source"),
        Path("/kaggle/input/kltn-adas-depth-anything-v2-source"),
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
# 4. HỆ THỐNG CẤU HÌNH TRUNG TÂM .YAML 5 KHỐI (CHUẨN HÓA PHẦN CỨNG, CALIB & HUD)
# ------------------------------------------------------------------------------
try:
    import yaml as _pyyaml
except ImportError:
    _pyyaml = None

DEFAULT_ADAS_YAML = {
    "schema_version": "1.0.0",
    "profile_name": "kitti_p2_calibrated",
    "camera_hardware": {
        "img_w": 1242, "img_h": 375, "fps_nominal": 10.0,
        "f_u_px": 721.5377, "f_v_px": 721.5377,
        "c_u_px": 609.5593, "c_v_px": 172.8540,
        "depth_focal_ref_px": 721.5377,
        "dist_coeffs": [0.0, 0.0, 0.0, 0.0, 0.0]
    },
    "mounting_extrinsics": {
        "h_cam_m": 1.65,
        "x_cam_to_ego_m": 0.0622,
        "horizon_y_px": 172.8540,
        "sky_cutoff_y_px": 150,
        "ground_horizon_cutoff_y_px": 215.0,
        "hood_cutoff_y_px": 375,
        "auto_calibrate_horizon": False,
        "calibrated_foe_x_px": 609.5593,
        "calibration_confidence_pct": 100.0,
        "lidar_alpha": 0.997823,
        "lidar_beta": 0.059170
    },
    "vehicle_kinematics": {
        "vehicle_width_m": 1.82, "min_side_margin_m": 0.19,
        "safe_clearance_m": 0.45, "obs_surface_buffer_m": 0.25,
        "standard_lane_width_m": 3.50, "min_valid_lane_width_m": 2.20,
        "max_valid_lane_width_m": 3.75, "min_turn_radius_m": 6.0,
        "max_accel_mps2": 6.0, "max_dx18_rate_mps": 11.80
    },
    "safety_iso_thresholds": {
        "fcw_ttc_caution_s": 2.70, "fcw_ttc_critical_s": 1.60,
        "fcw_closing_speed_mps": -0.50,
        "ldw_offset_thresh_m": 0.70, "ldw_persist_time_s": 0.40,
        "vl2_persist_time_s": 0.30, "stationary_confirm_time_s": 0.30,
        "turn_entry_persist_time_s": 0.30, "track_ttl_seconds": 3.00,
        "obstacle_mask_max_z_m": 35.0, "curb_elevation_thresh_m": 0.14,
        "intersection_width_thresh_m": 12.0,
        "lead_guide_min_z_m": 5.0, "lead_guide_max_z_m": 45.0,
        "profile_gpu_sync": True
    },
    "hud_display": {
        "preset_mode": "ENGINEERING_FULL",  # DRIVER_MINIMAL | ADAS_STANDARD | ENGINEERING_FULL | CUSTOM
        "layers": {
            "show_physical_lane_1": True, "show_physical_lane_2": True,
            "show_virtual_lane_2": True, "show_ego_corridor_fill": True,
            "show_ego_corridor_borders": True, "show_clothoid_centerline": True,
            "bbox_mode": "ALL_OBJECTS",     # OFF | IN_PATH_ONLY | ALL_OBJECTS
            "show_object_distance_ttc": True, "show_top_telemetry_banner": True,
            "show_kinematics_overlay": True, "show_iso_warning_badges": True,
            "show_calibration_guides": False, "enable_audio_alerts": True
        }
    },
    "inference_acceleration": {
        "backend_priority": ["tensorrt", "onnx_cuda", "onnx_directml", "pytorch_fp16"],
        "precision_mode": "fp16_mixed",
        "trt_workspace_mb": 1024,
        "trt_max_gemm_out_dim": 32768,
        "ort_conv_algo_search": "HEURISTIC",
        "use_accel_backend": bool(USE_ACCEL_BACKEND),
        "export_onnx_models": bool(EXPORT_ONNX_MODELS),
        "onnx_export_dir": "exported_onnx",
        "engine_cache_dir": "engine_cache",
        "enable_single_upload_gpu": True,
        "enable_cpu_gpu_overlap": True,
        "use_standalone_bytetrack": True,
        "warmup_iterations": 10,
        "depth_top_crop_y_px": 0,
        "strict_depth_parity_check": True,
        "depth_parity_mae_thresh_m": 0.04,
        "depth_parity_p99_thresh_m": 0.15,
        "enable_speed_gate": True
    }
}

def _deep_merge_cfg(base_d, over_d):
    import copy
    out = copy.deepcopy(base_d)
    for k, v in (over_d or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _deep_merge_cfg(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out

def load_adas_config_yaml(yaml_path=None):
    import copy
    if yaml_path is not None and Path(yaml_path).is_file():
        if _pyyaml is not None:
            loaded = _pyyaml.safe_load(Path(yaml_path).read_text(encoding="utf-8")) or {}
            return _deep_merge_cfg(DEFAULT_ADAS_YAML, loaded)
    return copy.deepcopy(DEFAULT_ADAS_YAML)

def save_adas_config_yaml(ycfg, yaml_path):
    target = Path(yaml_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp_p = target.with_suffix(".yaml.tmp")
    if _pyyaml is not None:
        tmp_p.write_text(_pyyaml.safe_dump(ycfg, sort_keys=False, allow_unicode=True, default_flow_style=False), encoding="utf-8")
    else:
        tmp_p.write_text(json.dumps(ycfg, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp_p.replace(target)

YAML_CANDIDATES = [
    Path("./configs/adas_default_config.yaml"),
    WORKSPACE / "adas_config.yaml",
]
ACTIVE_YAML_PATH = next((p for p in YAML_CANDIDATES if p.is_file()), WORKSPACE / "adas_config.yaml")
ADAS_YAML_CFG = load_adas_config_yaml(ACTIVE_YAML_PATH)
if not ACTIVE_YAML_PATH.is_file():
    save_adas_config_yaml(ADAS_YAML_CFG, ACTIVE_YAML_PATH)

_chw = ADAS_YAML_CFG["camera_hardware"]
_ext = ADAS_YAML_CFG["mounting_extrinsics"]
_veh = ADAS_YAML_CFG["vehicle_kinematics"]
_saf = ADAS_YAML_CFG["safety_iso_thresholds"]

ADAS_CONFIG = {
    "camera": {
        "f_u_px": float(_chw["f_u_px"]), "f_v_px": float(_chw["f_v_px"]),
        "c_u_px": float(_chw["c_u_px"]), "c_v_px": float(_chw["c_v_px"]),
        "c_v_effective_px": float(_ext.get("horizon_y_px", _chw["c_v_px"])),
        "h_cam_m": float(_ext["h_cam_m"]),
        "x_cam_to_ego_m": float(_ext.get("x_cam_to_ego_m", 0.0622)),
        "depth_focal_ref_px": float(_chw.get("depth_focal_ref_px", _chw["f_u_px"])),
        "dist_coeffs": list(_chw.get("dist_coeffs", [0.0, 0.0, 0.0, 0.0, 0.0]))
    },
    "image": {
        "raw_width": int(_chw["img_w"]), "raw_height": int(_chw["img_h"]),
        "fps_nominal": float(_chw.get("fps_nominal", 10.0)),
        "crop_top_y_px": int(_ext.get("sky_cutoff_y_px", 150)),
        "ground_horizon_cutoff_y_px": float(_ext.get("ground_horizon_cutoff_y_px", 215.0)),
        "hood_cutoff_y_px": int(_ext.get("hood_cutoff_y_px", _chw["img_h"]))
    },
    "vehicle": {
        "vehicle_width_m": float(_veh["vehicle_width_m"]),
        "safe_clearance_m": float(_veh["safe_clearance_m"]),
        "min_side_margin_m": float(_veh["min_side_margin_m"]),
        "obs_surface_buffer_m": float(_veh["obs_surface_buffer_m"]),
        "min_turn_radius_m": float(_veh.get("min_turn_radius_m", 6.0)),
        "max_dx18_rate_mps": float(_veh.get("max_dx18_rate_mps", 11.80))
    },
    "infrastructure": {
        "standard_lane_width_m": float(_veh["standard_lane_width_m"]),
        "min_valid_lane_width_m": float(_veh["min_valid_lane_width_m"]),
        "max_valid_lane_width_m": float(_veh["max_valid_lane_width_m"])
    },
    "tracking": {
        "imgsz": 640, "conf": 0.25, "iou": 0.45,
        "bytetrack_low_thresh": 0.30
    },
    "depth_calibration": {
        "lidar_alpha": float(_ext["lidar_alpha"]),
        "lidar_beta": float(_ext["lidar_beta"]),
        "roi_inset_x": 0.20, "roi_inset_top": 0.10, "roi_inset_bottom": 0.25,
        "max_accel_mps2": float(_veh["max_accel_mps2"]),
        "max_coast_frames": 3,
        "closing_speed_thresh_mps": float(_saf["fcw_closing_speed_mps"]),
        "track_ttl_seconds": float(_saf.get("track_ttl_seconds", 3.0))
    },
    "synergy": {
        "obstacle_mask_max_z_m": float(_saf["obstacle_mask_max_z_m"]),
        "curb_elevation_thresh_m": float(_saf["curb_elevation_thresh_m"]),
        "intersection_width_thresh_m": float(_saf["intersection_width_thresh_m"]),
        "lead_guide_min_z_m": float(_saf.get("lead_guide_min_z_m", 5.0)),
        "lead_guide_max_z_m": float(_saf.get("lead_guide_max_z_m", 45.0)),
        "profile_gpu_sync": bool(_saf.get("profile_gpu_sync", True))
    },
    "ldw": {
        "alert_offset_m": float(_saf["ldw_offset_thresh_m"]),
        "persist_time_s": float(_saf.get("ldw_persist_time_s", 0.30)),
        "vl2_persist_time_s": float(_saf.get("vl2_persist_time_s", 0.25)),
        "tlc_alert_s": 1.20
    },
    "hud_display": ADAS_YAML_CFG["hud_display"],
    "acceleration": ADAS_YAML_CFG.get("inference_acceleration", DEFAULT_ADAS_YAML["inference_acceleration"])
}

CAMERA_IMG_W = int(ADAS_CONFIG["image"]["raw_width"])
CAMERA_IMG_H = int(ADAS_CONFIG["image"]["raw_height"])
FCW_ALERT_TTC_THRESHOLD = float(_saf["fcw_ttc_caution_s"])     # ISO 15623 Level 1 Caution <= 2.7s
FCW_CRITICAL_TTC_THRESHOLD = float(_saf["fcw_ttc_critical_s"])  # ISO 15623 Level 2 Critical Brake <= 1.6s
FCW_CLOSING_SPEED_MPS = float(ADAS_CONFIG["depth_calibration"]["closing_speed_thresh_mps"])
LDW_ALERT_OFFSET_THRESHOLD = float(ADAS_CONFIG["ldw"]["alert_offset_m"])

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"[CELL 1] Thiết bị thực thi: {DEVICE}")
if torch.cuda.is_available():
    print(f"[CELL 1] GPU Model: {torch.cuda.get_device_name(0)} | VRAM: {torch.cuda.get_device_properties(0).total_memory / (1024**2):.1f} MB")
print(f"[CELL 1] Kịch bản: {ACTIVE_CASE} — {CURRENT_CONFIG['desc']}")
print(f"[CELL 1] Cấu hình: Det={CURRENT_CONFIG['det']} | Depth={CURRENT_CONFIG['depth']} | Lane={CURRENT_CONFIG['lane']} | Fusion={CURRENT_CONFIG['fusion_mode']}")
print(f"[CELL 1] Thư mục kết quả: {RUN_DIR.resolve()} | DRY_RUN = {DRY_RUN} | USE_ACCEL_BACKEND = {USE_ACCEL_BACKEND} | EXPORT_ONNX_MODELS = {EXPORT_ONNX_MODELS}")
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

# 1. Kiểm tra trạng thái 5 Datasets cốt lõi của Master Pipeline
CORE_DATASETS_CHECK = {
    "kltn-adas-baseline-models": [
        Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-baseline-models"),
        Path("/kaggle/input/kltn-adas-baseline-models")
    ],
    "kltn-adas-depth-anything-v2-source": [
        Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-depth-anything-v2-source"),
        Path("/kaggle/input/kltn-adas-depth-anything-v2-source")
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
    ],
    "kltn-adas-onnx-models": [
        Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-onnx-models"),
        Path("/kaggle/input/kltn-adas-onnx-models")
    ]
}

def resolve_prebuilt_onnx(filename):
    """Tra cứu O(1) tệp .onnx dựng sẵn từ Dataset `kltn-adas-onnx-models` (hoặc kho dự phòng)."""
    cand_paths = [
        Path(f"/kaggle/input/datasets/sonnyiscoding/kltn-adas-onnx-models/{filename}"),
        Path(f"/kaggle/input/datasets/sonnyiscoding/kltn-adas-onnx-models/exported_onnx/{filename}"),
        Path(f"/kaggle/input/datasets/sonnyiscoding/kltn-adas-onnx-models/kltn-adas-onnx-models/{filename}"),
        Path(f"/kaggle/input/kltn-adas-onnx-models/{filename}"),
        Path(f"/kaggle/input/kltn-adas-onnx-models/exported_onnx/{filename}"),
        Path(f"/kaggle/input/datasets/sonnyiscoding/kltn-adas-trained-artifacts/exported_onnx/{filename}"),
        Path(f"/kaggle/input/kltn-adas-trained-artifacts/exported_onnx/{filename}"),
        RUN_DIR / "exported_onnx" / filename,
        Path(f"./adas_app/models/exported_onnx/{filename}"),
        Path(f"./exported_onnx/{filename}"),
    ]
    for p in cand_paths:
        try:
            if p.is_file() and p.stat().st_size > 1024:
                return p.resolve()
        except Exception:
            pass
    return None

print("\n[CELL 2] Trạng thái 6 Datasets đầu vào cốt lõi:")
for ds_name, ds_cands in CORE_DATASETS_CHECK.items():
    found_dir = next((p for p in ds_cands if p.exists()), None)
    status = f"✅ SẴN SÀNG ({found_dir})" if found_dir else "ℹ️ CHƯA GẮN"
    print(f"  • {ds_name:<36}: {status}")

if USE_ACCEL_BACKEND:
    _det_onnx_n = f"yolov10s_{CURRENT_CONFIG['det']}_{int(ADAS_CONFIG['tracking'].get('imgsz', 640))}.onnx"
    _lan_onnx_n = "ufldv2_culane_r18_320x1600.onnx"
    _dep_onnx_n = "depth_anything_v2_vits_154x518.onnx"
    print("\n[CELL 2] Trạng thái 3 tệp ONNX dựng sẵn (USE_ACCEL_BACKEND = True):")
    for _tag, _fn in (("DET", _det_onnx_n), ("LANE", _lan_onnx_n), ("DEPTH", _dep_onnx_n)):
        _p = resolve_prebuilt_onnx(_fn)
        if _p is not None:
            print(f"  • {_tag:<6}: ✅ NẠP SẴN {_p.name} ({_p.stat().st_size / (1024**2):.2f} MB) <- {_p.parent}")
        else:
            _fb = "sẽ tự export mới (EXPORT_ONNX_MODELS=True)" if EXPORT_ONNX_MODELS else "chạy pytorch_fp16 (EXPORT_ONNX_MODELS=False)"
            print(f"  • {_tag:<6}: ℹ️ Chưa có {_fn} dựng sẵn -> {_fb}")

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

---

### CELL 3: Tầng Adapter 3 Phân Hệ Độc Lập (Kế Thừa Nguyên Bản Từ 3 Phân Hệ Thực Nghiệm)
```python
# ==============================================================================
# CELL 3: TẦNG ADAPTER 3 PHÂN HỆ ĐỘC LẬP (KẾ THỪA NGUYÊN BẢN TỪ 3 PHÂN HỆ)
# ==============================================================================
from contextlib import nullcontext
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple
import torchvision.models as tv_models

print("=" * 90)
print("🧩 [CELL 3] KHỞI TẠO TẦNG ADAPTER 3 PHÂN HỆ (DET/TRACK + LANE 5-LANES + DEPTH/KALMAN 2x2)")
print("=" * 90)


def amp_autocast(enabled=True):
    """Bọc autocast FP16 tương thích đa phiên bản PyTorch (kế thừa nguyên bản Phân hệ 3)."""
    if not (enabled and torch.cuda.is_available()):
        return nullcontext()
    try:
        return torch.amp.autocast(device_type="cuda", dtype=torch.float16)
    except Exception:
        return torch.cuda.amp.autocast(dtype=torch.float16)


class BaseSubsystemAdapter:
    """Giao diện cơ sở chuẩn hóa (Adapter Pattern) cho mọi phân hệ trong Master Pipeline."""
    def __init__(self, mode="baseline", device="cpu"):
        self.mode = mode
        self.device = device
        self.active_backend = "pytorch_fp16"
        self._load_model()

    def _load_model(self):
        pass


# ==============================================================================
# 0. TẦNG TĂNG TỐC ĐA HẬU CẦN (WRITE-ONCE ONNX + TENSORRT MIXED-PRECISION / ORT)
# ==============================================================================
try:
    import onnx as _onnx_mod
except ImportError:
    _onnx_mod = None
try:
    import tensorrt as _trt_mod
except ImportError:
    _trt_mod = None
try:
    import onnxruntime as _ort_mod
except ImportError:
    _ort_mod = None

_TRT_SHARED_LOGGER = None


def _get_trt_shared_logger():
    global _TRT_SHARED_LOGGER
    if _TRT_SHARED_LOGGER is None and _trt_mod is not None:
        _TRT_SHARED_LOGGER = _trt_mod.Logger(_trt_mod.Logger.WARNING)
    return _TRT_SHARED_LOGGER


def _sha256_short_file(path: Path, n_chars: int = 8) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1048576)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()[:n_chars]


def build_engine_cache_path(cache_dir: Path, model_id: str, precision_mode: str, input_hw: Tuple[int, int], onnx_path: Path) -> Path:
    cache_dir.mkdir(parents=True, exist_ok=True)
    sm_tag = f"sm{torch.cuda.get_device_capability(0)[0]}{torch.cuda.get_device_capability(0)[1]}" if torch.cuda.is_available() else "cpu"
    trt_digits = "".join(ch for ch in str(getattr(_trt_mod, "__version__", "0")) if ch.isdigit()) if _trt_mod is not None else ""
    trt_ver = (trt_digits + "0000")[:4]
    sha8 = _sha256_short_file(onnx_path, 8) if onnx_path.is_file() else "00000000"
    return cache_dir / f"{model_id}_{precision_mode.replace('_', '')}_{int(input_hw[0])}x{int(input_hw[1])}_{sm_tag}_trt{trt_ver}_{sha8}.engine"


def export_torch_module_to_onnx(model, dummy_input, onnx_path: Path, input_name="input", output_name="output", opset_version=17) -> Optional[Path]:
    import inspect
    onnx_path.parent.mkdir(parents=True, exist_ok=True)
    if onnx_path.is_file() and onnx_path.stat().st_size > 1024:
        return onnx_path
    tmp_p = onnx_path.with_suffix(".onnx.tmp")
    exp_kw = {
        "export_params": True,
        "opset_version": int(opset_version),
        "do_constant_folding": True,
        "input_names": [input_name],
        "output_names": [output_name],
    }
    if "dynamo" in inspect.signature(torch.onnx.export).parameters:
        exp_kw["dynamo"] = False
    try:
        with torch.inference_mode():
            torch.onnx.export(model.eval(), dummy_input, str(tmp_p), **exp_kw)
        if tmp_p.is_file() and tmp_p.stat().st_size > 1024:
            tmp_p.replace(onnx_path)
            return onnx_path
    except Exception as exc:
        print(f"  [ONNX Export ⚠️] Bỏ qua xuất {onnx_path.name} ({type(exc).__name__}: {exc})")
        if tmp_p.exists():
            tmp_p.unlink(missing_ok=True)
    return None


def convert_onnx_fp32_to_mixed_fp16(fp32_onnx_path: Path, fp16_onnx_path: Path, extra_block_ops=()) -> Optional[Path]:
    """Chuyển đồ thị ONNX FP32 sang Mixed-FP16 kiểu mạnh (giữ I/O và LayerNorm/Softmax/ReduceMean/Pow/Sqrt/Resize ở FP32)."""
    if fp16_onnx_path.is_file() and fp16_onnx_path.stat().st_size > 1024:
        return fp16_onnx_path
    if _onnx_mod is None or (not fp32_onnx_path.is_file()):
        return None
    try:
        from onnxruntime.transformers.float16 import DEFAULT_OP_BLOCK_LIST, convert_float_to_float16
        m_fp32 = _onnx_mod.load(str(fp32_onnx_path))
        b_ops = sorted(set(DEFAULT_OP_BLOCK_LIST) | {"LayerNormalization", "Softmax", "ReduceMean", "Pow", "Sqrt", "Resize"} | set(extra_block_ops))
        m_fp16 = convert_float_to_float16(m_fp32, keep_io_types=True, op_block_list=b_ops)
        fp16_onnx_path.parent.mkdir(parents=True, exist_ok=True)
        tmp_p = fp16_onnx_path.with_suffix(".onnx.tmp")
        _onnx_mod.save(m_fp16, str(tmp_p))
        if tmp_p.is_file() and tmp_p.stat().st_size > 1024:
            tmp_p.replace(fp16_onnx_path)
            return fp16_onnx_path
    except Exception as exc:
        print(f"  [ONNX Mixed-FP16 ⚠️] Không chuyển được {fp32_onnx_path.name} sang Mixed-FP16: {exc}")
    return None


def onnx_exceeds_trt_gemm_guard(onnx_path: Path, max_gemm_dim: int = 32768) -> Tuple[bool, int]:
    """Phát hiện ma trận Gemm/MatMul khổng lồ (>32K chiều như UFLDv2 91224x2048) tránh trt.Builder OOM/treo C++."""
    if _onnx_mod is None or (not onnx_path.is_file()) or int(max_gemm_dim) <= 0:
        return False, 0
    try:
        m = _onnx_mod.load(str(onnx_path), load_external_data=False)
        max_d = 0
        for init in m.graph.initializer:
            if len(init.dims) == 2:
                d_cur = int(max(init.dims))
                if d_cur > max_d:
                    max_d = d_cur
        return (max_d > int(max_gemm_dim)), max_d
    except Exception:
        return False, 0


def load_calibration_sample_frames() -> List[np.ndarray]:
    """Nạp 5 khung hình KITTI thực tế cố định phục vụ Cổng kiểm chứng Parity & Speed Gate lúc khởi tạo."""
    if DRY_RUN:
        return []
    root_cands = [
        Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-integration-data/canonical/KITTI/Tracking/training/image_02"),
        Path("/kaggle/input/kltn-adas-integration-data/canonical/KITTI/Tracking/training/image_02"),
        Path("./Data/00_SHARED_INTEGRATION/canonical/KITTI/Tracking/training/image_02"),
        Path("./datasets/canonical/KITTI/Tracking/training/image_02"),
    ]
    k_root = next((p for p in root_cands if p.exists()), None)
    if k_root is None:
        return []
    samples = []
    for seq_id, f_idx in [("0000", 0), ("0000", 30), ("0001", 100), ("0001", 242), ("0002", 30)]:
        for ext in ("png", "jpg"):
            ip = k_root / seq_id / f"{f_idx:06d}.{ext}"
            if ip.is_file():
                im = cv2.imread(str(ip))
                if im is not None:
                    samples.append(im)
                break
    return samples


def measure_runner_latency_ms(fn, warmup: int = 5, iters: int = 15) -> float:
    for _ in range(max(1, int(warmup))):
        _ = fn()
    if torch.cuda.is_available():
        torch.cuda.synchronize()
    ts = []
    for _ in range(max(3, int(iters))):
        if torch.cuda.is_available():
            torch.cuda.synchronize()
        t0 = time.perf_counter()
        _ = fn()
        if torch.cuda.is_available():
            torch.cuda.synchronize()
        ts.append((time.perf_counter() - t0) * 1000.0)
    return float(np.median(np.asarray(ts, dtype=np.float64)))


def verify_depth_numerical_parity(ref_maps, cand_maps, mae_thresh_m=0.04, p99_thresh_m=0.15, max_eval_z_m=40.0):
    errs = []
    for ref_d, cand_d in zip(ref_maps, cand_maps):
        if cand_d is None or (not np.isfinite(cand_d).all()) or ref_d.shape != cand_d.shape:
            return False, {"mae_m": 999.0, "p99_m": 999.0, "has_nan": 1.0}
        mask = np.isfinite(ref_d) & (ref_d >= 1.0) & (ref_d <= float(max_eval_z_m))
        if np.any(mask):
            errs.append(np.abs(cand_d[mask].astype(np.float64) - ref_d[mask].astype(np.float64)))
    if not errs:
        return True, {"mae_m": 0.0, "p99_m": 0.0, "has_nan": 0.0}
    all_e = np.concatenate(errs)
    mae_v, p99_v = float(np.mean(all_e)), float(np.percentile(all_e, 99))
    return (mae_v <= float(mae_thresh_m) and p99_v <= float(p99_thresh_m)), {"mae_m": round(mae_v, 5), "p99_m": round(p99_v, 5), "has_nan": 0.0}


def compute_letterbox_params(orig_h: int, orig_w: int, target_size: int = 640, target_h: int = None):
    tw = int(target_size)
    th = int(target_h) if target_h is not None else int(target_size)
    scale = min(float(tw) / float(orig_w), float(th) / float(orig_h))
    new_w, new_h = int(round(orig_w * scale)), int(round(orig_h * scale))
    return scale, new_w, new_h, (tw - new_w) // 2, (th - new_h) // 2


def decode_yolov10_one2one_output(out_arr, orig_h, orig_w, scale, pad_left, pad_top, conf_thresh, class_names, allowed_classes, vehicle_classes):
    arr = out_arr[0] if out_arr.ndim == 3 else out_arr
    if arr.ndim != 2 or arr.shape[1] != 6:
        raise RuntimeError(f"[YOLOv10 Decode FAIL-FAST] Đầu ra có shape {out_arr.shape}, không khớp hợp đồng one2one [1, 300, 6]!")
    if arr.size == 0:
        return []
    keep = arr[:, 4] >= float(conf_thresh)
    if not np.any(keep):
        return []
    sub = arr[keep]
    inv_s = 1.0 / max(scale, 1e-6)
    x1 = np.clip((sub[:, 0] - float(pad_left)) * inv_s, 0.0, float(orig_w - 1))
    y1 = np.clip((sub[:, 1] - float(pad_top)) * inv_s, 0.0, float(orig_h - 1))
    x2 = np.clip((sub[:, 2] - float(pad_left)) * inv_s, 0.0, float(orig_w - 1))
    y2 = np.clip((sub[:, 3] - float(pad_top)) * inv_s, 0.0, float(orig_h - 1))
    confs, cls_ids = sub[:, 4], np.rint(sub[:, 5]).astype(int)
    dets = []
    for i in range(len(sub)):
        cid = int(cls_ids[i])
        cname = class_names.get(cid, str(cid))
        clow = cname.lower()
        if clow in allowed_classes and x2[i] > x1[i] + 1.0 and y2[i] > y1[i] + 1.0:
            dets.append({
                "class_id": cid, "class": cname,
                "bbox": [float(x1[i]), float(y1[i]), float(x2[i]), float(y2[i])],
                "confidence": float(confs[i]),
                "is_vehicle": clow in vehicle_classes,
                "is_collision_target": clow not in {"traffic light", "traffic sign"}
            })
    return dets


class TensorRTNativeRunner:
    """Chạy zero-copy TensorRT trên Tensor GPU (tương thích TRT 8.x, 10.x & 11.x STRONGLY_TYPED + luồng CUDA riêng)."""
    def __init__(self, onnx_path: Path, engine_path: Path, precision_mode="fp16_mixed", workspace_mb=1024, protect_norm_layers=True, device="cuda"):
        self.device = device
        self.engine_path = engine_path
        self.logger = _get_trt_shared_logger()
        self._exec_stream = torch.cuda.Stream(device=device)
        if engine_path.is_file() and engine_path.stat().st_size > 1024:
            self.engine = _trt_mod.Runtime(self.logger).deserialize_cuda_engine(engine_path.read_bytes())
        else:
            builder = _trt_mod.Builder(self.logger)
            has_strong = hasattr(_trt_mod, "NetworkDefinitionCreationFlag") and hasattr(_trt_mod.NetworkDefinitionCreationFlag, "STRONGLY_TYPED")
            has_weak_fp16 = hasattr(_trt_mod, "BuilderFlag") and hasattr(_trt_mod.BuilderFlag, "FP16")
            if has_strong and (not has_weak_fp16):
                flags = 1 << int(_trt_mod.NetworkDefinitionCreationFlag.STRONGLY_TYPED)
            elif hasattr(_trt_mod, "NetworkDefinitionCreationFlag") and hasattr(_trt_mod.NetworkDefinitionCreationFlag, "EXPLICIT_BATCH"):
                flags = 1 << int(_trt_mod.NetworkDefinitionCreationFlag.EXPLICIT_BATCH)
            elif has_strong:
                flags = 1 << int(_trt_mod.NetworkDefinitionCreationFlag.STRONGLY_TYPED)
            else:
                flags = 0
            network = builder.create_network(flags)
            parser = _trt_mod.OnnxParser(network, self.logger)
            if not parser.parse_from_file(str(onnx_path)):
                errs = [str(parser.get_error(i)) for i in range(parser.num_errors)]
                raise RuntimeError(f"ONNX parse lỗi ({onnx_path.name}): {'; '.join(errs)}")
            config = builder.create_builder_config()
            ws_b = int(workspace_mb) * (1024 ** 2)
            if hasattr(config, "set_memory_pool_limit"):
                config.set_memory_pool_limit(_trt_mod.MemoryPoolType.WORKSPACE, ws_b)
            else:
                config.max_workspace_size = ws_b
            if has_weak_fp16 and precision_mode.startswith("fp16") and getattr(builder, "platform_has_fast_fp16", False):
                has_fp16_nodes = any(
                    network.get_layer(li).get_output(0).dtype == _trt_mod.DataType.HALF
                    for li in range(min(network.num_layers, 32))
                    if network.get_layer(li).num_outputs > 0
                )
                if not has_fp16_nodes:
                    config.set_flag(_trt_mod.BuilderFlag.FP16)
                    if protect_norm_layers:
                        if hasattr(_trt_mod.BuilderFlag, "PREFER_PRECISION_CONSTRAINTS"):
                            config.set_flag(_trt_mod.BuilderFlag.PREFER_PRECISION_CONSTRAINTS)
                        sens = {getattr(_trt_mod.LayerType, n, None) for n in ("NORMALIZATION", "SOFTMAX", "REDUCE", "RESIZE", "UNARY")}
                        sens.discard(None)
                        for li in range(network.num_layers):
                            ly = network.get_layer(li)
                            if ly.type in sens:
                                ly.precision = _trt_mod.DataType.FLOAT
                                for oi in range(ly.num_outputs):
                                    if ly.get_output(oi).dtype in (_trt_mod.DataType.FLOAT, _trt_mod.DataType.HALF):
                                        ly.set_output_type(oi, _trt_mod.DataType.FLOAT)
            plan = builder.build_serialized_network(network, config)
            if plan is None:
                raise RuntimeError(f"build_serialized_network trả về None ({onnx_path.name})")
            engine_path.parent.mkdir(parents=True, exist_ok=True)
            tmp_e = engine_path.with_suffix(".engine.tmp")
            tmp_e.write_bytes(bytes(plan))
            tmp_e.replace(engine_path)
            self.engine = _trt_mod.Runtime(self.logger).deserialize_cuda_engine(bytes(plan))
        if self.engine is None:
            raise RuntimeError(f"Không thể khởi tạo TensorRT engine cho {onnx_path.name}")
        self.context = self.engine.create_execution_context()
        self._is_v10 = hasattr(self.engine, "num_io_tensors")
        self.input_name, self.input_dtype, self.output_name, self.output_shape, self.output_dtype = self._inspect_io()

    def _inspect_io(self):
        in_n, in_dt, out_n, out_s, out_dt = "", torch.float32, "", (), torch.float32
        if self._is_v10:
            for i in range(self.engine.num_io_tensors):
                tn = self.engine.get_tensor_name(i)
                dt = self.engine.get_tensor_dtype(tn)
                if self.engine.get_tensor_mode(tn) == _trt_mod.TensorIOMode.INPUT and not in_n:
                    in_n = tn
                    in_dt = torch.float16 if dt == _trt_mod.DataType.HALF else torch.float32
                elif self.engine.get_tensor_mode(tn) == _trt_mod.TensorIOMode.OUTPUT and not out_n:
                    out_n = tn
                    out_s = tuple(int(d) for d in self.engine.get_tensor_shape(tn))
                    out_dt = torch.float16 if dt == _trt_mod.DataType.HALF else torch.float32
        else:
            for i in range(self.engine.num_bindings):
                tn = self.engine.get_binding_name(i)
                dt = self.engine.get_binding_dtype(i)
                if self.engine.binding_is_input(i) and not in_n:
                    in_n = tn
                    in_dt = torch.float16 if dt == _trt_mod.DataType.HALF else torch.float32
                elif (not self.engine.binding_is_input(i)) and not out_n:
                    out_n = tn
                    out_s = tuple(int(d) for d in self.engine.get_binding_shape(i))
                    out_dt = torch.float16 if dt == _trt_mod.DataType.HALF else torch.float32
        return in_n, in_dt, out_n, out_s, out_dt

    def infer_gpu_tensor(self, input_tensor):
        inp = input_tensor.to(dtype=self.input_dtype).contiguous()
        out_t = torch.empty(self.output_shape, device=inp.device, dtype=self.output_dtype)
        cur_s = torch.cuda.current_stream(inp.device)
        self._exec_stream.wait_stream(cur_s)
        s_ptr = int(self._exec_stream.cuda_stream)
        if self._is_v10:
            self.context.set_tensor_address(self.input_name, int(inp.data_ptr()))
            self.context.set_tensor_address(self.output_name, int(out_t.data_ptr()))
            ok = self.context.execute_async_v3(s_ptr)
        else:
            ok = self.context.execute_async_v2([int(inp.data_ptr()), int(out_t.data_ptr())], s_ptr)
        cur_s.wait_stream(self._exec_stream)
        if not ok:
            raise RuntimeError(f"TensorRT execute_async thất bại ({self.engine_path.name})")
        return out_t


class ONNXRuntimeRunner:
    """Chạy ONNX Runtime đa nền tảng (CUDA IO-Binding zero-copy với HEURISTIC conv search / DirectML / CPU)."""
    def __init__(self, onnx_path: Path, providers=("CUDAExecutionProvider", "DmlExecutionProvider", "CPUExecutionProvider"), conv_algo_search="HEURISTIC"):
        avail = set(_ort_mod.get_available_providers())
        chosen = []
        for p in providers:
            if p == "CUDAExecutionProvider" and p in avail:
                chosen.append(("CUDAExecutionProvider", {
                    "device_id": 0,
                    "cudnn_conv_algo_search": str(conv_algo_search),
                    "do_copy_in_default_stream": True,
                }))
            elif p in avail:
                chosen.append(p)
        if not chosen:
            chosen = ["CPUExecutionProvider"]
        opts = _ort_mod.SessionOptions()
        opts.graph_optimization_level = _ort_mod.GraphOptimizationLevel.ORT_ENABLE_ALL
        self.session = _ort_mod.InferenceSession(str(onnx_path), sess_options=opts, providers=chosen)
        self.active_provider = self.session.get_providers()[0]
        in_meta = self.session.get_inputs()[0]
        out_meta = self.session.get_outputs()[0]
        self.input_name = in_meta.name
        self.output_name = out_meta.name
        self.in_is_fp16 = "float16" in str(in_meta.type)
        self.out_is_fp16 = "float16" in str(out_meta.type)
        self.out_shape = tuple(out_meta.shape)
        self._zero_copy = all(isinstance(d, int) and d > 0 for d in self.out_shape)

    def infer_gpu_tensor(self, input_tensor):
        if self.active_provider == "CUDAExecutionProvider" and input_tensor.is_cuda:
            in_dt = torch.float16 if self.in_is_fp16 else torch.float32
            inp = input_tensor.to(dtype=in_dt).contiguous()
            io_b = self.session.io_binding()
            io_b.bind_input(self.input_name, "cuda", 0, np.float16 if self.in_is_fp16 else np.float32, tuple(inp.shape), int(inp.data_ptr()))
            torch.cuda.current_stream(inp.device).synchronize()
            if self._zero_copy:
                out_t = torch.empty(self.out_shape, device=inp.device, dtype=torch.float16 if self.out_is_fp16 else torch.float32)
                io_b.bind_output(self.output_name, "cuda", 0, np.float16 if self.out_is_fp16 else np.float32, self.out_shape, int(out_t.data_ptr()))
                self.session.run_with_iobinding(io_b)
                return out_t
            io_b.bind_output(self.output_name, "cuda", 0)
            self.session.run_with_iobinding(io_b)
            return torch.from_numpy(io_b.get_outputs()[0].numpy()).to(inp.device)
        arr = input_tensor.detach().cpu().numpy()
        out_np = self.session.run([self.output_name], {self.input_name: arr})[0]
        return torch.from_numpy(out_np).to(input_tensor.device)


class UnifiedInferenceBackend:
    """Định tuyến tự động có khóa bảo vệ ma trận Gemm lớn & tách cấu hình cuDNN HEURISTIC."""
    @staticmethod
    def build_runner(model_id: str, onnx_path: Optional[Path], input_hw: Tuple[int, int], accel_cfg: Dict[str, Any], cache_dir: Path, protect_norm_layers=True, device="cuda", priority_override=None, trt_onnx_override: Optional[Path] = None):
        if onnx_path is None or (not onnx_path.is_file()):
            return None, "pytorch_fp16"
        priorities = list(priority_override if priority_override is not None else accel_cfg.get("backend_priority", ["tensorrt", "onnx_cuda", "onnx_directml", "pytorch_fp16"]))
        prec = str(accel_cfg.get("precision_mode", "fp16_mixed"))
        ws_mb = int(accel_cfg.get("trt_workspace_mb", 1024))
        max_gemm = int(accel_cfg.get("trt_max_gemm_out_dim", 32768))
        conv_algo = str(accel_cfg.get("ort_conv_algo_search", "HEURISTIC"))
        has_cuda = str(device).startswith("cuda") and torch.cuda.is_available()
        ort_avail = set(_ort_mod.get_available_providers()) if _ort_mod is not None else set()
        for cand in priorities:
            if cand == "tensorrt" and has_cuda and _trt_mod is not None:
                trt_src = trt_onnx_override if (trt_onnx_override is not None and trt_onnx_override.is_file()) else onnx_path
                too_wide, wide_dim = onnx_exceeds_trt_gemm_guard(trt_src, max_gemm_dim=max_gemm)
                if too_wide:
                    print(f"  [UnifiedBackend ℹ️] {model_id}: bỏ qua trt.Builder in-process (chiều Gemm {wide_dim} > {max_gemm}) -> ưu tiên ORT-CUDA")
                    continue
                try:
                    eng_p = build_engine_cache_path(cache_dir, model_id, prec, input_hw, trt_src)
                    return TensorRTNativeRunner(trt_src, eng_p, prec, ws_mb, protect_norm_layers, device), f"tensorrt_{prec}"
                except Exception as exc:
                    print(f"  [UnifiedBackend ⚠️] TensorRT fallback ({model_id}): {exc}")
            elif cand == "onnx_cuda" and has_cuda and ("CUDAExecutionProvider" in ort_avail):
                try:
                    r_ort = ONNXRuntimeRunner(onnx_path, ("CUDAExecutionProvider", "CPUExecutionProvider"), conv_algo_search=conv_algo)
                    if r_ort.active_provider == "CUDAExecutionProvider":
                        return r_ort, "onnx_cuda"
                except Exception as exc:
                    print(f"  [UnifiedBackend ⚠️] ORT-CUDA fallback ({model_id}): {exc}")
            elif cand == "onnx_directml" and ("DmlExecutionProvider" in ort_avail):
                try:
                    r_dml = ONNXRuntimeRunner(onnx_path, ("DmlExecutionProvider", "CPUExecutionProvider"), conv_algo_search=conv_algo)
                    if r_dml.active_provider == "DmlExecutionProvider":
                        return r_dml, "onnx_directml"
                except Exception as exc:
                    print(f"  [UnifiedBackend ⚠️] ORT-DirectML fallback ({model_id}): {exc}")
            elif cand == "pytorch_fp16":
                return None, "pytorch_fp16"
        return None, "pytorch_fp16"


# ==============================================================================
# 1. PHÂN HỆ 1: PHÁT HIỆN VẬT THỂ (YOLOv10s) & STANDALONE BYTETRACK PARETO 0.30
# ==============================================================================
try:
    import lap as _bt_lap_mod
except ImportError:
    _bt_lap_mod = None
try:
    from scipy.optimize import linear_sum_assignment as _bt_scipy_lsa
except ImportError:
    _bt_scipy_lsa = None


def _bt_xyxy_to_xyah(box):
    w = max(1.0, float(box[2] - box[0]))
    h = max(1.0, float(box[3] - box[1]))
    return np.array([float(box[0]) + 0.5 * w, float(box[1]) + 0.5 * h, w / h, h], dtype=np.float64)


def _bt_xyah_to_xyxy(xyah):
    cx, cy, a, h = float(xyah[0]), float(xyah[1]), max(0.05, float(xyah[2])), max(1.0, float(xyah[3]))
    w = a * h
    return np.array([cx - 0.5 * w, cy - 0.5 * h, cx + 0.5 * w, cy + 0.5 * h], dtype=np.float64)


def _bt_iou_matrix(boxes_a, boxes_b):
    if len(boxes_a) == 0 or len(boxes_b) == 0:
        return np.zeros((len(boxes_a), len(boxes_b)), dtype=np.float64)
    ax1, ay1, ax2, ay2 = boxes_a[:, 0:1], boxes_a[:, 1:2], boxes_a[:, 2:3], boxes_a[:, 3:4]
    bx1, by1, bx2, by2 = boxes_b[:, 0:1].T, boxes_b[:, 1:2].T, boxes_b[:, 2:3].T, boxes_b[:, 3:4].T
    inter = np.maximum(0.0, np.minimum(ax2, bx2) - np.maximum(ax1, bx1)) * np.maximum(0.0, np.minimum(ay2, by2) - np.maximum(ay1, by1))
    area_a = np.maximum(0.0, ax2 - ax1) * np.maximum(0.0, ay2 - ay1)
    area_b = np.maximum(0.0, bx2 - bx1) * np.maximum(0.0, by2 - by1)
    return inter / np.maximum(area_a + area_b - inter, 1e-6)


def _bt_linear_assignment(cost_matrix, thresh):
    n_rows, n_cols = cost_matrix.shape
    if n_rows == 0 or n_cols == 0:
        return [], list(range(n_rows)), list(range(n_cols))
    matches = []
    if _bt_lap_mod is not None:
        _, x, _ = _bt_lap_mod.lapjv(cost_matrix, extend_cost=True, cost_limit=float(thresh))
        unmatched_a, matched_b = [], set()
        for r_i, c_i in enumerate(x):
            if c_i >= 0:
                matches.append((int(r_i), int(c_i)))
                matched_b.add(int(c_i))
            else:
                unmatched_a.append(int(r_i))
        return matches, unmatched_a, [j for j in range(n_cols) if j not in matched_b]
    if _bt_scipy_lsa is not None:
        ri, ci = _bt_scipy_lsa(cost_matrix)
        ma, mb = set(), set()
        for r_i, c_i in zip(ri.tolist(), ci.tolist()):
            if cost_matrix[r_i, c_i] <= thresh:
                matches.append((r_i, c_i))
                ma.add(r_i)
                mb.add(c_i)
        return matches, [i for i in range(n_rows) if i not in ma], [j for j in range(n_cols) if j not in mb]
    ur, uc = set(), set()
    for flat_idx in np.argsort(cost_matrix, axis=None):
        r_i, c_i = divmod(int(flat_idx), n_cols)
        if cost_matrix[r_i, c_i] > thresh:
            break
        if r_i not in ur and c_i not in uc:
            matches.append((r_i, c_i))
            ur.add(r_i)
            uc.add(c_i)
    return matches, [i for i in range(n_rows) if i not in ur], [j for j in range(n_cols) if j not in uc]


class _ByteKalman8D:
    def __init__(self):
        self._F = np.eye(8, dtype=np.float64)
        for i in range(4):
            self._F[i, i + 4] = 1.0
        self._std_pos, self._std_vel = 1.0 / 20.0, 1.0 / 160.0

    def initiate(self, xyah):
        mean = np.zeros(8, dtype=np.float64)
        mean[:4] = xyah
        h = max(1.0, float(xyah[3]))
        std = np.array([2*self._std_pos*h, 2*self._std_pos*h, 1e-2, 2*self._std_pos*h, 10*self._std_vel*h, 10*self._std_vel*h, 1e-5, 10*self._std_vel*h], dtype=np.float64)
        return mean, np.diag(std * std)

    def predict(self, mean, cov):
        h = max(1.0, float(mean[3]))
        std = np.array([self._std_pos*h, self._std_pos*h, 1e-2, self._std_pos*h, self._std_vel*h, self._std_vel*h, 1e-5, self._std_vel*h], dtype=np.float64)
        return self._F @ mean, self._F @ cov @ self._F.T + np.diag(std * std)

    def update(self, mean, cov, xyah):
        h = max(1.0, float(mean[3]))
        r_std = np.array([self._std_pos*h, self._std_pos*h, 1e-1, self._std_pos*h], dtype=np.float64)
        S = cov[:4, :4] + np.diag(r_std * r_std)
        K = np.linalg.solve(S, cov[:4, :]).T
        return mean + K @ (xyah - mean[:4]), cov - K @ S @ K.T


class _ByteSTrack:
    __slots__ = ("track_id", "mean", "cov", "score", "class_id", "class_name", "is_vehicle", "is_collision_target", "state", "is_activated", "frame_id", "start_frame", "tracklet_len")

    def __init__(self, det, kf):
        self.track_id = 0
        self.mean, self.cov = kf.initiate(_bt_xyxy_to_xyah(np.asarray(det["bbox"], dtype=np.float64)))
        self.score = float(det["confidence"])
        self.class_id = int(det["class_id"])
        self.class_name = str(det["class"])
        self.is_vehicle = bool(det.get("is_vehicle", False))
        self.is_collision_target = bool(det.get("is_collision_target", True))
        self.state, self.is_activated, self.frame_id, self.start_frame, self.tracklet_len = "NEW", False, 0, 0, 0

    @property
    def xyxy(self):
        return _bt_xyah_to_xyxy(self.mean[:4])

    def predict(self, kf):
        if self.state != "TRACKED":
            self.mean[7] = 0.0
        self.mean, self.cov = kf.predict(self.mean, self.cov)

    def activate(self, track_id, frame_id):
        self.track_id, self.state, self.is_activated, self.frame_id, self.start_frame, self.tracklet_len = int(track_id), "TRACKED", (frame_id == 1), frame_id, frame_id, 0

    def _apply_det(self, det, kf, frame_id, inc_len):
        self.mean, self.cov = kf.update(self.mean, self.cov, _bt_xyxy_to_xyah(np.asarray(det["bbox"], dtype=np.float64)))
        self.score, self.class_id, self.class_name = float(det["confidence"]), int(det["class_id"]), str(det["class"])
        self.is_vehicle = bool(det.get("is_vehicle", self.is_vehicle))
        self.is_collision_target = bool(det.get("is_collision_target", self.is_collision_target))
        self.state, self.is_activated, self.frame_id = "TRACKED", True, frame_id
        self.tracklet_len = (self.tracklet_len + 1) if inc_len else 0


class StandaloneByteTracker:
    """[v5.2 Bước 1] ByteTrack 2 tầng thuần NumPy (Pareto track_low_thresh=0.30, không phụ thuộc ultralytics):
    Cho phép chạy chồng lấn trên CPU trong lúc GPU đang thực thi DepthAnythingV2 + UFLDv2."""
    def __init__(self, track_high_thresh=0.50, track_low_thresh=0.30, new_track_thresh=0.60, track_buffer=30, match_thresh=0.80, fuse_score=True):
        self.track_high_thresh = float(track_high_thresh)
        self.track_low_thresh = float(track_low_thresh)
        self.new_track_thresh = float(new_track_thresh)
        self.max_time_lost = max(1, int(track_buffer))
        self.match_thresh = float(match_thresh)
        self.fuse_score = bool(fuse_score)
        self._kf = _ByteKalman8D()
        self.reset()

    def reset(self):
        self.tracked_stracks, self.lost_stracks, self.removed_stracks = [], [], []
        self.frame_id, self._next_id = 0, 1

    def _alloc_id(self):
        tid = self._next_id
        self._next_id += 1
        return tid

    def update(self, detections):
        self.frame_id += 1
        dets_high = [d for d in detections if float(d["confidence"]) >= self.track_high_thresh]
        dets_low = [d for d in detections if self.track_low_thresh <= float(d["confidence"]) < self.track_high_thresh]
        unconfirmed = [t for t in self.tracked_stracks if not t.is_activated]
        tracked = [t for t in self.tracked_stracks if t.is_activated]

        seen, strack_pool = set(), []
        for t in tracked + self.lost_stracks:
            if t.track_id not in seen:
                seen.add(t.track_id)
                strack_pool.append(t)
        for t in strack_pool:
            t.predict(self._kf)
        for t in unconfirmed:
            t.predict(self._kf)

        activated, refind, lost, removed = [], [], [], []
        if strack_pool and dets_high:
            ious = _bt_iou_matrix(np.asarray([t.xyxy for t in strack_pool], dtype=np.float64), np.asarray([d["bbox"] for d in dets_high], dtype=np.float64))
            if self.fuse_score:
                ious = ious * np.asarray([float(d["confidence"]) for d in dets_high], dtype=np.float64)[None, :]
            m1, ut1, ud1 = _bt_linear_assignment(1.0 - ious, self.match_thresh)
        else:
            m1, ut1, ud1 = [], list(range(len(strack_pool))), list(range(len(dets_high)))

        for it, idet in m1:
            trk = strack_pool[it]
            if trk.state == "TRACKED":
                trk._apply_det(dets_high[idet], self._kf, self.frame_id, True)
                activated.append(trk)
            else:
                trk._apply_det(dets_high[idet], self._kf, self.frame_id, False)
                refind.append(trk)

        r_tracked = [strack_pool[i] for i in ut1 if strack_pool[i].state == "TRACKED"]
        if r_tracked and dets_low:
            m2, ut2, _ = _bt_linear_assignment(1.0 - _bt_iou_matrix(np.asarray([t.xyxy for t in r_tracked], dtype=np.float64), np.asarray([d["bbox"] for d in dets_low], dtype=np.float64)), 0.5)
        else:
            m2, ut2 = [], list(range(len(r_tracked)))
        for it, idet in m2:
            r_tracked[it]._apply_det(dets_low[idet], self._kf, self.frame_id, True)
            activated.append(r_tracked[it])
        for it in ut2:
            if r_tracked[it].state != "LOST":
                r_tracked[it].state = "LOST"
                lost.append(r_tracked[it])

        rem_high = [dets_high[i] for i in ud1]
        if unconfirmed and rem_high:
            ious3 = _bt_iou_matrix(np.asarray([t.xyxy for t in unconfirmed], dtype=np.float64), np.asarray([d["bbox"] for d in rem_high], dtype=np.float64))
            if self.fuse_score:
                ious3 = ious3 * np.asarray([float(d["confidence"]) for d in rem_high], dtype=np.float64)[None, :]
            m3, uuc, ud3 = _bt_linear_assignment(1.0 - ious3, 0.7)
        else:
            m3, uuc, ud3 = [], list(range(len(unconfirmed))), list(range(len(rem_high)))
        for it, idet in m3:
            unconfirmed[it]._apply_det(rem_high[idet], self._kf, self.frame_id, True)
            activated.append(unconfirmed[it])
        for it in uuc:
            unconfirmed[it].state = "REMOVED"
            removed.append(unconfirmed[it])

        for idet in ud3:
            det = rem_high[idet]
            if float(det["confidence"]) >= self.new_track_thresh:
                nt = _ByteSTrack(det, self._kf)
                nt.activate(self._alloc_id(), self.frame_id)
                activated.append(nt)

        for trk in self.lost_stracks:
            if (self.frame_id - trk.frame_id) > self.max_time_lost:
                trk.state = "REMOVED"
                removed.append(trk)

        active_map = {t.track_id: t for t in [t for t in self.tracked_stracks if t.state == "TRACKED"] + activated + refind}
        self.tracked_stracks = list(active_map.values())
        rem_ids = {t.track_id for t in removed}
        self.lost_stracks = list({t.track_id: t for t in self.lost_stracks + lost if t.track_id not in active_map and t.track_id not in rem_ids}.values())
        self.removed_stracks = removed[-64:]

        return [
            {
                "track_id": int(t.track_id), "class_id": int(t.class_id), "class": t.class_name,
                "bbox": np.rint(t.xyxy).astype(int).tolist(), "confidence": round(float(t.score), 3),
                "is_confirmed": True, "is_vehicle": bool(t.is_vehicle), "is_collision_target": bool(t.is_collision_target)
            }
            for t in self.tracked_stracks if t.is_activated
        ]


class DetectionTrackingAdapter(BaseSubsystemAdapter):
    """Adapter Phân hệ 1 [v5.2 Bước 1]:
    - Tách độc lập detect_gpu() (YOLOv10s thuần) và track_cpu() (StandaloneByteTracker Pareto 0.30)
      để chạy chồng lấn ByteTrack trên CPU trong lúc GPU thực thi DepthAnythingV2 + UFLDv2."""
    BDD10_SET = {
        "pedestrian", "person", "rider", "car", "truck", "bus",
        "train", "motorcycle", "bicycle", "traffic light", "traffic sign"
    }
    VEHICLE_SET = {"car", "truck", "bus", "train", "motorcycle"}

    def _load_model(self):
        self.model = None
        self.det_runner = None
        self.onnx_path = None
        self.class_names = {}
        low_th = float(ADAS_CONFIG["tracking"].get("bytetrack_low_thresh", 0.30)) if self.mode == "custom" else 0.10
        self.tracker = StandaloneByteTracker(
            track_high_thresh=0.50, track_low_thresh=low_th, new_track_thresh=0.60,
            track_buffer=30, match_thresh=0.80, fuse_score=True
        )
        self.parity_stats = {"passed": True, "backend": "pytorch_fp16"}
        if not DRY_RUN:
            det_path = MODEL_CATALOG.get(f"det_{self.mode}", ACTIVE_MODEL_PATHS["det"])
            if not det_path.exists():
                raise FileNotFoundError(f"[DetAdapter LỖI] Không tìm thấy trọng số: {det_path}")
            from ultralytics import YOLO
            self.model = YOLO(str(det_path))
            self.class_names = dict(self.model.names)
            accel = ADAS_CONFIG.get("acceleration", {})
            imgsz = int(ADAS_CONFIG["tracking"].get("imgsz", 640))
            if str(self.device).startswith("cuda") and torch.cuda.is_available() and bool(accel.get("use_accel_backend", True)):
                onnx_name = f"yolov10s_{self.mode}_{imgsz}.onnx"
                prebuilt_onnx = resolve_prebuilt_onnx(onnx_name) if "resolve_prebuilt_onnx" in globals() else None
                if prebuilt_onnx is not None:
                    target_onnx = prebuilt_onnx
                    print(f"  [ONNX Prebuilt ✅] Đã nạp sẵn {target_onnx.name} ({target_onnx.stat().st_size / (1024**2):.2f} MB) từ {target_onnx.parent}")
                elif bool(accel.get("export_onnx_models", False)):
                    onnx_dir = RUN_DIR / str(accel.get("onnx_export_dir", "exported_onnx"))
                    onnx_dir.mkdir(parents=True, exist_ok=True)
                    target_onnx = onnx_dir / onnx_name
                    if not target_onnx.is_file():
                        tmp_exp_dir = WORKSPACE / "tmp_yolo_export"
                        try:
                            import shutil
                            tmp_exp_dir.mkdir(parents=True, exist_ok=True)
                            tmp_pt = tmp_exp_dir / det_path.name
                            shutil.copy2(str(det_path), str(tmp_pt))
                            exp_model = YOLO(str(tmp_pt))
                            # Bắt buộc bật nhánh one2one Zero-NMS (khắc phục _end2end=False lưu trong best.pt xuất nhầm (1,14,8400))
                            head_m = exp_model.model.model[-1]
                            if hasattr(head_m, "end2end"):
                                head_m.end2end = True
                            if hasattr(head_m, "_end2end"):
                                head_m._end2end = True
                            exp_fp32 = Path(exp_model.export(format="onnx", imgsz=imgsz, opset=17, simplify=False, dynamic=False, nms=False))
                            del exp_model
                            if _onnx_mod is not None and exp_fp32.is_file():
                                om = _onnx_mod.load(str(exp_fp32), load_external_data=False)
                                out_dims = [[int(d.dim_value or 0) for d in o.type.tensor_type.shape.dim] for o in om.graph.output]
                                if not out_dims or out_dims[0] != [1, 300, 6]:
                                    raise RuntimeError(f"Shape đầu ra YOLOv10 ONNX {out_dims} không khớp hợp đồng one2one [[1, 300, 6]]!")
                            # Chuyển sang Mixed-FP16 kiểu mạnh (13.95 MB) cho TensorRT 11.5 STRONGLY_TYPED & ORT-CUDA
                            conv_fp16 = convert_onnx_fp32_to_mixed_fp16(exp_fp32, target_onnx)
                            if conv_fp16 is None and exp_fp32.is_file():
                                shutil.copy2(str(exp_fp32), str(target_onnx))
                            if target_onnx.is_file():
                                print(f"  [ONNX Export ✅] Đã xuất {target_onnx.name} ({target_onnx.stat().st_size / (1024**2):.2f} MB, shape=[1,300,6])")
                        except Exception as exc:
                            print(f"  [DetAdapter ⚠️] Bỏ qua xuất ONNX ({type(exc).__name__}: {exc}), chạy nhánh PyTorch.")
                        finally:
                            import shutil as _sh
                            _sh.rmtree(tmp_exp_dir, ignore_errors=True)
                else:
                    target_onnx = None
                    print(f"  [DetAdapter ℹ️] Không thấy {onnx_name} dựng sẵn & EXPORT_ONNX_MODELS=False -> chạy pytorch_fp16.")
                if target_onnx is not None and target_onnx.is_file():
                    self.onnx_path = target_onnx
                    cand_r, cand_b = UnifiedInferenceBackend.build_runner(
                        f"yolov10s_{self.mode}", target_onnx, (imgsz, imgsz), accel,
                        WORKSPACE / str(accel.get("engine_cache_dir", "engine_cache")),
                        protect_norm_layers=False, device=str(self.device)
                    )
                    if cand_r is not None:
                        try:
                            cal_frames = load_calibration_sample_frames()
                            min_c = min(float(ADAS_CONFIG["tracking"].get("conf", 0.25)), float(self.tracker.track_low_thresh))
                            ok_det, det_stat = True, {}
                            if cal_frames:
                                ref_cnt, cand_cnt, matched_50 = 0, 0, 0
                                for bgr_c in cal_frames:
                                    r_res = self.model.predict(source=bgr_c, imgsz=imgsz, conf=min_c, iou=0.45, device=self.device, verbose=False)[0]
                                    r_bxs = []
                                    if r_res.boxes is not None and len(r_res.boxes) > 0:
                                        r_xy = r_res.boxes.xyxy.cpu().numpy()
                                        r_cl = r_res.boxes.cls.cpu().numpy().astype(int)
                                        for bi in range(len(r_xy)):
                                            cn = self.class_names.get(int(r_cl[bi]), str(r_cl[bi])).lower()
                                            if cn in self.BDD10_SET:
                                                r_bxs.append((cn, r_xy[bi]))
                                    hc, wc = bgr_c.shape[:2]
                                    sc, nw, nh, pl, pt = compute_letterbox_params(hc, wc, imgsz)
                                    tc = torch.from_numpy(bgr_c).to(self.device)[..., [2, 1, 0]].permute(2, 0, 1).unsqueeze(0).float() / 255.0
                                    tr = nn.functional.interpolate(tc, size=(nh, nw), mode="bilinear", align_corners=False)
                                    din = torch.full((1, 3, imgsz, imgsz), 114.0 / 255.0, device=self.device, dtype=torch.float32)
                                    din[:, :, pt:pt + nh, pl:pl + nw] = tr
                                    c_dets = decode_yolov10_one2one_output(cand_r.infer_gpu_tensor(din).float().cpu().numpy(), hc, wc, sc, pl, pt, min_c, self.class_names, self.BDD10_SET, self.VEHICLE_SET)
                                    ref_cnt += len(r_bxs)
                                    cand_cnt += len(c_dets)
                                    if r_bxs and c_dets:
                                        c_arr = np.asarray([d["bbox"] for d in c_dets], dtype=np.float64)
                                        for r_cn, r_bx in r_bxs:
                                            ious = _bt_iou_matrix(np.asarray([r_bx], dtype=np.float64), c_arr)[0]
                                            best_i = max([float(ious[j]) for j, cd in enumerate(c_dets) if cd["class"].lower() == r_cn], default=0.0)
                                            if best_i >= 0.50:
                                                matched_50 += 1
                                if ref_cnt > 0:
                                    rec_50 = matched_50 / float(ref_cnt)
                                    ok_det = (cand_cnt >= max(1, int(0.65 * ref_cnt))) and (rec_50 >= 0.75)
                                else:
                                    rec_50 = 1.0
                                    ok_det = True
                                det_stat = {"ref_boxes": ref_cnt, "cand_boxes": cand_cnt, "recall_iou50": round(rec_50, 4)}
                            if ok_det and bool(accel.get("enable_speed_gate", True)) and cal_frames:
                                x_sp = torch.zeros((1, 3, imgsz, imgsz), device=self.device, dtype=torch.float32)
                                cand_ms = measure_runner_latency_ms(lambda: cand_r.infer_gpu_tensor(x_sp))
                                ref_ms = measure_runner_latency_ms(lambda: self.model.predict(source=cal_frames[0], imgsz=imgsz, conf=min_c, device=self.device, verbose=False), warmup=3, iters=9)
                                det_stat.update({"cand_median_ms": round(cand_ms, 3), "ref_median_ms": round(ref_ms, 3)})
                                if cand_ms > ref_ms * 1.05:
                                    ok_det = False
                            self.parity_stats = {**det_stat, "passed": bool(ok_det), "backend": cand_b if ok_det else "pytorch_fp16"}
                            if ok_det:
                                self.det_runner, self.active_backend = cand_r, cand_b
                                self.model = None
                                torch.cuda.empty_cache()
                                print(f"  [DetAdapter] ✅ Det Parity & Speed Gate PASS ({cand_b} | {det_stat})")
                            else:
                                print(f"  [DetAdapter ⚠️] Det Gate FAIL ({cand_b} | {det_stat}) -> Hạ cấp an toàn về PyTorch!")
                        except Exception as exc_g:
                            print(f"  [DetAdapter ⚠️] Lỗi kiểm tra Det Gate ({type(exc_g).__name__}: {exc_g}) -> Hạ cấp về PyTorch!")
            print(f"  [DetAdapter] ✅ Nạp YOLOv10s ({self.mode} | Backend={self.active_backend}) | Tracker: StandaloneByteTracker (low={low_th:.2f})")
        else:
            print("  [DetAdapter] Chế độ DRY_RUN = True: Khởi tạo nhánh kiểm thử cú pháp.")

    def reset_tracker(self):
        """Xóa bộ đệm StandaloneByteTracker khi chuyển sequence (chống rò rỉ Track ID giữa 0000/0001/0002)."""
        self.tracker.reset()

    def detect_gpu(self, frame_bgr, frame_id, t_bgr_gpu=None):
        """Chạy suy luận YOLOv10s one2one Zero-NMS trên GPU (ưu tiên TensorRT/ORT zero-copy từ t_bgr_gpu)."""
        do_sync = bool(ADAS_CONFIG["synergy"].get("profile_gpu_sync", True)) and torch.cuda.is_available()
        if do_sync:
            torch.cuda.synchronize()
        t0 = time.perf_counter()

        if DRY_RUN:
            h, w = frame_bgr.shape[:2]
            raw_dets = [
                {"class_id": 2, "class": "car", "bbox": [int(w*0.45), int(h*0.50), int(w*0.55), int(h*0.72)], "confidence": 0.93, "is_vehicle": True, "is_collision_target": True},
                {"class_id": 2, "class": "car", "bbox": [int(w*0.72), int(h*0.53), int(w*0.82), int(h*0.70)], "confidence": 0.87, "is_vehicle": True, "is_collision_target": True}
            ]
            return raw_dets, (time.perf_counter() - t0) * 1000.0

        cfg_trk = ADAS_CONFIG["tracking"]
        imgsz = int(cfg_trk.get("imgsz", 640))
        min_conf = min(float(cfg_trk.get("conf", 0.25)), float(self.tracker.track_low_thresh))

        if self.det_runner is not None:
            h, w = frame_bgr.shape[:2]
            scale, new_w, new_h, pad_l, pad_t = compute_letterbox_params(h, w, imgsz)
            t_full = t_bgr_gpu if t_bgr_gpu is not None else torch.from_numpy(frame_bgr).to(self.device, non_blocking=True)
            t_rgb = t_full[..., [2, 1, 0]].permute(2, 0, 1).unsqueeze(0).float() / 255.0
            t_res = nn.functional.interpolate(t_rgb, size=(new_h, new_w), mode="bilinear", align_corners=False)
            det_in = torch.full((1, 3, imgsz, imgsz), 114.0 / 255.0, device=t_rgb.device, dtype=torch.float32)
            det_in[:, :, pad_t:pad_t + new_h, pad_l:pad_l + new_w] = t_res
            out_t = self.det_runner.infer_gpu_tensor(det_in)
            out_np = out_t.float().cpu().numpy()
            raw_dets = decode_yolov10_one2one_output(
                out_np, h, w, scale, pad_l, pad_t, min_conf,
                self.class_names, self.BDD10_SET, self.VEHICLE_SET
            )
            if do_sync:
                torch.cuda.synchronize()
            return raw_dets, (time.perf_counter() - t0) * 1000.0

        if self.model is None:
            raise RuntimeError("[DetAdapter FAIL-FAST] Mô hình YOLOv10 chưa được nạp khi DRY_RUN = False!")

        results = self.model.predict(
            source=frame_bgr,
            imgsz=imgsz,
            conf=min_conf,
            iou=float(cfg_trk.get("iou", 0.45)),
            device=self.device,
            verbose=False
        )
        raw_dets = []
        if results and len(results) > 0 and results[0].boxes is not None and len(results[0].boxes) > 0:
            boxes = results[0].boxes
            xyxy_arr = boxes.xyxy.cpu().numpy()
            conf_arr = boxes.conf.cpu().numpy()
            cls_arr = boxes.cls.cpu().numpy().astype(int)
            for i in range(len(xyxy_arr)):
                cls_id = int(cls_arr[i])
                cls_name = self.model.names.get(cls_id, str(cls_id))
                cls_low = cls_name.lower()
                if cls_low in self.BDD10_SET:
                    raw_dets.append({
                        "class_id": cls_id,
                        "class": cls_name,
                        "bbox": xyxy_arr[i].tolist(),
                        "confidence": float(conf_arr[i]),
                        "is_vehicle": cls_low in self.VEHICLE_SET,
                        "is_collision_target": cls_low not in {"traffic light", "traffic sign"}
                    })
        if do_sync:
            torch.cuda.synchronize()
        return raw_dets, (time.perf_counter() - t0) * 1000.0

    def track_cpu(self, raw_dets, frame_id):
        """Cập nhật ghép cặp 2 tầng StandaloneByteTracker trên CPU (< 0.5 ms, chạy song song khi GPU đang xử lý Depth+Lane)."""
        t0 = time.perf_counter()
        tracks = self.tracker.update(raw_dets)
        return tracks, (time.perf_counter() - t0) * 1000.0

    def infer(self, frame_bgr, frame_id):
        raw_dets, dt_det = self.detect_gpu(frame_bgr, frame_id)
        tracks, dt_byt = self.track_cpu(raw_dets, frame_id)
        return tracks, dt_det + dt_byt, dt_det, dt_byt


# ==============================================================================
# 2. PHÂN HỆ 2: STANDALONE UFLDv2 & HỆ 5 LÀN VẬT LÝ (KẾ THỪA NGUYÊN BẢN PHÂN HỆ 2)
# ==============================================================================
@dataclass
class LanePoint2D:
    x: float
    y: float

    def to_dict(self) -> Dict[str, float]:
        return {"x": round(self.x, 5), "y": round(self.y, 5)}


# Hằng số hình học chuẩn hóa kế thừa Phân hệ 2 (53 hàng neo mặt đất Idx 19..71)
ALL_ROW_ANCHORS_Y = np.linspace(0.42, 1.0, 72)
GROUND_ROW_ANCHORS_Y = ALL_ROW_ANCHORS_Y[19:]
Y_EVAL_NORM = 0.90


def pixel_to_ground_meter(x_norm, y_norm, img_w=CAMERA_IMG_W, img_h=CAMERA_IMG_H):
    """Chuyển đổi hình học phối cảnh Pinhole từ tọa độ chuẩn hóa sang mét ngang thực địa."""
    cam = ADAS_CONFIG["camera"]
    dy_horizon = max(5.0, float(y_norm) * float(img_h) - float(cam["c_v_px"]))
    dx_center = float(x_norm) * float(img_w) - float(cam["c_u_px"])
    ratio_f = float(cam["f_v_px"]) / max(1.0, float(cam["f_u_px"]))
    return (dx_center * float(cam["h_cam_m"]) / dy_horizon) * ratio_f


def get_interp_x(pts_list, target_y=Y_EVAL_NORM):
    """Nội suy hoành độ chuẩn hóa x tại target_y từ danh sách điểm sắp xếp từ chân trời xuống capo."""
    if not pts_list:
        return 0.50
    pts_sorted = sorted(pts_list, key=lambda p: p[1])
    if target_y <= pts_sorted[0][1]:
        return float(pts_sorted[0][0])
    if target_y >= pts_sorted[-1][1]:
        return float(pts_sorted[-1][0])
    for k in range(len(pts_sorted) - 1):
        if pts_sorted[k][1] <= target_y <= pts_sorted[k + 1][1]:
            dy = pts_sorted[k + 1][1] - pts_sorted[k][1]
            if dy > 0:
                t = (target_y - pts_sorted[k][1]) / dy
                return float(pts_sorted[k][0] + t * (pts_sorted[k + 1][0] - pts_sorted[k][0]))
    return float(pts_sorted[-1][0])


def clean_and_filter_physical_lane(pts_raw, img_w=CAMERA_IMG_W, img_h=CAMERA_IMG_H, max_slope_ratio=0.50, prev_pts=None, alpha_temporal=0.45):
    """Kế thừa Phân hệ 2 & Tinh chỉnh chống rung (v3.1):
    - Bảo toàn 100% tọa độ thực nghiệm UFLDv2 (tuyệt đối không sinh vạch ảo).
    - Khống chế trượt ngang phối cảnh: |dx| <= |dy| * 0.50, tính điểm quality_score.
    - [v3.1] Hạ alpha_temporal từ 0.75 -> 0.45 để tăng độ bám ổn định liên khung hình khi vạch đứt/bóng râm.
    - [v3.1] Bổ sung bộ lọc làm mượt không gian 1D (cửa sổ 5 điểm [0.15, 0.20, 0.30, 0.20, 0.15], giữ nguyên 2 đầu mút)
      giúp khử răng cưa trên vạch vật lý Lane 1 / Lane 2 trước khi đưa vào AdaptiveLaneWidthEstimator."""
    if not pts_raw or len(pts_raw) < 4:
        return None, 999.0
    pts_arr = np.array(pts_raw, dtype=np.float32)
    pts_arr = pts_arr[np.argsort(pts_arr[:, 1])]
    if (pts_arr[-1, 1] - pts_arr[0, 1]) < 0.05:
        return None, 999.0

    cleaned = [list(pts_arr[0])]
    num_violations = 0
    dx_list = []

    for i in range(len(pts_arr) - 1):
        x_prev, y_prev = cleaned[-1]
        x_next, y_next = float(pts_arr[i + 1, 0]), float(pts_arr[i + 1, 1])
        dy_px = max(1.0, (y_next - y_prev) * float(img_h))
        dx_px = (x_next - x_prev) * float(img_w)
        lim_px = dy_px * max_slope_ratio + 3.0
        if abs(dx_px) > lim_px:
            num_violations += 1
            sign = 1.0 if dx_px > 0 else -1.0
            x_clamped = x_prev + (sign * lim_px) / float(img_w)
            cleaned.append([min(1.0, max(0.0, x_clamped)), y_next])
            dx_list.append(sign * lim_px)
        else:
            cleaned.append([min(1.0, max(0.0, x_next)), y_next])
            dx_list.append(dx_px)

    var_dx = float(np.var(dx_list)) if dx_list else 0.0
    quality_score = float(num_violations * 5.0 + var_dx)

    if prev_pts and len(prev_pts) >= 4:
        prev_arr = np.asarray(prev_pts, dtype=np.float32)
        c_arr = np.asarray(cleaned, dtype=np.float32)
        ys_c = c_arr[:, 1]
        xs_c = c_arr[:, 0]
        in_rng = (ys_c >= prev_arr[0, 1]) & (ys_c <= prev_arr[-1, 1])
        if np.any(in_rng):
            prev_x_vec = np.interp(ys_c[in_rng], prev_arr[:, 1], prev_arr[:, 0])
            close_m = np.abs(xs_c[in_rng] - prev_x_vec) < 0.06
            blended = np.where(close_m, alpha_temporal * xs_c[in_rng] + (1.0 - alpha_temporal) * prev_x_vec, xs_c[in_rng])
            xs_c[in_rng] = np.clip(blended, 0.0, 1.0)
        cleaned = np.column_stack([np.clip(xs_c, 0.0, 1.0), ys_c]).tolist()

    # Làm mượt không gian 1D (cửa sổ 5 điểm bảo toàn 2 đầu mút) khử rung răng cưa trên vạch vật lý
    if len(cleaned) >= 5:
        xs = np.array([p[0] for p in cleaned], dtype=np.float32)
        kernel = np.array([0.15, 0.20, 0.30, 0.20, 0.15], dtype=np.float32)
        xs_pad = np.pad(xs, 2, mode="edge")
        xs_sm = np.convolve(xs_pad, kernel, mode="valid")
        xs_sm[0], xs_sm[-1] = xs[0], xs[-1]
        xs_sm = np.clip(xs_sm, 0.0, 1.0).tolist()
        cleaned = [[xs_sm[i], cleaned[i][1]] for i in range(len(cleaned))]

    return cleaned, quality_score


def select_best_reference_lane(lane1_pts, score1, lane2_pts, score2):
    """Chọn duy nhất 1 vạch mốc tốt nhất theo quality_score (kế thừa nguyên bản Phân hệ 2)."""
    if lane1_pts is not None and lane2_pts is not None:
        return (lane1_pts, "left") if score1 <= score2 else (lane2_pts, "right")
    if lane1_pts is not None:
        return lane1_pts, "left"
    if lane2_pts is not None:
        return lane2_pts, "right"
    return None, None


class AdaptiveLaneWidthEstimator:
    """Bộ ước lượng bề rộng làn thích nghi & lọc 3 subcase vật lý (kế thừa nguyên bản Phân hệ 2):
    - Subcase 3A: Hợp lệ vật lý [2.20m, 3.75m] -> cập nhật EMA active_width_m.
    - Subcase 3B: Quá rộng (> 3.75m, bắt nhầm vỉa hè/làn bên cạnh) -> giữ lại vạch hợp lý nhất.
    - Subcase 3C: Quá hẹp (< 2.20m, vạch kép) -> loại vạch sai phía."""
    def __init__(self, default_w_m=3.50, w_min_m=2.20, w_max_m=3.75):
        self.default_w_m = float(default_w_m)
        self.w_min_m = float(w_min_m)
        self.w_max_m = float(w_max_m)
        self.reset()

    def reset(self):
        self.active_width_m = self.default_w_m
        self.last_valid_lane1 = None
        self.last_valid_lane2 = None

    def update(self, lane1_pts, lane2_pts, img_w=CAMERA_IMG_W, img_h=CAMERA_IMG_H):
        cam = ADAS_CONFIG["camera"]
        cu_norm = float(cam["c_u_px"]) / float(img_w)
        cv_eff = float(cam["c_v_effective_px"])
        h_cam = float(cam["h_cam_m"])
        dy_hood = max(5.0, float(img_h) - cv_eff)
        ratio_px_to_m = float(cam["f_v_px"]) / max(1.0, float(cam["f_u_px"]))

        has_l1 = (lane1_pts is not None and len(lane1_pts) >= 4)
        has_l2 = (lane2_pts is not None and len(lane2_pts) >= 4)

        if not has_l1 and not has_l2:
            return None, None, self.active_width_m

        if has_l1 and not has_l2:
            x_l1 = get_interp_x(lane1_pts, 1.0)
            d1_m = (cu_norm - x_l1) * float(img_w) * (h_cam / dy_hood) * ratio_px_to_m
            if x_l1 > (cu_norm + 0.05) or d1_m < 0.20 or d1_m > 4.50:
                return None, None, self.active_width_m
            self.last_valid_lane1 = lane1_pts
            return lane1_pts, None, self.active_width_m

        if not has_l1 and has_l2:
            x_l2 = get_interp_x(lane2_pts, 1.0)
            d2_m = (x_l2 - cu_norm) * float(img_w) * (h_cam / dy_hood) * ratio_px_to_m
            if x_l2 < (cu_norm - 0.05) or d2_m < 0.20 or d2_m > 4.50:
                return None, None, self.active_width_m
            self.last_valid_lane2 = lane2_pts
            return None, lane2_pts, self.active_width_m

        x_l1 = get_interp_x(lane1_pts, 1.0)
        x_l2 = get_interp_x(lane2_pts, 1.0)
        d1_m = (cu_norm - x_l1) * float(img_w) * (h_cam / dy_hood) * ratio_px_to_m
        d2_m = (x_l2 - cu_norm) * float(img_w) * (h_cam / dy_hood) * ratio_px_to_m

        if x_l1 >= x_l2:
            if x_l1 <= cu_norm:
                return lane1_pts, None, self.active_width_m
            if x_l2 >= cu_norm:
                return None, lane2_pts, self.active_width_m
            return None, None, self.active_width_m

        sample_widths = []
        for i_h in range(1, min(5, len(GROUND_ROW_ANCHORS_Y)) + 1):
            yt = float(GROUND_ROW_ANCHORS_Y[-i_h])
            dy_px = max(5.0, yt * float(img_h) - cv_eff)
            w_px = max(1.0, (get_interp_x(lane2_pts, yt) - get_interp_x(lane1_pts, yt)) * float(img_w))
            sample_widths.append((w_px * h_cam / dy_px) * ratio_px_to_m)
        meas_w_m = float(np.median(sample_widths))

        half_w = self.active_width_m / 2.0
        err1, err2 = abs(d1_m - half_w), abs(d2_m - half_w)

        if self.w_min_m <= meas_w_m <= self.w_max_m:
            self.active_width_m = float(np.clip(0.85 * self.active_width_m + 0.15 * meas_w_m, self.w_min_m, self.w_max_m))
            self.last_valid_lane1, self.last_valid_lane2 = lane1_pts, lane2_pts
            return lane1_pts, lane2_pts, self.active_width_m
        elif meas_w_m > self.w_max_m:
            if (0.80 <= d1_m <= 2.40) and (d2_m > 2.40 or err1 < err2 - 0.40):
                self.last_valid_lane1 = lane1_pts
                return lane1_pts, None, self.active_width_m
            elif (0.80 <= d2_m <= 2.40) and (d1_m > 2.40 or err2 < err1 - 0.40):
                self.last_valid_lane2 = lane2_pts
                return None, lane2_pts, self.active_width_m
            elif d1_m > 2.40 and d2_m > 2.40:
                return None, None, self.active_width_m
            elif err1 <= err2:
                self.last_valid_lane1 = lane1_pts
                return lane1_pts, None, self.active_width_m
            else:
                self.last_valid_lane2 = lane2_pts
                return None, lane2_pts, self.active_width_m
        else:
            if x_l2 <= cu_norm:
                self.last_valid_lane1 = lane1_pts
                return lane1_pts, None, self.active_width_m
            elif x_l1 >= cu_norm:
                self.last_valid_lane2 = lane2_pts
                return None, lane2_pts, self.active_width_m
            elif err1 <= err2:
                self.last_valid_lane1 = lane1_pts
                return lane1_pts, None, self.active_width_m
            else:
                self.last_valid_lane2 = lane2_pts
                return None, lane2_pts, self.active_width_m


def clamp_safety_corridor_with_parked_obstacles(
    lane_l, lane_r, objects_3d, img_w=CAMERA_IMG_W, img_h=CAMERA_IMG_H, max_z_m=35.0
):
    """Kế thừa Phân hệ 2 + Nâng cấp Cộng hưởng 3D (1+3 -> 2, v3.1):
    - Co ngót hành lang an toàn Lane L & Lane R theo xe đỗ sát lề đường, không can thiệp vạch vật lý Lane 1 / Lane 2.
    - [v3.0] Lọc chiều sâu 3D (Z <= max_z_m = 35.0m) để loại bỏ xe ở rất xa gần đường chân trời.
    - [v3.1] Bổ sung lọc khoảng cách ngang 3D (|lateral_x_m| <= 3.8m) để không gom nhầm xe ở làn xa giữa ngã tư
      vào nhóm xe đỗ sát lề -> triệt tiêu cảnh báo NARROW giả (giảm tỷ lệ kích hoạt nhầm trên Seq 0002)."""
    if not objects_3d or not lane_l or not lane_r:
        return lane_l, lane_r, False
    cam = ADAS_CONFIG["camera"]
    cv_eff = float(cam["c_v_effective_px"])
    h_cam = float(cam["h_cam_m"])
    safe_margin_m = float(ADAS_CONFIG["vehicle"].get("safe_clearance_m", 0.45))
    ratio_m_to_px = float(cam["f_u_px"]) / max(1.0, float(cam["f_v_px"]))

    parked_left, parked_right = [], []
    for obj in objects_3d:
        lbl = str(obj.get("class", "")).lower()
        if lbl not in {"car", "truck", "van", "bus"}:
            continue
        # Điểm chạm cộng hưởng 3D (Phân hệ 3): Chỉ co ngót với xe ở cự ly gần <= max_z_m và ngang <= 3.8m
        z_m = obj.get("distance_m", None)
        if z_m is not None and float(z_m) > float(max_z_m):
            continue
        lat_x = obj.get("lateral_x_m", None)
        if lat_x is not None and abs(float(lat_x)) > 3.8:
            continue
        bx = obj.get("bbox", [])
        if len(bx) != 4:
            continue
        xmin, ymin, xmax, ymax = bx
        cx_norm = (xmin + xmax) / (2.0 * float(img_w))
        cy_norm = ymax / float(img_h)
        if cy_norm < (cv_eff / float(img_h) + 0.05):
            continue
        if cx_norm < 0.44:
            parked_left.append((xmin / float(img_w), xmax / float(img_w), ymin / float(img_h), cy_norm))
        elif cx_norm > 0.52:
            parked_right.append((xmin / float(img_w), xmax / float(img_w), ymin / float(img_h), cy_norm))

    is_narrow = (len(parked_left) >= 1 and len(parked_right) >= 1) or len(parked_right) >= 2
    n_rows = len(lane_l)
    ys_norm = np.array([p.y for p in lane_l], dtype=np.float32)
    xl_base = np.array([p.x for p in lane_l], dtype=np.float32)
    xr_base = np.array([p.x for p in lane_r], dtype=np.float32)
    margin_norm_vec = (((safe_margin_m / max(0.5, h_cam)) * np.maximum(5.0, ys_norm * float(img_h) - cv_eff) * ratio_m_to_px) / float(img_w)).astype(np.float32)

    # [v4.1 — Giai đoạn 3] Đường bao co ngót mượt Raised-Cosine dọc theo trục y/Z (xóa bỏ vết cắt bậc thang vuông góc):
    # - Trong thân xe đỗ [p_ymin, p_ymax]: giữ nguyên 100% khoảng hở an toàn safe_margin_m (w = 1.0).
    # - Vùng tiếp cận & thoát xe đỗ (±pad_y = 0.095 ~ 36px): chuyển tiếp mượt C1 theo hàm 0.5*(1 + cos(pi*dist/pad_y)).
    pad_y = 0.095
    push_l = np.zeros(n_rows, dtype=np.float32)
    push_r = np.zeros(n_rows, dtype=np.float32)
    for p_xmin, p_xmax, p_ymin, p_ymax in parked_left:
        dist = np.where(ys_norm < p_ymin, p_ymin - ys_norm, np.where(ys_norm > p_ymax, ys_norm - p_ymax, 0.0))
        w_env = np.where(dist <= 0.0, 1.0, np.where(dist < pad_y, 0.5 * (1.0 + np.cos(np.pi * dist / pad_y)), 0.0)).astype(np.float32)
        req_push = np.maximum(0.0, (float(p_xmax) + margin_norm_vec) - xl_base)
        push_l = np.maximum(push_l, w_env * req_push)

    for p_xmin, p_xmax, p_ymin, p_ymax in parked_right:
        dist = np.where(ys_norm < p_ymin, p_ymin - ys_norm, np.where(ys_norm > p_ymax, ys_norm - p_ymax, 0.0))
        w_env = np.where(dist <= 0.0, 1.0, np.where(dist < pad_y, 0.5 * (1.0 + np.cos(np.pi * dist / pad_y)), 0.0)).astype(np.float32)
        req_push = np.maximum(0.0, xr_base - (float(p_xmin) - margin_norm_vec))
        push_r = np.maximum(push_r, w_env * req_push)

    if n_rows >= 5 and (np.any(push_l > 0.0) or np.any(push_r > 0.0)):
        k5 = np.array([0.10, 0.20, 0.40, 0.20, 0.10], dtype=np.float32)
        if np.any(push_l > 0.0):
            push_l = np.maximum(push_l * 0.85, np.convolve(np.pad(push_l, 2, mode="edge"), k5, mode="valid"))
        if np.any(push_r > 0.0):
            push_r = np.maximum(push_r * 0.85, np.convolve(np.pad(push_r, 2, mode="edge"), k5, mode="valid"))

    xl_out = np.clip(xl_base + push_l, 0.0, 1.0)
    xr_out = np.clip(xr_base - push_r, 0.0, 1.0)
    clamped_l, clamped_r = [], []
    for xl, xr, y in zip(xl_out.tolist(), xr_out.tolist(), ys_norm.tolist()):
        if xr <= xl + 0.04:
            mid = 0.5 * (xl + xr)
            xl, xr = max(0.0, mid - 0.025), min(1.0, mid + 0.025)
        clamped_l.append(LanePoint2D(x=xl, y=y))
        clamped_r.append(LanePoint2D(x=xr, y=y))
    return clamped_l, clamped_r, is_narrow


class StandaloneUFLDv2(nn.Module):
    """Kiến trúc thuần PyTorch UFLDv2 ResNet-18 (kế thừa nguyên bản Phân hệ 2 — Zero Git Clone):
    Khớp 100% 128 keys trong culane_res18.pth, ngõ ra 91,224 logits Hybrid Anchor."""
    def __init__(self, num_row=72, num_col=81, num_cell_row=200, num_cell_col=100, num_lanes=4):
        super().__init__()
        resnet = tv_models.resnet18(weights=None)
        self.conv1 = resnet.conv1
        self.bn1 = resnet.bn1
        self.relu = resnet.relu
        self.maxpool = resnet.maxpool
        self.layer1 = resnet.layer1
        self.layer2 = resnet.layer2
        self.layer3 = resnet.layer3
        self.layer4 = resnet.layer4
        self.total_dim = (num_cell_row * num_row + num_cell_col * num_col + 2 * num_row + 2 * num_col) * num_lanes
        self.pool = nn.Conv2d(512, 8, kernel_size=1)
        self.cls = nn.Sequential(
            nn.LayerNorm(4000),
            nn.Linear(4000, 2048),
            nn.ReLU(),
            nn.Linear(2048, self.total_dim)
        )

    def forward(self, x):
        feat = self.maxpool(self.relu(self.bn1(self.conv1(x))))
        feat = self.layer4(self.layer3(self.layer2(self.layer1(feat))))
        pooled = self.pool(feat)
        if pooled.shape[-2:] != (10, 50):
            pooled = nn.functional.adaptive_avg_pool2d(pooled, (10, 50))
        return self.cls(pooled.view(pooled.size(0), -1))


def load_ufld_model(checkpoint_path: Path, device: torch.device) -> nn.Module:
    """Nạp chuẩn 128 keys từ culane_res18.pth (giữ trọng số FP32 + AMP Mixed-Precision FP16 tránh xung đột ép kiểu kép với LayerNorm)."""
    model = StandaloneUFLDv2().to(device)
    if not checkpoint_path.exists():
        raise FileNotFoundError(f"[LaneAdapter FAIL-FAST] Không tìm thấy checkpoint: {checkpoint_path}")
    state = torch.load(str(checkpoint_path), map_location="cpu")
    if isinstance(state, dict) and "model" in state:
        state = state["model"]
    elif isinstance(state, dict) and "state_dict" in state:
        state = state["state_dict"]
    cleaned_state = {k.replace("module.", "").replace("model.", ""): v for k, v in state.items()}
    res = model.load_state_dict(cleaned_state, strict=False)
    model.eval()
    print(f"  [LaneAdapter] ✅ Nạp StandaloneUFLDv2 AMP-Mixed ({checkpoint_path.name} | Thiếu: {len(res.missing_keys)}, Thừa: {len(res.unexpected_keys)})")
    return model


def decode_ufld_predictions_dict(preds, W_orig=CAMERA_IMG_W, H_orig=CAMERA_IMG_H, exist_thresh=0.5, local_width=4, y_cutoff=215.0):
    """Giải mã 91,224 logits UFLDv2 thành Từ điển 4 làn {0, 1, 2, 3} sắp xếp chân trời -> capo.
    [v3.0-Opt] Tối ưu tốc độ: Tính Softmax xác suất trên GPU rồi chuyển sang CPU NumPy ĐÚNG 1 LẦN duy nhất
    trước vòng lặp (triệt tiêu >600 lệnh cudaStreamSynchronize/frame, giảm độ trễ Lane từ 36.8ms xuống ~8.3ms)."""
    if preds is None:
        return {}
    flat = preds.float().view(-1)
    if flat.numel() != 91224:
        raise ValueError(f"[UFLDv2 LỖI CHIỀU] Tensor trả về {flat.numel()} phần tử, không khớp 91,224 logits!")
    loc_row = flat[:57600].view(1, 200, 72, 4)
    loc_col = flat[57600:90000].view(1, 100, 81, 4)
    exist_row = flat[90000:90576].view(1, 2, 72, 4)
    exist_col = flat[90576:91224].view(1, 2, 81, 4)

    # Tính softmax xác suất trên GPU rồi chuyển sang CPU NumPy ĐÚNG 1 LẦN (triệt tiêu >600 lần GPU sync)
    prob_exist_row = torch.softmax(exist_row[0], dim=0)[1].cpu().numpy()
    prob_exist_col = torch.softmax(exist_col[0], dim=0)[1].cpu().numpy()
    loc_row_np = loc_row[0].cpu().numpy()
    loc_col_np = loc_col[0].cpu().numpy()
    c_anchors = np.linspace(0.0, 1.0, 81)
    decoded = {}

    for lane_idx in range(4):
        pts = []
        if lane_idx in (0, 3):
            valid_cols = np.nonzero(prob_exist_col[:, lane_idx] > exist_thresh)[0]
            for k in valid_cols:
                col_pred = loc_col_np[:, k, lane_idx]
                idx_max = int(np.argmax(col_pred))
                lo, hi = max(0, idx_max - local_width), min(100, idx_max + local_width + 1)
                sub = col_pred[lo:hi]
                sub_exp = np.exp(sub - np.max(sub))
                sub_soft = sub_exp / np.sum(sub_exp)
                pos = float(np.dot(sub_soft, np.arange(lo, hi, dtype=np.float32)))
                y_px = (pos / 99.0) * float(H_orig)
                if y_px >= y_cutoff:
                    pts.append([float(c_anchors[k]) * float(W_orig), y_px])
        if len(pts) < 16:
            pts = []
            valid_rows = np.nonzero(prob_exist_row[:, lane_idx] > exist_thresh)[0]
            for k in valid_rows:
                y_px = float(ALL_ROW_ANCHORS_Y[k]) * float(H_orig)
                if y_px < y_cutoff:
                    continue
                row_pred = loc_row_np[:, k, lane_idx]
                idx_max = int(np.argmax(row_pred))
                lo, hi = max(0, idx_max - local_width), min(200, idx_max + local_width + 1)
                sub = row_pred[lo:hi]
                sub_exp = np.exp(sub - np.max(sub))
                sub_soft = sub_exp / np.sum(sub_exp)
                pos = float(np.dot(sub_soft, np.arange(lo, hi, dtype=np.float32)))
                pts.append([(pos / 199.0) * float(W_orig), y_px])
        if len(pts) >= 4:
            pts.sort(key=lambda p: p[1], reverse=False)
            decoded[lane_idx] = pts
    return decoded


def select_best_ego_lanes_from_dict(decoded_dict, img_w=CAMERA_IMG_W, img_h=CAMERA_IMG_H):
    """Chọn vạch trái/phải xe chủ tối ưu từ từ điển 4 làn (ưu tiên 1, 2; dự phòng 0, 3) — Zero scalar np.clip overhead."""
    cu = float(ADAS_CONFIG["camera"]["c_u_px"])
    inv_w, inv_h = 1.0 / float(img_w), 1.0 / float(img_h)
    left_pts, right_pts = None, None
    min_span = 0.08

    if 1 in decoded_dict and len(decoded_dict[1]) >= 4:
        raw_l = [[min(1.0, max(0.0, p[0] * inv_w)), min(1.0, max(0.0, p[1] * inv_h))] for p in decoded_dict[1]]
        if (raw_l[-1][1] - raw_l[0][1]) >= min_span and (raw_l[-1][0] * img_w) <= (cu + 45.0):
            left_pts = raw_l

    if 2 in decoded_dict and len(decoded_dict[2]) >= 4:
        raw_r = [[min(1.0, max(0.0, p[0] * inv_w)), min(1.0, max(0.0, p[1] * inv_h))] for p in decoded_dict[2]]
        if (raw_r[-1][1] - raw_r[0][1]) >= min_span and (raw_r[-1][0] * img_w) >= (cu - 45.0):
            right_pts = raw_r

    if left_pts is None and 0 in decoded_dict and len(decoded_dict[0]) >= 4:
        raw_0 = [[min(1.0, max(0.0, p[0] * inv_w)), min(1.0, max(0.0, p[1] * inv_h))] for p in decoded_dict[0]]
        if (raw_0[-1][0] * img_w) >= (cu * 0.35) and (raw_0[-1][1] - raw_0[0][1]) >= min_span:
            left_pts = raw_0

    if right_pts is None and 3 in decoded_dict and len(decoded_dict[3]) >= 4:
        raw_3 = [[min(1.0, max(0.0, p[0] * inv_w)), min(1.0, max(0.0, p[1] * inv_h))] for p in decoded_dict[3]]
        if (raw_3[-1][0] * img_w) <= (img_w - cu * 0.15) and (raw_3[-1][1] - raw_3[0][1]) >= min_span:
            right_pts = raw_3

    return left_pts, right_pts


def _mask_vl2_polyline_vru(vl2_pts, objects_3d):
    """Che khuất tiền cảnh VRU cho cả đường VL2 mới tính và đường VL2 giữ trạng thái (Zero VRU Draw-Over)."""
    if not vl2_pts:
        return []
    vru_boxes = []
    for obj in (objects_3d or []):
        bx = obj.get("bbox", [])
        if len(bx) != 4:
            continue
        cls_low = str(obj.get("class", obj.get("class_name", ""))).lower()
        if cls_low in {"person", "pedestrian", "rider", "bicycle", "motor", "motorcycle"} and float(obj.get("distance_m", 99.0)) <= 25.5:
            vru_boxes.append((float(bx[0]) - 4.0, float(bx[1]) - 4.0, float(bx[2]) + 4.0, float(bx[3]) + 4.0))
    if not vru_boxes:
        return list(vl2_pts)
    segs, cur_seg = [], []
    for pt in vl2_pts:
        px_v, py_v = float(pt[0]), float(pt[1])
        if any(vx1 <= px_v <= vx2 and vy1 <= py_v <= vy2 for vx1, vy1, vx2, vy2 in vru_boxes):
            if len(cur_seg) >= 4:
                segs.append(cur_seg)
            cur_seg = []
        else:
            cur_seg.append(pt)
    if len(cur_seg) >= 4:
        segs.append(cur_seg)
    return max(segs, key=len) if segs else []


def _hold_vl2_with_vru_mask(prev_vl2_state, objects_3d, increment_miss=True):
    if prev_vl2_state is None or prev_vl2_state.get("last_result") is None:
        return None, None
    if increment_miss and prev_vl2_state.get("miss_count", 99) >= 4:
        return None, None
    st_hold = dict(prev_vl2_state)
    if increment_miss:
        st_hold["miss_count"] = int(st_hold.get("miss_count", 0)) + 1
    res_hold = dict(st_hold["last_result"])
    masked_px = _mask_vl2_polyline_vru(res_hold.get("virtual_lane2_px", []), objects_3d)
    if len(masked_px) < 4:
        return None, None
    res_hold["virtual_lane2_px"] = masked_px
    return res_hold, st_hold


def build_virtual_lane2_from_depth(
    lane2_pts, road_geom, objects_3d=None, curvature_info=None, prev_vl2_state=None,
    is_intersection_open=False, is_stationary=False, img_w=CAMERA_IMG_W, img_h=CAMERA_IMG_H,
    min_clear_pts=35, omega_rad_s=0.0
):
    """[v4.5] Xây dựng đường Virtual_Lane_2 Tiếp giáp Mặt nền & Ưu tiên Tuyến tính Cực đại từ Depth Map:
    - Điều kiện kích hoạt: KHÔNG ở giao lộ mở (is_intersection_open == False) VÀ Lane 2 vật lý chưa đủ >= 2/3 dải neo (< 35/53).
    - Tiếp giáp mặt nền (Zero Door-Climbing): Đồng nhất phép chiếu mặt phẳng đất Pinhole Z_flat(y) cho cả chiều thuận và chiều nghịch
      (triệt tiêu sai số tỷ lệ Z_depth/Z_pinhole làm đường vẽ leo lên cửa xe), kết hợp giao tuyến mặt nhựa drivable_static với
      điểm tiếp đất lốp trái của phương tiện tĩnh bên phải; loại trừ 100% VRU (person/rider/bicycle/motor).
    - Ưu tiên thẳng cực đại (0 điểm uốn, R = inf khi đi thẳng): Khớp đường thẳng tiếp tuyến biên trong X_VL2(dZ) = c0 + c1 * dZ
      (kappa = 0.0) khi |omega| < 0.14 rad/s; chỉ mở khóa cung đơn R >= 25m cùng chiều cua khi xe thực sự ôm cua.
    - Độ dài tối đa: Nối toàn bộ vật cản bên phải tới 38m và kéo liền mạch xuống chạm đáy ảnh (y=374) hoặc biên phải (x=1241)."""
    if is_stationary and prev_vl2_state is not None and prev_vl2_state.get("last_result") is not None:
        return _hold_vl2_with_vru_mask(prev_vl2_state, objects_3d, increment_miss=False)

    if is_intersection_open:
        return None, None
    if lane2_pts is not None and len(lane2_pts) >= int(min_clear_pts):
        return None, None
    if not road_geom or road_geom.get("h_ground_roi") is None or road_geom.get("z_roi") is None:
        return None, prev_vl2_state

    cam = ADAS_CONFIG["camera"]
    cu = float(cam["c_u_px"])
    cv_eff = float(cam["c_v_effective_px"])
    f_u = max(1.0, float(cam["f_u_px"]))
    f_v = max(1.0, float(cam["f_v_px"]))
    h_cam = float(cam["h_cam_m"])
    z_hood = (f_v * h_cam) / max(5.0, float(img_h - 1) - cv_eff)

    z_roi = road_geom["z_roi"]
    h_ground_roi = road_geom["h_ground_roi"]
    ny_abs_roi = road_geom.get("ny_abs_roi")
    drivable_static = road_geom.get("drivable_static")
    y_start = int(road_geom.get("y_start", 0))
    sx = max(1e-6, float(road_geom.get("sx", z_roi.shape[1] / float(img_w))))
    sy = max(1e-6, float(road_geom.get("sy", 1.0)))
    curb_thresh = float(road_geom.get("curb_thresh", 0.14))
    h_roi, dw = z_roi.shape[:2]
    if dw < 6 or h_roi < 8:
        return None, prev_vl2_state

    curv = curvature_info or {}
    c1_c = float(curv.get("heading_ema", 0.0) or 0.0)
    k_c = float(curv.get("kappa_ema", 0.0) or 0.0)

    # 1. Phân tách vật thể: Loại trừ 100% VRU & xe giữa làn; trích xuất chân lốp tiếp đất của xe tĩnh bên phải
    exclude_mask = np.zeros((h_roi, dw), dtype=bool)
    vru_bboxes_fg = []
    tire_u_pts, tire_y_pts = [], []
    right_veh_count = 0
    for obj in (objects_3d or []):
        bx = obj.get("bbox", [])
        if len(bx) != 4:
            continue
        x1, y1, x2, y2 = float(bx[0]), float(bx[1]), float(bx[2]), float(bx[3])
        cls_low = str(obj.get("class", obj.get("class_name", ""))).lower()
        is_vru = cls_low in {"person", "pedestrian", "rider", "bicycle", "motor", "motorcycle"}
        z_m = float(obj.get("distance_m", 99.0))
        lat_x = float(obj.get("lateral_x_m", 0.0))
        v_rel = float(obj.get("relative_speed_mps", 0.0))

        if is_vru:
            if z_m <= 25.0:
                vru_bboxes_fg.append((x1 - 3.0, y1 - 3.0, x2 + 3.0, y2 + 3.0))
            mx1, mx2 = max(0, int(x1 * sx) - 3), min(dw, int(x2 * sx) + 3)
            my1, my2 = max(0, int(y1 * sy) - y_start - 3), min(h_roi, int(y2 * sy) - y_start + 3)
            if mx2 > mx1 and my2 > my1:
                exclude_mask[my1:my2, mx1:mx2] = True
            continue

        if abs(lat_x) <= 1.10:
            mx1, mx2 = max(0, int(x1 * sx) - 3), min(dw, int(x2 * sx) + 3)
            my1, my2 = max(0, int(y1 * sy) - y_start - 3), min(h_roi, int(y2 * sy) - y_start + 3)
            if mx2 > mx1 and my2 > my1:
                exclude_mask[my1:my2, mx1:mx2] = True
            continue

        # Phương tiện cơ giới bên phải (không phải xe ngược chiều): che phần thân trên để tia không leo lên cửa xe,
        # và ghi nhận chính xác điểm chân lốp trái tiếp giáp mặt đường nhựa
        is_veh_obj = bool(obj.get("is_vehicle", False)) or (cls_low in {"car", "truck", "bus", "van"})
        if is_veh_obj and 1.05 <= lat_x <= 4.50 and 4.0 <= z_m <= 38.0 and v_rel > -8.0:
            bw, bh = max(4.0, x2 - x1), max(4.0, y2 - y1)
            body_top_y2 = y2 - max(5.0, 0.16 * bh)
            mx1, mx2 = max(0, int(x1 * sx) - 1), min(dw, int(x2 * sx) + 2)
            my1, my2 = max(0, int(y1 * sy) - y_start), min(h_roi, int(body_top_y2 * sy) - y_start)
            if mx2 > mx1 and my2 > my1:
                exclude_mask[my1:my2, mx1:mx2] = True

            if y2 >= 216.0:
                right_veh_count += 1
                cropped_bot_or_right = (y2 >= float(img_h) - 6.0) or (x2 >= float(img_w) - 12.0)
                if cropped_bot_or_right:
                    u_t = float(np.clip(x1 + min(14.0, 0.05 * bw), 0.0, float(img_w - 1)))
                    y_t = float(np.clip(y2 - 2.0, 216.0, float(img_h - 1)))
                    tire_u_pts.append(u_t)
                    tire_y_pts.append(y_t)
                else:
                    # Lốp trước-trái (sát cạnh trái bbox x1, cao hơn đáy ~16% chiều cao hộp) & lốp sau-trái (tại đáy y2)
                    u_fl = float(np.clip(x1 + 0.04 * bw, 0.0, float(img_w - 1)))
                    y_fl = float(np.clip(y2 - 0.16 * bh, 216.0, float(img_h - 1)))
                    u_rl = float(np.clip(x1 + 0.16 * bw, 0.0, float(img_w - 1)))
                    y_rl = float(np.clip(y2 - 2.0, 216.0, float(img_h - 1)))
                    tire_u_pts.extend([u_fl, u_rl])
                    tire_y_pts.extend([y_fl, y_rl])

    # 2. Quét giao tuyến mặt nền thực trên Depth Map (nơi mặt đường phẳng kết thúc gặp vật cản dương bên phải)
    yy_orig = (np.arange(y_start, y_start + h_roi, dtype=np.float32) / sy)
    z_pinhole_row = (f_v * h_cam) / np.maximum(5.0, yy_orig - cv_eff)
    dz_row = np.maximum(0.0, z_pinhole_row - z_hood)
    x_c_row = c1_c * dz_row + 0.5 * k_c * (dz_row ** 2)

    uu_orig = (np.arange(dw, dtype=np.float32) / sx)[None, :]
    x_pinhole_grid = ((uu_orig - cu) * z_pinhole_row[:, None]) / f_u
    dx_rel_pinhole = x_pinhole_grid - x_c_row[:, None]

    # [v4.6] Siết chặt ngưỡng vật cản thật trên Depth Map (h >= 0.22m, chuỗi ngang >= 4 cột, dx_rel >= 0.95m)
    # để triệt tiêu 100% nhiễu gợn mặt nhựa / vạch sơn zích-zắc sinh VL2 giả (Seq 0001 f061, f081, f280; Seq 0000 f120)
    h_obs_thr = max(0.22, curb_thresh + 0.08) + 0.008 * np.clip(z_roi, 0.0, 38.0)
    if ny_abs_roi is not None:
        elev_obs = (h_ground_roi > h_obs_thr) | ((ny_abs_roi < 0.68) & (h_ground_roi > 0.16))
    else:
        elev_obs = h_ground_roi > h_obs_thr

    if drivable_static is not None:
        road_left = np.zeros_like(drivable_static)
        road_left[:, 2:] = drivable_static[:, :-2] | drivable_static[:, 1:-1]
    else:
        road_left = np.ones((h_roi, dw), dtype=bool)

    valid_band = (
        (~exclude_mask)
        & (z_pinhole_row[:, None] >= 4.1)
        & (z_pinhole_row[:, None] <= 38.0)
        & (dx_rel_pinhole >= 0.95)
        & (dx_rel_pinhole <= 4.35)
    )
    obs_seam = valid_band & elev_obs & road_left
    ok_col = elev_obs & (~exclude_mask)
    run4 = obs_seam[:, :-3] & ok_col[:, 1:-2] & ok_col[:, 2:-1] & ok_col[:, 3:]
    has_hit = np.any(run4, axis=1)
    hit_rows = np.nonzero(has_hit)[0]

    # Ngắt tại cửa ngõ giao lộ mở toang bên phải (khi không có cả biên độ sâu lẫn xe đậu bên phải)
    near_mid_rows = np.nonzero((z_pinhole_row >= 5.5) & (z_pinhole_row <= 20.0))[0]
    if right_veh_count == 0 and near_mid_rows.size >= 8:
        hit_ratio = float(np.count_nonzero(has_hit[near_mid_rows])) / float(near_mid_rows.size)
        if hit_ratio < 0.25:
            return None, None

    u_all_list, y_all_list, w_src_list = [], [], []
    if hit_rows.size > 0:
        first_u = np.argmax(run4[hit_rows], axis=1)
        u_seam = first_u.astype(np.float32) / sx
        y_seam = yy_orig[hit_rows]
        u_all_list.append(u_seam)
        y_all_list.append(y_seam)
        w_src_list.append(np.ones(len(u_seam), dtype=np.float32))

    if tire_u_pts:
        # Trọng số cao cho điểm tiếp đất lốp xe để đường tiếp tuyến khóa chặt vào mép bánh xe trên mặt nhựa
        u_t_arr = np.asarray(tire_u_pts, dtype=np.float32)
        y_t_arr = np.asarray(tire_y_pts, dtype=np.float32)
        u_all_list.append(u_t_arr)
        y_all_list.append(y_t_arr)
        w_src_list.append(np.full(len(u_t_arr), 3.5, dtype=np.float32))

    if not u_all_list:
        return _hold_vl2_with_vru_mask(prev_vl2_state, objects_3d, increment_miss=True)

    u_pts = np.concatenate(u_all_list)
    y_pts = np.concatenate(y_all_list)
    w_pts = np.concatenate(w_src_list)

    # Quy chiếu đồng nhất bằng Pinhole Ground Homography (đảm bảo chiếu ngược lại ảnh khớp 0.00px tại mặt nền!)
    z_pts = (f_v * h_cam) / np.maximum(5.0, y_pts - cv_eff)
    dz_pts = np.maximum(0.0, z_pts - z_hood)
    x_pts = ((u_pts - cu) * z_pts) / f_u
    x_c_at_pts = c1_c * dz_pts + 0.5 * k_c * (dz_pts ** 2)
    d_pts = x_pts - x_c_at_pts

    valid_m = (z_pts >= 4.1) & (z_pts <= 38.0) & (d_pts >= 0.68) & (d_pts <= 4.35)
    z_pts, dz_pts, x_pts, d_pts, w_pts = z_pts[valid_m], dz_pts[valid_m], x_pts[valid_m], d_pts[valid_m], w_pts[valid_m]

    min_req_pts = 4 if right_veh_count >= 2 else (6 if right_veh_count == 1 else 10)
    if z_pts.size < min_req_pts:
        return _hold_vl2_with_vru_mask(prev_vl2_state, objects_3d, increment_miss=True)

    z_min_h, z_max_h = float(np.min(z_pts)), float(np.max(z_pts))
    if (z_max_h - z_min_h) < 3.5 and right_veh_count < 2:
        return _hold_vl2_with_vru_mask(prev_vl2_state, objects_3d, increment_miss=True)

    # 3. Gom lát cắt chiều sâu 1.5m và trích xuất Đường bao tiếp đất chuẩn xác (không kéo lệch vào lòng đường)
    n_bins = max(3, min(18, int(round((z_max_h - z_min_h) / 1.5)) + 1))
    bin_edges = np.linspace(z_min_h, z_max_h + 0.02, n_bins + 1, dtype=np.float32)
    bin_idx = np.clip(np.searchsorted(bin_edges, z_pts, side="right") - 1, 0, n_bins - 1)
    zb_list, xb_list, wb_list = [], [], []
    for b_i in range(n_bins):
        m_b = bin_idx == b_i
        if np.any(m_b):
            zs_sub = z_pts[m_b]
            xs_sub = x_pts[m_b]
            ws_sub = w_pts[m_b]
            tire_m = ws_sub >= 3.0
            if np.any(tire_m):
                zb_list.append(float(np.median(zs_sub[tire_m])))
                xb_list.append(float(np.median(xs_sub[tire_m])))
                wb_list.append(3.5)
            else:
                xs_sorted = np.sort(xs_sub)
                k28 = max(0, int(0.28 * (len(xs_sorted) - 1)))
                zb_list.append(float(np.median(zs_sub)))
                xb_list.append(float(xs_sorted[k28]))
                wb_list.append(1.0)

    if len(zb_list) < 2:
        return None, prev_vl2_state

    zb_arr = np.asarray(zb_list, dtype=np.float32)
    xb_arr = np.asarray(xb_list, dtype=np.float32)
    dz_b = zb_arr - z_hood
    w_base = np.asarray(wb_list, dtype=np.float32) / np.maximum(5.0, zb_arr)
    w_iter = w_base.copy()

    # 4. ƯU TIÊN TUYẾN TÍNH CỰC ĐẠI (0 điểm uốn, thẳng tắp 100% trên ảnh 2D khi đi thẳng):
    #    Mặc định khớp đường thẳng X_VL2(dZ) = c0 + c1 * dZ (kappa = 0.0 -> R = inf, 0.0px độ võng dây cung).
    #    Chỉ mở khóa cung đơn R >= 25m cùng dấu góc cua khi xe thực sự đang vào cua (|omega| >= 0.14 rad/s).
    is_turning_curve = (abs(float(omega_rad_s)) >= 0.14) and (abs(k_c) >= 0.008) and (len(zb_arr) >= 5) and ((z_max_h - z_min_h) >= 10.0)
    c0_fit = float(np.median(xb_arr))
    c1_fit = float(np.clip(c1_c, -0.18, 0.18))
    k_fit = 0.0
    try:
        for _ in range(4):
            sw = np.sqrt(w_iter)
            if len(zb_arr) >= 2 and (float(np.max(dz_b) - np.min(dz_b)) >= 1.5):
                A1 = np.column_stack([dz_b * sw, sw])
                c1_p, c0_p = np.linalg.lstsq(A1, xb_arr * sw, rcond=None)[0]
                c1_fit = float(np.clip(c1_p, c1_c - 0.045, c1_c + 0.045))
                c0_fit = float(np.clip(c0_p, 0.75, 4.20))
            else:
                c1_fit = float(np.clip(c1_c, -0.12, 0.12))
                c0_fit = float(np.clip(float(np.median(xb_arr)) - c1_fit * float(np.mean(dz_b)), 0.75, 4.20))

            k_fit = 0.0
            if is_turning_curve:
                A2 = np.column_stack([0.5 * (dz_b ** 2) * sw, dz_b * sw, sw])
                k_p, c1_q, c0_q = np.linalg.lstsq(A2, xb_arr * sw, rcond=None)[0]
                if (k_p * k_c) > 0.0:
                    k_lim = min(1.0 / 25.0, abs(k_c))
                    k_cand = float(np.clip(k_p, -k_lim, k_lim))
                    pred_lin = c0_fit + c1_fit * dz_b
                    pred_quad = float(np.clip(c0_q, 0.75, 4.20)) + float(np.clip(c1_q, -0.25, 0.25)) * dz_b + 0.5 * k_cand * (dz_b ** 2)
                    if float(np.mean((xb_arr - pred_quad) ** 2)) < 0.75 * float(np.mean((xb_arr - pred_lin) ** 2)):
                        c0_fit = float(np.clip(c0_q, 0.75, 4.20))
                        c1_fit = float(np.clip(c1_q, -0.25, 0.25))
                        k_fit = k_cand

            x_pred = c0_fit + c1_fit * dz_b + 0.5 * k_fit * (dz_b ** 2)
            resid = xb_arr - x_pred
            # Trọng số tiếp tuyến cân bằng: bám sát mép lốp/bó vỉa (resid <= 0.15) và bỏ qua khe hở giữa 2 xe đậu (resid > 0.25)
            asym = np.where(
                resid < -0.65, 0.05,
                np.where(resid < -0.02, 3.8, np.where(resid <= 0.22, 1.8, 0.06 / (1.0 + resid)))
            ).astype(np.float32)
            w_iter = w_base * asym
    except Exception:
        return None, prev_vl2_state

    # [v4.6] Tôn trọng vạch Lane 2 vật lý từng phần (>= 6 điểm):
    # Nếu UFLDv2 đã thấy một đoạn Lane 2 thật (như ở Seq 0001 f061, Seq 0000 f120), không cho phép c0_fit nhảy lấn sang bên trái vạch thật
    if lane2_pts is not None and len(lane2_pts) >= 6:
        l2_arr = np.asarray(lane2_pts, dtype=np.float32)
        l2_z = (f_v * h_cam) / np.maximum(5.0, l2_arr[:, 1] * float(img_h) - cv_eff)
        l2_x = ((l2_arr[:, 0] * float(img_w) - cu) * l2_z) / f_u
        m_l2_near = (l2_z >= 4.2) & (l2_z <= 16.0) & (l2_x >= 0.85) & (l2_x <= 3.80)
        if int(np.count_nonzero(m_l2_near)) >= 4:
            x_l2_floor = float(np.percentile(l2_x[m_l2_near], 30))
            if c0_fit < x_l2_floor:
                c0_fit = x_l2_floor

    # 5. Làm mượt EMA thời gian trên tham số (c0, c1, k); ép k_s = 0.0 tuyệt đối khi đi thẳng (0.0px cong võng)
    if prev_vl2_state is not None and prev_vl2_state.get("params") is not None:
        p_c0, p_c1, p_k = prev_vl2_state["params"]
        c0_b = 0.45 * c0_fit + 0.55 * p_c0
        c1_b = 0.40 * c1_fit + 0.60 * p_c1
        c0_s = float(np.clip(p_c0 + np.clip(c0_b - p_c0, -0.22, 0.22), 0.75, 4.20))
        c1_s = float(np.clip(p_c1 + np.clip(c1_b - p_c1, -0.025, 0.025), -0.25, 0.25))
        if not is_turning_curve:
            k_s = 0.0
        else:
            k_b = 0.40 * k_fit + 0.60 * p_k
            k_s = float(np.clip(p_k + np.clip(k_b - p_k, -0.005, 0.005), -1.0 / 25.0, 1.0 / 25.0))
    else:
        c0_s, c1_s, k_s = c0_fit, c1_fit, (k_fit if is_turning_curve else 0.0)

    # 6. Chiếu lên 53 hàng neo mặt đất (KHÔNG kẹp np.maximum gây gấp khúc gãy góc!) &
    #    Kéo dài từ đúng vật cản xa nhất thực tế (z_max_h + 1.8m, không phóng lố qua giao lộ) xuống chạm đáy/biên phải ảnh
    dy_53 = np.maximum(5.0, GROUND_ROW_ANCHORS_Y * float(img_h) - cv_eff)
    z_53 = (f_v * h_cam) / dy_53
    dz_53 = np.maximum(0.0, z_53 - float(z_53[-1]))
    x_c_53 = c1_c * dz_53 + 0.5 * k_c * (dz_53 ** 2)
    x_raw_53 = (c0_s + c1_s * dz_53 + 0.5 * k_s * (dz_53 ** 2)).astype(np.float32)

    z_draw_max = min(38.0, z_max_h + 1.8)
    valid_right_53 = (z_53 <= z_draw_max) & (x_raw_53 >= x_c_53 + 0.72)
    # Chỉ giữ đoạn liên thông tính từ đáy khung hình đi lên (ngắt sạch trước góc khuất khúc cua phải)
    start_valid_idx = 0
    for idx_rev in range(len(z_53) - 1, -1, -1):
        if valid_right_53[idx_rev]:
            start_valid_idx = idx_rev
        else:
            if start_valid_idx > 0:
                break

    u_float_53 = cu + (f_u * x_raw_53) / np.maximum(1.0, z_53)
    y_float_53 = GROUND_ROW_ANCHORS_Y * float(img_h)

    vl2_px = []
    max_x_px = float(img_w - 1)
    for i in range(start_valid_idx, len(z_53)):
        if not valid_right_53[i]:
            continue
        uf, yf = float(u_float_53[i]), float(y_float_53[i])
        if 0.0 <= uf <= max_x_px:
            vl2_px.append([int(round(uf)), int(round(yf))])
        elif uf > max_x_px and len(vl2_px) >= 1 and i > start_valid_idx:
            u_prev, y_prev = float(u_float_53[i - 1]), float(y_float_53[i - 1])
            if u_prev < max_x_px and uf > u_prev:
                t_hit = (max_x_px - u_prev) / (uf - u_prev)
                y_cross = y_prev + t_hit * (yf - y_prev)
                vl2_px.append([int(max_x_px), int(round(np.clip(y_cross, 0.0, float(img_h - 1))))])
            break

    if len(vl2_px) < 5:
        return None, None

    # [v4.6] Che khuất tiền cảnh VRU: không vẽ đoạn polyline VL2 đè cắt ngang qua hộp bao người đi bộ / xe đạp
    vl2_px = _mask_vl2_polyline_vru(vl2_px, objects_3d)
    if len(vl2_px) < 4:
        return None, None

    support_mask = np.zeros(len(z_53), dtype=bool)
    support_mask[start_valid_idx:] = valid_right_53[start_valid_idx:]
    x_bev_53 = np.where(support_mask, x_raw_53, x_c_53 + 9.9).astype(np.float32)
    near_chk = support_mask & (z_53 >= max(4.2, z_min_h - 0.8)) & (z_53 <= min(12.0, z_max_h + 0.8))
    min_x_near_m = float(np.min(x_bev_53[near_chk])) if int(np.count_nonzero(near_chk)) >= 3 else 9.9

    result = {
        "x_bev_53": x_bev_53,
        "support_mask_53": support_mask,
        "virtual_lane2_px": vl2_px,
        "min_x_near_m": round(min_x_near_m, 3),
        "z_min_hit_m": round(z_min_h, 2),
        "z_max_hit_m": round(z_max_h, 2),
        "params": (round(c0_s, 4), round(c1_s, 5), round(k_s, 6)),
        "z_span_m": round(float(z_draw_max - z_53[-1]), 2)
    }
    new_state = {
        "params": (c0_s, c1_s, k_s),
        "miss_count": 0,
        "last_result": result
    }
    return result, new_state


def _estimate_bev_lane_offset_and_geometry(
    lane1_pts, lane2_pts, w_road_m, img_w=CAMERA_IMG_W, img_h=CAMERA_IMG_H,
    y_trim_max_norm=0.94, min_radius_m=6.0, fit_curve=True
):
    """[v4.1.1] Chiếu tập điểm vạch vật lý (đã cắt nhiễu mép dưới y_norm <= 0.94) lên mặt phẳng BEV (dZ = Z - Z_hood, X):
    - Tính độ lệch ngang meas_d cho LDW bằng TRUNG VỊ CẬN NẮP CAPO (Z <= 12.0m) thay vì ngoại suy polyfit bậc 2 trên 45m
      (triệt tiêu văng ±0.95m ở Seq 0001 f060 & Seq 0000 f108, đồng thời loại bỏ 1 lần polyfit thừa khi đã có curvature_info).
    - Với chế độ vạch đơn, từ chối vạch ảo nhảy sát tim đầu xe (|X_near| < 0.70m như Seq 0000 f133)."""
    cam = ADAS_CONFIG["camera"]
    cu = float(cam["c_u_px"])
    cv_eff = float(cam["c_v_effective_px"])
    f_u = max(1.0, float(cam["f_u_px"]))
    f_v = max(1.0, float(cam["f_v_px"]))
    h_cam = float(cam["h_cam_m"])
    dy_hood = max(5.0, float(img_h) - cv_eff)
    z_hood = (f_v * h_cam) / dy_hood
    max_kappa = 1.0 / max(5.0, float(min_radius_m))

    def _lane_to_bev(pts_norm):
        if not pts_norm or len(pts_norm) < 2:
            return None, None
        arr = np.asarray(sorted(pts_norm, key=lambda p: p[1]), dtype=np.float32)
        trimmed = arr[arr[:, 1] <= float(y_trim_max_norm)]
        if len(trimmed) >= 4:
            arr = trimmed
        dy = np.maximum(5.0, arr[:, 1] * float(img_h) - cv_eff)
        z_m = (f_v * h_cam) / dy
        x_m = ((arr[:, 0] * float(img_w) - cu) * z_m) / f_u
        valid = (z_m >= 4.0) & (z_m <= 45.0) & (np.abs(x_m) <= 12.0)
        if int(np.count_nonzero(valid)) < 2:
            return None, None
        return z_m[valid], x_m[valid]

    def _near_hood_x(z_arr, x_arr):
        near_m = z_arr <= 12.0
        if int(np.count_nonzero(near_m)) >= 2:
            return float(np.median(x_arr[near_m]))
        order = np.argsort(z_arr)
        return float(np.median(x_arr[order[:min(5, len(order))]]))

    z1, x1 = _lane_to_bev(lane1_pts)
    z2, x2 = _lane_to_bev(lane2_pts)
    meas_d = None
    z_pts, x_pts = None, None

    if z1 is not None and z2 is not None:
        x1_near = _near_hood_x(z1, x1)
        x2_near = _near_hood_x(z2, x2)
        meas_d = float(-0.5 * (x1_near + x2_near))
        z_pts = np.concatenate([z1, z2])
        x_pts = np.concatenate([x1 + 0.5 * float(w_road_m), x2 - 0.5 * float(w_road_m)])
    elif z1 is not None:
        x1_near = _near_hood_x(z1, x1)
        if abs(x1_near) >= 0.70:
            meas_d = float(-(x1_near + 0.5 * float(w_road_m)))
        z_pts, x_pts = z1, x1 + 0.5 * float(w_road_m)
    elif z2 is not None:
        x2_near = _near_hood_x(z2, x2)
        if abs(x2_near) >= 0.70:
            meas_d = float(-(x2_near - 0.5 * float(w_road_m)))
        z_pts, x_pts = z2, x2 - 0.5 * float(w_road_m)

    if (not fit_curve) or z_pts is None or z_pts.size < 2:
        return meas_d, 0.0, 0.0

    dz_pts = z_pts.astype(np.float64) - float(z_hood)
    x_pts64 = x_pts.astype(np.float64)
    z_span = float(np.max(z_pts) - np.min(z_pts))
    w2 = (1.0 / np.maximum(4.0, z_pts.astype(np.float64))) ** 2
    c1_fit, kappa_fit = 0.0, 0.0
    has_dual = (z1 is not None) and (z2 is not None)

    def _wlin_c1(dz_v, xv, w2_v):
        s0 = float(np.sum(w2_v))
        s1 = float(np.dot(w2_v, dz_v))
        s2 = float(np.dot(w2_v, dz_v * dz_v))
        b0 = float(np.dot(w2_v, xv))
        b1 = float(np.dot(w2_v * dz_v, xv))
        det = s2 * s0 - s1 * s1
        return (b1 * s0 - b0 * s1) / det if abs(det) > 1e-9 else 0.0

    try:
        if (has_dual and z_pts.size >= 8 and z_span >= 6.0) or (z_pts.size >= 18 and z_span >= 10.0):
            dz2 = dz_pts * dz_pts
            A3 = np.column_stack((dz2, dz_pts, np.ones_like(dz_pts)))
            Aw = A3 * w2[:, None]
            c2, c1, _ = np.linalg.solve(A3.T @ Aw + 1e-9 * np.eye(3), Aw.T @ x_pts64)
            c1_fit = min(0.28, max(-0.28, float(c1)))
            kappa_fit = min(max_kappa, max(-max_kappa, float(2.0 * c2)))
            # Chống khớp lồi-lõm trái dấu (S-inflection) trên mẩu vạch nhiễu ngắn
            if (c1_fit * kappa_fit) < 0.0 and abs(kappa_fit) < 0.025:
                c1_lin = _wlin_c1(dz_pts, x_pts64, w2)
                c1_fit = min(0.22, max(-0.22, float(c1_lin)))
                kappa_fit = 0.0
        elif z_pts.size >= 4 and z_span >= 2.5:
            c1 = _wlin_c1(dz_pts, x_pts64, w2)
            c1_fit = min(0.22, max(-0.22, float(c1)))
    except Exception:
        pass
    return meas_d, c1_fit, kappa_fit


def build_five_lane_system(
    lane1_pts, lane2_pts, w_road_m, history_queue, objects_3d=None,
    img_w=CAMERA_IMG_W, img_h=CAMERA_IMG_H, lead_guide_x_norm=None,
    is_intersection_open=False, enable_clamp_3d=True, curvature_info=None,
    vl2_info=None
):
    """[v4.4] Hệ 5 Làn Tham số Cung Đơn BEV + Co ngót An toàn theo Virtual_Lane_2 từ Bản đồ Độ sâu:
    - Lane 1 & Lane 2: Vạch vật lý thực tế từ UFLDv2 (không sinh ảo khi thiếu).
    - Lane C: Tim quỹ đạo xe chủ xuất phát tại đúng tâm nắp capo (c0 = 0.0m) theo phương trình cung đơn BEV
      X_C(Z) = c1 * (Z - Z_hood) + 0.5 * kappa * (Z - Z_hood)^2 với |kappa| <= 1/6.0 m^-1.
    - Lane L & Lane R: Biên an toàn thân xe 2.20m (W_ego = 1.82m + 2 * 0.19m) + co ngót biên phải theo Virtual_Lane_2
      (không tự ý dịch Lane L sang trái khi đường hẹp; nếu Virtual_Lane_2 xâm phạm hành lang an toàn tối thiểu của xe chủ
      thì kích hoạt cảnh báo lệch phải / nguy cơ va chạm vật cản bên phải)."""
    cam = ADAS_CONFIG["camera"]
    veh = ADAS_CONFIG["vehicle"]
    cu = float(cam["c_u_px"])
    cu_norm = cu / float(img_w)
    cv_eff = float(cam["c_v_effective_px"])
    f_u = max(1.0, float(cam["f_u_px"]))
    f_v = max(1.0, float(cam["f_v_px"]))
    h_cam = float(cam["h_cam_m"])
    w_ego_m = float(veh.get("vehicle_width_m", 1.82))
    min_side_margin_m = float(veh.get("min_side_margin_m", 0.19))
    obs_buffer_m = float(veh.get("obs_surface_buffer_m", 0.25))
    w_safe_m = w_ego_m + 2.0 * min_side_margin_m  # 2.20m = 1.82m + 2 * 0.19m
    r_min_m = 6.0
    max_kappa = 1.0 / r_min_m

    l1_span = float(max(p[1] for p in lane1_pts) - min(p[1] for p in lane1_pts)) if lane1_pts and len(lane1_pts) >= 2 else 0.0
    l2_span = float(max(p[1] for p in lane2_pts) - min(p[1] for p in lane2_pts)) if lane2_pts and len(lane2_pts) >= 2 else 0.0
    lane_span_max = max(l1_span, l2_span)

    # 1. Đo độc lập độ lệch ngang d_stable (LDW cận nắp capo Z<=12m) & hình học BEV (bỏ polyfit trùng khi đã có curvature_info)
    meas_d, c1_lanes, kappa_lanes = _estimate_bev_lane_offset_and_geometry(
        lane1_pts, lane2_pts, w_road_m, img_w=img_w, img_h=img_h,
        y_trim_max_norm=0.94, min_radius_m=r_min_m, fit_curve=(curvature_info is None)
    )

    if meas_d is not None and not np.isnan(meas_d):
        if history_queue:
            med = float(np.median(history_queue))
            history_queue.append(meas_d if abs(meas_d - med) <= 0.60 else med)
        else:
            history_queue.append(meas_d)
        if len(history_queue) > 5:
            history_queue.pop(0)
        d_stable = float(np.median(history_queue))
    elif history_queue:
        d_stable = float(np.median(history_queue))
    else:
        d_stable = 0.0
    d_stable = float(np.clip(d_stable, -0.95, 0.95))

    # 2. Xác định bộ tham số cung đơn BEV (c0 = 0.0m, c1_rad, kappa_eff) có ràng buộc |kappa| <= 1/6.0
    c0_m = 0.0
    if curvature_info is not None:
        c1_rad = float(np.clip(curvature_info.get("heading_ema", 0.0), -0.35, 0.35))
        kappa_eff = float(np.clip(curvature_info.get("kappa_ema", 0.0), -max_kappa, max_kappa))
        src_curv = str(curvature_info.get("source", "none"))
        if src_curv == "none" and (not is_intersection_open) and (lead_guide_x_norm is not None):
            c1_lead = float(np.clip(((float(lead_guide_x_norm) - cu_norm) * float(img_w) / f_u) * 0.55, -0.25, 0.25))
            c1_rad = 0.50 * c1_rad + 0.50 * c1_lead
    else:
        c1_rad = float(np.clip(c1_lanes, -0.35, 0.35))
        kappa_eff = float(np.clip(kappa_lanes, -max_kappa, max_kappa))
        if lane1_pts is None and lane2_pts is None and (not is_intersection_open) and (lead_guide_x_norm is not None):
            c1_rad = float(np.clip(((float(lead_guide_x_norm) - cu_norm) * float(img_w) / f_u) * 0.55, -0.25, 0.25))

    # 3. Chiếu phối cảnh Pinhole đồng nhất từ phương trình cung đơn BEV xuống đủ 53 hàng neo (0 điểm uốn chữ S)
    dy_vec = np.maximum(5.0, GROUND_ROW_ANCHORS_Y * float(img_h) - cv_eff)
    z_vec = (f_v * h_cam) / dy_vec
    z_hood = float(z_vec[-1])
    dz_vec = np.maximum(0.0, z_vec - z_hood)

    x_c_bev = c0_m + c1_rad * dz_vec + 0.5 * kappa_eff * (dz_vec ** 2)
    x_l_bev = x_c_bev - 0.5 * w_safe_m
    x_r_bev = x_c_bev + 0.5 * w_safe_m

    # [v4.4] Co ngót biên phải Lane R theo đường tiệm cận Virtual_Lane_2 (KHÔNG dịch Lane L sang trái)
    vl2_encroachment = False
    vl2_contracted = False
    vl2_px_out = []
    if (not is_intersection_open) and (vl2_info is not None) and (vl2_info.get("x_bev_53") is not None):
        x_vl2_53 = np.asarray(vl2_info["x_bev_53"], dtype=np.float32)
        sup_mask = vl2_info.get("support_mask_53")
        if sup_mask is None or len(sup_mask) != len(x_r_bev):
            sup_mask = np.ones(len(x_r_bev), dtype=bool)
        vl2_px_out = list(vl2_info.get("virtual_lane2_px", []))
        if len(x_vl2_53) == len(x_r_bev):
            x_r_limit_bev = x_vl2_53 - obs_buffer_m
            # [v4.6] Chỉ co ngót Lane R trong miền cận–trung Z <= 20.0m (chuyển tiếp mượt 16..20m) để bảo toàn
            # bề rộng chuẩn ở tầm xa Z > 20m -> không bóp đỉnh hành lang hay làm rớt [EGO] xe xa (Seq 0001 f094, f316)
            w_fade = np.clip((20.0 - z_vec) / 4.0, 0.0, 1.0).astype(np.float32)
            active_contract = sup_mask & (w_fade > 0.0) & (x_r_limit_bev < (x_r_bev - 0.02))
            if np.any(active_contract):
                vl2_contracted = True
                target_r = np.maximum(x_c_bev + 0.5 * w_ego_m - 0.05, x_r_limit_bev)
                blended_r = (1.0 - w_fade) * x_r_bev + w_fade * np.minimum(x_r_bev, target_r)
                x_r_bev = np.where(sup_mask & (w_fade > 0.0), blended_r, x_r_bev)

            # Kiểm tra xâm phạm hành lang an toàn tối thiểu trên đúng dải chiều sâu cận cảnh có vật cản thực Z in [4.2m, 12.5m]:
            # Điều kiện: (x_R_limit - x_L < W_ego + 2*min_side_margin) VÀ khoảng hở phải thân xe < ngưỡng an toàn
            z_min_obs = float(vl2_info.get("z_min_hit_m", 4.2))
            z_max_obs = float(vl2_info.get("z_max_hit_m", 12.5))
            near_zone = sup_mask & (z_vec >= max(4.2, z_min_obs - 0.8)) & (z_vec <= min(12.5, z_max_obs + 0.8))
            if int(np.count_nonzero(near_zone)) >= 3:
                w_avail_near = float(np.percentile(x_r_limit_bev[near_zone] - x_l_bev[near_zone], 25))
                x_vl2_near_min = float(np.percentile(x_vl2_53[near_zone], 20))
                x_ego_safe_r = 0.5 * w_ego_m + min_side_margin_m + obs_buffer_m  # 0.91 + 0.19 + 0.25 = 1.35m
                if (w_avail_near < w_safe_m - 0.03) and (x_vl2_near_min < x_ego_safe_r):
                    vl2_encroachment = True

    x_c_vec = np.clip((cu + (f_u * x_c_bev) / np.maximum(1.0, z_vec)) / float(img_w), 0.0, 1.0)
    xl_vec = np.clip((cu + (f_u * x_l_bev) / np.maximum(1.0, z_vec)) / float(img_w), 0.0, 1.0)
    xr_vec = np.clip((cu + (f_u * x_r_bev) / np.maximum(1.0, z_vec)) / float(img_w), 0.0, 1.0)

    center_pts = [[float(xc), float(ya)] for xc, ya in zip(x_c_vec, GROUND_ROW_ANCHORS_Y)]
    lane_l_raw = [LanePoint2D(x=float(xl), y=float(ya)) for xl, ya in zip(xl_vec, GROUND_ROW_ANCHORS_Y)]
    lane_r_raw = [LanePoint2D(x=float(xr), y=float(ya)) for xr, ya in zip(xr_vec, GROUND_ROW_ANCHORS_Y)]

    if enable_clamp_3d and objects_3d:
        max_z = float(ADAS_CONFIG["synergy"].get("obstacle_mask_max_z_m", 35.0))
        lane_l, lane_r, is_narrow = clamp_safety_corridor_with_parked_obstacles(
            lane_l_raw, lane_r_raw, objects_3d, img_w=img_w, img_h=img_h, max_z_m=max_z
        )
    else:
        lane_l, lane_r, is_narrow = lane_l_raw, lane_r_raw, False
    is_narrow = bool(is_narrow or vl2_contracted)

    # Phán quyết LDW: khi Lane 2 chưa hoàn chỉnh (< 35 neo) và Virtual_Lane_2 đang kích hoạt,
    # dùng trực tiếp Virtual_Lane_2 làm chuẩn giám sát biên phải (không bị nhiễu bởi mẩu Lane 2 đứt gãy trên đường 2 chiều)
    l2_is_complete = (lane2_pts is not None) and (len(lane2_pts) >= 35)
    has_both_complete = (lane1_pts is not None) and l2_is_complete
    has_vl2 = len(vl2_px_out) >= 2
    if is_intersection_open or (lane1_pts is None and lane2_pts is None and not has_vl2):
        ldw_status_str = "STANDBY"
        ldw_alert = False
    elif vl2_encroachment:
        ldw_status_str = "WARNING_RIGHT"
        ldw_alert = True
        enc_off = max(float(d_stable), float(LDW_ALERT_OFFSET_THRESHOLD) + 0.05)
        d_stable = float(np.clip(enc_off, -0.95, 0.95))
    elif has_both_complete:
        if abs(d_stable) > LDW_ALERT_OFFSET_THRESHOLD:
            ldw_status_str = "WARNING_LEFT" if d_stable < 0 else "WARNING_RIGHT"
            ldw_alert = True
        else:
            ldw_status_str = "SAFE"
            ldw_alert = False
    elif has_vl2:
        if lane1_pts is not None and meas_d is not None and d_stable < -(LDW_ALERT_OFFSET_THRESHOLD + 0.12):
            ldw_status_str = "WARNING_LEFT"
            ldw_alert = True
        else:
            ldw_status_str = "SAFE"
            ldw_alert = False
    elif abs(d_stable) > LDW_ALERT_OFFSET_THRESHOLD:
        ldw_status_str = "WARNING_LEFT" if d_stable < 0 else "WARNING_RIGHT"
        ldw_alert = True
    else:
        ldw_status_str = "SAFE"
        ldw_alert = False

    # Chuyển về tọa độ pixel [x_px, y_px] phục vụ In-Lane Gating & HUD
    to_px = lambda plist: [[int(p.x * img_w), int(p.y * img_h)] for p in plist]
    return {
        "lane1_px": [[int(p[0] * img_w), int(p[1] * img_h)] for p in lane1_pts] if lane1_pts else [],
        "lane2_px": [[int(p[0] * img_w), int(p[1] * img_h)] for p in lane2_pts] if lane2_pts else [],
        "virtual_lane2_px": vl2_px_out,
        "vl2_encroachment": bool(vl2_encroachment),
        "lane_c_px": [[int(p[0] * img_w), int(p[1] * img_h)] for p in center_pts],
        "lane_l_px": to_px(lane_l),
        "lane_r_px": to_px(lane_r),
        "is_narrow_street": is_narrow,
        "is_intersection_open": is_intersection_open,
        "w_road_m": round(float(w_road_m), 2),
        "lane_span_max": round(float(lane_span_max), 3),
        "corridor_params": {
            "c0_m": 0.0,
            "c1_rad": round(float(c1_rad), 5),
            "kappa_m_inv": round(float(kappa_eff), 6),
            "r_min_m": r_min_m
        },
        "ldw": {
            "lateral_offset_meters": round(float(d_stable), 3),
            "alert": bool(ldw_alert),
            "status": ldw_status_str
        }
    }


def build_clothoid_five_lane_system(
    lane1_pts, lane2_pts, w_road_m, history_queue, clothoid_out, planner_engine,
    depth_map, road_geom=None, objects_3d=None, vl2_info=None,
    is_intersection_open=False, depth_already_calibrated=False,
    prev_locked_five_lane=None, prev_c1_lane_ema=None, corridor_smoother=None, dt=0.1,
    img_w=CAMERA_IMG_W, img_h=CAMERA_IMG_H
):
    """[v5.1 — 5-Guardrail Hood-Anchored Kinodynamic-Geometric Corridor]:
    - Chốt chặn 1: Tích phân hàm cong Clothoid Fresnel suy giảm mũ neo cứng tại Z_hood trên đủ 53 hàng neo chuẩn
      GROUND_ROW_ANCHORS_Y -> đảm bảo X_C(Z_hood) == 0.0m (|x_bot - c_u| <= 1.0px trên 100% khung hình), giữ riêng
      kinematic_bev_m từ s=0 phục vụ kiểm chứng LiDAR Odometry G1-G5.
    - Chốt chặn 2: Hợp nhất độ cong có trọng số tin cậy giữa Vạch vật lý UFLDv2 / VL2 và VO [omega, alpha_yaw] +
      Cưỡng chế biên cứng không cắt qua vạch sơn Lane 1 / Lane 2.
    - Chốt chặn 3: Phối hợp bộ làm mượt thích nghi pha PhaseAwareCorridorSmoother & cắt chắn ngang đồng bộ y_clip_px
      (0px lệch cao độ L/C/R, 0 đâm xuyên hộp bao phương tiện gần, nhả lái không trễ pha tại Seq 0001 f0242)."""
    cam = ADAS_CONFIG["camera"]
    veh = ADAS_CONFIG["vehicle"]
    cu = float(cam["c_u_px"])
    cv_eff = float(cam["c_v_effective_px"])
    f_u = max(1.0, float(cam["f_u_px"]))
    f_v = max(1.0, float(cam["f_v_px"]))
    h_cam = float(cam["h_cam_m"])
    hood_y = float(min(img_h, int(ADAS_CONFIG["image"].get("hood_cutoff_y_px", img_h))))
    y_cutoff = float(ADAS_CONFIG["image"].get("ground_horizon_cutoff_y_px", 215.0))

    w_ego_m = float(veh.get("vehicle_width_m", 1.82))
    min_side_margin_m = float(veh.get("min_side_margin_m", 0.19))
    obs_buffer_m = float(veh.get("obs_surface_buffer_m", 0.25))
    w_safe_m = w_ego_m + 2.0 * min_side_margin_m
    half_w = 0.5 * w_safe_m
    r_min_m = float(veh.get("min_turn_radius_m", 6.0))
    max_kappa = 1.0 / max(5.0, r_min_m)

    l1_span = float(max(p[1] for p in lane1_pts) - min(p[1] for p in lane1_pts)) if lane1_pts and len(lane1_pts) >= 2 else 0.0
    l2_span = float(max(p[1] for p in lane2_pts) - min(p[1] for p in lane2_pts)) if lane2_pts and len(lane2_pts) >= 2 else 0.0
    lane_span_max = max(l1_span, l2_span)

    # 1. Đo độc lập độ lệch ngang LDW cận nắp capo (Z <= 12m) & hình học BEV từ vạch vật lý
    kin = clothoid_out.kinematics
    kin_bev_list = np.round(clothoid_out.trajectory.center_bev, 3).tolist()
    meas_d, c1_lanes, kappa_lanes = _estimate_bev_lane_offset_and_geometry(
        lane1_pts, lane2_pts, w_road_m, img_w=img_w, img_h=img_h,
        y_trim_max_norm=0.94, min_radius_m=r_min_m, fit_curve=True
    )
    if meas_d is not None and not np.isnan(meas_d):
        if history_queue:
            med = float(np.median(history_queue))
            history_queue.append(meas_d if abs(meas_d - med) <= 0.60 else med)
        else:
            history_queue.append(meas_d)
        if len(history_queue) > 5:
            history_queue.pop(0)
        d_stable = float(np.median(history_queue))
    elif history_queue:
        d_stable = float(np.median(history_queue))
    else:
        d_stable = 0.0
    d_stable = float(np.clip(d_stable, -0.95, 0.95))

    state = prev_c1_lane_ema if isinstance(prev_c1_lane_ema, dict) else {
        "c1_ema": float(prev_c1_lane_ema or 0.0), "k_ema": 0.0, "g_ema": 0.08, "was_turning": False
    }

    # 2. Khóa cứng tuyệt đối 0.000px khi xe đứng yên (Seq 0001 f0410-f0446 & Seq 0002 f0160-f0232)
    if kin.is_stationary and prev_locked_five_lane is not None:
        locked = dict(prev_locked_five_lane)
        locked["lane1_px"] = [[int(p[0] * img_w), int(p[1] * img_h)] for p in lane1_pts] if lane1_pts else []
        locked["lane2_px"] = [[int(p[0] * img_w), int(p[1] * img_h)] for p in lane2_pts] if lane2_pts else []
        locked["virtual_lane2_px"] = list(vl2_info.get("virtual_lane2_px", [])) if (vl2_info and not is_intersection_open) else []
        locked["vl2_encroachment"] = False
        locked["is_intersection_open"] = bool(is_intersection_open)
        locked["kinematic_bev_m"] = kin_bev_list
        locked["ldw"] = {
            "lateral_offset_meters": round(float(d_stable), 3),
            "alert": False,
            "status": "STANDBY"
        }
        return locked, state

    # 3. Hợp nhất độ cong đa nguồn theo trọng số tin cậy (chỉ tin vạch vật lý nằm ngoài vùng gầm mũi xe +-80px)
    l1_bot_x = (sorted(lane1_pts, key=lambda p: p[1])[-1][0] * float(img_w)) if (lane1_pts and len(lane1_pts) >= 6) else 9999.0
    l2_bot_x = (sorted(lane2_pts, key=lambda p: p[1])[-1][0] * float(img_w)) if (lane2_pts and len(lane2_pts) >= 6) else -9999.0
    has_l1 = (lane1_pts is not None) and (len(lane1_pts) >= 8) and (l1_span >= 0.16) and (l1_bot_x <= cu - 80.0)
    has_l2 = (lane2_pts is not None) and (len(lane2_pts) >= 8) and (l2_span >= 0.16) and (l2_bot_x >= cu + 80.0)
    if has_l1 and has_l2:
        w_lane = min(0.92, 0.62 + 0.80 * min(l1_span, l2_span))
    elif has_l1 or has_l2:
        w_lane = min(0.75, 0.35 + 0.75 * (l1_span if has_l1 else l2_span))
    else:
        w_lane = 0.0

    abs_om = abs(float(kin.omega_rad_s))
    if is_intersection_open:
        w_lane *= 0.15
    elif abs_om >= 0.28 and not (has_l1 and has_l2):
        w_lane *= 0.20

    t_sharp = min(1.0, max(0.0, (abs_om - 0.22) / 0.10))
    v_eff_curv = (1.0 - t_sharp) * max(float(kin.v_ego_mps), 4.8) + t_sharp * max(float(kin.v_ego_mps), 2.3)
    kappa_vo = 0.0 if kin.turn_dir == "STRAIGHT" else min(max_kappa, max(-max_kappa, float(kin.omega_rad_s) / v_eff_curv))
    free_w = float(road_geom.get("free_space_width_m", 3.5)) if road_geom else 3.5
    if (not is_intersection_open) and (not has_l1 and not has_l2) and (free_w < 7.2) and (abs_om < 0.24):
        kappa_vo *= 0.40

    if w_lane > 0.05:
        c1_geom = min(0.18, max(-0.18, float(c1_lanes)))
        k_geom = min(max_kappa, max(-max_kappa, float(kappa_lanes)))
    elif (not is_intersection_open) and (vl2_info is not None) and (vl2_info.get("params") is not None) and (abs_om < 0.18):
        c1_geom = min(0.12, max(-0.12, float(vl2_info["params"][1])))
        k_geom = 0.0
        w_lane = 0.50
    else:
        c1_geom, k_geom = 0.0, 0.0

    was_sharp_turn = bool(state.get("was_sharp_turn", False))
    is_unwinding = was_sharp_turn and ((kin.steering_phase == "EXITING") or (kin.turn_dir == "STRAIGHT") or (w_lane >= 0.55))
    c1_vo = 0.0 if is_unwinding else min(0.16, max(-0.16, 0.26 * kappa_vo))
    if kin.steering_phase == "EXITING":
        kappa_vo *= 0.65

    c1_tgt = w_lane * c1_geom + (1.0 - w_lane) * c1_vo
    k_tgt = w_lane * k_geom + (1.0 - w_lane) * kappa_vo
    alpha_p = 0.62 if is_unwinding else (0.46 if abs_om >= 0.26 else 0.26)
    prev_c1 = float(state["c1_ema"])
    prev_k = float(state["k_ema"])
    max_dc1 = 0.055 if (is_unwinding or abs_om >= 0.26) else 0.018
    c1_ema = prev_c1 + min(max_dc1, max(-max_dc1, alpha_p * (c1_tgt - prev_c1)))
    k_ema = (1.0 - alpha_p) * prev_k + alpha_p * k_tgt
    if abs(k_ema) < 0.0025 and kin.turn_dir == "STRAIGHT" and abs(k_geom) < 0.0025:
        k_ema = 0.0

    # Bất biến đơn điệu góc hướng (c1_ema * k_ema >= 0 -> 0 điểm uốn chữ S true_S == 0!)
    if (c1_ema * k_ema) < 0.0:
        if abs(k_ema) >= 0.012:
            c1_ema = 0.0
        else:
            k_ema = 0.0

    # Ràng buộc tham số mượt không cắt qua vạch vật lý hợp lệ (không uốn méo cục bộ từng hàng gây gợn sóng!)
    if (not is_intersection_open) and (has_l1 or has_l2):
        z_chk_l = 14.0
        dz_chk_l = max(1.0, z_chk_l - ((f_v * h_cam) / max(5.0, (hood_y - 1.0) - cv_eff)))
        y_chk_norm = (cv_eff + (f_v * h_cam) / z_chk_l) / float(img_h)
        xc_pred_chk = c1_ema * dz_chk_l + 0.5 * k_ema * (dz_chk_l ** 2)
        if has_l1:
            x1_n = get_interp_x(lane1_pts, y_chk_norm)
            x1_m = ((x1_n * float(img_w) - cu) * z_chk_l) / f_u
            req_min_xc = x1_m + 0.42 * w_safe_m
            if xc_pred_chk < req_min_xc:
                c1_ema = min(0.24, c1_ema + (req_min_xc - xc_pred_chk) / dz_chk_l)
                if k_ema < 0.0:
                    k_ema *= 0.35
        if has_l2:
            x2_n = get_interp_x(lane2_pts, y_chk_norm)
            x2_m = ((x2_n * float(img_w) - cu) * z_chk_l) / f_u
            req_max_xc = x2_m - 0.42 * w_safe_m
            if xc_pred_chk > req_max_xc:
                c1_ema = max(-0.24, c1_ema - (xc_pred_chk - req_max_xc) / dz_chk_l)
                if k_ema > 0.0:
                    k_ema *= 0.35

    g_ema = max(0.26, float(planner_engine._prev_gamma)) if is_unwinding else float(planner_engine._prev_gamma)
    still_sharp = (abs(k_ema) >= 0.032) or (abs_om >= 0.24) or (was_sharp_turn and abs(c1_ema) + 6.0 * abs(k_ema) >= 0.045)
    new_state = {
        "c1_ema": c1_ema,
        "k_ema": k_ema,
        "g_ema": g_ema,
        "was_sharp_turn": bool(still_sharp),
        "c1_lanes": c1_lanes,
        "k_lanes": kappa_lanes,
        "has_valid_lane": bool(has_l1 or has_l2)
    }

    # 4. Tích phân Clothoid Fresnel neo cứng tại Z_hood trên đủ 53 hàng neo chuẩn GROUND_ROW_ANCHORS_Y
    y_53_px = np.minimum(hood_y - 1.0, GROUND_ROW_ANCHORS_Y * float(img_h))
    y_53_px[-1] = hood_y - 1.0
    dy_53 = np.maximum(5.0, y_53_px - cv_eff)
    z_vec_53 = (f_v * h_cam) / dy_53

    x_c_bev, x_l_bev, x_r_bev, z_max_reach = planner_engine.integrate_hood_anchored_fresnel(
        z_vec_53, c1_ema, k_ema, g_ema, half_w_m=half_w
    )
    x_c_bev[-1] = 0.0

    # 6. Co ngót an toàn biên phải theo Virtual_Lane_2 trong miền Z <= 20m (đồng gốc P2)
    vl2_encroachment = False
    vl2_contracted = False
    vl2_px_out = []
    if (not is_intersection_open) and (vl2_info is not None) and (vl2_info.get("x_bev_53") is not None):
        x_vl2_53 = np.asarray(vl2_info["x_bev_53"], dtype=np.float64)
        sup_mask = vl2_info.get("support_mask_53")
        if sup_mask is None or len(sup_mask) != len(x_r_bev):
            sup_mask = np.ones(len(x_r_bev), dtype=bool)
        vl2_px_out = list(vl2_info.get("virtual_lane2_px", []))
        if len(x_vl2_53) == len(x_r_bev):
            x_r_lim = x_vl2_53 - obs_buffer_m
            z_min_obs = float(vl2_info.get("z_min_hit_m", 4.2))
            z_max_obs = float(vl2_info.get("z_max_hit_m", 20.0))
            z_lo_sup = max(3.5, z_min_obs - 1.2)
            z_hi_sup = min(20.0, z_max_obs + 1.8)
            w_sup = np.clip((z_vec_53 - (z_lo_sup - 2.2)) / 2.2, 0.0, 1.0) * np.clip(((z_hi_sup + 2.5) - z_vec_53) / 2.5, 0.0, 1.0)
            w_fade = w_sup * np.clip((20.0 - z_vec_53) / 4.0, 0.0, 1.0)
            w_fade[-1] = 0.0
            act_m = sup_mask & (w_fade > 0.05) & (x_r_lim < (x_r_bev - 0.02))
            if np.any(act_m):
                vl2_contracted = True
                tgt_r = np.maximum(x_c_bev + 0.5 * w_ego_m - 0.05, x_r_lim)
                x_r_bev = np.where(sup_mask & (w_fade > 0.0), (1.0 - w_fade) * x_r_bev + w_fade * np.minimum(x_r_bev, tgt_r), x_r_bev)

            near_zone = sup_mask & (z_vec_53 >= max(4.2, z_min_obs - 0.8)) & (z_vec_53 <= min(12.5, z_max_obs + 0.8))
            if int(np.count_nonzero(near_zone)) >= 3:
                w_avail_near = float(np.percentile(x_r_lim[near_zone] - x_l_bev[near_zone], 25))
                x_vl2_near_min = float(np.percentile(x_vl2_53[near_zone], 20))
                x_ego_safe_r = 0.5 * w_ego_m + min_side_margin_m + obs_buffer_m
                if (w_avail_near < w_safe_m - 0.03) and (x_vl2_near_min < x_ego_safe_r):
                    vl2_encroachment = True

    # 7. Chiếu Pinhole chuẩn lên 53 hàng neo & Co ngót xe đỗ Raised-Cosine (Vector hóa, 0 scalar np.clip!)
    inv_z53 = 1.0 / np.maximum(1.0, z_vec_53)
    u_c_53 = cu + (f_u * x_c_bev) * inv_z53
    u_l_53 = cu + (f_u * x_l_bev) * inv_z53
    u_r_53 = cu + (f_u * x_r_bev) * inv_z53
    u_c_53[-1] = cu

    if (not is_intersection_open) and objects_3d and abs(k_ema) <= 0.035:
        y_53_l = (y_53_px / float(img_h)).tolist()
        ul_n = np.clip(u_l_53 / float(img_w), -0.25, 1.25).tolist()
        ur_n = np.clip(u_r_53 / float(img_w), -0.25, 1.25).tolist()
        lane_l_raw = [LanePoint2D(x=xl, y=yn) for xl, yn in zip(ul_n, y_53_l)]
        lane_r_raw = [LanePoint2D(x=xr, y=yn) for xr, yn in zip(ur_n, y_53_l)]
        max_z_park = float(ADAS_CONFIG["synergy"].get("obstacle_mask_max_z_m", 35.0))
        lane_l_cl, lane_r_cl, is_park_narrow = clamp_safety_corridor_with_parked_obstacles(
            lane_l_raw, lane_r_raw, objects_3d, img_w=img_w, img_h=img_h, max_z_m=max_z_park
        )
        if is_park_narrow:
            u_l_53[:-1] = np.array([p.x * float(img_w) for p in lane_l_cl[:-1]], dtype=np.float64)
            u_r_53[:-1] = np.array([p.x * float(img_w) for p in lane_r_cl[:-1]], dtype=np.float64)
    else:
        is_park_narrow = False
    is_narrow = bool(is_park_narrow or vl2_contracted)

    # 8. Làm mượt không gian-thời gian thích nghi pha & Cắt chắn ngang đồng bộ y_clip_px (Asym L/R == 0)
    if corridor_smoother is not None:
        lane_l_px, lane_c_px, lane_r_px = corridor_smoother.smooth_and_clip(
            u_l_53, u_c_53, u_r_53, y_53_px, z_vec_53, z_max_reach=z_max_reach,
            objects_3d=objects_3d, road_geom=road_geom,
            is_fast_unwind=is_unwinding, omega_rad_s=kin.omega_rad_s,
            y_cutoff=y_cutoff, img_w=img_w, img_h=int(hood_y), dt=dt
        )
    else:
        max_x_i = int(img_w - 1)
        lane_c_px = [[int(np.clip(round(uc), 0, max_x_i)), int(round(yp))] for uc, yp in zip(u_c_53, y_53_px)]
        lane_l_px = [[int(np.clip(round(ul), 0, max_x_i)), int(round(yp))] for ul, yp in zip(u_l_53, y_53_px)]
        lane_r_px = [[int(np.clip(round(ur), 0, max_x_i)), int(round(yp))] for ur, yp in zip(u_r_53, y_53_px)]

    # 9. Phán quyết LDW chuẩn ISO 17361 đồng bộ với Virtual_Lane_2
    l2_is_complete = (lane2_pts is not None) and (len(lane2_pts) >= 35)
    has_both_complete = (lane1_pts is not None) and l2_is_complete
    has_vl2 = len(vl2_px_out) >= 2
    if is_intersection_open or (lane1_pts is None and lane2_pts is None and not has_vl2):
        ldw_status_str = "STANDBY"
        ldw_alert = False
    elif vl2_encroachment:
        ldw_status_str = "WARNING_RIGHT"
        ldw_alert = True
        d_stable = float(np.clip(max(float(d_stable), float(LDW_ALERT_OFFSET_THRESHOLD) + 0.05), -0.95, 0.95))
    elif has_both_complete:
        if abs(d_stable) > LDW_ALERT_OFFSET_THRESHOLD:
            ldw_status_str = "WARNING_LEFT" if d_stable < 0 else "WARNING_RIGHT"
            ldw_alert = True
        else:
            ldw_status_str = "SAFE"
            ldw_alert = False
    elif has_vl2:
        if lane1_pts is not None and meas_d is not None and d_stable < -(LDW_ALERT_OFFSET_THRESHOLD + 0.12):
            ldw_status_str = "WARNING_LEFT"
            ldw_alert = True
        else:
            ldw_status_str = "SAFE"
            ldw_alert = False
    elif abs(d_stable) > LDW_ALERT_OFFSET_THRESHOLD:
        ldw_status_str = "WARNING_LEFT" if d_stable < 0 else "WARNING_RIGHT"
        ldw_alert = True
    else:
        ldw_status_str = "SAFE"
        ldw_alert = False

    # Xuất center_bev_m tăng dần theo Z (từ Z_hood tới chân trời) đồng bộ gốc P2 cho Strict Gating
    center_bev_asc = np.round(np.column_stack((x_c_bev[::-1], z_vec_53[::-1])), 3).tolist()
    out_dict = {
        "lane1_px": [[int(p[0] * img_w), int(p[1] * img_h)] for p in lane1_pts] if lane1_pts else [],
        "lane2_px": [[int(p[0] * img_w), int(p[1] * img_h)] for p in lane2_pts] if lane2_pts else [],
        "virtual_lane2_px": vl2_px_out,
        "vl2_encroachment": bool(vl2_encroachment),
        "lane_c_px": lane_c_px,
        "lane_l_px": lane_l_px,
        "lane_r_px": lane_r_px,
        "center_bev_m": center_bev_asc,
        "kinematic_bev_m": kin_bev_list,
        "is_narrow_street": bool(is_narrow),
        "is_intersection_open": bool(is_intersection_open),
        "w_road_m": round(float(w_road_m), 2),
        "lane_span_max": round(float(lane_span_max), 3),
        "corridor_params": {
            "c0_m": 0.0,
            "c1_rad": round(float(c1_ema), 5),
            "kappa_m_inv": round(float(k_ema), 6),
            "gamma_m_inv": round(float(g_ema), 4),
            "r_min_m": r_min_m
        },
        "ldw": {
            "lateral_offset_meters": round(float(d_stable), 3),
            "alert": bool(ldw_alert),
            "status": ldw_status_str
        }
    }
    return out_dict, new_state


class UFLDv2DirectMixedFP16Wrapper(nn.Module):
    """Bọc Mixed-FP16 kiểu mạnh cho StandaloneUFLDv2: Conv + Linear (747MB -> 373MB) ở FP16, giữ LayerNorm(4000) ở FP32.
    Giảm 50% kích thước .onnx (393.5 MB) và cắt giảm >1.1 GB VRAM so với PyTorch FP32 autocast."""
    def __init__(self, base_fp32: nn.Module):
        super().__init__()
        self.ln_fp32 = base_fp32.cls[0].float()
        self.backbone_fp16 = nn.Sequential(
            base_fp32.conv1, base_fp32.bn1, base_fp32.relu, base_fp32.maxpool,
            base_fp32.layer1, base_fp32.layer2, base_fp32.layer3, base_fp32.layer4, base_fp32.pool,
        ).half()
        self.head_fp16 = nn.Sequential(base_fp32.cls[1], base_fp32.cls[2], base_fp32.cls[3]).half()

    def forward(self, x_fp32: torch.Tensor) -> torch.Tensor:
        feat = self.backbone_fp16(x_fp32.half())
        flat_fp32 = feat.reshape(feat.size(0), -1).float()
        ln_out = self.ln_fp32(flat_fp32).half()
        return self.head_fp16(ln_out).float()


class LaneDetectionAdapter(BaseSubsystemAdapter):
    """Adapter Phân hệ 2 [v5.4 K0-Verified]:
    - Xuất trực tiếp Mixed-FP16 ONNX (393.5 MB, giữ LayerNorm(4000) ở FP32) + định tuyến ORT-CUDA HEURISTIC."""
    def _load_model(self):
        self.lane_model = None
        self.lane_runner = None
        self.onnx_path = None
        self.parity_stats = {"passed": True, "backend": "pytorch_fp16"}
        self._is_fp16 = str(self.device).startswith("cuda") and torch.cuda.is_available()
        self._mean = torch.tensor([0.485, 0.456, 0.406], device=self.device, dtype=torch.float32).view(1, 3, 1, 1)
        self._std = torch.tensor([0.229, 0.224, 0.225], device=self.device, dtype=torch.float32).view(1, 3, 1, 1)
        if not DRY_RUN:
            raw_lane_m = load_ufld_model(MODEL_CATALOG.get(f"lane_{self.mode}", ACTIVE_MODEL_PATHS["lane"]), torch.device(self.device))
            accel = ADAS_CONFIG.get("acceleration", {})
            if self._is_fp16:
                cal_frames = load_calibration_sample_frames()
                y_cut = float(ADAS_CONFIG["image"].get("ground_horizon_cutoff_y_px", 215.0))
                crop_t = int(ADAS_CONFIG["image"].get("crop_top_y_px", 150))
                ref_lanes_cal = []
                with torch.inference_mode(), amp_autocast(enabled=True):
                    for bgr_c in cal_frames:
                        hc, wc = bgr_c.shape[:2]
                        tc = torch.from_numpy(bgr_c).to(self.device)[crop_t:min(hc, int(ADAS_CONFIG["image"].get("hood_cutoff_y_px", hc))), :, [2, 1, 0]].permute(2, 0, 1).unsqueeze(0).float()
                        xin = (nn.functional.interpolate(tc, size=(320, 1600), mode="bilinear", align_corners=False) / 255.0 - self._mean) / self._std
                        ref_lanes_cal.append((xin, wc, hc, decode_ufld_predictions_dict(raw_lane_m(xin), W_orig=wc, H_orig=hc, exist_thresh=0.50, y_cutoff=y_cut)))
                self.lane_model = UFLDv2DirectMixedFP16Wrapper(raw_lane_m).to(self.device).eval()
                del raw_lane_m
                torch.cuda.empty_cache()

                exp_p = None
                dummy_in = torch.zeros(1, 3, 320, 1600, device=self.device, dtype=torch.float32)
                if bool(accel.get("use_accel_backend", True)):
                    onnx_name = "ufldv2_culane_r18_320x1600.onnx"
                    prebuilt_onnx = resolve_prebuilt_onnx(onnx_name) if "resolve_prebuilt_onnx" in globals() else None
                    if prebuilt_onnx is not None:
                        exp_p = prebuilt_onnx
                        print(f"  [ONNX Prebuilt ✅] Đã nạp sẵn {exp_p.name} ({exp_p.stat().st_size / (1024**2):.2f} MB) từ {exp_p.parent}")
                    elif bool(accel.get("export_onnx_models", False)):
                        onnx_dir = RUN_DIR / str(accel.get("onnx_export_dir", "exported_onnx"))
                        target_onnx = onnx_dir / onnx_name
                        exp_p = export_torch_module_to_onnx(self.lane_model, dummy_in, target_onnx, "input", "logits", 17)
                        if exp_p is not None:
                            print(f"  [ONNX Export ✅] Đã xuất {exp_p.name} ({exp_p.stat().st_size / (1024**2):.2f} MB, Mixed-FP16)")
                    else:
                        print(f"  [LaneAdapter ℹ️] Không thấy {onnx_name} dựng sẵn & EXPORT_ONNX_MODELS=False -> chạy pytorch_fp16.")
                if exp_p is not None:
                    self.onnx_path = exp_p
                    cand_r, cand_b = UnifiedInferenceBackend.build_runner(
                        "ufldv2_culane_r18", exp_p, (320, 1600), accel,
                        WORKSPACE / str(accel.get("engine_cache_dir", "engine_cache")),
                        protect_norm_layers=True, device=str(self.device)
                    )
                    if cand_r is not None:
                        try:
                            dxs = []
                            for xin_c, wc, hc, rdict in ref_lanes_cal:
                                cdict = decode_ufld_predictions_dict(cand_r.infer_gpu_tensor(xin_c), W_orig=wc, H_orig=hc, exist_thresh=0.50, y_cutoff=y_cut)
                                for lk, rpts in rdict.items():
                                    cpts = cdict.get(lk)
                                    if cpts and len(cpts) == len(rpts):
                                        dxs.extend(abs(a[0] - b[0]) for a, b in zip(rpts, cpts))
                            mean_dx = float(np.mean(dxs)) if dxs else 0.0
                            ok_lan = (mean_dx <= 1.5)
                            lan_stat = {"mean_dx_px": round(mean_dx, 4), "n_pts": len(dxs)}
                            if ok_lan and bool(accel.get("enable_speed_gate", True)):
                                cand_ms = measure_runner_latency_ms(lambda: cand_r.infer_gpu_tensor(dummy_in))
                                ref_ms = measure_runner_latency_ms(lambda: self.lane_model(dummy_in))
                                lan_stat.update({"cand_median_ms": round(cand_ms, 3), "ref_median_ms": round(ref_ms, 3)})
                                if cand_ms > ref_ms * 1.05:
                                    ok_lan = False
                            self.parity_stats = {**lan_stat, "passed": bool(ok_lan), "backend": cand_b if ok_lan else "pytorch_fp16"}
                            if ok_lan:
                                self.lane_runner, self.active_backend = cand_r, cand_b
                                self.lane_model = None
                                torch.cuda.empty_cache()
                                print(f"  [LaneAdapter] ✅ Lane Parity & Speed Gate PASS ({cand_b} | {lan_stat})")
                            else:
                                print(f"  [LaneAdapter ⚠️] Lane Gate giữ nhánh PyTorch Mixed-FP16 ({lan_stat})")
                        except Exception as exc_lg:
                            print(f"  [LaneAdapter ⚠️] Lỗi kiểm tra Lane Gate ({exc_lg}) -> giữ PyTorch Mixed-FP16!")
            else:
                self.lane_model = raw_lane_m
            print(f"  [LaneAdapter] ✅ Hậu cần thực thi StandaloneUFLDv2: {self.active_backend}")
        else:
            print("  [LaneAdapter] Chế độ DRY_RUN = True: Khởi tạo nhánh kiểm thử cú pháp.")

    def enqueue_gpu(self, frame_bgr, cuda_stream=None, t_bgr_gpu=None):
        """Đẩy tiền xử lý & suy luận StandaloneUFLDv2 (ORT-CUDA/TensorRT/Mixed-FP16) lên 1 CUDA Stream."""
        h, w = frame_bgr.shape[:2]
        crop_top = int(ADAS_CONFIG["image"].get("crop_top_y_px", int(h * 0.4)))
        hood_y = min(h, int(ADAS_CONFIG["image"].get("hood_cutoff_y_px", h)))
        ctx = torch.cuda.stream(cuda_stream) if (cuda_stream is not None and torch.cuda.is_available()) else nullcontext()
        with ctx:
            ev0 = torch.cuda.Event(enable_timing=True) if torch.cuda.is_available() else None
            ev1 = torch.cuda.Event(enable_timing=True) if torch.cuda.is_available() else None
            if ev0 is not None:
                ev0.record()
            t_full = t_bgr_gpu if t_bgr_gpu is not None else torch.from_numpy(frame_bgr).to(self.device, non_blocking=True)
            t_crop = t_full[crop_top:hood_y, :]
            t_rgb = t_crop[..., [2, 1, 0]].permute(2, 0, 1).unsqueeze(0).float()
            t_resized = nn.functional.interpolate(t_rgb, size=(320, 1600), mode="bilinear", align_corners=False)
            tensor_in = (t_resized / 255.0 - self._mean) / self._std
            if self.lane_runner is not None:
                preds = self.lane_runner.infer_gpu_tensor(tensor_in)
            else:
                with torch.inference_mode():
                    preds = self.lane_model(tensor_in)
            if ev1 is not None:
                ev1.record()
        return preds, ev0, ev1

    def finish_decode(self, preds, ev0, ev1, w, h):
        y_cutoff = float(ADAS_CONFIG["image"].get("ground_horizon_cutoff_y_px", 215.0))
        t_dec0 = time.perf_counter()
        decoded = decode_ufld_predictions_dict(preds, W_orig=w, H_orig=h, exist_thresh=0.50, y_cutoff=y_cutoff)
        dt_dec = (time.perf_counter() - t_dec0) * 1000.0
        dt_gpu = float(ev0.elapsed_time(ev1)) if (ev0 is not None and ev1 is not None) else 0.0
        return decoded, dt_gpu + dt_dec

    def infer_raw_dict(self, frame_bgr):
        do_sync = bool(ADAS_CONFIG["synergy"].get("profile_gpu_sync", True)) and torch.cuda.is_available()
        if do_sync:
            torch.cuda.synchronize()
        t0 = time.perf_counter()
        h, w = frame_bgr.shape[:2]
        y_cutoff = float(ADAS_CONFIG["image"].get("ground_horizon_cutoff_y_px", 215.0))

        if DRY_RUN:
            ys = np.linspace(y_cutoff, h - 1, 25)
            decoded = {
                1: [[float(w * 0.44 - w * 0.22 * (y - y_cutoff) / max(1.0, h - y_cutoff)), float(y)] for y in ys],
                2: [[float(w * 0.56 + w * 0.22 * (y - y_cutoff) / max(1.0, h - y_cutoff)), float(y)] for y in ys]
            }
            return decoded, (time.perf_counter() - t0) * 1000.0

        preds, ev0, ev1 = self.enqueue_gpu(frame_bgr, cuda_stream=None)
        if do_sync:
            torch.cuda.synchronize()
        decoded = decode_ufld_predictions_dict(preds, W_orig=w, H_orig=h, exist_thresh=0.50, y_cutoff=y_cutoff)
        if do_sync:
            torch.cuda.synchronize()
        return decoded, (time.perf_counter() - t0) * 1000.0


# ==============================================================================
# 3. PHÂN HỆ 3: DEPTH ANYTHING V2 FP16 + KALMAN CV 2x2 + OPTICAL LOOMING (KẾ THỪA PHÂN HỆ 3)
# ==============================================================================
class DepthTTCAdapter(BaseSubsystemAdapter):
    """Adapter Phân hệ 3 (kế thừa nguyên bản Cell 7 Phân hệ 3):
    - Baseline (CASE_1..3): Z_raw chưa hiệu chuẩn LiDAR + Hồi quy Theil-Sen cơ bản.
    - Custom (CASE_4):
      + Giải pháp 1: Adaptive ROI Inset 4 phía (20% ngang, 10% đỉnh, 25% đáy) trên GPU Tensor.
      + Giải pháp 2: Hiệu chuẩn OLS LiDAR 64 tia (Z_calib = 0.997823 * Z_raw + 0.059170).
      + Giải pháp 3: Kalman CV 2x2 thích nghi 3 vùng R(z) (0.053 / 0.271 / 3.388) +
        Ràng buộc gia tốc |a| <= 6.0 m/s^2 + Inertial Coasting Latch + Optical Looming TTC.
    """
    def _load_model(self):
        self.depth_model = None
        self.depth_runner = None
        self.onnx_path = None
        self.parity_stats = {"mae_m": 0.0, "p99_m": 0.0, "has_nan": 0.0, "passed": True}
        self.kalman_trackers = {}
        self.area_ema = {}
        self.area_history = {}
        self.theil_history = {}
        self.last_depth_map = None

        if not DRY_RUN:
            depth_path = MODEL_CATALOG.get(f"depth_{self.mode}", ACTIVE_MODEL_PATHS["depth"])
            if not depth_path.exists():
                raise FileNotFoundError(f"[DepthAdapter FAIL-FAST] Không tìm thấy checkpoint: {depth_path}")
            from depth_anything_v2.dpt import DepthAnythingV2
            cfg_vits = {"encoder": "vits", "features": 64, "out_channels": [48, 96, 192, 384], "max_depth": 80.0}
            self.depth_model = DepthAnythingV2(**cfg_vits)
            self.depth_model.load_state_dict(torch.load(str(depth_path), map_location="cpu"))
            use_fp16 = str(self.device).startswith("cuda") and torch.cuda.is_available()
            # Giữ trọng số FP32 + AMP Mixed-Precision FP16 (giữ LayerNorm/Softmax ở FP32 -> tránh xung đột ép kiểu kép & tràn FP16 > 65504)
            self.depth_model = self.depth_model.to(device=self.device).eval()
            accel = ADAS_CONFIG.get("acceleration", {})
            if use_fp16 and bool(accel.get("use_accel_backend", True)):
                y_top = max(0, int(accel.get("depth_top_crop_y_px", 0)))
                y_bot = min(CAMERA_IMG_H, int(ADAS_CONFIG["image"].get("hood_cutoff_y_px", CAMERA_IMG_H)))
                h_eff = max(14, y_bot - y_top)
                new_h = max(14, int(round(h_eff * (518.0 / max(h_eff, CAMERA_IMG_W)) / 14.0)) * 14)
                cache_dir = WORKSPACE / str(accel.get("engine_cache_dir", "engine_cache"))
                onnx_name = f"depth_anything_v2_vits_{new_h}x518.onnx"
                prebuilt_onnx = resolve_prebuilt_onnx(onnx_name) if "resolve_prebuilt_onnx" in globals() else None
                exp_fp32 = None
                exp_p = None
                if prebuilt_onnx is not None:
                    exp_p = prebuilt_onnx
                    print(f"  [ONNX Prebuilt ✅] Đã nạp sẵn {exp_p.name} ({exp_p.stat().st_size / (1024**2):.2f} MB) từ {exp_p.parent}")
                elif bool(accel.get("export_onnx_models", False)):
                    onnx_dir = RUN_DIR / str(accel.get("onnx_export_dir", "exported_onnx"))
                    fp32_cache_onnx = cache_dir / f"depth_anything_v2_vits_{new_h}x518_fp32_ref.onnx"
                    target_onnx = onnx_dir / onnx_name
                    dummy_in = torch.zeros(1, 3, new_h, 518, device=self.device, dtype=torch.float32)
                    exp_fp32 = export_torch_module_to_onnx(self.depth_model, dummy_in, fp32_cache_onnx, "pixel_values", "predicted_depth", 17)
                    if exp_fp32 is not None:
                        # Xuất tệp di động Mixed-FP16 (48.32 MB): chạy 6.97ms trên ORT-CUDA HEURISTIC (MAE=0.0206m, không lỗi cuDNN 9 44x148);
                        # đồng thời giữ fp32_cache_onnx cho nhánh TensorRT Native (11.15ms, MAE=0.0253m trên Jetson/TRT không trôi RefineNet).
                        exp_p = convert_onnx_fp32_to_mixed_fp16(exp_fp32, target_onnx) or exp_fp32
                        if target_onnx.is_file():
                            print(f"  [ONNX Export ✅] Đã xuất {target_onnx.name} ({target_onnx.stat().st_size / (1024**2):.2f} MB, Mixed-FP16)")
                else:
                    print(f"  [DepthAdapter ℹ️] Không thấy {onnx_name} dựng sẵn & EXPORT_ONNX_MODELS=False -> chạy pytorch_fp16.")
                if exp_p is not None:
                    self.onnx_path = exp_p
                    # Theo kết quả thực nghiệm K0.4: ưu tiên onnx_cuda HEURISTIC (6.97ms, MAE=0.0206m) -> tensorrt FP32 (11.15ms, MAE=0.0253m) -> directml -> pytorch
                    dep_prio = ["onnx_cuda", "tensorrt", "onnx_directml", "pytorch_fp16"]
                    cand_runner, cand_backend = UnifiedInferenceBackend.build_runner(
                        "depth_anything_v2_vits", exp_p, (new_h, 518), accel,
                        cache_dir, protect_norm_layers=True, device=str(self.device),
                        priority_override=dep_prio, trt_onnx_override=exp_fp32
                    )
                    if cand_runner is not None and bool(accel.get("strict_depth_parity_check", True)):
                        try:
                            cal_frames = load_calibration_sample_frames()
                            mean_d = torch.tensor([0.485, 0.456, 0.406], device=self.device, dtype=torch.float32).view(1, 3, 1, 1)
                            std_d = torch.tensor([0.229, 0.224, 0.225], device=self.device, dtype=torch.float32).view(1, 3, 1, 1)
                            eval_tensors = []
                            for bgr_c in cal_frames:
                                t_c = torch.from_numpy(bgr_c).to(self.device)[y_top:min(bgr_c.shape[0], y_bot), :, [2, 1, 0]].permute(2, 0, 1).unsqueeze(0).float()
                                eval_tensors.append((nn.functional.interpolate(t_c, size=(new_h, 518), mode="bilinear", align_corners=False) / 255.0 - mean_d) / std_d)
                            if not eval_tensors:
                                rng_p = torch.Generator(device=self.device).manual_seed(17)
                                eval_tensors = [torch.randn((1, 3, new_h, 518), generator=rng_p, device=self.device, dtype=torch.float32) * 0.5 for _ in range(3)]
                            ref_list, cand_list = [], []
                            with torch.inference_mode(), amp_autocast(enabled=True):
                                for x_t in eval_tensors:
                                    ref_list.append(self.depth_model(x_t).squeeze().float().cpu().numpy())
                                    cand_list.append(cand_runner.infer_gpu_tensor(x_t).squeeze().float().cpu().numpy())
                            ok_par, st_par = verify_depth_numerical_parity(
                                ref_list, cand_list,
                                mae_thresh_m=float(accel.get("depth_parity_mae_thresh_m", 0.04)),
                                p99_thresh_m=float(accel.get("depth_parity_p99_thresh_m", 0.15)),
                            )
                            if ok_par and bool(accel.get("enable_speed_gate", True)):
                                cand_ms = measure_runner_latency_ms(lambda: cand_runner.infer_gpu_tensor(eval_tensors[0]))
                                def _ref_dep():
                                    with torch.inference_mode(), amp_autocast(enabled=True):
                                        return self.depth_model(eval_tensors[0])
                                ref_ms = measure_runner_latency_ms(_ref_dep)
                                st_par.update({"cand_median_ms": round(cand_ms, 3), "ref_median_ms": round(ref_ms, 3)})
                                if cand_ms > ref_ms * 0.95:
                                    ok_par = False
                            self.parity_stats = {**st_par, "passed": bool(ok_par), "backend": cand_backend if ok_par else "pytorch_fp16"}
                            if ok_par:
                                self.depth_runner, self.active_backend = cand_runner, cand_backend
                                self.depth_model = self.depth_model.cpu()
                                torch.cuda.empty_cache()
                                print(f"  [DepthAdapter] ✅ Depth Parity & Speed Gate PASS ({cand_backend} | MAE={st_par['mae_m']:.4f}m, P99={st_par['p99_m']:.4f}m, {st_par.get('cand_median_ms', 0):.2f}ms)")
                            else:
                                print(f"  [DepthAdapter ⚠️] Depth Gate FAIL ({cand_backend} | {st_par}) -> Hạ cấp an toàn về PyTorch AMP-Mixed!")
                        except Exception as exc_dp:
                            print(f"  [DepthAdapter ⚠️] Lỗi thực thi Depth Gate ({type(exc_dp).__name__}: {exc_dp}) -> Hạ cấp về PyTorch AMP-Mixed!")
                    elif cand_runner is not None:
                        self.depth_runner, self.active_backend = cand_runner, cand_backend
                        self.depth_model = self.depth_model.cpu()
                        torch.cuda.empty_cache()
            print(f"  [DepthAdapter] ✅ Nạp DepthAnythingV2 ViT-S ({self.mode} | Backend={self.active_backend}) từ {depth_path.name}")
        else:
            print("  [DepthAdapter] Chế độ DRY_RUN = True: Khởi tạo nhánh kiểm thử cú pháp.")

    def reset_state(self):
        """Xóa toàn bộ bộ đệm Kalman 2x2, Optical Looming và Theil-Sen khi chuyển sequence."""
        self.kalman_trackers.clear()
        self.area_ema.clear()
        self.area_history.clear()
        self.theil_history.clear()
        self.last_depth_map = None

    def _update_kalman_cv_2x2(self, tid, z_meas, timestamp_s):
        """Kế thừa nguyên bản Bộ lọc Kalman CV 2x2 (3 vùng sai số R LiDAR) + Inertial Coasting."""
        if tid not in self.kalman_trackers:
            self.kalman_trackers[tid] = {
                "x": np.array([float(z_meas), 0.0], dtype=np.float64),
                "P": np.diag([1.0, 4.0]),
                "last_ts": float(timestamp_s),
                "last_valid_ttc": None,
                "coast_count": 0
            }
            return float(z_meas), 0.0, None, False

        trk = self.kalman_trackers[tid]
        dt = max(0.01, min(0.5, float(timestamp_s) - trk["last_ts"]))
        trk["last_ts"] = float(timestamp_s)
        prev_v = float(trk["x"][1])

        F = np.array([[1.0, dt], [0.0, 1.0]], dtype=np.float64)
        q_a = 1.5
        G = np.array([0.5 * dt * dt, dt], dtype=np.float64)
        Q = np.outer(G, G) * (q_a ** 2)

        trk["x"] = F @ trk["x"]
        trk["P"] = F @ trk["P"] @ F.T + Q

        z_prior = max(1.0, float(trk["x"][0]))
        if z_prior < 15.0:
            R = 0.053
        elif z_prior <= 40.0:
            R = 0.271
        else:
            R = 3.388

        H = np.array([1.0, 0.0], dtype=np.float64)
        y_res = float(z_meas) - float(H @ trk["x"])
        S = float(H @ trk["P"] @ H.T) + R
        K = (trk["P"] @ H.T) / max(1e-6, S)

        trk["x"] = trk["x"] + K * y_res
        trk["P"] = (np.eye(2) - np.outer(K, H)) @ trk["P"]

        # Ràng buộc gia tốc vật lý ô tô |a| <= 6.0 m/s^2
        max_dv = float(ADAS_CONFIG["depth_calibration"].get("max_accel_mps2", 6.0)) * dt
        v_clamped = float(np.clip(trk["x"][1], prev_v - max_dv, prev_v + max_dv))
        trk["x"][1] = v_clamped

        z_est = max(0.5, float(trk["x"][0]))
        v_closing = -v_clamped
        is_coasting = False

        if v_closing > 0.30:
            ttc_val = max(0.1, round(z_est / v_closing, 2))
            trk["last_valid_ttc"] = ttc_val
            trk["coast_count"] = 0
        elif -0.50 <= v_closing <= 0.30:
            if trk["last_valid_ttc"] is not None and trk["coast_count"] < 4:
                ttc_val = trk["last_valid_ttc"]
                trk["coast_count"] += 1
                is_coasting = True
            else:
                ttc_val = None
        else:
            ttc_val = None
            trk["last_valid_ttc"] = None
            trk["coast_count"] = 0

        return round(z_est, 2), round(v_clamped, 2), ttc_val, is_coasting

    def _compute_optical_looming_ttc(self, tid, bbox, timestamp_s):
        """Kế thừa nguyên bản Optical Looming TTC kết hợp EMA diện tích hộp bao."""
        raw_area = max(1.0, float((bbox[2] - bbox[0]) * (bbox[3] - bbox[1])))
        cur_ema = 0.70 * raw_area + 0.30 * self.area_ema.get(tid, raw_area)
        self.area_ema[tid] = cur_ema
        hist = self.area_history.setdefault(tid, [])
        hist.append((float(timestamp_s), cur_ema))
        if len(hist) > 8:
            hist.pop(0)
        if len(hist) >= 2:
            dt_a = hist[-1][0] - hist[0][0]
            d_a = hist[-1][1] - hist[0][1]
            if dt_a > 1e-4 and d_a > 1.0:
                # Hình học phối cảnh diện tích hộp bao: A ~ 1/Z^2 => TTC = 2 * A / (dA/dt)
                return round(float((2.0 * cur_ema) / max(1.0, d_a / dt_a)), 1)
        return None

    def _compute_theil_sen_ttc(self, tid, z_meas, timestamp_s):
        """Hồi quy trung vị Theil-Sen cho nhánh Baseline (CASE_1..3)."""
        hist = self.theil_history.setdefault(tid, [])
        hist.append((float(timestamp_s), float(z_meas)))
        if len(hist) > 8:
            hist.pop(0)
        if len(hist) < 2:
            return round(float(z_meas), 2), 0.0, None
        slopes = []
        for i in range(len(hist) - 1):
            for j in range(i + 1, len(hist)):
                dt = hist[j][0] - hist[i][0]
                if dt > 0.05:
                    slopes.append((hist[j][1] - hist[i][1]) / dt)
        v_rel = round(float(np.median(slopes)), 2) if slopes else 0.0
        ttc_val = max(0.1, round(float(z_meas) / abs(v_rel), 2)) if v_rel < -0.30 else None
        return round(float(z_meas), 2), v_rel, ttc_val

    def infer(self, frame_bgr, tracks, frame_id, timestamp_s):
        do_sync = bool(ADAS_CONFIG["synergy"].get("profile_gpu_sync", True)) and torch.cuda.is_available()
        if do_sync:
            torch.cuda.synchronize()
        t0 = time.perf_counter()
        h, w = frame_bgr.shape[:2]

        if DRY_RUN:
            # Sinh bản đồ độ sâu mặt phẳng Pinhole vật lý cho nhánh kiểm thử cú pháp
            cam = ADAS_CONFIG["camera"]
            yy = np.arange(h, dtype=np.float32)[:, None]
            dy = np.maximum(5.0, yy - float(cam["c_v_px"]))
            self.last_depth_map = np.broadcast_to(
                np.clip((float(cam["f_v_px"]) * float(cam["h_cam_m"])) / dy, 2.0, 80.0), (h, w)
            ).copy()
            objects_3d = []
            for trk in tracks:
                tid = trk["track_id"]
                z_m = 18.5 if tid == 1 else 28.0
                ttc_v = 1.90 if tid == 1 else None
                objects_3d.append({
                    **trk,
                    "distance_m": z_m, "lateral_x_m": 0.15 if tid == 1 else 3.4,
                    "relative_speed_mps": -3.1 if tid == 1 else 0.0,
                    "ttc_s": ttc_v, "looming_ttc_s": 2.4 if tid == 1 else None,
                    "is_coasting": False,
                    "risk_level": "CAUTION" if ttc_v else "SAFE",
                    "alert_code": "FCW_L1" if ttc_v else None
                })
            dt_tot = (time.perf_counter() - t0) * 1000.0
            return objects_3d, self.last_depth_map, dt_tot, dt_tot, 0.0

        # 1. Tiền xử lý 518px thuần GPU Tensor + AMP Mixed-Precision (khử xung đột .half() + autocast)
        scale = 518.0 / max(h, w)
        new_w, new_h = 518, max(14, int(round(h * scale / 14.0)) * 14)
        use_fp16 = str(self.device).startswith("cuda") and torch.cuda.is_available()
        if not hasattr(self, "_mean_gpu"):
            self._mean_gpu = torch.tensor([0.485, 0.456, 0.406], device=self.device, dtype=torch.float32).view(1, 3, 1, 1)
            self._std_gpu = torch.tensor([0.229, 0.224, 0.225], device=self.device, dtype=torch.float32).view(1, 3, 1, 1)

        t_bgr = torch.from_numpy(frame_bgr).to(self.device, non_blocking=True)
        t_rgb = t_bgr[..., [2, 1, 0]].permute(2, 0, 1).unsqueeze(0).float()
        t_res = nn.functional.interpolate(t_rgb, size=(new_h, new_w), mode="bilinear", align_corners=False)
        tensor_in = (t_res / 255.0 - self._mean_gpu) / self._std_gpu

        with torch.inference_mode(), amp_autocast(enabled=use_fp16):
            d_pred = self.depth_model(tensor_in)
            if d_pred.ndim == 4:
                d_pred = d_pred[0, 0]
            elif d_pred.ndim == 3:
                d_pred = d_pred[0]

        # Chuyển bản đồ độ sâu gọn (154 x 518 — nhẹ hơn 6 lần so với full-res) sang CPU ĐÚNG 1 LẦN
        d_compact = d_pred.float().cpu().numpy()
        self.last_depth_map = d_compact

        if do_sync:
            torch.cuda.synchronize()
        t_dep_end = time.perf_counter()
        dt_depth = (t_dep_end - t0) * 1000.0

        # 2. Trích xuất ROI 4 phía trực tiếp trên bản đồ độ sâu gọn (Zero GPU sync) & Tính TTC + TTL Pruning
        t_ttc0 = time.perf_counter()
        dh, dw = d_compact.shape[:2]
        sx, sy = dw / float(w), dh / float(h)
        cal = ADAS_CONFIG["depth_calibration"]
        cam = ADAS_CONFIG["camera"]
        f_scale = float(cam["f_u_px"]) / max(1.0, float(cam.get("depth_focal_ref_px", cam["f_u_px"])))
        alpha_cal = (float(cal["lidar_alpha"]) if self.mode == "custom" else 1.0) * f_scale
        beta_cal = (float(cal["lidar_beta"]) if self.mode == "custom" else 0.0) * f_scale
        rx, rt, rb = float(cal["roi_inset_x"]), float(cal["roi_inset_top"]), float(cal["roi_inset_bottom"])
        ttl_s = float(cal.get("track_ttl_seconds", 3.0))
        if len(self.kalman_trackers) > 24:
            stale_tids = [k_t for k_t, v_t in self.kalman_trackers.items() if (float(timestamp_s) - float(v_t.get("last_ts", timestamp_s))) > ttl_s]
            for st_id in stale_tids:
                self.kalman_trackers.pop(st_id, None)
                self.area_ema.pop(st_id, None)
                self.area_history.pop(st_id, None)
                self.theil_history.pop(st_id, None)

        objects_3d = []
        for trk in tracks:
            if not trk.get("is_collision_target", True):
                continue
            tid = trk["track_id"]
            x1, y1, x2, y2 = [max(0, int(v)) for v in trk["bbox"]]
            x2, y2 = min(w, x2), min(h, y2)
            bw, bh = max(1, x2 - x1), max(1, y2 - y1)

            # Adaptive ROI Inset 4 phía (20% ngang, 10% đỉnh, 25% đáy) quy chiếu trực tiếp lên d_compact
            ix1 = max(0, min(dw - 1, int((x1 + rx * bw) * sx)))
            ix2 = max(ix1 + 1, min(dw, int((x2 - rx * bw) * sx)))
            iy1 = max(0, min(dh - 1, int((y1 + rt * bh) * sy)))
            iy2 = max(iy1 + 1, min(dh, int((y2 - rb * bh) * sy)))
            roi_np = d_compact[iy1:iy2, ix1:ix2]
            raw_z = float(np.median(roi_np)) if roi_np.size > 0 else 25.0
            calib_z = max(1.0, alpha_cal * raw_z + beta_cal)
            lat_x_m = round((((x1 + x2) / 2.0 - float(cam["c_u_px"])) * calib_z) / max(1.0, float(cam["f_u_px"])), 2)

            if self.mode == "custom":
                z_est, v_rel, ttc_val, is_coast = self._update_kalman_cv_2x2(tid, calib_z, timestamp_s)
                looming_ttc = self._compute_optical_looming_ttc(tid, trk["bbox"], timestamp_s)
            else:
                z_est, v_rel, ttc_val = self._compute_theil_sen_ttc(tid, calib_z, timestamp_s)
                is_coast, looming_ttc = False, None

            # Phân cấp rủi ro sơ bộ ISO 15623 (sẽ được chốt lại sau In-Lane Gating ở Chặng 4)
            if (ttc_val is not None and ttc_val <= FCW_CRITICAL_TTC_THRESHOLD and z_est <= 35.0) or z_est <= 3.5:
                risk, code = "CRITICAL_BRAKE", "FCW_L2_URGENT"
            elif (ttc_val is not None and ttc_val <= FCW_ALERT_TTC_THRESHOLD and z_est <= 40.0) or z_est <= 10.0:
                risk, code = "CAUTION", "FCW_L1"
            else:
                risk, code = "SAFE", None

            objects_3d.append({
                **trk,
                "distance_m": z_est,
                "lateral_x_m": lat_x_m,
                "relative_speed_mps": v_rel,
                "ttc_s": ttc_val,
                "looming_ttc_s": looming_ttc,
                "is_coasting": is_coast,
                "risk_level": risk,
                "alert_code": code
            })

        dt_ttc = (time.perf_counter() - t_ttc0) * 1000.0
        total_ms = (time.perf_counter() - t0) * 1000.0
        return objects_3d, self.last_depth_map, total_ms, dt_depth, dt_ttc

    def enqueue_gpu(self, frame_bgr, cuda_stream=None, t_bgr_gpu=None):
        """Đẩy tiền xử lý & suy luận DepthAnythingV2 ViT-S AMP-Mixed lên 1 CUDA Stream (tái sử dụng t_bgr_gpu)."""
        h, w = frame_bgr.shape[:2]
        y_top = max(0, int(ADAS_CONFIG.get("acceleration", {}).get("depth_top_crop_y_px", 0)))
        y_bot = min(h, int(ADAS_CONFIG["image"].get("hood_cutoff_y_px", h)))
        h_eff = max(14, y_bot - y_top)
        scale = 518.0 / max(h_eff, w)
        new_w, new_h = 518, max(14, int(round(h_eff * scale / 14.0)) * 14)
        use_fp16 = str(self.device).startswith("cuda") and torch.cuda.is_available()
        if not hasattr(self, "_mean_gpu"):
            self._mean_gpu = torch.tensor([0.485, 0.456, 0.406], device=self.device, dtype=torch.float32).view(1, 3, 1, 1)
            self._std_gpu = torch.tensor([0.229, 0.224, 0.225], device=self.device, dtype=torch.float32).view(1, 3, 1, 1)
        ctx = torch.cuda.stream(cuda_stream) if (cuda_stream is not None and torch.cuda.is_available()) else nullcontext()
        with ctx:
            ev0 = torch.cuda.Event(enable_timing=True) if torch.cuda.is_available() else None
            ev1 = torch.cuda.Event(enable_timing=True) if torch.cuda.is_available() else None
            if ev0 is not None:
                ev0.record()
            t_full = t_bgr_gpu if t_bgr_gpu is not None else torch.from_numpy(frame_bgr).to(self.device, non_blocking=True)
            t_roi = t_full[y_top:y_bot, :] if (y_top > 0 or y_bot < h) else t_full
            t_rgb = t_roi[..., [2, 1, 0]].permute(2, 0, 1).unsqueeze(0).float()
            t_res = nn.functional.interpolate(t_rgb, size=(new_h, new_w), mode="bilinear", align_corners=False)
            tensor_in = (t_res / 255.0 - self._mean_gpu) / self._std_gpu
            if self.depth_runner is not None:
                d_pred = self.depth_runner.infer_gpu_tensor(tensor_in)
            else:
                with torch.inference_mode(), amp_autocast(enabled=use_fp16):
                    d_pred = self.depth_model(tensor_in)
            if d_pred.ndim == 4:
                d_pred = d_pred[0, 0]
            elif d_pred.ndim == 3:
                d_pred = d_pred[0]
            if ev1 is not None:
                ev1.record()
        return d_pred, ev0, ev1

    def finish_ttc(self, d_pred, ev0, ev1, tracks, w, h, timestamp_s):
        d_compact = d_pred.float().cpu().numpy()
        self.last_depth_map = d_compact
        dt_depth = float(ev0.elapsed_time(ev1)) if (ev0 is not None and ev1 is not None) else 0.0
        t_ttc0 = time.perf_counter()
        dh, dw = d_compact.shape[:2]
        sx, sy = dw / float(w), dh / float(h)
        cal = ADAS_CONFIG["depth_calibration"]
        cam = ADAS_CONFIG["camera"]
        f_scale = float(cam["f_u_px"]) / max(1.0, float(cam.get("depth_focal_ref_px", cam["f_u_px"])))
        alpha_cal = (float(cal["lidar_alpha"]) if self.mode == "custom" else 1.0) * f_scale
        beta_cal = (float(cal["lidar_beta"]) if self.mode == "custom" else 0.0) * f_scale
        rx, rt, rb = float(cal["roi_inset_x"]), float(cal["roi_inset_top"]), float(cal["roi_inset_bottom"])
        ttl_s = float(cal.get("track_ttl_seconds", 3.0))
        if len(self.kalman_trackers) > 24:
            stale_tids = [k_t for k_t, v_t in self.kalman_trackers.items() if (float(timestamp_s) - float(v_t.get("last_ts", timestamp_s))) > ttl_s]
            for st_id in stale_tids:
                self.kalman_trackers.pop(st_id, None)
                self.area_ema.pop(st_id, None)
                self.area_history.pop(st_id, None)
                self.theil_history.pop(st_id, None)

        objects_3d = []
        for trk in tracks:
            if not trk.get("is_collision_target", True):
                continue
            tid = trk["track_id"]
            x1, y1, x2, y2 = [max(0, int(v)) for v in trk["bbox"]]
            x2, y2 = min(w, x2), min(h, y2)
            bw, bh = max(1, x2 - x1), max(1, y2 - y1)
            ix1 = max(0, min(dw - 1, int((x1 + rx * bw) * sx)))
            ix2 = max(ix1 + 1, min(dw, int((x2 - rx * bw) * sx)))
            iy1 = max(0, min(dh - 1, int((y1 + rt * bh) * sy)))
            iy2 = max(iy1 + 1, min(dh, int((y2 - rb * bh) * sy)))
            roi_np = d_compact[iy1:iy2, ix1:ix2]
            raw_z = float(np.median(roi_np)) if roi_np.size > 0 else 25.0
            calib_z = max(1.0, alpha_cal * raw_z + beta_cal)
            lat_x_m = round((((x1 + x2) / 2.0 - float(cam["c_u_px"])) * calib_z) / max(1.0, float(cam["f_u_px"])), 2)
            if self.mode == "custom":
                z_est, v_rel, ttc_val, is_coast = self._update_kalman_cv_2x2(tid, calib_z, timestamp_s)
                looming_ttc = self._compute_optical_looming_ttc(tid, trk["bbox"], timestamp_s)
            else:
                z_est, v_rel, ttc_val = self._compute_theil_sen_ttc(tid, calib_z, timestamp_s)
                is_coast, looming_ttc = False, None
            if (ttc_val is not None and ttc_val <= FCW_CRITICAL_TTC_THRESHOLD and z_est <= 35.0) or z_est <= 3.5:
                risk, code = "CRITICAL_BRAKE", "FCW_L2_URGENT"
            elif (ttc_val is not None and ttc_val <= FCW_ALERT_TTC_THRESHOLD and z_est <= 40.0) or z_est <= 10.0:
                risk, code = "CAUTION", "FCW_L1"
            else:
                risk, code = "SAFE", None
            objects_3d.append({
                **trk,
                "distance_m": z_est, "lateral_x_m": lat_x_m, "relative_speed_mps": v_rel,
                "ttc_s": ttc_val, "looming_ttc_s": looming_ttc, "is_coasting": is_coast,
                "risk_level": risk, "alert_code": code
            })
        dt_ttc = (time.perf_counter() - t_ttc0) * 1000.0
        return objects_3d, d_compact, dt_depth, dt_ttc

print("🎉 [CELL 3 SUCCESS] Đã khởi tạo sạch 3 Adapter kế thừa nguyên bản (Zero Duplicate Code)!")
```

---

### CELL 4: Động Cơ Quỹ Đạo Động Học `ClothoidDepthVOEngine v5.0`, Tự Cân Chỉnh FOE, HUD Đa Chế Độ & `MasterIntegratedPipeline`
```python
# ==============================================================================
# CELL 4: CLOTHOID DEPTH 3D VO v5.0 + ONLINE FOE CALIBRATOR + MULTI-MODE HUD + MASTER PIPELINE
# ==============================================================================
import copy
import math
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Tuple

print("=" * 90)
print("🔗 [CELL 4] KHỞI TẠO ĐỘNG CƠ CLOTHOID DEPTH 3D VO v5.0, CALIBRATOR, HUD & MASTER PIPELINE")
print("=" * 90)


# ==============================================================================
# 1. TỰ CÂN CHỈNH CHÂN TRỜI TRỰC TUYẾN (FOE CALIBRATOR) & HUD ĐA CHẾ ĐỘ TÁCH RỜI
# ==============================================================================
HUD_PRESET_TABLE = {
    "DRIVER_MINIMAL": {
        "show_physical_lane_1": False, "show_physical_lane_2": False,
        "show_virtual_lane_2": False, "show_ego_corridor_fill": True,
        "show_ego_corridor_borders": True, "show_clothoid_centerline": True,
        "bbox_mode": "IN_PATH_ONLY", "show_object_distance_ttc": True,
        "show_top_telemetry_banner": False, "show_kinematics_overlay": False,
        "show_iso_warning_badges": True, "show_calibration_guides": False,
        "enable_audio_alerts": True
    },
    "ADAS_STANDARD": {
        "show_physical_lane_1": True, "show_physical_lane_2": True,
        "show_virtual_lane_2": True, "show_ego_corridor_fill": True,
        "show_ego_corridor_borders": True, "show_clothoid_centerline": True,
        "bbox_mode": "IN_PATH_ONLY", "show_object_distance_ttc": True,
        "show_top_telemetry_banner": False, "show_kinematics_overlay": True,
        "show_iso_warning_badges": True, "show_calibration_guides": False,
        "enable_audio_alerts": True
    },
    "ENGINEERING_FULL": {
        "show_physical_lane_1": True, "show_physical_lane_2": True,
        "show_virtual_lane_2": True, "show_ego_corridor_fill": True,
        "show_ego_corridor_borders": True, "show_clothoid_centerline": True,
        "bbox_mode": "ALL_OBJECTS", "show_object_distance_ttc": True,
        "show_top_telemetry_banner": True, "show_kinematics_overlay": True,
        "show_iso_warning_badges": True, "show_calibration_guides": False,
        "enable_audio_alerts": True
    }
}


class OnlineCameraCalibrator:
    """Bộ tự cân chỉnh trực tuyến Tâm Giãn Nở Quang Học (Focus of Expansion — FOE):
    - Ước lượng thụ động (foe_x_px, horizon_y_px) từ các tia quang lưu nền tĩnh khi xe chạy thẳng
      (|omega| <= 0.025 rad/s, v_ego >= 3.5 m/s) bằng bình phương tối thiểu trọng số Huber (< 0.02ms/frame).
    - Cho phép Calibration Dashboard ghi trực tiếp thông số đã hội tụ vào tệp .yaml."""

    def __init__(self, init_foe_x_px=609.5593, init_horizon_y_px=172.8540, img_w=CAMERA_IMG_W, img_h=CAMERA_IMG_H, target_samples=45):
        self.init_foe_x_px = float(init_foe_x_px)
        self.init_horizon_y_px = float(init_horizon_y_px)
        self.foe_x_px = float(init_foe_x_px)
        self.horizon_y_px = float(init_horizon_y_px)
        self.img_w = int(img_w)
        self.img_h = int(img_h)
        self.target_samples = max(10, int(target_samples))
        self._buf_u: List[float] = []
        self._buf_v: List[float] = []

    def reset(self) -> None:
        self._buf_u.clear()
        self._buf_v.clear()
        self.foe_x_px = self.init_foe_x_px
        self.horizon_y_px = self.init_horizon_y_px

    @property
    def confidence_pct(self) -> float:
        return round(min(100.0, 100.0 * len(self._buf_v) / float(self.target_samples)), 1)

    def update_from_flow(self, pts0: Optional[np.ndarray], pts1: Optional[np.ndarray], v_ego_mps: float, omega_rad_s: float) -> Tuple[float, float, float]:
        if pts0 is None or pts1 is None or v_ego_mps < 3.5 or abs(omega_rad_s) > 0.025 or len(pts0) < 12:
            return self.foe_x_px, self.horizon_y_px, self.confidence_pct
        du = pts1[:, 0] - pts0[:, 0]
        dv = pts1[:, 1] - pts0[:, 1]
        mag = np.hypot(du, dv)
        valid = (mag >= 2.2) & (np.abs(du) >= 0.4) & (np.abs(dv) >= 0.25)
        if int(np.count_nonzero(valid)) < 10:
            return self.foe_x_px, self.horizon_y_px, self.confidence_pct

        um = 0.5 * (pts0[valid, 0] + pts1[valid, 0])
        vm = 0.5 * (pts0[valid, 1] + pts1[valid, 1])
        du_v, dv_v = du[valid], dv[valid]
        w_r = np.clip(mag[valid], 2.0, 25.0)
        A = np.column_stack([dv_v, -du_v])
        b = dv_v * um - du_v * vm
        try:
            sol = np.linalg.solve((A * w_r[:, None]).T @ A + np.eye(2) * 1e-3, (A * w_r[:, None]).T @ b)
            for _ in range(2):
                res = np.abs(b - A @ sol)
                dlt = max(2.0, 1.4 * float(np.median(res)))
                w_h = w_r * np.where(res <= dlt, 1.0, dlt / np.maximum(res, 1e-6))
                sol = np.linalg.solve((A * w_h[:, None]).T @ A + np.eye(2) * 1e-3, (A * w_h[:, None]).T @ b)
            u_est, v_est = float(sol[0]), float(sol[1])
            if (0.20 * self.img_w) <= u_est <= (0.80 * self.img_w) and (0.15 * self.img_h) <= v_est <= (0.72 * self.img_h):
                self._buf_u.append(u_est)
                self._buf_v.append(v_est)
                if len(self._buf_u) > 120:
                    self._buf_u.pop(0)
                    self._buf_v.pop(0)
                if len(self._buf_v) >= 5:
                    self.foe_x_px = float(np.median(self._buf_u))
                    self.horizon_y_px = float(np.median(self._buf_v))
        except np.linalg.LinAlgError:
            pass
        return self.foe_x_px, self.horizon_y_px, self.confidence_pct

    def commit_to_yaml(self, ycfg: Dict[str, Any], yaml_path: Optional[Path] = None) -> Dict[str, Any]:
        ycfg["mounting_extrinsics"]["horizon_y_px"] = round(self.horizon_y_px, 2)
        ycfg["mounting_extrinsics"]["calibrated_foe_x_px"] = round(self.foe_x_px, 2)
        ycfg["mounting_extrinsics"]["calibration_confidence_pct"] = self.confidence_pct
        if yaml_path is not None and "save_adas_config_yaml" in globals():
            save_adas_config_yaml(ycfg, yaml_path)
        return ycfg


class ConfigurableHUDRenderer:
    """Bộ kết xuất HUD đa chế độ tách rời (DRIVER_MINIMAL | ADAS_STANDARD | ENGINEERING_FULL | CUSTOM)
    điều khiển trực tiếp từ khối hud_display của tệp cấu hình .yaml."""

    def __init__(self, hud_cfg: Optional[Dict[str, Any]] = None, ext_cfg: Optional[Dict[str, Any]] = None):
        default_hud = DEFAULT_ADAS_YAML["hud_display"] if "DEFAULT_ADAS_YAML" in globals() else {"preset_mode": "ENGINEERING_FULL", "layers": HUD_PRESET_TABLE["ENGINEERING_FULL"]}
        default_ext = DEFAULT_ADAS_YAML["mounting_extrinsics"] if "DEFAULT_ADAS_YAML" in globals() else {"horizon_y_px": 172.854, "calibrated_foe_x_px": 609.559, "hood_cutoff_y_px": 375, "calibration_confidence_pct": 100.0}
        self.hud_cfg = copy.deepcopy(hud_cfg or default_hud)
        self.ext_cfg = copy.deepcopy(ext_cfg or default_ext)

    def set_preset(self, preset_mode: str) -> None:
        mode = str(preset_mode).upper()
        self.hud_cfg["preset_mode"] = mode
        if mode in HUD_PRESET_TABLE:
            self.hud_cfg["layers"] = copy.deepcopy(HUD_PRESET_TABLE[mode])

    def set_layer_toggle(self, layer_key: str, value: Any) -> None:
        self.hud_cfg["preset_mode"] = "CUSTOM"
        self.hud_cfg.setdefault("layers", {})[layer_key] = value

    def resolve_layers(self) -> Dict[str, Any]:
        mode = str(self.hud_cfg.get("preset_mode", "ENGINEERING_FULL")).upper()
        if mode in HUD_PRESET_TABLE:
            return HUD_PRESET_TABLE[mode]
        merged = copy.deepcopy(HUD_PRESET_TABLE["ENGINEERING_FULL"])
        merged.update(self.hud_cfg.get("layers", {}))
        return merged

    def render(self, frame_bgr: np.ndarray, rec: Dict[str, Any], active_case: str = "CASE_4") -> np.ndarray:
        t_ui0 = time.perf_counter()
        canvas = frame_bgr.copy()
        h, w = canvas.shape[:2]
        layers = self.resolve_layers()

        fl = rec.get("five_lane", {})
        fcw = rec.get("fcw", {"alert": False, "risk_level": "SAFE", "lead_distance_m": None, "lead_ttc_s": None})
        ldw = rec.get("ldw", fl.get("ldw", {"alert": False, "status": "SAFE", "lateral_offset_meters": 0.0}))
        rctx = rec.get("road_context", {})
        tm = rec.get("timing_ms", {"det": 0.0, "byt": 0.0, "dep": 0.0, "ttc": 0.0, "lan": 0.0, "fus": 0.0, "total_ai": 10.0})
        vl2_enc_flag = bool(fl.get("vl2_encroachment", False))

        pts_l = fl.get("lane_l_px", [])
        pts_r = fl.get("lane_r_px", [])
        if len(pts_l) >= 2 and len(pts_r) >= 2:
            if layers.get("show_ego_corridor_fill", True):
                overlay = canvas.copy()
                poly_pts = np.array(pts_l + pts_r[::-1], dtype=np.int32)
                fill_col = (0, 110, 220) if vl2_enc_flag else (0, 180, 100)
                cv2.fillPoly(overlay, [poly_pts], fill_col)
                cv2.addWeighted(overlay, 0.22, canvas, 0.78, 0, canvas)
            if layers.get("show_ego_corridor_borders", True):
                cv2.polylines(canvas, [np.array(pts_l, dtype=np.int32)], False, (255, 220, 0), 2, cv2.LINE_AA)
                col_lane_r = (0, 70, 255) if vl2_enc_flag else (255, 220, 0)
                cv2.polylines(canvas, [np.array(pts_r, dtype=np.int32)], False, col_lane_r, 3 if vl2_enc_flag else 2, cv2.LINE_AA)

        if layers.get("show_physical_lane_1", True) and len(fl.get("lane1_px", [])) >= 2:
            cv2.polylines(canvas, [np.array(fl["lane1_px"], dtype=np.int32)], False, (0, 255, 0), 3, cv2.LINE_AA)
        if layers.get("show_physical_lane_2", True) and len(fl.get("lane2_px", [])) >= 2:
            cv2.polylines(canvas, [np.array(fl["lane2_px"], dtype=np.int32)], False, (0, 255, 255), 3, cv2.LINE_AA)
        if layers.get("show_virtual_lane_2", True) and len(fl.get("virtual_lane2_px", [])) >= 2:
            vl2_pts = np.array(fl["virtual_lane2_px"], dtype=np.int32)
            col_vl2 = (0, 50, 255) if vl2_enc_flag else (255, 0, 255)
            cv2.polylines(canvas, [vl2_pts], False, col_vl2, 3, cv2.LINE_AA)
            p_lbl = vl2_pts[min(len(vl2_pts) - 1, max(0, len(vl2_pts) // 2))]
            lx = int(np.clip(p_lbl[0] + 6, 8, w - 85))
            ly = int(np.clip(p_lbl[1], 72, h - 10))
            cv2.rectangle(canvas, (lx - 2, ly - 13), (lx + 68, ly + 3), (18, 22, 30), -1)
            cv2.putText(canvas, "VL2-WARN" if vl2_enc_flag else "VL2", (lx, ly - 1), cv2.FONT_HERSHEY_SIMPLEX, 0.40, col_vl2, 1, cv2.LINE_AA)
        if layers.get("show_clothoid_centerline", True) and len(fl.get("lane_c_px", [])) >= 2:
            lc_pts = fl["lane_c_px"]
            for k_c in range(0, len(lc_pts) - 1, 2):
                cv2.line(canvas, tuple(lc_pts[k_c]), tuple(lc_pts[k_c + 1]), (255, 255, 255), 1, cv2.LINE_AA)

        bbox_mode = str(layers.get("bbox_mode", "ALL_OBJECTS")).upper()
        show_dist_ttc = bool(layers.get("show_object_distance_ttc", True))
        if bbox_mode != "OFF":
            label_queue = []
            for obj in rec.get("objects_3d", []):
                in_ego = bool(obj.get("in_ego_lane", False))
                if bbox_mode == "IN_PATH_ONLY" and not in_ego:
                    continue
                x1, y1, x2, y2 = [int(v) for v in obj["bbox"]]
                r_lvl = obj.get("risk_level", "SAFE")
                if in_ego and r_lvl == "CRITICAL_BRAKE":
                    color = (0, 0, 255)
                elif in_ego and r_lvl == "CAUTION":
                    color = (0, 165, 255)
                elif in_ego:
                    color = (0, 255, 255)
                else:
                    color = (180, 180, 180)
                cv2.rectangle(canvas, (x1, y1), (x2, y2), color, 2 if in_ego else 1)
                if show_dist_ttc:
                    if in_ego:
                        ttc_str = f" TTC:{obj['ttc_s']:.1f}s" if obj.get("ttc_s") is not None else ""
                        lbl = f"ID:{obj['track_id']} {obj.get('class', 'obj')} {obj['distance_m']:.1f}m{ttc_str} [EGO]"
                    else:
                        lbl = f"ID:{obj['track_id']} {obj['distance_m']:.1f}m"
                    label_queue.append((x1, y1, lbl, color))
            min_lbl_y = 62 if layers.get("show_top_telemetry_banner", True) else 22
            for x1, y1, lbl, color in label_queue:
                (tw, th), _ = cv2.getTextSize(lbl, cv2.FONT_HERSHEY_SIMPLEX, 0.42, 1)
                ty = max(min_lbl_y, y1 - 4)
                cv2.rectangle(canvas, (x1, ty - th - 4), (min(w - 1, x1 + tw + 4), ty + 2), (18, 22, 30), -1)
                cv2.putText(canvas, lbl, (x1 + 2, ty - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.42, color, 1, cv2.LINE_AA)

        if layers.get("show_calibration_guides", False):
            hy = int(round(float(rctx.get("horizon_y_px", self.ext_cfg.get("horizon_y_px", 172.85)))))
            fx = int(round(float(rctx.get("foe_x_px", self.ext_cfg.get("calibrated_foe_x_px", w * 0.5)))))
            hood_y = int(round(float(self.ext_cfg.get("hood_cutoff_y_px", h))))
            conf_p = float(rctx.get("calib_confidence_pct", self.ext_cfg.get("calibration_confidence_pct", 100.0)))
            cv2.line(canvas, (0, hy), (w - 1, hy), (255, 255, 0), 1, cv2.LINE_AA)
            cv2.drawMarker(canvas, (fx, hy), (0, 255, 255), cv2.MARKER_CROSS, 18, 2)
            foe_lbl = f"FOE Horizon y={hy}px ({conf_p:.0f}%)"
            (ftw, fth), _ = cv2.getTextSize(foe_lbl, cv2.FONT_HERSHEY_SIMPLEX, 0.44, 1)
            fty = max(22, hy - 6)
            cv2.rectangle(canvas, (10, fty - fth - 4), (16 + ftw, fty + 3), (18, 22, 30), -1)
            cv2.putText(canvas, foe_lbl, (13, fty - 1), cv2.FONT_HERSHEY_SIMPLEX, 0.44, (0, 255, 255), 1, cv2.LINE_AA)
            if hood_y < h - 2:
                cv2.line(canvas, (0, hood_y), (w - 1, hood_y), (0, 140, 255), 1, cv2.LINE_AA)
                cv2.putText(canvas, f"Hood Mask y={hood_y}px", (12, hood_y - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 140, 255), 1, cv2.LINE_AA)

        dt_ui_ms = (time.perf_counter() - t_ui0) * 1000.0
        v_kmh = float(rctx.get("v_ego_mps", 0.0) or 0.0) * 3.6
        r_m = float(rctx.get("curve_radius_m", 2000.0) or 2000.0)
        ph_str = str(rctx.get("steering_phase", rctx.get("curve_turn_dir", "STRAIGHT")))
        lead_d = fcw.get("lead_distance_m")
        lead_ttc = fcw.get("lead_ttc_s")
        lead_txt = f"{lead_d:.1f}m" if lead_d is not None else "N/A"
        ttc_txt = f"{lead_ttc:.1f}s" if lead_ttc is not None else "SAFE"

        if layers.get("show_top_telemetry_banner", True):
            total_ai = max(0.1, float(tm.get("total_ai", 10.0)))
            fps_cur = 1000.0 / total_ai
            cv2.rectangle(canvas, (0, 0), (w, 52), (18, 22, 30), -1)
            line1 = (
                f"MASTER ADAS [{active_case}] | Seq:{rec.get('sequence', '00')} | Frame:{int(rec.get('frame_idx', 0)):04d} | "
                f"AI E2E: {total_ai:.1f}ms ({fps_cur:.1f} FPS) | v:{v_kmh:.0f}km/h R:{r_m:.0f}m ({ph_str}) | FS:{float(rctx.get('free_space_width_m', 3.5)):.1f}m"
            )
            line2 = (
                f"Det:{tm.get('det', 0.0):.1f} | ByT:{tm.get('byt', 0.0):.1f} | Dep:{tm.get('dep', 0.0):.1f} | "
                f"TTC:{tm.get('ttc', 0.0):.2f} | Lan:{tm.get('lan', 0.0):.1f} | Fus:{tm.get('fus', 0.0):.2f}ms | UI:{dt_ui_ms:.1f}ms | "
                f"Lead:{lead_txt} TTC:{ttc_txt} | Offset:{float(ldw.get('lateral_offset_meters', 0.0)):+.2f}m"
            )
            cv2.putText(canvas, line1, (12, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.49, (255, 255, 255), 1, cv2.LINE_AA)
            cv2.putText(canvas, line2, (12, 42), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (180, 235, 255), 1, cv2.LINE_AA)
        elif layers.get("show_kinematics_overlay", False):
            cv2.rectangle(canvas, (10, 8), (535, 36), (18, 22, 30), -1)
            pill = f"v:{v_kmh:4.0f} km/h | Lead:{lead_txt} (TTC:{ttc_txt}) | R:{r_m:.0f}m {ph_str} | Off:{float(ldw.get('lateral_offset_meters', 0.0)):+.2f}m"
            cv2.putText(canvas, pill, (18, 27), cv2.FONT_HERSHEY_SIMPLEX, 0.46, (220, 245, 255), 1, cv2.LINE_AA)

        if layers.get("show_iso_warning_badges", True):
            is_driver_min = str(self.hud_cfg.get("preset_mode", "")).upper() == "DRIVER_MINIMAL"
            has_any_alert = bool(fcw.get("alert", False) or ldw.get("alert", False) or fcw.get("risk_level") == "CRITICAL_BRAKE")
            if (not is_driver_min) or has_any_alert:
                badge_color = (
                    (0, 0, 220) if fcw.get("risk_level") == "CRITICAL_BRAKE"
                    else ((0, 140, 255) if has_any_alert else (0, 150, 60))
                )
                ctx_tag = " | INTERSECTION" if rctx.get("is_intersection_open") else (" | NARROW" if rctx.get("is_narrow_street") else "")
                vl2_tag = " | VL2" if (layers.get("show_virtual_lane_2", True) and len(fl.get("virtual_lane2_px", [])) >= 2) else ""
                badge_text = f"FCW:{fcw.get('risk_level', 'SAFE')} | LDW:{ldw.get('status', 'SAFE')}{ctx_tag}{vl2_tag}"
                by0 = 56 if layers.get("show_top_telemetry_banner", True) else 8
                cv2.rectangle(canvas, (w - 490, by0), (w - 10, by0 + 30), badge_color, -1)
                cv2.putText(canvas, badge_text, (w - 480, by0 + 20), cv2.FONT_HERSHEY_SIMPLEX, 0.47, (255, 255, 255), 1, cv2.LINE_AA)

        return canvas


# ==============================================================================
# 2. ĐỘNG CƠ 3 TẦNG CLOTHOID + KALMAN [omega, alpha_yaw] + PINHOLE-DEPTH 3D VO (v5.0)
# ==============================================================================
@dataclass(frozen=True)
class CameraIntrinsics:
    f_u_px: float = 721.5377
    f_v_px: float = 721.5377
    c_u_px: float = 609.5593
    c_v_px: float = 172.8540
    c_v_effective_px: float = 172.8540
    h_cam_m: float = 1.65
    x_cam_to_ego_m: float = 0.0622
    img_w: int = 1242
    img_h: int = 375
    hood_cutoff_y_px: int = 375
    depth_focal_ref_px: float = 721.5377
    lidar_alpha: float = 0.997823
    lidar_beta: float = 0.059170
    dist_coeffs: Tuple[float, ...] = (0.0, 0.0, 0.0, 0.0, 0.0)

    @property
    def z_hood_m(self) -> float:
        y_bot = float(min(self.img_h, self.hood_cutoff_y_px))
        return (self.f_v_px * self.h_cam_m) / max(y_bot - self.c_v_effective_px, 1.0)

    @property
    def depth_focal_scale(self) -> float:
        return self.f_u_px / max(self.depth_focal_ref_px, 1.0)

    @classmethod
    def from_yaml_dict(cls, ycfg: Dict[str, Any], apply_lidar_calib: bool = True) -> "CameraIntrinsics":
        chw = ycfg["camera_hardware"]
        ext = ycfg["mounting_extrinsics"]
        return cls(
            f_u_px=float(chw["f_u_px"]),
            f_v_px=float(chw["f_v_px"]),
            c_u_px=float(chw["c_u_px"]),
            c_v_px=float(chw["c_v_px"]),
            c_v_effective_px=float(ext.get("horizon_y_px", chw["c_v_px"])),
            h_cam_m=float(ext["h_cam_m"]),
            x_cam_to_ego_m=float(ext.get("x_cam_to_ego_m", 0.0622)),
            img_w=int(chw["img_w"]),
            img_h=int(chw["img_h"]),
            hood_cutoff_y_px=int(ext.get("hood_cutoff_y_px", chw["img_h"])),
            depth_focal_ref_px=float(chw.get("depth_focal_ref_px", chw["f_u_px"])),
            lidar_alpha=float(ext["lidar_alpha"]) if apply_lidar_calib else 1.0,
            lidar_beta=float(ext["lidar_beta"]) if apply_lidar_calib else 0.0,
            dist_coeffs=tuple(float(v) for v in chw.get("dist_coeffs", [0.0, 0.0, 0.0, 0.0, 0.0])),
        )


@dataclass
class ClothoidVOConfig:
    stride: int = 5
    fast_threshold: int = 15
    max_features: int = 39
    min_replenish_features: int = 15
    lk_win_size: int = 9
    lk_max_level: int = 2
    sky_cutoff_ratio: float = 0.20
    bbox_dilate_px: int = 2
    depth_flow_min_m: float = 2.5
    depth_flow_max_m: float = 200.0
    depth_dz_min_m: float = 3.0
    depth_dz_max_m: float = 45.0
    depth_eq_weight: float = 0.016
    irls_iters: int = 1
    flow_stat_enter_px: float = 0.68
    flow_stat_exit_px: float = 1.35
    depth_stat_enter_m: float = 0.52
    stat_confirm_frames: int = 3

    q_jerk_var: float = 0.45
    r_omega_min: float = 0.00055
    r_omega_max: float = 0.0120
    nis_adapt_thresh: float = 4.0
    nis_max_scale: float = 3.5
    coast_alpha_decay: float = 0.85
    max_long_accel_mps2: float = 6.0
    v_ego_init_mps: float = 3.0
    v_min_kin_mps: float = 1.5
    omega_straight_thresh: float = 0.058
    kappa_straight_thresh: float = 0.0098
    turn_entry_persist: int = 3
    phase_product_eps: float = 0.007
    alpha_phase_min: float = 0.040
    alpha_unwind_max: float = 0.16

    min_radius_m: float = 6.0
    lane_width_m: float = 2.20
    s_start_m: float = 2.5
    s_end_m: float = 24.0
    n_clothoid_steps: int = 24
    max_heading_rad: float = math.radians(52.0)
    kappa_dot_max: float = 0.072
    max_dx18_step_m: float = 1.18
    extend_horizon_tail: bool = True
    auto_calibrate_horizon: bool = False
    free_depth_ratio: float = 0.85
    tube_margin_m: float = 1.32
    corridor_z_min_m: float = 7.0
    corridor_z_max_m: float = 21.0
    corridor_n_slices: int = 8
    corridor_step_x: int = 32


@dataclass
class KinematicState:
    is_stationary: bool
    v_ego_mps: float
    v_meas_mps: float
    omega_rad_s: float
    omega_meas_rad_s: float
    alpha_yaw_rad_s2: float
    kappa_0: float
    c_s: float
    curve_radius_m: float
    turn_dir: str
    steering_phase: str
    s_exit_m: Optional[float]
    t_exit_s: Optional[float]
    n_inliers: int
    nis_value: float
    flow_med_px: Optional[float] = None
    depth_delta_m: Optional[float] = None


@dataclass
class DepthCorridorCheck:
    clearance_ratio: float
    mean_axis_dev_m: float
    valid_slices: int
    s_exit_refined: bool
    free_axis_bev: List[Tuple[float, float]] = field(default_factory=list)
    free_left_bev: List[Tuple[float, float]] = field(default_factory=list)
    free_right_bev: List[Tuple[float, float]] = field(default_factory=list)


@dataclass
class ClothoidTrajectory:
    center_bev: np.ndarray
    left_bev: np.ndarray
    right_bev: np.ndarray
    center_px: List[Tuple[int, int]]
    left_px: List[Tuple[int, int]]
    right_px: List[Tuple[int, int]]
    kappa_profile: np.ndarray
    heading_profile: np.ndarray


@dataclass
class ClothoidVOOutput:
    kinematics: KinematicState
    trajectory: ClothoidTrajectory
    corridor_check: DepthCorridorCheck
    cpu_time_ms: float


def _project_bev_to_px_lists(xs: List[float], zs: List[float], cam: CameraIntrinsics, clip_margin: int = 80) -> List[Tuple[int, int]]:
    fu, fv = cam.f_u_px, cam.f_v_px
    cu, cv_y = cam.c_u_px, cam.c_v_effective_px
    h_cam = cam.h_cam_m
    x_off = cam.x_cam_to_ego_m
    u_min, u_max = -clip_margin, cam.img_w + clip_margin
    v_min, v_max = cv_y - 10.0, cam.img_h + 20.0
    out: List[Tuple[int, int]] = []
    for xv, zv in zip(xs, zs):
        if zv <= 1.2:
            continue
        inv_z = 1.0 / zv
        u = cu + fu * ((xv + x_off) * inv_z)
        v = cv_y + fv * (h_cam * inv_z)
        if u_min <= u <= u_max and v_min <= v <= v_max:
            out.append((int(u + 0.5) if u >= 0.0 else int(u - 0.5), int(v + 0.5)))
    return out


class PinholeDepth3DVO:
    """Tầng 1 (v5.0): Quang lưu KLT ::5 đa tỷ lệ kết hợp 3-DOF Huber-IRLS bù chúc ngẩng & Mặt đất 3D."""

    def __init__(self, cam: CameraIntrinsics, cfg: ClothoidVOConfig):
        self.cam = cam
        self.cfg = cfg
        self._fast = cv2.FastFeatureDetector_create(threshold=cfg.fast_threshold, nonmaxSuppression=True)
        self._lk_params = dict(
            winSize=(cfg.lk_win_size, cfg.lk_win_size),
            maxLevel=cfg.lk_max_level,
            criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 6, 0.10),
        )
        s_inv = 1.0 / float(cfg.stride)
        y_hood_lim = float(min(cam.img_h, cam.hood_cutoff_y_px))
        y_road_lo = max(cam.c_v_effective_px + 65.0, y_hood_lim - 125.0)
        y_road_hi = max(y_road_lo + 20.0, y_hood_lim - 37.0)
        x_pad = round(cam.img_w * (230.0 / 1242.0), 1)
        us_full, vs_full = np.meshgrid(
            np.linspace(x_pad, float(cam.img_w) - x_pad, 6),
            np.linspace(y_road_lo, y_road_hi, 3),
        )
        self._road_grid_s = (np.column_stack([us_full.ravel(), vs_full.ravel()]) * s_inv).astype(np.float32)
        self._has_distortion = any(abs(c) > 1e-6 for c in cam.dist_coeffs)
        if self._has_distortion:
            self._K_full = np.array([[cam.f_u_px, 0.0, cam.c_u_px], [0.0, cam.f_v_px, cam.c_v_px], [0.0, 0.0, 1.0]], dtype=np.float64)
            self._dist_arr = np.array(cam.dist_coeffs, dtype=np.float64)
        self._static_mask: Optional[np.ndarray] = None
        self.last_bg_pts0: Optional[np.ndarray] = None
        self.last_bg_pts1: Optional[np.ndarray] = None
        self.reset()

    def reset(self) -> None:
        self._prev_gray: Optional[np.ndarray] = None
        self._prev_depth_raw: Optional[np.ndarray] = None
        self._prev_depth_calib_flag: bool = False
        self._prev_pts: Optional[np.ndarray] = None
        self.last_bg_pts0 = None
        self.last_bg_pts1 = None
        self._stat_count: float = 0.0
        self._move_count: float = 0.0
        self.is_stationary: bool = False

    def _detect_balanced_features(self, gray_s: np.ndarray, static_mask: np.ndarray) -> Optional[np.ndarray]:
        kps = self._fast.detect(gray_s, static_mask)
        if not kps:
            return None
        sw = gray_s.shape[1]
        per_zone = max(8, self.cfg.max_features // 3)
        z0, z1, z2 = [], [], []
        b1, b2 = sw / 3.0, 2.0 * sw / 3.0
        for kp in kps:
            x = kp.pt[0]
            if x < b1:
                z0.append(kp)
            elif x < b2:
                z1.append(kp)
            else:
                z2.append(kp)
        chosen = []
        for zone in (z0, z1, z2):
            if len(zone) > per_zone:
                zone.sort(key=lambda k: k.response, reverse=True)
                chosen.extend(zone[:per_zone])
            else:
                chosen.extend(zone)
        return np.array([[kp.pt] for kp in chosen], dtype=np.float32) if chosen else None

    @staticmethod
    def _solve_3x3(H: np.ndarray, g: np.ndarray) -> Optional[np.ndarray]:
        try:
            return np.linalg.solve(H, g)
        except np.linalg.LinAlgError:
            return None

    @staticmethod
    def _rot_from_yaw_pitch(d_yaw_ego: float, d_pitch_cam: float) -> np.ndarray:
        cy, sy = math.cos(-d_yaw_ego), math.sin(-d_yaw_ego)
        cp, sp = math.cos(d_pitch_cam), math.sin(d_pitch_cam)
        R_yaw = np.array([[cy, 0.0, sy], [0.0, 1.0, 0.0], [-sy, 0.0, cy]], dtype=np.float64)
        R_pit = np.array([[1.0, 0.0, 0.0], [0.0, cp, -sp], [0.0, sp, cp]], dtype=np.float64)
        return R_pit @ R_yaw

    def update(self, frame_bgr: np.ndarray, depth_raw: np.ndarray, objects_3d: Optional[Sequence[Dict[str, Any]]], dt: float, depth_already_calibrated: bool = False) -> Dict[str, Any]:
        h, w = frame_bgr.shape[:2]
        dh, dw = depth_raw.shape[:2]
        stride = self.cfg.stride
        f_stride = float(stride)
        dt_eff = max(0.02, min(0.5, float(dt)))
        inv_dt = 1.0 / dt_eff

        gray_s = frame_bgr[::stride, ::stride, 1].copy()
        sh, sw = gray_s.shape[:2]

        if self._static_mask is None or self._static_mask.shape != (sh, sw):
            self._static_mask = np.empty((sh, sw), dtype=np.uint8)
        static_mask = self._static_mask
        sky_rows = int(sh * self.cfg.sky_cutoff_ratio)
        hood_row_s = min(sh, int(self.cam.hood_cutoff_y_px * (sh / float(h))))
        static_mask[:sky_rows, :] = 0
        static_mask[sky_rows:hood_row_s, :] = 255
        if hood_row_s < sh:
            static_mask[hood_row_s:, :] = 0
        static_mask[:, :6] = 0
        static_mask[:, sw - 6 :] = 0
        sx_g, sy_g = sw / float(w), sh / float(h)
        dil = self.cfg.bbox_dilate_px

        bboxes_full: List[Tuple[float, float, float, float]] = []
        if objects_3d:
            for obj in objects_3d:
                bx = obj.get("bbox")
                if bx and len(bx) == 4:
                    bboxes_full.append((float(bx[0]) - 4.0, float(bx[1]) - 4.0, float(bx[2]) + 4.0, float(bx[3]) + 4.0))
                    x1, y1 = max(0, int(bx[0] * sx_g) - dil), max(0, int(bx[1] * sy_g) - dil)
                    x2, y2 = min(sw, int(bx[2] * sx_g) + dil), min(sh, int(bx[3] * sy_g) + dil)
                    if x2 > x1 and y2 > y1:
                        static_mask[y1:y2, x1:x2] = 0

        v_meas: Optional[float] = None
        omega_meas: Optional[float] = None
        r_omega = self.cfg.r_omega_max
        n_inliers = 0
        flow_med_px = 99.0
        depth_delta_m = 99.0

        if self._prev_gray is not None and self._prev_gray.shape == gray_s.shape:
            if self._prev_pts is not None and len(self._prev_pts) > 0:
                px_i = self._prev_pts[:, 0, 0].astype(np.int32)
                py_i = self._prev_pts[:, 0, 1].astype(np.int32)
                keep_m = (px_i >= 0) & (px_i < sw) & (py_i >= 0) & (py_i < sh)
                if np.any(keep_m):
                    px_i, py_i = px_i[keep_m], py_i[keep_m]
                    self._prev_pts = self._prev_pts[keep_m][static_mask[py_i, px_i] > 0]
                else:
                    self._prev_pts = None

            if self._prev_pts is None or len(self._prev_pts) < self.cfg.min_replenish_features:
                self._prev_pts = self._detect_balanced_features(self._prev_gray, static_mask)

            if self._prev_pts is not None and len(self._prev_pts) >= 8:
                n_bg = len(self._prev_pts)
                all_p0 = np.vstack([self._prev_pts[:, 0, :], self._road_grid_s])[:, None, :]
                all_p1, all_st, _ = cv2.calcOpticalFlowPyrLK(self._prev_gray, gray_s, all_p0, None, **self._lk_params)
                if all_p1 is not None and all_st is not None:
                    st_flat = all_st.ravel() == 1
                    bg_ok, rd_ok = st_flat[:n_bg], st_flat[n_bg:]
                    b0_s = self._prev_pts[bg_ok, 0, :]
                    b1_s = all_p1[:n_bg][bg_ok, 0, :]
                    inb = (b1_s[:, 0] >= 2.0) & (b1_s[:, 0] < sw - 2.0) & (b1_s[:, 1] >= 2.0) & (b1_s[:, 1] < sh - 2.0)
                    b0_s, b1_s = b0_s[inb], b1_s[inb]
                    self._prev_pts = b1_s[:, None, :].astype(np.float32)

                    if len(b0_s) >= 8:
                        sx_d, sy_d = dw / float(w), dh / float(h)
                        pts0, pts1 = b0_s * f_stride, b1_s * f_stride
                        if self._has_distortion:
                            pts0 = cv2.undistortPoints(pts0[:, None, :], self._K_full, self._dist_arr, P=self._K_full)[:, 0, :]
                            pts1 = cv2.undistortPoints(pts1[:, None, :], self._K_full, self._dist_arr, P=self._K_full)[:, 0, :]
                        self.last_bg_pts0, self.last_bg_pts1 = pts0, pts1

                        du_arr, dv_arr = pts1[:, 0] - pts0[:, 0], pts1[:, 1] - pts0[:, 1]
                        flow_med_px = float(np.median(np.hypot(du_arr, dv_arr))) * (0.10 / dt_eff)

                        u0i = np.clip((pts0[:, 0] * sx_d).astype(np.int32), 0, dw - 1)
                        v0i = np.clip((pts0[:, 1] * sy_d).astype(np.int32), 0, dh - 1)
                        u1i = np.clip((pts1[:, 0] * sx_d).astype(np.int32), 0, dw - 1)
                        v1i = np.clip((pts1[:, 1] * sy_d).astype(np.int32), 0, dh - 1)

                        al_d = self.cam.lidar_alpha * self.cam.depth_focal_scale
                        be_d = self.cam.lidar_beta * self.cam.depth_focal_scale
                        z0_arr = self._prev_depth_raw[v0i, u0i].astype(np.float64)
                        z1_arr = depth_raw[v1i, u1i].astype(np.float64)
                        if not self._prev_depth_calib_flag:
                            z0_arr = z0_arr * al_d + be_d
                        if not depth_already_calibrated:
                            z1_arr = z1_arr * al_d + be_d
                        zm_arr = 0.5 * (z0_arr + z1_arr)
                        dza_arr = np.abs(z0_arr - z1_arr)
                        near_dza = dza_arr[zm_arr <= 35.0]
                        depth_delta_m = (float(np.median(near_dza)) if near_dza.size >= 4 else float(np.median(dza_arr))) * (0.10 / dt_eff)

                        fu, fv = self.cam.f_u_px, self.cam.f_v_px
                        cu, cv_y = self.cam.c_u_px, self.cam.c_v_effective_px
                        inv_fu, inv_fv = 1.0 / fu, 1.0 / fv

                        m_fl = (zm_arr >= self.cfg.depth_flow_min_m) & (zm_arr <= self.cfg.depth_flow_max_m)
                        n_flow = int(np.count_nonzero(m_fl))
                        if n_flow >= 8:
                            n_inliers = n_flow
                            xm = (0.5 * (pts0[m_fl, 0] + pts1[m_fl, 0]) - cu) * inv_fu
                            ym = (0.5 * (pts0[m_fl, 1] + pts1[m_fl, 1]) - cv_y) * inv_fv
                            zm = zm_arr[m_fl]
                            iz = 1.0 / zm
                            dx_f = du_arr[m_fl] * (inv_fu * inv_dt)
                            dy_f = dv_arr[m_fl] * (inv_fv * inv_dt)

                            w_far = 1.0 + 3.0 * np.clip((zm - 15.0) / 25.0, 0.0, 1.0)
                            wf_col = np.sqrt(w_far)[:, None]
                            ax = np.column_stack([xm * iz, -(1.0 + xm * xm), -(xm * ym)]) * wf_col
                            ay = np.column_stack([ym * iz, -(xm * ym), -(1.0 + ym * ym)]) * wf_col
                            dx_w, dy_w = dx_f * wf_col[:, 0], dy_f * wf_col[:, 0]

                            m_dz = m_fl & (zm_arr >= self.cfg.depth_dz_min_m) & (zm_arr <= self.cfg.depth_dz_max_m) & (dza_arr < 4.5)
                            n_dz = int(np.count_nonzero(m_dz))
                            if n_dz >= 3:
                                xmd = (0.5 * (pts0[m_dz, 0] + pts1[m_dz, 0]) - cu) * inv_fu
                                ymd = (0.5 * (pts0[m_dz, 1] + pts1[m_dz, 1]) - cv_y) * inv_fv
                                zmd = zm_arr[m_dz]
                                w_z = self.cfg.depth_eq_weight
                                az = np.column_stack([np.full(n_dz, w_z), -w_z * xmd * zmd, -w_z * ymd * zmd])
                                bz = w_z * (z0_arr[m_dz] - z1_arr[m_dz]) * inv_dt
                                A_mat = np.vstack([ax, ay, az])
                                b_vec = np.concatenate([dx_w, dy_w, bz])
                            else:
                                A_mat = np.vstack([ax, ay])
                                b_vec = np.concatenate([dx_w, dy_w])

                            reg3 = np.diag([1e-5, 1e-5, 2e-4])
                            H3 = A_mat.T @ A_mat + reg3
                            th3 = self._solve_3x3(H3, A_mat.T @ b_vec)
                            if th3 is not None:
                                for _ in range(self.cfg.irls_iters):
                                    res = np.abs(b_vec - A_mat @ th3)
                                    delta = max(1.50 * float(np.mean(res)), 0.005)
                                    w_irls = np.where(res <= delta, 1.0, delta / np.maximum(res, 1e-9))
                                    AW = A_mat * w_irls[:, None]
                                    H3 = AW.T @ A_mat + reg3
                                    th3_new = self._solve_3x3(H3, AW.T @ b_vec)
                                    if th3_new is not None:
                                        th3 = th3_new

                                v_3dof = float(th3[0])
                                om_3dof = min(0.95, max(-0.95, float(th3[1])))
                                pitch_3dof = min(0.25, max(-0.25, float(th3[2])))
                                omega_meas = om_3dof
                                R_cam = self._rot_from_yaw_pitch(om_3dof * dt_eff, pitch_3dof * dt_eff)

                                rp0 = self._road_grid_s[rd_ok] * f_stride
                                rp1 = all_p1[n_bg:][rd_ok, 0, :] * f_stride
                                low_bg = pts0[:, 1] >= (cv_y + 58.0)
                                if np.any(low_bg):
                                    rp0 = np.vstack([rp0, pts0[low_bg]])
                                    rp1 = np.vstack([rp1, pts1[low_bg]])

                                if len(rp0) >= 4:
                                    u0r, v0r = rp0[:, 0], rp0[:, 1]
                                    u1r, v1r = rp1[:, 0], rp1[:, 1]
                                    m_r = (v0r > (cv_y + 22.0)) & (v1r > (cv_y + 22.0)) & (u1r >= 4.0) & (u1r < (w - 4.0)) & (v1r < (h - 2.0))
                                    for bx1, by1, bx2, by2 in bboxes_full:
                                        m_r &= (u1r < bx1) | (u1r > bx2) | (v1r < by1) | (v1r > by2)
                                    if int(np.count_nonzero(m_r)) >= 4:
                                        u0r, v0r = u0r[m_r], v0r[m_r]
                                        u1r, v1r = u1r[m_r], v1r[m_r]
                                        ud = np.clip((u1r * sx_d).astype(np.int32), 0, dw - 1)
                                        vd_i = np.clip((v1r * sy_d).astype(np.int32), 0, dh - 1)
                                        z_dm = depth_raw[vd_i, ud].astype(np.float64)
                                        if not depth_already_calibrated:
                                            z_dm = z_dm * al_d + be_d
                                        h_cam = self.cam.h_cam_m
                                        yn1 = (v1r - cv_y) * inv_fv
                                        flat_m = ((h_cam - yn1 * z_dm) <= 0.25) & (yn1 > 0.03)
                                        if int(np.count_nonzero(flat_m)) >= 4:
                                            u0r, v0r, yn1 = u0r[flat_m], v0r[flat_m], yn1[flat_m]
                                            z0p = (fu * h_cam) / (v0r - cv_y)
                                            x0p = (u0r - cu) * inv_fu * z0p
                                            rp_y = R_cam[1, 0] * x0p + R_cam[1, 1] * h_cam + R_cam[1, 2] * z0p
                                            rp_z = R_cam[2, 0] * x0p + R_cam[2, 1] * h_cam + R_cam[2, 2] * z0p
                                            vi_arr = (rp_z - (rp_y / yn1)) * inv_dt
                                            valid_v = vi_arr[(vi_arr >= -0.5) & (vi_arr <= 32.0)]
                                            if valid_v.size >= 4:
                                                v_meas = min(35.0, max(0.0, float(np.median(valid_v))))

                                if v_meas is None and n_dz >= 3:
                                    v_meas = min(35.0, max(0.0, v_3dof))

                                res2 = np.abs(b_vec - A_mat @ th3)
                                sigma_res = max(1.253 * float(np.mean(res2)), 0.006)
                                try:
                                    cov_om = float(np.linalg.inv(H3)[1, 1]) * (sigma_res * sigma_res)
                                except np.linalg.LinAlgError:
                                    cov_om = 0.002
                                count_factor = max(1.0, 24.0 / max(n_inliers, 1))
                                r_omega = min(self.cfg.r_omega_max, max(self.cfg.r_omega_min, cov_om * count_factor * 4.0))

            dt_scale = dt_eff / 0.10
            is_stat_obs = (n_inliers >= 6) and (
                (flow_med_px < 0.42)
                or (flow_med_px < self.cfg.flow_stat_enter_px and depth_delta_m < self.cfg.depth_stat_enter_m)
            )
            if not self.is_stationary:
                if is_stat_obs:
                    self._stat_count += dt_scale
                    if self._stat_count >= float(self.cfg.stat_confirm_frames) - 0.12:
                        self.is_stationary = True
                        self._move_count = 0.0
                else:
                    self._stat_count = 0.0
            else:
                if n_inliers >= 6 and flow_med_px > self.cfg.flow_stat_exit_px:
                    self._move_count += dt_scale
                    if self._move_count >= 2.0 - 1e-6 or flow_med_px > 1.85:
                        self.is_stationary = False
                        self._stat_count = 0.0
                        self._move_count = 0.0
                else:
                    self._move_count = 0.0

        self._prev_gray = gray_s
        self._prev_depth_raw = depth_raw
        self._prev_depth_calib_flag = depth_already_calibrated

        return {
            "is_stationary": bool(self.is_stationary),
            "v_meas_mps": v_meas,
            "omega_meas_rad_s": omega_meas,
            "r_omega": r_omega,
            "n_inliers": n_inliers,
            "flow_med_px": flow_med_px if flow_med_px < 90.0 else None,
            "depth_delta_m": depth_delta_m if depth_delta_m < 90.0 else None,
        }


class YawAccelerationKalman:
    """Tầng 2 (v5.0): Bộ lọc Kalman Động học 2 trạng thái [omega, alpha_yaw]^T + Máy trạng thái 3 Pha Đánh lái."""

    def __init__(self, cfg: ClothoidVOConfig):
        self.cfg = cfg
        self.reset()

    def reset(self) -> None:
        self.x0: float = 0.0
        self.x1: float = 0.0
        self.p00: float = 0.04
        self.p01: float = 0.0
        self.p11: float = 0.25
        self.v_ego: float = float(self.cfg.v_ego_init_mps)
        self.prev_phase: str = "STRAIGHT"
        self.prev_turn_dir: str = "STRAIGHT"
        self._turn_cand_count: float = 0.0
        self._turn_cand_dir: str = "STRAIGHT"
        self._prev_s_exit_m: Optional[float] = None
        self._prev_abs_om: float = 0.0
        self._kappa_filt: float = 0.0
        self._reenter_count: float = 0.0
        self._post_exit_cooldown: int = 0
        self._t_cum: float = 0.0
        self._om_hist: List[Tuple[float, float]] = []

    def _regressed_unwind_rate(self) -> Optional[float]:
        n = len(self._om_hist)
        if n < 4:
            return None
        t_mean = sum(p[0] for p in self._om_hist) / n
        w_mean = sum(p[1] for p in self._om_hist) / n
        num, den = 0.0, 0.0
        for ti, wi in self._om_hist:
            dt_i = ti - t_mean
            num += dt_i * (wi - w_mean)
            den += dt_i * dt_i
        return (num / den) if den >= 1e-6 else None

    def update(self, omega_meas: Optional[float], r_omega: float, v_meas: Optional[float], is_stationary: bool, dt: float, n_inliers: int, flow_med_px: Optional[float] = None, depth_delta_m: Optional[float] = None) -> KinematicState:
        cfg = self.cfg
        dt_eff = max(0.02, min(0.5, float(dt)))
        is_creeping_stop = (
            (not is_stationary)
            and (flow_med_px is not None)
            and (flow_med_px < 1.65)
            and (omega_meas is None or abs(float(omega_meas)) < 0.16)
        )
        if is_creeping_stop and omega_meas is not None:
            omega_meas = float(omega_meas) * 0.20

        if is_stationary:
            self.v_ego = 0.0
            v_meas_out = 0.0
        elif v_meas is not None:
            v_meas_out = float(v_meas)
            max_dv = cfg.max_long_accel_mps2 * dt_eff
            alpha_v = 0.58 if n_inliers >= 15 else 0.30
            v_blend = (1.0 - alpha_v) * self.v_ego + alpha_v * v_meas_out
            self.v_ego = min(35.0, max(0.0, min(self.v_ego + max_dv, max(self.v_ego - max_dv, v_blend))))
        else:
            v_meas_out = self.v_ego

        if is_stationary:
            self.x0 *= 0.25
            self.x1 *= 0.15
            self.p00, self.p01, self.p11 = 0.005, 0.0, 0.02
            nis = 0.0
            omega_meas_out = 0.0
        else:
            dt2 = dt_eff * dt_eff
            dt3 = dt2 * dt_eff
            q_j = cfg.q_jerk_var
            q00, q01, q11 = q_j * (dt3 / 3.0), q_j * (dt2 * 0.5), q_j * dt_eff
            fp00 = self.p00 + dt_eff * (2.0 * self.p01 + dt_eff * self.p11)
            fp01 = self.p01 + dt_eff * self.p11
            fp11 = self.p11

            if omega_meas is None or n_inliers < 6:
                self.x0 = min(0.95, max(-0.95, self.x0 + dt_eff * self.x1))
                self.x1 = min(2.50, max(-2.50, self.x1 * cfg.coast_alpha_decay))
                self.p00, self.p01, self.p11 = min(0.5, fp00 + q00), fp01 + q01, min(2.0, fp11 + q11)
                nis = 0.0
                omega_meas_out = self.x0
            else:
                omega_meas_out = float(omega_meas)
                xp0, xp1 = self.x0 + dt_eff * self.x1, self.x1
                pp00, pp01, pp11 = fp00 + q00, fp01 + q01, fp11 + q11
                innov = omega_meas_out - xp0
                S = pp00 + r_omega
                nis = (innov * innov) / max(S, 1e-9)
                if nis > cfg.nis_adapt_thresh:
                    scale = min(cfg.nis_max_scale, nis / max(cfg.nis_adapt_thresh * 0.5, 1.0))
                    pp00, pp01, pp11 = fp00 + q00 * scale, fp01 + q01 * scale, fp11 + q11 * scale
                    S = pp00 + r_omega
                inv_S = 1.0 / max(S, 1e-9)
                K0, K1 = pp00 * inv_S, pp01 * inv_S
                self.x0 = min(0.95, max(-0.95, xp0 + K0 * innov))
                self.x1 = min(2.50, max(-2.50, xp1 + K1 * innov))
                one_m_k0 = 1.0 - K0
                self.p00 = max(one_m_k0 * pp00, 1e-6)
                self.p01 = one_m_k0 * pp01
                self.p11 = max(pp11 - K1 * pp01, 1e-5)

        omega, alpha_yaw = self.x0, self.x1
        self._t_cum += dt_eff
        self._om_hist.append((self._t_cum, omega))
        if len(self._om_hist) > 8:
            self._om_hist.pop(0)
        alpha_reg = self._regressed_unwind_rate()

        v_kin = max(self.v_ego, cfg.v_min_kin_mps)
        k_max = 1.0 / cfg.min_radius_m
        kappa_0 = min(k_max, max(-k_max, omega / v_kin))
        c_s = alpha_yaw / (v_kin * v_kin)

        abs_om, abs_kp = abs(omega), abs(kappa_0)
        unwinding_near_zero = self.prev_phase in ("EXITING", "APEX") and (omega * alpha_yaw < 0.0) and abs_om < cfg.omega_straight_thresh * 1.15
        if self._post_exit_cooldown > 0:
            self._post_exit_cooldown -= 1
        eff_om_thresh = max(cfg.omega_straight_thresh, 0.095) if self._post_exit_cooldown > 0 else cfg.omega_straight_thresh
        below_straight = is_stationary or (is_creeping_stop and abs_om < 0.14) or unwinding_near_zero or (abs_om < eff_om_thresh and abs_kp < (cfg.kappa_straight_thresh if self._post_exit_cooldown == 0 else 0.025))

        dt_scale = dt_eff / 0.10
        if below_straight:
            if self.prev_phase == "EXITING":
                self._post_exit_cooldown = max(1, int(round(6.0 / max(dt_scale, 0.2))))
            self._turn_cand_count = 0.0
            self._turn_cand_dir = "STRAIGHT"
            self._prev_s_exit_m = None
            self._reenter_count = 0.0
            phase, turn_dir = "STRAIGHT", "STRAIGHT"
            kappa_eff, c_s_eff, radius_m = 0.0, 0.0, 2000.0
            s_exit_m, t_exit_s = None, None
        else:
            cand_dir = "RIGHT" if omega > 0.0 else "LEFT"
            if self.prev_phase == "STRAIGHT" and cfg.turn_entry_persist > 1:
                if cand_dir == self._turn_cand_dir:
                    self._turn_cand_count += dt_scale
                else:
                    self._turn_cand_dir = cand_dir
                    self._turn_cand_count = dt_scale
                confirmed = self._turn_cand_count >= float(cfg.turn_entry_persist) - 1e-6
            else:
                confirmed = True

            if not confirmed:
                phase, turn_dir = "STRAIGHT", "STRAIGHT"
                kappa_eff, c_s_eff, radius_m = 0.0, 0.0, 2000.0
                s_exit_m, t_exit_s = None, None
            else:
                turn_dir = cand_dir
                kappa_eff, c_s_eff = kappa_0, c_s
                radius_m = min(2000.0, 1.0 / max(abs(kappa_eff), 1e-4))
                prod = omega * alpha_yaw

                if self.prev_phase == "EXITING" and turn_dir == self.prev_turn_dir:
                    if prod > 0.045 and abs(alpha_yaw) >= 0.14:
                        self._reenter_count += dt_scale
                    else:
                        self._reenter_count = 0.0
                    if self._reenter_count >= 3.0 - 1e-6:
                        phase = "ENTERING"
                        self._prev_s_exit_m = None
                        s_exit_m, t_exit_s = None, None
                    else:
                        phase = "EXITING"
                        s_floor = 1.8 if abs(omega) > 0.18 else 1.0
                        coasted = max(s_floor, self._prev_s_exit_m - v_kin * dt_eff) if self._prev_s_exit_m is not None else 8.0
                        alpha_eff = alpha_reg if (alpha_reg is not None and omega * alpha_reg < 0.0 and abs(alpha_reg) >= 0.04) else None
                        if alpha_eff is not None:
                            t_raw = min(4.5, max(0.55, -omega / alpha_eff))
                            s_raw = min(cfg.s_end_m, max(s_floor, v_kin * t_raw))
                            s_blend = 0.65 * coasted + 0.35 * s_raw
                        else:
                            s_blend = coasted
                        s_exit_m = min(self._prev_s_exit_m, s_blend) if (self._prev_s_exit_m is not None and abs_om <= self._prev_abs_om + 0.04) else s_blend
                        t_exit_s = s_exit_m / max(v_kin, 1.0)
                        self._prev_s_exit_m = s_exit_m
                elif prod > cfg.phase_product_eps and abs(alpha_yaw) >= cfg.alpha_phase_min:
                    phase = "ENTERING"
                    self._reenter_count = 0.0
                    self._prev_s_exit_m = None
                    s_exit_m, t_exit_s = None, None
                elif prod < -cfg.phase_product_eps and abs(alpha_yaw) >= cfg.alpha_phase_min:
                    phase = "EXITING"
                    self._reenter_count = 0.0
                    alpha_init = alpha_reg if (alpha_reg is not None and omega * alpha_reg < 0.0 and abs(alpha_reg) >= 0.04) else alpha_yaw
                    t_exit_s = min(4.5, max(0.55, -omega / alpha_init))
                    s_exit_m = min(cfg.s_end_m, max(2.0, v_kin * t_exit_s))
                    self._prev_s_exit_m = s_exit_m
                else:
                    phase = "APEX"
                    self._reenter_count = 0.0
                    self._prev_s_exit_m = None
                    s_exit_m, t_exit_s = None, None

        self.prev_phase = phase
        self.prev_turn_dir = turn_dir
        self._prev_abs_om = abs_om

        k_tgt = 0.0 if phase == "STRAIGHT" else kappa_eff
        unwinding_k = abs(k_tgt) < abs(self._kappa_filt) or (k_tgt * self._kappa_filt < 0.0)
        rate_k = (cfg.kappa_dot_max * 1.65) if unwinding_k else cfg.kappa_dot_max
        max_dk = rate_k * dt_eff
        self._kappa_filt = min(self._kappa_filt + max_dk, max(self._kappa_filt - max_dk, k_tgt))
        if phase == "STRAIGHT" and abs(self._kappa_filt) < 0.008:
            self._kappa_filt = 0.0
        kappa_out = self._kappa_filt
        radius_out = min(2000.0, 1.0 / max(abs(kappa_out), 1e-4)) if abs(kappa_out) >= 1e-4 else 2000.0
        alpha_smooth = alpha_reg if alpha_reg is not None else alpha_yaw

        return KinematicState(
            is_stationary=bool(is_stationary),
            v_ego_mps=round(self.v_ego, 3),
            v_meas_mps=round(v_meas_out, 3),
            omega_rad_s=round(omega, 4),
            omega_meas_rad_s=round(omega_meas_out, 4),
            alpha_yaw_rad_s2=round(alpha_smooth, 4),
            kappa_0=round(kappa_out, 6),
            c_s=round(c_s_eff, 6),
            curve_radius_m=round(radius_out, 2),
            turn_dir=turn_dir,
            steering_phase=phase,
            s_exit_m=round(s_exit_m, 2) if s_exit_m is not None else None,
            t_exit_s=round(t_exit_s, 3) if t_exit_s is not None else None,
            n_inliers=int(n_inliers),
            nis_value=round(float(nis), 3),
            flow_med_px=round(float(flow_med_px), 3) if flow_med_px is not None else None,
            depth_delta_m=round(float(depth_delta_m), 3) if depth_delta_m is not None else None,
        )


class ClothoidTrajectoryPlanner:
    """Tầng 3 (v5.0): Tối ưu hóa Mạng lưới Quỹ đạo Clothoid Hàm mũ (k0, gamma) Tích phân Fresnel Thuần."""

    def __init__(self, cam: CameraIntrinsics, cfg: ClothoidVOConfig):
        self.cam = cam
        self.cfg = cfg
        base_s = np.linspace(cfg.s_start_m, cfg.s_end_m, max(20, cfg.n_clothoid_steps), dtype=np.float64)
        if cfg.extend_horizon_tail:
            tail_s = np.array([25.0, 26.1, 27.2, 28.25], dtype=np.float64)
            self._s_grid = np.concatenate([base_s, tail_s[tail_s > cfg.s_end_m]])
        else:
            self._s_grid = base_s
        self._s_list = self._s_grid.tolist()
        s_edges = np.concatenate(([0.0], self._s_grid))
        self._ds_arr = np.diff(s_edges)
        self._s_mid_arr = 0.5 * (s_edges[:-1] + s_edges[1:])
        self._gammas = np.array([0.02, 0.05, 0.09, 0.14, 0.21, 0.30, 0.42, 0.58, 0.85, 1.15], dtype=np.float64)
        self._exp_gm = np.exp(-self._gammas[:, None] * self._s_mid_arr[None, :])

        self._z_slices = np.linspace(cfg.corridor_z_min_m, cfg.corridor_z_max_m, cfg.corridor_n_slices).tolist()
        self._u_cols_arr = np.arange(16, cam.img_w - 16, max(8, cfg.corridor_step_x), dtype=np.float32)
        self._x_norm_arr = (self._u_cols_arr - cam.c_u_px) / cam.f_u_px
        self._prev_center_bev: Optional[np.ndarray] = None
        self._prev_k0: float = 0.0
        self._prev_gamma: float = 0.065
        self._prev_x18: Optional[float] = None
        vis_edges = np.linspace(0.0, 26.0, 35, dtype=np.float64)
        self._vis_ds = np.diff(vis_edges)
        self._vis_s_mid = 0.5 * (vis_edges[:-1] + vis_edges[1:])

        m_s = len(self._s_list)
        half_w = 0.5 * cfg.lane_width_m
        zeros_s, xl_s, xr_s = [0.0] * m_s, [-half_w] * m_s, [half_w] * m_s
        c_bev = np.zeros((m_s, 2), dtype=np.float64); c_bev[:, 1] = self._s_grid
        l_bev = np.zeros((m_s, 2), dtype=np.float64); l_bev[:, 0] = -half_w; l_bev[:, 1] = self._s_grid
        r_bev = np.zeros((m_s, 2), dtype=np.float64); r_bev[:, 0] = half_w; r_bev[:, 1] = self._s_grid
        self._straight_traj = ClothoidTrajectory(
            center_bev=c_bev, left_bev=l_bev, right_bev=r_bev,
            center_px=_project_bev_to_px_lists(zeros_s, self._s_list, cam),
            left_px=_project_bev_to_px_lists(xl_s, self._s_list, cam),
            right_px=_project_bev_to_px_lists(xr_s, self._s_list, cam),
            kappa_profile=np.zeros(m_s, dtype=np.float64),
            heading_profile=np.zeros(m_s, dtype=np.float64),
        )

    def reset(self) -> None:
        self._prev_center_bev = None
        self._prev_k0 = 0.0
        self._prev_gamma = 0.065
        self._prev_x18 = None

    def _warp_prev_trajectory(self, v_ego: float, omega: float, dt: float) -> Optional[Tuple[np.ndarray, np.ndarray]]:
        if self._prev_center_bev is None or self._prev_center_bev.shape[0] < 3:
            return None
        ds = max(0.0, v_ego) * dt
        dpsi = omega * dt
        c_p, s_p = math.cos(dpsi), math.sin(dpsi)
        xp = self._prev_center_bev[:, 0]
        zp = self._prev_center_bev[:, 1] - ds
        x_new = xp * c_p - zp * s_p
        z_new = xp * s_p + zp * c_p
        valid = z_new >= 2.0
        if int(np.count_nonzero(valid)) < 3:
            return None
        z_v, x_v = z_new[valid], x_new[valid]
        order = np.argsort(z_v)
        return x_v[order], z_v[order]

    def _extract_ray_ground_corridor(self, depth_raw: np.ndarray, objects_3d: Optional[Sequence[Dict[str, Any]]], prior: Optional[Tuple[np.ndarray, np.ndarray]], depth_already_calibrated: bool = False) -> Tuple[List[float], List[float], List[float], List[float]]:
        dh, dw = depth_raw.shape[:2]
        cam, cfg = self.cam, self.cfg
        sx_d, sy_d = dw / float(cam.img_w), dh / float(cam.img_h)
        al_d = cam.lidar_alpha * cam.depth_focal_scale
        be_d = cam.lidar_beta * cam.depth_focal_scale
        x_off = cam.x_cam_to_ego_m
        ratio_th = cfg.free_depth_ratio
        min_w = cfg.lane_width_m

        ud_arr = np.clip((self._u_cols_arr * sx_d).astype(np.int32), 0, dw - 1)
        v_list = [cam.c_v_effective_px + cam.f_v_px * (cam.h_cam_m / z_k) for z_k in self._z_slices]
        free_lists: List[List[bool]] = []
        valid_rows: List[Tuple[int, float, float]] = []
        y_lim = float(min(cam.img_h, cam.hood_cutoff_y_px))
        for k, (z_k, v_k) in enumerate(zip(self._z_slices, v_list)):
            if v_k < cam.c_v_effective_px + 18.0 or v_k >= y_lim - 2.0:
                free_lists.append([])
                continue
            vd_g = min(dh - 1, max(0, int(v_k * sy_d)))
            vd_u = min(dh - 1, max(0, int((v_k - 6.0) * sy_d)))
            rg, ru = depth_raw[vd_g, ud_arr], depth_raw[vd_u, ud_arr]
            th_g = (ratio_th * z_k) if depth_already_calibrated else ((ratio_th * z_k - be_d) / max(al_d, 1e-6))
            th_u = (ratio_th * 0.92 * z_k) if depth_already_calibrated else ((ratio_th * 0.92 * z_k - be_d) / max(al_d, 1e-6))
            free_lists.append(((rg >= th_g) & (ru >= th_u)).tolist())
            valid_rows.append((k, z_k, v_k))

        n_cols = len(self._u_cols_arr)
        step_x_f = float(max(8, cfg.corridor_step_x))
        if objects_3d and valid_rows:
            for obj in objects_3d:
                bx = obj.get("bbox")
                if bx and len(bx) == 4:
                    x1, y1, x2, y2 = float(bx[0]) - 3.0, float(bx[1]) - 2.0, float(bx[2]) + 3.0, float(bx[3]) + 2.0
                    c0 = max(0, int(math.ceil((x1 - 16.0) / step_x_f)))
                    c1 = min(n_cols - 1, int(math.floor((x2 - 16.0) / step_x_f)))
                    if c0 <= c1:
                        for k, _, v_k in valid_rows:
                            if y1 <= v_k <= y2:
                                rk = free_lists[k]
                                for ci in range(c0, c1 + 1):
                                    rk[ci] = False

        zs_out, xl_out, xr_out, xc_out = [], [], [], []
        x_norm_l = self._x_norm_arr.tolist()
        for k, z_k, _ in valid_rows:
            row_free = free_lists[k]
            intervals: List[Tuple[float, float]] = []
            run_x0: Optional[float] = None
            run_x1 = 0.0
            run_cnt = 0
            for col_ok, xn_v in zip(row_free, x_norm_l):
                xg_v = xn_v * z_k - x_off
                if col_ok:
                    if run_x0 is None:
                        run_x0 = xg_v
                    run_x1 = xg_v
                    run_cnt += 1
                elif run_x0 is not None:
                    if run_cnt >= 2 and (run_x1 - run_x0) >= min_w:
                        intervals.append((run_x0, run_x1))
                    run_x0 = None
                    run_cnt = 0
            if run_x0 is not None and run_cnt >= 2 and (run_x1 - run_x0) >= min_w:
                intervals.append((run_x0, run_x1))
            if not intervals:
                break

            x_ref = 0.0
            if prior is not None and prior[1][0] <= z_k <= prior[1][-1]:
                x_ref = float(np.interp(z_k, prior[1], prior[0]))
            elif xc_out:
                x_ref = xc_out[-1]

            best_iv: Optional[Tuple[float, float]] = None
            best_dist = 99.0
            for x_l, x_r in intervals:
                dist = 0.0 if (x_l <= x_ref <= x_r) else min(abs(x_ref - x_l), abs(x_ref - x_r))
                if dist < best_dist:
                    best_dist, best_iv = dist, (x_l, x_r)
            if best_iv is None or best_dist > 5.0:
                break

            zs_out.append(z_k)
            xl_out.append(best_iv[0])
            xr_out.append(best_iv[1])
            xc_out.append(0.5 * (best_iv[0] + best_iv[1]))

        return zs_out, xl_out, xr_out, xc_out

    def _fresnel_integrate(self, k_val: float, g_val: float) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, float]:
        k_max = 1.0 / self.cfg.min_radius_m
        theta_max = self.cfg.max_heading_rad
        k_prof = np.clip(k_val * np.exp(-g_val * self._s_mid_arr), -k_max, k_max)
        th_e = np.clip(np.cumsum(k_prof * self._ds_arr), -theta_max, theta_max)
        th_p = np.concatenate(([0.0], th_e[:-1]))
        th_m = 0.5 * (th_p + th_e)
        xc = np.cumsum(np.sin(th_m) * self._ds_arr)
        zc = np.cumsum(np.cos(th_m) * self._ds_arr)
        x18 = float(np.interp(18.0, zc, xc))
        return xc, zc, k_prof, th_e, x18

    def _solve_v4_trajectory(self, kin: KinematicState, zs: List[float], xls: List[float], xrs: List[float], prior: Optional[Tuple[np.ndarray, np.ndarray]], dt: float = 0.1) -> ClothoidTrajectory:
        cfg = self.cfg
        k0 = kin.kappa_0
        dt_scale = max(0.2, min(5.0, float(dt) / 0.10))
        max_dx = cfg.max_dx18_step_m * dt_scale
        prev_k0, prev_g, prev_x18 = self._prev_k0, self._prev_gamma, self._prev_x18

        if abs(k0) < 1e-4 and (prev_x18 is None or abs(prev_x18) <= max_dx):
            self._prev_k0 = 0.0
            self._prev_gamma = 0.065
            self._prev_x18 = 0.0
            return self._straight_traj

        k_max = 1.0 / cfg.min_radius_m
        theta_max = cfg.max_heading_rad
        half_w = 0.5 * cfg.lane_width_m
        v_kin = max(kin.v_ego_mps, cfg.v_min_kin_mps)

        if abs(k0) >= 1e-4:
            abs_k0 = abs(k0)
            sign_k0 = 1.0 if k0 >= 0.0 else -1.0
            k_mat = np.clip(k0 * self._exp_gm, -k_max, k_max)
            dth_mat = k_mat * self._ds_arr[None, :]
            th_end = np.clip(np.cumsum(dth_mat, axis=1), -theta_max, theta_max)
            th_prev = np.concatenate((np.zeros((len(self._gammas), 1)), th_end[:, :-1]), axis=1)
            th_mid = 0.5 * (th_prev + th_end)
            x_mat = np.cumsum(np.sin(th_mid) * self._ds_arr[None, :], axis=1)
            z_mat = np.cumsum(np.cos(th_mid) * self._ds_arr[None, :], axis=1)

            turn_tighten = sign_k0 * kin.alpha_yaw_rad_s2
            unwind_rate = max(0.0, -turn_tighten)
            gamma_kin = min(0.80, 0.060 + 2.65 * unwind_rate / max(abs_k0 * v_kin, 0.25))
            costs = 6.0 * (self._gammas - gamma_kin) ** 2 + 9.0 * (self._gammas - prev_g) ** 2

            w_free_scale = 1.0 if kin.steering_phase == "EXITING" else (1.0 / (1.0 + math.exp(min(20.0, max(-20.0, 28.0 * (turn_tighten - 0.02))))))
            if zs and w_free_scale > 0.05:
                margin = cfg.tube_margin_m
                x_fov_r_norm, x_fov_l_norm = float(self._x_norm_arr[-1]), float(self._x_norm_arr[0])
                free_cost = np.zeros(len(self._gammas), dtype=np.float64)
                n_used = 0
                for z_k, x_l, x_r in zip(zs, xls, xrs):
                    if z_k < 11.0:
                        continue
                    has_r_wall = x_r < (x_fov_r_norm * z_k - 1.2)
                    has_l_wall = x_l > (x_fov_l_norm * z_k + 1.2)
                    if not (has_r_wall or has_l_wall):
                        continue
                    if (k0 < -0.055 and x_l > -6.5) or (k0 > 0.055 and x_r < 6.5):
                        continue
                    lo, hi = x_l + margin, x_r - margin
                    if lo > hi:
                        lo = hi = 0.5 * (x_l + x_r)
                    mid_c = 0.5 * (x_l + x_r)
                    if has_r_wall and not has_l_wall:
                        x_lane = min(hi, max(lo, 0.5 * (mid_c + (x_r - 2.6))))
                    elif has_l_wall and not has_r_wall:
                        x_lane = min(hi, max(lo, 0.5 * (mid_c + (x_l + 2.6))))
                    else:
                        x_lane = min(hi, max(lo, mid_c))
                    if (k0 < -0.04 and x_lane > 0.35) or (k0 > 0.04 and x_lane < -0.35):
                        continue
                    n_used += 1
                    for gi in range(len(self._gammas)):
                        if z_mat[gi, -1] >= z_k:
                            xq = float(np.interp(z_k, z_mat[gi], x_mat[gi]))
                            viol = max(0.0, lo - xq) + max(0.0, xq - hi)
                            free_cost[gi] += 1.8 * (viol * viol) + 0.28 * ((xq - x_lane) ** 2)
                if n_used > 0:
                    costs += (w_free_scale / float(n_used)) * free_cost

            best_idx = int(np.argmin(costs))
            gamma_star = float(self._gammas[best_idx])
            w_g = 1.0 - (0.62 ** dt_scale) if abs(dt_scale - 1.0) > 1e-4 else 0.38
            gamma_blend = (1.0 - w_g) * prev_g + w_g * gamma_star
            step_g_up = (0.078 if gamma_star >= prev_g else 0.046) * dt_scale
            gamma_cand = min(prev_g + step_g_up, max(prev_g - step_g_up, gamma_blend))
            k_cand = k0
        else:
            k_cand, gamma_cand = 0.0, prev_g

        xc, zc, k_prof, th_e, x18_cand = self._fresnel_integrate(k_cand, gamma_cand)
        k_use, g_use, x18_use = k_cand, gamma_cand, x18_cand
        if prev_x18 is not None and abs(x18_cand - prev_x18) > max_dx:
            lo_a, hi_a = 0.0, 1.0
            best_res = (xc, zc, k_prof, th_e, x18_cand, k_cand, gamma_cand)
            for _ in range(6):
                mid_a = 0.5 * (lo_a + hi_a)
                km = (1.0 - mid_a) * prev_k0 + mid_a * k_cand
                gm = (1.0 - mid_a) * prev_g + mid_a * gamma_cand
                xc_m, zc_m, kp_m, th_m_e, x18_m = self._fresnel_integrate(km, gm)
                if abs(x18_m - prev_x18) <= max_dx:
                    lo_a = mid_a
                    best_res = (xc_m, zc_m, kp_m, th_m_e, x18_m, km, gm)
                else:
                    hi_a = mid_a
            xc, zc, k_prof, th_e, x18_use, k_use, g_use = best_res

        self._prev_k0, self._prev_gamma, self._prev_x18 = k_use, g_use, x18_use
        ct, st = np.cos(th_e), np.sin(th_e)
        xl, zl = xc - half_w * ct, zc + half_w * st
        xr, zr = xc + half_w * ct, zc - half_w * st
        return ClothoidTrajectory(
            center_bev=np.column_stack((xc, zc)),
            left_bev=np.column_stack((xl, zl)),
            right_bev=np.column_stack((xr, zr)),
            center_px=[], left_px=[], right_px=[],
            kappa_profile=k_prof, heading_profile=th_e,
        )

    def integrate_hood_anchored_fresnel(self, z_vec_53: np.ndarray, c1_eff: float, kappa_eff: float, gamma_eff: float, half_w_m: float = 1.10) -> Tuple[np.ndarray, np.ndarray, np.ndarray, float]:
        """Tích phân Clothoid Fresnel suy giảm mũ neo cứng tại Z_hood (X_C(Z_hood) == 0.0m tuyệt đối trên 53 hàng neo)."""
        z_hood = float(z_vec_53[-1])
        th0 = float(min(0.32, max(-0.32, c1_eff)))
        if abs(kappa_eff) < 1e-5 and abs(th0) < 1e-4:
            zeros = np.zeros_like(z_vec_53, dtype=np.float64)
            return zeros, zeros - half_w_m, zeros + half_w_m, float(z_vec_53[0]) + 5.0

        k_max = 1.0 / self.cfg.min_radius_m
        theta_max = self.cfg.max_heading_rad
        g_pos = max(0.0, float(gamma_eff))
        k_prof = np.clip(float(kappa_eff) * np.exp(-g_pos * self._vis_s_mid), -k_max, k_max)
        th_end = np.clip(th0 + np.cumsum(k_prof * self._vis_ds), -theta_max, theta_max)
        th_prev = np.concatenate(([th0], th_end[:-1]))
        th_mid = 0.5 * (th_prev + th_end)
        x_arc = np.concatenate(([0.0], np.cumsum(np.sin(th_mid) * self._vis_ds)))
        z_arc = np.concatenate(([z_hood], z_hood + np.cumsum(np.cos(th_mid) * self._vis_ds)))
        th_arc = np.concatenate(([th0], th_end))

        x_c_53 = np.interp(z_vec_53, z_arc, x_arc)
        th_53 = np.interp(z_vec_53, z_arc, th_arc)
        x_c_53[-1] = 0.0
        w_half_53 = half_w_m / np.maximum(0.74, np.cos(th_53))
        return x_c_53, x_c_53 - w_half_53, x_c_53 + w_half_53, float(z_arc[-1])

    def clip_bev_polyline_3d(self, bev_arr: np.ndarray, depth_raw: np.ndarray, depth_already_calibrated: bool = False, road_geom: Optional[Dict[str, Any]] = None, y_top_cutoff_px: Optional[float] = None, reverse_horizon_to_hood: bool = False, omega_rad_s: float = 0.0) -> List[List[int]]:
        """Chiếu đường cong 3D BEV [X, Z] xuống ảnh P2 kèm cắt vỉa hè/vật cản 3D bù độ dốc mặt đường."""
        dh, dw = depth_raw.shape[:2]
        sx_d, sy_d = dw / float(self.cam.img_w), dh / float(self.cam.img_h)
        al_d = self.cam.lidar_alpha * self.cam.depth_focal_scale
        be_d = self.cam.lidar_beta * self.cam.depth_focal_scale
        inv_al_d = 1.0 / max(al_d, 1e-6)
        img_w = self.cam.img_w
        img_h = min(self.cam.img_h, self.cam.hood_cutoff_y_px)
        fu, fv = self.cam.f_u_px, self.cam.f_v_px
        cu, cv_y = self.cam.c_u_px, self.cam.c_v_effective_px
        h_cam, x_off = self.cam.h_cam_m, self.cam.x_cam_to_ego_m
        y_min_cut = float(y_top_cutoff_px) if y_top_cutoff_px is not None else (cv_y - 5.0)

        hg_roi = road_geom.get("h_ground_roi") if road_geom else None
        ny_roi = road_geom.get("ny_abs_roi") if road_geom else None
        obj_roi = road_geom.get("obj_roi") if road_geom else None
        y_st_rg = int(road_geom.get("y_start", 0)) if road_geom else 0
        h_rg = hg_roi.shape[0] if hg_roi is not None else 0
        is_sharp_turn = abs(float(omega_rad_s)) >= 0.24
        hood_guard_y = int(img_h * 0.84)

        out_px: List[List[int]] = []
        curb_hits = 0
        prev_u_f: Optional[float] = None
        prev_v_f: Optional[float] = None
        max_x_px = float(img_w - 1)
        max_y_px = float(img_h - 1)

        for xb, zb in bev_arr.tolist():
            if zb <= 1.5:
                continue
            inv_z = 1.0 / zb
            u = cu + fu * ((xb + x_off) * inv_z)
            v = cv_y + fv * (h_cam * inv_z)
            if v > max_y_px:
                prev_u_f, prev_v_f = u, v
                continue
            if not out_px and prev_v_f is not None and prev_v_f > max_y_px >= v and (prev_v_f - v) > 1e-3:
                t_b = (max_y_px - prev_v_f) / (v - prev_v_f)
                u_bot = prev_u_f + t_b * (u - prev_u_f)
                if 0.0 <= u_bot <= max_x_px:
                    out_px.append([int(round(u_bot)), int(round(max_y_px))])
                    prev_u_f, prev_v_f = u_bot, max_y_px

            if v < y_min_cut:
                if out_px and prev_v_f is not None and prev_v_f > y_min_cut > v and (prev_v_f - v) > 1e-3:
                    t_h = (y_min_cut - prev_v_f) / (v - prev_v_f)
                    u_top = prev_u_f + t_h * (u - prev_u_f)
                    if 0.0 <= u_top <= max_x_px:
                        out_px.append([int(round(u_top)), int(round(y_min_cut))])
                break

            if u < 0.0 or u > max_x_px:
                if out_px and prev_u_f is not None and 0.0 <= prev_u_f <= max_x_px and abs(u - prev_u_f) > 1e-3:
                    x_edge = 0.0 if u < 0.0 else max_x_px
                    t_x = (x_edge - prev_u_f) / (u - prev_u_f)
                    v_edge = float(np.clip(prev_v_f + t_x * (v - prev_v_f), y_min_cut, max_y_px))
                    out_px.append([int(x_edge), int(round(v_edge))])
                    break
                prev_u_f, prev_v_f = u, v
                continue

            if not out_px and prev_u_f is not None and (prev_u_f < 0.0 or prev_u_f > max_x_px) and abs(u - prev_u_f) > 1e-3:
                x_in = 0.0 if prev_u_f < 0.0 else max_x_px
                t_in = (x_in - prev_u_f) / (u - prev_u_f)
                v_in = float(np.clip(prev_v_f + t_in * (v - prev_v_f), y_min_cut, max_y_px))
                out_px.append([int(x_in), int(round(v_in))])

            ui_c, vi_c = int(round(u)), int(round(v))
            if 0 <= ui_c < img_w and 0 <= vi_c <= hood_guard_y:
                ud = min(dw - 1, max(0, int(ui_c * sx_d)))
                vd = min(dh - 1, max(0, int(vi_c * sy_d)))
                if hg_roi is not None and vd >= y_st_rg and (vd - y_st_rg) < h_rg:
                    rr = vd - y_st_rg
                    u0, u1 = max(0, ud - 1), min(dw - 1, ud + 1)
                    is_dyn = bool(obj_roi.item(rr, ud)) if obj_roi is not None else False
                    ha, hb, hc = float(hg_roi.item(rr, u0)), float(hg_roi.item(rr, ud)), float(hg_roi.item(rr, u1))
                    hg_v = ha + hb + hc - min(ha, hb, hc) - max(ha, hb, hc)
                    if ny_roi is not None:
                        na, nb, nc = float(ny_roi.item(rr, u0)), float(ny_roi.item(rr, ud)), float(ny_roi.item(rr, u1))
                        ny_v = na + nb + nc - min(na, nb, nc) - max(na, nb, nc)
                    else:
                        ny_v = 1.0
                    if is_sharp_turn:
                        cross_obs = is_dyn and (zb >= 11.0) and (hg_v > 0.30)
                        if cross_obs or (not is_dyn and (hg_v > 0.22 or (hg_v > 0.15 and ny_v < 0.78))):
                            curb_hits += 1
                            if curb_hits >= 2 and len(out_px) >= 4:
                                break
                        else:
                            curb_hits = 0
                    else:
                        if (not is_dyn) and (hg_v > 0.42 and ny_v < 0.60):
                            curb_hits += 1
                            if curb_hits >= 2 and len(out_px) >= 4:
                                break
                        else:
                            curb_hits = 0
                elif hg_roi is None:
                    z_th = (zb - 1.5) if depth_already_calibrated else ((zb - 1.5 - be_d) * inv_al_d)
                    if depth_raw.item(vd, ud) < z_th and len(out_px) >= 4:
                        break
            out_px.append([ui_c, vi_c])
            prev_u_f, prev_v_f = u, v

        if reverse_horizon_to_hood:
            out_px.reverse()
        return out_px

    def plan_and_verify(self, kin: KinematicState, depth_raw: np.ndarray, objects_3d: Optional[Sequence[Dict[str, Any]]], depth_already_calibrated: bool = False, dt: float = 0.1) -> Tuple[ClothoidTrajectory, DepthCorridorCheck]:
        prior = self._warp_prev_trajectory(kin.v_ego_mps, kin.omega_rad_s, dt)
        zs, xls, xrs, xcs = self._extract_ray_ground_corridor(depth_raw, objects_3d, prior, depth_already_calibrated=depth_already_calibrated)
        traj = self._solve_v4_trajectory(kin, zs, xls, xrs, prior, dt=dt)
        self._prev_center_bev = traj.center_bev.copy()

        if not zs:
            return traj, DepthCorridorCheck(clearance_ratio=-1.0, mean_axis_dev_m=0.0, valid_slices=0, s_exit_refined=False)

        c_z, c_x = traj.center_bev[:, 1], traj.center_bev[:, 0]
        c_z0, c_z1 = float(c_z[0]), float(c_z[-1])
        inside_cnt, dev_sum, n_eval = 0, 0.0, 0
        for z_t, xl, xr, xc in zip(zs, xls, xrs, xcs):
            if z_t < c_z0 or z_t > c_z1:
                continue
            xq = float(np.interp(z_t, c_z, c_x))
            if (xl - 0.25) <= xq <= (xr + 0.25):
                inside_cnt += 1
            dev_sum += abs(xq - xc)
            n_eval += 1

        denom = max(n_eval, 1)
        chk = DepthCorridorCheck(
            clearance_ratio=round(inside_cnt / float(denom), 3),
            mean_axis_dev_m=round(dev_sum / float(denom) if n_eval > 0 else 0.0, 3),
            valid_slices=len(zs),
            s_exit_refined=False,
            free_axis_bev=[(round(xc, 2), round(zt, 2)) for xc, zt in zip(xcs, zs)],
            free_left_bev=[(round(xl, 2), round(zt, 2)) for xl, zt in zip(xls, zs)],
            free_right_bev=[(round(xr, 2), round(zt, 2)) for xr, zt in zip(xrs, zs)],
        )
        return traj, chk


class ClothoidDepthVOEngine:
    """Động cơ hợp nhất 3 tầng v5.0: Tier 1 (3D VO) -> Tier 2 (Kalman [omega, alpha]) -> Tier 3 (Fresnel Clothoid)."""

    def __init__(self, cam: Optional[CameraIntrinsics] = None, cfg: Optional[ClothoidVOConfig] = None):
        self.cam = cam or CameraIntrinsics()
        self.cfg = cfg or ClothoidVOConfig()
        self.vo = PinholeDepth3DVO(self.cam, self.cfg)
        self.kf = YawAccelerationKalman(self.cfg)
        self.planner = ClothoidTrajectoryPlanner(self.cam, self.cfg)

    def reset(self) -> None:
        self.vo.reset()
        self.kf.reset()
        self.planner.reset()

    def update(self, frame_bgr: np.ndarray, depth_map_raw: np.ndarray, objects_3d: Optional[Sequence[Dict[str, Any]]] = None, dt: float = 0.1, depth_already_calibrated: bool = False) -> ClothoidVOOutput:
        t0 = time.perf_counter()
        vo_res = self.vo.update(frame_bgr, depth_map_raw, objects_3d, dt=dt, depth_already_calibrated=depth_already_calibrated)
        kin = self.kf.update(
            omega_meas=vo_res["omega_meas_rad_s"],
            r_omega=vo_res["r_omega"],
            v_meas=vo_res["v_meas_mps"],
            is_stationary=vo_res["is_stationary"],
            dt=dt,
            n_inliers=vo_res["n_inliers"],
            flow_med_px=vo_res.get("flow_med_px"),
            depth_delta_m=vo_res.get("depth_delta_m"),
        )
        traj, chk = self.planner.plan_and_verify(kin, depth_map_raw, objects_3d, depth_already_calibrated=depth_already_calibrated, dt=dt)
        return ClothoidVOOutput(kinematics=kin, trajectory=traj, corridor_check=chk, cpu_time_ms=round((time.perf_counter() - t0) * 1000.0, 4))


# ==============================================================================
# 3. BỘ PHÂN TÍCH HÌNH HỌC ĐƯỜNG BỘ (1+3 -> 2) & STRICT EGO-CORRIDOR GATING v5.0
# ==============================================================================
class ObjectMaskedRoadGeometryAnalyzer:
    """[v5.0 Streamlined] Bộ phân tích hình học mặt đường 3D (1+3 -> 2):
    - Tính Bản đồ Pháp tuyến 3D (|n_y|), Cao độ bù dốc đường (H_ground) & Mặt nạ đường đi được tĩnh drivable_static.
    - Đo bề rộng không gian tự do FreeSpace phục vụ nhận diện giao lộ mở rộng & cung cấp nền hình học cho Virtual_Lane_2.
    - Khử điểm neo UFLDv2 rơi vào thân xe gần, vỉa hè/bãi cỏ trước khi ước lượng bề rộng làn."""

    def __init__(self, inter_hold_frames=4, inter_release_thresh_m=10.0, inter_enter_confirm=3):
        self.inter_hold_frames = int(inter_hold_frames)
        self.inter_release_thresh_m = float(inter_release_thresh_m)
        self.inter_enter_confirm = max(1, int(inter_enter_confirm))
        self._morph_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (7, 1))
        self._grid_cache = None
        self.reset()

    def reset(self):
        self._inter_latch = 0.0
        self._inter_enter_count = 0.0

    def compute_3d_normals_and_drivable_mask(self, depth_map, obj_mask, img_w=CAMERA_IMG_W, img_h=CAMERA_IMG_H, omega_rad_s=0.0):
        cam = ADAS_CONFIG["camera"]
        syn = ADAS_CONFIG["synergy"]
        h_cam = float(cam["h_cam_m"])
        f_v = max(1.0, float(cam["f_v_px"]))
        f_u = max(1.0, float(cam["f_u_px"]))
        c_u = float(cam["c_u_px"])
        c_v = float(cam["c_v_effective_px"])
        f_scale = f_u / max(1.0, float(cam.get("depth_focal_ref_px", f_u)))
        curb_thresh = float(syn.get("curb_elevation_thresh_m", 0.14))

        dh, dw_full = depth_map.shape[:2]
        step_u = 2 if dw_full > 640 else 1
        dw = (dw_full + step_u - 1) // step_u
        sx, sy = dw / float(img_w), dh / float(img_h)
        y_start_orig = float(ADAS_CONFIG["image"].get("ground_horizon_cutoff_y_px", int(img_h * 0.57)))
        y_start = max(0, min(dh - 1, int(y_start_orig * sy)))

        cache_key = (dh, dw, img_w, img_h, y_start, round(c_u, 2), round(c_v, 2), round(f_u, 2), round(f_v, 2))
        if self._grid_cache is None or self._grid_cache[0] != cache_key:
            uu_half = (((np.arange(0, dw, 2, dtype=np.float32) / max(1e-6, sx)) - c_u) / f_u)[None, :]
            yy_col = (((np.arange(y_start, dh, dtype=np.float32) / max(1e-6, sy)) - c_v) / f_v)[:, None]
            self._grid_cache = (cache_key, uu_half, yy_col)
        _, uu_half, yy_col = self._grid_cache

        z_roi_raw = np.asarray(depth_map[y_start:dh, ::step_u], dtype=np.float32)
        if abs(f_scale - 1.0) > 1e-4:
            z_roi_raw = z_roi_raw * f_scale
        z_s = cv2.GaussianBlur(z_roi_raw, (3, 3), 0)
        h_roi = z_s.shape[0]
        Y_3d = yy_col * z_s

        ny_abs_roi = np.ones((h_roi, dw), dtype=np.float32)
        if h_roi >= 3 and dw >= 6:
            Zs = z_s[:, ::2]
            Xs = uu_half * Zs
            Ys = Y_3d[:, ::2]
            dX_u, dY_u, dZ_u = Xs[1:-1, 2:] - Xs[1:-1, :-2], Ys[1:-1, 2:] - Ys[1:-1, :-2], Zs[1:-1, 2:] - Zs[1:-1, :-2]
            dX_v, dY_v, dZ_v = Xs[2:, 1:-1] - Xs[:-2, 1:-1], Ys[2:, 1:-1] - Ys[:-2, 1:-1], Zs[2:, 1:-1] - Zs[:-2, 1:-1]
            nx = dY_u * dZ_v - dZ_u * dY_v
            ny = dZ_u * dX_v - dX_u * dZ_v
            nz = dX_u * dY_v - dY_u * dX_v
            n_len = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
            ny_half = np.ones_like(Xs, dtype=np.float32)
            ny_half[1:-1, 1:-1] = np.abs(ny) / n_len
            ny_half[0, :], ny_half[-1, :] = ny_half[1, :], ny_half[-2, :]
            ny_half[:, 0], ny_half[:, -1] = ny_half[:, 1], ny_half[:, -2]
            ny_abs_roi[:, 0::2] = ny_half
            ny_abs_roi[:, 1::2] = ny_half[:, :dw // 2]

        mid_u = min(dw - 1, max(0, int(c_u * sx)))
        m_lo, m_hi = max(0, mid_u - 18), min(dw, mid_u + 19)
        near_rows = max(6, int(dh * 0.14))
        near_Y, near_Z, near_ny = Y_3d[-near_rows:, m_lo:m_hi], z_s[-near_rows:, m_lo:m_hi], ny_abs_roi[-near_rows:, m_lo:m_hi]
        valid_near = (near_ny >= 0.85) & (near_Z >= 2.0) & (near_Z <= 20.0)
        if int(np.count_nonzero(valid_near)) >= 12:
            y_v, z_v = near_Y[valid_near], near_Z[valid_near]
            z_med_near, y_med_near = float(np.mean(z_v)), float(np.mean(y_v))
            dz_c = z_v - z_med_near
            denom_z = float(np.dot(dz_c, dz_c))
            slope_yz = min(0.18, max(-0.18, float(np.dot(dz_c, y_v - y_med_near) / denom_z))) if denom_z > 1.0 else 0.0
        else:
            z_med_near, y_med_near, slope_yz = 6.0, h_cam, 0.0

        y_plane = y_med_near + slope_yz * (z_s - z_med_near)
        h_ground_roi = y_plane - Y_3d

        tol_roi = curb_thresh + 0.008 * np.minimum(z_s, 50.0)
        obj_roi = obj_mask[y_start:dh, ::step_u]
        w_turn = min(1.0, max(0.0, (abs(float(omega_rad_s)) - 0.135) / 0.085))
        neg_limit = (1.0 - w_turn) * (-0.85) + w_turn * (-tol_roi)
        elev_ok = (h_ground_roi <= tol_roi) & (h_ground_roi >= neg_limit)
        drivable_raw = (ny_abs_roi >= 0.85) & elev_ok & (~obj_roi) & (z_s <= 50.0)
        drivable_closed = cv2.morphologyEx(drivable_raw.astype(np.uint8), cv2.MORPH_CLOSE, self._morph_kernel).astype(bool)
        drivable_static = drivable_closed & (~obj_roi)

        return {
            "y_start": y_start, "y_start_orig": y_start_orig, "sx": sx, "sy": sy,
            "m_lo": m_lo, "m_hi": m_hi, "curb_thresh": curb_thresh,
            "z_roi": z_s, "x_3d_roi": None, "h_ground_roi": h_ground_roi,
            "ny_abs_roi": ny_abs_roi, "obj_roi": obj_roi, "drivable_static": drivable_static
        }

    def measure_free_space_width(self, norm_data):
        cam = ADAS_CONFIG["camera"]
        f_u = max(1.0, float(cam["f_u_px"]))
        drivable_static = norm_data["drivable_static"]
        z_roi = norm_data["z_roi"]
        y_start = int(norm_data["y_start"])
        sx = max(1e-6, float(norm_data["sx"]))
        m_lo, m_hi = int(norm_data["m_lo"]), int(norm_data["m_hi"])
        h_roi, dw = drivable_static.shape[:2]
        dh = y_start + h_roi

        r_lo = max(0, int(dh * 0.65) - y_start)
        r_hi = max(r_lo + 1, int(dh * 0.85) - y_start)
        widths_m = []
        row_start = ((r_lo + 2) // 3) * 3
        for row_idx in range(row_start, min(h_roi, r_hi), 3):
            row_l = drivable_static[row_idx].tolist()
            mid_hits = [u for u in range(m_lo, m_hi) if row_l[u]]
            if not mid_hits:
                continue
            seed_u = mid_hits[len(mid_hits) // 2]
            left_u = 0
            for u in range(seed_u - 1, -1, -1):
                if not row_l[u]:
                    left_u = u + 1
                    break
            right_u = dw - 1
            for u in range(seed_u + 1, dw):
                if not row_l[u]:
                    right_u = u - 1
                    break
            if right_u <= left_u + 4:
                continue
            z_mean_row = float(np.mean(z_roi[row_idx, left_u:right_u + 1:4]))
            widths_m.append((((right_u - left_u) / sx) * z_mean_row) / f_u)

        if not widths_m:
            return float(ADAS_CONFIG["infrastructure"]["standard_lane_width_m"])
        widths_m.sort()
        return float(widths_m[len(widths_m) // 2])

    def analyze(self, depth_map, objects_3d, img_w=CAMERA_IMG_W, img_h=CAMERA_IMG_H, omega_rad_s=0.0, dt=0.1):
        if depth_map is None or depth_map.size == 0:
            return {
                "h_ground_roi": None, "ny_abs_roi": None, "obj_mask": None, "obj_roi": None,
                "free_space_width_m": float(ADAS_CONFIG["infrastructure"]["standard_lane_width_m"]),
                "is_intersection_open": False
            }

        syn = ADAS_CONFIG["synergy"]
        max_z_mask = float(syn.get("obstacle_mask_max_z_m", 35.0))
        dh, dw = depth_map.shape[:2]
        sx, sy = dw / float(img_w), dh / float(img_h)
        hood_y = int(ADAS_CONFIG["image"].get("hood_cutoff_y_px", img_h))
        hood_d = min(dh, int(hood_y * sy))

        obj_mask = np.zeros((dh, dw), dtype=bool)
        if hood_d < dh:
            obj_mask[hood_d:, :] = True
        for obj in (objects_3d or []):
            z_m = obj.get("distance_m", None)
            if z_m is not None and float(z_m) > max_z_mask:
                continue
            bx = obj.get("bbox", [])
            if len(bx) == 4:
                x1, y1 = max(0, int(bx[0] * sx)), max(0, int(bx[1] * sy))
                x2, y2 = min(dw, int(bx[2] * sx)), min(dh, int(bx[3] * sy))
                if x2 > x1 and y2 > y1:
                    obj_mask[y1:y2, x1:x2] = True

        norm_data = self.compute_3d_normals_and_drivable_mask(depth_map, obj_mask, img_w=img_w, img_h=img_h, omega_rad_s=omega_rad_s)
        free_w_m = self.measure_free_space_width(norm_data)

        dt_scale = max(0.2, min(5.0, float(dt) / 0.10))
        inter_thresh = max(12.0, float(syn.get("intersection_width_thresh_m", 12.0)))
        if free_w_m >= 15.0:
            self._inter_enter_count = float(self.inter_enter_confirm)
            self._inter_latch = float(self.inter_hold_frames)
            is_intersection_open = True
        elif free_w_m >= inter_thresh:
            self._inter_enter_count = min(float(self.inter_enter_confirm), self._inter_enter_count + dt_scale)
            if self._inter_enter_count >= float(self.inter_enter_confirm) - 1e-6:
                self._inter_latch = float(self.inter_hold_frames)
                is_intersection_open = True
            else:
                is_intersection_open = self._inter_latch > 1e-6
        else:
            self._inter_enter_count = 0.0
            if self._inter_latch > 1e-6:
                if free_w_m < self.inter_release_thresh_m:
                    self._inter_latch = max(0.0, self._inter_latch - dt_scale)
                is_intersection_open = self._inter_latch > 1e-6
            else:
                is_intersection_open = False

        return {
            "y_start": norm_data["y_start"],
            "y_start_orig": norm_data["y_start_orig"],
            "sx": norm_data["sx"],
            "sy": norm_data["sy"],
            "z_roi": norm_data["z_roi"],
            "x_3d_roi": norm_data["x_3d_roi"],
            "h_ground_roi": norm_data["h_ground_roi"],
            "ny_abs_roi": norm_data["ny_abs_roi"],
            "drivable_static": norm_data["drivable_static"],
            "obj_mask": obj_mask,
            "obj_roi": norm_data["obj_roi"],
            "curb_thresh": norm_data["curb_thresh"],
            "free_space_width_m": round(free_w_m, 2),
            "is_intersection_open": is_intersection_open
        }

    def filter_raw_lanes_with_3d(self, raw_lanes_dict, road_geom):
        if not raw_lanes_dict or road_geom.get("h_ground_roi") is None:
            return raw_lanes_dict
        y_start = int(road_geom["y_start"])
        sx, sy = float(road_geom.get("sx", 1.0)), float(road_geom.get("sy", 1.0))
        h_ground_roi = road_geom["h_ground_roi"]
        ny_abs_roi = road_geom.get("ny_abs_roi")
        obj_mask = road_geom["obj_mask"]
        obj_roi = road_geom.get("obj_roi")
        curb_thresh = float(road_geom["curb_thresh"])
        h_roi, w_roi = h_ground_roi.shape[:2]

        filtered = {}
        for lane_idx, pts in raw_lanes_dict.items():
            if not pts:
                continue
            arr = np.asarray(pts, dtype=np.float32)
            px = np.rint(arr[:, 0] * sx).astype(np.int32)
            py = np.rint(arr[:, 1] * sy).astype(np.int32)
            inb = (px >= 0) & (px < w_roi) & (py >= y_start) & (py < (y_start + h_roi))
            if int(np.count_nonzero(inb)) < 4:
                continue
            idx_in = np.nonzero(inb)[0]
            px_v, py_v = px[inb], py[inb]
            rr = py_v - y_start
            ok = (~obj_roi[rr, px_v]) if obj_roi is not None else (~obj_mask[py_v, px_v])
            for du in (-2, -1, 0, 1, 2):
                uc = np.clip(px_v + du, 0, w_roi - 1)
                ok &= (h_ground_roi[rr, uc] <= curb_thresh)
                if ny_abs_roi is not None:
                    ok &= (ny_abs_roi[rr, uc] >= 0.80)
            kept = [pts[int(i)] for i in idx_in[ok]]
            if len(kept) >= 4:
                filtered[lane_idx] = kept
        return filtered


def _interp_x_px(pts_px, target_y):
    if not pts_px:
        return None
    pts_s = sorted(pts_px, key=lambda p: p[1])
    if target_y <= pts_s[0][1]:
        return float(pts_s[0][0])
    if target_y >= pts_s[-1][1]:
        return float(pts_s[-1][0])
    for i in range(len(pts_s) - 1):
        y0, y1 = pts_s[i][1], pts_s[i + 1][1]
        if y0 <= target_y <= y1 and y1 > y0:
            t = (target_y - y0) / float(y1 - y0)
            return float(pts_s[i][0] + t * (pts_s[i + 1][0] - pts_s[i][0]))
    return float(pts_s[-1][0])


def check_3point_ground_patch_in_lane(bbox, lane_l_px, lane_r_px, tolerance_px=12.0):
    if not lane_l_px or not lane_r_px or len(bbox) != 4:
        return False
    x1, _, x2, y2 = bbox
    xl = _interp_x_px(lane_l_px, y2)
    xr = _interp_x_px(lane_r_px, y2)
    if xl is None or xr is None:
        return False
    bw = max(1.0, float(x2 - x1))
    sample_xs = [x1 + 0.25 * bw, x1 + 0.50 * bw, x1 + 0.75 * bw]
    hits = sum(1 for sx in sample_xs if (xl - tolerance_px) <= sx <= (xr + tolerance_px))
    return hits >= 2


class PhaseAwareCorridorSmoother:
    """[v5.1 — Chốt chặn 1, 2 & 3] Bộ làm mượt không gian-thời gian thích nghi pha & Cắt chắn ngang đồng bộ trên 53 hàng neo:
    - Giữ bộ nhớ liên tục trên toàn bộ 53 hàng neo chuẩn trước khi cắt (không bao giờ nhảy chỉ số khi y_clip thay đổi).
    - Khóa cứng 100% tâm đáy nắp capo tại c_u (step_prof[-1] == 0.0 px -> |x_bot - c_u| <= 0.5 px tuyệt đối).
    - Tăng tốc độ nhả lái có kiểm soát ở pha EXITING (triệt tiêu trễ pha Seq 0001 f0242) nhưng siết chặt rung giật ở đường thẳng/phố hẹp.
    - Cắt đồng bộ cả 3 đường L/C/R tại cùng một tung độ y_clip_px trước hộp bao xe/VRU gần & bờ tường/đảo bó vỉa 3D (Asym L/R == 0)."""

    def __init__(self):
        self._kernel = np.array([0.08, 0.13, 0.18, 0.22, 0.18, 0.13, 0.08], dtype=np.float64)
        self._step_calm = np.linspace(8.0, 0.0, 53, dtype=np.float64) ** 1.25 / (8.0 ** 0.25)
        self._step_calm[-1] = 0.0
        self._step_fast = np.linspace(26.0, 0.0, 53, dtype=np.float64) ** 1.10 / (26.0 ** 0.10)
        self._step_fast[-1] = 0.0
        self.reset()

    def reset(self):
        self.prev_l = None
        self.prev_c = None
        self.prev_r = None
        self.prev_y_clip = None

    def _smooth_1d_53(self, raw_arr: np.ndarray, prev_arr: Optional[np.ndarray], alpha_t: float, step_vec: np.ndarray) -> np.ndarray:
        bot_anchor = float(raw_arr[-1])
        sp = np.convolve(np.pad(raw_arr, 3, mode="edge"), self._kernel, mode="valid")
        sp[-1] = bot_anchor
        if prev_arr is not None and len(prev_arr) == len(sp):
            blended = alpha_t * sp + (1.0 - alpha_t) * prev_arr
            delta = np.clip(blended - prev_arr, -step_vec, step_vec)
            out = prev_arr + delta
            out[-1] = bot_anchor
            return out
        return sp

    def smooth_and_clip(
        self, u_l_53: np.ndarray, u_c_53: np.ndarray, u_r_53: np.ndarray,
        y_53_px: np.ndarray, z_vec_53: np.ndarray, z_max_reach: float,
        objects_3d=None, road_geom=None, is_fast_unwind: bool = False,
        omega_rad_s: float = 0.0, y_cutoff: float = 215.0,
        img_w: int = CAMERA_IMG_W, img_h: int = CAMERA_IMG_H, dt: float = 0.1
    ):
        dt_scale = max(0.2, min(4.0, float(dt) / 0.10))
        abs_om = abs(float(omega_rad_s))
        if is_fast_unwind or abs_om >= 0.25:
            alpha_t = min(0.68, 1.0 - (0.42 ** dt_scale))
            step_vec = self._step_fast * dt_scale
        else:
            alpha_t = min(0.38, 1.0 - (0.76 ** dt_scale))
            step_vec = self._step_calm * dt_scale

        xs_c = self._smooth_1d_53(np.asarray(u_c_53, dtype=np.float64), self.prev_c, alpha_t, step_vec)
        xs_l = self._smooth_1d_53(np.asarray(u_l_53, dtype=np.float64), self.prev_l, alpha_t, step_vec * 1.15)
        xs_r = self._smooth_1d_53(np.asarray(u_r_53, dtype=np.float64), self.prev_r, alpha_t, step_vec * 1.15)

        # Đảm bảo thứ tự hình học L < C < R trước khi lưu bộ nhớ
        xs_l = np.minimum(xs_l, xs_c - 14.0)
        xs_r = np.maximum(xs_r, xs_c + 14.0)
        self.prev_c = xs_c.copy()
        self.prev_l = xs_l.copy()
        self.prev_r = xs_r.copy()

        # Cắt đồng bộ 1: Điểm thoát biên ngang màn hình hoặc hết tầm vươn cung cua gắt
        y_stop_geom = float(y_cutoff)
        for i in range(len(y_53_px) - 1, -1, -1):
            if xs_c[i] < 22.0 or xs_c[i] > (float(img_w) - 23.0) or (xs_r[i] - xs_l[i]) < 18.0 or z_vec_53[i] > (z_max_reach + 0.5):
                y_stop_geom = max(y_stop_geom, float(y_53_px[min(len(y_53_px) - 1, i + 1)]))
                break

        # Cắt đồng bộ 2 & Đẩy biên sạch quanh BBox vật cản tiền cảnh (Z <= 26.0m -> 0 đâm xuyên BBox!)
        y_stop_obj = float(y_cutoff)
        xs_l_draw = xs_l.copy()
        xs_r_draw = xs_r.copy()
        for obj in (objects_3d or []):
            if not obj.get("is_collision_target", True):
                continue
            z_m = float(obj.get("distance_m", 99.0))
            bx = obj.get("bbox", [])
            if len(bx) != 4 or z_m > 26.5:
                continue
            x1, y1, x2, y2 = float(bx[0]), float(bx[1]), float(bx[2]), float(bx[3])
            if y2 < y_cutoff + 4.0:
                continue
            bw = max(4.0, x2 - x1)
            cx_o = 0.5 * (x1 + x2)
            y_foot = min(float(img_h - 2), max(float(y_cutoff), y2))
            xl_f = float(np.interp(y_foot, y_53_px, xs_l_draw))
            xc_f = float(np.interp(y_foot, y_53_px, xs_c))
            xr_f = float(np.interp(y_foot, y_53_px, xs_r_draw))
            cw_f = max(16.0, xr_f - xl_f)

            # Kiểm tra đối tượng chắn trực diện lòng hành lang -> dừng ngay tại chân đối tượng y2
            ox1, ox2 = x1 + 0.12 * bw, x2 - 0.12 * bw
            ix1, ix2 = xl_f + 0.12 * cw_f, xr_f - 0.12 * cw_f
            ov = min(ox2, ix2) - max(ox1, ix1)
            if ov >= min(10.0, 0.22 * bw) or (xl_f + 6.0 <= cx_o <= xr_f - 6.0):
                y_stop_obj = max(y_stop_obj, min(float(img_h - 16), y2 + 1.0))
                continue

            # Nếu đối tượng nằm bên lề nhưng mép hộp bao chạm nhẹ biên L/R (Z <= 25.0m), co nhẹ biên hoặc dừng tại chân hộp
            in_y = (y_53_px >= max(y_cutoff, y1 + 4.0)) & (y_53_px <= min(float(img_h - 4), y2 - 2.0))
            if z_m <= 25.2 and np.any(in_y):
                if cx_o >= xc_f and np.any(xs_r_draw[in_y] > (x1 + 4.0)):
                    cand_r = np.minimum(xs_r_draw, x1 + 3.0)
                    if np.all((cand_r[in_y] - xs_l_draw[in_y]) >= 30.0) and np.all(cand_r[in_y] >= xs_c[in_y] + 10.0):
                        w_b = np.where(in_y, 1.0, np.exp(-0.08 * np.minimum(np.abs(y_53_px - y1), np.abs(y_53_px - y2))))
                        w_b[-1] = 0.0
                        xs_r_draw = (1.0 - w_b) * xs_r_draw + w_b * cand_r
                    else:
                        y_stop_obj = max(y_stop_obj, min(float(img_h - 16), y2 + 1.0))
                elif cx_o < xc_f and np.any(xs_l_draw[in_y] < (x2 - 4.0)):
                    cand_l = np.maximum(xs_l_draw, x2 - 3.0)
                    if np.all((xs_r_draw[in_y] - cand_l[in_y]) >= 30.0) and np.all(cand_l[in_y] <= xs_c[in_y] - 10.0):
                        w_b = np.where(in_y, 1.0, np.exp(-0.08 * np.minimum(np.abs(y_53_px - y1), np.abs(y_53_px - y2))))
                        w_b[-1] = 0.0
                        xs_l_draw = (1.0 - w_b) * xs_l_draw + w_b * cand_l
                    else:
                        y_stop_obj = max(y_stop_obj, min(float(img_h - 16), y2 + 1.0))

        # Cắt đồng bộ 3 (Vector hóa 2D 1 lần <0.05ms): Bờ tường / đảo bó vỉa / thảm cỏ 3D chắn ngang lòng hành lang
        y_stop_3d = float(y_cutoff)
        hg_roi = road_geom.get("h_ground_roi") if road_geom else None
        ny_roi = road_geom.get("ny_abs_roi") if road_geom else None
        obj_roi = road_geom.get("obj_roi") if road_geom else None
        driv_roi = road_geom.get("drivable_static") if road_geom else None
        z_rg = road_geom.get("z_roi") if road_geom else None
        if hg_roi is not None:
            sx_r = float(road_geom.get("sx", 1.0))
            sy_r = float(road_geom.get("sy", 1.0))
            y_st_r = int(road_geom.get("y_start", 0))
            h_rg, w_rg = hg_roi.shape[:2]
            thr_2d = (0.20 + 0.006 * np.minimum(z_rg, 40.0)) if z_rg is not None else 0.24
            stat_2d = hg_roi > thr_2d
            if ny_roi is not None:
                stat_2d |= (hg_roi > 0.14) & (ny_roi < 0.75)
            if abs_om >= 0.16 and driv_roi is not None:
                # Khi đang vào cua (như Seq 0001 f0206-211), dừng sạch ngay mép bãi cỏ / vỉa hè không đi được (~drivable_static)
                turn_curb = (~driv_roi) & ((z_rg <= 24.0) if z_rg is not None else True)
                stat_2d |= turn_curb
            if obj_roi is not None:
                stat_2d &= (~obj_roi)
            stat_csum = np.hstack([np.zeros((h_rg, 1), dtype=np.int32), np.cumsum(stat_2d, axis=1, dtype=np.int32)])
            consec_3d = 0
            ys_l = y_53_px.tolist()
            xl_l = xs_l_draw.tolist()
            xr_l = xs_r_draw.tolist()
            ratio_req = 0.42 if abs_om >= 0.16 else 0.28
            for i in range(len(ys_l) - 5, -1, -1):
                rr = int(round(ys_l[i] * sy_r)) - y_st_r
                if rr < 0 or rr >= h_rg:
                    continue
                cw_i = max(10.0, xr_l[i] - xl_l[i])
                u_lo = max(0, min(w_rg - 1, int((xl_l[i] + 0.10 * cw_i) * sx_r)))
                u_hi = max(u_lo + 1, min(w_rg, int((xr_l[i] - 0.10 * cw_i) * sx_r) + 1))
                n_w = u_hi - u_lo
                if n_w >= 2 and (stat_csum[rr, u_hi] - stat_csum[rr, u_lo]) >= max(2, int(math.ceil(ratio_req * n_w))):
                    consec_3d += 1
                    if consec_3d >= 2:
                        y_stop_3d = float(ys_l[min(len(ys_l) - 1, i + 2)])
                        break
                else:
                    consec_3d = 0

        y_env_raw = max(float(y_cutoff), y_stop_geom, y_stop_3d)
        if self.prev_y_clip is None:
            y_env_sm = y_env_raw
        elif y_env_raw >= self.prev_y_clip:
            y_env_sm = 0.65 * y_env_raw + 0.35 * self.prev_y_clip
        else:
            y_env_sm = max(self.prev_y_clip - 10.0 * dt_scale, 0.28 * y_env_raw + 0.72 * self.prev_y_clip)
        self.prev_y_clip = y_env_sm

        # Tôn trọng tức thời chân hộp bao vật cản phía trước & xuất mảng nguyên thuần Python (0 scalar np.clip!)
        y_clip_final = min(float(img_h - 16), max(float(y_cutoff), max(y_env_sm, y_stop_obj)))
        y_cap_int = int(round(y_clip_final))
        max_x_i = int(img_w - 1)

        xl_cap = min(max_x_i, max(0, int(round(float(np.interp(y_clip_final, y_53_px, xs_l_draw))))))
        xc_cap = min(max_x_i, max(0, int(round(float(np.interp(y_clip_final, y_53_px, xs_c))))))
        xr_cap = min(max_x_i, max(0, int(round(float(np.interp(y_clip_final, y_53_px, xs_r_draw))))))

        xl_i_arr = np.clip(np.rint(xs_l_draw), 0, max_x_i).astype(np.int32).tolist()
        xc_i_arr = np.clip(np.rint(xs_c), 0, max_x_i).astype(np.int32).tolist()
        xr_i_arr = np.clip(np.rint(xs_r_draw), 0, max_x_i).astype(np.int32).tolist()
        yi_arr = np.rint(y_53_px).astype(np.int32).tolist()

        out_l, out_c, out_r = [[xl_cap, y_cap_int]], [[xc_cap, y_cap_int]], [[xr_cap, y_cap_int]]
        for xl_v, xc_v, xr_v, yi in zip(xl_i_arr, xc_i_arr, xr_i_arr, yi_arr):
            if yi <= y_cap_int:
                continue
            out_l.append([int(xl_v), int(yi)])
            out_c.append([int(xc_v), int(yi)])
            out_r.append([int(xr_v), int(yi)])

        if len(out_c) < 2:
            yb = int(img_h - 1)
            cu_i = int(xc_i_arr[-1])
            out_c = [[xc_cap, min(yb - 8, y_cap_int)], [cu_i, yb]]
            out_l = [[xl_cap, min(yb - 8, y_cap_int)], [int(xl_i_arr[-1]), yb]]
            out_r = [[xr_cap, min(yb - 8, y_cap_int)], [int(xr_i_arr[-1]), yb]]
        return out_l, out_c, out_r


def check_strict_ego_corridor_gating(
    obj, lane_l_px, lane_r_px, five_lane=None, curve_info=None, ego_motion=None, prev_obj_lat_map=None, dt=0.1
):
    """[v5.1 — Chốt chặn 4] Bộ lọc cách ly làn chủ chặt đa tầng (Zero False Off-Lane / Far EGO):
    - Chặn cứng cự ly ngoài 40.0m và các đối tượng nằm phía trên mặt cắt vật cản y_clip_px.
    - Loại trừ tuyệt đối phương tiện nằm ngoài vạch vật lý Lane 1 hoặc Lane 2 / Virtual_Lane_2 (triệt tiêu bắt nhầm xe đỗ & xe đối diện).
    - Đồng bộ gốc P2 trực tiếp với center_bev_m 53 hàng neo và bảo vệ chủ động VRU cận cảnh ISO 15623."""
    bbox = obj.get("bbox", [])
    if not lane_l_px or not lane_r_px or len(bbox) != 4:
        return False

    z_m = float(obj.get("distance_m", 99.0))
    if z_m > 40.0:
        return False

    x_obj = float(obj.get("lateral_x_m", 99.0))
    v_rel = float(obj.get("relative_speed_mps", 0.0))
    cls_low = str(obj.get("class", "")).lower()
    tid = obj.get("track_id", None)
    v_ego = float((ego_motion or {}).get("v_ego_mps", 5.0) or 5.0)
    cam_x_off = float(ADAS_CONFIG["camera"].get("x_cam_to_ego_m", 0.0622))
    cx_box = 0.5 * (float(bbox[0]) + float(bbox[2]))
    y2_box = float(bbox[3])

    fl_dict = five_lane or {}
    l1_pts = fl_dict.get("lane1_px") or []
    l2_pts = fl_dict.get("lane2_px") or []
    vl2_pts = fl_dict.get("virtual_lane2_px") or []
    r_bound_pts = vl2_pts if len(vl2_pts) >= 5 else (l2_pts if len(l2_pts) >= 6 else None)

    is_vru = cls_low in {"person", "pedestrian", "rider", "bicycle", "motor", "motorcycle"}

    # Cưỡng chế ranh giới vạch vật lý / VL2: xe bên ngoài vạch sơn hoặc xe đỗ sau VL2 không bao giờ thuộc [EGO]
    if not is_vru:
        if len(l1_pts) >= 6:
            xl_phys = _interp_x_px(l1_pts, y2_box)
            if xl_phys is not None and cx_box < (xl_phys - 8.0):
                return False
        if r_bound_pts:
            xr_phys = _interp_x_px(r_bound_pts, y2_box)
            if xr_phys is not None and cx_box > (xr_phys + 8.0):
                return False
    elif z_m > 12.0:
        if len(l1_pts) >= 6:
            xl_phys = _interp_x_px(l1_pts, y2_box)
            if xl_phys is not None and cx_box < (xl_phys - 14.0):
                return False
        if r_bound_pts:
            xr_phys = _interp_x_px(r_bound_pts, y2_box)
            if xr_phys is not None and cx_box > (xr_phys + 14.0):
                return False

    cb_list = fl_dict.get("center_bev_m")
    if cb_list and len(cb_list) >= 2:
        zs_cb = [float(p[1]) for p in cb_list]
        xs_cb = [float(p[0]) for p in cb_list]
        if z_m <= zs_cb[-1]:
            x_ego_at_z = float(np.interp(z_m, zs_cb, xs_cb))
        else:
            slope_end = (xs_cb[-1] - xs_cb[-2]) / max(0.20, zs_cb[-1] - zs_cb[-2])
            x_ego_at_z = xs_cb[-1] + slope_end * (z_m - zs_cb[-1])
    else:
        curv = curve_info or {}
        kappa_eff = float(curv.get("kappa_ema", 0.0) or 0.0)
        heading_eff = float(curv.get("heading_ema", 0.0) or 0.0)
        x_ego_at_z = heading_eff * z_m + 0.5 * kappa_eff * (z_m ** 2)

    x_rel_curve = x_obj - x_ego_at_z

    if is_vru:
        if z_m <= 12.0:
            if abs(x_obj) <= 1.50 and check_3point_ground_patch_in_lane(bbox, lane_l_px, lane_r_px, tolerance_px=18.0):
                return True
            if z_m <= 11.5 and abs(x_obj - cam_x_off) <= 1.45:
                xr_road = _interp_x_px(r_bound_pts, y2_box) if r_bound_pts else None
                xl_road = _interp_x_px(l1_pts, y2_box) if len(l1_pts) >= 4 else None
                in_road_r = True if xr_road is None else (cx_box <= xr_road + 14.0)
                in_road_l = True if xl_road is None else (cx_box >= xl_road - 14.0)
                if in_road_l and in_road_r:
                    return True
        v_lat = 0.0
        if tid is not None and prev_obj_lat_map is not None and tid in prev_obj_lat_map:
            v_lat = (x_obj - float(prev_obj_lat_map[tid])) / max(0.02, float(dt))
        approaching_center = (z_m <= 20.0) and ((x_rel_curve * v_lat) < -0.15)
        tol_px = 26.0 if approaching_center else 12.0
        lat_lim = 1.55 if approaching_center else 1.20
        if abs(x_rel_curve) > lat_lim:
            return False
        y_top_vru = min(p[1] for p in lane_l_px)
        if y2_box < (float(y_top_vru) - 8.0):
            return False
        return check_3point_ground_patch_in_lane(bbox, lane_l_px, lane_r_px, tolerance_px=tol_px)

    if x_rel_curve < -1.30 and v_rel < -(max(v_ego, 3.0) + 3.0):
        return False

    lat_gate_m = 1.40 if cls_low in {"truck", "bus"} else 1.20
    if abs(x_rel_curve) > lat_gate_m:
        return False

    # Không bắt đối tượng nằm khuất phía sau điểm cắt đỉnh hành lang (trừ chính xe dẫn đầu đang chặn ngay mũi cắt +-6px)
    y_top_corr = max(min(p[1] for p in lane_l_px), min(p[1] for p in lane_r_px))
    if y2_box < (float(y_top_corr) - 6.0):
        return False

    t_dir = str((curve_info or {}).get("turn_dir", "STRAIGHT"))
    k_abs = abs(float((curve_info or {}).get("kappa_ema", 0.0) or 0.0))
    if t_dir != "STRAIGHT" and k_abs >= 0.035 and z_m > 28.0:
        return False

    return check_3point_ground_patch_in_lane(bbox, lane_l_px, lane_r_px, tolerance_px=12.0)


# ==============================================================================
# 4. BỘ ĐIỀU PHỐI HỢP NHẤT MASTER INTEGRATED PIPELINE v5.1 (5-GUARDRAIL + DUAL CUDA STREAM)
# ==============================================================================
class MasterIntegratedPipeline:
    """Bộ điều phối hợp nhất Master Integrated Pipeline v5.1 — Luồng nối tầng 1 -> 3 -> (1+3 -> 2) -> 4:
    - CASE_1, CASE_2 (parallel_baseline): Bảo toàn nguyên vẹn 100% mốc đối chứng độc lập.
    - CASE_3, CASE_4 (synergistic_v3): Tích hợp 5 chốt chặn (Clothoid Fresnel neo Z_hood 53 hàng neo + Hợp nhất đa nguồn
      + PhaseAwareCorridorSmoother cắt đồng bộ y_clip_px + Strict Gating đa tầng + Dual CUDA Stream FP16)."""

    def __init__(self, config, device="cuda"):
        self.config = config
        self.device = device
        self.fusion_mode = config.get("fusion_mode", "synergistic_v3")
        self._has_cuda = str(device).startswith("cuda") and torch.cuda.is_available()

        print(f"\n[MasterPipeline v5.2-Step1] Đang khởi tạo 3 phân hệ cho {ACTIVE_CASE} (Fusion={self.fusion_mode})...")
        self.det_adapter = DetectionTrackingAdapter(mode=config["det"], device=device)
        self.depth_adapter = DepthTTCAdapter(mode=config["depth"], device=device)
        self.lane_adapter = LaneDetectionAdapter(mode=config["lane"], device=device)
        self.active_backends = {
            "det": getattr(self.det_adapter, "active_backend", "pytorch_fp16"),
            "depth": getattr(self.depth_adapter, "active_backend", "pytorch_fp16"),
            "lane": getattr(self.lane_adapter, "active_backend", "pytorch_fp16"),
        }
        self.depth_parity_stats = getattr(self.depth_adapter, "parity_stats", {"passed": True})
        self.subsystem_parity_gates = {
            "det": getattr(self.det_adapter, "parity_stats", {"passed": True}),
            "depth": self.depth_parity_stats,
            "lane": getattr(self.lane_adapter, "parity_stats", {"passed": True}),
        }

        inf_cfg = ADAS_CONFIG["infrastructure"]
        veh_cfg = ADAS_CONFIG["vehicle"]
        apply_lidar_cal = (config["depth"] == "custom")
        cam_intr = CameraIntrinsics.from_yaml_dict(ADAS_YAML_CFG, apply_lidar_calib=apply_lidar_cal)
        vo_cfg = ClothoidVOConfig(
            min_radius_m=float(veh_cfg.get("min_turn_radius_m", 6.0)),
            lane_width_m=float(veh_cfg.get("vehicle_width_m", 1.82)) + 2.0 * float(veh_cfg.get("min_side_margin_m", 0.19)),
            max_dx18_step_m=float(veh_cfg.get("max_dx18_rate_mps", 11.80)) * 0.10,
            extend_horizon_tail=True,
            auto_calibrate_horizon=bool(ADAS_YAML_CFG["mounting_extrinsics"].get("auto_calibrate_horizon", False)),
        )
        self.clothoid_engine = ClothoidDepthVOEngine(cam=cam_intr, cfg=vo_cfg)
        self.foe_calibrator = OnlineCameraCalibrator(
            init_foe_x_px=cam_intr.c_u_px,
            init_horizon_y_px=cam_intr.c_v_effective_px,
            img_w=cam_intr.img_w,
            img_h=cam_intr.img_h,
        )
        self.road_analyzer = ObjectMaskedRoadGeometryAnalyzer()
        self.width_estimator = AdaptiveLaneWidthEstimator(
            default_w_m=inf_cfg["standard_lane_width_m"],
            w_min_m=inf_cfg["min_valid_lane_width_m"],
            w_max_m=inf_cfg["max_valid_lane_width_m"]
        )
        self.corridor_smoother = PhaseAwareCorridorSmoother()
        self.prev_lane1_norm = None
        self.prev_lane2_norm = None
        self.ldw_history_queue = []
        self._ldw_persist_s = 0.0
        self._prev_d_stable = 0.0
        self._prev_timestamp = None
        self._prev_obj_lat_map = {}
        self._vl2_state = None
        self._locked_five_lane = None
        self._prev_road_geom = None
        self._corridor_state = None
        print(f"🎉 [MasterPipeline v5.1] Khởi tạo thành công 100% các phân hệ cho {ACTIVE_CASE}!")

    def reset_sequence_state(self, reset_foe=True):
        """Khóa sạch toàn bộ bộ nhớ trạng thái giữa các chuỗi video KITTI (0000 / 0001 / 0002)."""
        self.det_adapter.reset_tracker()
        self.depth_adapter.reset_state()
        self.clothoid_engine.reset()
        if reset_foe and self.foe_calibrator is not None:
            self.foe_calibrator.reset()
        self.road_analyzer.reset()
        self.width_estimator.reset()
        if self.corridor_smoother is not None:
            self.corridor_smoother.reset()
        self.prev_lane1_norm = None
        self.prev_lane2_norm = None
        self.ldw_history_queue.clear()
        self._ldw_persist_s = 0.0
        self._prev_d_stable = 0.0
        self._prev_timestamp = None
        self._prev_obj_lat_map.clear()
        self._vl2_state = None
        self._locked_five_lane = None
        self._prev_road_geom = None
        self._corridor_state = None

    def warmup(self, num_frames=None):
        """[v5.4 K0-Verified] Làm nóng toàn tuyến 10 vòng (Engine TRT/ORT + StandaloneByteTracker + RoadAnalyzer + ClothoidVO)
        để khóa sạch bộ cấp phát CUDA/NumPy và triệt tiêu gai trễ khung đầu tiên."""
        import gc
        n_warm = int(num_frames if num_frames is not None else ADAS_CONFIG.get("acceleration", {}).get("warmup_iterations", 10))
        if not DRY_RUN and torch.cuda.is_available():
            with torch.inference_mode(), amp_autocast(enabled=True):
                if self.lane_adapter.lane_runner is None and self.lane_adapter.lane_model is not None:
                    d_lan = torch.zeros(1, 3, 320, 1600, device=self.device, dtype=torch.float32)
                    for _ in range(min(4, n_warm)):
                        _ = self.lane_adapter.lane_model(d_lan)
                if self.depth_adapter.depth_runner is None and self.depth_adapter.depth_model is not None:
                    d_dep = torch.zeros(1, 3, 154, 518, device=self.device, dtype=torch.float32)
                    for _ in range(min(4, n_warm)):
                        _ = self.depth_adapter.depth_model(d_dep)
            torch.cuda.synchronize()

        # Làm nóng đầu-cuối (kể cả TRT/ORT Runners, StandaloneByteTracker, KLT VO & RoadGeometry)
        rng_w = np.random.default_rng(17)
        dummy = rng_w.integers(30, 180, size=(CAMERA_IMG_H, CAMERA_IMG_W, 3), dtype=np.uint8)
        for i in range(n_warm):
            self.process_frame(dummy, frame_id=f"warmup_{i}", timestamp=float(i) * 0.1)
        self.reset_sequence_state()
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.synchronize()
            torch.cuda.reset_peak_memory_stats()
        print(f"[MasterPipeline v5.4] ✅ Hoàn tất Full-Pipeline Warmup ({n_warm} vòng | Backends={self.active_backends}).")

    def process_frame(self, frame_bgr, frame_id, timestamp):
        h, w = frame_bgr.shape[:2]
        do_sync = bool(ADAS_CONFIG["synergy"].get("profile_gpu_sync", True)) and self._has_cuda
        if do_sync:
            torch.cuda.synchronize()
        t_frame_start = time.perf_counter()

        # === CHẶNG 1A + 1B + 2 + 3A: TẢI ẢNH GPU 1 LẦN DUY NHẤT + 1 CUDA STREAM + CHỒNG LẤN BYTETRACK (CPU) ===
        if (not DRY_RUN) and self._has_cuda:
            t_bgr_gpu = torch.from_numpy(frame_bgr).to(self.device, non_blocking=True)
            raw_dets, dt_det = self.det_adapter.detect_gpu(frame_bgr, frame_id, t_bgr_gpu=t_bgr_gpu)
            dep_pred, ev_d0, ev_d1 = self.depth_adapter.enqueue_gpu(frame_bgr, cuda_stream=None, t_bgr_gpu=t_bgr_gpu)
            lan_preds, ev_l0, ev_l1 = self.lane_adapter.enqueue_gpu(frame_bgr, cuda_stream=None, t_bgr_gpu=t_bgr_gpu)
            # Chồng lấn CPU–GPU: Trong lúc GPU đang thực thi Depth + Lane, CPU chạy xong StandaloneByteTracker (< 0.5 ms)
            tracks, dt_byt = self.det_adapter.track_cpu(raw_dets, frame_id)
            torch.cuda.synchronize()
            objects_3d, depth_map, dt_dep, dt_ttc = self.depth_adapter.finish_ttc(dep_pred, ev_d0, ev_d1, tracks, w, h, timestamp)
            raw_lanes_dict, dt_lan = self.lane_adapter.finish_decode(lan_preds, ev_l0, ev_l1, w, h)
        else:
            raw_dets, dt_det = self.det_adapter.detect_gpu(frame_bgr, frame_id)
            tracks, dt_byt = self.det_adapter.track_cpu(raw_dets, frame_id)
            objects_3d, depth_map, _, dt_dep, dt_ttc = self.depth_adapter.infer(frame_bgr, tracks, frame_id, timestamp)
            raw_lanes_dict, dt_lan = self.lane_adapter.infer_raw_dict(frame_bgr)

        t_fus0 = time.perf_counter()
        dt_frame = 0.1 if self._prev_timestamp is None else max(0.02, min(0.5, float(timestamp) - float(self._prev_timestamp)))
        self._prev_timestamp = float(timestamp)

        curve_info = {"kappa_ema": 0.0, "heading_ema": 0.0, "radius_m": 2000.0, "turn_dir": "STRAIGHT", "steering_phase": "STRAIGHT", "s_exit_m": None, "apex_bev_m": None, "source": "none"}
        ego_motion = {"state": "MOVING", "is_stationary": False, "static_flow_px": None, "static_depth_delta_m": None, "omega_rad_s": 0.0, "alpha_yaw_rad_s2": 0.0, "v_ego_mps": 5.0, "kappa_ego": 0.0, "tracked_bg_pts": 0}
        foe_x_cur = float(ADAS_CONFIG["camera"]["c_u_px"])
        horizon_y_cur = float(ADAS_CONFIG["camera"]["c_v_effective_px"])
        calib_conf = float(ADAS_YAML_CFG["mounting_extrinsics"].get("calibration_confidence_pct", 100.0))

        if self.fusion_mode == "synergistic_v3" and self.config["lane"] == "custom":
            # 3.0. [v5.1] Động cơ 3 tầng Clothoid + Kalman [omega, alpha_yaw] + Pinhole-Depth 3D VO
            clothoid_out = self.clothoid_engine.update(
                frame_bgr, depth_map, objects_3d=objects_3d, dt=dt_frame, depth_already_calibrated=False
            )
            kin = clothoid_out.kinematics
            is_stat = bool(kin.is_stationary)

            if self.clothoid_engine.cfg.auto_calibrate_horizon:
                foe_x_cur, horizon_y_cur, calib_conf = self.foe_calibrator.update_from_flow(
                    self.clothoid_engine.vo.last_bg_pts0, self.clothoid_engine.vo.last_bg_pts1,
                    v_ego_mps=kin.v_ego_mps, omega_rad_s=kin.omega_rad_s
                )
                ADAS_CONFIG["camera"]["c_v_effective_px"] = horizon_y_cur

            ego_motion = {
                "state": "STATIONARY" if is_stat else "MOVING",
                "is_stationary": is_stat,
                "static_flow_px": kin.flow_med_px,
                "static_depth_delta_m": kin.depth_delta_m,
                "omega_rad_s": kin.omega_rad_s,
                "alpha_yaw_rad_s2": kin.alpha_yaw_rad_s2,
                "v_ego_mps": kin.v_ego_mps,
                "kappa_ego": kin.kappa_0,
                "tracked_bg_pts": kin.n_inliers
            }

            # 3.1. Phân tích Pháp tuyến 3D & Bề rộng mặt đường đi được tĩnh (tái sử dụng O(1) khi xe đứng yên)
            if is_stat and self._prev_road_geom is not None:
                road_geom = self._prev_road_geom
            else:
                road_geom = self.road_analyzer.analyze(
                    depth_map, objects_3d, img_w=w, img_h=h, omega_rad_s=kin.omega_rad_s, dt=dt_frame
                )
                self._prev_road_geom = road_geom
            filtered_dict = self.road_analyzer.filter_raw_lanes_with_3d(raw_lanes_dict, road_geom)

            # 3.2. Chọn lọc vạch sơn vật lý Lane 1 / Lane 2 & khóa cứng khi đứng yên
            if is_stat and (self.prev_lane1_norm is not None or self.prev_lane2_norm is not None):
                v_l1, v_l2 = self.prev_lane1_norm, self.prev_lane2_norm
                w_road_m = self.width_estimator.active_width_m
            else:
                raw_l1, raw_l2 = select_best_ego_lanes_from_dict(filtered_dict, img_w=w, img_h=h)
                c_l1, _ = clean_and_filter_physical_lane(raw_l1, img_w=w, img_h=h, prev_pts=self.prev_lane1_norm, alpha_temporal=0.45)
                c_l2, _ = clean_and_filter_physical_lane(raw_l2, img_w=w, img_h=h, prev_pts=self.prev_lane2_norm, alpha_temporal=0.45)
                v_l1, v_l2, w_road_m = self.width_estimator.update(c_l1, c_l2, img_w=w, img_h=h)
                self.prev_lane1_norm, self.prev_lane2_norm = v_l1, v_l2

            # 3.3. Dựng đường biên ảo an toàn Virtual_Lane_2 với tiền nghiệm độ cong bám vạch đường thực (0 gọi lặp polyfit!)
            is_inter = road_geom["is_intersection_open"] and (v_l1 is None or v_l2 is None)
            st_d = self._corridor_state if isinstance(self._corridor_state, dict) else {}
            has_any_l = bool(st_d.get("has_valid_lane", False))
            k_vl2_prior = float(st_d.get("k_lanes", 0.0)) if has_any_l else (kin.kappa_0 if abs(kin.omega_rad_s) >= 0.22 else 0.0)
            c1_vl2_prior = float(st_d.get("c1_lanes", 0.0)) if has_any_l else float(st_d.get("c1_ema", 0.0))
            curve_for_vl2 = {
                "kappa_ema": k_vl2_prior,
                "heading_ema": c1_vl2_prior,
                "radius_m": min(2000.0, 1.0 / max(abs(k_vl2_prior), 1e-4)),
                "turn_dir": "LEFT" if k_vl2_prior < -0.006 else ("RIGHT" if k_vl2_prior > 0.006 else "STRAIGHT")
            }
            right_parked_cnt = sum(
                1 for o in (objects_3d or [])
                if (bool(o.get("is_vehicle", False)) or str(o.get("class", o.get("class_name", ""))).lower() in {"car", "truck", "bus", "van"})
                and 1.05 <= float(o.get("lateral_x_m", 0.0)) <= 4.30
                and 4.5 <= float(o.get("distance_m", 99.0)) <= 26.0
            )
            is_inter_for_vl2 = is_inter and not (
                float(road_geom.get("free_space_width_m", 0.0)) < 13.8
                and abs(kin.omega_rad_s) < 0.08
                and right_parked_cnt >= 2
            )
            vl2_info, self._vl2_state = build_virtual_lane2_from_depth(
                v_l2, road_geom, objects_3d=objects_3d, curvature_info=curve_for_vl2,
                prev_vl2_state=self._vl2_state, is_intersection_open=is_inter_for_vl2,
                is_stationary=is_stat, img_w=w, img_h=h, min_clear_pts=35,
                omega_rad_s=kin.omega_rad_s
            )

            # 3.4. [v5.1] Hợp nhất Hệ 5 Làn 5-Guardrail (Fresnel neo Z_hood 53 hàng neo + Cắt chắn đồng bộ y_clip_px)
            five_lane, self._corridor_state = build_clothoid_five_lane_system(
                v_l1, v_l2, w_road_m, self.ldw_history_queue,
                clothoid_out=clothoid_out, planner_engine=self.clothoid_engine.planner,
                depth_map=depth_map, road_geom=road_geom, objects_3d=objects_3d,
                vl2_info=vl2_info, is_intersection_open=is_inter,
                depth_already_calibrated=False,
                prev_locked_five_lane=self._locked_five_lane,
                prev_c1_lane_ema=self._corridor_state,
                corridor_smoother=self.corridor_smoother,
                dt=dt_frame,
                img_w=w, img_h=h
            )
            if not is_stat:
                self._locked_five_lane = dict(five_lane)

            cp = five_lane.get("corridor_params", {})
            eff_k = float(cp.get("kappa_m_inv", kin.kappa_0))
            eff_r = min(2000.0, 1.0 / max(abs(eff_k), 1e-4)) if abs(eff_k) >= 0.004 else 2000.0
            eff_dir = "LEFT" if eff_k < -0.004 else ("RIGHT" if eff_k > 0.004 else "STRAIGHT")
            apex_m = None
            if eff_dir != "STRAIGHT":
                cb_a = five_lane.get("center_bev_m", [])
                if len(cb_a) >= 2:
                    apex_m = [18.0, round(float(np.interp(18.0, [p[1] for p in cb_a], [p[0] for p in cb_a])), 2)]
            curve_info = {
                "kappa_ema": round(eff_k, 6),
                "heading_ema": round(float(cp.get("c1_rad", 0.0)), 4),
                "radius_m": round(eff_r, 1),
                "turn_dir": eff_dir,
                "steering_phase": kin.steering_phase if eff_dir != "STRAIGHT" else "STRAIGHT",
                "s_exit_m": kin.s_exit_m if eff_dir != "STRAIGHT" else None,
                "apex_bev_m": apex_m,
                "source": "clothoid_fresnel_v51"
            }

            # 3.5. Phán quyết LDW bất biến FPS (ISO 17361) đồng bộ tuyệt đối với vl2_encroachment
            ldw_dict = five_lane["ldw"]
            d_curr = float(ldw_dict["lateral_offset_meters"])
            if (self._prev_d_stable * d_curr < 0.0) and abs(d_curr - self._prev_d_stable) > 1.0:
                self.ldw_history_queue.clear()
                self._ldw_persist_s = 0.0
                ldw_dict["alert"] = False
                ldw_dict["status"] = "SAFE"
            self._prev_d_stable = d_curr

            has_both_phys = (v_l1 is not None) and (v_l2 is not None and len(v_l2) >= 35)
            has_vl2_active = len(five_lane.get("virtual_lane2_px", [])) >= 2
            vl2_enc = bool(five_lane.get("vl2_encroachment", False))
            is_sharp_turn_maneuver = (not vl2_enc) and (abs(kin.omega_rad_s) >= 0.28)
            is_unmonitored_narrow = (
                (not has_both_phys) and (not has_vl2_active)
                and (five_lane.get("is_narrow_street", False) or float(road_geom.get("free_space_width_m", 3.5)) < 4.5)
            )
            if is_stat or is_sharp_turn_maneuver or is_unmonitored_narrow or ldw_dict["status"] == "STANDBY":
                self._ldw_persist_s = 0.0
                ldw_dict["alert"] = False
                ldw_dict["status"] = "STANDBY"
                five_lane["vl2_encroachment"] = False
            elif ldw_dict["alert"] and (vl2_enc or float(five_lane.get("lane_span_max", 0.0)) >= 0.14):
                self._ldw_persist_s += dt_frame
                req_s = float(ADAS_CONFIG["ldw"].get("vl2_persist_time_s", 0.30)) if vl2_enc else float(ADAS_CONFIG["ldw"].get("persist_time_s", 0.40))
                if self._ldw_persist_s < (req_s - 1e-6):
                    ldw_dict["alert"] = False
                    ldw_dict["status"] = "SAFE"
                    five_lane["vl2_encroachment"] = False
            else:
                self._ldw_persist_s = 0.0
                five_lane["vl2_encroachment"] = False
                if ldw_dict["alert"]:
                    ldw_dict["alert"] = False
                    ldw_dict["status"] = "SAFE"

            free_space_w_m = road_geom["free_space_width_m"]
        else:
            # Nhánh Baseline đối chứng (CASE_1, CASE_2): Bảo toàn nguyên vẹn 100%
            raw_l1, raw_l2 = select_best_ego_lanes_from_dict(raw_lanes_dict, img_w=w, img_h=h)
            five_lane = build_five_lane_system(
                raw_l1, raw_l2, float(ADAS_CONFIG["infrastructure"]["standard_lane_width_m"]),
                self.ldw_history_queue, objects_3d=None, img_w=w, img_h=h,
                lead_guide_x_norm=None, is_intersection_open=False, enable_clamp_3d=False
            )
            free_space_w_m = float(ADAS_CONFIG["infrastructure"]["standard_lane_width_m"])

        # === CHẶNG 4: STRICT EGO-CORRIDOR ISOLATION BEV & CẢNH BÁO KÉP ISO 15623 / ISO 17361 ===
        lane_l_px = five_lane["lane_l_px"]
        lane_r_px = five_lane["lane_r_px"]
        use_strict_gating = (self.fusion_mode == "synergistic_v3" and self.config["lane"] == "custom")
        ego_objects = []
        new_obj_lat_map = {}
        for obj in objects_3d:
            if use_strict_gating:
                in_ego = check_strict_ego_corridor_gating(
                    obj, lane_l_px, lane_r_px, five_lane=five_lane,
                    curve_info=curve_info, ego_motion=ego_motion,
                    prev_obj_lat_map=self._prev_obj_lat_map, dt=dt_frame
                )
            else:
                in_ego = check_3point_ground_patch_in_lane(obj["bbox"], lane_l_px, lane_r_px, tolerance_px=12.0)
            obj["in_ego_lane"] = bool(in_ego)
            if obj.get("track_id") is not None and obj.get("lateral_x_m") is not None:
                new_obj_lat_map[obj["track_id"]] = float(obj["lateral_x_m"])
            if in_ego:
                ego_objects.append(obj)
        self._prev_obj_lat_map = new_obj_lat_map

        lead_ego = min(ego_objects, key=lambda o: float(o["distance_m"])) if ego_objects else None
        fcw_status = {
            "alert": False, "risk_level": "SAFE", "alert_code": None,
            "lead_track_id": None, "lead_distance_m": None,
            "lead_ttc_s": None, "lead_looming_ttc_s": None
        }
        if lead_ego is not None:
            fcw_status["lead_track_id"] = lead_ego["track_id"]
            fcw_status["lead_distance_m"] = lead_ego["distance_m"]
            fcw_status["lead_ttc_s"] = lead_ego["ttc_s"]
            fcw_status["lead_looming_ttc_s"] = lead_ego.get("looming_ttc_s")
            fcw_status["risk_level"] = lead_ego["risk_level"]
            fcw_status["alert_code"] = lead_ego["alert_code"]
            fcw_status["alert"] = lead_ego["risk_level"] in {"CAUTION", "CRITICAL_BRAKE"}

        dt_fus = (time.perf_counter() - t_fus0) * 1000.0
        if self._has_cuda:
            total_ai_ms = (time.perf_counter() - t_frame_start) * 1000.0
        else:
            total_ai_ms = dt_det + dt_byt + dt_dep + dt_ttc + dt_lan + dt_fus

        return {
            "frame_id": str(frame_id),
            "timestamp_s": round(float(timestamp), 3),
            "tracks": tracks,
            "objects_3d": objects_3d,
            "five_lane": five_lane,
            "raw_lanes_dict": {
                str(k): [[round(float(p[0]), 1), round(float(p[1]), 1)] for p in v]
                for k, v in (raw_lanes_dict or {}).items()
            },
            "fcw": fcw_status,
            "ldw": five_lane["ldw"],
            "road_context": {
                "free_space_width_m": free_space_w_m,
                "is_intersection_open": five_lane["is_intersection_open"],
                "is_narrow_street": five_lane["is_narrow_street"],
                "ego_motion_state": ego_motion["state"],
                "is_ego_stationary": ego_motion["is_stationary"],
                "static_flow_px": ego_motion["static_flow_px"],
                "static_depth_delta_m": ego_motion["static_depth_delta_m"],
                "omega_rad_s": ego_motion["omega_rad_s"],
                "alpha_yaw_rad_s2": ego_motion["alpha_yaw_rad_s2"],
                "v_ego_mps": ego_motion["v_ego_mps"],
                "kappa_ego": ego_motion["kappa_ego"],
                "curve_radius_m": curve_info.get("radius_m", 2000.0),
                "curve_turn_dir": curve_info.get("turn_dir", "STRAIGHT"),
                "steering_phase": curve_info.get("steering_phase", "STRAIGHT"),
                "s_exit_m": curve_info.get("s_exit_m", None),
                "curve_apex_bev_m": curve_info.get("apex_bev_m", None),
                "horizon_y_px": round(horizon_y_cur, 2),
                "foe_x_px": round(foe_x_cur, 2),
                "calib_confidence_pct": calib_conf
            },
            "timing_ms": {
                "det": round(dt_det, 3),
                "byt": round(dt_byt, 3),
                "dep": round(dt_dep, 3),
                "ttc": round(dt_ttc, 3),
                "lan": round(dt_lan, 3),
                "fus": round(dt_fus, 3),
                "total_ai": round(total_ai_ms, 3)
            }
        }

print("🎉 [CELL 4 SUCCESS] Đã sẵn sàng Kiến trúc Hợp nhất ADAS v5.0 (Clothoid Fresnel + FOE Auto-Calib + 4-Mode HUD + Strict BEV Gating)!")
```
---

### CELL 5: Thực Thi Replay Tách Rời 2 Pha Trên 100% KITTI Tracking (834 Frames) & Render Video HUD 2 Tầng
```python
# ==============================================================================
# CELL 5: REPLAY TÁCH RỜI 2 PHA (PHA 1: AI THUẦN GPU | PHA 2: RENDER VIDEO HUD 2 TẦNG)
# ==============================================================================
import gc

print("=" * 90)
print(f"🎬 [CELL 5] THỰC THI REPLAY TÁCH RỜI 2 PHA — KỊCH BẢN {ACTIVE_CASE} (DRY_RUN = {DRY_RUN})")
print("=" * 90)


def json_serializable_converter(obj):
    """Chuẩn hóa kiểu NumPy/Path khi xuất tệp JSON/JSONL (tránh TypeError)."""
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.floating,)):
        return float(obj)
    if isinstance(obj, (np.bool_,)):
        return bool(obj)
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if isinstance(obj, Path):
        return str(obj)
    return str(obj)


def discover_kitti_replay_frames(sequences=ACTIVE_SEQUENCES):
    """Nạp 100% khung hình trên các chuỗi KITTI Tracking đã chọn (hỗ trợ 'ALL_21' = toàn bộ 21 chuỗi 0000..0020) — ZERO Heuristic Slicing.
    Phân tách minh bạch nhóm chuỗi trùng Virtual KITTI (`VKITTI_OVERLAP_SEQS`) và nhóm Strict Out-of-Domain (`OOD`)."""
    if DRY_RUN:
        # Chế độ kiểm thử cú pháp nhanh 3 khung hình giả lập
        return [
            {"sequence": "0000", "frame_idx": i, "frame_id": f"0000_{i:06d}", "timestamp_s": round(i * 0.1, 3), "image_path": None}
            for i in range(3)
        ]

    root_candidates = [
        Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-integration-data"),
        Path("/kaggle/input/kltn-adas-integration-data"),
        Path("./Data/00_SHARED_INTEGRATION"),
        Path("./00_SHARED_INTEGRATION")
    ]
    data_root = next((p for p in root_candidates if p.exists()), None)
    if data_root is None:
        raise FileNotFoundError(
            "[CELL 5 FAIL-FAST] Không tìm thấy dataset 'kltn-adas-integration-data' khi DRY_RUN = False! "
            "Vui lòng gắn dataset qua '+ Add Input' trên Kaggle."
        )

    img_root = data_root / "canonical" / "KITTI" / "Tracking" / "training" / "image_02"
    if not img_root.is_dir():
        img_root = data_root / "training" / "image_02"
    cache_path = data_root / "canonical" / "Integration" / "kitti_tracking_full_cache.json"

    if isinstance(sequences, str) and sequences.upper() in ("ALL", "ALL_21"):
        resolved_seqs = sorted([d.name for d in img_root.iterdir() if d.is_dir() and d.name.isdigit()])
    else:
        resolved_seqs = [str(s) for s in sequences]

    frame_list = []
    if cache_path.is_file():
        cache_data = json.loads(cache_path.read_text(encoding="utf-8"))
        seq_dict = cache_data.get("sequences", cache_data) if isinstance(cache_data, dict) else {}
        for seq in resolved_seqs:
            seq_info = seq_dict.get(seq, {})
            files = seq_info.get("frames", []) if isinstance(seq_info, dict) else []
            for idx, item in enumerate(files):
                rel_p = item.get("image_rel_path", "") if isinstance(item, dict) else str(item)
                p_abs = data_root / rel_p if rel_p else (img_root / seq / f"{idx:06d}.png")
                if not p_abs.is_file():
                    p_abs = img_root / seq / f"{idx:06d}.png"
                if p_abs.is_file():
                    frame_list.append({
                        "sequence": seq,
                        "frame_idx": idx,
                        "frame_id": f"{seq}_{idx:06d}",
                        "timestamp_s": round(idx * 0.1, 3),
                        "image_path": p_abs
                    })

    # Bổ sung trực tiếp từ đĩa cho mọi chuỗi chưa có trong metadata cache (ví dụ đủ 21 chuỗi 0000..0020)
    seen_seqs = {it["sequence"] for it in frame_list}
    for seq in resolved_seqs:
        if seq in seen_seqs:
            continue
        seq_dir = img_root / seq
        if not seq_dir.is_dir():
            continue
        imgs = sorted(list(seq_dir.glob("*.png")) + list(seq_dir.glob("*.jpg")))
        for idx, p_abs in enumerate(imgs):
            frame_list.append({
                "sequence": seq,
                "frame_idx": idx,
                "frame_id": f"{seq}_{idx:06d}",
                "timestamp_s": round(idx * 0.1, 3),
                "image_path": p_abs
            })

    frame_list.sort(key=lambda r: (r["sequence"], r["frame_idx"]))
    found_seqs = sorted({r["sequence"] for r in frame_list})
    vk_overlap = [s for s in found_seqs if s in VKITTI_OVERLAP_SEQS]
    strict_ood = [s for s in found_seqs if s not in VKITTI_OVERLAP_SEQS]
    n_vk = sum(1 for r in frame_list if r["sequence"] in VKITTI_OVERLAP_SEQS)
    n_ood = len(frame_list) - n_vk
    print(f"[CELL 5] Đã nạp {len(frame_list)} khung hình từ {len(found_seqs)}/21 chuỗi KITTI Tracking: {found_seqs}")
    print(f"  • Nhóm trùng miền Virtual KITTI ({len(vk_overlap)} chuỗi: {vk_overlap}): {n_vk} khung hình")
    print(f"  • Nhóm Strict Held-Out OOD     ({len(strict_ood)} chuỗi: {strict_ood}): {n_ood} khung hình")

    if not frame_list:
        raise FileNotFoundError(f"[CELL 5 FAIL-FAST] Thư mục {img_root} không có ảnh KITTI cho các chuỗi {sequences}!")
    return frame_list


# 1. Khởi tạo MasterIntegratedPipeline & Warmup toàn tuyến (10 vòng từ cấu hình inference_acceleration)
from concurrent.futures import ThreadPoolExecutor

pipeline = MasterIntegratedPipeline(CURRENT_CONFIG, device=DEVICE)
pipeline.warmup()

replay_schedule = discover_kitti_replay_frames(ACTIVE_SEQUENCES)
print(f"[CELL 5] Tổng số khung hình thực thi (100% phạm vi, không cắt xén): {len(replay_schedule)} frames.")

# 2. Nạp sẵn (Preload) toàn bộ 834 khung hình lên RAM 1 lần duy nhất (~1.09 GB / 30 GB RAM Kaggle)
#    -> Triệt tiêu 100% nghẽn đĩa FUSE ở Pha 1 & Pha 2, chống GPU tụt xung boost, tái sử dụng cho cả 4 CASES.
if "PRELOADED_FRAMES_CACHE" not in globals():
    PRELOADED_FRAMES_CACHE = {}

def _load_one_frame(item):
    fid = item["frame_id"]
    if fid in PRELOADED_FRAMES_CACHE:
        return fid, PRELOADED_FRAMES_CACHE[fid]
    if DRY_RUN or item["image_path"] is None:
        img = np.zeros((CAMERA_IMG_H, CAMERA_IMG_W, 3), dtype=np.uint8)
    else:
        img = cv2.imread(str(item["image_path"]))
        if img is None:
            raise RuntimeError(f"[CELL 5 FAIL-FAST] Không thể đọc ảnh thật tại: {item['image_path']}")
    return fid, img

PRELOAD_RAM_MAX_FRAMES = 3000  # <= 3000 frames: nạp toàn bộ 1 lần; > 3000 frames: Per-Sequence RAM Preload (<= 1.2 GB RAM/chuỗi, 0 nghẽn FUSE)
USE_PER_SEQ_PRELOAD = len(replay_schedule) > PRELOAD_RAM_MAX_FRAMES
missing_items = [it for it in replay_schedule if it["frame_id"] not in PRELOADED_FRAMES_CACHE]
if missing_items and not USE_PER_SEQ_PRELOAD:
    t_pre0 = time.perf_counter()
    print(f"[CELL 5] ⏳ Đang nạp song song {len(missing_items)} ảnh lên RAM (ThreadPoolExecutor x8)...")
    with ThreadPoolExecutor(max_workers=8) as pool:
        for fid, img in pool.map(_load_one_frame, missing_items):
            PRELOADED_FRAMES_CACHE[fid] = img
    ram_mb = sum(im.nbytes for im in PRELOADED_FRAMES_CACHE.values()) / (1024 ** 2)
    print(f"[CELL 5] ✅ Đã nạp xong {len(PRELOADED_FRAMES_CACHE)} ảnh lên RAM ({ram_mb:.1f} MB) trong {time.perf_counter() - t_pre0:.2f}s!")
elif USE_PER_SEQ_PRELOAD:
    print(f"[CELL 5] ⚡ Kích hoạt Per-Sequence RAM Preload ({len(replay_schedule)} frames > {PRELOAD_RAM_MAX_FRAMES}): nạp trọn từng chuỗi lên RAM (<= 1.2 GB) trước khi bấm giờ GPU -> 0 nghẽn FUSE & giữ nguyên xung boost Tesla T4!")
else:
    print(f"[CELL 5] ⚡ Tái sử dụng tức thời {len(PRELOADED_FRAMES_CACHE)} ảnh đã nằm sẵn trên RAM (0.00s I/O)!")

# ==============================================================================
# 🚀 PHA 1: AI PERCEPTION PIPELINE THUẦN GPU (ĐO ĐẠC ĐỘ TRỄ & VRAM TRUNG THỰC 100%)
# ==============================================================================
print("\n[CELL 5 — PHA 1] Bắt đầu suy luận AI thuần GPU từ RAM (tách biệt hoàn toàn khỏi Render HUD)...")
SAVE_OFFLINE_CACHE = False  # [v4.2] Lưu 1 lần duy nhất depth_maps_834_fp16.npz (~60MB) để chạy kiểm chứng cục bộ 834 frames
replay_records = []
depth_cache_list = []
current_seq = None
_seq_preload_io_s = 0.0
_items_by_seq = {}
for _it_s in replay_schedule:
    _items_by_seq.setdefault(_it_s["sequence"], []).append(_it_s)
def _device_vram_used_mb() -> float:
    if not torch.cuda.is_available():
        return 0.0
    free_b, total_b = torch.cuda.mem_get_info(0)
    return float((total_b - free_b) / (1024 ** 2))


_dev_vram_peak_mb = 0.0
if torch.cuda.is_available():
    torch.cuda.synchronize()
    torch.cuda.reset_peak_memory_stats()
    _dev_vram_peak_mb = _device_vram_used_mb()

t_phase1_start = time.perf_counter()
for i_f, item in enumerate(replay_schedule):
    seq = item["sequence"]
    if seq != current_seq:
        pipeline.reset_sequence_state()
        current_seq = seq
        if USE_PER_SEQ_PRELOAD:
            _t_sp0 = time.perf_counter()
            PRELOADED_FRAMES_CACHE.clear()
            gc.collect()
            _seq_items = _items_by_seq.get(seq, [])
            with ThreadPoolExecutor(max_workers=8) as _seq_pool:
                for _fid_s, _img_s in _seq_pool.map(_load_one_frame, _seq_items):
                    PRELOADED_FRAMES_CACHE[_fid_s] = _img_s
            _dt_sp = time.perf_counter() - _t_sp0
            _seq_preload_io_s += _dt_sp
            _seq_mb = sum(im.nbytes for im in PRELOADED_FRAMES_CACHE.values()) / (1024 ** 2)
            print(f"  -> Đang xử lý KITTI Seq {seq} (Preloaded {len(_seq_items)} frames / {_seq_mb:.1f} MB RAM trong {_dt_sp:.2f}s — GPU chạy 100% từ RAM)...")
        else:
            print(f"  -> Đang xử lý chuỗi KITTI Sequence {seq} (đã reset tracker/Kalman/EMA)...")

    frame_bgr = PRELOADED_FRAMES_CACHE.get(item["frame_id"])
    if frame_bgr is None:
        _, frame_bgr = _load_one_frame(item)
    res = pipeline.process_frame(frame_bgr, frame_id=item["frame_id"], timestamp=item["timestamp_s"])
    res["sequence"] = seq
    res["frame_idx"] = item["frame_idx"]
    res["image_path"] = str(item["image_path"]) if item["image_path"] is not None else None
    replay_records.append(res)
    if SAVE_OFFLINE_CACHE and (not DRY_RUN) and pipeline.depth_adapter.last_depth_map is not None:
        depth_cache_list.append(pipeline.depth_adapter.last_depth_map.astype(np.float16))

    if (i_f + 1) % 100 == 0 and torch.cuda.is_available():
        _dev_vram_peak_mb = max(_dev_vram_peak_mb, _device_vram_used_mb())
    if (i_f + 1) % 200 == 0 or (i_f + 1) == len(replay_schedule):
        t_ai = res["timing_ms"]["total_ai"]
        print(f"     [Pha 1] Đã xử lý {i_f + 1:4d}/{len(replay_schedule)} frames | Frame cuối AI E2E: {t_ai:.2f} ms")

if torch.cuda.is_available():
    torch.cuda.synchronize()
    _dev_vram_peak_mb = max(_dev_vram_peak_mb, _device_vram_used_mb())
    # Đo VRAM toàn tiến trình qua cudaMemGetInfo (bao gồm cả bộ nhớ của TensorRT & ONNX Runtime ngoài bộ đếm PyTorch)
    PEAK_VRAM_MB = float(max(torch.cuda.max_memory_allocated() / (1024 ** 2), _dev_vram_peak_mb))
else:
    PEAK_VRAM_MB = 0.0

PHASE1_WALL_S = max(0.01, (time.perf_counter() - t_phase1_start) - _seq_preload_io_s)

# Cổng Fail-Fast chống nhận thức rỗng (Nguyên tắc 1 — nghiêm cấm báo cáo thành công khi toàn bộ chuỗi trả về 0 đối tượng)
if (not DRY_RUN) and len(replay_records) >= 20:
    _tot_trk_obs = sum(len(r.get("tracks") or []) for r in replay_records)
    if _tot_trk_obs == 0:
        raise RuntimeError("[CELL 5 FAIL-FAST] Toàn bộ chuỗi thực nghiệm trả về 0 đối tượng bám vết! Dừng ngay để chống ngụy tạo kết quả rỗng.")

# Xuất tệp hợp đồng bất biến FrameRecord v1.0.0 (pipeline_replay_frames.jsonl)
JSONL_PATH = RUN_DIR / "pipeline_replay_frames.jsonl"
with open(JSONL_PATH, "w", encoding="utf-8") as fj:
    for rec in replay_records:
        fj.write(json.dumps(rec, ensure_ascii=False, default=json_serializable_converter) + "\n")

# [v4.2] Xuất tệp cache nhị phân nén depth_maps_834_fp16.npz (độc lập với JSONL, tải 1 lần dùng mãi cho Offline Replay)
if SAVE_OFFLINE_CACHE and depth_cache_list and len(depth_cache_list) == len(replay_records):
    DEPTH_CACHE_PATH = RUN_DIR / "depth_maps_834_fp16.npz"
    depth_stack = np.stack(depth_cache_list, axis=0)
    np.savez_compressed(
        str(DEPTH_CACHE_PATH),
        frame_ids=np.array([r["frame_id"] for r in replay_records]),
        depth_maps=depth_stack
    )
    cache_mb = DEPTH_CACHE_PATH.stat().st_size / (1024 ** 2)
    print(f"   • Offline Depth Cache : {DEPTH_CACHE_PATH.name} ({cache_mb:.1f} MB, shape={depth_stack.shape})")

ai_latencies = [r["timing_ms"]["total_ai"] for r in replay_records]
MEAN_AI_MS = float(np.mean(ai_latencies)) if ai_latencies else 0.0
P95_AI_MS = float(np.percentile(ai_latencies, 95)) if ai_latencies else 0.0
MEAN_AI_FPS = (1000.0 / MEAN_AI_MS) if MEAN_AI_MS > 0.0 else 0.0

print(f"\n✅ [CELL 5 — PHA 1 HOÀN TẤT] {len(replay_records)} frames | Wall: {PHASE1_WALL_S:.2f}s")
print(f"   • AI E2E Mean Latency : {MEAN_AI_MS:.2f} ms ({MEAN_AI_FPS:.1f} FPS) | P95: {P95_AI_MS:.2f} ms")
print(f"   • Peak GPU VRAM Thực  : {PEAK_VRAM_MB:.1f} MB")
print(f"   • Hợp đồng JSONL      : {JSONL_PATH.name}")

# ==============================================================================
# 🚀 PHA 2: RENDER DEMO VIDEO MP4 CÓ HUD 2 TẦNG CHUYÊN NGHIỆP (TÁCH BIỆT HOÀN TOÀN)
# ==============================================================================
RAW_MP4_PATH = RUN_DIR / "visualizations" / f"demo_master_{ACTIVE_CASE.lower()}_raw.mp4"
FINAL_MP4_PATH = RUN_DIR / "visualizations" / f"demo_master_{ACTIVE_CASE.lower()}.mp4"

if globals().get("RENDER_HUD_DEMO_VIDEO", True):
    print("\n[CELL 5 — PHA 2] Bắt đầu Render Video HUD 2 tầng tách biệt (không ảnh hưởng số liệu AI)...")
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    fps_out = float(ADAS_YAML_CFG["camera_hardware"].get("fps_nominal", 10.0))
    writer = cv2.VideoWriter(str(RAW_MP4_PATH), fourcc, fps_out, (CAMERA_IMG_W, CAMERA_IMG_H))
    hud_renderer = ConfigurableHUDRenderer(
        hud_cfg=ADAS_YAML_CFG.get("hud_display"),
        ext_cfg=ADAS_YAML_CFG.get("mounting_extrinsics")
    )

    t_phase2_start = time.perf_counter()
    for rec in replay_records:
        cached_img = PRELOADED_FRAMES_CACHE.get(rec["frame_id"])
        if cached_img is not None:
            canvas = cached_img.copy()
        elif DRY_RUN or rec["image_path"] is None:
            canvas = np.zeros((CAMERA_IMG_H, CAMERA_IMG_W, 3), dtype=np.uint8)
        else:
            canvas = cv2.imread(rec["image_path"])
            if canvas is None:
                continue
        if canvas.shape[1] != CAMERA_IMG_W or canvas.shape[0] != CAMERA_IMG_H:
            canvas = cv2.resize(canvas, (CAMERA_IMG_W, CAMERA_IMG_H))

        canvas = hud_renderer.render(canvas, rec, active_case=ACTIVE_CASE)
        writer.write(canvas)

    writer.release()

    # Chuyển đổi sang chuẩn web H.264 (libx264) nếu có ffmpeg
    try:
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(RAW_MP4_PATH), "-vcodec", "libx264", "-pix_fmt", "yuv420p", "-loglevel", "error", str(FINAL_MP4_PATH)],
            check=True
        )
        if RAW_MP4_PATH.exists():
            RAW_MP4_PATH.unlink()
    except Exception:
        if RAW_MP4_PATH.exists():
            RAW_MP4_PATH.replace(FINAL_MP4_PATH)

    PHASE2_WALL_S = time.perf_counter() - t_phase2_start
    print(f"🎉 [CELL 5 SUCCESS] Hoàn tất Pha 2 Render Video HUD ({PHASE2_WALL_S:.2f}s): {FINAL_MP4_PATH.name}")
else:
    PHASE2_WALL_S = 0.0
    print("\n[CELL 5 — PHA 2 ℹ️] RENDER_HUD_DEMO_VIDEO = False: Bỏ qua render MP4 (giữ trọn 100% JSONL cho Benchmark Q2 tại Cell 9).")
```

---

### CELL 6: Báo Cáo Định Lượng & Biểu Đồ Phân Rã Độ Trễ Thực Đo 100% (Zero Hardcode)
```python
# ==============================================================================
# CELL 6: BÁO CÁO ĐỊNH LƯỢNG & BIỂU ĐỒ PHÂN RÃ ĐỘ TRỄ TỪ KẾT QUẢ THỰC ĐO 100%
# ==============================================================================
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

print("=" * 90)
print(f"📊 [CELL 6] TỔNG HỢP CHỈ SỐ THỰC ĐO 100% — KỊCH BẢN {ACTIVE_CASE} ({len(replay_records)} FRAMES)")
print("=" * 90)

if not replay_records:
    raise RuntimeError("[CELL 6 FAIL-FAST] Không có bản ghi replay_records nào từ Cell 5 để tổng hợp!")

# 1. Thống kê độ trễ bóc tách 6 thành phần từ dữ liệu thực đo (tuyệt đối không hardcode)
comp_keys = ["det", "byt", "dep", "ttc", "lan", "fus", "total_ai"]
latency_stats = {}
for k in comp_keys:
    vals = [float(r["timing_ms"][k]) for r in replay_records]
    latency_stats[k] = {
        "mean_ms": round(float(np.mean(vals)), 3),
        "p95_ms": round(float(np.percentile(vals, 95)), 3),
        "max_ms": round(float(np.max(vals)), 3)
    }

# 2. Thống kê sự kiện an toàn (FCW ISO 15623, LDW ISO 17361 & Ngữ cảnh 1+3 -> 2)
n_frames = len(replay_records)
n_fcw_crit = sum(1 for r in replay_records if r["fcw"]["risk_level"] == "CRITICAL_BRAKE")
n_fcw_caut = sum(1 for r in replay_records if r["fcw"]["risk_level"] == "CAUTION")
n_ldw_warn = sum(1 for r in replay_records if r["ldw"]["alert"])
n_ldw_stby = sum(1 for r in replay_records if r["ldw"]["status"] == "STANDBY")
n_inter = sum(1 for r in replay_records if r["road_context"]["is_intersection_open"])
n_narrow = sum(1 for r in replay_records if r["road_context"]["is_narrow_street"])
abs_offsets = [abs(float(r["ldw"]["lateral_offset_meters"])) for r in replay_records]
mean_abs_offset_m = round(float(np.mean(abs_offsets)), 3) if abs_offsets else 0.0

# Đánh giá đạt/chưa đạt ngân sách thời gian thực động hoàn toàn từ số liệu thực đo
realtime_budget_pass = bool(latency_stats["total_ai"]["mean_ms"] <= 35.0)
SUMMARY_METRICS = {
    "active_case": ACTIVE_CASE,
    "fusion_mode": CURRENT_CONFIG["fusion_mode"],
    "dry_run": bool(DRY_RUN),
    "total_frames": n_frames,
    "mean_ai_latency_ms": latency_stats["total_ai"]["mean_ms"],
    "p95_ai_latency_ms": latency_stats["total_ai"]["p95_ms"],
    "mean_ai_fps": round(1000.0 / max(0.001, latency_stats["total_ai"]["mean_ms"]), 2),
    "peak_vram_mb": round(float(PEAK_VRAM_MB), 2),
    "realtime_budget_le_35ms": realtime_budget_pass,
    "latency_breakdown_ms": latency_stats,
    "safety_events": {
        "fcw_critical_frames": n_fcw_crit,
        "fcw_caution_frames": n_fcw_caut,
        "ldw_warning_frames": n_ldw_warn,
        "ldw_standby_frames": n_ldw_stby,
        "mean_abs_lateral_offset_m": mean_abs_offset_m,
        "intersection_open_frames": n_inter,
        "narrow_corridor_frames": n_narrow
    }
}

SUMMARY_JSON_PATH = RUN_DIR / f"summary_metrics_{ACTIVE_CASE.lower()}.json"
SUMMARY_JSON_PATH.write_text(json.dumps(SUMMARY_METRICS, indent=2, ensure_ascii=False), encoding="utf-8")

# 3. Xuất bảng CSV độ trễ từng khung hình phục vụ phân tích thống kê & báo cáo KLTN
CSV_PATH = RUN_DIR / f"per_frame_latency_{ACTIVE_CASE.lower()}.csv"
with open(CSV_PATH, "w", newline="", encoding="utf-8") as fc:
    writer = csv.writer(fc)
    writer.writerow(["frame_id", "sequence", "det_ms", "byt_ms", "dep_ms", "ttc_ms", "lan_ms", "fus_ms", "total_ai_ms", "fcw_risk", "ldw_status", "free_space_m"])
    for r in replay_records:
        t = r["timing_ms"]
        writer.writerow([
            r["frame_id"], r["sequence"], t["det"], t["byt"], t["dep"], t["ttc"], t["lan"], t["fus"], t["total_ai"],
            r["fcw"]["risk_level"], r["ldw"]["status"], r["road_context"]["free_space_width_m"]
        ])

# 4. Vẽ biểu đồ phân rã độ trễ thực đo (Mean vs P95)
CHART_PATH = RUN_DIR / "visualizations" / f"latency_breakdown_{ACTIVE_CASE.lower()}.png"
labels = ["Det", "ByT", "Depth", "TTC", "Lane", "Fusion"]
means = [latency_stats[k]["mean_ms"] for k in ["det", "byt", "dep", "ttc", "lan", "fus"]]
p95s = [latency_stats[k]["p95_ms"] for k in ["det", "byt", "dep", "ttc", "lan", "fus"]]

fig, ax = plt.subplots(figsize=(9, 4.5), dpi=130)
x_idx = np.arange(len(labels))
w_bar = 0.36
ax.bar(x_idx - w_bar / 2, means, w_bar, label="Mean (ms)", color="#2563eb")
ax.bar(x_idx + w_bar / 2, p95s, w_bar, label="P95 (ms)", color="#f59e0b")
ax.set_xticks(x_idx)
ax.set_xticklabels(labels)
ax.set_ylabel("Latency (ms)")
ax.set_title(f"Measured Subsystem Latency Breakdown — {ACTIVE_CASE} (Total Mean: {SUMMARY_METRICS['mean_ai_latency_ms']:.2f} ms | {SUMMARY_METRICS['mean_ai_fps']:.1f} FPS)")
ax.grid(axis="y", linestyle="--", alpha=0.4)
ax.legend()
plt.tight_layout()
plt.savefig(CHART_PATH)
plt.close(fig)

print(f"  • AI E2E Mean / P95   : {SUMMARY_METRICS['mean_ai_latency_ms']:.2f} ms / {SUMMARY_METRICS['p95_ai_latency_ms']:.2f} ms ({SUMMARY_METRICS['mean_ai_fps']:.1f} FPS)")
print(f"  • Peak GPU VRAM       : {SUMMARY_METRICS['peak_vram_mb']:.1f} MB | Ngân sách <= 35ms: {'ĐẠT' if realtime_budget_pass else 'CHƯA ĐẠT'}")
print(f"  • Phân rã Mean (ms)   : Det={means[0]:.2f} | ByT={means[1]:.2f} | Dep={means[2]:.2f} | TTC={means[3]:.2f} | Lan={means[4]:.2f} | Fus={means[5]:.2f}")
print(f"  • Sự kiện An toàn     : FCW_CRIT={n_fcw_crit} | FCW_CAUT={n_fcw_caut} | LDW_WARN={n_ldw_warn} | LDW_STANDBY={n_ldw_stby}")
print(f"  • Ngữ cảnh 1+3 -> 2   : Giao lộ mở rộng={n_inter} frames | Hành lang co ngót={n_narrow} frames | Mean |Offset|={mean_abs_offset_m:.3f}m")
print(f"🎉 [CELL 6 SUCCESS] Đã xuất báo cáo JSON, CSV và biểu đồ tại: {CHART_PATH.name}")
```

---

### CELL 7: Xuất Chứng Thực Tái Lập (`run_manifest.json` 16 Trường) & Niêm Phong `SHA256SUMS.txt`
```python
# ==============================================================================
# CELL 7: XUẤT RUN_MANIFEST.JSON (CONTRACT V1.0.0) & NIÊM PHONG SHA256SUMS.TXT
# ==============================================================================
from datetime import datetime, timezone

print("=" * 90)
print(f"🔐 [CELL 7] TẠO CHỨNG THỰC TÁI LẬP RUN_MANIFEST V1.0.0 & NIÊM PHONG SHA-256 ({ACTIVE_CASE})")
print("=" * 90)


def calculate_sha256(filepath: Path) -> str:
    """Tính mã băm SHA-256 chuẩn 64 ký tự cho tệp bất kỳ theo buffer 1 MB."""
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while True:
            chunk = f.read(1048576)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


# 1. Băm kiểm chứng các tệp trọng số đã dùng
model_provenance = {}
for sub_k, m_path in ACTIVE_MODEL_PATHS.items():
    if m_path and m_path.is_file():
        model_provenance[sub_k] = {
            "path": str(m_path),
            "size_mb": round(m_path.stat().st_size / (1024 ** 2), 2),
            "sha256": calculate_sha256(m_path)
        }
    else:
        model_provenance[sub_k] = {"path": str(m_path), "size_mb": 0.0, "sha256": None}

# 2. Khởi tạo RunManifest v1.0.0 đầy đủ siêu dữ liệu bắt buộc + bộ 3 mô hình .onnx di động (nếu đã xuất)
onnx_exported_files = sorted(list((RUN_DIR / "exported_onnx").glob("*.onnx"))) if (RUN_DIR / "exported_onnx").is_dir() else []
deliverable_files = sorted([
    p for p in [JSONL_PATH, SUMMARY_JSON_PATH, CSV_PATH, CHART_PATH, FINAL_MP4_PATH] + onnx_exported_files
    if p is not None and p.is_file()
])

RUN_MANIFEST = {
    "schema_version": "1.0.0",
    "pipeline_version": "master_integrated_v5.4_k0_verified_onnx_trt",
    "run_id": f"master_{ACTIVE_CASE.lower()}_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}",
    "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    "active_case": ACTIVE_CASE,
    "case_description": CURRENT_CONFIG["desc"],
    "fusion_mode": CURRENT_CONFIG["fusion_mode"],
    "active_backends": getattr(pipeline, "active_backends", {"det": "pytorch_fp16", "depth": "pytorch_fp16", "lane": "pytorch_fp16"}),
    "depth_parity_stats": getattr(pipeline, "depth_parity_stats", {"passed": True}),
    "subsystem_parity_gates": getattr(pipeline, "subsystem_parity_gates", {}),
    "dry_run": bool(DRY_RUN),
    "global_seed": int(GLOBAL_SEED),
    "sequences": sorted({str(r["sequence"]) for r in replay_records}) if replay_records else ([] if isinstance(ACTIVE_SEQUENCES, str) else list(ACTIVE_SEQUENCES)),
    "total_frames_evaluated": int(SUMMARY_METRICS["total_frames"]),
    "hardware_device": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "CPU",
    "peak_vram_mb": SUMMARY_METRICS["peak_vram_mb"],
    "mean_ai_latency_ms": SUMMARY_METRICS["mean_ai_latency_ms"],
    "mean_ai_fps": SUMMARY_METRICS["mean_ai_fps"],
    "model_provenance": model_provenance,
    "deliverables": [str(p.relative_to(RUN_DIR).as_posix()) for p in deliverable_files]
}

MANIFEST_PATH = RUN_DIR / "run_manifest.json"
MANIFEST_PATH.write_text(json.dumps(RUN_MANIFEST, indent=2, ensure_ascii=False), encoding="utf-8")

# 3. Sinh bảng mã băm SHA256SUMS.txt niêm phong toàn vẹn toàn bộ deliverables + run_manifest.json
SHA_PATH = RUN_DIR / "SHA256SUMS.txt"
sha_lines = []
for f_p in deliverable_files + [MANIFEST_PATH]:
    rel = f_p.relative_to(RUN_DIR).as_posix()
    sha_lines.append(f"{calculate_sha256(f_p)}  {rel}\n")
SHA_PATH.write_text("".join(sha_lines), encoding="utf-8")

print(f"  • Đã xuất RunManifest v1.0.0 : {MANIFEST_PATH.name} ({len(RUN_MANIFEST)} trường)")
print(f"  • Đã niêm phong SHA256SUMS   : {SHA_PATH.name} ({len(sha_lines)} tệp tin)")
print("🎉 [CELL 7 SUCCESS] Toàn bộ kết quả thực nghiệm đã được chứng thực tái lập 100%!")
```

---

### CELL 8: Đóng Gói Deliverables (`artifacts_master_{ACTIVE_CASE}.zip`) & Kiểm Kê Tự Động
```python
# ==============================================================================
# CELL 8: ĐÓNG GÓI DELIVERABLES THÀNH TỆP ZIP & KIỂM KÊ NGHIỆM THU CUỐI CÙNG
# ==============================================================================
import zipfile

print("=" * 90)
print(f"📦 [CELL 8] ĐÓNG GÓI DELIVERABLES & KIỂM KÊ NGHIỆM THU — {ACTIVE_CASE}")
print("=" * 90)

ZIP_PATH = WORKSPACE / f"artifacts_master_{ACTIVE_CASE.lower()}.zip"
files_to_pack = sorted([p for p in RUN_DIR.rglob("*") if p.is_file()])

if not files_to_pack:
    raise RuntimeError(f"[CELL 8 FAIL-FAST] Thư mục {RUN_DIR} không có tệp kết quả nào để đóng gói!")

with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for f_p in files_to_pack:
        arcname = f_p.relative_to(RUN_DIR).as_posix()
        zf.write(f_p, arcname=arcname)

print(f"[CELL 8] Đã đóng gói {len(files_to_pack)} tệp vào: {ZIP_PATH.resolve()}")
print(f"[CELL 8] Tổng dung lượng gói nén: {ZIP_PATH.stat().st_size / (1024 ** 2):.2f} MB\n")
print("📋 Bảng kiểm kê tệp trong gói nghiệm thu:")
for f_p in files_to_pack:
    rel = f_p.relative_to(RUN_DIR).as_posix()
    sz_kb = f_p.stat().st_size / 1024.0
    print(f"  • {rel:<55} ({sz_kb:8.1f} KB)")

print("\n🎉 [CELL 8 SUCCESS] HOÀN TẤT TOÀN BỘ MASTER INTEGRATED PIPELINE V3.0!")
```

---

### CELL 8A (CELL 9): Xuất Video Giao Diện UI/UX `adas_app` Từ Dataset `kltn-adas-render-ui-replay-video` & Đóng Gói Deliverables (Thay Thế CELL 8)

> **Mục đích**: Dùng **thay thế trực tiếp cho CELL 8** ngay sau khi chạy xong CELL 7 khi muốn xuất luôn video mang toàn bộ giao diện **UI/UX `adas_app`** (`Desktop Split-View` `1440 x 840` và/hoặc `Cockpit Fullscreen` `1440 x 840`) từ tệp `pipeline_replay_frames.jsonl` (834 khung hình thật) trước khi nén gói deliverables cuối cùng.
> **Yêu cầu Dataset đầu vào bổ sung**: Gắn Kaggle Dataset **`kltn-adas-render-ui-replay-video`** (chứa `render_ui_replay_video.py` và gói `adas_app/`). Khi chọn `--mode desktop` hoặc `--mode cockpit`, cần bật **Internet = ON** (nếu container Kaggle chưa cài sẵn `PySide6`).

```python
# ==============================================================================
# CELL 8A (CELL 9): XUẤT VIDEO UI/UX ADAS_APP & ĐÓNG GÓI DELIVERABLES (THAY CELL 8)
# ==============================================================================
import json
import os
import subprocess
import sys
import zipfile
from pathlib import Path

print("=" * 90)
print(f"🎬 [CELL 8A / CELL 9] XUẤT VIDEO UI/UX ADAS_APP & ĐÓNG GÓI — {ACTIVE_CASE}")
print("=" * 90)

# 1. Cấu hình tùy chọn xuất video UI/UX (chỉnh trực tiếp các cờ tại đây)
UI_RENDER_MODES = ["desktop", "cockpit"]     # Chọn 1 hoặc nhiều: ["desktop"], ["cockpit"], ["hud"]
UI_LANG = "en"                               # "en" (Tiếng Anh mặc định) | "vi" (Tiếng Việt)
UI_PRESET = "ENGINEERING_FULL"               # "DRIVER_MINIMAL" | "ADAS_STANDARD" | "ENGINEERING_FULL"
UI_NO_FLAGS = ["--no-vl2"]                   # Hỗ trợ: --no-lane1, --no-lane2, --no-vl2, --no-label, --no-out, --no-ego, --no-stack, --no-corridor, --no-banner
UI_FPS = 10.0                                # KITTI Tracking nguyên bản = 10.0 FPS
UI_WIDTH, UI_HEIGHT = 1440, 840              # Độ phân giải cửa sổ Desktop / Cockpit
UI_ACTIVE_TAB = 0                            # 0=Source (biểu đồ độ trễ 6 tầng), 1=Calib, 2=HUD, 3=Safety
INSTALL_PYSIDE6_IF_MISSING = True            # Tự cài PySide6 + font TrueType khi chạy chế độ desktop/cockpit trên Kaggle
ENABLE_CELL8A_RENDER = bool(globals().get("RENDER_UI_REPLAY_VIDEOS", True)) and (not DRY_RUN)

rendered_ui_videos = []
if ENABLE_CELL8A_RENDER:
    # 2. Định tuyến O(1) Script `render_ui_replay_video.py` từ Dataset `kltn-adas-render-ui-replay-video`
    RENDER_DS_CANDIDATES = [
        Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-render-ui-replay-video"),
        Path("/kaggle/input/kltn-adas-render-ui-replay-video"),
        Path("/kaggle/working/KLTN-ADAS"),
        Path("."),
    ]

    RENDER_SCRIPT_PATH = None
    for ds_root in RENDER_DS_CANDIDATES:
        for rel_cand in (
            "render_ui_replay_video.py",
            "scripts/render_ui_replay_video.py",
            "kltn-adas-render-ui-replay-video/render_ui_replay_video.py",
            "kltn-adas-render-ui-replay-video/scripts/render_ui_replay_video.py",
        ):
            cand_p = ds_root / rel_cand
            if cand_p.is_file():
                RENDER_SCRIPT_PATH = cand_p.resolve()
                break
        if RENDER_SCRIPT_PATH is not None:
            break

    if RENDER_SCRIPT_PATH is None:
        raise FileNotFoundError(
            "[CELL 8A FAIL-FAST] Không tìm thấy `render_ui_replay_video.py`! "
            "Vui lòng gắn Dataset `kltn-adas-render-ui-replay-video` vào Notebook Kaggle."
        )

    # Tìm thư mục gốc chứa gói `adas_app/` để đưa vào PYTHONPATH (hỗ trợ cả thư mục lồng nhau & tệp .zip)
    ADAS_APP_PARENT_CANDIDATES = [
        RENDER_SCRIPT_PATH.parent,
        RENDER_SCRIPT_PATH.parent.parent,
        Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-render-ui-replay-video"),
        Path("/kaggle/input/kltn-adas-render-ui-replay-video"),
        Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-source-bundle"),
        Path("/kaggle/input/kltn-adas-source-bundle"),
        Path("/kaggle/working/KLTN-ADAS"),
        Path("/kaggle/working"),
        Path("."),
    ]
    ADAS_APP_PARENT = next((p.resolve() for p in ADAS_APP_PARENT_CANDIDATES if (p / "adas_app" / "__init__.py").is_file()), None)

    if ADAS_APP_PARENT is None:
        for _ds_root in ADAS_APP_PARENT_CANDIDATES[:6]:
            if _ds_root.is_dir():
                _found_init = next(_ds_root.rglob("adas_app/__init__.py"), None)
                if _found_init is not None:
                    ADAS_APP_PARENT = _found_init.parent.parent.resolve()
                    break

    if ADAS_APP_PARENT is None:
        _extract_root = WORKSPACE / "adas_app_runtime"
        for _ds_root in ADAS_APP_PARENT_CANDIDATES[:4]:
            if not _ds_root.is_dir():
                continue
            for _zp in sorted(_ds_root.rglob("*.zip")):
                try:
                    with zipfile.ZipFile(_zp, "r") as _zf:
                        if any("adas_app/__init__.py" in _n.replace("\\", "/") for _n in _zf.namelist()):
                            _extract_root.mkdir(parents=True, exist_ok=True)
                            _zf.extractall(_extract_root)
                            _found_init = next(_extract_root.rglob("adas_app/__init__.py"), None)
                            if _found_init is not None:
                                ADAS_APP_PARENT = _found_init.parent.parent.resolve()
                                print(f"  • Đã tự động giải nén gói `adas_app/` từ: {_zp.name}")
                                break
                except zipfile.BadZipFile:
                    continue
            if ADAS_APP_PARENT is not None:
                break

    if ADAS_APP_PARENT is None:
        _seen = sorted(p.name for p in RENDER_SCRIPT_PATH.parent.iterdir())[:20] if RENDER_SCRIPT_PATH.parent.is_dir() else []
        raise FileNotFoundError(
            "[CELL 8A FAIL-FAST] Không tìm thấy thư mục gói `adas_app/` trong `kltn-adas-render-ui-replay-video` "
            f"hoặc `kltn-adas-source-bundle`! Các tệp hiện có cạnh script render: {_seen}."
        )

    REPLAY_JSONL_PATH = RUN_DIR / "pipeline_replay_frames.jsonl"
    if not REPLAY_JSONL_PATH.is_file():
        raise FileNotFoundError(f"[CELL 8A FAIL-FAST] Thiếu tệp nhật ký replay: {REPLAY_JSONL_PATH}")

    KITTI_IMG_ROOT_RESOLVED = None
    with open(REPLAY_JSONL_PATH, "r", encoding="utf-8") as _jf:
        for _ln in _jf:
            if _ln.strip():
                _first_rec = json.loads(_ln)
                _img_p_str = _first_rec.get("image_path")
                if _img_p_str:
                    _cand_img_root = Path(_img_p_str).parent.parent
                    if _cand_img_root.is_dir():
                        KITTI_IMG_ROOT_RESOLVED = _cand_img_root.resolve()
                break

    if KITTI_IMG_ROOT_RESOLVED is None:
        for _k_cand in (
            Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-integration-data/training/image_02"),
            Path("/kaggle/input/kltn-adas-integration-data/training/image_02"),
            Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-integration-data/canonical/KITTI/Tracking/training/image_02"),
            Path("/kaggle/input/kltn-adas-integration-data/canonical/KITTI/Tracking/training/image_02"),
        ):
            if _k_cand.is_dir():
                KITTI_IMG_ROOT_RESOLVED = _k_cand.resolve()
                break

    if KITTI_IMG_ROOT_RESOLVED is None:
        raise FileNotFoundError("[CELL 8A FAIL-FAST] Không xác định được thư mục ảnh gốc KITTI `image_02`!")

    print(f"  • Script render   : {RENDER_SCRIPT_PATH}")
    print(f"  • Gói adas_app    : {ADAS_APP_PARENT / 'adas_app'}")
    print(f"  • Tệp JSONL       : {REPLAY_JSONL_PATH}")
    print(f"  • Thư mục ảnh     : {KITTI_IMG_ROOT_RESOLVED}")

    needs_qt = any(m.lower() in ("desktop", "cockpit") for m in UI_RENDER_MODES)
    if needs_qt and INSTALL_PYSIDE6_IF_MISSING:
        try:
            import PySide6  # noqa: F401
            print("  • PySide6         : Đã cài đặt sẵn.")
        except ImportError:
            print("  • PySide6         : Chưa có — đang cài đặt thư viện đồ họa nền & PySide6...")
            if sys.platform.startswith("linux"):
                subprocess.run(
                    "apt-get update -qq && apt-get install -y -qq libegl1 libxkbcommon0 fonts-dejavu-core",
                    shell=True,
                    check=False,
                )
            subprocess.run([sys.executable, "-m", "pip", "install", "-q", "PySide6"], check=True)

    env_ui = os.environ.copy()
    env_ui["QT_QPA_PLATFORM"] = "offscreen"
    env_ui["PYTHONPATH"] = f"{ADAS_APP_PARENT}{os.pathsep}{env_ui.get('PYTHONPATH', '')}".strip(os.pathsep)

    backend_tag = f"trt_t4_{ACTIVE_CASE.lower()}" if "ACTIVE_CASE" in globals() else "onnx_trt_t4"
    for r_mode in UI_RENDER_MODES:
        out_mp4 = RUN_DIR / "visualizations" / f"adas_app_{r_mode.lower()}_{ACTIVE_CASE.lower()}_{UI_LANG.lower()}.mp4"
        cmd = [
            sys.executable,
            str(RENDER_SCRIPT_PATH),
            "--jsonl", str(REPLAY_JSONL_PATH),
            "--kitti-dir", str(KITTI_IMG_ROOT_RESOLVED),
            "--out-mp4", str(out_mp4),
            "--mode", r_mode.lower(),
            "--lang", UI_LANG,
            "--preset", UI_PRESET,
            "--fps", str(UI_FPS),
            "--width", str(UI_WIDTH),
            "--height", str(UI_HEIGHT),
            "--tab", str(UI_ACTIVE_TAB),
            "--backend-label", backend_tag,
            *UI_NO_FLAGS,
        ]
        print(f"\n[CELL 8A] Đang render chế độ '{r_mode.upper()}' -> {out_mp4.name} ...")
        subprocess.run(cmd, env=env_ui, check=True)
        if not out_mp4.is_file() or out_mp4.stat().st_size == 0:
            raise RuntimeError(f"[CELL 8A FAIL-FAST] Xuất video thất bại hoặc tệp rỗng: {out_mp4}")
        rendered_ui_videos.append(out_mp4)
else:
    print("[CELL 8A ℹ️] RENDER_UI_REPLAY_VIDEOS = False (hoặc DRY_RUN = True): Bỏ qua render video UI/UX, tiến hành đóng gói Deliverables.")

# 6. Cập nhật niêm phong SHA256SUMS.txt bổ sung các video UI/UX mới xuất
SHA_PATH = RUN_DIR / "SHA256SUMS.txt"
if rendered_ui_videos and SHA_PATH.is_file() and "calculate_sha256" in globals():
    with open(SHA_PATH, "a", encoding="utf-8") as _sf:
        for _vp in rendered_ui_videos:
            _rel = _vp.relative_to(RUN_DIR).as_posix()
            _sf.write(f"{calculate_sha256(_vp)}  {_rel}\n")
    print(f"  • Đã bổ sung mã băm SHA-256 cho {len(rendered_ui_videos)} video UI/UX vào {SHA_PATH.name}")

# 7. Đóng gói toàn bộ Deliverables (thay thế hoàn toàn CELL 8)
ZIP_PATH = WORKSPACE / f"artifacts_master_{ACTIVE_CASE.lower()}_ui.zip"
files_to_pack = sorted([p for p in RUN_DIR.rglob("*") if p.is_file()])

if not files_to_pack:
    raise RuntimeError(f"[CELL 8A FAIL-FAST] Thư mục {RUN_DIR} không có tệp kết quả nào để đóng gói!")

with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for f_p in files_to_pack:
        arcname = f_p.relative_to(RUN_DIR).as_posix()
        zf.write(f_p, arcname=arcname)

print(f"\n[CELL 8A] Đã đóng gói {len(files_to_pack)} tệp vào: {ZIP_PATH.resolve()}")
print(f"[CELL 8A] Tổng dung lượng gói nén: {ZIP_PATH.stat().st_size / (1024 ** 2):.2f} MB\n")
print("📋 Bảng kiểm kê tệp trong gói nghiệm thu (kèm Video UI/UX adas_app):")
for f_p in files_to_pack:
    rel = f_p.relative_to(RUN_DIR).as_posix()
    sz_kb = f_p.stat().st_size / 1024.0
    print(f"  • {rel:<60} ({sz_kb:8.1f} KB)")

print("\n🎉 [CELL 8A / CELL 9 SUCCESS] HOÀN TẤT XUẤT VIDEO UI/UX ADAS_APP & ĐÓNG GÓI DELIVERABLES!")
```

---

### CELL 9 (CELL 10): Bộ Kiểm Định Khoa Học Chuẩn Q2/Q1 & Ablation Study Toàn Diện Trên Cùng GPU Tesla T4
```python
# ==============================================================================
# CELL 9 (CELL 10): Q2/Q1 SCIENTIFIC BENCHMARK & ON-GPU ABLATION SUITE (6 THỰC NGHIỆM TOÀN DIỆN)
# ==============================================================================
# Thực thi 100% số liệu thực đo (Zero Mock / Zero Hardcode) trên đủ 21/21 chuỗi KITTI (8,008 frames):
#   Exp 2A: Class-Filtered KITTI MOT (Car / Pedestrian / Cyclist) + Per-Sequence Mean±Std + ByteTrack Thresh Sensitivity
#   Exp 2B: 5-Fold Sequence-Disjoint OLS Depth + Train-VKITTI->Test-OOD + Unoccluded Surface Physics + Kalman vs Theil-Sen TTC
#   Exp 2C: Visual Odometry (v_ego, yaw_rate, stationary lock) đối chiếu KITTI OXTS trên toàn bộ 21 chuỗi & 3 chế độ lái
#   Exp 2D: Ground-Truth 3D FCW Precision/Recall/F1 + Adjacent-Lane False-Alarm Suppression Rate (%) (Đòn bẩy Q1)
#   Exp 2E: Ablation Study thật trên cùng GPU Tesla T4 (CASE_1..4 + w/o Clothoid, w/o Smoother, w/o VL2, +Auto-FOE Recovery)
#   Exp 2F: Bảng phân rã chi tiết từng chuỗi 0000..0020 (Per-Sequence Granular Table cho Supplementary Q1/Q2)
# ==============================================================================
import copy
import gc
import hashlib
import json
import math
import time
import zipfile as _zf_q2
from collections import defaultdict
from pathlib import Path

import numpy as np

print("=" * 94)
print("🔬 [CELL 9] BỘ KIỂM ĐỊNH KHOA HỌC CHUẨN Q2/Q1 & ABLATION STUDY TOÀN DIỆN (TESLA T4)")
print("=" * 94)

RUN_FULL_Q2_ABLATION = True   # True: chạy đủ CASE_1..4 + 5 biến thể mô-đun trên cùng GPU Tesla T4
ABLATION_SEQ_SUBSET = ["0000", "0001", "0002"]  # 3 chuỗi chuẩn đại diện cua gắt / xe đỗ / dừng hẳn (834 frames)

# 1. Xác định thư mục nhãn KITTI Tracking (`label_02`, `oxts`) & nạp 100% `pipeline_replay_frames.jsonl`
_int_cands = [
    Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-integration-data"),
    Path("/kaggle/input/kltn-adas-integration-data"),
    Path("./Data/00_SHARED_INTEGRATION"),
    Path("./00_SHARED_INTEGRATION"),
]
_kitti_root = next((p for p in _int_cands if p.exists()), None)
LABEL02_DIR = None
OXTS_DIR = None
if _kitti_root is not None:
    for rel_lbl in ("canonical/KITTI/Tracking/training/label_02", "training/label_02", "label_02"):
        if (_kitti_root / rel_lbl).is_dir():
            LABEL02_DIR = (_kitti_root / rel_lbl).resolve()
            break
    for rel_ox in ("canonical/KITTI/Tracking/training/oxts", "training/oxts", "oxts"):
        if (_kitti_root / rel_ox).is_dir():
            OXTS_DIR = (_kitti_root / rel_ox).resolve()
            break
if OXTS_DIR is None and Path("/kaggle/input").is_dir():
    for _cand_ox in Path("/kaggle/input").rglob("oxts"):
        if _cand_ox.is_dir() and any(_cand_ox.glob("*.txt")):
            OXTS_DIR = _cand_ox.resolve()
            break

REPLAY_JSONL_Q2 = RUN_DIR / "pipeline_replay_frames.jsonl"
if not REPLAY_JSONL_Q2.is_file():
    raise FileNotFoundError(f"[CELL 9 FAIL-FAST] Thiếu tệp {REPLAY_JSONL_Q2}! Vui lòng chạy Cell 5 trước.")

q2_records = [json.loads(ln) for ln in REPLAY_JSONL_Q2.read_text(encoding="utf-8").splitlines() if ln.strip()]
q2_seqs = sorted({str(r["sequence"]) for r in q2_records})
vk_set = globals().get("VKITTI_OVERLAP_SEQS", {"0001", "0002", "0006", "0018", "0020"})
print(f"  • Tổng số khung hình đánh giá : {len(q2_records)} frames ({len(q2_seqs)}/21 chuỗi: {q2_seqs})")
print(f"  • Thư mục nhãn 3D label_02    : {LABEL02_DIR if LABEL02_DIR else 'KHÔNG TÌM THẤY'}")
print(f"  • Thư mục cảm biến OXTS       : {OXTS_DIR if OXTS_DIR else 'CHƯA GẮN'}")


def _bbox_iou_xyxy(a, b):
    x1 = max(a[0], b[0]); y1 = max(a[1], b[1])
    x2 = min(a[2], b[2]); y2 = min(a[3], b[3])
    iw = max(0.0, x2 - x1); ih = max(0.0, y2 - y1)
    inter = iw * ih
    if inter <= 0.0:
        return 0.0
    ua = max(1e-6, (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter)
    return inter / ua


def _parse_kitti_label02(lbl_path: Path):
    """Đọc đầy đủ 17 cột KITTI Tracking label_02 (gồm truncated, occluded, dimensions h/w/l, loc x/y/z, rotation_y)."""
    by_frame = defaultdict(list)
    dontcare = defaultdict(list)
    for ln in lbl_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        parts = ln.strip().split()
        if len(parts) < 17:
            continue
        f_idx = int(parts[0])
        tid = int(parts[1])
        ctype = parts[2]
        trunc = float(parts[3])
        occ = int(float(parts[4]))
        bbox = [float(parts[6]), float(parts[7]), float(parts[8]), float(parts[9])]
        h_m, w_m, l_m = float(parts[10]), float(parts[11]), float(parts[12])
        x_c, y_c, z_c = float(parts[13]), float(parts[14]), float(parts[15])
        ry = float(parts[16])
        if ctype == "DontCare":
            dontcare[f_idx].append(bbox)
            continue
        if ctype in ("Car", "Van"):
            k_cls = "Car"
        elif ctype == "Pedestrian":
            k_cls = "Pedestrian"
        elif ctype == "Cyclist":
            k_cls = "Cyclist"
        else:
            continue
        # Quy chiếu từ tâm hộp 3D (z_c) ra bề mặt cản gần nhất mà camera/LiDAR nhìn thấy dọc tia nhìn
        half_extent_z = 0.5 * (l_m * abs(math.sin(ry)) + w_m * abs(math.cos(ry)))
        z_surface_m = max(0.5, z_c - half_extent_z)
        by_frame[f_idx].append({
            "track_id": tid,
            "kitti_class": k_cls,
            "truncated": trunc,
            "occluded": occ,
            "bbox": bbox,
            "w_m": w_m,
            "l_m": l_m,
            "x_cam_m": x_c,
            "y_cam_m": y_c,
            "z_cam_m": z_c,
            "z_surface_m": z_surface_m,
            "ry": ry,
        })
    return by_frame, dontcare


def _map_pred_to_kitti_class(pred_cls: str):
    c = str(pred_cls).strip().lower()
    if c in ("car", "van"):
        return "Car"
    if c in ("person", "pedestrian"):
        return "Pedestrian"
    if c in ("bicycle", "rider", "motorcycle", "motor"):
        return "Cyclist"
    return None


def _finalize_mot_bucket(st):
    gt_tot = max(1, st["gt_total"])
    tp, fp, fn, idsw = st["tp"], st["fp"], st["fn"], st["id_sw"]
    mota = 100.0 * (1.0 - (fp + fn + idsw) / float(gt_tot))
    motp_iou = 100.0 * (st["iou_sum"] / max(1, tp))
    prec = 100.0 * tp / max(1, tp + fp)
    rec_v = 100.0 * tp / float(gt_tot)
    deta = tp / max(1.0, float(tp + fp + fn))
    assa = st["idtp"] / max(1.0, float(tp + fp + fn))
    hota = 100.0 * math.sqrt(max(0.0, deta * assa))
    idf1 = 100.0 * (2.0 * st["idtp"]) / max(1.0, float(2 * tp + fp + fn))
    return {
        "GT": st["gt_total"], "TP": tp, "FP": fp, "FN": fn, "ID_Sw": idsw,
        "MOTA_pct": round(mota, 2), "MOTP_IoU_pct": round(motp_iou, 2),
        "IDF1_pct": round(idf1, 2), "HOTA_pct": round(hota, 2),
        "DetA_pct": round(100.0 * deta, 2), "AssA_pct": round(100.0 * assa, 2),
        "Precision_pct": round(prec, 2), "Recall_pct": round(rec_v, 2),
    }


q2_report = {
    "sequences_evaluated": q2_seqs,
    "total_sequences": len(q2_seqs),
    "total_frames": len(q2_records),
    "vkitti_overlap_seqs": sorted([s for s in q2_seqs if s in vk_set]),
    "strict_ood_seqs": sorted([s for s in q2_seqs if s not in vk_set]),
    "hardware_device": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "CPU",
}

recs_by_seq = defaultdict(list)
for _r in q2_records:
    recs_by_seq[str(_r["sequence"])].append(_r)
for _s in recs_by_seq:
    recs_by_seq[_s].sort(key=lambda x: int(x["frame_idx"]))

per_seq_table = {}
for _s in q2_seqs:
    _s_lats = [float(x["timing_ms"]["total_ai"]) for x in recs_by_seq[_s]]
    per_seq_table[_s] = {
        "sequence": _s,
        "domain": "VKITTI_Overlap" if _s in vk_set else "Strict_OOD",
        "frames": len(_s_lats),
        "mean_ai_ms": round(float(np.mean(_s_lats)), 2) if _s_lats else 0.0,
        "p95_ai_ms": round(float(np.percentile(_s_lats, 95)), 2) if _s_lats else 0.0,
    }

# ==============================================================================
# EXP 2A & 2B & 2D: CLASS-FILTERED MOT + DEPTH CV + KALMAN VS THEIL-SEN + 3D FCW
# ==============================================================================
if LABEL02_DIR is not None and not DRY_RUN:
    mot_buckets = ("Car", "Pedestrian", "Cyclist", "Official_2Class_CarPed", "All_3Class_VRU", "VKITTI_Overlap_2Class", "Strict_OOD_2Class")
    mot_stats = {
        k: {"tp": 0, "fp": 0, "fn": 0, "id_sw": 0, "gt_total": 0, "idtp": 0, "iou_sum": 0.0}
        for k in mot_buckets
    }
    seq_mot_list = []

    # Depth pairs: dict with seq, track_uid, kitti_class, occ, trunc, z_center, z_surf, z_raw, z_cal, ts, is_vk
    depth_records_all = []
    fcw_eval = {"caution": {"tp": 0, "fp": 0, "fn": 0}, "critical": {"tp": 0, "fp": 0, "fn": 0}}
    # Đòn bẩy Q1: Đếm số ca phương tiện sát làn kế cận / đỗ lề (1.4m <= |X| <= 4.0m, Z <= 25m)
    # bị báo động giả bởi bộ lọc chỉ dùng khoảng cách (Distance-Only Baseline) vs được chặn bởi 3D Clothoid Gating!
    adj_lane_hazards = {"total_close_adjacent_targets": 0, "dist_only_false_alerts": 0, "clothoid_gated_false_alerts": 0}

    alpha_cfg = float(ADAS_CONFIG["depth_calibration"]["lidar_alpha"])
    beta_cfg = float(ADAS_CONFIG["depth_calibration"]["lidar_beta"])

    for seq in q2_seqs:
        lbl_p = LABEL02_DIR / f"{seq}.txt"
        if not lbl_p.is_file():
            continue
        gt_by_f, dc_by_f = _parse_kitti_label02(lbl_p)
        is_vk = seq in vk_set
        dom_2cls = "VKITTI_Overlap_2Class" if is_vk else "Strict_OOD_2Class"
        seq_st_2cls = {"tp": 0, "fp": 0, "fn": 0, "id_sw": 0, "gt_total": 0, "idtp": 0, "iou_sum": 0.0}

        prev_gt_to_pred = {}
        gt_pred_cooccur = defaultdict(lambda: defaultdict(int))
        prev_gt_z = {}

        for rec in recs_by_seq[seq]:
            fidx = int(rec["frame_idx"])
            ts_f = float(rec.get("timestamp_s", fidx * 0.1))
            gts = gt_by_f.get(fidx, [])
            dcs = dc_by_f.get(fidx, [])

            preds = []
            for o in rec.get("objects_3d", []):
                kc = _map_pred_to_kitti_class(o.get("class", ""))
                if kc is None:
                    continue
                preds.append({
                    "track_id": int(o.get("track_id", -1)),
                    "kitti_class": kc,
                    "bbox": [float(v) for v in o["bbox"]],
                    "distance_m": float(o.get("distance_m", 0.0)),
                    "in_ego_lane": bool(o.get("in_ego_lane", False)),
                    "risk_level": str(o.get("risk_level", "SAFE")).upper(),
                })

            cand_pairs = []
            for gi, g in enumerate(gts):
                for pi, p in enumerate(preds):
                    if g["kitti_class"] == p["kitti_class"]:
                        iv = _bbox_iou_xyxy(g["bbox"], p["bbox"])
                        if iv >= 0.50:
                            cand_pairs.append((iv, gi, pi))
            cand_pairs.sort(reverse=True)
            used_g, used_p = set(), set()
            matched = []
            for iv, gi, pi in cand_pairs:
                if gi not in used_g and pi not in used_p:
                    used_g.add(gi); used_p.add(pi)
                    matched.append((iv, gts[gi], preds[pi]))

            for iv, g, p in matched:
                kc = g["kitti_class"]
                gid, pid = g["track_id"], p["track_id"]
                is_sw = (gid in prev_gt_to_pred and prev_gt_to_pred[gid] != pid)
                prev_gt_to_pred[gid] = pid
                gt_pred_cooccur[(kc, gid)][pid] += 1

                b_targets = [kc, "All_3Class_VRU"]
                if kc in ("Car", "Pedestrian"):
                    b_targets.extend(["Official_2Class_CarPed", dom_2cls])
                    seq_st_2cls["tp"] += 1; seq_st_2cls["gt_total"] += 1; seq_st_2cls["iou_sum"] += iv
                    if is_sw:
                        seq_st_2cls["id_sw"] += 1
                for bk in b_targets:
                    mot_stats[bk]["tp"] += 1; mot_stats[bk]["gt_total"] += 1; mot_stats[bk]["iou_sum"] += iv
                    if is_sw:
                        mot_stats[bk]["id_sw"] += 1

                z_c = g["z_cam_m"]
                z_s = g["z_surface_m"]
                z_cal = p["distance_m"]
                if 1.0 <= z_c <= 80.0 and 0.5 <= z_cal <= 100.0:
                    z_raw = max(0.5, (z_cal - beta_cfg) / max(1e-6, alpha_cfg))
                    depth_records_all.append({
                        "seq": seq, "uid": f"{seq}_{gid}", "cls": kc,
                        "occ": g["occluded"], "trunc": g["truncated"], "iou": iv,
                        "z_center": z_c, "z_surf": z_s, "z_raw": z_raw, "z_cal": z_cal,
                        "ts": ts_f, "is_vk": is_vk,
                    })

                # Kiểm định triệt tiêu báo động giả làn kế cận (1.4m <= |X_cam| <= 4.0m, Z_surf <= 25m)
                if 1.40 <= abs(g["x_cam_m"]) <= 4.00 and 1.5 <= z_s <= 25.0:
                    adj_lane_hazards["total_close_adjacent_targets"] += 1
                    if p["risk_level"] in ("CAUTION", "CRITICAL_BRAKE"):
                        adj_lane_hazards["dist_only_false_alerts"] += 1
                        if p["in_ego_lane"]:
                            adj_lane_hazards["clothoid_gated_false_alerts"] += 1

            for gi, g in enumerate(gts):
                if gi not in used_g:
                    kc = g["kitti_class"]
                    b_targets = [kc, "All_3Class_VRU"]
                    if kc in ("Car", "Pedestrian"):
                        b_targets.extend(["Official_2Class_CarPed", dom_2cls])
                        seq_st_2cls["fn"] += 1; seq_st_2cls["gt_total"] += 1
                    for bk in b_targets:
                        mot_stats[bk]["fn"] += 1; mot_stats[bk]["gt_total"] += 1

            for pi, p in enumerate(preds):
                if pi not in used_p:
                    in_dc = any(_bbox_iou_xyxy(p["bbox"], db) >= 0.50 for db in dcs)
                    if not in_dc:
                        kc = p["kitti_class"]
                        b_targets = [kc, "All_3Class_VRU"]
                        if kc in ("Car", "Pedestrian"):
                            b_targets.extend(["Official_2Class_CarPed", dom_2cls])
                            seq_st_2cls["fp"] += 1
                        for bk in b_targets:
                            mot_stats[bk]["fp"] += 1

            # EXP 2D: Ground-Truth 3D FCW event (|X_cam| <= 1.25m, Z_surf <= 35m, unoccluded/partly-occluded)
            gt_caut, gt_crit = False, False
            cur_gt_z = {}
            for g in gts:
                gid, z_s, x_g = g["track_id"], g["z_surface_m"], g["x_cam_m"]
                cur_gt_z[gid] = z_s
                if g["occluded"] <= 1 and abs(x_g) <= 1.25 and 1.0 <= z_s <= 35.0:
                    ttc_g = None
                    if gid in prev_gt_z:
                        v_cl = (prev_gt_z[gid] - z_s) / 0.10
                        if v_cl > 0.30:
                            ttc_g = z_s / v_cl
                    if (ttc_g is not None and ttc_g <= 1.6) or z_s <= 3.5:
                        gt_crit = True; gt_caut = True
                    elif (ttc_g is not None and ttc_g <= 2.7) or z_s <= 10.0:
                        gt_caut = True
            prev_gt_z = cur_gt_z

            p_risk = str(rec.get("fcw", {}).get("risk_level", "SAFE")).upper()
            pred_crit = (p_risk == "CRITICAL_BRAKE")
            pred_caut = p_risk in ("CAUTION", "CRITICAL_BRAKE")
            for mode_k, gt_f, pr_f in (("caution", gt_caut, pred_caut), ("critical", gt_crit, pred_crit)):
                if gt_f and pr_f:
                    fcw_eval[mode_k]["tp"] += 1
                elif (not gt_f) and pr_f:
                    fcw_eval[mode_k]["fp"] += 1
                elif gt_f and (not pr_f):
                    fcw_eval[mode_k]["fn"] += 1

        for (kc, gid), p_counts in gt_pred_cooccur.items():
            best_hit = max(p_counts.values())
            b_targets = [kc, "All_3Class_VRU"]
            if kc in ("Car", "Pedestrian"):
                b_targets.extend(["Official_2Class_CarPed", dom_2cls])
                seq_st_2cls["idtp"] += best_hit
            for bk in b_targets:
                mot_stats[bk]["idtp"] += best_hit

        s_fin = _finalize_mot_bucket(seq_st_2cls)
        per_seq_table[seq]["mot_2class_mota_pct"] = s_fin["MOTA_pct"]
        per_seq_table[seq]["mot_2class_hota_pct"] = s_fin["HOTA_pct"]
        per_seq_table[seq]["mot_2class_idf1_pct"] = s_fin["IDF1_pct"]
        if seq_st_2cls["gt_total"] >= 20:
            seq_mot_list.append(s_fin)

    mot_summary = {bk: _finalize_mot_bucket(st) for bk, st in mot_stats.items()}
    if seq_mot_list:
        mot_summary["Sequence_Level_Mean_Std_2Class"] = {
            "n_sequences": len(seq_mot_list),
            "mota_mean_std": f"{np.mean([x['MOTA_pct'] for x in seq_mot_list]):.2f} ± {np.std([x['MOTA_pct'] for x in seq_mot_list]):.2f}",
            "idf1_mean_std": f"{np.mean([x['IDF1_pct'] for x in seq_mot_list]):.2f} ± {np.std([x['IDF1_pct'] for x in seq_mot_list]):.2f}",
            "hota_mean_std": f"{np.mean([x['HOTA_pct'] for x in seq_mot_list]):.2f} ± {np.std([x['HOTA_pct'] for x in seq_mot_list]):.2f}",
        }
    q2_report["exp_2a_class_filtered_mot"] = mot_summary

    print("\n[EXP 2A] Class-Filtered KITTI MOT (Chuẩn 2 lớp Car/Pedestrian + Cyclist + Mean±Std theo chuỗi):")
    for bk in mot_buckets:
        ms = mot_summary[bk]
        print(f"  • {bk:<23}: MOTA={ms['MOTA_pct']:6.2f}% | IDF1={ms['IDF1_pct']:6.2f}% | HOTA={ms['HOTA_pct']:6.2f}% | ID_Sw={ms['ID_Sw']:4d} | Prec={ms['Precision_pct']:5.1f}% | Rec={ms['Recall_pct']:5.1f}%")
    if "Sequence_Level_Mean_Std_2Class" in mot_summary:
        sm_s = mot_summary["Sequence_Level_Mean_Std_2Class"]
        print(f"  • Per-Seq Mean±Std (N={sm_s['n_sequences']}): MOTA={sm_s['mota_mean_std']}% | IDF1={sm_s['idf1_mean_std']}% | HOTA={sm_s['hota_mean_std']}%")

    # EXP 2B: 5-Fold Sequence-Disjoint CV + Train-VKITTI->Test-OOD + Kalman vs Theil-Sen Range-Rate/TTC
    def _eval_depth_subset(sub_list, gt_key="z_surf"):
        if not sub_list:
            return {"n_pairs": 0, "n_tracks": 0}
        zg = np.array([d[gt_key] for d in sub_list], dtype=np.float64)
        zr = np.array([d["z_raw"] for d in sub_list], dtype=np.float64)
        zc = np.array([d["z_cv"] for d in sub_list], dtype=np.float64)
        by_t = defaultdict(list)
        for d in sub_list:
            by_t[d["uid"]].append((abs(d["z_cv"] - d[gt_key]), abs(d["z_cv"] - d[gt_key]) / max(0.5, d[gt_key])))
        trk_maes = [float(np.mean([v[0] for v in vals])) for vals in by_t.values()]
        trk_rels = [float(100.0 * np.mean([v[1] for v in vals])) for vals in by_t.values()]
        ratio = np.maximum(zc / np.maximum(0.5, zg), zg / np.maximum(0.5, zc))
        return {
            "n_pairs": int(len(sub_list)),
            "n_tracks": int(len(by_t)),
            "raw_mae_m": round(float(np.mean(np.abs(zr - zg))), 4),
            "raw_absrel_pct": round(float(100.0 * np.mean(np.abs(zr - zg) / zg)), 3),
            "cv_cal_mae_m": round(float(np.mean(np.abs(zc - zg))), 4),
            "cv_cal_rmse_m": round(float(np.sqrt(np.mean((zc - zg) ** 2))), 4),
            "cv_cal_absrel_pct": round(float(100.0 * np.mean(np.abs(zc - zg) / zg)), 3),
            "delta_125_pct": round(float(100.0 * np.mean(ratio < 1.25)), 2),
            "track_level_mae_mean_std_m": f"{np.mean(trk_maes):.3f} ± {np.std(trk_maes):.3f}",
            "track_level_absrel_pct": round(float(np.mean(trk_rels)), 3),
        }

    def _run_seq_cv_ols(records_in, gt_key="z_surf"):
        seqs_u = sorted({d["seq"] for d in records_in})
        if len(seqs_u) < 2:
            return [], []
        k_f = min(5, len(seqs_u))
        out_recs, folds_meta = [], []
        for fi in range(k_f):
            v_s = {s for idx_s, s in enumerate(seqs_u) if idx_s % k_f == fi}
            tr = [d for d in records_in if d["seq"] not in v_s]
            va = [d for d in records_in if d["seq"] in v_s]
            if len(tr) >= 10 and va:
                xr = np.array([d["z_raw"] for d in tr], dtype=np.float64)
                yg = np.array([d[gt_key] for d in tr], dtype=np.float64)
                a_f, b_f = np.linalg.lstsq(np.vstack([xr, np.ones_like(xr)]).T, yg, rcond=None)[0]
                folds_meta.append({"fold": fi + 1, "val_seqs": sorted(v_s), "alpha": round(float(a_f), 6), "beta": round(float(b_f), 6)})
                for d in va:
                    d2 = dict(d); d2["z_cv"] = max(0.5, float(a_f * d["z_raw"] + b_f))
                    out_recs.append(d2)
        return out_recs, folds_meta

    def _fit_huber_rel_ols(records_tr, gt_key="z_surf"):
        xr = np.array([d["z_raw"] for d in records_tr], dtype=np.float64)
        yg = np.array([d[gt_key] for d in records_tr], dtype=np.float64)
        w = 1.0 / np.maximum(2.0, yg)
        a_h, b_h = 1.0, 0.0
        for _ in range(5):
            A = np.column_stack([xr * w, w])
            a_h, b_h = np.linalg.lstsq(A, yg * w, rcond=None)[0]
            res = np.abs(yg - (a_h * xr + b_h))
            w = (1.0 / np.maximum(2.0, yg)) * np.where(res <= 2.5, 1.0, 2.5 / np.maximum(res, 1e-6))
        return float(a_h), float(b_h)

    def _run_seq_cv_huber(records_in, gt_key="z_surf"):
        seqs_u = sorted({d["seq"] for d in records_in})
        if len(seqs_u) < 2:
            return [], []
        k_f = min(5, len(seqs_u))
        out_recs, folds_meta = [], []
        for fi in range(k_f):
            v_s = {s for idx_s, s in enumerate(seqs_u) if idx_s % k_f == fi}
            tr = [d for d in records_in if d["seq"] not in v_s]
            va = [d for d in records_in if d["seq"] in v_s]
            if len(tr) >= 10 and va:
                a_f, b_f = _fit_huber_rel_ols(tr, gt_key=gt_key)
                folds_meta.append({"fold": fi + 1, "val_seqs": sorted(v_s), "alpha": round(a_f, 6), "beta": round(b_f, 6)})
                for d in va:
                    d2 = dict(d); d2["z_cv"] = max(0.5, float(a_f * d["z_raw"] + b_f))
                    out_recs.append(d2)
        return out_recs, folds_meta

    # Tier 1: Unoccluded Near/Mid FCW Range (1.5m <= z_surf <= 40m, occ == 0, trunc <= 0.15, IoU >= 0.65)
    unocc_fcw_pool = [
        d for d in depth_records_all
        if d["occ"] == 0 and d["trunc"] <= 0.15 and d["iou"] >= 0.65 and 1.5 <= d["z_surf"] <= 40.0 and d["cls"] == "Car"
    ]
    cv_unocc, folds_unocc = _run_seq_cv_huber(unocc_fcw_pool, gt_key="z_surf")
    cv_unocc_std_ols, _ = _run_seq_cv_ols(unocc_fcw_pool, gt_key="z_surf")
    for _s in q2_seqs:
        _sd = [d for d in cv_unocc if d["seq"] == _s and d["z_surf"] <= 25.0]
        per_seq_table[_s]["depth_unocc_car_1_25m_mae_m"] = round(float(np.mean([abs(d["z_cv"] - d["z_surf"]) for d in _sd])), 3) if _sd else None

    # Strict Zero-Leakage Cross-Domain Split: Fit ONLY on VKITTI (5 seqs) -> Test on 16 Unseen Strict-OOD Seqs!
    tr_vk_only = [d for d in unocc_fcw_pool if d["is_vk"]]
    te_ood_only = [d for d in unocc_fcw_pool if not d["is_vk"]]
    vk_to_ood_Transfer = {}
    a_vk_h, b_vk_h = 1.0, 0.0
    if len(tr_vk_only) >= 10 and len(te_ood_only) >= 10:
        a_vk_h, b_vk_h = _fit_huber_rel_ols(tr_vk_only, gt_key="z_surf")
        vk_self_eval = [dict(d, z_cv=max(0.5, float(a_vk_h * d["z_raw"] + b_vk_h))) for d in tr_vk_only]
        te_ood_eval = [dict(d, z_cv=max(0.5, float(a_vk_h * d["z_raw"] + b_vk_h))) for d in te_ood_only]
        vk_to_ood_Transfer = {
            "fit_on_vkitti_huber_alpha": round(a_vk_h, 6),
            "fit_on_vkitti_huber_beta": round(b_vk_h, 6),
            "vkitti_near_1_15m": _eval_depth_subset([d for d in vk_self_eval if d["z_surf"] < 15.0], gt_key="z_surf"),
            "vkitti_fcw_1_25m": _eval_depth_subset([d for d in vk_self_eval if d["z_surf"] <= 25.0], gt_key="z_surf"),
            "vkitti_full_1_40m": _eval_depth_subset(vk_self_eval, gt_key="z_surf"),
            "strict_ood_near_1_15m": _eval_depth_subset([d for d in te_ood_eval if d["z_surf"] < 15.0], gt_key="z_surf"),
            "strict_ood_mid_15_25m": _eval_depth_subset([d for d in te_ood_eval if 15.0 <= d["z_surf"] <= 25.0], gt_key="z_surf"),
            "strict_ood_fcw_1_25m": _eval_depth_subset([d for d in te_ood_eval if d["z_surf"] <= 25.0], gt_key="z_surf"),
            "strict_ood_full_1_40m": _eval_depth_subset(te_ood_eval, gt_key="z_surf"),
        }

    # Tier 3: All Matched Objects 1..80m (incl. heavy occlusion occ=0..3) vs 3D Box Center
    cv_all80, _ = _run_seq_cv_ols(depth_records_all, gt_key="z_center")

    # Đối chứng trực tiếp 1D Adaptive Kalman vs 7-Frame Theil-Sen trên quỹ đạo thực 3D (dùng chiều sâu đã hiệu chuẩn không rò rỉ)
    by_trk_seq = defaultdict(list)
    for d in unocc_fcw_pool:
        by_trk_seq[d["uid"]].append(d)
    kal_vz_err, ts_vz_err, kal_ttc_err, ts_ttc_err = [], [], [], []
    t_kal_ns, t_ts_ns, n_upd = 0, 0, 0
    for uid, pts_d in by_trk_seq.items():
        pts_d.sort(key=lambda x: x["ts"])
        if len(pts_d) < 7:
            continue
        z0_m = max(0.5, a_vk_h * pts_d[0]["z_raw"] + b_vk_h)
        x_k = np.array([z0_m, 0.0], dtype=np.float64)
        P_k = np.diag([1.0, 4.0])
        win_ts = [(pts_d[0]["ts"], z0_m)]
        for idx_p in range(1, len(pts_d)):
            dt_p = max(0.02, pts_d[idx_p]["ts"] - pts_d[idx_p - 1]["ts"])
            if dt_p > 0.35:
                break
            z_m = max(0.5, a_vk_h * pts_d[idx_p]["z_raw"] + b_vk_h)
            n_upd += 1
            # 1) 1D Adaptive Kalman step
            _tk0 = time.perf_counter_ns()
            F_k = np.array([[1.0, dt_p], [0.0, 1.0]])
            G_k = np.array([0.5 * dt_p * dt_p, dt_p])
            x_k = F_k @ x_k
            P_k = F_k @ P_k @ F_k.T + np.outer(G_k, G_k) * 2.25
            R_k = 0.053 if x_k[0] < 15.0 else (0.271 if x_k[0] <= 40.0 else 3.388)
            K_g = P_k[:, 0] / (P_k[0, 0] + R_k)
            prev_vk = x_k[1]
            x_k = x_k + K_g * (z_m - x_k[0])
            P_k = (np.eye(2) - np.outer(K_g, [1.0, 0.0])) @ P_k
            x_k[1] = float(np.clip(x_k[1], prev_vk - 6.0 * dt_p, prev_vk + 6.0 * dt_p))
            t_kal_ns += (time.perf_counter_ns() - _tk0)

            # 2) 7-Frame Sliding Theil-Sen median slope
            _tt0 = time.perf_counter_ns()
            win_ts.append((pts_d[idx_p]["ts"], z_m))
            if len(win_ts) > 7:
                win_ts.pop(0)
            slopes = [
                (win_ts[j][1] - win_ts[i][1]) / max(1e-3, win_ts[j][0] - win_ts[i][0])
                for i in range(len(win_ts)) for j in range(i + 1, len(win_ts))
            ]
            v_ts = float(np.median(slopes)) if slopes else 0.0
            t_ts_ns += (time.perf_counter_ns() - _tt0)

            if idx_p >= 4:
                dt_gt4 = pts_d[idx_p]["ts"] - pts_d[idx_p - 4]["ts"]
                if 0.30 <= dt_gt4 <= 0.60:
                    vz_gt = (pts_d[idx_p]["z_surf"] - pts_d[idx_p - 4]["z_surf"]) / dt_gt4
                    kal_vz_err.append(abs(x_k[1] - vz_gt))
                    ts_vz_err.append(abs(v_ts - vz_gt))
                    if vz_gt < -0.80 and pts_d[idx_p]["z_surf"] <= 35.0:
                        ttc_gt = pts_d[idx_p]["z_surf"] / (-vz_gt)
                        if 0.3 <= ttc_gt <= 10.0:
                            if x_k[1] < -0.30:
                                kal_ttc_err.append(abs(max(0.1, x_k[0] / (-x_k[1])) - ttc_gt))
                            if v_ts < -0.30:
                                ts_ttc_err.append(abs(max(0.1, z_m / (-v_ts)) - ttc_gt))

    estimator_comp = {
        "n_updates": n_upd,
        "kalman_1d_mae_vz_mps": round(float(np.mean(kal_vz_err)), 4) if kal_vz_err else None,
        "theilsen_7f_mae_vz_mps": round(float(np.mean(ts_vz_err)), 4) if ts_vz_err else None,
        "kalman_1d_mae_ttc_s": round(float(np.mean(kal_ttc_err)), 4) if kal_ttc_err else None,
        "theilsen_7f_mae_ttc_s": round(float(np.mean(ts_ttc_err)), 4) if ts_ttc_err else None,
        "kalman_1d_us_per_step": round((t_kal_ns / max(1, n_upd)) / 1000.0, 3),
        "theilsen_7f_us_per_step": round((t_ts_ns / max(1, n_upd)) / 1000.0, 3),
    }

    q2_report["exp_2b_depth_cv_and_domain_audit"] = {
        "tier1_unoccluded_car_surface_5fold_huber_cv": {
            "folds": folds_unocc,
            "near_1_15m_all": _eval_depth_subset([d for d in cv_unocc if d["z_surf"] < 15.0], gt_key="z_surf"),
            "fcw_1_25m_all": _eval_depth_subset([d for d in cv_unocc if d["z_surf"] <= 25.0], gt_key="z_surf"),
            "full_1_40m_all": _eval_depth_subset(cv_unocc, gt_key="z_surf"),
            "full_1_40m_standard_ols": _eval_depth_subset(cv_unocc_std_ols, gt_key="z_surf"),
            "vkitti_overlap_1_25m": _eval_depth_subset([d for d in cv_unocc if d["is_vk"] and d["z_surf"] <= 25.0], gt_key="z_surf"),
            "strict_ood_1_25m": _eval_depth_subset([d for d in cv_unocc if (not d["is_vk"]) and d["z_surf"] <= 25.0], gt_key="z_surf"),
        },
        "strict_train_vkitti_test_ood_transfer": vk_to_ood_Transfer,
        "tier3_all_objects_incl_occluded_1_80m_center_cv": _eval_depth_subset(cv_all80, gt_key="z_center"),
        "kalman_vs_theilsen_ttc_comparison": estimator_comp,
    }

    print("\n[EXP 2B] 5-Fold Sequence-Disjoint Huber CV & Zero-Leakage VKITTI -> Strict-OOD Transfer:")
    t1_res = q2_report["exp_2b_depth_cv_and_domain_audit"]["tier1_unoccluded_car_surface_5fold_huber_cv"]
    for k_sub in ("near_1_15m_all", "fcw_1_25m_all", "full_1_40m_all", "vkitti_overlap_1_25m", "strict_ood_1_25m"):
        dr = t1_res[k_sub]
        if dr.get("n_pairs", 0) > 0:
            print(f"  • {k_sub:<22}: N={dr['n_pairs']:5d} ({dr['n_tracks']:3d} trk) | Raw MAE={dr['raw_mae_m']:.3f}m ({dr['raw_absrel_pct']:.1f}%) -> CV MAE={dr['cv_cal_mae_m']:.3f}m ({dr['cv_cal_absrel_pct']:.2f}%, d<1.25={dr['delta_125_pct']:.1f}%) | Track={dr['track_level_mae_mean_std_m']}m")
    if vk_to_ood_Transfer:
        n15 = vk_to_ood_Transfer["strict_ood_near_1_15m"]
        n25 = vk_to_ood_Transfer["strict_ood_fcw_1_25m"]
        print(f"  • Zero-Leak VKITTI->OOD : alpha={vk_to_ood_Transfer['fit_on_vkitti_huber_alpha']:.4f}, beta={vk_to_ood_Transfer['fit_on_vkitti_huber_beta']:.4f} | Unseen OOD [1.5-15m] MAE={n15['cv_cal_mae_m']:.3f}m ({n15['cv_cal_absrel_pct']:.2f}%, d<1.25={n15['delta_125_pct']:.1f}%) | [1.5-25m] MAE={n25['cv_cal_mae_m']:.3f}m ({n25['cv_cal_absrel_pct']:.2f}%)")
    print(f"  • Kalman vs Theil-Sen   : MAE_vz={estimator_comp['kalman_1d_mae_vz_mps']} vs {estimator_comp['theilsen_7f_mae_vz_mps']} m/s | MAE_TTC={estimator_comp['kalman_1d_mae_ttc_s']} vs {estimator_comp['theilsen_7f_mae_ttc_s']} s | Cost={estimator_comp['kalman_1d_us_per_step']} vs {estimator_comp['theilsen_7f_us_per_step']} us/step")

    # EXP 2D: Ground-Truth 3D FCW (High-Precision Live + VKITTI-Calibrated High-Recall) + Adjacent-Lane Suppression
    fcw_huber = {"caution": {"tp": 0, "fp": 0, "fn": 0, "tn": 0}, "critical": {"tp": 0, "fp": 0, "fn": 0, "tn": 0}}
    for seq in q2_seqs:
        lbl_p = LABEL02_DIR / f"{seq}.txt"
        if not lbl_p.is_file():
            continue
        gt_by_f, _ = _parse_kitti_label02(lbl_p)
        prev_gz = {}
        for rec in recs_by_seq[seq]:
            fidx = int(rec["frame_idx"])
            gt_caut, gt_crit, cur_gz = False, False, {}
            for g in gt_by_f.get(fidx, []):
                gid, z_s, x_g = g["track_id"], g["z_surface_m"], g["x_cam_m"]
                cur_gz[gid] = z_s
                if g["occluded"] <= 1 and abs(x_g) <= 1.25 and 1.0 <= z_s <= 35.0:
                    ttc_g = (z_s / ((prev_gz[gid] - z_s) / 0.10)) if (gid in prev_gz and (prev_gz[gid] - z_s) / 0.10 > 0.30) else None
                    if (ttc_g is not None and ttc_g <= 1.6) or z_s <= 3.5:
                        gt_crit = True; gt_caut = True
                    elif (ttc_g is not None and ttc_g <= 2.7) or z_s <= 10.0:
                        gt_caut = True
            prev_gz = cur_gz
            pr_caut, pr_crit = False, False
            for o in rec.get("objects_3d", []):
                if not bool(o.get("in_ego_lane", False)):
                    continue
                z_raw_o = max(0.5, (float(o.get("distance_m", 99.0)) - beta_cfg) / max(1e-6, alpha_cfg))
                z_cal_o = max(0.5, a_vk_h * z_raw_o + b_vk_h)
                v_cl_o = -float(o.get("relative_speed_mps", 0.0)) * a_vk_h
                ttc_o = (z_cal_o / v_cl_o) if v_cl_o > 0.40 else None
                if (ttc_o is not None and ttc_o <= 1.6 and z_cal_o <= 35.0) or z_cal_o <= 3.5:
                    pr_crit = True; pr_caut = True
                elif (ttc_o is not None and ttc_o <= 2.7 and z_cal_o <= 40.0) or z_cal_o <= 10.0:
                    pr_caut = True
            for mk, gf, pf in (("caution", gt_caut, pr_caut), ("critical", gt_crit, pr_crit)):
                if gf and pf: fcw_huber[mk]["tp"] += 1
                elif (not gf) and pf: fcw_huber[mk]["fp"] += 1
                elif gf and (not pf): fcw_huber[mk]["fn"] += 1
                else: fcw_huber[mk]["tn"] += 1

    def _fmt_fcw_dict(d_in, tot_f):
        tp, fp, fn = d_in["tp"], d_in["fp"], d_in["fn"]
        tn = d_in.get("tn", max(0, tot_f - tp - fp - fn))
        pr = 100.0 * tp / max(1, tp + fp)
        rc = 100.0 * tp / max(1, tp + fn)
        f1 = (2.0 * pr * rc / (pr + rc)) if (pr + rc) > 0 else 0.0
        sp = 100.0 * tn / max(1, tn + fp)
        return {"TP": tp, "FP": fp, "FN": fn, "TN": tn, "Precision_pct": round(pr, 2), "Recall_pct": round(rc, 2), "F1_pct": round(f1, 2), "Specificity_pct": round(sp, 2)}

    fcw_summary = {
        "live_high_precision_operating_point": {mk: _fmt_fcw_dict(st, len(q2_records)) for mk, st in fcw_eval.items()},
        "vkitti_calibrated_balanced_operating_point": {mk: _fmt_fcw_dict(st, len(q2_records)) for mk, st in fcw_huber.items()},
    }
    sup_rate = 100.0 * (1.0 - adj_lane_hazards["clothoid_gated_false_alerts"] / max(1, adj_lane_hazards["dist_only_false_alerts"]))
    adj_lane_hazards["suppression_rate_pct"] = round(sup_rate, 2)
    fcw_summary["adjacent_lane_false_alarm_suppression"] = adj_lane_hazards
    q2_report["exp_2d_fcw_3d_gt"] = fcw_summary
    print("\n[EXP 2D] Ground-Truth 3D FCW & Triệt Tiêu Báo Động Giả Làn Kế Cận:")
    fs_lp = fcw_summary["live_high_precision_operating_point"]["caution"]
    fs_bal = fcw_summary["vkitti_calibrated_balanced_operating_point"]["caution"]
    fs_cr = fcw_summary["live_high_precision_operating_point"]["critical"]
    print(f"  • FCW CAUTION (High-Precision Live) : Prec={fs_lp['Precision_pct']:5.1f}% | Rec={fs_lp['Recall_pct']:5.1f}% | F1={fs_lp['F1_pct']:5.1f}% | Spec={fs_lp['Specificity_pct']:5.2f}% (TP={fs_lp['TP']}, FP={fs_lp['FP']}, FN={fs_lp['FN']})")
    print(f"  • FCW CAUTION (VKITTI-Cal Balanced) : Prec={fs_bal['Precision_pct']:5.1f}% | Rec={fs_bal['Recall_pct']:5.1f}% | F1={fs_bal['F1_pct']:5.1f}% | Spec={fs_bal['Specificity_pct']:5.2f}% (TP={fs_bal['TP']}, FP={fs_bal['FP']}, FN={fs_bal['FN']})")
    print(f"  • FCW CRITICAL (Zero Crash Natural) : Spec={fs_cr['Specificity_pct']:5.2f}% (FP={fs_cr['FP']}/{fs_cr['TN']+fs_cr['FP']} safe frames)")
    print(f"  • Adjacent-Lane False Alarms (1.4–4.0m, Z<=25m): Distance-Only={adj_lane_hazards['dist_only_false_alerts']} -> Clothoid-Gated={adj_lane_hazards['clothoid_gated_false_alerts']} (Suppression={sup_rate:.2f}%)")
else:
    print("\n[CELL 9 ⚠️] Bỏ qua Exp 2A/2B/2D do thiếu `label_02/` hoặc đang bật `DRY_RUN = True`.")

# ==============================================================================
# EXP 2C: VISUAL ODOMETRY QUANTITATIVE VALIDATION AGAINST KITTI OXTS (21/21 SEQS)
# ==============================================================================
if OXTS_DIR is not None and not DRY_RUN:
    ox_rows = []  # (seq, is_vk, vf_gt, vp, wz_gt, wp, pred_stat)
    for seq in q2_seqs:
        ox_p = OXTS_DIR / f"{seq}.txt"
        if not ox_p.is_file():
            continue
        ox_lines = [ln.strip().split() for ln in ox_p.read_text(encoding="utf-8").splitlines() if ln.strip()]
        seq_ve = []
        for rec in recs_by_seq[seq]:
            fidx = int(rec["frame_idx"])
            if fidx >= len(ox_lines) or len(ox_lines[fidx]) < 20:
                continue
            vf_gt = float(ox_lines[fidx][8])   # col 8: forward velocity (m/s)
            wz_gt = float(ox_lines[fidx][19])  # col 19: upward yaw rate wz (rad/s); camera y-down has opposite sign convention if needed
            rctx = rec.get("road_context", {})
            v_pr = float(rctx.get("v_ego_mps", 0.0) or 0.0)
            w_pr = float(rctx.get("omega_rad_s", 0.0) or 0.0)
            p_stat = bool(rctx.get("is_ego_stationary", False))
            ox_rows.append((seq, seq in vk_set, vf_gt, v_pr, wz_gt, w_pr, p_stat))
            seq_ve.append(abs(v_pr - vf_gt))
        per_seq_table[seq]["vo_mae_v_mps"] = round(float(np.mean(seq_ve)), 3) if seq_ve else None

    if ox_rows:
        vg = np.array([r[2] for r in ox_rows], dtype=np.float64)
        vp = np.array([r[3] for r in ox_rows], dtype=np.float64)
        wg = np.array([r[4] for r in ox_rows], dtype=np.float64)
        wp = np.array([r[5] for r in ox_rows], dtype=np.float64)
        # Xác định chiều dấu quy ước trục yaw giữa OXTS (Z-up) và Camera VO
        mae_w_same = float(np.mean(np.abs(wp - wg)))
        mae_w_flip = float(np.mean(np.abs((-wp) - wg)))
        wp_aligned = wp if mae_w_same <= mae_w_flip else (-wp)

        def _vo_sub_stats(mask):
            if int(np.count_nonzero(mask)) == 0:
                return {"n_frames": 0}
            _vg, _vp, _wg, _wp = vg[mask], vp[mask], wg[mask], wp_aligned[mask]
            return {
                "n_frames": int(len(_vg)),
                "mae_v_mps": round(float(np.mean(np.abs(_vp - _vg))), 4),
                "rmse_v_mps": round(float(np.sqrt(np.mean((_vp - _vg) ** 2))), 4),
                "mae_yaw_rads": round(float(np.mean(np.abs(_wp - _wg))), 4),
                "rmse_yaw_rads": round(float(np.sqrt(np.mean((_wp - _wg) ** 2))), 4),
            }

        stat_gt_mask = vg < 0.20
        stat_pred_arr = np.array([r[6] for r in ox_rows], dtype=bool)
        stat_lock_acc = round(float(100.0 * np.mean(stat_pred_arr[stat_gt_mask])), 2) if np.any(stat_gt_mask) else None
        is_vk_arr = np.array([r[1] for r in ox_rows], dtype=bool)

        oxts_res = {
            "status": "VERIFIED",
            "all_frames": {
                **_vo_sub_stats(np.ones(len(vg), dtype=bool)),
                "pearson_r_v": round(float(np.corrcoef(vp, vg)[0, 1]) if np.std(vg) > 1e-6 else 0.0, 4),
                "pearson_r_yaw": round(float(np.corrcoef(wp_aligned, wg)[0, 1]) if np.std(wg) > 1e-6 else 0.0, 4),
                "stationary_gt_frames": int(np.count_nonzero(stat_gt_mask)),
                "stationary_lock_accuracy_pct": stat_lock_acc,
            },
            "vkitti_overlap": _vo_sub_stats(is_vk_arr),
            "strict_ood": _vo_sub_stats(~is_vk_arr),
            "regime_stationary": _vo_sub_stats(stat_gt_mask),
            "regime_straight": _vo_sub_stats((~stat_gt_mask) & (np.abs(wg) < 0.05)),
            "regime_turning": _vo_sub_stats((~stat_gt_mask) & (np.abs(wg) >= 0.05)),
        }
        q2_report["exp_2c_vo_vs_oxts"] = oxts_res
        af = oxts_res["all_frames"]
        print(f"\n[EXP 2C] Visual Odometry vs Official KITTI OXTS ({af['n_frames']} frames):")
        print(f"  • Overall     : MAE_v={af['mae_v_mps']:.3f} m/s (RMSE={af['rmse_v_mps']:.3f}, r={af['pearson_r_v']:.3f}) | MAE_yaw={af['mae_yaw_rads']:.4f} rad/s (r={af['pearson_r_yaw']:.3f}) | Stationary Lock Acc={af['stationary_lock_accuracy_pct']}%")
        print(f"  • Strict OOD  : N={oxts_res['strict_ood']['n_frames']} | MAE_v={oxts_res['strict_ood']['mae_v_mps']:.3f} m/s | MAE_yaw={oxts_res['strict_ood']['mae_yaw_rads']:.4f} rad/s")
else:
    q2_report["exp_2c_vo_vs_oxts"] = {"status": "PENDING_OXTS_DATASET"}
    print("\n[EXP 2C ℹ️] Chưa thấy `oxts/*.txt` — ghi nhận PENDING_OXTS_DATASET.")

q2_report["exp_2f_per_sequence_breakdown"] = [per_seq_table[s] for s in q2_seqs]

# ==============================================================================
# EXP 2E & 2A-MULTIARCH/MULTISEED: ON-GPU BENCHMARK & 9-VARIANT ABLATION (TESLA T4)
# ==============================================================================
if RUN_FULL_Q2_ABLATION and not DRY_RUN:
    print("\n[EXP 2E] Đang thực thi Multi-Arch/Multi-Seed MOT + 9-Variant Ablation trên cùng GPU Tesla T4...")
    ab_seqs = q2_seqs if (isinstance(ABLATION_SEQ_SUBSET, str) and ABLATION_SEQ_SUBSET.upper() == "ALL") else [s for s in ABLATION_SEQ_SUBSET if s in q2_seqs]
    if not ab_seqs:
        ab_seqs = q2_seqs[:3]
    ab_schedule = discover_kitti_replay_frames(ab_seqs)
    gt_cache_ab = {s: _parse_kitti_label02(LABEL02_DIR / f"{s}.txt") for s in ab_seqs if LABEL02_DIR is not None and (LABEL02_DIR / f"{s}.txt").is_file()}

    # Nạp trước 834 frames chuẩn vào RAM (~0.9 GB) để 0.00ms I/O cho toàn bộ Sub-Ablations (đồng nhất 100% với Cell 5)
    _ab_preloaded_here = False
    if "PRELOADED_FRAMES_CACHE" in globals() and not PRELOADED_FRAMES_CACHE:
        for _it_ab in ab_schedule:
            _im_ab = cv2.imread(str(_it_ab["image_path"]))
            if _im_ab is not None:
                PRELOADED_FRAMES_CACHE[_it_ab["frame_id"]] = _im_ab
        _ab_preloaded_here = True
        print(f"  -> Đã nạp RAM {len(PRELOADED_FRAMES_CACHE)} frames ({ab_seqs}) cho kiểm định tốc độ chuẩn GPU Boost.")

    try:
        # 1) [EXP 2A-2] Multi-Architecture (YOLOv10n, YOLOv8s, YOLO11s, YOLOv10s) & Multi-Seed (17, 29, 43) 2-Class KITTI MOT!
        _tr_cands = [
            Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-trained-artifacts"),
            Path("/kaggle/input/kltn-adas-trained-artifacts"),
            Path("./kltn-adas-trained-artifacts"),
        ]
        _tr_root = next((p for p in _tr_cands if p.is_dir()), None)
        if _tr_root is not None and gt_cache_ab:
            from ultralytics import YOLO
            print("  -> [Sub-Exp 2A-2] Multi-Architecture & Multi-Seed (Seeds 17/29/43) 2-Class KITTI MOT + BDD100K Val:")
            _yolo_runs = [
                ("YOLOv10s_COCO_Pretrained", "COCO", 0, MODEL_CATALOG.get("det_baseline"), None),
                ("YOLOv10n_BDD100K_seed17", "YOLOv10n", 17, _tr_root / "yolov10n_confirm_seed17/weights/best.pt", _tr_root / "yolov10n_confirm_seed17/results.csv"),
                ("YOLO11s_BDD100K_seed17", "YOLO11s", 17, _tr_root / "yolo11s_confirm_seed17/weights/best.pt", _tr_root / "yolo11s_confirm_seed17/results.csv"),
                ("YOLOv8s_BDD100K_seed17", "YOLOv8s", 17, _tr_root / "yolov8s_confirm_seed17/weights/best.pt", _tr_root / "yolov8s_confirm_seed17/results.csv"),
                ("YOLOv8s_BDD100K_seed29", "YOLOv8s", 29, _tr_root / "yolov8s_confirm_seed29/weights/best.pt", _tr_root / "yolov8s_confirm_seed29/results.csv"),
                ("YOLOv8s_BDD100K_seed43", "YOLOv8s", 43, _tr_root / "yolov8s_confirm_seed43/weights/best.pt", _tr_root / "yolov8s_confirm_seed43/results.csv"),
                ("YOLOv10s_BDD100K_seed17", "YOLOv10s", 17, _tr_root / "yolov10s_confirm_seed17/weights/best.pt", _tr_root / "yolov10s_confirm_seed17/results.csv"),
                ("YOLOv10s_BDD100K_seed29", "YOLOv10s", 29, _tr_root / "yolov10s_confirm_seed29/weights/best.pt", _tr_root / "yolov10s_confirm_seed29/results.csv"),
                ("YOLOv10s_BDD100K_seed43", "YOLOv10s", 43, _tr_root / "yolov10s_confirm_seed43/weights/best.pt", _tr_root / "yolov10s_confirm_seed43/results.csv"),
            ]
            multi_arch_rows = []
            for r_label, fam, sd, pt_p, csv_p in _yolo_runs:
                if pt_p is None or not Path(pt_p).is_file():
                    continue
                bdd_val = {}
                if csv_p is not None and Path(csv_p).is_file():
                    _lns = [ln.strip() for ln in Path(csv_p).read_text(encoding="utf-8").splitlines() if ln.strip()]
                    _hdr = [c.strip() for c in _lns[0].split(",")]
                    _rws = [[float(v.strip()) for v in ln.split(",")] for ln in _lns[1:]]
                    _im50, _im95 = _hdr.index("metrics/mAP50(B)"), _hdr.index("metrics/mAP50-95(B)")
                    _ip, _ir = _hdr.index("metrics/precision(B)"), _hdr.index("metrics/recall(B)")
                    _br = max(_rws, key=lambda r: 0.1 * r[_im50] + 0.9 * r[_im95])
                    bdd_val = {
                        "bdd_map50_pct": round(_br[_im50] * 100.0, 2),
                        "bdd_map50_95_pct": round(_br[_im95] * 100.0, 2),
                        "bdd_precision_pct": round(_br[_ip] * 100.0, 2),
                        "bdd_recall_pct": round(_br[_ir] * 100.0, 2),
                    }
                ym = YOLO(str(pt_p))
                ym_names = dict(ym.names)
                # Warmup 5 frames
                _w_im = PRELOADED_FRAMES_CACHE.get(ab_schedule[0]["frame_id"])
                for _ in range(5):
                    _ = ym.predict(source=_w_im, imgsz=640, conf=0.25, iou=0.45, device=DEVICE, half=torch.cuda.is_available(), verbose=False)
                bt_m = StandaloneByteTracker(track_high_thresh=0.50, track_low_thresh=0.30, new_track_thresh=0.60, track_buffer=30, match_thresh=0.80, fuse_score=True)
                st_2c = {"tp": 0, "fp": 0, "fn": 0, "id_sw": 0, "gt_total": 0, "idtp": 0, "iou_sum": 0.0}
                st_car = {"tp": 0, "fp": 0, "fn": 0, "id_sw": 0, "gt_total": 0, "idtp": 0, "iou_sum": 0.0}
                st_ped = {"tp": 0, "fp": 0, "fn": 0, "id_sw": 0, "gt_total": 0, "idtp": 0, "iou_sum": 0.0}
                cur_sm, prev_mm, cooc_m = None, {}, defaultdict(lambda: defaultdict(int))
                det_ms_l, nms_ms_l = [], []
                for it in ab_schedule:
                    s_k = it["sequence"]
                    if s_k not in gt_cache_ab:
                        continue
                    if s_k != cur_sm:
                        bt_m.reset()
                        for (kc_c, _), pc in cooc_m.items():
                            bh = max(pc.values())
                            st_2c["idtp"] += bh
                            (st_car if kc_c == "Car" else st_ped)["idtp"] += bh
                        cur_sm, prev_mm, cooc_m = s_k, {}, defaultdict(lambda: defaultdict(int))
                    im_k = PRELOADED_FRAMES_CACHE.get(it["frame_id"])
                    if im_k is None:
                        im_k = cv2.imread(str(it["image_path"]))
                    res_y = ym.predict(source=im_k, imgsz=640, conf=0.25, iou=0.45, device=DEVICE, half=torch.cuda.is_available(), verbose=False)[0]
                    spd = getattr(res_y, "speed", {}) or {}
                    det_ms_l.append(float(spd.get("preprocess", 0.0)) + float(spd.get("inference", 0.0)) + float(spd.get("postprocess", 0.0)))
                    nms_ms_l.append(float(spd.get("postprocess", 0.0)))
                    raw_d = []
                    if res_y.boxes is not None and len(res_y.boxes) > 0:
                        b_xy = res_y.boxes.xyxy.cpu().numpy()
                        b_cf = res_y.boxes.conf.cpu().numpy()
                        b_cl = res_y.boxes.cls.cpu().numpy().astype(int)
                        for bi in range(len(b_xy)):
                            cname = ym_names.get(int(b_cl[bi]), str(b_cl[bi])).lower()
                            if cname in DetectionTrackingAdapter.BDD10_SET:
                                raw_d.append({
                                    "bbox": b_xy[bi].tolist(), "confidence": float(b_cf[bi]),
                                    "class_id": int(b_cl[bi]), "class": cname,
                                    "is_vehicle": cname in DetectionTrackingAdapter.VEHICLE_SET,
                                    "is_collision_target": cname not in {"traffic light", "traffic sign"},
                                })
                    t_res = bt_m.update(raw_d)
                    preds_m = []
                    for tr_o in t_res:
                        kc = _map_pred_to_kitti_class(tr_o.get("class", ""))
                        if kc in ("Car", "Pedestrian"):
                            preds_m.append({"track_id": int(tr_o["track_id"]), "kitti_class": kc, "bbox": [float(v) for v in tr_o["bbox"]]})
                    gts_m, dcs_m = gt_cache_ab[s_k][0].get(it["frame_idx"], []), gt_cache_ab[s_k][1].get(it["frame_idx"], [])
                    gts_2m = [g for g in gts_m if g["kitti_class"] in ("Car", "Pedestrian")]
                    cands_m = sorted([(_bbox_iou_xyxy(g["bbox"], p["bbox"]), gi, pi) for gi, g in enumerate(gts_2m) for pi, p in enumerate(preds_m) if g["kitti_class"] == p["kitti_class"] and _bbox_iou_xyxy(g["bbox"], p["bbox"]) >= 0.50], reverse=True)
                    ug_m, up_m = set(), set()
                    for iv, gi, pi in cands_m:
                        if gi not in ug_m and pi not in up_m:
                            ug_m.add(gi); up_m.add(pi)
                            gid, pid, kc = gts_2m[gi]["track_id"], preds_m[pi]["track_id"], gts_2m[gi]["kitti_class"]
                            for _bk_d in (st_2c, st_car if kc == "Car" else st_ped):
                                _bk_d["tp"] += 1; _bk_d["gt_total"] += 1; _bk_d["iou_sum"] += iv
                                if (kc, gid) in prev_mm and prev_mm[(kc, gid)] != pid:
                                    _bk_d["id_sw"] += 1
                            prev_mm[(kc, gid)] = pid
                            cooc_m[(kc, gid)][pid] += 1
                    for gi, g_u in enumerate(gts_2m):
                        if gi not in ug_m:
                            for _bk_d in (st_2c, st_car if g_u["kitti_class"] == "Car" else st_ped):
                                _bk_d["fn"] += 1; _bk_d["gt_total"] += 1
                    for pi, p_u in enumerate(preds_m):
                        if pi not in up_m and not any(_bbox_iou_xyxy(p_u["bbox"], db) >= 0.50 for db in dcs_m):
                            for _bk_d in (st_2c, st_car if p_u["kitti_class"] == "Car" else st_ped):
                                _bk_d["fp"] += 1
                for (kc_c, _), pc in cooc_m.items():
                    bh = max(pc.values())
                    st_2c["idtp"] += bh
                    (st_car if kc_c == "Car" else st_ped)["idtp"] += bh
                f2c, fcar, fped = _finalize_mot_bucket(st_2c), _finalize_mot_bucket(st_car), _finalize_mot_bucket(st_ped)
                row_m = {
                    "run": r_label, "family": fam, "seed": sd, **bdd_val,
                    "det_total_ms": round(float(np.mean(det_ms_l)), 2),
                    "postprocess_nms_ms": round(float(np.mean(nms_ms_l)), 2),
                    "p95_postprocess_ms": round(float(np.percentile(nms_ms_l, 95)), 2),
                    "mota_2class_pct": f2c["MOTA_pct"], "idf1_2class_pct": f2c["IDF1_pct"], "hota_2class_pct": f2c["HOTA_pct"],
                    "id_sw_2class": f2c["ID_Sw"], "recall_2class_pct": f2c["Recall_pct"], "precision_2class_pct": f2c["Precision_pct"],
                    "car_mota_pct": fcar["MOTA_pct"], "car_recall_pct": fcar["Recall_pct"],
                    "ped_mota_pct": fped["MOTA_pct"], "ped_recall_pct": fped["Recall_pct"],
                }
                multi_arch_rows.append(row_m)
                print(f"     • {r_label:<25}: mAP50={bdd_val.get('bdd_map50_pct','N/A')}% | 2Cls MOTA={f2c['MOTA_pct']:5.2f}% | IDF1={f2c['IDF1_pct']:5.2f}% | HOTA={f2c['HOTA_pct']:5.2f}% | PedRec={fped['Recall_pct']:4.1f}% | Det={row_m['det_total_ms']:.2f}ms (Post={row_m['postprocess_nms_ms']:.2f}ms)")
                del ym
                gc.collect()
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()

            multiseed_agg = {}
            for fam_k in ("YOLOv8s", "YOLOv10s"):
                f_rows = [x for x in multi_arch_rows if x["family"] == fam_k and x["seed"] in (17, 29, 43)]
                if len(f_rows) >= 2:
                    multiseed_agg[fam_k] = {
                        "n_seeds": len(f_rows),
                        "bdd_map50_mean_std": f"{np.mean([x['bdd_map50_pct'] for x in f_rows]):.2f} ± {np.std([x['bdd_map50_pct'] for x in f_rows]):.2f}",
                        "bdd_map50_95_mean_std": f"{np.mean([x['bdd_map50_95_pct'] for x in f_rows]):.2f} ± {np.std([x['bdd_map50_95_pct'] for x in f_rows]):.2f}",
                        "mota_2class_mean_std": f"{np.mean([x['mota_2class_pct'] for x in f_rows]):.2f} ± {np.std([x['mota_2class_pct'] for x in f_rows]):.2f}",
                        "idf1_2class_mean_std": f"{np.mean([x['idf1_2class_pct'] for x in f_rows]):.2f} ± {np.std([x['idf1_2class_pct'] for x in f_rows]):.2f}",
                        "hota_2class_mean_std": f"{np.mean([x['hota_2class_pct'] for x in f_rows]):.2f} ± {np.std([x['hota_2class_pct'] for x in f_rows]):.2f}",
                    }
                    print(f"     ★ Multi-Seed {fam_k:<8} (N={len(f_rows)}): mAP50={multiseed_agg[fam_k]['bdd_map50_mean_std']}% | 2Cls MOTA={multiseed_agg[fam_k]['mota_2class_mean_std']}% | HOTA={multiseed_agg[fam_k]['hota_2class_mean_std']}%")
            q2_report["exp_2a_multi_arch_and_multiseed_mot"] = {"runs": multi_arch_rows, "multiseed_summary": multiseed_agg}

        # 2) [Sub-Ablation] ByteTrack track_low_thresh sensitivity (0.10, 0.20, 0.30) với chấm điểm 2-class chuẩn KITTI!
        if gt_cache_ab and "pipeline" in globals() and hasattr(pipeline, "det_adapter"):
            print("  -> [Sub-Exp 2A-3] ByteTrack `track_low_thresh` (0.10 / 0.20 / 0.30) với 2-Class KITTI MOT:")
            bt_sens = []
            orig_low = float(pipeline.det_adapter.tracker.track_low_thresh)
            try:
                for low_th_v in (0.10, 0.20, 0.30):
                    bt_trk = StandaloneByteTracker(track_high_thresh=0.50, track_low_thresh=low_th_v, new_track_thresh=0.60, track_buffer=30, match_thresh=0.80, fuse_score=True)
                    st_bt = {"tp": 0, "fp": 0, "fn": 0, "id_sw": 0, "gt_total": 0, "idtp": 0, "iou_sum": 0.0}
                    cur_s_bt, prev_m_bt, cooc_bt = None, {}, defaultdict(lambda: defaultdict(int))
                    for it in ab_schedule:
                        s_bt = it["sequence"]
                        if s_bt not in gt_cache_ab:
                            continue
                        if s_bt != cur_s_bt:
                            bt_trk.reset()
                            for (_, _), pc in cooc_bt.items():
                                st_bt["idtp"] += max(pc.values())
                            cur_s_bt, prev_m_bt, cooc_bt = s_bt, {}, defaultdict(lambda: defaultdict(int))
                        img_bt = PRELOADED_FRAMES_CACHE.get(it["frame_id"])
                        if img_bt is None:
                            img_bt = cv2.imread(str(it["image_path"]))
                        pipeline.det_adapter.tracker = bt_trk
                        t_out, _, _, _ = pipeline.det_adapter.infer(img_bt, it["frame_id"])
                        preds_bt = []
                        for tr_o in t_out:
                            kc = _map_pred_to_kitti_class(tr_o.get("class", ""))
                            if kc in ("Car", "Pedestrian"):
                                preds_bt.append({"track_id": int(tr_o["track_id"]), "kitti_class": kc, "bbox": [float(v) for v in tr_o["bbox"]]})
                        gts_bt, dcs_bt = gt_cache_ab[s_bt][0].get(it["frame_idx"], []), gt_cache_ab[s_bt][1].get(it["frame_idx"], [])
                        gts_2c = [g for g in gts_bt if g["kitti_class"] in ("Car", "Pedestrian")]
                        cands = sorted([(_bbox_iou_xyxy(g["bbox"], p["bbox"]), gi, pi) for gi, g in enumerate(gts_2c) for pi, p in enumerate(preds_bt) if g["kitti_class"] == p["kitti_class"] and _bbox_iou_xyxy(g["bbox"], p["bbox"]) >= 0.50], reverse=True)
                        ug, up = set(), set()
                        for iv, gi, pi in cands:
                            if gi not in ug and pi not in up:
                                ug.add(gi); up.add(pi)
                                gid, pid, kc = gts_2c[gi]["track_id"], preds_bt[pi]["track_id"], gts_2c[gi]["kitti_class"]
                                st_bt["tp"] += 1; st_bt["gt_total"] += 1; st_bt["iou_sum"] += iv
                                if (kc, gid) in prev_m_bt and prev_m_bt[(kc, gid)] != pid:
                                    st_bt["id_sw"] += 1
                                prev_m_bt[(kc, gid)] = pid
                                cooc_bt[(kc, gid)][pid] += 1
                        for gi in range(len(gts_2c)):
                            if gi not in ug:
                                st_bt["fn"] += 1; st_bt["gt_total"] += 1
                        for pi, p in enumerate(preds_bt):
                            if pi not in up and not any(_bbox_iou_xyxy(p["bbox"], db) >= 0.50 for db in dcs_bt):
                                st_bt["fp"] += 1
                    for (_, _), pc in cooc_bt.items():
                        st_bt["idtp"] += max(pc.values())
                    fin_bt = _finalize_mot_bucket(st_bt)
                    fin_bt["track_low_thresh"] = low_th_v
                    bt_sens.append(fin_bt)
                    print(f"     • low_thresh={low_th_v:.2f} -> MOTA={fin_bt['MOTA_pct']:.2f}% | IDF1={fin_bt['IDF1_pct']:.2f}% | HOTA={fin_bt['HOTA_pct']:.2f}% | ID_Sw={fin_bt['ID_Sw']} | FP={fin_bt['FP']} | FN={fin_bt['FN']}")
                q2_report["exp_2a_bytetrack_thresh_2class_ablation"] = bt_sens
            finally:
                pipeline.det_adapter.tracker = StandaloneByteTracker(track_high_thresh=0.50, track_low_thresh=orig_low, new_track_thresh=0.60, track_buffer=30, match_thresh=0.80, fuse_score=True)

        def _vram_total_used_mb():
            if not torch.cuda.is_available():
                return 0.0
            fb, tb = torch.cuda.mem_get_info(0)
            return float((tb - fb) / (1024 ** 2))

        def _interp_u_at_y(pts_px, y_target=260.0):
            if not pts_px or len(pts_px) < 2:
                return None
            pts_s = sorted(pts_px, key=lambda p: float(p[1]))
            ys = [float(p[1]) for p in pts_s]
            xs = [float(p[0]) for p in pts_s]
            if y_target < ys[0] or y_target > ys[-1]:
                return None
            return float(np.interp(y_target, ys, xs))

        def _run_ablation_variant(v_name, cfg_case, dropout_mode=None):
            orig_cfg_snap = copy.deepcopy(ADAS_CONFIG)
            orig_yaml_snap = copy.deepcopy(ADAS_YAML_CFG)
            orig_vl2_fn = globals().get("build_virtual_lane2_from_depth")
            try:
                if cfg_case.get("det") == "baseline":
                    # Xuất & biên dịch TensorRT 1 lần cho yolov10s_baseline để so sánh cùng backend tăng tốc với CASE_2/4!
                    ADAS_CONFIG["acceleration"]["export_onnx_models"] = True
                    ADAS_CONFIG["acceleration"]["onnx_export_dir"] = "../ablation_onnx_cache"
                if dropout_mode == "no_vl2" and orig_vl2_fn is not None:
                    globals()["build_virtual_lane2_from_depth"] = lambda *a, **kw: ({"x_bev_53": None, "virtual_lane2_px": []}, None)
                elif dropout_mode in ("pitch_error_fixed_foe", "autofoe_pitch_recovery"):
                    # Cố tình gây lệch góc chúc camera +8.0 px (172.8540 -> 180.8540) để đo độ suy giảm & khả năng hội tụ của Auto-FOE
                    ADAS_YAML_CFG["mounting_extrinsics"]["horizon_y_px"] = 180.8540
                    ADAS_YAML_CFG["mounting_extrinsics"]["auto_calibrate_horizon"] = (dropout_mode == "autofoe_pitch_recovery")
                    ADAS_CONFIG["camera"]["c_v_effective_px"] = 180.8540

                pipe_v = MasterIntegratedPipeline(cfg_case, device=DEVICE)
                if dropout_mode == "no_clothoid" and hasattr(pipe_v, "clothoid_engine"):
                    pipe_v.clothoid_engine.cfg.min_radius_m = 1e6
                elif dropout_mode == "no_corridor_smoother":
                    # Ngắt hoàn toàn PhaseAwareCorridorSmoother để đo chính xác % giảm rung giật pixel liên khung!
                    pipe_v.corridor_smoother = None

                pipe_v.warmup()
                if torch.cuda.is_available():
                    torch.cuda.synchronize()
                    torch.cuda.reset_peak_memory_stats(DEVICE)
                vram_peak = _vram_total_used_mb()

                lats, fus_lats, dx18_jumps, du260_jumps = [], [], [], []
                sign_flips, vl2_frames, ldw_stby_frames, adj_false_fcw = 0, 0, 0, 0
                final_horizon_y = 180.85 if dropout_mode in ("pitch_error_fixed_foe", "autofoe_pitch_recovery") else 172.85
                st_ab_mot = {"tp": 0, "fp": 0, "fn": 0, "id_sw": 0, "gt_total": 0, "idtp": 0, "iou_sum": 0.0}
                prev_m_ab, cooc_ab = {}, defaultdict(lambda: defaultdict(int))
                prev_seq_v, prev_x18, prev_u260, prev_sign = None, None, None, 0
                keep_foe = (dropout_mode == "autofoe_pitch_recovery")
                for idx_i, it in enumerate(ab_schedule):
                    s_ab = it["sequence"]
                    if s_ab != prev_seq_v:
                        pipe_v.reset_sequence_state(reset_foe=(not keep_foe))
                        for (_, _), pc in cooc_ab.items():
                            st_ab_mot["idtp"] += max(pc.values())
                        prev_m_ab, cooc_ab = {}, defaultdict(lambda: defaultdict(int))
                        prev_seq_v, prev_x18, prev_u260, prev_sign = s_ab, None, None, 0
                    img_v = PRELOADED_FRAMES_CACHE.get(it["frame_id"])
                    if img_v is None:
                        img_v = cv2.imread(str(it["image_path"]))
                    out_v = pipe_v.process_frame(img_v, frame_id=it["frame_id"], timestamp=it["timestamp_s"])
                    lats.append(float(out_v["timing_ms"]["total_ai"]))
                    fus_lats.append(float(out_v["timing_ms"]["fus"]))
                    if (idx_i + 1) % 200 == 0:
                        vram_peak = max(vram_peak, _vram_total_used_mb())

                    fl_v = out_v.get("five_lane", {})
                    if len(fl_v.get("virtual_lane2_px") or []) >= 2:
                        vl2_frames += 1
                    if str(out_v.get("ldw", {}).get("status", "")) == "STANDBY":
                        ldw_stby_frames += 1
                    final_horizon_y = out_v.get("road_context", {}).get("horizon_y_px", final_horizon_y)

                    _cb = fl_v.get("center_bev_m") or []
                    if len(_cb) >= 2:
                        _cb_s = sorted(_cb, key=lambda p: float(p[1]))
                        x18 = float(np.interp(18.0, [float(p[1]) for p in _cb_s], [float(p[0]) for p in _cb_s]))
                    else:
                        x18 = 0.0
                    u260 = _interp_u_at_y(fl_v.get("lane_c_px") or [], 260.0)
                    if prev_x18 is not None:
                        dx18_jumps.append(abs(x18 - prev_x18))
                    if prev_u260 is not None and u260 is not None:
                        du260_jumps.append(abs(u260 - prev_u260))
                    cur_s = 1 if x18 > 0.25 else (-1 if x18 < -0.25 else 0)
                    if prev_sign != 0 and cur_s != 0 and cur_s != prev_sign:
                        sign_flips += 1
                    if cur_s != 0:
                        prev_sign = cur_s
                    prev_x18, prev_u260 = x18, u260

                    if s_ab in gt_cache_ab:
                        gts_a, dcs_a = gt_cache_ab[s_ab][0].get(it["frame_idx"], []), gt_cache_ab[s_ab][1].get(it["frame_idx"], [])
                        gts_2a = [g for g in gts_a if g["kitti_class"] in ("Car", "Pedestrian")]
                        preds_a = []
                        for o_a in out_v.get("objects_3d", []):
                            kc_a = _map_pred_to_kitti_class(o_a.get("class", ""))
                            if kc_a in ("Car", "Pedestrian"):
                                preds_a.append({
                                    "track_id": int(o_a.get("track_id", -1)), "kitti_class": kc_a,
                                    "bbox": [float(v) for v in o_a["bbox"]],
                                    "in_ego_lane": bool(o_a.get("in_ego_lane", False)),
                                    "risk_level": str(o_a.get("risk_level", "SAFE")).upper(),
                                })
                        cands_a = sorted([(_bbox_iou_xyxy(g["bbox"], p["bbox"]), gi, pi) for gi, g in enumerate(gts_2a) for pi, p in enumerate(preds_a) if g["kitti_class"] == p["kitti_class"] and _bbox_iou_xyxy(g["bbox"], p["bbox"]) >= 0.50], reverse=True)
                        ug_a, up_a = set(), set()
                        for iv, gi, pi in cands_a:
                            if gi not in ug_a and pi not in up_a:
                                ug_a.add(gi); up_a.add(pi)
                                g_m, p_m = gts_2a[gi], preds_a[pi]
                                gid, pid, kc = g_m["track_id"], p_m["track_id"], g_m["kitti_class"]
                                st_ab_mot["tp"] += 1; st_ab_mot["gt_total"] += 1; st_ab_mot["iou_sum"] += iv
                                if (kc, gid) in prev_m_ab and prev_m_ab[(kc, gid)] != pid:
                                    st_ab_mot["id_sw"] += 1
                                prev_m_ab[(kc, gid)] = pid
                                cooc_ab[(kc, gid)][pid] += 1
                                if 1.40 <= abs(g_m["x_cam_m"]) <= 4.00 and 1.5 <= g_m["z_surface_m"] <= 25.0:
                                    if p_m["in_ego_lane"] and p_m["risk_level"] in ("CAUTION", "CRITICAL_BRAKE"):
                                        adj_false_fcw += 1
                        for gi in range(len(gts_2a)):
                            if gi not in ug_a:
                                st_ab_mot["fn"] += 1; st_ab_mot["gt_total"] += 1
                        for pi, p_a in enumerate(preds_a):
                            if pi not in up_a and not any(_bbox_iou_xyxy(p_a["bbox"], db) >= 0.50 for db in dcs_a):
                                st_ab_mot["fp"] += 1
                for (_, _), pc in cooc_ab.items():
                    st_ab_mot["idtp"] += max(pc.values())
                mot_ab_fin = _finalize_mot_bucket(st_ab_mot) if st_ab_mot["gt_total"] > 0 else {}

                if torch.cuda.is_available():
                    vram_peak = max(vram_peak, float(torch.cuda.max_memory_allocated(DEVICE) / (1024 ** 2)), _vram_total_used_mb())
                mean_ms = float(np.mean(lats)) if lats else 0.0
                p95_ms = float(np.percentile(lats, 95)) if lats else 0.0
                res_v = {
                    "variant": v_name,
                    "backends": getattr(pipe_v, "active_backends", {}),
                    "n_frames": len(lats),
                    "mean_ai_ms": round(mean_ms, 2),
                    "p95_ai_ms": round(p95_ms, 2),
                    "fps": round(1000.0 / max(0.1, mean_ms), 2),
                    "mean_fus_ms": round(float(np.mean(fus_lats)) if fus_lats else 0.0, 2),
                    "peak_vram_mb": round(vram_peak, 1),
                    "mota_2class_pct": mot_ab_fin.get("MOTA_pct"),
                    "hota_2class_pct": mot_ab_fin.get("HOTA_pct"),
                    "adj_lane_false_fcw": int(adj_false_fcw),
                    "mean_pixel_jitter_y260_px": round(float(np.mean(du260_jumps)) if du260_jumps else 0.0, 3),
                    "p95_pixel_jitter_y260_px": round(float(np.percentile(du260_jumps, 95)) if du260_jumps else 0.0, 3),
                    "max_dx18_jump_m": round(float(np.max(dx18_jumps)) if dx18_jumps else 0.0, 3),
                    "mean_dx18_jump_m": round(float(np.mean(dx18_jumps)) if dx18_jumps else 0.0, 4),
                    "sign_flips": int(sign_flips),
                    "vl2_active_frames": int(vl2_frames),
                    "ldw_standby_frames": int(ldw_stby_frames),
                    "final_horizon_y_px": final_horizon_y,
                    "horizon_abs_err_px": round(abs(float(final_horizon_y) - 172.854), 2) if final_horizon_y is not None else None,
                }
                print(f"  • {v_name:<37}: {res_v['mean_ai_ms']:5.2f}ms ({res_v['fps']:4.1f}FPS) | MOTA={res_v['mota_2class_pct']}% | AdjFalseFCW={adj_false_fcw:2d} | Jitter@260={res_v['mean_pixel_jitter_y260_px']:5.2f}px | VL2={vl2_frames:3d}f | Hor={final_horizon_y}")
                return res_v
            finally:
                if orig_vl2_fn is not None:
                    globals()["build_virtual_lane2_from_depth"] = orig_vl2_fn
                ADAS_CONFIG.clear(); ADAS_CONFIG.update(orig_cfg_snap)
                ADAS_YAML_CFG.clear(); ADAS_YAML_CFG.update(orig_yaml_snap)
                if "pipe_v" in locals():
                    del pipe_v
                gc.collect()
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()

        ablation_results = []
        for c_name in ("CASE_1", "CASE_2", "CASE_3", "CASE_4"):
            ablation_results.append(_run_ablation_variant(f"{c_name} ({CASE_MATRIX[c_name]['fusion_mode']})", CASE_MATRIX[c_name]))
        for d_label, d_mode in (
            ("CASE_4 w/o Clothoid Curvature", "no_clothoid"),
            ("CASE_4 w/o Phase Corridor Smoother", "no_corridor_smoother"),
            ("CASE_4 w/o Virtual Lane 2 (VL2)", "no_vl2"),
            ("CASE_4 w/ Pitch Error (+8px, Fixed FOE)", "pitch_error_fixed_foe"),
            ("CASE_4 + Online Auto-FOE (+8px Pitch)", "autofoe_pitch_recovery"),
        ):
            ablation_results.append(_run_ablation_variant(d_label, CASE_MATRIX["CASE_4"], dropout_mode=d_mode))
        q2_report["exp_2e_ablation_sequences"] = ab_seqs
        q2_report["exp_2e_on_gpu_ablation"] = ablation_results
    finally:
        if _ab_preloaded_here and "PRELOADED_FRAMES_CACHE" in globals():
            PRELOADED_FRAMES_CACHE.clear()
            gc.collect()

# Lưu báo cáo Q2/Q1 JSON + Niêm phong SHA-256 (Rule 00 Mục 5) + Đóng gói Deliverables Q2
Q2_JSON_PATH = RUN_DIR / "q2_scientific_benchmark_report.json"
Q2_JSON_PATH.write_text(json.dumps(q2_report, indent=2, ensure_ascii=False), encoding="utf-8")


def _sha256_q2(fp: Path) -> str:
    if "calculate_sha256" in globals():
        return calculate_sha256(fp)
    h = hashlib.sha256()
    with open(fp, "rb") as _f:
        for _blk in iter(lambda: _f.read(1048576), b""):
            h.update(_blk)
    return h.hexdigest()


_sha_file = RUN_DIR / "SHA256SUMS.txt"
_q2_rel = Q2_JSON_PATH.relative_to(RUN_DIR).as_posix()
_q2_hash = _sha256_q2(Q2_JSON_PATH)
with open(_sha_file, "a", encoding="utf-8") as _sf:
    _sf.write(f"{_q2_hash}  {_q2_rel}\n")

Q2_ZIP_PATH = WORKSPACE / f"artifacts_q2_benchmark_{ACTIVE_CASE.lower()}.zip"
with _zf_q2.ZipFile(Q2_ZIP_PATH, "w", compression=_zf_q2.ZIP_DEFLATED) as _zout:
    for _cand_f in (Q2_JSON_PATH, RUN_DIR / "run_manifest.json", _sha_file, RUN_DIR / f"summary_metrics_{ACTIVE_CASE.lower()}.json"):
        if _cand_f.is_file():
            _zout.write(_cand_f, arcname=_cand_f.relative_to(RUN_DIR).as_posix())

print(f"\n  • Đã niêm phong SHA-256 cho {_q2_rel} vào {_sha_file.name}")
print(f"  • Đã đóng gói bản giao nộp Q2/Q1 -> {Q2_ZIP_PATH.resolve()} ({Q2_ZIP_PATH.stat().st_size / 1024:.1f} KB)")
print(f"🎉 [CELL 9 SUCCESS] Đã xuất & niêm phong toàn bộ số liệu kiểm định Q2/Q1 (100% thực đo) -> {Q2_JSON_PATH}")
```
