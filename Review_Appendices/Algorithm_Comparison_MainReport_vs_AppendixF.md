# Đối Chiếu Chi Tiết Các Thuật Toán Trong Baselines Và Pipeline Giữa Hai Báo Cáo KLTN-ADAS

> **Phạm vi đối chiếu**:
> - **Báo cáo chính (Nhánh Mobile HTP / PC)**: `/KLTN-ADAS/Review_Appendices/FA26AI50_GFA26AI09.md` (Chương I–VII & Phụ lục A–E; mục tiêu triển khai trên Samsung Galaxy A73 `Snapdragon 778G Hexagon HTP` và PC `RTX 5060 Ti` WSL2).
> - **Báo cáo mở rộng (Nhánh Edge-GPU — `KLTN-FA26AI50-ADAS`)**: `/KLTN-ADAS/Review_Appendices/Appendix_F_KLTN_FA26AI50_ADAS.md` (Phụ lục F; thực nghiệm trên Kaggle `NVIDIA Tesla T4 16 GB` cho triển khai trên Windows `DirectML`/`TensorRT` và `NVIDIA Jetson Orin Nano JetPack 6 aarch64`).
>
> **Mục đích tài liệu**: Hệ thống hóa toàn bộ sự khác biệt về **thuật toán trong các baseline thử nghiệm/đối chứng** và **thuật toán cốt lõi trong pipeline chính** giữa hai hướng tiếp cận song song của đồ án *"Real-time Vision-Based Lane Detection, Object Detection, and Collision Warning System for Driver Assistance"*, phục vụ rà soát kỹ thuật và bảo vệ hội đồng.

---

## 1. Phát Hiện Vật Thể (Object Detection)

| Hạng mục | Báo cáo chính (`FA26AI50_GFA26AI09`) | Phụ lục F (`KLTN-FA26AI50-ADAS`) |
| :--- | :--- | :--- |
| **Baselines / Ứng viên thử nghiệm** | - 4 mô hình nền tảng huấn luyện ở `640 px`, `50` epochs trên `BDD100K`: `YOLOv10-N`, `YOLOv8s`, `YOLOv10s`, `YOLO11s`.<br>- `V2 / V3`: suy luận ở `960 px` và tinh chỉnh `YOLOv8s` ở `960 px`.<br>- `D4`, `D4-7c`, `R1`: tinh chỉnh `D1` trên `597` khung hình `A73` có nhãn người + nhãn tự động kèm `ignore mask` (`10` lớp và `7` lớp, `960 / 1280 px`).<br>- 4 mô hình nano cho điện thoại: `D-a` (`YOLO26n`), `D-b` (`YOLO11n` BDD100K), `D-c` (`YOLO11n` seed 29), `D-d` (`YOLO11n` + `A73` fold A lặp ×10).<br>- Mô hình phụ trợ (thử nghiệm và loại bỏ): 2 bộ phân loại `yolo11s-cls` (nhóm kích thước ô tô CompCars & xe tải MIO-TCD) và bộ phân loại đèn phanh. | - 4 kiến trúc YOLO đa thế hệ huấn luyện đồng chuẩn `100` epochs (`imgsz = 640`, 10 lớp `BDD100K`, `seed = 17`, `Tesla T4`): `YOLOv10n` (`2.3M`), `YOLOv8s` (`11.2M`), `YOLO11s` (`9.4M`), `YOLOv10s` (`7.2M`).<br>- Đối chứng chuyển miền: `YOLOv10s` trọng số `COCO` zero-shot so với `BDD100K` (và kiểm chứng lặp 3 hạt giống `seeds 17, 29, 43` giữa `YOLOv8s` và `YOLOv10s`). |
| **Thuật toán chọn cho Pipeline chính** | - **PC Teacher (`D1`)**: `YOLOv8s` (`960 px`) kết hợp **Repeat-Factor Sampling (`RFS`, `t = 0.2`)** xử lý mất cân bằng lớp.<br>- **Mobile (`D-d`)**: **`YOLO11n`** (`2.59M` tham số, `8.3 GFLOPs`, `544 × 960`, `TFLite FP16` trên GPU điện thoại) + luật hậu xử lý `remap` (áp dụng riêng cho video Việt Nam). | - **`YOLOv10s` (NMS-Free, `640 × 640` letterbox)** với cơ chế **Consistent Dual Assignments** (nhánh one-to-many khi huấn luyện + nhánh one-to-one không dùng NMS khi suy luận, `0.00 ms` NMS), chạy **`TensorRT FP16`** (`3.46 ms` tích hợp, `P95 = 3.75 ms`). |

