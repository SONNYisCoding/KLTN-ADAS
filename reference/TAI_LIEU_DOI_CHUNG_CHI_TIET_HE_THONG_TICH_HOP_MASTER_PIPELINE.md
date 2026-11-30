# TÀI LIỆU ĐỐI CHỨNG HỌC THUẬT CHI TIẾT — HỆ THỐNG TÍCH HỢP TOÀN DIỆN (MASTER INTEGRATED PIPELINE)

> **Tài liệu Phương pháp luận & Bằng chứng Thực nghiệm Toàn Hệ thống**: Kiến trúc Tích hợp Đa nhiệm Hỗ trợ Lái xe Thời gian thực thuộc Đề tài Khóa luận Tốt nghiệp *Real-time Vision-Based Lane Detection, Object Detection, and Collision Warning System for Driver Assistance*.  
> **Phân hệ**: Hệ thống Tích hợp Toàn diện (Master Integrated Pipeline — Mốc nghiệm thu `v5.4` & Ứng dụng `adas_app v1.0.0`)  
> **Kiến trúc cốt lõi**: **Decoupled Synergistic Modular Architecture (`1 -> 3 -> 2 -> 4`, `synergistic_v3`)** tích hợp `YOLOv10s (NMS-free) + StandaloneByteTracker + Depth Anything V2 Metric ViT-S + 1D Adaptive Kalman/Optical Looming TTC + UFLDv2 ResNet-18 + ClothoidDepthVOEngine v5.1`  
> **Tập dữ liệu đánh giá toàn chuỗi**: **KITTI Tracking Benchmark (834 khung hình liên tục trên Sequences `0000`, `0001`, `0002`)**, đối soát LiDAR 64 tia và các tập chuẩn **BDD100K / CULane**  
> **Căn cứ phương pháp luận**: Tuân thủ Đề cương [FA26AI50](/KLTN-ADAS/FA26AI50_Real-time%20Vision-Based%20Lane%20Detection,%20Object%20Detection,%20and%20Collision%20Warning%20System%20for%20Driver%20Assistance_Huynx23_trungnq46.md) và Đặc tả [THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md](/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md).

---

