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
    # [v3.1 — Tham số Cộng hưởng 1+3 -> 2]
    # - obstacle_mask_max_z_m = 35.0m : Chỉ che mặt nạ thân xe & co ngót hành lang với vật cản cự ly gần.
    # - curb_elevation_thresh_m = 0.14m: Hạ từ 0.18m xuống 0.14m để chặn bó vỉa bê tông thấp (~12–15cm) tại KITTI đô thị (Seq 0000).
    # - intersection_width_thresh_m = 9.0m: Ngưỡng bề rộng mặt đường tự do phát hiện mở rộng giao lộ (ngã 3 / ngã 4).
    "synergy": {
        "obstacle_mask_max_z_m": 35.0,     # Ngưỡng chiều sâu khử nhiễu điểm neo & co ngót hành lang
        "curb_elevation_thresh_m": 0.14,   # Ngưỡng cao độ H_ground tách vỉa hè/bó vỉa thấp vs mặt đường phẳng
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
    ]
}

print("\n[CELL 2] Trạng thái 5 Datasets đầu vào cốt lõi:")
for ds_name, ds_cands in CORE_DATASETS_CHECK.items():
    found_dir = next((p for p in ds_cands if p.exists()), None)
    status = f"✅ SẴN SÀNG ({found_dir})" if found_dir else "ℹ️ CHƯA GẮN"
    print(f"  • {ds_name:<36}: {status}")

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
        self._load_model()

    def _load_model(self):
        pass


# ==============================================================================
# 1. PHÂN HỆ 1: PHÁT HIỆN VẬT THỂ (YOLOv10s) & BÁM VẾT (BYTETRACK PARETO 0.30)
# ==============================================================================
class DetectionTrackingAdapter(BaseSubsystemAdapter):
    """Adapter Phân hệ 1 (kế thừa Phân hệ 1):
    - Baseline (CASE_1): YOLOv10s COCO pretrained + ByteTrack mặc định.
    - Custom (CASE_2..4): YOLOv10s Fine-tuned BDD100K 10 lớp + ByteTrack track_low_thresh = 0.30.
    - Hỗ trợ reset_tracker() cô lập hoàn toàn trạng thái ID giữa các chuỗi KITTI Tracking.
    """
    BDD10_SET = {
        "pedestrian", "person", "rider", "car", "truck", "bus",
        "train", "motorcycle", "bicycle", "traffic light", "traffic sign"
    }
    VEHICLE_SET = {"car", "truck", "bus", "train", "motorcycle"}

    def _load_model(self):
        self.model = None
        self.tracker_cfg = "bytetrack.yaml"
        if not DRY_RUN:
            det_path = ACTIVE_MODEL_PATHS["det"]
            if not det_path.exists():
                raise FileNotFoundError(f"[DetAdapter LỖI] Không tìm thấy trọng số: {det_path}")
            from ultralytics import YOLO
            self.model = YOLO(str(det_path))
            if self.mode == "custom":
                pareto_yaml = WORKSPACE / "bytetrack_pareto_030.yaml"
                low_th = float(ADAS_CONFIG["tracking"].get("bytetrack_low_thresh", 0.30))
                pareto_yaml.write_text(
                    "tracker_type: bytetrack\n"
                    "track_high_thresh: 0.5\n"
                    f"track_low_thresh: {low_th}\n"
                    "new_track_thresh: 0.6\n"
                    "track_buffer: 30\n"
                    "match_thresh: 0.8\n"
                    "fuse_score: True\n",
                    encoding="utf-8"
                )
                self.tracker_cfg = str(pareto_yaml)
            print(f"  [DetAdapter] ✅ Nạp YOLOv10s ({self.mode}) từ {det_path.name} | Tracker: {Path(self.tracker_cfg).name}")
        else:
            print(f"  [DetAdapter] Chế độ DRY_RUN = True: Khởi tạo nhánh kiểm thử cú pháp.")

    def reset_tracker(self):
        """Xóa bộ đệm ByteTrack khi chuyển sequence (chống rò rỉ Track ID giữa 0000/0001/0002)."""
        if self.model is not None and hasattr(self.model, "predictor") and self.model.predictor is not None:
            if hasattr(self.model.predictor, "trackers"):
                for trk in self.model.predictor.trackers:
                    if hasattr(trk, "reset"):
                        trk.reset()
            self.model.predictor = None

    def infer(self, frame_bgr, frame_id):
        if torch.cuda.is_available():
            torch.cuda.synchronize()
        t0 = time.perf_counter()

        if DRY_RUN:
            h, w = frame_bgr.shape[:2]
            tracks = [
                {"track_id": 1, "class_id": 2, "class": "car", "bbox": [int(w*0.45), int(h*0.50), int(w*0.55), int(h*0.72)], "confidence": 0.93, "is_confirmed": True, "is_vehicle": True, "is_collision_target": True},
                {"track_id": 2, "class_id": 2, "class": "car", "bbox": [int(w*0.72), int(h*0.53), int(w*0.82), int(h*0.70)], "confidence": 0.87, "is_confirmed": True, "is_vehicle": True, "is_collision_target": True}
            ]
            dt_tot = (time.perf_counter() - t0) * 1000.0
            return tracks, dt_tot, dt_tot, 0.0

        if self.model is None:
            raise RuntimeError("[DetAdapter FAIL-FAST] Mô hình YOLOv10 chưa được nạp khi DRY_RUN = False!")

        tracks = []
        cfg_trk = ADAS_CONFIG["tracking"]
        results = self.model.track(
            source=frame_bgr,
            persist=True,
            tracker=self.tracker_cfg,
            imgsz=int(cfg_trk.get("imgsz", 640)),
            conf=float(cfg_trk.get("conf", 0.25)),
            iou=float(cfg_trk.get("iou", 0.45)),
            device=self.device,
            verbose=False
        )
        if results and len(results) > 0 and results[0].boxes is not None and len(results[0].boxes) > 0:
            boxes = results[0].boxes
            # Chuyển toàn bộ tensor kết quả sang CPU NumPy ĐÚNG 1 LẦN (tránh đồng bộ GPU-CPU từng hộp)
            xyxy_arr = boxes.xyxy.cpu().numpy().astype(int)
            conf_arr = boxes.conf.cpu().numpy()
            cls_arr = boxes.cls.cpu().numpy().astype(int)
            id_arr = boxes.id.cpu().numpy().astype(int) if boxes.id is not None else None
            for i in range(len(xyxy_arr)):
                cls_id = int(cls_arr[i])
                cls_name = self.model.names.get(cls_id, str(cls_id))
                cls_low = cls_name.lower()
                if cls_low in self.BDD10_SET:
                    trk_id = int(id_arr[i]) if id_arr is not None else (i + 1)
                    tracks.append({
                        "track_id": trk_id,
                        "class_id": cls_id,
                        "class": cls_name,
                        "bbox": xyxy_arr[i].tolist(),
                        "confidence": round(float(conf_arr[i]), 3),
                        "is_confirmed": True,
                        "is_vehicle": cls_low in self.VEHICLE_SET,
                        "is_collision_target": cls_low not in {"traffic light", "traffic sign"}
                    })

        if torch.cuda.is_available():
            torch.cuda.synchronize()
        total_ms = (time.perf_counter() - t0) * 1000.0

        dt_det = 0.0
        if results and len(results) > 0 and hasattr(results[0], "speed"):
            spd = results[0].speed
            dt_det = float(spd.get("preprocess", 0.0) + spd.get("inference", 0.0) + spd.get("postprocess", 0.0))
        if dt_det <= 0.0:
            dt_det = total_ms
        dt_byt = max(0.0, total_ms - dt_det)
        return tracks, total_ms, dt_det, dt_byt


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
            cleaned.append([float(np.clip(x_clamped, 0.0, 1.0)), y_next])
            dx_list.append(sign * lim_px)
        else:
            cleaned.append([float(np.clip(x_next, 0.0, 1.0)), y_next])
            dx_list.append(dx_px)

    var_dx = float(np.var(dx_list)) if dx_list else 0.0
    quality_score = float(num_violations * 5.0 + var_dx)

    if prev_pts and len(prev_pts) >= 4:
        prev_arr = np.array(prev_pts, dtype=np.float32)
        smoothed = []
        for p in cleaned:
            px, py = p[0], p[1]
            if prev_arr[0, 1] <= py <= prev_arr[-1, 1]:
                prev_x_interp = float(np.interp(py, prev_arr[:, 1], prev_arr[:, 0]))
                if abs(px - prev_x_interp) < 0.06:
                    px = alpha_temporal * px + (1.0 - alpha_temporal) * prev_x_interp
            smoothed.append([float(np.clip(px, 0.0, 1.0)), py])
        cleaned = smoothed

    # Làm mượt không gian 1D (cửa sổ 5 điểm bảo toàn 2 đầu mút) khử rung răng cưa trên vạch vật lý
    if len(cleaned) >= 5:
        xs = np.array([p[0] for p in cleaned], dtype=np.float32)
        kernel = np.array([0.15, 0.20, 0.30, 0.20, 0.15], dtype=np.float32)
        xs_pad = np.pad(xs, 2, mode="edge")
        xs_sm = np.convolve(xs_pad, kernel, mode="valid")
        xs_sm[0], xs_sm[-1] = xs[0], xs[-1]
        cleaned = [[float(np.clip(xs_sm[i], 0.0, 1.0)), cleaned[i][1]] for i in range(len(cleaned))]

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
    clamped_l, clamped_r = [], []
    for pl, pr in zip(lane_l, lane_r):
        xl, y = pl.x, pl.y
        xr = pr.x
        margin_px = (safe_margin_m / max(0.5, h_cam)) * max(5.0, y * float(img_h) - cv_eff) * ratio_m_to_px
        margin_norm = margin_px / float(img_w)
        for p_xmin, p_xmax, p_ymin, p_ymax in parked_left:
            if p_ymin <= y <= p_ymax:
                xl = max(xl, p_xmax + margin_norm)
        for p_xmin, p_xmax, p_ymin, p_ymax in parked_right:
            if p_ymin <= y <= p_ymax:
                xr = min(xr, p_xmin - margin_norm)
        if xr <= xl + 0.04:
            mid = (xl + xr) / 2.0
            xl, xr = max(0.0, mid - 0.025), min(1.0, mid + 0.025)
        clamped_l.append(LanePoint2D(x=float(np.clip(xl, 0.0, 1.0)), y=y))
        clamped_r.append(LanePoint2D(x=float(np.clip(xr, 0.0, 1.0)), y=y))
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
    """Nạp chuẩn 128 keys từ culane_res18.pth và kích hoạt Pure FP16 trên GPU."""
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
    if device.type == "cuda":
        model = model.half()
    model.eval()
    print(f"  [LaneAdapter] ✅ Nạp StandaloneUFLDv2 FP16 ({checkpoint_path.name} | Thiếu: {len(res.missing_keys)}, Thừa: {len(res.unexpected_keys)})")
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
    """Chọn vạch trái/phải xe chủ tối ưu từ từ điển 4 làn (ưu tiên 1, 2; dự phòng 0, 3)."""
    cu = float(ADAS_CONFIG["camera"]["c_u_px"])
    left_pts, right_pts = None, None
    min_span = 0.08

    if 1 in decoded_dict and len(decoded_dict[1]) >= 4:
        raw_l = [[float(np.clip(p[0] / float(img_w), 0.0, 1.0)), float(np.clip(p[1] / float(img_h), 0.0, 1.0))] for p in decoded_dict[1]]
        if (raw_l[-1][1] - raw_l[0][1]) >= min_span and (raw_l[-1][0] * img_w) <= (cu + 45.0):
            left_pts = raw_l

    if 2 in decoded_dict and len(decoded_dict[2]) >= 4:
        raw_r = [[float(np.clip(p[0] / float(img_w), 0.0, 1.0)), float(np.clip(p[1] / float(img_h), 0.0, 1.0))] for p in decoded_dict[2]]
        if (raw_r[-1][1] - raw_r[0][1]) >= min_span and (raw_r[-1][0] * img_w) >= (cu - 45.0):
            right_pts = raw_r

    if left_pts is None and 0 in decoded_dict and len(decoded_dict[0]) >= 4:
        raw_0 = [[float(np.clip(p[0] / float(img_w), 0.0, 1.0)), float(np.clip(p[1] / float(img_h), 0.0, 1.0))] for p in decoded_dict[0]]
        if (raw_0[-1][0] * img_w) >= (cu * 0.35) and (raw_0[-1][1] - raw_0[0][1]) >= min_span:
            left_pts = raw_0

    if right_pts is None and 3 in decoded_dict and len(decoded_dict[3]) >= 4:
        raw_3 = [[float(np.clip(p[0] / float(img_w), 0.0, 1.0)), float(np.clip(p[1] / float(img_h), 0.0, 1.0))] for p in decoded_dict[3]]
        if (raw_3[-1][0] * img_w) <= (img_w - cu * 0.15) and (raw_3[-1][1] - raw_3[0][1]) >= min_span:
            right_pts = raw_3

    return left_pts, right_pts