---

## 2. Bám Vết Đa Mục Tiêu (Multi-Object Tracking — MOT)

| Hạng mục | Báo cáo chính (`FA26AI50_GFA26AI09`) | Phụ lục F (`KLTN-FA26AI50-ADAS`) |
| :--- | :--- | :--- |
| **Baselines / Thử nghiệm bị loại** | - **`BoT-SORT`** (có bù chuyển động camera): đạt `IDF1 = 0.7117` trên `KITTI` (`960 px`) nhưng tốn `22.1 ms` trên CPU laptop nên bị loại.<br>- **`bt_k`** (biến thể kiểu ByteTrack đưa lên điện thoại): làm giảm FPS (`5.72 Hz` so với `8.53 Hz`) và bỏ lỡ cảnh báo thật ở giây `560` nên bị loại. | - Quét độ nhạy ngưỡng ghép vòng 2 `track_low_thresh ∈ {0.10, 0.20, 0.30}` trên TensorRT (`834` khung hình `KITTI`).<br>- Đối chiếu kiến trúc với `BoT-SORT` (loại do mạng trích xuất đặc trưng ReID làm tăng độ trễ và VRAM). |
| **Thuật toán chọn cho Pipeline chính** | - **Trên điện thoại**: **`SimpleTracker`** — ghép tham lam (greedy matching) thuần theo độ chồng lấp **`IoU >= 0.3`**, **không có mô hình chuyển động (no motion model)** để tối thiểu hóa chi phí CPU.<br>- **Trên PC**: `ByteTrack` chuẩn (Kalman + Hungarian). | - **`StandaloneByteTracker` thuần NumPy** (`0.90 ms`, loại bỏ hoàn toàn phụ thuộc C-extension `scipy`/`lap`): cài đặt thuật toán gán tuyến tính chính xác **Kuhn–Munkres (Hungarian) `O(N^2 M)`** + bộ lọc Kalman vận tốc không đổi, ghép 2 vòng (`track_high_thresh = 0.50`, **`track_low_thresh = 0.30`**, `track_buffer = 30`, tự dọn track `TTL = 3.0 s`). |

---

## 3. Phát Hiện Làn Đường & Phân Loại Loại Vạch Kẻ (Lane Detection & LDW)

| Hạng mục | Báo cáo chính (`FA26AI50_GFA26AI09`) | Phụ lục F (`KLTN-FA26AI50-ADAS`) |
| :--- | :--- | :--- |
| **Baselines / Mô hình Teacher** | - Huấn luyện đối chứng 3 kiến trúc trên `CULane` (3 seeds `17, 29, 43`): `UFLD-R18` (`B1`), `LaneATT-R18` (`B2`), và **`CLRNet-R18` (`V1`, dùng làm Teacher)**.<br>- Học sinh cỡ nhỏ `640 × 256` (bị loại vì chỉ qua cổng 2/3 seeds).<br>- **Phân loại loại vạch (PC pipeline)**: CNN nhẹ **`C16`** (`0.37M` tham số trên dải `101` hàng dọc mỗi biên làn, phát triển qua các phiên bản `C13–C15`) + máy trạng thái `LANE_CHANGE` / `VIOLATION_SOLID`. | - Đối chiếu định lượng/tài liệu với `Canny + Hough`, `SCNN`, `RESA`, `LaneATT`, `CLRNet`.<br>- Kiểm định chuyển đổi backend `PyTorch FP16` so với `ONNX-CUDA` trên `Tesla T4`. |
| **Thuật toán chọn cho Pipeline chính** | - **Chưng cất tri thức (Knowledge Distillation)**: học sinh kiểu **`UFLDv2` (`ResNet-18`, `800 × 320`, `72` hàng × `100` ô lưới)** học từ Teacher `CLRNet-R18` bằng hàm mất mát **Kullback–Leibler (KL) divergence** (`λ = 0.25`) + tinh chỉnh `D2` trên `6,142` khung `A73` (bỏ qua các slot nhãn giả bất định) + lượng tử hóa **QDQ 16-bit activation / 8-bit per-channel weight** chạy trên `Hexagon HTP` (`19.0 ms`). | - **`UFLDv2 ResNet-18` gốc (`320 × 1600`, `crop_ratio = 0.6`)** sử dụng **Hybrid Anchor Ordinal Classification** (neo hàng cho làn ego `L1, L2`, neo cột cho làn ngoài `{0, 3}`).<br>- Làm mượt theo thời gian bằng nội suy đường cong **`B-Spline` + `EMA`** (giảm `71.4%` độ rung, chỉ tốn `+0.08 ms` CPU) + giữ **`PyTorch FP16`** qua `Speed Gate` (tiết kiệm `3.12 ms/frame` so với `ONNX-CUDA`). |