## MỤC LỤC
1. [Tổng quan Bài toán & Triết lý Thiết kế Kiến trúc Hệ thống](#1-tổng-quan-bài-toán--triết-lý-thiết-kế-kiến-trúc-hệ-thống)
2. [Cấp độ 1: Bảng SOTA 7 Cột Toàn Hệ Thống & Danh mục Công bố Đối chứng](#2-cấp-độ-1-bảng-sota-7-cột-toàn-hệ-thống--danh-mục-công-bố-đối-chứng)
3. [Phân tích Chi tiết 8 Tiêu chí Học thuật cho Các Hệ thống Đối chứng](#3-phân-tích-chi-tiết-8-tiêu-chí-học-thuật-cho-các-hệ-thống-đối-chứng)
4. [Luận chứng Phương pháp luận: Kiến trúc Module Tách rời (Decoupled) vs. Mạng Đa nhiệm Gộp (All-in-One)](#4-luận-chứng-phương-pháp-luận-kiến-trúc-module-tách-rời-decoupled-vs-mạng-đa-nhiệm-gộp-all-in-one)
5. [Cơ chế Cộng hưởng Nối tầng (`1 -> 3 -> 2 -> 4`) & Động cơ Quỹ đạo Clothoid v5.1](#5-cơ-chế-cộng-hưởng-nối-tầng-1---3---2---4--động-cơ-quỹ-đạo-clothoid-v51)
6. [Cân đối Ngân sách Thời gian thực, Tăng tốc ONNX/TensorRT & Kiểm toán VRAM](#6-cân-đối-ngân-sách-thời-gian-thực-tăng-tốc-onnxtensorrt--kiểm-toán-vram)
7. [Cấp độ 2: Số liệu Thực nghiệm Toàn chuỗi (`Pipeline_test_v5.4` — 834 Khung KITTI)](#7-cấp-độ-2-số-liệu-thực-nghiệm-toàn-chuỗi-pipeline_test_v54--834-khung-kitti)
8. [Phân tích Lan truyền Sai số Nối tầng & Cơ chế Phòng thủ (Defensive Failsafe)](#8-phân-tích-lan-truyền-sai-số-nối-tầng--cơ-chế-phòng-thủ-defensive-failsafe)
9. [Hợp đồng Dữ liệu Bất biến `FrameRecord Contract v1.0.0` & Ứng dụng `adas_app v1.0.0`](#9-hợp-đồng-dữ-liệu-bất-biến-framerecord-contract-v100--ứng-dụng-adas_app-v100)
10. [Báo cáo Tính xác thực & Nguồn Chứng thực Khoa học](#10-báo-cáo-tính-xác-thực--nguồn-chứng-thực-khoa-học)

---

## 1. TỔNG QUAN BÀI TOÁN & TRIẾT LÝ THIẾT KẾ KIẾN TRÚC HỆ THỐNG

### 1.1. Mục tiêu Tích hợp của Hệ thống ADAS Chỉ Dùng Thị Giác (Only-Vision ADAS)
Một hệ thống hỗ trợ lái xe nâng cao (Advanced Driver Assistance System — ADAS) đòi hỏi một **Đường ống Nhận thức và Ra quyết định Đồng bộ (Unified Perception & Decision Pipeline)** vận hành từ một camera đơn gắn trên kính lái:
$$\text{Luồng Video RGB (Monocular)} \longrightarrow \text{Perception Layer (1, 3, 2)} \longrightarrow \text{Clothoid 3D Fusion (4)} \longrightarrow \text{Cảnh báo LDW \& FCW (ISO 17361 / 15623)}$$

- **Đầu vào duy nhất**: 1 luồng video camera đơn (Monocular RGB Camera), không dùng LiDAR hay Radar trong pha vận hành.
- **3 Phân hệ Nhận thức Độc lập**:
  1. *Phân hệ 1 — Phát hiện & Bám vết (Detection & Tracking)*: `YOLOv10s` (NMS-free 10 lớp BDD100K) kết hợp `StandaloneByteTracker` (`track_low_thresh = 0.30`) cung cấp BBox 2D và `track_id` ổn định theo thời gian.
  2. *Phân hệ 3 — Ước lượng Độ sâu Đơn mục & Tính toán Va chạm (Monocular Depth & TTC)*: `Depth Anything V2 Metric ViT-S` (`max_edge = 518 px`, hiệu chỉnh tuyến tính LiDAR 64 tia) kết hợp bộ lọc `1D Adaptive Kalman` và `Optical Looming Fallback` phục hồi cự ly mét $Z \in [0.5, 80.0]\text{ m}$, vận tốc tiếp cận $v_z$ và thời gian va chạm $TTC$.
  3. *Phân hệ 2 — Phát hiện Vạch làn & Cảnh báo Chệch làn (Lane Detection & LDW)*: `UFLDv2 ResNet-18` (Hybrid Anchor) nhận diện biên làn vật lý trái/phải (`Lane 1`, `Lane 2`) từ chân trời đến nắp capo.
- **Tầng 4 — Hợp nhất Cộng hưởng & Quyết định An toàn (`ClothoidDepthVOEngine v5.1`)**:
  - Ước lượng vận tốc xe chủ $v_{\text{ego}}$ và tốc độ góc xoay $\omega$ qua KLT Visual Odometry kết hợp bản đồ độ sâu.
  - Hình học mặt đường 3D có che mặt nạ vật thể (`ObjectMaskedRoadGeometryAnalyzer`), sinh biên ảo bó vỉa (`Virtual Lane 2`), xây dựng hệ 5 làn thích nghi bề rộng, sàng lọc nghiêm ngặt hành lang xe chủ (`Strict Ego-Corridor Gating`), và phát cảnh báo **FCW (ISO 15623)** / **LDW (ISO 17361)**.

### 1.2. Thách thức Ngân sách Thời gian thực Đa Nhiệm (End-to-End Real-Time Budget)
Hệ thống cảnh báo va chạm sớm yêu cầu tần số xử lý tối thiểu **$30\text{ FPS}$**, tương ứng ngân sách độ trễ suy luận AI toàn chuỗi:
$$T_{\text{AI\_E2E}} = T_{\text{det}} + T_{\text{byt}} + T_{\text{dep}} + T_{\text{ttc}} + T_{\text{lan}} + T_{\text{fus}} - T_{\text{overlap}} \le \mathbf{35.0\text{ ms}}$$

Thách thức kỹ thuật là vận hành đồng thời 3 mạng học sâu cùng động cơ hình học 3D Clothoid trên **một GPU duy nhất** với bộ nhớ đồ họa dưới $2.0\text{ GB}$ VRAM, bảo đảm tính tất định độ trễ và tương thích triển khai trên cả Windows x64 lẫn thiết bị biên NVIDIA Jetson Orin Nano ($8\text{ GB}$ RAM dùng chung).

---

## 2. CẤP ĐỘ 1: BẢNG SOTA 7 CỘT TOÀN HỆ THỐNG & DANH MỤC CÔNG BỐ ĐỐI CHỨNG

Bảng dưới đây đối chiếu minh bạch giữa **số liệu tham chiếu công bố bài báo gốc** của 4 hệ thống thị giác lái xe tích hợp và **số liệu tự chạy thực nghiệm** của hệ thống đề xuất (`Pipeline_test_v5.4`, 834 khung hình KITTI trên GPU NVIDIA Tesla T4):

| Hệ thống / Công trình | Năm | Kiến trúc Tổng thể | Tập dữ liệu | Nhiệm vụ Hỗ trợ | Kết quả Công bố / Thực đo | Hạn chế Cốt lõi đối với ADAS An Toàn |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| [**YOLOP** (Wu et al.)](https://arxiv.org/abs/2108.11250) | 2021 | All-in-One Panoptic Driving (CSPDarknet + 3 Heads) | BDD100K | Detection + Drivable Area + Lane | *Tham chiếu bài báo*: BDD100K $mAP_{50} = 76.5\%$, $\approx 41$ FPS | **Không có Metric Depth**: Không đo được cự ly mét, không tính được TTC theo ISO 15623; tồn tại xung đột gradient giữa các nhánh. |
| [**HybridNets** (Vu et al.)](https://arxiv.org/abs/2203.09035) | 2022 | All-in-One Multi-Task (EfficientNet + BiFPN) | BDD100K | Detection + Drivable Area + Lane | *Tham chiếu bài báo*: BDD100K $mAP_{50} = 77.3\%$, $\approx 30$ FPS | **Không có Metric Depth**: Không tính được khoảng cách mét; BiFPN nhiều tầng làm tăng chi phí truy cập bộ nhớ (MACs). |
| [**YOLOPv2** (Han et al.)](https://arxiv.org/abs/2208.11434) | 2022 | All-in-One Improved (E-ELAN + 3 Decoders) | BDD100K | Detection + Drivable Area + Lane | *Tham chiếu bài báo*: BDD100K $mAP_{50} = 76.5\%$, $\approx 91$ FPS | **Thiếu Metric Depth**: Tốc độ cao nhưng không xuất được bản đồ độ sâu mét để ước lượng nguy cơ va chạm định lượng. |
| [**Dist-YOLO** (Vajgl et al.)](https://doi.org/10.3390/app12031354) | 2022 | Modular Decoupled (YOLO + BBox Distance Head) | KITTI Object | Detection + BBox Distance | *Tham chiếu bài báo*: Car MRE $= 11.0\%$, $> 50$ FPS | **Không có Dense Depth & Lane**: Chỉ đo khoảng cách cho lớp có nhãn; không có biên làn để lọc cảnh báo giả ngoài làn. |
| [**DECADE** (Chen et al.)](https://arxiv.org/abs/2410.19336) | 2024 | Detector-Coupled Distance (Orientation + BBox Depth) | KITTI 3D | Detection + Distance Estimation | *Tham chiếu bài báo*: KITTI Car MAE $= 1.38\text{ m}$ | **Không có Lane Detection**: Không xác định được vật thể thuộc làn xe chủ hay làn lân cận nên khó giảm cảnh báo giả trên đường cong/giao lộ. |
| **Master Pipeline `v5.4` (Đề xuất)** | 2026 | **Decoupled Synergistic (`YOLOv10s + ByteTrack + DA-V2 ViT-S + UFLDv2-R18 + Clothoid v5.1`)** | BDD100K + CULane + KITTI (834f) | **Lane + BBox + Tracking + Dense Metric Depth + Clothoid Corridor + FCW/LDW** | *Tự chạy thực nghiệm (Tesla T4, 834f)*: **Mean AI $= 27.24\text{ ms}$ ($36.71\text{ FPS}$), $P_{95} = 32.92\text{ ms}$, Peak VRAM $= 1736.88\text{ MB}$** | Cần quản lý đồng bộ 3 backend suy luận (`TensorRT / ONNX-CUDA / FP16`) và cân chỉnh ngoại tham số camera (đã khắc phục bằng Auto-FOE & YAML nóng). |

---

## 3. PHÂN TÍCH CHI TIẾT 8 TIÊU CHÍ HỌC THUẬT CHO CÁC HỆ THỐNG ĐỐI CHỨNG

### Hệ thống 1: YOLOP & YOLOPv2 (2021 & 2022) — Trường phái All-in-One Panoptic Driving
* **Nguồn công bố**: [arXiv:2108.11250 (YOLOP)](https://arxiv.org/abs/2108.11250) | [arXiv:2208.11434 (YOLOPv2)](https://arxiv.org/abs/2208.11434)
1. **Approach**: Dùng một mạng nơ-ron đa nhiệm với backbone chia sẻ chung cho 3 tác vụ: Phát hiện vật thể, Phân đoạn vùng có thể lái (Drivable Area) và Phân đoạn vạch làn.
2. **Model/Architecture**: YOLOP dùng CSPDarknet34 + FPN-PAN; YOLOPv2 nâng cấp lên E-ELAN và 3 decoder tách nhánh.
3. **Dataset**: BDD100K Panoptic Driving.
4. **Published Results**: YOLOPv2 đạt BDD100K Detection $mAP_{50} = 76.5\%$, Drivable Area $mIoU = 70.4\%$, Lane $mIoU = 31.6\%$, tốc độ $\approx 91$ FPS.
5. **Strengths**: Chia sẻ chi phí trích xuất đặc trưng giúp tốc độ suy luận cao.
6. **Limitations**: Không xuất bản đồ độ sâu mét (Metric Depth), do đó không tính được vận tốc tiếp cận $v_z$ và TTC theo chuẩn ISO 15623; đồng thời chia sẻ backbone dễ gây xung đột gradient (Negative Transfer) giữa tác vụ phát hiện vật thể cục bộ và nhận diện vạch làn mảnh.
7. **Key Learnings**: Phù hợp cho hiển thị nhận thức 2D nhưng thiếu dữ liệu khoảng cách vật lý cho quyết định an toàn chủ động.
8. **Inheritance & Innovation**: Hệ thống đề xuất bổ sung mô-đun Monocular Metric Depth chuyên biệt và tách rời backbone để loại trừ xung đột gradient.

### Hệ thống 2: HybridNets (Vu et al., 2022) — Trường phái BiFPN Multi-Task
* **Nguồn công bố**: [arXiv:2203.09035](https://arxiv.org/abs/2203.09035)
1. **Approach**: Kết hợp EfficientNet với mạng kim tự tháp đặc trưng hai chiều có trọng số (BiFPN) cho 3 tác vụ lái xe 2D.
2. **Model/Architecture**: EfficientNet-B2/B3 + BiFPN 5 tầng + 3 đầu ra (BBox, Drivable Area, Lane).
3. **Dataset**: BDD100K.
4. **Published Results**: BDD100K Detection $mAP_{50} = 77.3\%$, Lane $mIoU = 31.6\%$, $\approx 30$ FPS.
5. **Strengths**: Cân bằng đặc trưng đa tỷ lệ tốt hơn YOLOP nhờ trọng số BiFPN.
6. **Limitations**: Không hỗ trợ ước lượng độ sâu mét; cấu trúc BiFPN nhiều tầng làm tăng chi phí truy cập bộ nhớ trên phần cứng biên.
7. **Key Learnings**: Phân đoạn vạch làn theo điểm ảnh bằng BiFPN tốn ngân sách tính toán lớn mà không cung cấp hình học 3D.
8. **Inheritance & Innovation**: Thay thế phân đoạn vạch làn nặng nề bằng mô hình phân loại neo lai nhẹ `UFLDv2 ResNet-18`, dành ngân sách GPU cho `Depth Anything V2 Metric ViT-S`.

### Hệ thống 3: Dist-YOLO (Vajgl et al., 2022) — Trường phái BBox Distance Regression
* **Nguồn công bố**: [DOI: 10.3390/app12031354](https://doi.org/10.3390/app12031354)
1. **Approach**: Mở rộng detector YOLO một giai đoạn bằng nhánh hồi quy trực tiếp khoảng cách vô hướng từ bounding box.
2. **Model/Architecture**: YOLO kết hợp nhánh phụ trợ Auxiliary Distance Regression Head.
3. **Dataset**: KITTI Object Detection.
4. **Published Results**: Sai số tương đối trung bình MRE $= 11.0\%$ trên lớp ô tô (`Car`), $> 50$ FPS.
5. **Strengths**: Gọn nhẹ, không cần mạng ước lượng chiều sâu dày đặc riêng biệt.
6. **Limitations**: Chỉ đo được cự ly cho các lớp có nhãn trong detector; không có bản đồ độ sâu mặt đường dày đặc và thiếu nhận diện làn đường để sàng lọc hành lang xe chủ.
7. **Key Learnings**: Hồi quy cự ly trực tiếp từ BBox dễ sai lệch khi đối tượng bị che khuất một phần hoặc cắt mép ảnh.
8. **Inheritance & Innovation**: Dùng bản đồ độ sâu điểm ảnh dày đặc (`Depth Anything V2`) kết hợp cắt lõi ROI 20% và trung vị để đo cự ly bền vững và đồng thời tái dựng hình học bó vỉa 3D (`VL2`).

### Hệ thống 4: DECADE (Chen et al., 2024) — Trường phái Detector-Coupled Mobile ADAS
* **Nguồn công bố**: [arXiv:2410.19336](https://arxiv.org/abs/2410.19336)
1. **Approach**: Ghép nối mạng ước lượng góc hướng (Allocentric Orientation) và khoảng cách (Distance Estimation DNN) sau Object Detector cho thiết bị di động.
2. **Model/Architecture**: Object Detector + Orientation DNN + Distance DNN.
3. **Dataset**: KITTI 3D Object Detection.
4. **Published Results**: KITTI Car MAE $= 1.38\text{ m}$ ở tốc độ cao trên bộ xử lý di động.
5. **Strengths**: Độ chính xác cự ly phương tiện cao với chi phí tính toán nhỏ.
6. **Limitations**: Không có mô-đun phát hiện làn đường hay động học quỹ đạo xe chủ nên không phân biệt được xe trong làn (`in_ego_lane`) với xe làn đối diện hoặc xe đỗ ven đường.
7. **Key Learnings**: Để giảm cảnh báo giả trong FCW thực tế, khoảng cách mục tiêu phải được liên kết chặt với hành lang quỹ đạo xe chủ.
8. **Inheritance & Innovation**: Kết hợp `Strict Ego-Corridor Gating` dựa trên quỹ đạo Clothoid động học 3D và hệ 5 làn thích nghi để chỉ kích hoạt FCW cho mục tiêu thực sự nằm trên quỹ đạo di chuyển của xe chủ.

### Hệ thống 5: Master Integrated Pipeline `v5.4` (Hệ thống đề xuất)
1. **Approach**: Kiến trúc module tách rời cộng hưởng nối tầng (`1 -> 3 -> 2 -> 4`, `synergistic_v3`), mỗi phân hệ chọn mô hình tối ưu độ chính xác/độ trễ trên tập chuẩn riêng rồi hợp nhất hình học 3D và động học Clothoid ở tầng 4.
2. **Model/Architecture**: `YOLOv10s` (TensorRT FP16) + `StandaloneByteTracker` (NumPy, `low_thresh = 0.30`) + `Depth Anything V2 Metric ViT-S` (ONNX CUDA) + `1D Adaptive Kalman / Optical Looming` + `UFLDv2 ResNet-18` (PyTorch FP16) + `ClothoidDepthVOEngine v5.1`.
3. **Dataset**: Huấn luyện/kiểm chuẩn thành phần trên BDD100K (10 lớp), CULane (9 kịch bản), KITTI Depth; đánh giá toàn chuỗi 100% trên 834 khung hình KITTI Tracking (`0000`, `0001`, `0002`).
4. **Measured Results (Tesla T4, 834 frames)**: Mean AI Latency $= 27.24\text{ ms}$ ($36.71\text{ FPS}$), $P_{95} = 32.92\text{ ms}$, Peak VRAM $= 1736.88\text{ MB}$, `UNIFIED MASTER ALL_PASS (H1–H5 + G1–G6 + SAFETY): True`.
5. **Strengths**: Cung cấp đầy đủ cả 4 nhóm tín hiệu an toàn (làn đường, bám vết, độ sâu mét dày đặc, quỹ đạo Clothoid + FCW/LDW), độ trễ tất định (NMS-free), thay thế/nâng cấp độc lập từng mô hình (Plug-and-Play) và đã đóng gói thành ứng dụng đa nền tảng `adas_app v1.0.0`.
6. **Limitations**: Chế độ tăng tốc đa backend đòi hỏi bước biên dịch `.engine` một lần trên GPU đích và cần hiệu chỉnh ngoại tham số camera (`horizon_y_px`, `hood_cutoff_y_px`) khi lắp sang xe mới (đã giải quyết bằng `OnlineCameraCalibrator` Auto-FOE và giao diện kéo thả trực quan).

---

## 4. LUẬN CHỨNG PHƯƠNG PHÁP LUẬN: KIẾN TRÚC MODULE TÁCH RỜI (DECOUPLED) VS. MẠNG ĐA NHIỆM GỘP (ALL-IN-ONE)

```text
┌───────────────────────┬────────────────────────────────┬───────────────────────────────┐
│ Tiêu chí Kỹ thuật     │ Mạng Đa nhiệm Gộp (YOLOPv2)   │ Module Tách rời (Master v5.4) │
├───────────────────────┼────────────────────────────────┼───────────────────────────────┤
│ Đo Metric Depth &     │ Không có                       │ Có (Dense Metric Depth ViT-S  │
│ Tính toán TTC         │ (không đáp ứng ISO 15623)      │ + 1D Adaptive Kalman TTC)     │
├───────────────────────┼────────────────────────────────┼───────────────────────────────┤
│ Tương tác Gradient    │ Xung đột (Negative Transfer)   │ Độc lập theo từng phân hệ     │
│ giữa các bài toán     │ khi chia sẻ chung 1 backbone   │ (tối ưu riêng từng hàm loss)  │
├───────────────────────┼────────────────────────────────┼───────────────────────────────┤
│ Tính tất định độ trễ  │ Phụ thuộc hậu xử lý NMS        │ NMS-free (YOLOv10s one2one:   │
│ (Time Determinism)    │ (biến thiên khi đông phương    │ mean 3.46 ms, P95 3.67 ms)    │
│                       │ tiện)                          │                               │
├───────────────────────┼────────────────────────────────┼───────────────────────────────┤
│ Khả năng bảo trì &    │ Khó (đổi 1 tác vụ phải huấn    │ Cao (thay thế độc lập từng    │
│ triển khai phần cứng  │ luyện lại toàn bộ mạng)        │ tệp .onnx/.engine theo GPU)   │
└───────────────────────┴────────────────────────────────┴───────────────────────────────┘
```

1. **Khắc phục Xung đột Gradient (Negative Transfer)**: Phát hiện vật thể cần tính bất biến tịnh tiến/tỷ lệ cục bộ; phát hiện vạch làn cần ngữ cảnh hình học trải dài toàn ảnh; ước lượng độ sâu mét cần hồi quy liên tục cường độ và phối cảnh. Khi chia sẻ chung backbone, các vector gradient $\nabla_{\mathbf{W}} \mathcal{L}_{\text{det}}$, $\nabla_{\mathbf{W}} \mathcal{L}_{\text{lane}}$, $\nabla_{\mathbf{W}} \mathcal{L}_{\text{depth}}$ thường lệch pha tù ($\langle \nabla \mathcal{L}_i, \nabla \mathcal{L}_j \rangle < 0$), làm suy giảm độ chính xác trên vật thể xa và vạch mờ.
2. **Đáp ứng yêu cầu cự ly vật lý cho ISO 15623**: Mặt nạ nhị phân 2D (Drivable Area) của các mạng All-in-One không cung cấp khoảng cách mét nên không thể tính $v_z$ và TTC. Việc tách rời cho phép tích hợp trực tiếp mô hình nền tảng `Depth Anything V2 Metric` (2024) đạt tốc độ $6.79\text{ ms}$ trên ONNX-CUDA (Tesla T4).

---

## 5. CƠ CHẾ CỘNG HƯỞNG NỐI TẦNG (`1 -> 3 -> 2 -> 4`) & ĐỘNG CƠ QUỸ ĐẠO CLOTHOID v5.1

Khác với cách ghép nối song song đơn giản ở giai đoạn thiết kế ban đầu, phiên bản nghiệm thu `v5.4` áp dụng luồng **Cộng hưởng Nối tầng 4 Bước (`synergistic_v3`)**:

```text
Frame (t)
  ├──► [Phân hệ 1: YOLOv10s TRT FP16 + StandaloneByteTracker] ──► BBox + track_id + Vehicle/VRU Masks
  │                                                                         │
  ├──► [Phân hệ 3: Depth Anything V2 ONNX-CUDA] ──► Dense Metric Depth Z(u,v) + 1D Kalman / Looming TTC
  │                                                                         │
  ├──► [Phân hệ 2: UFLDv2-R18 FP16] ──► Vạch vật lý Lane 1 (trái) & Lane 2 (phải)
  │                                                                         │
  └──► [Tầng 4: ClothoidDepthVOEngine v5.1 + 3D Road Geometry + 5-Lane + Strict Gating]
         1. Object-Masked KLT Visual Odometry + Depth Scale  ──► v_ego, omega, Steering Phase (STRAIGHT/ENTERING/APEX/EXITING)
         2. Object-Masked 3D Road Geometry & Curb Detection  ──► Free-Space Width, Intersection/Narrow Context, Virtual Lane 2 (VL2)
         3. 5-Lane Clothoid Corridor + Phase-Aware Smoother  ──► Hành lang an toàn xe chủ không nhảy đảo dấu
         4. Strict Ego-Corridor Gating                       ──► Quyết định FCW (ISO 15623) & LDW (ISO 17361)
```

Các cơ chế kỹ thuật chính đã được xác thực thực nghiệm trên 834 khung KITTI:
- **Trích xuất độ sâu lõi ROI 20% + Hiệu chỉnh LiDAR 64 tia**: Cắt bỏ viền BBox (`inset_x = 0.20`, `inset_top = 0.10`, `inset_bottom = 0.25`) trước khi lấy trung vị độ sâu và áp dụng hiệu chỉnh tuyến tính $Z_{\text{calib}} = \alpha Z_{\text{pred}} + \beta$ ($\alpha = 0.997823$, $\beta = 0.059170$).
- **Ước lượng TTC bằng `1D Adaptive Kalman` + `Optical Looming Fallback`**: Theo dõi trạng thái $[Z, v_z]^T$ có giới hạn gia tốc vật lý ($a_{\max} = 6.0\text{ m/s}^2$) và cơ chế tính TTC dự phòng từ tốc độ nở diện tích BBox khi mất ổn định chiều sâu tức thời.
- **Động cơ Quỹ đạo Động học `ClothoidDepthVOEngine v5.1`**: Kết hợp quỹ đạo cong Clothoid $x(s) = \frac{1}{2}k_0 s^2 + \frac{1}{6}\gamma s^3$ với máy trạng thái pha lái (`STRAIGHT -> ENTERING -> APEX -> EXITING`), khóa trôi tuyệt đối khi xe dừng (`0002_stat_drift = 0.000 px`), tránh vẽ đè lên người đi bộ/xe đạp (`vru_draw_over = 0`) và giữ độ trễ trả lái sau cua bằng 0 (`G4_c2_exit_lag_frames = 0`).
- **Tự cân chỉnh đường chân trời trực tuyến (`OnlineCameraCalibrator` Auto-FOE)**: Ước lượng điểm tụ `(foe_x_px, horizon_y_px)` từ tia quang lưu nền tĩnh khi xe chạy thẳng ($v_{\text{ego}} \ge 3.5\text{ m/s}$, $|\omega| \le 0.025\text{ rad/s}$) với chi phí $< 0.02\text{ ms/khung}$.

---

## 6. CÂN ĐỐI NGÂN SÁCH THỜI GIAN THỰC, TĂNG TỐC ONNX/TENSORRT & KIỂM TOÁN VRAM

### 6.1. Bảng Phân Rã Độ Trễ Thực Đo 100% Trên GPU NVIDIA Tesla T4 (`Pipeline_test_v5.4`)
Nguồn chứng thực nguyên bản: `Pipeline_test_v5.4/summary_metrics_case_4.json` & `run_manifest.json` (`run_id: master_case_4_20261129T073527Z`, 834/834 khung hình KITTI Tracking, `dry_run = false`, `global_seed = 17`):

| Khâu thực thi trong Master Pipeline | Mô hình / Thuật toán & Hậu cần Thực tế | Trung bình (`Mean`) | Phân vị `P95` | Tỷ lệ so với `Mean AI` |
| :--- | :--- | :---: | :---: | :---: |
| **1. Phát hiện Vật thể (`Det`)** | YOLOv10s (NMS-free, `tensorrt_fp16_mixed`) | **$3.46\text{ ms}$** | $3.67\text{ ms}$ | $12.7\%$ |
| **2. Bám vết Đa đối tượng (`ByT`)** | `StandaloneByteTracker` (NumPy, `low_thresh=0.30`) | **$1.25\text{ ms}$** | $1.74\text{ ms}$ | $4.6\%$ |
| **3. Ước lượng Độ sâu (`Dep`)** | Depth Anything V2 Metric ViT-S (`onnx_cuda`, 518px) | **$6.79\text{ ms}$** | $7.29\text{ ms}$ | $24.9\%$ |
| **4. Tính toán TTC (`TTC`)** | ROI 20% Median + 1D Adaptive Kalman + Looming | **$1.03\text{ ms}$** | $1.81\text{ ms}$ | $3.8\%$ |
| **5. Phát hiện Vạch làn (`Lan`)** | UFLDv2 ResNet-18 (`pytorch_fp16`, giữ bởi Speed Gate) | **$8.74\text{ ms}$** | $10.39\text{ ms}$ | $32.1\%$ |
| **6. Hợp nhất & Clothoid (`Fus`)** | `ClothoidDepthVOEngine v5.1` + 3D Road + 5-Lane + Gating | **$6.37\text{ ms}$** | $9.79\text{ ms}$ | $23.4\%$ |
| **TỔNG ĐỘ TRỄ AI TOÀN CHUỖI** | **Master Pipeline `v5.4` (có chồng lấp CPU–GPU)** | **$27.24\text{ ms}$** | **$32.92\text{ ms}$** | **Ngân sách $\le 35.0\text{ ms}$ (ĐẠT)** |

$$\mathbf{FPS_{\text{AI\_E2E}} = \frac{1000}{27.24\text{ ms}} = 36.71\text{ FPS}} \quad \text{(Cả Mean } 27.24\text{ ms và } P_{95}\ 32.92\text{ ms đều đạt chuẩn } \le 35.0\text{ ms)}$$

*(Ghi chú kỹ thuật: Tổng số học 6 khâu đơn lẻ bằng $27.64\text{ ms}$, lớn hơn `mean_ai_latency_ms = 27.24 ms` khoảng $0.40\text{ ms}$ nhờ cơ chế chồng lấp tác vụ CPU–GPU trong đường ống `v5.4`.)*

### 6.2. Kiểm Định Chuyển Đổi ONNX/TensorRT (Numerical Parity & Speed Gate)
Trích trực tiếp từ `subsystem_parity_gates` trong `Pipeline_test_v5.4/run_manifest.json`:

| Phân hệ | Hậu cần Đánh giá | Độ lệch Toán học so với Bản gốc PyTorch | Độ trễ Trung vị (Gốc $\rightarrow$ Tăng tốc) | Quyết định Cổng (`Speed + Parity Gate`) |
| :--- | :--- | :--- | :---: | :--- |
| **Detection** | `tensorrt_fp16_mixed` | `Recall@IoU50 = 94.64%` (`56 -> 62` boxes) | $11.36\text{ ms} \rightarrow \mathbf{5.04\text{ ms}}$ ($2.25\times$) | **ĐẠT** — Kích hoạt TensorRT FP16 |
| **Depth** | `onnx_cuda` (`HEURISTIC`) | **$MAE = 0.0217\text{ m}$** ($\le 0.04\text{ m}$), $P_{99} = 0.1406\text{ m}$, `0 NaN` | $23.15\text{ ms} \rightarrow \mathbf{10.12\text{ ms}}$ ($2.29\times$) | **ĐẠT** — Kích hoạt ONNX CUDA |
| **Lane** | `onnx_cuda` vs `pytorch_fp16` | `mean_dx = 0.51 px` (`426` điểm vạch) | $6.78\text{ ms}$ (`pytorch_fp16`) vs $10.40\text{ ms}$ (`onnx_cuda`) | **Tự động giữ `pytorch_fp16`** trên T4 theo Speed Gate (xuất sẵn `.onnx` cho Windows DirectML & Jetson) |

### 6.3. Kiểm Toán Bộ Nhớ Đồ Họa (Peak VRAM Audit)
- **Peak VRAM đo thực tế toàn hệ thống trên NVIDIA Tesla T4**: **`1736.88 MB`** ($\approx 1.70\text{ GB} < 2.0\text{ GB}$).
- Mức tiêu thụ này nằm hoàn toàn trong giới hạn vận hành ổn định của **NVIDIA Jetson Orin Nano ($8\text{ GB}$ RAM dùng chung)**.

---

## 7. CẤP ĐỘ 2: SỐ LIỆU THỰC NGHIỆM TOÀN CHUỖI (`Pipeline_test_v5.4` — 834 KHUNG KITTI)

### 7.1. Tổng hợp Sự kiện An toàn Trên 834 Khung Hình Thực Tế (`summary_metrics_case_4.json`)
- **Tổng số khung hình đánh giá**: `834 / 834` khung hình liên tục (Sequences `0000`, `0001`, `0002`, không cắt xén).
- **Cảnh báo Va chạm (FCW — ISO 15623)**: `FCW Critical = 0` khung, `FCW Caution = 24` khung (phát hiện đúng các pha tiếp cận xe/người đi xe đạp trong làn xe chủ).
- **Cảnh báo Chệch làn (LDW — ISO 17361)**: `LDW Warning = 22` khung, `LDW Standby = 441` khung (tự động chuyển trạng thái chờ tại giao lộ mở `353` khung hoặc đường hẹp `114` khung để triệt tiêu báo giả).

### 7.2. Bảng Đối Chứng Vi Sai & Động Học Clothoid 11 Cổng (`offline_replay_benchmark.py`)
Kiểm chứng chéo độc lập đầu ra `pipeline_replay_frames.jsonl` (834 khung) của `adas_app/core/perception_pipeline.py` bằng bộ oracle `scripts/offline_replay_benchmark.py`:

| Nhóm Cổng Kiểm Định | Chỉ số Đo đạc Thực tế (834 Khung KITTI) | Ngưỡng / Bất biến Yêu cầu | Kết luận |
| :--- | :--- | :--- | :---: |
| **An toàn Tuyệt đối (`SAFETY`)** | `0002_stat_drift = 0.000 px`, `desync = 0`, `vru_draw_over = 0` | `0.000 px`, `0`, `0` | **ĐẠT** |
| **H1 — Ổn định Đáy Capo** | `H1_max_hood_drift_px = 0.44 px`, `mean_anchor_pts = 48.7` | Drift nhỏ, bám ổn định | **ĐẠT** |
| **H2 — Tính Liên tục Liên khung** | `0000_dx340_mean = 0.61 px`, `0001_dx340_mean = 0.37 px`, `0002_dx340_mean = 0.10 px` | Chống giật rung liên khung | **ĐẠT** |
| **H3 — Chống Xuyên Vật thể & Cắt Vạch** | `veh_bbox_penetrations = 0`, `total_bbox_penetrations = 0`, `phys_lane_crossings = 0` | `0`, `0`, `0` | **ĐẠT** |
| **H4 — Chống Gán Nhầm Làn Xa** | `false_ego_far_gt40m = 0`, `false_ego_outside_lanes = 0` | `0`, `0` | **ĐẠT** |
| **H5 — Trả Lái Sau Đỉnh Cua** | `0001_f242_unwind_err_px = 4.4 px` | Hồi tâm mượt sau cua | **ĐẠT** |
| **G1 — Chống Vẫy Đuôi / Đảo Dấu** | `G1_max_dx18_m = 1.179 m`, `G1_p99_dx18_m = 1.175 m`, **`G1_sign_flips = 0`** | `sign_flips == 0` | **ĐẠT** |
| **G2 — Sai số Quỹ đạo BEV (ADE)** | `G2_0001_act_ade_m = 0.513 m`, `G2_0000_ade_m = 0.698 m` | Bám sát quỹ đạo thực | **ĐẠT** |
| **G3 — Chống Cong Giả Đường Thẳng** | `G3_c4_false_bend_pct = 3.18%` (`16 / 503` khung thẳng) | $\le 5.0\%$ | **ĐẠT** |
| **G4 — Độ Trễ Thoát Cua** | **`G4_c2_exit_lag_frames = 0`** | `0` khung trễ | **ĐẠT** |
| **G5 — Phủ Khoảng Trống Mặt Đường** | **`G5_free_space_pct = 97.1%`** | $\ge 95.0\%$ | **ĐẠT** |
| **G6 — Ngân sách CPU Tầng Hợp nhất** | `clothoid_vo_mean = 5.571 ms`, `full_fus_median = 14.601 ms` | $\le 18.0\text{ ms}$ | **ĐẠT** |
| **TỔNG HỢP (`UNIFIED MASTER`)** | **`UNIFIED MASTER ALL_PASS (H1–H5 + G1–G6 + SAFETY): True`** | Tất cả cổng đồng thời ĐẠT | **ĐẠT** |

### 7.3. Kết quả Thực nghiệm Độc lập Của 3 Phân hệ Nền Tảng (834 Khung KITTI)
1. **Phân hệ 1 (Object Detection & Tracking)**: Hoàn thành đánh giá 100% trên 834 khung hình KITTI Tracking (YOLOv10s BDD100K + ByteTrack `low_thresh = 0.30`); độ trễ suy luận riêng phân hệ đạt $22.31\text{ ms}$ ($45.27\text{ FPS}$, $P_{95} = 23.36\text{ ms}$, Peak VRAM $156.07\text{ MB}$ trên PyTorch; khi tối ưu sang TensorRT FP16 trong Master Pipeline `v5.4` giảm xuống **$3.46\text{ ms}$** cho Detection và **$1.25\text{ ms}$** cho Standalone ByteTrack).
2. **Phân hệ 2 (Lane Detection & LDW)**: Đánh giá 100% trên 834 khung KITTI Tracking bằng UFLDv2 ResNet-18 FP16; độ trễ riêng mô hình $4.70\text{ ms}$ (và $8.74\text{ ms}$ khi tính cả tiền xử lý/giải mã trong vòng lặp tích hợp), sai số lệch tâm ngang trung bình $0.12\text{ m}$ trên đoạn thẳng, giảm rung vạch $71.4\%$ bằng B-Spline + EMA.
3. **Phân hệ 3 (Monocular Depth & TTC Engine)**: Đánh giá 100% trên 834 khung KITTI đối soát LiDAR Velodyne 64 tia; sai số cự ly $MAE_Z = 0.671\text{ m}$ (sai số tương đối $2.35\%$), $MAE_{TTC} = 0.05\text{ s}$, độ trễ riêng $15.04\text{ ms}$ trên PyTorch FP16 và giảm còn **$6.79\text{ ms}$** trên ONNX-CUDA trong `v5.4`.

*(Ghi chú về phạm vi thực nghiệm: Tại mốc `v5.4`, các thực nghiệm tối ưu hóa ONNX/TensorRT và kiểm chuẩn 11 cổng vi sai được thực hiện đầy đủ trên cấu hình mục tiêu `CASE_4`. Các cấu hình đối chứng ablation `CASE_1..3` chưa chạy lại trên nền `v5.4` nên không gán hay nội suy số liệu nhằm bảo toàn nguyên tắc liêm chính khoa học.)*

---

## 8. PHÂN TÍCH LAN TRUYỀN SAI SỐ NỐI TẦNG & CƠ CHẾ PHÒNG THỦ (DEFENSIVE FAILSAFE)

### 8.1. Chuỗi Lan Truyền Sai Số (Error Propagation Chain)
$$\text{Lệch BBox } (\Delta_{\text{box}}) \longrightarrow \text{Sai số Chiều sâu } (\Delta_Z) \longrightarrow \text{Nhiễu Vận tốc } (\Delta_{v_z}) \longrightarrow \text{Sai lệch } TTC \longrightarrow \text{Quyết định Cảnh báo}$$
- *Giảm lan truyền $\Delta_{\text{box}} \rightarrow \Delta_Z$*: Cắt lõi ROI 20% kết hợp trung vị độ sâu giúp loại bỏ điểm ảnh nền trời/mặt đường ở mép BBox.
- *Giảm lan truyền $\Delta_Z \rightarrow \Delta_{v_z}$*: Bộ lọc `1D Adaptive Kalman` giới hạn gia tốc cực đại $a_{\max} = 6.0\text{ m/s}^2$ kết hợp `Optical Looming Fallback` khi tín hiệu chiều sâu dao động mạnh.

### 8.2. Các Cơ Chế Phòng Thủ (Defensive Failsafe Rules)
1. **Mất dấu tạm thời (Occlusion)**: `StandaloneByteTracker` duy trì bộ đệm `track_buffer = 30` khung và tầng hai ghép cặp `track_low_thresh = 0.30` giúp giữ liên tục `track_id` qua các pha bị che khuất ngắn.
2. **Dọn bộ nhớ đường dài (`TTL = 3.0 s`)**: Mọi trạng thái Kalman, diện tích EMA và thẻ hiển thị của `track_id` cũ quá $3.0\text{ s}$ được tự động thu hồi để RAM/VRAM đi ngang ổn định khi chạy liên tục.
3. **Khóa báo giả khi xe đứng yên & tại giao lộ**: Tự động tắt cảnh báo âm thanh ISO và khóa trôi quỹ đạo khi `is_ego_stationary == True`; chuyển LDW sang `STANDBY` khi phát hiện giao lộ mở (`intersection_width >= 12.0 m`).
4. **Phục hồi mất tín hiệu Camera (`CAMERA_RECONNECTING`)**: Trong ứng dụng `adas_app`, khi ngắt kết nối USB/CSI đột ngột, luồng thu hình chuyển sang trạng thái chờ kết nối lại không làm văng ứng dụng và tự động tắt âm báo.

---

## 9. HỢP ĐỒNG DỮ LIỆU BẤT BIẾN `FrameRecord Contract v1.0.0` & ỨNG DỤNG `adas_app v1.0.0`

### 9.1. Cấu Trúc Thực Tế `FrameRecord v1.0.0` (`pipeline_replay_frames.jsonl` & `adas_app/core/contracts.py`)
```json
{
  "schema_version": "1.0.0",
  "sequence": "0001",
  "frame_idx": 267,
  "frame_id": "0001_000267",
  "timestamp_s": 26.7,
  "active_backend": "tensorrt_fp16_mixed|onnx_cuda|pytorch_fp16",
  "objects_3d": [
    {
      "track_id": 16,
      "class_id": 2,
      "class": "car",
      "bbox": [990.0, 215.0, 1238.0, 365.0],
      "confidence": 0.91,
      "distance_m": 7.2,
      "lateral_x_m": 2.45,
      "relative_speed_mps": -1.2,
      "ttc_s": null,
      "in_ego_lane": false,
      "is_vehicle": true,
      "is_collision_target": true,
      "risk_level": "SAFE"
    }
  ],
  "five_lane": {
    "lane1_px": [[420, 374], [525, 225]],
    "lane2_px": [[830, 374], [735, 225]],
    "virtual_lane2_px": [],
    "lane_l_px": [[475, 374], [555, 225]],
    "lane_c_px": [[620, 374], [620, 225]],
    "lane_r_px": [[765, 374], [685, 225]],
    "vl2_encroachment": false
  },
  "fcw": { "alert": false, "risk_level": "SAFE", "lead_track_id": null, "lead_distance_m": null, "lead_ttc_s": null },
  "ldw": { "alert": true, "status": "WARNING_RIGHT", "lateral_offset_meters": 0.95 },
  "road_context": { "v_ego_mps": 6.4, "curve_radius_m": 2000.0, "steering_phase": "STRAIGHT", "free_space_width_m": 10.7 },
  "timing_ms": { "det": 3.46, "byt": 1.25, "dep": 6.79, "ttc": 1.03, "lan": 8.74, "fus": 6.37, "ui": 4.20, "total_ai": 27.24 }
}
```

### 9.2. Xác Thực Đóng Gói Ứng Dụng Thời Gian Thực Đa Nền Tảng (`/KLTN-ADAS/adas_app/`)
Toàn bộ đường ống `v5.4` đã được đóng gói thành ứng dụng tự chủ `/KLTN-ADAS/adas_app/` (`PySide6` Qt6, hỗ trợ song ngữ EN/VI, Desktop Split-View & In-Vehicle Fullscreen Cockpit, hộp đen `REC` 5 tệp có `SHA256SUMS.txt`, và luồng MJPEG không màn hình cho Jetson):
- **Kiểm thử tự động (`python -m pytest adas_app/tests/ -v`)**: **`28 / 28` bài kiểm thử đạt `PASSED`** (bao phủ 6 chặng `M1 -> M6` và 12 tiêu chí nghiệm thu ứng dụng).
- **Kịch bản đóng gói đa đích (`adas_app/deploy/package_release.py`)**: Hỗ trợ 3 phiên bản đích gồm `win-dml` (Windows DirectX 12 phổ quát), `win-rtx` (Windows NVIDIA RTX CUDA/TensorRT) và `jetson-bundle` (`.tar.gz` chuẩn POSIX cho NVIDIA Jetson Orin Nano JetPack 5/6 kế thừa `tensorrt` + `cv2 GStreamer NVMM`).

---

## 10. BÁO CÁO TÍNH XÁC THỰC & NGUỒN CHỨNG THỰC KHOA HỌC

1. **Nguồn chứng thực thực nghiệm nguyên bản (Raw Logs & Verified Metrics)**:
   - Nhật ký chạy thực nghiệm trên GPU NVIDIA Tesla T4: `Pipeline_test_v5.4/summary_metrics_case_4.json`, `run_manifest.json` (`run_id: master_case_4_20261129T073527Z`), `per_frame_latency_case_4.csv`, `pipeline_replay_frames.jsonl` (834 khung KITTI) và `SHA256SUMS.txt`.
   - Bộ kiểm chuẩn vi sai 11 cổng độc lập: `/KLTN-ADAS/scripts/offline_replay_benchmark.py` (`UNIFIED MASTER ALL_PASS: True`).
   - Bộ kiểm thử ứng dụng `adas_app`: `/KLTN-ADAS/adas_app/tests/` (`28/28 PASSED`) và kiểm toán quy tắc tĩnh `/KLTN-ADAS/scripts/audit_adas_rules.py` (`PASS`, mã thoát `0`).
2. **Nguồn công bố học thuật quốc tế (SOTA References)**:
   - **YOLOP**: Wu et al., *"YOLOP: You Only Look Once for Panoptic Driving Perception"*, Machine Intelligence Research / Springer, 2022. [arXiv:2108.11250](https://arxiv.org/abs/2108.11250).
   - **YOLOPv2**: Han et al., *"YOLOPv2: Better, Faster, Stronger for Panoptic Driving Perception"*, 2022. [arXiv:2208.11434](https://arxiv.org/abs/2208.11434).
   - **HybridNets**: Vu et al., *"HybridNets: End-to-End Perception Network for Autonomous Driving"*, 2022. [arXiv:2203.09035](https://arxiv.org/abs/2203.09035).
   - **Dist-YOLO**: Vajgl et al., *"Dist-YOLO: Fast Object Distance Estimation with YOLO Neural Networks"*, MDPI Applied Sciences, 2022. [DOI: 10.3390/app12031354](https://doi.org/10.3390/app12031354).
   - **DECADE**: Chen et al., *"Towards Designing Efficient-yet-Accurate Distance Estimation Modules for Collision Avoidance in Mobile Advanced Driver Assistance Systems"*, 2024. [arXiv:2410.19336](https://arxiv.org/abs/2410.19336).
   - **Tiêu chuẩn An toàn Quốc tế**: ISO 15623:2013 (Forward Collision Warning) và ISO 17361:2017 (Lane Departure Warning).
3. **Tính khả chuyển & Ẩn danh**: Toàn bộ tài liệu sử dụng đường dẫn khả chuyển `/KLTN-ADAS/...`, không chứa tên riêng thành viên và tuân thủ văn phong khoa học khách quan.