def _interp_and_extrapolate_lane_x(
    lane_arr, anchor_ys, img_w=CAMERA_IMG_W, img_h=CAMERA_IMG_H,
    curvature_kappa=0.0, is_intersection_open=False
):
    """[v3.2] Nội suy kết hợp ngoại suy hình học BEV cho vạch làn bị cụt (thay thế flat-clamp np.interp):
    - Trong khoảng [y_top, y_bot] có điểm thực: nội suy tuyến tính chuẩn trên tọa độ UFLDv2.
    - Phía trên điểm cụt (y < y_top, ví dụ qua vạch dừng ngã tư Seq 0002):
      Thay vì kẹp phẳng tọa độ X gây khúc gãy chữ S, chuyển đoạn trên cùng sang tọa độ mét BEV (Z, X)
      rồi ngoại suy mượt theo độ dốc tiếp tuyến kết hợp độ cong đường (curvature_kappa) trước khi chiếu ngược
      về tọa độ ảnh chuẩn hóa x_norm.
    """
    x_vec = np.interp(anchor_ys, lane_arr[:, 1], lane_arr[:, 0]).astype(np.float32)
    y_top = float(lane_arr[0, 1])
    above_mask = anchor_ys < y_top
    if not np.any(above_mask) or len(lane_arr) < 3:
        return x_vec

    cam = ADAS_CONFIG["camera"]
    cu = float(cam["c_u_px"])
    cv_eff = float(cam["c_v_effective_px"])
    f_u = max(1.0, float(cam["f_u_px"]))
    f_v = max(1.0, float(cam["f_v_px"]))
    h_cam = float(cam["h_cam_m"])

    # Lấy tối đa 6 điểm trên cùng của vạch để ước lượng tiếp tuyến BEV (Z_m, X_m) ổn định
    n_seg = min(6, len(lane_arr))
    seg = lane_arr[:n_seg]
    dy_seg = np.maximum(5.0, seg[:, 1] * float(img_h) - cv_eff)
    z_seg = (f_v * h_cam) / dy_seg
    x_seg = ((seg[:, 0] * float(img_w) - cu) * z_seg) / f_u

    # Ước lượng độ dốc tiếp tuyến dX/dZ đoạn trên cùng và khống chế biên vật lý (<= 0.35 rad)
    dz_span = float(z_seg[0] - z_seg[-1])
    if abs(dz_span) > 0.5:
        slope_top = float(np.clip((x_seg[0] - x_seg[-1]) / dz_span, -0.35, 0.35))
    else:
        slope_top = 0.0
    # Tại ngã tư mở rộng, giảm bớt độ lệch tiếp tuyến cục bộ để hành lang đi qua giao lộ tự nhiên
    if is_intersection_open:
        slope_top *= 0.45

    z_top = float(z_seg[0])
    x_top = float(x_seg[0])
    kappa_eff = float(np.clip(curvature_kappa, -0.055, 0.055))

    y_above = anchor_ys[above_mask]
    dy_above = np.maximum(5.0, y_above * float(img_h) - cv_eff)
    z_above = (f_v * h_cam) / dy_above
    dz = np.maximum(0.0, z_above - z_top)
    x_bev_extrap = x_top + slope_top * dz + 0.5 * kappa_eff * (dz ** 2)
    u_extrap = (cu + (f_u * x_bev_extrap) / np.maximum(1.0, z_above)) / float(img_w)
    x_vec[above_mask] = np.clip(u_extrap, 0.0, 1.0)
    return x_vec


def build_five_lane_system(
    lane1_pts, lane2_pts, w_road_m, history_queue, objects_3d=None,
    img_w=CAMERA_IMG_W, img_h=CAMERA_IMG_H, lead_guide_x_norm=None,
    is_intersection_open=False, enable_clamp_3d=True, curvature_info=None
):
    """Kế thừa nguyên bản Hệ 5 Làn (v2.1 perspective_ratio) của Phân hệ 2 + tích hợp 1+3 -> 2 (v3.2):
    - Lane 1 & Lane 2: Vạch vật lý thực tế (không sinh ảo khi thiếu).
    - Lane C: Tim hành lang an toàn 53 hàng neo (ngoại suy BEV chống bẻ cong chữ S khi vạch cụt,
      uốn cong theo bán kính cong/điểm ôm cua & 3D FreeSpace khi thiếu vạch tại ngã 3/ngã tư).
    - Lane L & Lane R: Biên an toàn thân xe 2.20m + co ngót 3D theo xe đỗ lề đường.
    - Phán quyết LDW theo ISO 17361:2019 (ức chế cảnh báo STANDBY khi mất vạch hoặc giao lộ)."""
    cam = ADAS_CONFIG["camera"]
    cu = float(cam["c_u_px"])
    cu_norm = cu / float(img_w)
    cv_eff = float(cam["c_v_effective_px"])
    f_u = max(1.0, float(cam["f_u_px"]))
    f_v = max(1.0, float(cam["f_v_px"]))
    h_cam = float(cam["h_cam_m"])
    dy_hood = max(5.0, float(img_h) - cv_eff)
    ratio_px_to_m = f_v / f_u
    ratio_m_to_px = f_u / f_v
    w_safe_m = 2.20

    curv = curvature_info or {}
    kappa_ema = float(curv.get("kappa_ema", 0.0))
    heading_ema = float(curv.get("heading_ema", 0.0))

    # [v3.2] Nội suy + Ngoại suy hình học BEV (xóa bỏ flat-clamp np.interp gây bẻ cong chữ S tại ngã tư)
    l1_arr = np.asarray(sorted(lane1_pts, key=lambda p: p[1]), dtype=np.float32) if lane1_pts else None
    l2_arr = np.asarray(sorted(lane2_pts, key=lambda p: p[1]), dtype=np.float32) if lane2_pts else None
    l1_span = float(l1_arr[-1, 1] - l1_arr[0, 1]) if l1_arr is not None and len(l1_arr) >= 2 else 0.0
    l2_span = float(l2_arr[-1, 1] - l2_arr[0, 1]) if l2_arr is not None and len(l2_arr) >= 2 else 0.0
    lane_span_max = max(l1_span, l2_span)

    l1_x_vec = _interp_and_extrapolate_lane_x(
        l1_arr, GROUND_ROW_ANCHORS_Y, img_w=img_w, img_h=img_h,
        curvature_kappa=kappa_ema, is_intersection_open=is_intersection_open
    ) if l1_arr is not None else None
    l2_x_vec = _interp_and_extrapolate_lane_x(
        l2_arr, GROUND_ROW_ANCHORS_Y, img_w=img_w, img_h=img_h,
        curvature_kappa=kappa_ema, is_intersection_open=is_intersection_open
    ) if l2_arr is not None else None

    meas_d = None
    if l1_x_vec is not None and l2_x_vec is not None:
        c_road = 0.5 * (float(l1_x_vec[-1]) + float(l2_x_vec[-1]))
        meas_d = float(-(c_road - cu_norm) * float(img_w) * (h_cam / dy_hood) * ratio_px_to_m)
    elif l1_x_vec is not None:
        w_px_hood = (w_road_m / h_cam) * dy_hood * ratio_m_to_px
        c_road = float(l1_x_vec[-1]) + (w_px_hood / 2.0) / float(img_w)
        meas_d = float(-(c_road - cu_norm) * float(img_w) * (h_cam / dy_hood) * ratio_px_to_m)
    elif l2_x_vec is not None:
        w_px_hood = (w_road_m / h_cam) * dy_hood * ratio_m_to_px
        c_road = float(l2_x_vec[-1]) - (w_px_hood / 2.0) / float(img_w)
        meas_d = float(-(c_road - cu_norm) * float(img_w) * (h_cam / dy_hood) * ratio_px_to_m)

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

    dy_vec = np.maximum(5.0, GROUND_ROW_ANCHORS_Y * float(img_h) - cv_eff)
    z_vec = (f_v * h_cam) / dy_vec
    z_near = float(z_vec[-1])
    w_half_vec = ((w_road_m / h_cam) * dy_vec * ratio_m_to_px / 2.0) / float(img_w)
    if l1_x_vec is not None and l2_x_vec is not None:
        x_road_vec = 0.5 * (l1_x_vec + l2_x_vec)
    elif l1_x_vec is not None:
        x_road_vec = l1_x_vec + w_half_vec
    elif l2_x_vec is not None:
        x_road_vec = l2_x_vec - w_half_vec
    elif abs(kappa_ema) >= 0.0015 or abs(heading_ema) >= 0.025:
        # [v3.2] Quỹ đạo uốn cong thực địa theo bán kính cong & điểm ôm cua (đường thiếu vạch, ngã 3, ngã 4)
        dz_vec = np.maximum(0.0, z_vec - z_near)
        x_bev_vec = (-d_stable) + heading_ema * dz_vec + 0.5 * kappa_ema * (dz_vec ** 2)
        x_road_vec = np.clip((cu + (f_u * x_bev_vec) / np.maximum(1.0, z_vec)) / float(img_w), 0.0, 1.0)
        if (not is_intersection_open) and (lead_guide_x_norm is not None):
            alpha_far = np.clip((1.0 - GROUND_ROW_ANCHORS_Y) / max(0.05, 1.0 - float(GROUND_ROW_ANCHORS_Y[0])), 0.0, 1.0)
            lead_curve = cu_norm + (lead_guide_x_norm - cu_norm) * (alpha_far ** 1.2) * 0.65
            x_road_vec = 0.70 * x_road_vec + 0.30 * lead_curve
    elif (not is_intersection_open) and (lead_guide_x_norm is not None):
        alpha_far = np.clip((1.0 - GROUND_ROW_ANCHORS_Y) / max(0.05, 1.0 - float(GROUND_ROW_ANCHORS_Y[0])), 0.0, 1.0)
        x_road_vec = cu_norm + (lead_guide_x_norm - cu_norm) * (alpha_far ** 1.2) * 0.65
    else:
        offset_px_vec = ratio_m_to_px * (d_stable / max(0.5, h_cam)) * dy_vec
        x_road_vec = (cu - offset_px_vec) / float(img_w)

    d_ref_hood = float(np.median(cu_norm - x_road_vec[-5:])) if len(x_road_vec) >= 1 else 0.0
    w_real_hood = abs(float(l2_x_vec[-1]) - float(l1_x_vec[-1])) if (l1_x_vec is not None and l2_x_vec is not None) else None
    if w_real_hood is not None and w_real_hood <= 0.05:
        w_real_hood = None

    if w_real_hood is not None and l1_x_vec is not None and l2_x_vec is not None:
        sc_vec = np.clip(np.abs(l2_x_vec - l1_x_vec) / w_real_hood, 0.0, 1.0)
    else:
        sc_vec = np.clip((dy_vec / dy_hood) ** 1.15, 0.0, 1.0)

    x_c_vec = np.clip(x_road_vec + d_ref_hood * sc_vec, 0.0, 1.0)
    center_pts = [[float(xc), float(ya)] for xc, ya in zip(x_c_vec, GROUND_ROW_ANCHORS_Y)]

    hw_safe_vec = (((w_safe_m / h_cam) * dy_vec * ratio_m_to_px) / 2.0) / float(img_w)
    xl_vec = np.clip(x_c_vec - hw_safe_vec, 0.0, 1.0)
    xr_vec = np.clip(x_c_vec + hw_safe_vec, 0.0, 1.0)
    lane_l_raw = [LanePoint2D(x=float(xl), y=float(ya)) for xl, ya in zip(xl_vec, GROUND_ROW_ANCHORS_Y)]
    lane_r_raw = [LanePoint2D(x=float(xr), y=float(ya)) for xr, ya in zip(xr_vec, GROUND_ROW_ANCHORS_Y)]

    if enable_clamp_3d and objects_3d:
        max_z = float(ADAS_CONFIG["synergy"].get("obstacle_mask_max_z_m", 35.0))
        lane_l, lane_r, is_narrow = clamp_safety_corridor_with_parked_obstacles(
            lane_l_raw, lane_r_raw, objects_3d, img_w=img_w, img_h=img_h, max_z_m=max_z
        )
    else:
        lane_l, lane_r, is_narrow = lane_l_raw, lane_r_raw, False

    if (lane1_pts is None and lane2_pts is None) or is_intersection_open:
        ldw_status_str = "STANDBY"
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
        "lane_c_px": [[int(p[0] * img_w), int(p[1] * img_h)] for p in center_pts],
        "lane_l_px": to_px(lane_l),
        "lane_r_px": to_px(lane_r),
        "is_narrow_street": is_narrow,
        "is_intersection_open": is_intersection_open,
        "w_road_m": round(float(w_road_m), 2),
        "lane_span_max": round(float(lane_span_max), 3),
        "ldw": {
            "lateral_offset_meters": round(float(d_stable), 3),
            "alert": bool(ldw_alert),
            "status": ldw_status_str
        }
    }