---

## 4. Ước Lượng Khoảng Cách / Độ Sâu Đơn Mục (Monocular Range / Depth Estimation)

Đây là điểm khác biệt căn bản nhất về triết lý thiết kế giữa hai báo cáo:

| Hạng mục | Báo cáo chính (`FA26AI50_GFA26AI09`) | Phụ lục F (`KLTN-FA26AI50-ADAS`) |
| :--- | :--- | :--- |
| **Baselines / Các bậc thử nghiệm** | - `B1`: hình học lỗ kim `Z = f_y · H_c / h` với chiều cao cố định sách giáo khoa (`car 1.5 m`, `truck 3.0 m`, `pedestrian 1.75 m`).<br>- `B2` (kiểu `DisNet`): mạng MLP `3 × 100` nhận đầu vào nghịch đảo chiều cao, chiều rộng, đường chéo hộp.<br>- `V2`: khớp chiều cao hiệu dụng `H_eff = median(Z · h / f)` theo tâm hộp 3D.<br>- `FUc` (nghiên cứu): hợp nhất trong không gian logarit với trọng số nghịch đảo phương sai giữa `V2-M` và **tín hiệu mặt phẳng đường (road-plane cue)** `Z_gp = f_y · H_cam / (y_b - y_h)` (tự hiệu chuẩn `δ_cam` không cần nhãn).<br>- `L1, L2` (nghiên cứu): đầu học phần dư logarit `Z = Z_base · exp(r)` (`L2` bất biến camera, bản `INT8` `3.49 MB`).<br>- `Depth candidate`: mô hình độ sâu dày (tốt hơn `v2m` trên PC nhưng tăng khung báo động giả trên 16 clip KITTI điện thoại từ `2.69` lên `2.92` khung/phút nên bị loại trên Phone). | - Đối chiếu với `StereoSGBM`, `Dist-YOLO`, `DECADE`, `UniDepth` (`ViT-B/L`), `Metric3D v2` (`ViT-L`).<br>- Hai chế độ phân giải và hiệu chuẩn LiDAR 64 tia:<br>  + Toàn độ phân giải `518 px` + **Hồi quy OLS** trên `4,294` cặp LiDAR (`α = 0.997823`, `β = 0.059170`, `MAE_Z = 0.671 m`).<br>  + Kiểm định chéo **5-fold sequence-disjoint Huber CV** (`154 × 518`, `α ∈ [0.648, 0.665]`).<br>  + Biến thể `Partial-3` trong ablation (dùng độ sâu thô chưa hiệu chuẩn). |
| **Thuật toán chọn cho Pipeline chính** | - **`V2-M` (`v2m`) — Hình học lỗ kim không dùng mạng độ sâu**: tính `Z = f_y · H_c / h` với chiều cao hiệu dụng `H_c` khớp theo **mặt gần nhất `Z_near`** của hộp 3D (`car 1.544 m`, `truck 2.881 m`, `pedestrian 1.717 m`, `cyclist 1.761 m`). | - **Mạng nền tảng độ sâu dày `Depth Anything V2 Metric ViT-S`** (`24.8M`, `86.90 MB` tensor VRAM, `154 × 518` Mixed-FP16 `ONNX-CUDA`, `6.90 ms`) + cắt dải **Active Driving ROI Band**.<br>- Trích xuất trung vị trong vùng **ROI 20% inset** (`inset_x = 0.20`, `top = 0.10`, `bottom = 0.25`) + **Hiệu chuẩn tuyến tính Huber không rò rỉ (`5 VKITTI -> 16 Strict-OOD`)**: $$Z_{\text{calib}} = s_f \cdot \left(0.6434 \cdot \operatorname{median}(Z_{\text{pred}}(\mathcal{R}_{\text{ROI}})) - 0.0897\right)$$ |

---

## 5. Ước Lượng Thời Gian Va Chạm (TTC Estimation & Filtering)

| Hạng mục | Báo cáo chính (`FA26AI50_GFA26AI09`) | Phụ lục F (`KLTN-FA26AI50-ADAS`) |
| :--- | :--- | :--- |
| **Baselines / Bộ lọc thử nghiệm** | - `Original TTC (NAIVE)`: tính độ dốc thô từ lịch sử khoảng cách (`MAE = 30.7 s`, `FCW F1 = 0.12`).<br>- `LS-5`: hồi quy bình phương tối thiểu độ dốc `ln(h)` trên cửa sổ `5` khung gần nhất.<br>- `T3` (bị loại `NO-GO`): `EKF-h` cộng thêm tín hiệu tỷ lệ kích thước từ các điểm đặc trưng `KLT` bên trong khung bao (làm tăng báo động giả trên KITTI và mất cảnh báo thật trên A73). | - Ma trận 12 tổ hợp (`3` cấu hình độ sâu × `4` bộ ước lượng vận tốc/`TTC`).<br>- Đối chứng hồi quy bền vững **`Theil-Sen`** (`0.21 m/s` cận trường nhưng có độ trễ cửa sổ `7` khung hình) so với bộ lọc Kalman đệ quy. |
| **Thuật toán chọn cho Pipeline chính** | - **`EKF-h` (Extended Kalman Filter trên miền log chiều cao khung bao)** — **độc lập với chiều cao lớp `H_c` và khoảng cách `Z`**:<br>  + Trạng thái phi tuyến `x = [ln(h), 1/TTC]^T`, tuyến tính hóa bằng Jacobian `F`, phép đo `z_k = ln(h_k)`.<br>  + Cổng loại nhiễu ngoại lai **Normalized Innovation Squared (`NIS <= 9.0`)** + logic trễ **hysteresis** (bật ở `<= 1.5 s / 2.7 s`, chỉ tắt khi `> 1.8 s / 3.2 s`, giữ mức tối thiểu `0.5 s`). | - **`1D Adaptive Kalman` tuyến tính trên khoảng cách mét `Z`** + dự phòng **`Optical Looming`**:<br>  + Trạng thái `x_k = [Z_k, v_{z,k}]^T` kèm kẹp gia tốc vật lý `|Δv_z| <= 6.0 · Δt`, tính `TTC_kalman = max(0.1, Z_k / (-v_{z,k}))` khi tốc độ tiếp cận `-v_z > 0.30 m/s`.<br>  + Bộ ước lượng phụ **Optical Looming** từ `EMA` diện tích hộp `A_k`: `TTC_loom = 2 · A_k / (ΔA / Δt)`.<br>  + Ngưỡng chuẩn hóa theo **ISO 15623** (`Critical 1.60 s`, `Caution 2.70 s`, kẹp biên cứng chống nhập sai). |

---

## 6. Chọn Mục Tiêu Chính, Hợp Nhất Hình Học & Cổng Lọc Báo Động Giả