class LaneDetectionAdapter(BaseSubsystemAdapter):
    """Adapter Phân hệ 2 duy nhất (đã loại bỏ hoàn toàn bản polyfit cũ trùng lặp):
    - Chỉ đảm nhiệm suy luận GPU StandaloneUFLDv2 FP16 và giải mã Từ điển 4 làn {0, 1, 2, 3}."""
    def _load_model(self):
        self.lane_model = None
        self._is_fp16 = str(self.device).startswith("cuda") and torch.cuda.is_available()
        dtype_c = torch.float16 if self._is_fp16 else torch.float32
        self._mean = torch.tensor([0.485, 0.456, 0.406], device=self.device, dtype=dtype_c).view(1, 3, 1, 1)
        self._std = torch.tensor([0.229, 0.224, 0.225], device=self.device, dtype=dtype_c).view(1, 3, 1, 1)
        if not DRY_RUN:
            self.lane_model = load_ufld_model(ACTIVE_MODEL_PATHS["lane"], torch.device(self.device))
        else:
            print("  [LaneAdapter] Chế độ DRY_RUN = True: Khởi tạo nhánh kiểm thử cú pháp.")

    def infer_raw_dict(self, frame_bgr):
        if torch.cuda.is_available():
            torch.cuda.synchronize()
        t0 = time.perf_counter()
        h, w = frame_bgr.shape[:2]
        y_cutoff = float(ADAS_CONFIG["image"].get("ground_horizon_cutoff_y_px", 215.0))
        crop_top = int(ADAS_CONFIG["image"].get("crop_top_y_px", int(h * 0.4)))

        if DRY_RUN:
            ys = np.linspace(y_cutoff, h - 1, 25)
            decoded = {
                1: [[float(w * 0.44 - w * 0.22 * (y - y_cutoff) / max(1.0, h - y_cutoff)), float(y)] for y in ys],
                2: [[float(w * 0.56 + w * 0.22 * (y - y_cutoff) / max(1.0, h - y_cutoff)), float(y)] for y in ys]
            }
            return decoded, (time.perf_counter() - t0) * 1000.0

        # Chuyển vùng crop gốc (225x1242) lên GPU rồi đảo BGR->RGB & resize (320x1600) ngay trên GPU
        crop_img = frame_bgr[crop_top:, :]
        dtype_c = torch.float16 if self._is_fp16 else torch.float32
        t_crop = torch.from_numpy(crop_img).to(self.device, non_blocking=True)
        t_rgb = t_crop[..., [2, 1, 0]].permute(2, 0, 1).unsqueeze(0).to(dtype_c)
        t_resized = nn.functional.interpolate(t_rgb, size=(320, 1600), mode="bilinear", align_corners=False)
        tensor_in = (t_resized / 255.0 - self._mean) / self._std

        with torch.no_grad():
            preds = self.lane_model(tensor_in)
        decoded = decode_ufld_predictions_dict(preds, W_orig=w, H_orig=h, exist_thresh=0.50, y_cutoff=y_cutoff)

        if torch.cuda.is_available():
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
        self.kalman_trackers = {}
        self.area_ema = {}
        self.area_history = {}
        self.theil_history = {}
        self.last_depth_map = None

        if not DRY_RUN:
            depth_path = ACTIVE_MODEL_PATHS["depth"]
            if not depth_path.exists():
                raise FileNotFoundError(f"[DepthAdapter FAIL-FAST] Không tìm thấy checkpoint: {depth_path}")
            from depth_anything_v2.dpt import DepthAnythingV2
            cfg_vits = {"encoder": "vits", "features": 64, "out_channels": [48, 96, 192, 384], "max_depth": 80.0}
            self.depth_model = DepthAnythingV2(**cfg_vits)
            self.depth_model.load_state_dict(torch.load(str(depth_path), map_location="cpu"))
            use_fp16 = str(self.device).startswith("cuda") and torch.cuda.is_available()
            self.depth_model = self.depth_model.to(device=self.device, dtype=torch.float16 if use_fp16 else torch.float32).eval()
            print(f"  [DepthAdapter] ✅ Nạp DepthAnythingV2 ViT-S ({self.mode} | Pure FP16={use_fp16}) từ {depth_path.name}")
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
                return round(float(cur_ema / max(1.0, d_a / dt_a)), 1)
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
        if torch.cuda.is_available():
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

        # 1. Tiền xử lý 518px GPU Pure FP16 (cache mean/std, bỏ nội suy 465K pixel thừa)
        scale = 518.0 / max(h, w)
        new_w, new_h = 518, max(14, int(round(h * scale / 14.0)) * 14)
        resized = cv2.resize(frame_bgr, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
        rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
        use_fp16 = str(self.device).startswith("cuda") and torch.cuda.is_available()
        dtype_calc = torch.float16 if use_fp16 else torch.float32
        if not hasattr(self, "_mean_gpu"):
            self._mean_gpu = torch.tensor([0.485, 0.456, 0.406], device=self.device, dtype=dtype_calc).view(1, 3, 1, 1)
            self._std_gpu = torch.tensor([0.229, 0.224, 0.225], device=self.device, dtype=dtype_calc).view(1, 3, 1, 1)

        tensor_in = torch.from_numpy(rgb).permute(2, 0, 1).unsqueeze(0).to(self.device, non_blocking=True).to(dtype_calc)
        tensor_in = (tensor_in / 255.0 - self._mean_gpu) / self._std_gpu

        with torch.no_grad():
            d_pred = self.depth_model(tensor_in)
            if d_pred.ndim == 4:
                d_pred = d_pred[0, 0]
            elif d_pred.ndim == 3:
                d_pred = d_pred[0]

        # Chuyển bản đồ độ sâu gọn (154 x 518 — nhẹ hơn 6 lần so với full-res) sang CPU ĐÚNG 1 LẦN
        d_compact = d_pred.float().cpu().numpy()
        self.last_depth_map = d_compact

        if torch.cuda.is_available():
            torch.cuda.synchronize()
        t_dep_end = time.perf_counter()
        dt_depth = (t_dep_end - t0) * 1000.0

        # 2. Trích xuất ROI 4 phía trực tiếp trên bản đồ độ sâu gọn (Zero GPU sync) & Tính TTC
        t_ttc0 = time.perf_counter()
        dh, dw = d_compact.shape[:2]
        sx, sy = dw / float(w), dh / float(h)
        cal = ADAS_CONFIG["depth_calibration"]
        cam = ADAS_CONFIG["camera"]
        alpha_cal = float(cal["lidar_alpha"]) if self.mode == "custom" else 1.0
        beta_cal = float(cal["lidar_beta"]) if self.mode == "custom" else 0.0
        rx, rt, rb = float(cal["roi_inset_x"]), float(cal["roi_inset_top"]), float(cal["roi_inset_bottom"])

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

print("🎉 [CELL 3 SUCCESS] Đã khởi tạo sạch 3 Adapter kế thừa nguyên bản (Zero Duplicate Code)!")
```

---

### CELL 4: Bộ Phân Tích Hình Học Đường Bộ (`1+3 -> 2`) & Bộ Điều Phối Hợp Nhất (`MasterIntegratedPipeline`)
```python
# ==============================================================================
# CELL 4: BỘ PHÂN TÍCH HÌNH HỌC ĐƯỜNG BỘ (1+3 -> 2) & MASTER INTEGRATED PIPELINE
# ==============================================================================
print("=" * 90)
print("🔗 [CELL 4] XÂY DỰNG BỘ PHÂN TÍCH MẶT ĐƯỜNG 3D (1+3 -> 2) & MASTER INTEGRATED PIPELINE")
print("=" * 90)


class ObjectMaskedRoadGeometryAnalyzer:
    """Bộ phân tích cấu trúc hình học đường bộ từ BBox (Phân hệ 1) + Depth Map gọn (Phân hệ 3) -> hỗ trợ Phân hệ 2:
    1. Che mặt nạ BBox vật thể (Object Depth Masking) trên không gian depth_map gọn (154x518 theo tỉ lệ sx, sy).
    2. [v3.1] Tự hiệu chuẩn góc chúi camera (Pitch Self-Calibration): tính cao độ tham chiếu mặt đường ngay trước
       mũi xe h_ref = median(near_patch) rồi trừ bù trước khi tách Mặt đường phẳng vs Vỉa hè/Bó vỉa thấp.
    3. [v3.2] Ngưỡng cao độ thích nghi theo cự ly tol(Z) = curb_thresh + 0.008*Z + Đóng hình thái học ngang 1D
       (MORPH_CLOSE 7x1) + Chốt trễ thời gian (Temporal Hysteresis) cho is_intersection_open -> triệt tiêu lỗi
       FreeSpace sụp về 0.1m khi xe dừng chờ đèn đỏ ở ngã 4 (Seq 0002) hoặc vào ngã 3 (Seq 0001).
    4. [v3.2] Quét phát hiện tường / rào chắn cứng 3D chặn ngang hành lang xe (H_ground > 0.45m, loại trừ xe động)
       để cắt cụt đỉnh hành lang Lane L / C / R ngay tại chân tường y_wall (chống vẽ xuyên tường ngã 3 chữ T).
    5. [v3.2] Trích xuất quỹ đạo tâm vùng mặt đường phẳng 3D (drivable_center_pts_norm) cung cấp cho bộ ước lượng
       điểm ôm cua & bán kính cong khi mất hoàn toàn vạch sơn.
    """
    def __init__(self, inter_hold_frames=10, inter_release_thresh_m=6.5):
        self.inter_hold_frames = int(inter_hold_frames)
        self.inter_release_thresh_m = float(inter_release_thresh_m)
        self._morph_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (7, 1))
        self.reset()

    def reset(self):
        self._inter_latch = 0
        self._ema_wall_y_orig = None
        self._wall_confirm_count = 0

    def analyze(self, depth_map, objects_3d, img_w=CAMERA_IMG_W, img_h=CAMERA_IMG_H):
        if depth_map is None or depth_map.size == 0:
            return {
                "h_ground_roi": None,
                "obj_mask": None,
                "free_space_width_m": float(ADAS_CONFIG["infrastructure"]["standard_lane_width_m"]),
                "is_intersection_open": False,
                "barrier_top_y_norm": None,
                "drivable_center_pts_norm": []
            }

        cam = ADAS_CONFIG["camera"]
        syn = ADAS_CONFIG["synergy"]
        h_cam = float(cam["h_cam_m"])
        f_v = max(1.0, float(cam["f_v_px"]))
        f_u = max(1.0, float(cam["f_u_px"]))
        c_v = float(cam["c_v_px"])
        curb_thresh = float(syn.get("curb_elevation_thresh_m", 0.14))
        inter_thresh = max(9.5, float(syn.get("intersection_width_thresh_m", 9.0)))
        max_z_mask = float(syn.get("obstacle_mask_max_z_m", 35.0))

        dh, dw = depth_map.shape[:2]
        sx, sy = dw / float(img_w), dh / float(img_h)
        y_start_orig = float(ADAS_CONFIG["image"].get("ground_horizon_cutoff_y_px", int(img_h * 0.57)))
        y_start = max(0, min(dh - 1, int(y_start_orig * sy)))

        # 1. Tạo mặt nạ BBox vật thể ở cự ly gần trên không gian depth_map gọn (154 x 518)
        obj_mask = np.zeros((dh, dw), dtype=bool)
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

        # 2. Tính ma trận cao độ H_ground(u, v) có tự hiệu chuẩn góc chúi (pitch) & ngưỡng thích nghi theo cự ly Z
        yy_orig = (np.arange(y_start, dh, dtype=np.float32) / max(1e-6, sy))[:, None]
        z_roi = depth_map[y_start:dh, :].astype(np.float32)
        h_ground_raw = h_cam - ((yy_orig - c_v) * z_roi) / f_v
        mid_u = min(dw - 1, max(0, int(float(cam["c_u_px"]) * sx)))
        m_lo, m_hi = max(0, mid_u - 15), min(dw, mid_u + 16)
        near_patch = h_ground_raw[-max(4, int(dh * 0.08)):, m_lo:m_hi]
        h_ref = float(np.median(near_patch)) if near_patch.size > 0 else 0.0
        h_ref_clamped = float(np.clip(h_ref, -0.35, 0.35))
        h_ground_roi = h_ground_raw - h_ref_clamped

        # [v3.2.2] Khôi phục ngưỡng thích nghi 0.008*Z giữ vững FreeSpace & INTERSECTION tại ngã 4 (Seq 0002)
        tol_roi = curb_thresh + 0.008 * np.clip(z_roi, 0.0, 55.0)
        obj_roi = obj_mask[y_start:dh, :]
        drivable_raw = (np.abs(h_ground_roi) <= tol_roi) & (~obj_roi) & (z_roi <= 55.0)
        drivable_closed = cv2.morphologyEx(drivable_raw.astype(np.uint8), cv2.MORPH_CLOSE, self._morph_kernel).astype(bool)
        drivable_roi = drivable_closed & (~obj_roi)

        # 3. [v3.2.2] Quét tường / rào chắn đứng 3D vector hóa 2D (tốc độ < 0.2ms, 0% cắt giả mặt đường trống):
        #    - Bỏ hoàn toàn phép đẩy xuống y_foot_pinhole (từng kéo tụt điểm cắt từ tòa nhà chân trời y=220px xuống y=289px trên Seq 0000).
        #    - Chỉ hạ chân tường từng hàng theo thực tế cho tới hàng mặt đường phẳng drivable_roi đầu tiên,
        #      và yêu cầu chân tường nằm rõ dưới đường chân trời (> y_start_orig + 12px).
        strip_half = max(12, int(dw * 0.045))
        s_lo, s_hi = max(0, mid_u - strip_half), min(dw, mid_u + strip_half + 1)
        h_roi_rows = h_ground_roi.shape[0]
        raw_wall_y_orig = None

        if h_roi_rows >= 8:
            non_obj_2d = ~obj_roi[:, s_lo:s_hi]
            h_strip_2d = h_ground_roi[:, s_lo:s_hi]
            z_strip_2d = z_roi[:, s_lo:s_hi]
            driv_strip_2d = drivable_roi[:, s_lo:s_hi]
            valid_cnt = np.sum(non_obj_2d, axis=1)
            min_valid = max(6, strip_half // 2)

            dz_rel_2d = np.ones_like(z_strip_2d, dtype=np.float32)
            dz_rel_2d[4:, :] = np.abs(z_strip_2d[4:, :] - z_strip_2d[:-4, :]) / np.maximum(1.0, z_strip_2d[4:, :])

            is_vert_px = non_obj_2d & (h_strip_2d > 0.55) & (z_strip_2d <= 28.0) & (dz_rel_2d < 0.055)
            vert_ratio = np.sum(is_vert_px, axis=1) / np.maximum(1, valid_cnt)
            wall_rows_mask = (valid_cnt >= min_valid) & (vert_ratio >= 0.60)
            row_is_drivable = np.mean(driv_strip_2d, axis=1) >= 0.50

            # Tìm đoạn tường đứng liên tục >= 3 hàng gần xe nhất, rồi dò xuống đúng ranh giới tiếp xúc mặt đường
            consec = 0
            for r in range(h_roi_rows - 1, 3, -1):
                if wall_rows_mask[r]:
                    consec += 1
                    if consec >= 3:
                        r_foot = min(h_roi_rows - 1, r + 2)
                        while r_foot + 1 < h_roi_rows and (not row_is_drivable[r_foot + 1]):
                            r_foot += 1
                        raw_wall_y_orig = float((y_start + r_foot) / max(1e-6, sy))
                        break
                else:
                    consec = 0

        if raw_wall_y_orig is not None and raw_wall_y_orig > (y_start_orig + 12.0):
            self._wall_confirm_count = min(5, self._wall_confirm_count + 1)
            if self._ema_wall_y_orig is None:
                self._ema_wall_y_orig = raw_wall_y_orig
            else:
                self._ema_wall_y_orig = 0.40 * raw_wall_y_orig + 0.60 * self._ema_wall_y_orig
        else:
            self._wall_confirm_count = max(0, self._wall_confirm_count - 1)
            if self._wall_confirm_count == 0:
                self._ema_wall_y_orig = None

        barrier_top_y_norm = None
        if self._wall_confirm_count >= 2 and self._ema_wall_y_orig is not None:
            barrier_top_y_norm = float(np.clip(self._ema_wall_y_orig / float(img_h), y_start_orig / float(img_h), 0.90))

        # 4. Đo bề rộng không gian tự do (FreeSpace) + trích xuất tâm mặt đường 3D (vector hóa bước nhảy 3 hàng)
        r_lo = max(0, int(dh * 0.65) - y_start)
        r_hi = max(r_lo + 1, int(dh * 0.85) - y_start)
        widths_m = []
        drivable_center_pts_norm = []
        r_top_scan = 0
        if barrier_top_y_norm is not None:
            r_top_scan = max(0, min(h_roi_rows - 1, int(barrier_top_y_norm * float(img_h) * sy) - y_start))

        for row_idx in range(r_top_scan, h_roi_rows, 3):
            row_mask = drivable_roi[row_idx]
            center_valid = np.nonzero(row_mask[m_lo:m_hi])[0]
            if center_valid.size == 0:
                continue
            seed_u = int(m_lo + center_valid[len(center_valid) // 2])
            blocked_left = np.nonzero(~row_mask[:seed_u])[0]
            left_u = int(blocked_left[-1] + 1) if blocked_left.size > 0 else 0
            blocked_right = np.nonzero(~row_mask[seed_u + 1:])[0]
            right_u = int(seed_u + 1 + blocked_right[0] - 1) if blocked_right.size > 0 else (dw - 1)
            if right_u <= left_u + 4:
                continue
            z_mean_row = float(np.mean(z_roi[row_idx, left_u:right_u + 1:4]))
            w_row_m = (((right_u - left_u) / max(1e-6, sx)) * z_mean_row) / f_u
            if r_lo <= row_idx < r_hi:
                widths_m.append(w_row_m)
            # Chỉ lấy tâm hành lang 3D trên các đoạn đường có bề rộng hợp lý (<= 9.5m, tránh sân rộng bên lề kéo lệch)
            if w_row_m <= 9.5:
                u_mid_norm = float(np.clip((0.5 * (left_u + right_u)) / float(dw), 0.0, 1.0))
                y_mid_norm = float(np.clip((y_start + row_idx) / float(dh), 0.0, 1.0))
                drivable_center_pts_norm.append([u_mid_norm, y_mid_norm])

        free_w_m = float(np.median(widths_m)) if widths_m else float(ADAS_CONFIG["infrastructure"]["standard_lane_width_m"])

        # [v3.2.1] Chốt trễ thời gian (Temporal Hysteresis) gọn 6 frame giữ ổn định ngã 4, không bám dai phố hẹp
        if free_w_m >= inter_thresh:
            self._inter_latch = self.inter_hold_frames
            is_intersection_open = True
        elif self._inter_latch > 0:
            if free_w_m >= self.inter_release_thresh_m:
                self._inter_latch = max(self._inter_latch, self.inter_hold_frames // 2)
            else:
                self._inter_latch -= 1
            is_intersection_open = self._inter_latch > 0
        else:
            is_intersection_open = False

        return {
            "y_start": y_start,
            "sx": sx,
            "sy": sy,
            "h_ground_roi": h_ground_roi,
            "obj_mask": obj_mask,
            "curb_thresh": curb_thresh,
            "free_space_width_m": round(free_w_m, 2),
            "is_intersection_open": is_intersection_open,
            "barrier_top_y_norm": barrier_top_y_norm,
            "drivable_center_pts_norm": drivable_center_pts_norm
        }

    def filter_raw_lanes_with_3d(self, raw_lanes_dict, road_geom):
        """Khử nhiễu điểm neo UFLDv2 trước khi làm mượt (1+3 -> 2):
        - Loại bỏ điểm neo rơi vào thân xe gần (obj_mask == True).
        - [v3.2] Loại bỏ điểm neo rơi lên vỉa hè/mép bó vỉa hè bằng kiểm tra lân cận ngang 5px (H_ground > curb_thresh),
          giữ nguyên điểm thuộc bóng râm trên mặt đường phẳng."""
        if not raw_lanes_dict or road_geom.get("h_ground_roi") is None:
            return raw_lanes_dict

        y_start = int(road_geom["y_start"])
        sx = float(road_geom.get("sx", 1.0))
        sy = float(road_geom.get("sy", 1.0))
        h_ground_roi = road_geom["h_ground_roi"]
        obj_mask = road_geom["obj_mask"]
        curb_thresh = float(road_geom["curb_thresh"])
        h_roi, w_roi = h_ground_roi.shape[:2]

        filtered = {}
        for lane_idx, pts in raw_lanes_dict.items():
            clean_pts = []
            for pt in pts:
                px, py = int(round(pt[0] * sx)), int(round(pt[1] * sy))
                if 0 <= px < w_roi and y_start <= py < (y_start + h_roi):
                    if obj_mask[py, px]:
                        continue
                    r_rel = py - y_start
                    u_lo, u_hi = max(0, px - 2), min(w_roi, px + 3)
                    if float(np.max(h_ground_roi[r_rel, u_lo:u_hi])) > curb_thresh:
                        continue
                    clean_pts.append(pt)
            if len(clean_pts) >= 4:
                filtered[lane_idx] = clean_pts
        return filtered


class RoadCurvatureEstimator:
    """[v3.2] Bộ ước lượng điểm ôm cua (Curve Apex), hướng cua & bán kính cong R (m) trong hệ tọa độ mét BEV:
    - Phân cấp 3 nguồn tín hiệu hình học thực địa (không hardcode kịch bản):
      1. Ưu tiên cao nhất: Vạch làn vật lý (Lane 1 / Lane 2) đã qua làm sạch.
      2. Dự phòng khi thiếu vạch (đường quê, ngã 3, ngã tư): Tâm không gian mặt đường phẳng 3D
         (drivable_center_pts_norm từ ObjectMaskedRoadGeometryAnalyzer).
      3. Neo bổ trợ: Hướng vị trí xe dẫn đầu hợp lệ (LeadVehicleAnomalyGate) trong giao lộ/cua thiếu vạch.
    - Khớp đa thức bậc 2 có trọng số X(Z) = c2 * Z^2 + c1 * Z + c0 trong không gian mét BEV:
      + Độ cong kappa = 2*c2 / (1 + (2*c2*Z_eval + c1)^2)^1.5, khống chế vật lý |kappa| <= 1/18.0 m^-1.
      + Bán kính cong R_m = 1 / max(|kappa|, 1e-4), làm mượt EMA theo thời gian.
      + Điểm ôm cua (Z_apex, X_apex): điểm trên quỹ đạo cong nơi độ lệch ngang vượt ngưỡng vào cua (>= 0.45m)
        hoặc điểm đỉnh tầm nhìn cong (8m..35m), chiếu về pixel (u_apex, v_apex) để phục vụ điều chỉnh hành lang.
    """
    def __init__(self, alpha_ema=0.25, min_radius_m=18.0):
        self.alpha_ema = float(alpha_ema)
        self.max_kappa = 1.0 / max(5.0, float(min_radius_m))
        self.reset()

    def reset(self):
        self.kappa_ema = 0.0
        self.heading_ema = 0.0
        self.radius_m = 2000.0
        self.turn_dir = "STRAIGHT"
        self.apex_bev_m = None
        self.apex_px = None

    def _project_pts_to_bev(self, pts_norm, img_w, img_h):
        cam = ADAS_CONFIG["camera"]
        cu, cv_eff = float(cam["c_u_px"]), float(cam["c_v_effective_px"])
        f_u, f_v, h_cam = max(1.0, float(cam["f_u_px"])), max(1.0, float(cam["f_v_px"])), float(cam["h_cam_m"])
        arr = np.asarray(pts_norm, dtype=np.float32)
        dy = np.maximum(5.0, arr[:, 1] * float(img_h) - cv_eff)
        z_m = (f_v * h_cam) / dy
        x_m = ((arr[:, 0] * float(img_w) - cu) * z_m) / f_u
        valid = (z_m >= 4.0) & (z_m <= 45.0) & (np.abs(x_m) <= 12.0)
        return z_m[valid], x_m[valid]

    def update(self, lane1_pts, lane2_pts, drivable_center_pts_norm, lead_obj=None, w_road_m=3.5, img_w=CAMERA_IMG_W, img_h=CAMERA_IMG_H):
        z_pts, x_pts, source_used = None, None, "none"

        # Nguồn 1: Vạch làn vật lý (ưu tiên trung bình 2 vạch, nếu 1 vạch thì dịch nửa bề rộng làn)
        if lane1_pts and lane2_pts and len(lane1_pts) >= 5 and len(lane2_pts) >= 5:
            z1, x1 = self._project_pts_to_bev(lane1_pts, img_w, img_h)
            z2, x2 = self._project_pts_to_bev(lane2_pts, img_w, img_h)
            if z1.size >= 4 and z2.size >= 4:
                z_pts = np.concatenate([z1, z2])
                x_pts = np.concatenate([x1 + 0.5 * w_road_m, x2 - 0.5 * w_road_m])
                source_used = "dual_lanes"
        elif lane1_pts and len(lane1_pts) >= 5:
            z1, x1 = self._project_pts_to_bev(lane1_pts, img_w, img_h)
            if z1.size >= 4:
                z_pts, x_pts, source_used = z1, x1 + 0.5 * w_road_m, "left_lane"
        elif lane2_pts and len(lane2_pts) >= 5:
            z2, x2 = self._project_pts_to_bev(lane2_pts, img_w, img_h)
            if z2.size >= 4:
                z_pts, x_pts, source_used = z2, x2 - 0.5 * w_road_m, "right_lane"

        # Nguồn 2: Tâm mặt đường phẳng 3D khi mất vạch (đường quê, ngã 3, ngã tư)
        if (z_pts is None or z_pts.size < 5) and drivable_center_pts_norm and len(drivable_center_pts_norm) >= 6:
            zd, xd = self._project_pts_to_bev(drivable_center_pts_norm, img_w, img_h)
            if zd.size >= 5:
                z_pts, x_pts, source_used = zd, xd, "3d_freespace"

        kappa_raw, heading_raw = None, None
        if z_pts is not None and z_pts.size >= 5 and (float(np.max(z_pts) - np.min(z_pts)) >= 4.0):
            # Khớp parabol bậc 2 có trọng số ưu tiên vùng gần-trung (ổn định chiều sâu)
            weights = 1.0 / np.maximum(6.0, z_pts)
            try:
                c2, c1, c0 = np.polyfit(z_pts, x_pts, 2, w=weights)
                z_eval = 15.0
                denom = (1.0 + (2.0 * c2 * z_eval + c1) ** 2) ** 1.5
                kappa_raw = float(np.clip((2.0 * c2) / max(1e-4, denom), -self.max_kappa, self.max_kappa))
                heading_raw = float(np.clip(c1, -0.35, 0.35))
                if source_used == "3d_freespace":
                    # Giảm biên độ nhẹ khi dùng nguồn 3D không có vạch để tránh bẻ quá gắt
                    kappa_raw *= 0.70
                    heading_raw *= 0.65
            except Exception:
                kappa_raw, heading_raw = None, None

        # Nguồn 3: Bổ trợ độ cong từ xe dẫn đầu hợp lệ khi thiếu cả vạch lẫn mặt đường đủ dài
        if kappa_raw is None and lead_obj is not None:
            z_l = float(lead_obj.get("distance_m", 0.0))
            x_l = float(lead_obj.get("lateral_x_m", 0.0))
            if 6.0 <= z_l <= 35.0 and abs(x_l) <= 3.5:
                kappa_raw = float(np.clip((2.0 * x_l) / (z_l ** 2), -self.max_kappa * 0.6, self.max_kappa * 0.6))
                heading_raw = float(np.clip(x_l / z_l * 0.4, -0.25, 0.25))
                source_used = "lead_vehicle"

        if kappa_raw is not None:
            self.kappa_ema = self.alpha_ema * kappa_raw + (1.0 - self.alpha_ema) * self.kappa_ema
            self.heading_ema = self.alpha_ema * heading_raw + (1.0 - self.alpha_ema) * self.heading_ema
        else:
            # Suy giảm êm về đi thẳng khi hoàn toàn không có manh mối hình học
            self.kappa_ema *= 0.85
            self.heading_ema *= 0.85

        abs_k = abs(self.kappa_ema)
        self.radius_m = float(np.clip(1.0 / max(abs_k, 5e-4), 18.0, 2000.0))
        if self.kappa_ema < -0.0018:
            self.turn_dir = "LEFT"
        elif self.kappa_ema > 0.0018:
            self.turn_dir = "RIGHT"
        else:
            self.turn_dir = "STRAIGHT"

        # Xác định điểm ôm cua (Curve Apex) trong tầm nhìn [8m..35m]
        if self.turn_dir != "STRAIGHT":
            z_apex = float(np.clip(np.sqrt(0.90 / max(abs_k, 1e-4)), 8.0, 35.0))
            x_apex = float(self.heading_ema * z_apex + 0.5 * self.kappa_ema * (z_apex ** 2))
            cam = ADAS_CONFIG["camera"]
            u_ap = int(np.clip(float(cam["c_u_px"]) + (float(cam["f_u_px"]) * x_apex) / z_apex, 0, img_w - 1))
            v_ap = int(np.clip(float(cam["c_v_effective_px"]) + (float(cam["f_v_px"]) * float(cam["h_cam_m"])) / z_apex, 0, img_h - 1))
            self.apex_bev_m = [round(z_apex, 2), round(x_apex, 2)]
            self.apex_px = [u_ap, v_ap]
        else:
            self.apex_bev_m = None
            self.apex_px = None

        return {
            "kappa_ema": round(float(self.kappa_ema), 6),
            "heading_ema": round(float(self.heading_ema), 4),
            "radius_m": round(float(self.radius_m), 1),
            "turn_dir": self.turn_dir,
            "apex_bev_m": self.apex_bev_m,
            "apex_px": self.apex_px,
            "source": source_used
        }


class LeadVehicleAnomalyGate:
    """Cổng kiểm duyệt Xe Dẫn Đầu (1+3 -> 2):
    Chỉ chấp nhận xe phía trước làm mốc dẫn hướng tâm hành lang Lane C khi mất hoàn toàn vạch sơn nếu:
    - Là phương tiện cơ giới (car/truck/bus) trong dải [5.0m, 45.0m].
    - Nằm trong biên ngang hợp lý |lateral_x_m| <= 1.65m (không phải xe đỗ lề hay cắt ngang).
    - Không đi ngược chiều với tốc độ tiến lại cực đoan (relative_speed_mps > -18.0 m/s).
    """
    def __init__(self):
        self.reset()

    def reset(self):
        self.ema_lead_x_norm = None

    def evaluate(self, objects_3d, img_w=CAMERA_IMG_W):
        syn = ADAS_CONFIG["synergy"]
        z_min = float(syn.get("lead_guide_min_z_m", 5.0))
        z_max = float(syn.get("lead_guide_max_z_m", 45.0))

        candidates = []
        for obj in (objects_3d or []):
            if not obj.get("is_vehicle", False):
                continue
            z_m = float(obj.get("distance_m", 99.0))
            lat_x = abs(float(obj.get("lateral_x_m", 99.0)))
            v_rel = float(obj.get("relative_speed_mps", 0.0))
            if z_min <= z_m <= z_max and lat_x <= 1.65 and v_rel > -18.0:
                candidates.append(obj)

        if not candidates:
            return None, self.ema_lead_x_norm

        lead = min(candidates, key=lambda o: float(o["distance_m"]))
        bx = lead["bbox"]
        raw_x_norm = float(np.clip(((bx[0] + bx[2]) / 2.0) / float(img_w), 0.15, 0.85))
        if self.ema_lead_x_norm is None:
            self.ema_lead_x_norm = raw_x_norm
        else:
            self.ema_lead_x_norm = 0.65 * raw_x_norm + 0.35 * self.ema_lead_x_norm
        return lead, self.ema_lead_x_norm


def _interp_x_px(pts_px, target_y):
    """Nội suy hoành độ pixel x tại cao độ target_y từ polyline pixel."""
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
    """Chặng 4 (Feedback Gating): Kiểm tra 3 điểm tiếp đất đáy hộp bao [25%, 50%, 75%]
    có nằm trong hành lang an toàn [Lane L - tol, Lane R + tol] hay không."""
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


class CorridorTemporalSmoother:
    """[v3.1 -> v3.2] Bộ lọc chống rung & làm mượt không gian-thời gian cho Hệ 5 Làn (Lane L, Lane C, Lane R):
    - [v3.1] Làm mượt không gian 7 điểm + Temporal EMA (alpha = 0.28) + Rate Limiter (<= 15.0 px/frame).
    - [v3.2] Cắt cụt đỉnh hành lang động theo tường/vật cản cứng 3D (top_clip_y_norm) SAU bước làm mượt EMA
      để bộ nhớ prev_x luôn giữ đủ 53 hàng neo (không bị reset hay giật khi chân tường dịch chuyển)."""
    def __init__(self, alpha=0.28, max_step_px=15.0):
        self.alpha = float(alpha)
        self.max_step_px = float(max_step_px)
        self._kernel = np.array([0.08, 0.13, 0.18, 0.22, 0.18, 0.13, 0.08], dtype=np.float32)
        self.reset()

    def reset(self):
        self.prev_x = {"lane_c_px": None, "lane_l_px": None, "lane_r_px": None}

    def smooth(self, five_lane, img_w=CAMERA_IMG_W, img_h=CAMERA_IMG_H, top_clip_y_norm=None):
        clip_y_px = int(round(float(top_clip_y_norm) * float(img_h))) if top_clip_y_norm is not None else None
        for key in ("lane_c_px", "lane_l_px", "lane_r_px"):
            pts = five_lane.get(key, [])
            if len(pts) < 7:
                continue
            xs = np.array([p[0] for p in pts], dtype=np.float32)
            # 1. Làm mượt không gian 7 điểm xóa bậc thang răng cưa
            xs_sp = np.convolve(np.pad(xs, 3, mode="edge"), self._kernel, mode="valid")
            # 2. Làm mượt thời gian EMA + Rate Limiter chống giật cục khi ModeFlip
            prev = self.prev_x[key]
            if prev is not None and len(prev) == len(xs_sp):
                blended = self.alpha * xs_sp + (1.0 - self.alpha) * prev
                delta = np.clip(blended - prev, -self.max_step_px, self.max_step_px)
                xs_out = np.clip(prev + delta, 0.0, float(img_w - 1))
            else:
                xs_out = np.clip(xs_sp, 0.0, float(img_w - 1))
            self.prev_x[key] = xs_out
            full_pts = [[int(round(xs_out[i])), int(pts[i][1])] for i in range(len(pts))]
            # 3. [v3.2] Cắt cụt đỉnh hành lang ngay tại chân tường 3D (giữ tối thiểu 4 hàng gần capo)
            if clip_y_px is not None:
                clipped = [p for p in full_pts if p[1] >= clip_y_px]
                five_lane[key] = clipped if len(clipped) >= 4 else full_pts[-4:]
            else:
                five_lane[key] = full_pts
        return five_lane


class MasterIntegratedPipeline:
    """Bộ điều phối hợp nhất Master Integrated Pipeline v3.2 — Luồng nối tầng 1 -> 3 -> (1+3 -> 2) -> 4:
    - CASE_1, CASE_2 (parallel_baseline): Vận hành các thành phần độc lập để làm mốc đối chứng công bằng.
    - CASE_3, CASE_4 (synergistic_v3): Kích hoạt đầy đủ 3 tầng kế thừa + Object-Masked Road Elevation
      + Ước lượng điểm ôm cua & bán kính cong BEV + Cắt cụt hành lang trước tường 3D
      + Co ngót hành lang 3D + Chống báo giả LDW + Feedback In-Lane Gating 3 điểm tiếp đất.
    """
    def __init__(self, config, device="cuda"):
        self.config = config
        self.device = device
        self.fusion_mode = config.get("fusion_mode", "synergistic_v3")

        print(f"\n[MasterPipeline] Đang khởi tạo 3 phân hệ cho {ACTIVE_CASE} (Fusion={self.fusion_mode})...")
        self.det_adapter = DetectionTrackingAdapter(mode=config["det"], device=device)
        self.depth_adapter = DepthTTCAdapter(mode=config["depth"], device=device)
        self.lane_adapter = LaneDetectionAdapter(mode=config["lane"], device=device)

        # Các bộ xử lý hình học & trạng thái liên khung hình (kế thừa Phân hệ 2 + Cầu nối 1+3 -> 2)
        inf_cfg = ADAS_CONFIG["infrastructure"]
        self.road_analyzer = ObjectMaskedRoadGeometryAnalyzer()
        self.curvature_estimator = RoadCurvatureEstimator(alpha_ema=0.25, min_radius_m=18.0)
        self.lead_gate = LeadVehicleAnomalyGate()
        self.width_estimator = AdaptiveLaneWidthEstimator(
            default_w_m=inf_cfg["standard_lane_width_m"],
            w_min_m=inf_cfg["min_valid_lane_width_m"],
            w_max_m=inf_cfg["max_valid_lane_width_m"]
        )
        self.prev_lane1_norm = None
        self.prev_lane2_norm = None
        self.ldw_history_queue = []
        self._ldw_persist_count = 0
        self.corridor_smoother = CorridorTemporalSmoother(alpha=0.28, max_step_px=15.0)
        print(f"🎉 [MasterPipeline] Khởi tạo thành công 100% các phân hệ cho {ACTIVE_CASE}!")

    def reset_sequence_state(self):
        """Khóa sạch trạng thái giữa các chuỗi video KITTI (0000 / 0001 / 0002)."""
        self.det_adapter.reset_tracker()
        self.depth_adapter.reset_state()
        self.road_analyzer.reset()
        self.curvature_estimator.reset()
        self.lead_gate.reset()
        self.width_estimator.reset()
        self.corridor_smoother.reset()
        self.prev_lane1_norm = None
        self.prev_lane2_norm = None
        self.ldw_history_queue.clear()
        self._ldw_persist_count = 0

    def warmup(self, num_frames=5):
        """Khởi động nóng GPU & Tensor (kế thừa chuẩn Phân hệ 2):
        - Chạy 5 vòng tensor FP16 trực tiếp qua UFLDv2 (320x1600) & DepthAnythingV2 (154x518) để cuDNN benchmark hội tụ.
        - Chạy 2 vòng full process_frame để khởi động ByteTrack & YOLOv10s, sau đó reset sạch state & peak VRAM."""
        if not DRY_RUN and torch.cuda.is_available():
            with torch.no_grad():
                if self.lane_adapter.lane_model is not None:
                    d_lan = torch.zeros(1, 3, 320, 1600, device=self.device, dtype=torch.float16)
                    for _ in range(num_frames):
                        _ = self.lane_adapter.lane_model(d_lan)
                if self.depth_adapter.depth_model is not None:
                    d_dep = torch.zeros(1, 3, 154, 518, device=self.device, dtype=torch.float16)
                    for _ in range(num_frames):
                        _ = self.depth_adapter.depth_model(d_dep)
            torch.cuda.synchronize()

        dummy = np.zeros((CAMERA_IMG_H, CAMERA_IMG_W, 3), dtype=np.uint8)
        for i in range(2):
            self.process_frame(dummy, frame_id=f"warmup_{i}", timestamp=float(i) * 0.1)
        self.reset_sequence_state()
        if torch.cuda.is_available():
            torch.cuda.synchronize()
            torch.cuda.reset_peak_memory_stats()
        print(f"[MasterPipeline] ✅ Hoàn tất GPU & Tensor Warmup ({num_frames} vòng FP16 + 2 vòng E2E, cuDNN benchmark=ON).")

    def process_frame(self, frame_bgr, frame_id, timestamp):
        h, w = frame_bgr.shape[:2]

        # === CHẶNG 1: PHÂN HỆ 1 (DETECTION + BYTETRACK) ===
        tracks, _, dt_det, dt_byt = self.det_adapter.infer(frame_bgr, frame_id)

        # === CHẶNG 2: PHÂN HỆ 3 (1 -> 3: DEPTH + ROI 4 PHÍA + LIDAR CALIB + KALMAN 2x2) ===
        objects_3d, depth_map, _, dt_dep, dt_ttc = self.depth_adapter.infer(frame_bgr, tracks, frame_id, timestamp)

        # === CHẶNG 3: PHÂN HỆ 2 (1+3 -> 2: STANDALONE UFLDv2 + ROAD GEOMETRY + CURVATURE + HỆ 5 LÀN) ===
        raw_lanes_dict, dt_lan = self.lane_adapter.infer_raw_dict(frame_bgr)

        t_fus0 = time.perf_counter()
        curve_info = {"radius_m": 2000.0, "turn_dir": "STRAIGHT", "apex_bev_m": None, "apex_px": None, "source": "none"}
        if self.fusion_mode == "synergistic_v3" and self.config["lane"] == "custom":
            # 3.1. Phân tích mặt đường phẳng 3D, tường chắn đứng 3D & dấu hiệu giao lộ từ BBox + Depth
            road_geom = self.road_analyzer.analyze(depth_map, objects_3d, img_w=w, img_h=h)
            filtered_dict = self.road_analyzer.filter_raw_lanes_with_3d(raw_lanes_dict, road_geom)

            # 3.2. Chọn vạch chủ, lọc độ dốc phối cảnh + EMA và ước lượng bề rộng làn thích nghi (kế thừa Phân hệ 2)
            raw_l1, raw_l2 = select_best_ego_lanes_from_dict(filtered_dict, img_w=w, img_h=h)
            c_l1, sc1 = clean_and_filter_physical_lane(raw_l1, img_w=w, img_h=h, prev_pts=self.prev_lane1_norm)
            c_l2, sc2 = clean_and_filter_physical_lane(raw_l2, img_w=w, img_h=h, prev_pts=self.prev_lane2_norm)
            v_l1, v_l2, w_road_m = self.width_estimator.update(c_l1, c_l2, img_w=w, img_h=h)
            self.prev_lane1_norm, self.prev_lane2_norm = v_l1, v_l2

            # 3.3. Kiểm duyệt xe dẫn đầu & Ước lượng điểm ôm cua / bán kính cong BEV (v3.2)
            lead_obj, lead_x_norm = self.lead_gate.evaluate(objects_3d, img_w=w)
            curve_info = self.curvature_estimator.update(
                v_l1, v_l2, road_geom.get("drivable_center_pts_norm", []),
                lead_obj=lead_obj, w_road_m=w_road_m, img_w=w, img_h=h
            )
            is_inter = road_geom["is_intersection_open"] and (v_l1 is None or v_l2 is None)

            # 3.4. Dựng Hệ 5 Làn (ngoại suy BEV + uốn cong) + Làm mượt + Cắt cụt đỉnh trước tường 3D
            five_lane = build_five_lane_system(
                v_l1, v_l2, w_road_m, self.ldw_history_queue,
                objects_3d=objects_3d, img_w=w, img_h=h,
                lead_guide_x_norm=lead_x_norm,
                is_intersection_open=is_inter,
                enable_clamp_3d=True,
                curvature_info=curve_info
            )
            five_lane = self.corridor_smoother.smooth(
                five_lane, img_w=w, img_h=h, top_clip_y_norm=road_geom.get("barrier_top_y_norm")
            )

            # 3.5. [v3.2] LDW Persistence Debounce (>= 4 frame liên tiếp & độ dài vạch tin cậy >= 0.14)
            ldw_dict = five_lane["ldw"]
            if ldw_dict["status"] == "STANDBY":
                self._ldw_persist_count = 0
            elif ldw_dict["alert"] and float(five_lane.get("lane_span_max", 0.0)) >= 0.14:
                self._ldw_persist_count += 1
                if self._ldw_persist_count < 4:
                    ldw_dict["alert"] = False
                    ldw_dict["status"] = "SAFE"
            else:
                self._ldw_persist_count = 0
                if ldw_dict["alert"]:
                    ldw_dict["alert"] = False
                    ldw_dict["status"] = "SAFE"

            free_space_w_m = road_geom["free_space_width_m"]
        else:
            # Nhánh Baseline đối chứng (CASE_1, CASE_2): Không lọc 3D, không co ngót, không dẫn hướng
            raw_l1, raw_l2 = select_best_ego_lanes_from_dict(raw_lanes_dict, img_w=w, img_h=h)
            five_lane = build_five_lane_system(
                raw_l1, raw_l2, float(ADAS_CONFIG["infrastructure"]["standard_lane_width_m"]),
                self.ldw_history_queue, objects_3d=None, img_w=w, img_h=h,
                lead_guide_x_norm=None, is_intersection_open=False, enable_clamp_3d=False
            )
            free_space_w_m = float(ADAS_CONFIG["infrastructure"]["standard_lane_width_m"])

        # === CHẶNG 4: HOÀN THIỆN HỆ THỐNG (FEEDBACK IN-LANE GATING & DUAL ISO WARNING) ===
        lane_l_px = five_lane["lane_l_px"]
        lane_r_px = five_lane["lane_r_px"]
        ego_objects = []
        for obj in objects_3d:
            in_ego = check_3point_ground_patch_in_lane(obj["bbox"], lane_l_px, lane_r_px, tolerance_px=12.0)
            obj["in_ego_lane"] = bool(in_ego)
            if in_ego:
                ego_objects.append(obj)

        # Chốt xe dẫn đầu nguy hiểm nhất trong làn chủ -> Quyết định cảnh báo FCW (ISO 15623)
        lead_ego = min(ego_objects, key=lambda o: float(o["distance_m"])) if ego_objects else None
        fcw_status = {
            "alert": False,
            "risk_level": "SAFE",
            "alert_code": None,
            "lead_track_id": None,
            "lead_distance_m": None,
            "lead_ttc_s": None,
            "lead_looming_ttc_s": None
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
        total_ai_ms = dt_det + dt_byt + dt_dep + dt_ttc + dt_lan + dt_fus

        return {
            "frame_id": str(frame_id),
            "timestamp_s": round(float(timestamp), 3),
            "tracks": tracks,
            "objects_3d": objects_3d,
            "five_lane": five_lane,
            "fcw": fcw_status,
            "ldw": five_lane["ldw"],
            "road_context": {
                "free_space_width_m": free_space_w_m,
                "is_intersection_open": five_lane["is_intersection_open"],
                "is_narrow_street": five_lane["is_narrow_street"],
                "curve_radius_m": curve_info.get("radius_m", 2000.0),
                "curve_turn_dir": curve_info.get("turn_dir", "STRAIGHT"),
                "curve_apex_bev_m": curve_info.get("apex_bev_m", None)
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

print("🎉 [CELL 4 SUCCESS] Đã sẵn sàng ObjectMaskedRoadGeometryAnalyzer, RoadCurvatureEstimator & MasterIntegratedPipeline v3.2!")
```

---

### CELL 5: Thực Thi Replay Tách Rời 2 Pha Trên 100% KITTI Tracking (834 Frames) & Render Video HUD 2 Tầng
```python
# ==============================================================================
# CELL 5: REPLAY TÁCH RỜI 2 PHA (PHA 1: AI THUẦN GPU | PHA 2: RENDER VIDEO HUD 2 TẦNG)
# ==============================================================================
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
    """Nạp 100% danh sách khung hình KITTI Tracking (834 frames / 3 sequences) — ZERO Heuristic Slicing.
    Ưu tiên đọc Metadata Cache O(1) nằm sẵn trong kltn-adas-integration-data/canonical/Integration/."""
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
    cache_path = data_root / "canonical" / "Integration" / "kitti_tracking_full_cache.json"
    frame_list = []

    if cache_path.is_file():
        cache_data = json.loads(cache_path.read_text(encoding="utf-8"))
        seq_dict = cache_data.get("sequences", cache_data) if isinstance(cache_data, dict) else {}
        for seq in sequences:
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

    if not frame_list:
        for seq in sequences:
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

    if not frame_list:
        raise FileNotFoundError(f"[CELL 5 FAIL-FAST] Thư mục {img_root} không có ảnh KITTI cho các chuỗi {sequences}!")
    return frame_list


# 1. Khởi tạo MasterIntegratedPipeline & Warmup GPU + Tensor (5 vòng FP16)
from concurrent.futures import ThreadPoolExecutor

pipeline = MasterIntegratedPipeline(CURRENT_CONFIG, device=DEVICE)
pipeline.warmup(num_frames=5)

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

missing_items = [it for it in replay_schedule if it["frame_id"] not in PRELOADED_FRAMES_CACHE]
if missing_items:
    t_pre0 = time.perf_counter()
    print(f"[CELL 5] ⏳ Đang nạp song song {len(missing_items)} ảnh lên RAM (ThreadPoolExecutor x8)...")
    with ThreadPoolExecutor(max_workers=8) as pool:
        for fid, img in pool.map(_load_one_frame, missing_items):
            PRELOADED_FRAMES_CACHE[fid] = img
    ram_mb = sum(im.nbytes for im in PRELOADED_FRAMES_CACHE.values()) / (1024 ** 2)
    print(f"[CELL 5] ✅ Đã nạp xong {len(PRELOADED_FRAMES_CACHE)} ảnh lên RAM ({ram_mb:.1f} MB) trong {time.perf_counter() - t_pre0:.2f}s!")
else:
    print(f"[CELL 5] ⚡ Tái sử dụng tức thời {len(PRELOADED_FRAMES_CACHE)} ảnh đã nằm sẵn trên RAM (0.00s I/O)!")

# ==============================================================================
# 🚀 PHA 1: AI PERCEPTION PIPELINE THUẦN GPU (ĐO ĐẠC ĐỘ TRỄ & VRAM TRUNG THỰC 100%)
# ==============================================================================
print("\n[CELL 5 — PHA 1] Bắt đầu suy luận AI thuần GPU từ RAM (tách biệt hoàn toàn khỏi Render HUD)...")
replay_records = []
current_seq = None
if torch.cuda.is_available():
    torch.cuda.synchronize()
    torch.cuda.reset_peak_memory_stats()

t_phase1_start = time.perf_counter()
for i_f, item in enumerate(replay_schedule):
    seq = item["sequence"]
    if seq != current_seq:
        pipeline.reset_sequence_state()
        current_seq = seq
        print(f"  -> Đang xử lý chuỗi KITTI Sequence {seq} (đã reset tracker/Kalman/EMA)...")

    frame_bgr = PRELOADED_FRAMES_CACHE[item["frame_id"]]
    res = pipeline.process_frame(frame_bgr, frame_id=item["frame_id"], timestamp=item["timestamp_s"])
    res["sequence"] = seq
    res["frame_idx"] = item["frame_idx"]
    res["image_path"] = str(item["image_path"]) if item["image_path"] is not None else None
    replay_records.append(res)

    if (i_f + 1) % 200 == 0 or (i_f + 1) == len(replay_schedule):
        t_ai = res["timing_ms"]["total_ai"]
        print(f"     [Pha 1] Đã xử lý {i_f + 1:4d}/{len(replay_schedule)} frames | Frame cuối AI E2E: {t_ai:.2f} ms")

if torch.cuda.is_available():
    torch.cuda.synchronize()
    PEAK_VRAM_MB = float(torch.cuda.max_memory_allocated() / (1024 ** 2))
else:
    PEAK_VRAM_MB = 0.0

PHASE1_WALL_S = time.perf_counter() - t_phase1_start

# Xuất tệp hợp đồng bất biến FrameRecord v1.0.0 (pipeline_replay_frames.jsonl)
JSONL_PATH = RUN_DIR / "pipeline_replay_frames.jsonl"
with open(JSONL_PATH, "w", encoding="utf-8") as fj:
    for rec in replay_records:
        fj.write(json.dumps(rec, ensure_ascii=False, default=json_serializable_converter) + "\n")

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
print("\n[CELL 5 — PHA 2] Bắt đầu Render Video HUD 2 tầng tách biệt (không ảnh hưởng số liệu AI)...")
RAW_MP4_PATH = RUN_DIR / "visualizations" / f"demo_master_{ACTIVE_CASE.lower()}_raw.mp4"
FINAL_MP4_PATH = RUN_DIR / "visualizations" / f"demo_master_{ACTIVE_CASE.lower()}.mp4"

fourcc = cv2.VideoWriter_fourcc(*"mp4v")
writer = cv2.VideoWriter(str(RAW_MP4_PATH), fourcc, 10.0, (CAMERA_IMG_W, CAMERA_IMG_H))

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

    t_ui0 = time.perf_counter()
    fl = rec["five_lane"]

    # 1. Vẽ Hệ 5 Làn (Hành lang an toàn bán trong suốt + vạch vật lý Lane 1, 2 + tim Lane C)
    if len(fl["lane_l_px"]) >= 2 and len(fl["lane_r_px"]) >= 2:
        overlay = canvas.copy()
        poly_pts = np.array(fl["lane_l_px"] + fl["lane_r_px"][::-1], dtype=np.int32)
        cv2.fillPoly(overlay, [poly_pts], (0, 180, 100))
        cv2.addWeighted(overlay, 0.20, canvas, 0.80, 0, canvas)
        cv2.polylines(canvas, [np.array(fl["lane_l_px"], dtype=np.int32)], False, (255, 220, 0), 2)
        cv2.polylines(canvas, [np.array(fl["lane_r_px"], dtype=np.int32)], False, (255, 220, 0), 2)

    if len(fl["lane1_px"]) >= 2:
        cv2.polylines(canvas, [np.array(fl["lane1_px"], dtype=np.int32)], False, (0, 255, 0), 3)
    if len(fl["lane2_px"]) >= 2:
        cv2.polylines(canvas, [np.array(fl["lane2_px"], dtype=np.int32)], False, (0, 255, 255), 3)
    if len(fl["lane_c_px"]) >= 2:
        for k_c in range(0, len(fl["lane_c_px"]) - 1, 2):
            cv2.line(canvas, tuple(fl["lane_c_px"][k_c]), tuple(fl["lane_c_px"][k_c + 1]), (255, 255, 255), 1)

    # 2. Vẽ Bounding Boxes với nhãn rõ nét có hộp nền tối (v3.1: chống chồng đè chữ trên nền sáng)
    #    - Xe trong làn chủ [EGO]: Hiển thị đầy đủ Track ID, lớp, cự ly Z(m), TTC(s) và thẻ [EGO].
    #    - Xe ngoài làn chủ      : Rút gọn còn ID + cự ly Z(m) để giữ khung hình gọn gàng khi trình chiếu.
    for obj in rec["objects_3d"]:
        x1, y1, x2, y2 = [int(v) for v in obj["bbox"]]
        in_ego = obj.get("in_ego_lane", False)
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
        if in_ego:
            ttc_str = f" TTC:{obj['ttc_s']:.1f}s" if obj.get("ttc_s") is not None else ""
            lbl = f"ID:{obj['track_id']} {obj['class']} {obj['distance_m']:.1f}m{ttc_str} [EGO]"
        else:
            lbl = f"ID:{obj['track_id']} {obj['distance_m']:.1f}m"
        (tw, th), _ = cv2.getTextSize(lbl, cv2.FONT_HERSHEY_SIMPLEX, 0.42, 1)
        ty = max(62, y1 - 4)
        cv2.rectangle(canvas, (x1, ty - th - 4), (min(CAMERA_IMG_W - 1, x1 + tw + 4), ty + 2), (18, 22, 30), -1)
        cv2.putText(canvas, lbl, (x1 + 2, ty - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.42, color, 1, cv2.LINE_AA)

    # 3. Vẽ HUD Banner 2 tầng chuyên nghiệp (đồng bộ chuẩn Phân hệ 2 & Phân hệ 3)
    dt_ui_ms = (time.perf_counter() - t_ui0) * 1000.0
    tm = rec["timing_ms"]
    fcw = rec["fcw"]
    ldw = rec["ldw"]
    rctx = rec["road_context"]
    fps_cur = 1000.0 / max(0.1, tm["total_ai"])

    cv2.rectangle(canvas, (0, 0), (CAMERA_IMG_W, 52), (18, 22, 30), -1)
    line1 = (
        f"MASTER ADAS [{ACTIVE_CASE}] | Seq:{rec['sequence']} | Frame:{rec['frame_idx']:04d} | "
        f"AI E2E: {tm['total_ai']:.1f}ms ({fps_cur:.1f} FPS) | FreeSpace: {rctx['free_space_width_m']:.1f}m"
    )
    lead_txt = f"{fcw['lead_distance_m']:.1f}m" if fcw["lead_distance_m"] is not None else "N/A"
    ttc_txt = f"{fcw['lead_ttc_s']:.1f}s" if fcw["lead_ttc_s"] is not None else "SAFE"
    line2 = (
        f"Det:{tm['det']:.1f} | ByT:{tm['byt']:.1f} | Dep:{tm['dep']:.1f} | TTC:{tm['ttc']:.2f} | "
        f"Lan:{tm['lan']:.1f} | Fus:{tm['fus']:.2f}ms | UI:{dt_ui_ms:.1f}ms | "
        f"Lead:{lead_txt} TTC:{ttc_txt} | Offset:{ldw['lateral_offset_meters']:+.2f}m"
    )
    cv2.putText(canvas, line1, (12, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (255, 255, 255), 1, cv2.LINE_AA)
    cv2.putText(canvas, line2, (12, 42), cv2.FONT_HERSHEY_SIMPLEX, 0.46, (180, 235, 255), 1, cv2.LINE_AA)

    # 4. Hộp hiển thị trạng thái cảnh báo kép FCW (ISO 15623) & LDW (ISO 17361)
    badge_color = (0, 0, 220) if fcw["risk_level"] == "CRITICAL_BRAKE" else ((0, 140, 255) if fcw["alert"] or ldw["alert"] else (0, 150, 60))
    ctx_tag = " | INTERSECTION" if rctx["is_intersection_open"] else (" | NARROW" if rctx["is_narrow_street"] else "")
    badge_text = f"FCW:{fcw['risk_level']} | LDW:{ldw['status']}{ctx_tag}"
    cv2.rectangle(canvas, (CAMERA_IMG_W - 430, 56), (CAMERA_IMG_W - 10, 86), badge_color, -1)
    cv2.putText(canvas, badge_text, (CAMERA_IMG_W - 420, 76), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (255, 255, 255), 1, cv2.LINE_AA)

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
        RAW_MP4_PATH.rename(FINAL_MP4_PATH)

PHASE2_WALL_S = time.perf_counter() - t_phase2_start
print(f"🎉 [CELL 5 SUCCESS] Hoàn tất Pha 2 Render Video HUD ({PHASE2_WALL_S:.2f}s): {FINAL_MP4_PATH.name}")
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

# 2. Khởi tạo RunManifest v1.0.0 đầy đủ 16 trường siêu dữ liệu bắt buộc
deliverable_files = sorted([
    p for p in [JSONL_PATH, SUMMARY_JSON_PATH, CSV_PATH, CHART_PATH, FINAL_MP4_PATH]
    if p is not None and p.is_file()
])

RUN_MANIFEST = {
    "schema_version": "1.0.0",
    "pipeline_version": "master_integrated_v3.0_cascaded_synergistic",
    "run_id": f"master_{ACTIVE_CASE.lower()}_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}",
    "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    "active_case": ACTIVE_CASE,
    "case_description": CURRENT_CONFIG["desc"],
    "fusion_mode": CURRENT_CONFIG["fusion_mode"],
    "dry_run": bool(DRY_RUN),
    "global_seed": int(GLOBAL_SEED),
    "sequences": list(ACTIVE_SEQUENCES),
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