| Hạng mục | Báo cáo chính (`FA26AI50_GFA26AI09`) | Phụ lục F (`KLTN-FA26AI50-ADAS`) |
| :--- | :--- | :--- |
| **Hành lang lái xe & chọn mục tiêu (Lead Selection)** | - Dựng **đa giác làn ego 2D** từ 2 biên làn; khi mất làn rơi về **hành lang mặt phẳng đường cố định `|X| <= 1.75 m`**.<br>- **`geo_hold`**: giữ lại mục tiêu chính tối đa `2.0 s` khi mất nhận diện tạm thời, chỉ thả khi mất làn và `|X| > 1.5 × (nửa bề rộng làn)`. | - **`ClothoidDepthVOEngine v5.1` (Hợp nhất động học 3D)**:<br>  + **Object-Masked KLT Visual Odometry + Metric Depth** (che toàn bộ hộp vật thể động & vùng capo) ước lượng `v_ego` và `ω` không cần CAN-bus.<br>  + Tham số hóa hành lang 5 làn theo **đường cong Clothoid bậc 3** trong BEV: $$x(s) = \frac{1}{2}k_0 s^2 + \frac{1}{6}\gamma s^3, \quad k_0 = \frac{\omega}{\max(v_{\text{ego}}, v_{\min})}$$<br>  + **Máy trạng thái 4 pha đánh lái** (`STRAIGHT -> ENTERING -> APEX -> EXITING`) + bộ lọc mượt theo pha (triệt tiêu trễ thoát cua `G4 = 0 frames`).<br>  + **Virtual Lane 2 (`VL2`)**: chiếu ngược độ sâu 3D tổng hợp mép vỉa hè phải ảo (`curb >= 0.14 m`) khi mất vạch kẻ đường.<br>  + **Online Huber `Auto-FOE`**: giải hệ tia quang lưu có trọng số Huber tự hiệu chuẩn đường chân trời (`horizon_y_px`, `< 0.02 ms/frame`). |
| **Cổng lọc báo động giả (False-Alarm Gating)** | - **Cổng `on40`**: tắt cảnh báo nếu `Z` không xác định, `Z > 40 m`, hoặc `Z / TTC > 25 m/s`.<br>- **Cổng bản đồ `S12` (Offline OpenStreetMap + GPS/IMU)**: trên đường có dải phân cách, chặn kích hoạt cảnh báo mới khi tốc độ tiếp cận `v_c > v_ego + 2 m/s` (hồi quy tuyến tính `1.0 s`) và `|v_X| < 0.5 m/s` nhằm loại xe đi ngược chiều.<br>- Cổng hậu nghiệm `R30` (`30 m` trên CARLA). | - **Strict Ego-Corridor Gating trên Clothoid 3D**: phân tách `[EGO]` và `[OUT]` theo hành lang cong 3D (triệt tiêu `98.73%` báo động giả làn kế cận: `2,905 -> 37`).<br>- **Khóa đứng yên (`is_ego_stationary`)**: khóa độ trôi hành lang `0.000 px` và tắt âm thanh cảnh báo.<br>- **Nhận diện ngã tư thoáng (`free_space_width >= 12.0 m`) & làn hẹp**: tự động chuyển `LDW` sang `Standby`.<br>- **Bất biến bảo vệ VRU**: `vru_draw_over == 0` và cổng xa `H4` (`> 40 m`). |

---

## 7. Hệ Thống Đối Chứng Ngoài & Thuật Toán Tối Ưu Thực Thi (Runtime)

| Hạng mục | Báo cáo chính (`FA26AI50_GFA26AI09`) | Phụ lục F (`KLTN-FA26AI50-ADAS`) |
| :--- | :--- | :--- |
| **Hệ thống mã nguồn mở / SOTA đối chứng** | So sánh trực tiếp **Tier A** (luật FCW gốc của dự án) và **Tier B** (đưa hộp/khoảng cách vào luật `on40 + ekf_h`):<br>- `openpilot v0.11.2 (OP)` & `flowpilot (FP)` (mô hình `supercombo`).<br>- `Vehicle-CV-ADAS (VCA)` (`YOLOv10n COCO` + luật FCW riêng).<br>- `Lyne-ADAS (LYNE)` (`YOLOv8n` đường bộ Ấn Độ + khoảng cách mặt phẳng đất + looming TTC).<br>- `open-adas (OADAS)` (luật vùng nguy hiểm chạy trên detector của nhóm).<br>- `self-driving-ish (SDI)` (`YOLOX-nano` + `LapDepth`).<br>- `NAIVE` (TTC thô ban đầu). | So sánh cấp hệ thống (số liệu bài báo `[Ref]` đối chiếu với đo đạc `Tesla T4`):<br>- Nhóm **All-in-One Panoptic 2D**: `YOLOP` (`CSPDarknet`), `HybridNets` (`EfficientNet + BiFPN`), `YOLOPv2` (`E-ELAN`).<br>- Nhóm **Hồi quy khoảng cách theo hộp 2D**: `Dist-YOLO`, `DECADE`.<br>- Nhóm **Độ sâu nền tảng hạng nặng**: `UniDepth`, `Metric3D v2`.<br>- **Ablation 9 biến thể nội tại trên cùng GPU**: `Baseline-1` (`COCO` + 2D), `Baseline-2` (`BDD100K` + 2D), `Partial-3` (độ sâu thô), `w/o Clothoid`, `w/o Smoother`, `w/o VL2`, `Pitch +8 px`, `Proposed + Auto-FOE`. |
| **Tối ưu thực thi, lượng tử hóa & đồng bộ luồng** | - **LiteRT / TFLite `FP16`** (GPU điện thoại) + **Qualcomm Hexagon HTP `QDQ 16/8-bit`** (NPU điện thoại).<br>- Chạy detector theo khung hình khóa (**keyframe**), `SimpleTracker` bám giữa các khung; kiểm định giảm xung nhiệt (`cool` vs. `hot` runs). | - Xuất **Mixed-FP16 `ONNX Opset 17`** (giữ `FP32` cho `LayerNorm`, softmax, metric-head tránh tràn `NaN`) + kiểm tra nhị phân zero-copy **`mmap`**.<br>- **Automated Numerical Parity & Speed Gates**: tự động định tuyến hỗn hợp `TensorRT FP16` (`YOLOv10s`), `ONNX-CUDA` (`DA-V2`), và `PyTorch FP16` (`UFLDv2`) — cùng nhánh `ORT-DirectML` cho laptop Windows iGPU.<br>- Kiến trúc **5 luồng không trễ hàng đợi** với bộ đệm nguyên tử **`LatestFrameSlot` (`maxsize = 1`, drop-oldest)** và chụp cấu hình không khóa (`ConfigSnapshot`). |

---

## 8. Tổng Kết Khác Biệt Triết Lý Kiến Trúc

1. **Báo cáo chính (`FA26AI50_GFA26AI09`) — Triết lý siêu nhẹ cho thiết bị di động (Smartphone NPU/GPU)**: Loại bỏ hoàn toàn mạng độ sâu và mô hình chuyển động bám vết nặng để chạy liên tục trên Samsung Galaxy A73 bằng chuỗi `YOLO11n` + `SimpleTracker` (IoU thuần) + `UFLDv2` chưng cất từ `CLRNet` (`QDQ 16/8-bit`) + hình học lỗ kim `V2-M` + `EKF-h` (miền `ln h`) + cổng bản đồ ngoại tuyến `S12` (OpenStreetMap).
2. **Phụ lục F (`KLTN-FA26AI50-ADAS`) — Triết lý hợp nhất hình học 3D dày cho Edge-GPU (Desktop & Embedded)**: Khai thác năng lực tính toán của `Tesla T4` / `Windows RTX & DirectML` / `Jetson Orin Nano` để chạy đồng thời 3 mạng chuyên biệt tách rời (`YOLOv10s` NMS-free + `StandaloneByteTracker` thuần NumPy + `UFLDv2-R18` `B-Spline/EMA` + `Depth Anything V2 Metric ViT-S` hiệu chuẩn LiDAR) hợp nhất qua `ClothoidDepthVOEngine v5.1` (`KLT VO`, Clothoid bậc 3, `VL2`, `Auto-FOE`) trong ngân sách thời gian thực `25.98 ms` (`38.50 FPS`, `1.70 GB VRAM`).
