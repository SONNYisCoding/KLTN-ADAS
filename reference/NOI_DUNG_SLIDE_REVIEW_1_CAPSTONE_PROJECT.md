# Báo cáo Học thuật & Toàn văn Nội dung Slide Review 1 Khóa luận Tốt nghiệp (Capstone Project)

> **Căn cứ pháp lý & học thuật**:
> 1. Đề cương đăng ký KLTN chính thức: **FA26AI50** — *"Real-time Vision-Based Lane Detection, Object Detection, and Collision Warning System for Driver Assistance"*.
> 2. Khung chuẩn hướng dẫn Review 1 từ Giảng viên hướng dẫn ([Slide Review Capstone Project.md](file:///e:/KLTN-ADAS/Slide%20Review%20Capstone%20Project.md)).
> 3. Cơ sở mã nguồn thực nghiệm & Hợp đồng giao diện chuẩn hóa: Gói `src/adas_baselines/`.

---

## 📑 MỤC LỤC CHI TIẾT THEO CHUỖI LOGIC HỌC THUẬT

1. [Slide 1 & 2: Thông tin Đề tài & Phân công Thành viên](#1-slide-1--2-thông-tin-đề-tài--phân-công-thành-viên)
2. [Slide 3: Problem Statement — Bài toán Cần Giải quyết & Luồng AI Pipeline](#2-slide-3-problem-statement--bài-toán-cần-giải-quyết--luồng-ai-pipeline)
3. [Slide 4: Research Questions & Research Gap](#3-slide-4-research-questions--research-gap)
4. [Slide 5: Related Work & SOTA (Bảng So sánh Nghiên cứu Tiên phong)](#4-slide-5-related-work--sota-bảng-so-sánh-nghiên-cứu-tiên-phong)
5. [Slide 6: Baseline Models — Phân hệ Làn đường (Quân phụ trách)](#5-slide-6-baseline-models--phân-hệ-làn-đường-quân-phụ-trách)
6. [Slide 7: Baseline Models — Phân hệ Vật thể & Bám vết (Triết phụ trách)](#6-slide-7-baseline-models--phân-hệ-vật-thể--bám-vết-triết-phụ-trách)
7. [Slide 8: Baseline Models — Phân hệ Độ sâu & TTC (Khang phụ trách)](#7-slide-8-baseline-models--phân-hệ-độ-sâu--ttc-khang-phụ-trách)
8. [Slide 9: Proposed Method — Phương pháp Đề xuất & Điểm Mới Cải tiến](#8-slide-9-proposed-method--phương-pháp-đề-xuất--điểm-mới-cải-tiến)
   - [8.1. Đề xuất của Quân (Lane Track — UFLDv2 Anchor-based)](#81-đề-xuất-của-quân-lane-track--ufldv2-anchor-based)
   - [8.2. Đề xuất của Triết (Detection Track — YOLOv10 NMS-free & ByteTrack)](#82-đề-xuất-của-triết-detection-track--yolov10-nms-free--bytetrack)
   - [8.3. Đề xuất của Khang (Depth & TTC Track — Depth Anything V2 & FCW 3-Levels)](#83-đề-xuất-của-khang-depth--ttc-track--depth-anything-v2--fcw-3-levels)
   - [8.4. Khung Tích hợp Đa nhiệm Đồng bộ `IntegratedPipeline`](#84-khung-tích-hợp-đa-nhiệm-đồng-bộ-integratedpipeline)
9. [Slide 10: Dataset & Data Engineering (Quy trình Xử lý Dữ liệu Riêng biệt)](#9-slide-10-dataset--data-engineering-quy-trình-xử-lý-dữ-liệu-riêng-biệt)
   - [9.1. Phân hệ Quân (CULane Dataset & Line IoU Preprocessing)](#91-phân-hệ-quân-culane-dataset--line-iou-preprocessing)
   - [9.2. Phân hệ Triết (BDD100K 10 Classes & Disjoint Manifests Chống Leakage)](#92-phân-hệ-triết-bdd100k-10-classes--disjoint-manifests-chống-leakage)
   - [9.3. Phân hệ Khang (KITTI LiDAR & CARLA Optical Simulation)](#93-phân-hệ-khang-kitti-lidar--carla-optical-simulation)
10. [Slide 11: Evaluation Strategy — Chiến lược Đánh giá, Ablation Study & Error Analysis](#10-slide-11-evaluation-strategy--chiến-lược-đánh-giá-ablation-study--error-analysis)
   - [10.1. Bộ Metrics Đánh giá Độc lập của 3 Thành viên](#101-bộ-metrics-đánh-giá-độc-lập-của-3-thành-viên)
   - [10.2. Kế hoạch Ablation Study & Phân tích Lỗi (Error Analysis)](#102-kế-hoạch-ablation-study--phân-tích-lỗi-error-analysis)
11. [Slide 12: Project Plan & Tiến độ Gantt Chart (09/2026 – 03/2027)](#11-slide-12-project-plan--tiến-độ-gantt-chart-092026--032027)
12. [Slide 13: Kế hoạch Viết Bài Báo Khoa học (Paper Plan)](#12-slide-13-kế-hoạch-viết-bài-báo-khoa-học-paper-plan)
13. [Slide 14: Risks, Challenges & Mitigation Plan (Quản lý Rủi ro)](#13-slide-14-risks-challenges--mitigation-plan-quản-lý-rủi-ro)
14. [Slide 15: Expected Outcomes — Kết quả & Sản phẩm Bàn giao](#14-slide-15-expected-outcomes--kết-quả--sản-phẩm-bàn-giao)
15. [Slide 16: Conclusion — Tổng kết 8 Câu hỏi Cốt lõi](#15-slide-16-conclusion--tổng-kết-8-câu-hỏi-cốt-lõi)
16. [Slide 17: Thank You & Q&A — Lời Cảm Ơn & Phiên Chất Vấn](#16-slide-17-thank-you--qa--lời-cảm-ơn--phiên-chất-vấn)

---

## 1. SLIDE 1 & 2: THÔNG TIN ĐỀ TÀI & PHÂN CÔNG THÀNH VIÊN

### Slide 1: Title (Trang Bìa)
* **Tên đề tài (Tiếng Anh)**: Real-time Vision-Based Lane Detection, Object Detection, and Collision Warning System for Driver Assistance
* **Tên đề tài (Tiếng Việt)**: Hệ thống hỗ trợ lái xe thời gian thực dựa trên thị giác máy tính: nhận diện làn đường, vật cản và cảnh báo va chạm
* **Mã đề tài**: **FA26AI50**
* **Chuyên ngành**: Trí tuệ Nhân tạo (Artificial Intelligence) — Khóa luận Tốt nghiệp 09/2026 – 03/2027
* **Giảng viên hướng dẫn (Supervisors)**:
  1. **Thầy Nguyễn Xuân Huy** (Email: `Huynx23@fe.edu.vn` | SĐT: `094 3199 979`)
  2. **Thầy Nguyễn Quốc Trung** (Email: `trungnq46@fe.edu.vn` | SĐT: `0979 350 707`)

### Slide 2: Team Information (Cơ cấu & Trách nhiệm Kỹ thuật)
| STT | Họ và Tên | MSSV | Vai trò | Nhiệm vụ Kỹ thuật Cốt lõi Chịu trách nhiệm |
| :---: | :--- | :---: | :---: | :--- |
| 1 | **Nguyễn Trần Minh Quân** | `SE194342` | **Leader** | • Nghiên cứu & triển khai Phân hệ **Lane Detection** (CULane, Canny-Hough, UFLDv2).<br>• Kiến trúc hóa bộ điều phối `IntegratedPipeline`, quản lý mã nguồn chung. |
| 2 | **Nguyễn Minh Triết** | `SE194257` | **Member** | • Nghiên cứu & triển khai Phân hệ **Object Detection & Tracking** (BDD100K 10 classes, YOLOv10 NMS-free, ByteTrack).<br>• Tối ưu hóa Trade-off Pareto 4 chiều ($mAP$, Latency, FPS, VRAM). |
| 3 | **Đỗ Khang** | `SE196305` | **Member** | • Nghiên cứu & triển khai Phân hệ **Monocular Metric Depth & TTC** (KITTI, Depth Anything V2).<br>• Xây dựng thuật toán tính toán $TTC$ và logic cảnh báo va chạm trước (FCW 3-Levels). |

---

## 2. SLIDE 3: PROBLEM STATEMENT — BÀI TOÁN CẦN GIẢI QUYẾT & LUỒNG AI PIPELINE

### 2.1. Bối cảnh Thực tế & Nhu cầu Cấp thiết
* **Thực trạng**: Tai nạn giao thông đường bộ do mất tập trung, lệch làn không chủ ý và không làm chủ khoảng cách khi xe phía trước phanh gấp là nguyên nhân hàng đầu gây thương vong.
* **Hạn chế của giải pháp cảm biến đắt tiền**: Các hệ thống ADAS dựa vào cụm cảm biến Radar/LiDAR có giá thành rất cao ($>\$5.000$) và thường gặp hiện tượng **cảnh báo giả hoặc kích hoạt phanh gấp (Phantom Braking)** do sóng radar phản xạ mạnh từ các vật thể kim loại phẳng trên mặt đường như nắp cống (*manhole covers*) hoặc khe co giãn mố cầu (*bridge expansion joints*).
* **Mục tiêu bài toán**: Xây dựng một hệ thống ADAS tích hợp đa nhiệm toàn trình **chỉ sử dụng 01 Camera RGB đơn (Monocular Camera)** gắn kính lái kết hợp bộ xử lý AI nhúng (**tổng chi phí phần cứng biên $<\$800$**), tận dụng **hiểu biết ngữ nghĩa hình ảnh (Vision Semantics)** để triệt tiêu báo động giả và đảm bảo xử lý thời gian thực $\ge 30\text{ FPS}$ ($\text{p95} < 33\text{ ms}$).

### 2.2. Sơ đồ Luồng AI Pipeline Toàn trình (Input $\rightarrow$ AI Pipeline $\rightarrow$ Output)

```mermaid
flowchart LR
    In["📹 INPUT<br>• 1x Monocular RGB Video (720p @ 30 FPS)"] --> Pipe["⚡ ADAS AI PIPELINE (IntegratedPipeline)"]
    
    subgraph Pipe ["⚡ ĐIỀU PHỐI ĐA NHIỆM LIÊN HOÀN"]
        direction TB
        M1["🛣️ Lane Branch (UFLDv2)<br>-> Vạch trái / Vạch phải"]
        M2["🚗 Detection & Track Branch (YOLOv10s + ByteTrack)<br>-> 10 classes BBox + Track ID"]
        M3["📏 Depth & TTC Branch (DepthAnything + ttc.py)<br>-> Metric Depth Z + TTC = Z / v_z"]
        Merge["📦 Data Contract Merge v1.0<br>-> Gộp FrameRecord đồng nhất"]
        M1 --> Merge
        M2 --> Merge
        M3 --> Merge
    end
    
    Pipe --> Out["🎬 OUTPUT & HỖ TRỢ LÁI XE<br>• HUD Overlay: Vạch làn + BBox + Inset Depth Heatmap<br>• Visual & Audio Alerts: Cảnh báo FCW (Safe/Warning/Critical)<br>• Latency p95 < 33ms, FPS >= 30"]
```

* **Input**: Luồng khung hình video RGB liên tục ($1280 \times 720$ @ 30 FPS) từ camera hành trình phía trước xe.
* **AI Pipeline**: 3 mô hình Deep Learning xử lý song song/tuần tự tối ưu bộ nhớ VRAM, kết xuất dữ liệu qua chuẩn hợp đồng bất biến `FrameRecord contract v1.0`.
* **Output**: Giao diện hiển thị thời gian thực (HUD Overlay) và tín hiệu cảnh báo thị giác/âm thanh đa cấp độ khi phát hiện nguy cơ va chạm.

### 2.3. Cơ chế Ra Quyết định An toàn (Safety Decision) & Trực quan hóa AR Cockpit HUD
1. **Phân hệ Quyết định An toàn (Safety Decision Engine — Chuẩn ISO 15623)**:
   * **Phân cấp Cảnh báo Va chạm Trước (FCW — 3 Levels)**:
     * 🟢 **SAFE**: $TTC > 3.0\text{s}$ hoặc Cự ly $Z > 30\text{m}$ (Vùng lưu thông an toàn).
     * 🟡 **WARNING**: $1.5\text{s} < TTC \le 3.0\text{s}$ (Cảnh báo chú ý bằng âm thanh nhịp chậm và viền vàng).
     * 🔴 **CRITICAL**: $TTC \le 1.5\text{s}$ (Báo động khẩn cấp bằng tín hiệu đỏ nhấp nháy, chuẩn hóa trên thời gian phản xạ tài xế $0.9\text{s}$ + trễ kích hoạt phanh cơ học $0.5\text{s}$).
   * **Lọc Mục tiêu Trọng tâm (Primary Threat / Lead Vehicle Selection)**:
     * Quét toàn bộ danh sách bboxes nằm trong hành lang di chuyển của làn xe (in-lane driving corridor).
     * Lọc tìm xe dẫn đầu nguy hiểm nhất theo tiêu chí kép: $\min(TTC)$ và $\min(Z)$ để ghim nhãn cảnh báo ưu tiên hàng đầu (ví dụ: `Lead Target: Track #02 | 16.2m | TTC: 1.4s`).
   * **Cự ly Phanh An toàn Động theo Vận tốc Xe Chủ ($v_{\text{ego}}$)**:
     * Tiếp nhận vận tốc di chuyển thực tế từ cảm biến GPS / CAN Bus ô tô (ví dụ: $62\text{ km/h}$).
     * Tính toán khoảng cách an toàn biến thiên: $d_{\text{safe}} = v_{\text{ego}} \cdot t_{\text{react}} + \frac{v_{\text{ego}}^2}{2\mu g}$, thích ứng linh hoạt giữa môi trường đô thị (tốc độ thấp) và cao tốc (tốc độ cao), khắc phục hoàn toàn điểm yếu cảnh báo giả của các hệ thống dùng ngưỡng khoảng cách cố định (Fixed Distance Threshold).
   * **Cảnh báo Lệch làn Chủ động (LDW Alert)**:
     * Nhận giá trị độ lệch tâm ngang xe chủ $y_{\text{offset}}$ từ mô hình UFLDv2.
     * Kích hoạt tín hiệu cảnh báo chệch làn khi $|y_{\text{offset}}| > 0.45\text{m}$ mà người lái không bật đèn xi-nhan.
2. **Giao diện Trực quan hóa Buồng lái (AR Cockpit HUD & Telemetry List)**:
   * **Lớp phủ Đồ họa Tăng cường (AR Overlay)**: Dải hành lang an toàn mặt đường màu xanh Cyan (Drivable Corridor Polygon), vạch ranh giới làn đường Neon B-Spline chống rung lắc, Hộp giới hạn 3D (3D BBox) cho phương tiện.
   * **Bảng Đo lường Hành trình (Object Telemetry Panel)**: Liệt kê danh sách các vật thể phía trước xếp thứ tự theo cự ly tiệm cận (ví dụ: các mốc thực tế $16\text{m}, 40\text{m}, 63\text{m}, 90\text{m}$), đồng hồ hiển thị vận tốc tức thời ($62\text{ km/h}$) và thẻ huy hiệu an toàn trực quan (`SAFE DIST`, `WARN`, `CRITICAL`).
   * **Cam kết Tiêu chuẩn Biên Công nghiệp**: Đạt thông lượng $\ge 30\text{ FPS}$ và độ trễ phân vị $\text{p95} < 33.3\text{ ms}$ trên Kit AI nhúng NVIDIA Jetson Orin Nano ($<\$800$).

---

## 3. SLIDE 4: RESEARCH QUESTIONS & RESEARCH GAP

### 3.1. Câu hỏi Nghiên cứu (Research Questions)
* 🎯 **Main Research Question (RQ Chính)**:
  > *"Làm thế nào để tích hợp đồng thời 3 tác vụ thị giác máy tính nặng (Phát hiện làn đường, Phát hiện & bám vết vật thể, Ước lượng độ sâu đơn ảnh & tính TTC) trên luồng camera đơn RGB nhằm đạt độ chính xác cảnh báo va chạm cao mà vẫn duy trì thông lượng thời gian thực $\ge 30\text{ FPS}$ và độ trễ phân vị $\text{p95} < 33\text{ ms}$ trên GPU biên thương mại?"*
* 📌 **Sub Research Questions (RQ Phụ)**:
  - **Sub-RQ1 (Lane — Quân)**: *"Làm thế nào để phương pháp phân loại neo hàng (Row-based anchor classification) duy trì F1-score $> 75\%$ trên tập CULane trong điều kiện ánh sáng yếu, che khuất và bóng râm mà không tốn chi phí tính toán như mạng phân vùng điểm ảnh (Segmentation) truyền thống?"*
  - **Sub-RQ2 (Detection & Tracking — Triết)**: *"Kiến trúc không sử dụng NMS (NMS-free Dual Label Assignment) của YOLOv10 kết hợp với bộ lọc ByteTrack mang lại ưu thế định lượng như thế nào về độ trễ $\text{p95 Latency}$ và độ ổn định ID bám vết so với các baseline YOLOv8/YOLOv11 trên tập BDD100K 10 lớp?"*
  - **Sub-RQ3 (Depth & TTC — Khang)**: *"Mô hình nền tảng Depth Anything V2 có thể ước lượng bản đồ khoảng cách Metric (mét) với sai số tuyệt đối $\text{AbsRel} < 0.12$ từ camera đơn không cần cảm biến LiDAR để tính toán $TTC = \frac{Z}{v_z}$ phục vụ cảnh báo sớm trước va chạm $\ge 1.5\text{ giây}$ hay không?"*

### 3.2. Khoảng trống Nghiên cứu (Research Gap)
1. **Sự rời rạc trong các nghiên cứu trước (Task Isolation Gap)**: Các công trình SOTA hiện nay chỉ nghiên cứu đơn lẻ một bài toán (chỉ làm Detection, hoặc chỉ làm Lane, hoặc chỉ làm Depth). Rất hiếm công trình tích hợp đầy đủ cả 3 tác vụ thành một chu trình khép kín từ Perception đến Cảnh báo va chạm thực tế (FCW) dựa trên camera đơn.
2. **Nút thắt cổ chai độ trễ thời gian thực (Latency Bottleneck Gap)**: Các mô hình Monocular Depth SOTA (Depth Anything V2, Metric3D) có độ chính xác rất cao nhưng kích thước nặng, khó ghép nối với mạng phát hiện vật thể mà vẫn giữ được tốc độ $\ge 30\text{ FPS}$.
3. **Thiếu chuẩn hóa giao diện dữ liệu (Data Contract Gap)**: Trong các hệ thống đa nhiệm tích hợp, việc không đồng bộ định dạng dữ liệu giữa các module dẫn đến rò rỉ bộ nhớ (VRAM Leak) và sai lệch thời gian thực (`timestamp synchronization error`).

---

## 4. SLIDE 5: RELATED WORK & SOTA (BẢNG SO SÁNH NGHIÊN CỨU TIÊN PHONG)

| Paper / Nghiên cứu | Năm | Tác giả / Tổ chức | Phương pháp / Mô hình | Tập Dữ liệu | Độ đo (Metrics) | Kết quả Đạt được | Hạn chế Cốt lõi |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| **YOLOv10** | 2024 | Ao Wang et al. (Tsinghua Univ.) | NMS-free Dual Label Assignment + Consistent Matching Metric | COCO / BDD100K | mAP@50-95, Latency | • YOLOv10s: 46.3% mAP<br>• Triệt tiêu độ trễ NMS ($2 \sim 4\text{ms}$) | Chưa tích hợp bộ bám vết Tracking ID dài hạn cho bài toán ADAS. |
| **ByteTrack** | 2022 | Yifu Zhang et al. (HKU) | Association via Low-Score Detection Boxes | MOT17 / MOT20 | MOTA, IDF1, FPS | • MOTA: 80.3<br>• Tốc độ: 30 FPS CPU | Phụ thuộc hoàn toàn vào chất lượng BBox của mạng phát hiện đầu vào. |
| **UFLDv2** | 2022 | Zequn Qin et al. (Zhejiang Univ.) | Ultra-Fast Deep Lane Detection via Row-based Classification | CULane, TuSimple | F1-score, FPS | • CULane F1: 76.2%<br>• Tốc độ: > 150 FPS | Kém chính xác khi vạch kẻ bị mờ hoàn toàn hoặc góc cua quá gắt ($> 90^\circ$). |
| **CLRNet** | 2022 | Tusimple Lab | Cross Layer Refinement Network for Lane Detection | CULane | F1-score: 79.6% | • SOTA về độ chính xác F1 | Kiến trúc FPN đa tầng nặng, tốc độ chỉ đạt $\approx 35\text{ FPS}$. |
| **Depth Anything V2** | 2024 | Lihe Yang et al. (TikTok / HKUST) | Monocular Depth Estimation Foundation Model (ViT) | Synthetic + Real Datasets | AbsRel, RMSE, $\delta_1$ | • AbsRel: 0.075<br>• Độ chi tiết biên độ sâu vượt trội | Là độ sâu tương đối (Relative Depth), cần căn chỉnh tỷ lệ Metric Depth (mét). |
| **YOLOPv2** | 2022 | D. Han et al. | Multitask Network (Panoptic Driving Perception) | BDD100K | mAP, Accuracy, mIoU | • Chạy chung 1 backbone 3 nhánh | Hiện tượng suy giảm độ chính xác do cạnh tranh gradient giữa các tác vụ (Gradient Conflict). |

---

## 5. SLIDE 6: BASELINE MODELS — PHÂN HỆ LÀN ĐƯỜNG (QUÂN PHỤ TRÁCH)

### 5.1. Bảng Đối Chiếu Thực Nghiệm SOTA CULane Benchmark
| Mô hình / Baseline | Năm | Bài báo Quốc tế | Cơ chế Kiến trúc | CULane F1 (%) | Tốc độ (FPS / Latency) | VRAM / Chi phí | Đánh giá & Quyết định |
| :--- | :---: | :---: | :--- | :---: | :---: | :---: | :--- |
| **Canny-Hough** | - | Cổ điển | Sobel Edge + ROI Hình thang | < 40.0% | > 100 FPS (~8.0 ms) | Không đáng kể | **LOẠI**: Thất bại khi bóng cây, chói sáng |
| **SCNN** | 2018 | [CVPR 2018](https://arxiv.org/abs/1712.06080) | Spatial CNN Slice-by-Slice | 71.60% | ~7.5 FPS (133.0 ms) | Nặng, tuần tự | **LOẠI**: Xử lý tuần tự nghẽn sâu pipeline |
| **RESA** | 2021 | [AAAI 2021](https://arxiv.org/abs/2012.15456) | Recurrent Feature Aggregation | 75.30% | ~25 FPS (40.0 ms) | Chiếm trọn 33ms | **LOẠI**: Trễ quá cao, hết chỗ cho Detection |
| **CLRNet (DLA-34)** | 2022 | [CVPR 2022](https://arxiv.org/abs/2203.10350) | Cross Layer Refinement | **80.56%** | ~35 FPS (28.5 ms) | 1.1 GB VRAM | **LOẠI CHO EDGE**: Quá nặng cho đa nhiệm |
| **LaneATT (R18)** | 2021 | [CVPR 2021](https://arxiv.org/abs/2010.12035) | 2D Anchor-based Attention | 76.68% | ~140 FPS (7.1 ms) | Nhẹ, hội tụ nhanh | **ĐỐI CHỨNG TỐT**: Mốc anchor tiêu chuẩn |
| **UFLDv2 (ResNet-18)** | 2022 | [IEEE TPAMI](https://arxiv.org/abs/2206.07389) | **Row-based Anchor Classification** | **76.50%** | **> 150-322 FPS (~4.0 ms)** | **< 250 MB VRAM** | **CHỌN MASTER PIPELINE**: Siêu nhẹ, trễ 4.0ms |

### 5.2. Luận Chứng Khoa Học & Phân Bổ Ngân Sách Thời Gian Thực
1. **Nguyên lý Row-based Anchor Classification**: Rời rạc hóa bài toán phân vùng điểm ảnh nặng nề thành việc chọn ô cột trên $N_{\text{row}} = 72$ dòng quét ngang ($C \times 72 \times 101$). Tiền đề hình học giúp cắt giảm **$90\%$ khối lượng tính toán** so với segmentation tuần tự (SCNN).
2. **Vì sao loại CLRNet và RESA?**: CLRNet F1 đạt $80.56\%$ nhưng ngốn $1.1\text{ GB}$ VRAM và mất $28.5\text{ ms}$; RESA mất $40.0\text{ ms}$. Trong hệ thống ADAS đa nhiệm toàn trình ($T \le 33.3\text{ ms} \iff \ge 30\text{ FPS}$), nếu phân hệ Lane chiếm $28 \sim 40\text{ ms}$ thì toàn pipeline sẽ sập xuống dưới $10 \sim 15\text{ FPS}$.
3. **Cải tiến Kế thừa**: Khắc phục nhược điểm góc cua gắt ($> 90^\circ$) của UFLDv2 bằng thuật toán nội suy **B-Spline Smoothing**, triệt tiêu rung giật vạch qua các frame.
4. **Phân bổ Ngân sách Thời gian thực**: UFLDv2 chỉ tiêu tốn **$4.0\text{ ms}$** (chiếm đúng $11\%$ ngân sách $33.3\text{ ms}$), giải phóng $29.3\text{ ms}$ cho Object Detection ($7.15\text{ ms}$), ByteTrack ($13.85\text{ ms}$) và Depth ($12.0\text{ ms}$).

---

## 8. SLIDE 9: BASELINE MODELS — PHÂN HỆ VẬT THỂ & BÁM VẾT (TRIẾT PHỤ TRÁCH)

### 8.1. Bảng Đối Chiếu Thực Nghiệm COCO & BDD100K Benchmark
| Mô hình / Detector | Năm | Bài báo Quốc tế | Cơ chế Gán nhãn & NMS | mAP₅₀ (BDD / COCO) | Inference + NMS Latency | Biến thiên trễ p95 | Quyết định |
| :--- | :---: | :---: | :--- | :---: | :---: | :---: | :--- |
| **YOLOv8s** | 2023 | Ultralytics | One-to-Many + NMS | ~62.5% / 44.9% | 8.5ms + NMS 2.5~4.0ms = 11.5ms | Dao động mạnh khi đông xe | **ĐỐI CHỨNG NMS** |
| **YOLO11s** | 2024 | Ultralytics | One-to-Many + NMS $O(N^2)$ | ~63.8% / 47.0% | 7.8ms + NMS 2.0~4.5ms = 11.0ms | Dao động trễ đuôi mạnh | **LOẠI**: Trễ không xác định |
| **YOLOv10n** | 2024 | [Tsinghua](https://arxiv.org/abs/2405.14458) | Dual Heads ➔ NMS-Free | 56.41% (10 lớp) / 38.5% | 4.5ms + NMS **0.0 ms** = 4.5ms | Cố định ($p95 = 5.2\text{ms}$) | **MỐC CẬN DƯỚI**: Dung lượng 2.27M quá bé |
| **YOLOv10s** | 2024 | [Tsinghua](https://arxiv.org/abs/2405.14458) | Dual Heads ➔ **NMS-Free** | **52.87% (50ep) ➔ 60%** | **7.15 ms + NMS 0.0 ms = 7.15ms** | **Độ trễ xác định ASIL-D** | **CHỌN MASTER PIPELINE** |
| **+ ByteTrack** | 2022 | [ECCV 2022](https://arxiv.org/abs/2110.06864) | Low-Score Association | MOTA 80.3% / IDF1 77.3% | Toàn Track: **72.2 FPS** ($13.85\text{ms}$) | $p95 = 15.38\text{ ms}$ toàn trình | **CHỌN KẾT HỢP TRACKING** |

### 8.2. Giải Mã Nghịch Lý: Vì Sao YOLO11 Không Tối Ưu Bằng YOLOv10 Cho ADAS?
1. **Bản chất cơ chế NMS $O(N^2)$**: YOLO11 (Ultralytics, 09/2024) quay lại kiến trúc One-to-Many truyền thống, bắt buộc phải dùng thuật toán lọc triệt tiêu cực đại cục bộ Non-Maximum Suppression (NMS) với độ phức tạp $O(N^2)$. Khi mật độ giao thông đông, NMS tốn thêm $2.0 \sim 4.5\text{ ms}$, gây biến thiên trễ đuôi $p95$ rất nguy hiểm.
2. **Tiêu chuẩn An toàn Chức năng Ô tô ISO 26262 ASIL-D**: Trong hệ thống lái tự động, thời gian trễ không ổn định (Jitter Latency) là đại kỵ vì bộ điều khiển phanh khẩn cấp đòi hỏi **độ trễ xác định (Deterministic Latency)**.
3. **Đột phá Dual Heads của YOLOv10 (ĐH Thanh Hoa, 05/2024)**: Mạng thiết kế 2 nhánh song song — trong lúc train dùng One-to-Many để học biểu diễn đa dạng, khi suy luận chỉ giữ lại One-to-One Head $\implies$ **Triệt tiêu hoàn toàn $100\%$ chi phí NMS ($0.0\text{ ms}$ Overhead)**, mang lại trễ xác định tuyệt đối $7.15\text{ ms}$.
4. **Điểm ngọt Pareto**: YOLOv10s ($8.03\text{M}$ params, $24.8\text{ GFLOPs}$) là điểm cân bằng hoàn hảo giữa dung lượng nhận diện 10 lớp và thông lượng. Kết hợp ByteTrack 2 tầng duy trì ID ổn định qua che khuất tạm thời.

---

## 9. SLIDE 10: BASELINE MODELS — PHÂN HỆ ĐỘ SÂU & TTC (KHANG PHỤ TRÁCH)

### 9.1. Bảng Đối Chiếu Thực Nghiệm KITTI Benchmark
| Mô hình / Baseline | Năm | Bài báo Quốc tế | Loại Kiến trúc | KITTI AbsRel | Object RMSE / Trễ | VRAM Footprint | Đánh giá & Quyết định |
| :--- | :---: | :---: | :--- | :---: | :---: | :---: | :--- |
| **StereoSGBM** | - | Cổ điển | Stereo Semi-Global Matching | 0.082 | 3.85m / ~18.0 ms | Thấp | **LOẠI**: Bắt buộc 2 cam, dễ lệch trục |
| **Metric3D v2** | 2024 | [arXiv 2024](https://arxiv.org/abs/2404.15506) | Canonical Metric ViT-L | **0.071** | 3.12m / ~45.0–65.0 ms | > 3.2 GB | **LOẠI CHO EDGE**: Quá nặng cho Real-time |
| **UniDepth** | 2024 | [CVPR 2024](https://arxiv.org/abs/2403.18915) | Universal Metric ViT-B | 0.078 | 3.45m / ~35.0–55.0 ms | 2.8 GB (35% GPU) | **LOẠI**: Kéo tụt toàn pipeline < 10 FPS |
| **Depth Anything V1** | 2024 | [CVPR 2024](https://arxiv.org/abs/2401.10891) | Relative Depth ViT-S | 0.080 | N/A / ~10.0 ms | < 400 MB | **LOẠI**: Thiếu mét, không tính được TTC |
| **Depth Anything V2 Metric S** | 2024 | [arXiv 2024](https://arxiv.org/abs/2406.09414) | **Foundation Model ViT-S Metric** | **< 0.095** | **3.88m / ~12.0 ms** | **< 500 MB** | **CHỌN MASTER PIPELINE**: Nhẹ, đo mét thật |

### 9.2. Giải Mã Sai Số $33.91\text{m}$ & Cân Đối Ngân Sách Toàn Trình Master Pipeline
1. **Bóc tách nguyên nhân sai số $33.91\text{m}$**: Khang từng chạy thử nghiệm nhưng nạp nhầm trọng số **Relative Depth** (chỉ xuất thang đo $[0, 1]$ không thứ nguyên). Khi quy đổi sang mét mà thiếu ma trận tiêu cự camera, sai số bị phóng đại lên $33.91\text{m}$. Khi nạp đúng checkpoint **Metric Depth chính thức của tác giả** (fine-tuned trên NYUv2/KITTI Metric), sai số giảm sâu về $\text{AbsRel} < 0.095$ và $\text{Object MAE} < 4.0\text{m}$, ngang ngửa UniDepth ($3.45\text{m}$) nhưng nhẹ hơn gấp 5 lần.
2. **Tính toán TTC chuẩn ISO 15623**: Trích xuất độ sâu trung vị $Z_{\text{obj}} = \text{median}(Z[\text{bbox}])$ và vận tốc tiếp cận $v_z = \frac{dZ}{dt}$, phân cấp FCW 3 mức: Safe ($> 3.0\text{s}$), Warning ($1.5 \sim 3.0\text{s}$), Critical ($\le 1.5\text{s}$).
3. **Bảng Cân đối Ngân sách Thời gian thực Toàn hệ thống (Master Pipeline Budget)**:
   $$\text{UFLDv2 } (4.0\text{ms}) + \text{YOLOv10s } (7.15\text{ms}) + \text{ByteTrack } (13.85\text{ms}) + \text{DAV2 } (12.0\text{ms}) \approx \mathbf{37.0\text{ ms}}$$
   - **Tốc độ toàn trình**: Đạt $\approx 27 \sim 30\text{ FPS}$ (chuỗi tuần tự) và **$\ge 30 \sim 45\text{ FPS}$** (đa luồng luân phiên).
   - **Mức chiếm dụng bộ nhớ**: $\text{Peak VRAM} < 2.5\text{ GB}$ (an toàn trên Jetson Orin Nano / RTX 4060 < $800).

---

## 8. SLIDE 9: PROPOSED METHOD — PHƯƠNG PHÁP ĐỀ XUẤT & ĐIỂM MỚI CẢI TIẾN

### 8.1. Đề xuất của Quân (Lane Track — UFLDv2 Anchor-based)
* **Mô hình**: **Ultra-Fast-Lane-Detection v2 (UFLDv2)** ([arXiv:2206.07389](https://arxiv.org/abs/2206.07389), IEEE TPAMI 2022) với backbone ResNet-34 / ResNet-18.
* **Cơ chế cốt lõi**: Chuyển đổi bài toán phân vùng điểm ảnh nặng nề (Pixel-wise Segmentation) thành bài toán **Phân loại vị trí neo hàng (Row-based Anchor Classification)** trên lưới tọa độ thô:
  $$\text{Grid Dimension} = C \times N_{\text{row}} \times (N_{\text{col}} + 1)$$
* **Điểm mới & Kỳ vọng cải thiện**:
  - Tốc độ suy luận đạt $> 120\text{ FPS}$ (chỉ tốn $\approx 7.5\text{ ms}$).
  - Đạt $\text{F1-score} \ge 76.5\%$ trên tập CULane.
  - Tích hợp bộ lọc làm mịn đường gấp khúc (B-Spline Smoothing) chống rung giật vạch làn qua các khung hình video.

---

### 8.2. Đề xuất của Triết (Detection Track — YOLOv10 NMS-free & ByteTrack)
* **Mô hình**: **YOLOv10s Fine-tuned trên BDD100K 10 lớp** ([arXiv:2405.14458](https://arxiv.org/abs/2405.14458), Tsinghua Univ 2024) tích hợp bộ bám vết **ByteTrack** ([arXiv:2110.06864](https://arxiv.org/abs/2110.06864), ECCV 2022).
* **Cơ chế cốt lõi**:
  1. **Dual Label Assignment (Huấn luyện đối ngẫu)**: Trong quá trình train, mạng sử dụng nhánh One-to-Many để học đa dạng đặc trưng và nhánh One-to-One để gán nhãn đơn nhất. Khi suy luận thực tế (Inference), chỉ giữ lại nhánh One-to-One $\rightarrow$ **Triệt tiêu hoàn toàn khâu NMS (NMS-free)**.
  2. **ByteTrack Association**: Tận dụng cả các hộp bao có độ tin cậy thấp ($0.1 \le \text{conf} < 0.25$) để ghép nối quỹ đạo với ma trận tương đồng Kalman Filter, giúp không bị mất dấu vật thể khi bị xe khác che khuất tạm thời.
* **Kết quả Thực nghiệm Đã Đạt được (Screening 50 epochs trên BDD100K)**:
  - Đạt $mAP_{50} = \mathbf{52.87\%}$ và $mAP_{50-95} = \mathbf{31.41\%}$ trên 10 lớp giao thông thực tế.
  - Tốc độ suy luận Detector đạt $\mathbf{7.15\text{ ms}}$ ($\approx \mathbf{140\text{ FPS}}$ trên GPU Tesla T4).
  - Tích hợp trọn vẹn cùng bộ bám vết ByteTrack đạt $\mathbf{72.2\text{ FPS}}$ với $\text{p95 Latency} = \mathbf{15.38\text{ ms}}$.
* **Mục tiêu Kỳ vọng ở Pha Confirmation 100 epochs (Giai đoạn tiếp theo)**:
  - Tối ưu hóa hàm mất mát Focal Loss và cân bằng trọng số lớp (Class Weights) để hướng tới mục tiêu $mAP_{50} \ge \mathbf{58 \sim 60\%}$ và giữ vững $\text{p95 Latency} < \mathbf{20\text{ ms}}$ khi chạy toàn trình.

---

### 8.3. Đề xuất của Khang (Depth & TTC Track — Depth Anything V2 & FCW 3-Levels)
* **Mô hình**: **Depth Anything V2 (ViT-Small Metric Depth)** ([arXiv:2406.09414](https://arxiv.org/abs/2406.09414), 2024) kết hợp module tính toán **Time-to-Collision (`ttc.py`)** chuẩn an toàn ô tô quốc tế [ISO 15623](https://www.iso.org/standard/57424.html).
* **Cơ chế cốt lõi**:
  1. Sử dụng mạng Vision Transformer được chưng cất tri thức (Knowledge Distillation) từ mô hình nền tảng khổng lồ sang bản ViT-S nhẹ, cho bản đồ độ sâu khoảng cách metric thực tế $Z$ (mét).
  2. Trích xuất độ sâu trung vị của vật thể từ Bounding Box của Triết: $Z_{\text{obj}} = \text{median}(Z[\text{bbox}])$.
  3. Tính toán vận tốc tiếp cận tương đối $v_z = \frac{dZ}{dt}$ qua bộ lọc trung bình trượt (Moving Average) và thời gian chạm trán:
     $$TTC = \frac{Z_{\text{obj}}}{v_z} \quad (\text{với } v_z > 0)$$
  4. Logic cảnh báo va chạm trước 3 cấp độ (Forward Collision Warning - FCW):
     - 🟢 **SAFE**: $TTC > 3.0\text{s}$ hoặc khoảng cách an toàn $Z > 30\text{m}$.
     - 🟡 **WARNING**: $1.5\text{s} < TTC \le 3.0\text{s}$ $\rightarrow$ Hiển thị dải banner vàng *"CẢNH BÁO GIỮ KHOẢNG CÁCH"*.
     - 🔴 **CRITICAL**: $TTC \le 1.5\text{s}$ $\rightarrow$ Nhấp nháy banner đỏ + kích hoạt chuông cảnh báo *"PHANH KHẨN CẤP!"*.

---

### 8.4. Khung Tích hợp Đa nhiệm Đồng bộ `IntegratedPipeline`
* Đóng gói toàn bộ 3 phân hệ qua lớp cơ sở trừu tượng `BaseAdapter`, tự động gộp dữ liệu qua `merge_frame_records()` thành đối tượng bất biến `FrameRecord contract v1.0`.
* Cơ chế **Context Manager (`with IntegratedPipeline:`)** tự động giải phóng sạch GPU VRAM khi kết thúc chu trình hoặc phát sinh ngoại lệ, bảo vệ an toàn phần cứng nhúng $100\%$.

---

## 9. SLIDE 10: DATASET & DATA ENGINEERING (QUY TRÌNH XỬ LÝ DỮ LIỆU RIÊNG BIỆT)

```mermaid
flowchart TD
    subgraph Track1 ["🛣️ QUÂN (Lane Track)"]
        D1["Dataset CULane<br>(88.880 train / 9.675 val / 34.680 test)"] --> P1["Tiền xử lý Line Coordinates<br>-> Chuẩn hóa [0.0, 1.0]<br>-> Resize 288x800"]
    end

    subgraph Track2 ["🚗 TRIẾT (Detection Track)"]
        D2["Dataset BDD100K 10 Classes<br>(70.000 train / 10.000 val)"] --> P2["Lọc nhãn 10 lớp ADAS chuẩn<br>-> Validate Disjoint Manifests<br>-> Chống 100% Data Leakage<br>-> Resize 640x640"]
    end

    subgraph Track3 ["📏 KHANG (Depth & TTC Track)"]
        D3["Dataset KITTI Raw & CARLA<br>(LiDAR Point Cloud + Depth Maps)"] --> P3["Giải mã khoảng cách mét Z<br>-> Lọc nhiễu vô cực Z > 80m<br>-> Căn chỉnh camera matrix K"]
    end

    P1 --> Pipe["⚡ PIPELINE TIỀN XỬ LÝ CHUẨN HÓA"]
    P2 --> Pipe
    P3 --> Pipe
```

### 9.1. Phân hệ Quân (CULane Dataset & Line IoU Preprocessing)
* **Nguồn & Minh chứng**: [CULane Official Portal](https://xingangpan.github.io/projects/CULane.html), bài báo gốc CVPR 2018 ([arXiv:1712.06080](https://arxiv.org/abs/1712.06080)).
* **Quy mô dữ liệu**: $133.235$ khung hình video từ camera hành trình với 9 kịch bản thực tế (đường phố, cao tốc, ban đêm, ngược sáng chói, bóng râm cây, thời tiết mưa).
* **Quy trình xử lý dữ liệu**:
  1. Đọc tệp nhãn tọa độ đa giác rời rạc `.lines.txt`.
  2. Chuẩn hóa tọa độ điểm ảnh $(x, y)$ sang không gian tỉ lệ $[0.0, 1.0]$.
  3. Áp dụng kỹ thuật tăng cường dữ liệu (Data Augmentation): Lật ảnh ngang ngẫu nhiên (Horizontal Flip), xoay nhẹ góc nghiêng $\pm 10^\circ$, điều chỉnh độ sáng/độ tương phản giả lập thời tiết xấu.

---

### 9.2. Phân hệ Triết (BDD100K 10 Classes & Disjoint Manifests Chống Leakage)
* **Nguồn & Minh chứng**: [Berkeley DeepDrive 100K Portal](https://www.bdd100k.com), bài báo gốc CVPR 2020 ([arXiv:1805.04687](https://arxiv.org/abs/1805.04687)).
* **Quy mô dữ liệu**: $80.000$ ảnh kích thước chuẩn $1280 \times 720$ ($70.000$ Train / $10.000$ Validation).
* **Cố định 10 lớp giao thông chuẩn hóa**:
  `0: pedestrian, 1: rider, 2: car, 3: truck, 4: bus, 5: train, 6: motorcycle, 7: bicycle, 8: traffic light, 9: traffic sign`.
* **Kỹ thuật chống rò rỉ dữ liệu (Data Leakage Prevention)**:
  - Tích hợp hàm kiểm định chéo `validate_disjoint_manifests()` trong [bdd100k.py](file:///e:/KLTN-ADAS/src/adas_baselines/detection/bdd100k.py) kiểm tra mã băm SHA-256 của từng tệp ảnh, chứng minh $100\%$ không có sự trùng lặp giữa tập Train và Validation.
* **Xử lý mất cân bằng lớp (Class Imbalance)**:
  - Lớp xe con (`car`) chiếm $> 55\%$ tổng số hộp bao, trong khi lớp người đi xe đạp (`rider`, `bicycle`) chiếm $< 3\%$.
  - Áp dụng hàm mất mát tiêu cự **Focal Loss** kết hợp hệ số trọng số lớp (Class Weights) để ép mô hình tập trung học các đối tượng yếu thế dễ tổn thương (VRU - Vulnerable Road Users).

---

### 9.3. Phân hệ Khang (KITTI LiDAR & CARLA Optical Simulation)
* **Nguồn & Minh chứng**: [KITTI Vision Benchmark Suite](https://www.cvlibs.net/datasets/kitti/raw_data.php) (CVPR 2012) & [CARLA Open-source Simulator](https://carla.org) (CoRL 2017).
* **Quy mô dữ liệu**: Chuỗi ảnh stereo và đám mây điểm LiDAR từ KITTI Odometry/Raw Dataset kết hợp 5.000 ảnh mô phỏng hoàn hảo từ phần mềm CARLA Simulator.
* **Quy trình xử lý dữ liệu**:
  1. Chiếu điểm LiDAR 3D $(X, Y, Z)$ lên mặt phẳng camera 2D $(u, v)$ thông qua ma trận nội chuẩn $K$ và ma trận ngoại chuẩn $[R | T]$.
  2. Nội suy khoảng cách dày đặc (Dense Depth Completion) tạo bản đồ độ sâu mặt đất chuẩn metric.
  3. Cắt ngưỡng khoảng cách tối đa $Z_{\max} = 80\text{ m}$ (ngưỡng an toàn thực tế của phanh ô tô ở tốc độ $100\text{ km/h}$).

---

## 10. SLIDE 11: EVALUATION STRATEGY — CHIẾN LƯỢC ĐÁNH GIÁ, ABLATION STUDY & ERROR ANALYSIS

### 10.1. Bộ Metrics Đánh giá Độc lập của 3 Thành viên

| Thành viên / Phân hệ | Bộ Độ đo Đánh giá Chính (Primary Metrics) | Công thức / Tiêu chuẩn Khoa học | Ý nghĩa Kỹ thuật trong ADAS |
| :--- | :--- | :--- | :--- |
| **Quân (Lane)** | • **F1-score @ IoU 0.5**<br>• **Accuracy** (%)<br>• **Lane Inference Latency** (ms) | $$F_1 = \frac{2 \cdot \text{Precision} \cdot \text{Recall}}{\text{Precision} + \text{Recall}}$$ | Đánh giá độ khớp hình học của vạch làn, duy trì cảnh báo lệch làn (LDW) chính xác. |
| **Triết (Detection & Tracking)** | • **mAP@50**, **mAP@50-95**<br>• **p95 Total Latency** (ms)<br>• **FPS**, **MOTA / IDF1** | $$\text{mAP} = \frac{1}{N}\sum_{i=1}^N \text{AP}_i$$ | Đo độ nhạy nhận diện 10 lớp vật thể, đảm bảo $95\%$ khung hình xử lý kịp thời dưới ngưỡng an toàn. |
| **Khang (Depth & TTC)** | • **AbsRel** (Sai số tương đối tuyệt đối)<br>• **RMSE** (Căn bậc hai sai số trung bình)<br>• **TTC Error** (giây), **FCW Accuracy** | $$\text{AbsRel} = \frac{1}{M}\sum \frac{\|Z - Z^*\|}{Z^*}$$ | Đảm bảo sai số đo khoảng cách $< 10\%$, kích hoạt phanh khẩn cấp đúng thời điểm. |
| **Toàn Hệ thống (Pipeline)** | • **End-to-End Latency p95**<br>• **System FPS**, **Peak VRAM** (MB) | $$T_{\text{total}} = \sum T_{\text{pre}} + \sum T_{\text{inf}} + \sum T_{\text{post}}$$ | Đạt thông lượng $\ge 30\text{ FPS}$ và bộ nhớ VRAM $< 3\text{ GB}$ trên GPU biên. |

---

### 10.2. Kế hoạch Ablation Study & Phân tích Lỗi (Error Analysis)

#### 1. Nghiên cứu Bóc tách Thành phần (Ablation Study)
* **Ablation 1 (Triết — TR-10)**: So sánh cấu hình bám vết ByteTrack với ngưỡng ghép nối cấp 2 (`track_low_thresh`: 0.1 vs 0.2 vs 0.3) để tìm điểm cân bằng giữa tỷ lệ mất dấu (ID Switches) và cảnh báo giả (False Positive Tracks).
* **Ablation 2 (Quân)**: So sánh mạng UFLDv2 khi dùng backbone ResNet-18 vs ResNet-34 để đánh giá sự đánh đổi giữa F1-score và FPS.
* **Ablation 3 (Khang)**: So sánh 4 công thức tính toán vận tốc tiếp cận $v_z$ (đạo hàm bậc 1, hồi quy tuyến tính khoảng cách, bộ lọc Kalman, trung bình trượt) để chọn phương pháp chống nhiễu hạt tốt nhất khi xe rung lắc.

#### 2. Phân tích Lỗi Chuyên sâu (Error Analysis)
* **Trường hợp lỗi 1: Vật thể bị che khuất một phần (Occlusion)** $\rightarrow$ Phân tích ma trận nhầm lẫn (Confusion Matrix), đánh giá khả năng duy trì Track ID của ByteTrack.
* **Trường hợp lỗi 2: Điều kiện ban đêm chói sáng (Night High-beam)** $\rightarrow$ Đánh giá độ suy giảm của bản đồ độ sâu Depth Anything V2 và đề xuất cơ chế tự cân bằng độ sáng (Auto-Exposure Normalization).

---

## 11. SLIDE 12: PROJECT PLAN & TIẾN ĐỘ GANTT CHART (09/2026 – 12/2026)

```mermaid
gantt
    title KẾ HOẠCH TOÀN DIỆN KHÓA LUẬN TỐT NGHIỆP KLTN-ADAS HỌC KỲ FA26 (09/2026 - 12/2026)
    dateFormat  YYYY-MM-DD
    section GIAI ĐOẠN 1: Nghiên cứu & Dữ liệu (T9)
    Nghiên cứu SOTA, Baseline & Viết đề cương     :done,    des1, 2026-09-01, 2026-09-15
    Chuẩn bị Dataset CULane, BDD100K, KITTI       :done,    des2, 2026-09-10, 2026-09-22
    Review lần 1 trước Hội đồng (25/09)           :active,  des3, 2026-09-22, 2026-09-26

    section GIAI ĐOẠN 2: Huấn luyện Độc lập (T10)
    Train & Screening YOLOv10 50ep (Triết)        :done,    des4, 2026-09-15, 2026-09-20
    Confirmation YOLOv10s 100 ep (Triết)          :done,    des5, 2026-09-20, 2026-09-22
    Ablation ByteTrack TR-10 (Triết)              :         des6, 2026-09-26, 2026-10-15
    Train UFLDv2 Lane Detection (Quân)            :         des7, 2026-09-26, 2026-10-25
    Fine-tune Metric Depth & TTC (Khang)          :         des8, 2026-09-26, 2026-10-25
    Review lần 2 trước Hội đồng (10/2026)         :         des9, 2026-10-25, 2026-10-31

    section GIAI ĐOẠN 3: Tích hợp & Replay (T11)
    Ghép nối IntegratedPipeline v1.0              :         des10, 2026-11-01, 2026-11-20
    Chạy Video Replay TR-11 trên RTX 4060         :         des11, 2026-11-10, 2026-11-25
    Review lần 3 trước Hội đồng (11/2026)         :         des12, 2026-11-25, 2026-11-30

    section GIAI ĐOẠN 4: Đóng gói & Bảo vệ (T12)
    Xây dựng Demo Dashboard HUD (PyQt/OpenCV)     :         des13, 2026-12-01, 2026-12-10
    Viết Research Paper & Quyển Luận văn          :         des14, 2026-12-01, 2026-12-12
    Bảo vệ Khóa luận Tốt nghiệp Chính thức (12/2026):     des15, 2026-12-13, 2026-12-18
```

---

## 12. SLIDE 13: KẾ HOẠCH VIẾT BÀI BÁO KHOA HỌC (PAPER PLAN)

* **Tên bài báo dự kiến**: *"A Real-Time End-to-End Vision-Based ADAS: Integrating Lane Detection, NMS-Free Object Tracking, and Monocular Depth for Forward Collision Warning"*
* **Target Publication**: Hội nghị Quốc tế / Tạp chí chuyên ngành uy tín (IEEE Access, Sensors MDPI, hoặc Hội nghị Quốc tế về Xử lý Tín hiệu & Trí tuệ Nhân tạo).
* **Expected Contribution (Đóng góp học thuật cốt lõi)**:
  1. Đề xuất kiến trúc tích hợp đa nhiệm hướng hợp đồng (`IntegratedPipeline`) triệt tiêu xung đột gradient giữa các tác vụ so với mạng chia sẻ chung backbone như YOLOPv2.
  2. Bằng chứng định lượng về việc áp dụng YOLOv10 NMS-free giúp giảm $\text{p95 Latency}$ xuống $< 12\text{ ms}$, đạt thông lượng $> 80\text{ FPS}$ cho phân hệ phát hiện và bám vết.
  3. Thuật toán ước lượng $TTC$ chống nhiễu từ bản đồ Monocular Metric Depth của Depth Anything V2 cho camera đơn, giúp hạ tổng giá thành phần cứng hệ thống ADAS xuống dưới $\$800$ (kèm bộ xử lý AI nhúng).
* **Tài liệu Phân tích Chuyên sâu (Reference)**: Toàn văn báo cáo phân tích tính học thuật tiên phong, tiềm năng thương mại hóa và danh mục 11 bài báo khoa học quốc tế đối chứng (CVPR, ECCV, TPAMI, ISO 15623) được lưu trữ tại [PHAN_TICH_TINH_HOC_THUAT_VA_TIEM_NANG_THUONG_MAI_KLTN_ADAS.html](file:///e:/KLTN-ADAS/reference/PHAN_TICH_TINH_HOC_THUAT_VA_TIEM_NANG_THUONG_MAI_KLTN_ADAS.html) (bản xem trực quan) và [PHAN_TICH_TINH_HOC_THUAT_VA_TIEM_NANG_THUONG_MAI_KLTN_ADAS.md](file:///e:/KLTN-ADAS/reference/PHAN_TICH_TINH_HOC_THUAT_VA_TIEM_NANG_THUONG_MAI_KLTN_ADAS.md) (bản markdown gốc).

---

## 13. SLIDE 14: RISKS, CHALLENGES & MITIGATION PLAN (QUẢN LÝ RỦI RO)

| Rủi ro / Thách thức Kỹ thuật | Mức độ Tác động (Impact) | Xác suất (Prob) | Phương án Xử lý Cụ thể (Mitigation Plan) |
| :--- | :---: | :---: | :--- |
| **1. Tràn bộ nhớ GPU VRAM khi chạy 3 models** | **High** | Medium | Áp dụng cấu trúc `BaseAdapter` bọc Context Manager tự động giải phóng VRAM; chọn biến thể ViT-S cho Depth và ResNet-18 cho UFLDv2 $\rightarrow$ Duy trì Peak VRAM $< 2.5\text{ GB}$. |
| **2. Rò rỉ dữ liệu giữa tập Train & Validation** | **High** | Low | Sử dụng hàm kiểm tra chéo mã băm SHA-256 `validate_disjoint_manifests()` trước khi huấn luyện; niêm phong $100\%$ tính độc lập dữ liệu. |
| **3. Độ trễ toàn trình vượt ngưỡng 33ms (< 30 FPS)** | **High** | Medium | Tối ưu hóa nửa độ chính xác FP16 (Half Precision); chuyển đổi mô hình sang TensorRT Engine trên GPU RTX 4060 cục bộ; tách luồng tiền xử lý GPU Resizing. |
| **4. Sai số TTC bị giật cục do rung lắc camera** | **Medium** | High | Tích hợp bộ lọc làm mịn trung bình trượt Kalman Filter trong `ttc.py` để lọc nhiễu đạo hàm khoảng cách $v_z = \frac{dZ}{dt}$. |
| **5. Điều kiện thời tiết bất lợi (Mưa, Sương mù, Đêm)** | **Medium** | High | Bổ sung kỹ thuật Data Augmentation thời tiết trong BDD100K/CULane; kích hoạt ngưỡng tin cậy động thích ứng với ánh sáng (Dynamic Confidence Thresholding). |

---

## 14. SLIDE 15: EXPECTED OUTCOMES — KẾT QUẢ & SẢN PHẨM BÀN GIAO

1. **Bộ 3 Mô hình Deep Learning Đã Huấn luyện Tối ưu**:
   - `yolov10s_best.pt` (Object Detection & ByteTrack bám vết 10 lớp giao thông).
   - `ufldv2_culane.pth` (Lane Detection phát hiện vạch làn thời gian thực).
   - `depth_anything_v2_vits.pth` (Monocular Metric Depth & TTC).
2. **Khung Phần mềm Tích hợp `src/adas_baselines/`**:
   - Mã nguồn chuẩn kiến trúc Clean Architecture, đạt $100\%$ kiểm thử đơn vị (Unit Tests).
3. **Bộ Báo cáo Nghiệm thu Thực nghiệm Định lượng**:
   - Tệp dữ liệu bàn giao tiêu chuẩn: `summary.json`, `frames.jsonl`, `frames.csv` chứng minh độ trễ $\text{p95 Latency} < 33\text{ ms}$, $\text{FPS} \ge 30$, $\text{Peak VRAM} < 2.5\text{ GB}$.
4. **Phần mềm Trình diễn Trực quan (Real-time Demo Application)**:
   - Giao diện HUD tích hợp hiển thị đầy đủ vạch làn neon, hộp bao nhận diện, ID bám vết, bản đồ nhiệt độ sâu và bảng cảnh báo va chạm trước FCW 3 màu (Xanh/Vàng/Đỏ).
5. **Tài liệu Kỹ thuật & Báo cáo Khóa luận**:
   - Quyển Luận văn Tốt nghiệp KLTN hoàn chỉnh và bản thảo bài báo khoa học (Research Paper Draft).

---

## 15. SLIDE 16: CONCLUSION — TỔNG KẾT 8 CÂU HỎI CỐT LÕI

1. **Problem (Bài toán)**: Phát triển hệ thống hỗ trợ lái xe ADAS đa nhiệm thời gian thực (Làn đường, Vật thể & Bám vết, Khoảng cách & Va chạm) chỉ sử dụng 01 camera đơn chi phí thấp.
2. **Research Gap (Khoảng trống)**: Giải quyết sự phân mảnh giữa các nghiên cứu đơn lẻ, nút thắt cổ chai độ trễ của Monocular Depth và xung đột gradient của các mạng Multitask truyền thống.
3. **Baseline (Mốc đối chứng)**: Dựa trên Canny-Hough/SCNN (Lane), YOLOv8s/YOLOv10n (Detection), và StereoSGBM/DepthAnythingV1 (Depth).
4. **Proposed Method (Đề xuất)**: Tích hợp UFLDv2 (Row classification) + YOLOv10s (NMS-free Dual Assignment & ByteTrack) + Depth Anything V2 (Metric Depth & TTC) qua khung `IntegratedPipeline`.
5. **Dataset (Dữ liệu)**: Khai thác CULane ($133\text{k}$ frames), BDD100K 10 lớp ($80\text{k}$ ảnh với kiểm định chống leak) và KITTI/CARLA.
6. **Evaluation (Đánh giá)**: Đo lường đa chiều bằng F1-score, mAP, AbsRel, RMSE, TTC error, p95 Latency và FPS toàn trình.
7. **Expected Outcome (Sản phẩm)**: Bộ 3 models fine-tuned, hệ thống phần mềm ADAS Demo Dashboard thời gian thực, báo cáo Pareto Trade-off và bản thảo bài báo khoa học.
8. **Risk (Rủi ro & Giải pháp)**: Kiểm soát rò rỉ VRAM qua Context Manager BaseAdapter, lọc nhiễu TTC bằng Kalman, và tăng tốc thời gian thực bằng TensorRT/FP16.

---

## 16. SLIDE 17: THANK YOU & Q&A (LỜI CẢM ƠN & PHIÊN CHẤT VẤN)
* **Kịch bản nói**:
  - Nhóm KLTN-ADAS FA26AI50 xin chân thành cảm ơn Thầy Nguyễn Trọng Tài, Thầy Lê Phú Nguyên cùng quý Thầy Cô trong Hội đồng Review 1 đã chú ý lắng nghe phần trình bày của nhóm!
  - Nhóm kính mời quý Thầy Cô trong Hội đồng đặt câu hỏi chất vấn, nhận xét và đóng góp ý kiến chuyên môn để nhóm tiếp tục hoàn thiện các giai đoạn tiếp theo của Khóa luận Tốt nghiệp.

---
*Tài liệu được biên soạn phục vụ mục tiêu chuẩn bị Slide báo cáo Review 1 trước Hội đồng Khóa luận Tốt nghiệp KLTN-ADAS.*

---
---

# 🖥️ PHẦN 2: NỘI DUNG HIỂN THỊ TRỰC QUAN TRÊN SLIDE (SLIDE DISPLAY CONTENT)
> **Quy chuẩn thiết kế Slide (Minimal Text & Maximum Visual)**:
> - Chỉ hiển thị các cụm từ khóa cốt lõi (Keywords), ký hiệu số liệu nổi bật (Metrics Badges) và sơ đồ luồng.
> - Tuyệt đối không đưa các đoạn văn dài lên màn hình chiếu.
> - Toàn bộ phần diễn giải chi tiết đã được lưu ở **Phần 1 (Speaker Notes)** phía trên.

---

### 🟢 SLIDE 1: TITLE (TRANG BÌA)
* **Đề tài**: REAL-TIME VISION-BASED LANE DETECTION, OBJECT DETECTION, AND COLLISION WARNING SYSTEM FOR DRIVER ASSISTANCE
* **Tên tiếng Việt**: Hệ thống hỗ trợ lái xe thời gian thực: Nhận diện làn đường, vật cản và cảnh báo va chạm
* **Mã đề tài**: `FA26AI50` | **Chuyên ngành**: Trí tuệ Nhân tạo (AI)
* **Giảng viên hướng dẫn**: 
  - Thầy Nguyễn Xuân Huy (`Huynx23@fe.edu.vn`)
  - Thầy Nguyễn Quốc Trung (`trungnq46@fe.edu.vn`)
* **Thành viên nhóm**: Nguyễn Trần Minh Quân (Leader) | Nguyễn Minh Triết | Đỗ Khang

---

### 🟢 SLIDE 2: TEAM INFORMATION & WORK ALLOCATION
| Thành viên | MSSV | Vai trò | Phân hệ Chịu trách nhiệm Kỹ thuật |
| :--- | :---: | :---: | :--- |
| **Nguyễn Trần Minh Quân** | `SE194342` | **Leader** | 🛣️ **Phân hệ Làn đường (Lane Track)**<br>• CULane Dataset, Canny-Hough, UFLDv2<br>• Quản trị mã nguồn chung & `IntegratedPipeline` |
| **Nguyễn Minh Triết** | `SE194257` | **Member** | 🚗 **Phân hệ Vật thể & Bám vết (Detection & Tracking Track)**<br>• BDD100K 10 Classes, YOLOv10 NMS-free, ByteTrack<br>• Tối ưu hóa Trade-off Pareto 4 chiều ($mAP$, Latency, FPS, VRAM) |
| **Đỗ Khang** | `SE196305` | **Member** | 📏 **Phân hệ Độ sâu & Cảnh báo Va chạm (Depth & TTC Track)**<br>• KITTI Raw, CARLA, Depth Anything V2 ViT-S Metric Depth<br>• Thuật toán $TTC = \frac{Z}{v_z}$ & Cảnh báo va chạm trước FCW 3 cấp độ |

---

### 🟢 SLIDE 3: PROBLEM STATEMENT & AI PIPELINE FLOW
* **Bối cảnh & Thực trạng**:
  - Tai nạn giao thông do lệch làn và không làm chủ khoảng cách khi phanh gấp.
  - Hệ thống Radar/LiDAR đắt đỏ ($>\$5.000$) dễ bị cảnh báo giả / phanh gấp (Phantom Braking) do nhầm nắp cống, mối nối cầu.
* **Mục tiêu**: Hệ thống ADAS tích hợp toàn trình **01 Camera RGB đơn** trên **Phần cứng AI nhúng (Tổng chi phí $<\$800$)**, dùng Vision Semantics triệt tiêu báo động giả.
* **Sơ đồ Luồng Xử lý Toàn trình**:
```
  [ 📹 INPUT: 1x Camera RGB 720p @ 30 FPS ]
                      │
                      ▼
┌────────────────────────────────────────────────────────┐
│            ⚡ INTEGRATED AI PIPELINE                    │
│ ├─ 🛣️ Lane Branch (UFLDv2) ──► Left/Right Boundaries   │
│ ├─ 🚗 Detection & Track (YOLOv10s + ByteTrack) ──► BBox│
│ └─ 📏 Depth & TTC Branch (DepthAnything V2) ──► Z, TTC │
│                      │                                 │
│                      ▼                                 │
│    📦 Contract Merge: Immutable FrameRecord v1.0       │
└─────────────────────┬──────────────────────────────────┘
                      │
                      ▼
[ 🎬 OUTPUT: HUD Overlay (Neon Lines, BBox, Depth Map) + Cảnh báo FCW (Xanh/Vàng/Đỏ) ]
```

---

### 🟢 SLIDE 4: RESEARCH QUESTIONS & RESEARCH GAP
* 🎯 **Main RQ**: Làm thế nào tích hợp đồng thời **Lane + Tracking + Metric Depth & TTC** trên 01 Camera RGB đơn đạt độ chính xác cao và thời gian thực ($\ge 30\text{ FPS}$, $\text{p95 Latency} < 33\text{ ms}$)?
* 📌 **Sub-RQs**:
  - **Sub-RQ1 (Lane - Quân)**: Anchor-based classification duy trì $\text{F1} > 75\%$ trên CULane trong điều kiện ánh sáng yếu/che khuất?
  - **Sub-RQ2 (Detection & Track - Triết)**: Cơ chế NMS-free (YOLOv10) + ByteTrack cải thiện $\text{p95 Latency}$ và giảm mất dấu ID như thế nào trên BDD100K 10 lớp?
  - **Sub-RQ3 (Depth & TTC - Khang)**: Monocular Metric Depth (Depth Anything V2) có đạt $\text{AbsRel} < 0.12$ để cảnh báo sớm $TTC \ge 1.5\text{s}$ không cần LiDAR?
* 🔍 **Research Gaps**:
  1. **Task Isolation Gap**: Các nghiên cứu trước chỉ giải quyết đơn lẻ từng bài toán.
  2. **Latency Bottleneck Gap**: Mô hình Monocular Depth nặng, khó ghép nối real-time.
  3. **Gradient Conflict Gap**: Mạng đa nhiệm chung backbone (YOLOPv2) bị suy giảm độ chính xác.

---

### 🟢 SLIDE 5: RELATED WORK & SOTA BENCHMARK
| Mô hình / Công trình | Năm | Phương pháp Cốt lõi | Tập Dữ liệu | Độ đo Chính | Kết quả | Hạn chế Cốt lõi |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| **YOLOv10** | 2024 | NMS-free Dual Assignment | COCO / BDD100K | mAP, Latency | $46.3\%$ mAP (s) | Chưa tích hợp Tracking ID dài hạn |
| **ByteTrack** | 2022 | Low-Score Association | MOT17 / MOT20 | MOTA, IDF1 | $80.3$ MOTA | Phụ thuộc chất lượng Detector |
| **UFLDv2** | 2022 | Row-based Classification | CULane | F1, FPS | $76.2\%$ F1, $>150$ FPS | Nhạy cảm khi góc cua quá gắt ($>90^\circ$) |
| **CLRNet** | 2022 | Cross-Layer Refinement | CULane | F1, FPS | $79.6\%$ F1 | Kiến trúc FPN nặng ($\sim 35$ FPS) |
| **Depth Anything V2** | 2024 | Foundation Model (ViT) | Synthetic + Real | AbsRel, $\delta_1$ | $0.075$ AbsRel | Cần căn chỉnh Metric Depth (mét) |
| **YOLOPv2** | 2022 | Shared Backbone Multitask | BDD100K | mAP, mIoU | 3 nhánh chung | Xung đột Gradient giữa các tác vụ |

---

### 🟢 SLIDE 6: BASELINE MODELS (3 PHÂN HỆ RIÊNG BIỆT)
```
  🛣️ QUÂN (Lane Track)        🚗 TRIẾT (Detection Track)      📏 KHANG (Depth Track)
  ├─ Baseline 1: Canny-Hough   ├─ Baseline 1: YOLOv8s (NMS)    ├─ Baseline 1: StereoSGBM
  │  (Vision Cổ điển)          │  (Mốc chuẩn NMS truyền thống) │  (Hình học Stereo 2 mắt)
  └─ Baseline 2: SCNN          └─ Baseline 2: YOLOv10n         └─ Baseline 2: DepthAnything V1
     (Phân vùng ngữ nghĩa)        (Mốc giới hạn tối thiểu)        (Độ sâu tương đối không mét)
```
* **Quân (Lane)**:
  - *Canny-Hough*: Nhanh ($>100\text{ FPS}$) nhưng $\text{F1} < 40\%$ (dễ nhiễu bóng râm/ánh sáng).
  - *SCNN*: Độ chính xác tốt nhưng xử lý tuần tự gây tụt FPS ($<15\text{ FPS}$).
* **Triết (Detection & Tracking)**:
  - *Sàng lọc sơ bộ*: Khảo sát Nano, Small, Medium $\rightarrow$ Loại Medium vì chi phí tính toán cao ($>60\text{ GFLOPs}$).
  - *YOLOv8s*: $mAP_{50} \approx 62.5\%$, khâu NMS tốn $2.5 \sim 4.0\text{ ms}$, gây trễ phân vị $\text{p95}$.
  - *YOLOv10n*: Siêu nhanh ($4.5\text{ ms}$ GPU), nhưng dung lượng nhỏ làm giảm $mAP_{50} = 56.41\%$.
* **Khang (Depth & TTC)**:
  - *StereoSGBM*: Chuẩn vật lý nhưng đòi hỏi 2 camera hiệu chỉnh quang học khắt khe.
  - *Depth Anything V1*: Bản đồ độ sâu tương đối $[0, 1]$, không có mét để tính $v_z$ và $TTC$.

---

### 🟢 SLIDE 7: PROPOSED METHOD (3 PHÂN HỆ RIÊNG BIỆT)
* 🛣️ **Quân — UFLDv2 (Row-based Anchor Classification)**:
  - Phân loại vị trí neo hàng trên lưới thô $\implies$ Giảm $90\%$ phép tính so với Segmentation.
  - Mục tiêu: $\text{F1} \ge 76.5\%$, Tốc độ $>120\text{ FPS}$ ($\approx 7.5\text{ ms}$), làm mịn B-Spline.
* 🚗 **Triết — YOLOv10s (NMS-free Dual Head) + ByteTrack**:
  - Huấn luyện nhánh One-to-Many để học đặc trưng sâu; khi Inference chỉ giữ One-to-One $\implies$ **Triệt tiêu hoàn toàn NMS**.
  - **Kết quả Thực nghiệm 50 epochs (Screening BDD100K)**:
    + $mAP_{50} = \mathbf{52.87\%}$, $mAP_{50-95} = \mathbf{31.41\%}$.
    + Tốc độ Detector: $\mathbf{7.15\text{ ms}}$ ($\approx 140\text{ FPS}$); Toàn bộ Track: $\mathbf{72.2\text{ FPS}}$ ($\text{p95} = \mathbf{15.38\text{ ms}}$).
  - **Mục tiêu Confirmation 100 epochs**: Tích hợp Focal Loss $\implies mAP_{50} \ge 58 \sim 60\%$.
* 📏 **Khang — Depth Anything V2 (ViT-S Metric) + Module TTC**:
  - Trích xuất khoảng cách $Z$ (mét) từ ViT-S; lấy $Z_{\text{obj}} = \text{median}(Z[\text{bbox}])$.
  - Vận tốc tiếp cận $v_z = \frac{dZ}{dt} \implies TTC = \frac{Z_{\text{obj}}}{v_z}$.
  - Cảnh báo FCW 3 cấp: 🟢 **Safe** ($TTC>3\text{s}$) | 🟡 **Warning** ($1.5 < TTC \le 3\text{s}$) | 🔴 **Critical** ($TTC \le 1.5\text{s}$).
* ⚡ **Core — Khung Tích hợp `IntegratedPipeline`**:
  - Đóng gói qua `BaseAdapter`, tự giải phóng VRAM bằng Context Manager (`Peak VRAM} < 2.5\text{ GB}$).

---

### 🟢 SLIDE 8: DATASET & DATA ENGINEERING (3 PHÂN HỆ RIÊNG BIỆT)
```
  🛣️ QUÂN (CULane)            🚗 TRIẾT (BDD100K 10 Classes)   📏 KHANG (KITTI & CARLA)
  • 133.235 frames (9 cảnh)    • 80.000 ảnh (70k train/10k val)• LiDAR Point Cloud + CARLA
  • Chuẩn hóa Line Coordinates • SHA-256 Anti-Leakage 100%    • Chiếu 3D -> 2D (Matrix K)
  • Augmentation góc/sáng      • Focal Loss cân bằng VRU       • Cắt ngưỡng an toàn Z <= 80m
```
* **Quân (Lane)**:
  - $133.235$ ảnh CULane: Ban đêm, ngược sáng chói, bóng râm, mưa đường phố.
  - Chuẩn hóa tọa độ đa giác $[0.0, 1.0]$, Augmentation lật ảnh ngang và xoay $\pm 10^\circ$.
* **Triết (Detection & Tracking)**:
  - $80.000$ ảnh BDD100K chuẩn hóa 10 lớp ADAS: `pedestrian, rider, car, truck, bus, train, motorcycle, bicycle, traffic light, traffic sign`.
  - Kiểm định chéo mã băm SHA-256 `validate_disjoint_manifests()` $\implies$ Cam kết $100\%$ không rò rỉ dữ liệu (No Data Leakage).
  - Áp dụng Focal Loss & Class Weights tăng độ nhạy cho nhóm đối tượng dễ tổn thương (VRU).
* **Khang (Depth & TTC)**:
  - Dữ liệu đám mây điểm LiDAR từ KITTI Raw kết hợp $5.000$ ảnh mô phỏng quang học từ CARLA.
  - Chiếu điểm 3D $(X,Y,Z)$ lên mặt phẳng 2D $(u,v)$ qua ma trận $K$ và $[R|T]$; lọc khoảng cách $Z \le 80\text{m}$.

---

### 🟢 SLIDE 9: EVALUATION STRATEGY & METRICS
| Phân hệ / Thành viên | Bộ Độ đo Đánh giá Chính | Tiêu chuẩn Khoa học | Ý nghĩa Kỹ thuật trong ADAS |
| :--- | :--- | :--- | :--- |
| 🛣️ **Quân (Lane)** | **F1-score @ IoU 0.5**, Accuracy (%), FPS | $F_1 = \frac{2 \cdot P \cdot R}{P + R}$ | Đảm bảo cảnh báo lệch làn (LDW) chính xác |
| 🚗 **Triết (Detection)** | **mAP@50**, **mAP@50-95**, **p95 Latency**, **FPS**, MOTA | $\text{mAP} = \frac{1}{N}\sum \text{AP}_i$ | Nhận diện 10 lớp vật thể, đảm bảo xử lý kịp thời |
| 📏 **Khang (Depth)** | **AbsRel**, **RMSE**, **TTC Error (s)**, FCW Accuracy | $\text{AbsRel} = \frac{1}{M}\sum \frac{\|Z - Z^*\|}{Z^*}$ | Sai số khoảng cách $<10\%$, kích hoạt phanh đúng lúc |
| ⚡ **Toàn Pipeline** | **End-to-End p95 Latency**, **FPS**, **Peak VRAM** | $T_{\text{total}} = \sum T_{\text{stage}}$ | Đạt $\ge 30\text{ FPS}$, $\text{p95} < 33\text{ ms}$, $\text{VRAM} < 3\text{ GB}$ |

* **Kế hoạch Ablation Study & Error Analysis**:
  - *Ablation Triết (TR-10)*: Tinh chỉnh ngưỡng ghép nối ByteTrack (`track_low_thresh`: 0.1 vs 0.2 vs 0.3) giảm ID Switches.
  - *Ablation Quân*: Đánh đổi ResNet-18 vs ResNet-34 (F1-score vs FPS).
  - *Ablation Khang*: Đánh giá 4 công thức làm mịn vận tốc $v_z$ (đạo hàm, hồi quy, Kalman, trung bình trượt).
  - *Error Analysis*: Phân tích ma trận nhầm lẫn khi vật thể bị che khuất (Occlusion) và chói đèn pha ban đêm (High-beam).

---

### 🟢 SLIDE 10: PROJECT PLAN & GANTT CHART (09/2026 – 12/2026)
```
GIAI ĐOẠN 1 (09/2026) : Nghiên cứu SOTA, Chuẩn bị Data, Review 1 Hội đồng (25/09) [ĐÃ HOÀN THÀNH 100%]
                                     │
                                     ▼
GIAI ĐOẠN 2 (10/2026)      : Huấn luyện Độc lập 3 Nhánh (Quân: UFLDv2 | Triết: YOLOv10s 100ep | Khang: Metric Depth) ➔ Review 2 (10/2026)
                                     │
                                     ▼
GIAI ĐOẠN 3 (11/2026)      : Tích hợp IntegratedPipeline v1.0, Replay TR-11 trên RTX 4060 ➔ Review 3 (11/2026)
                                     │
                                     ▼
GIAI ĐOẠN 4 (12/2026)      : Xây dựng Demo Dashboard HUD, Hoàn thiện Paper & Luận văn, 🏆 BẢO VỆ CHÍNH THỨC (12/2026)
```

---

### 🟢 SLIDE 11: PAPER PLAN
* **Tên bài báo dự kiến**: *"A Real-Time End-to-End Vision-Based ADAS: Integrating Lane Detection, NMS-Free Object Tracking, and Monocular Depth for Forward Collision Warning"*
* **Target Publication**: Hội nghị / Tạp chí uy tín (IEEE Access, Sensors MDPI).
* **3 Đóng góp Khoa học Chính**:
  1. Kiến trúc tích hợp hướng hợp đồng (`IntegratedPipeline`) triệt tiêu xung đột gradient so với mạng đa nhiệm chia sẻ backbone.
  2. Bằng chứng định lượng về việc áp dụng YOLOv10 NMS-free giúp giảm $\text{p95 Latency}$ xuống $< 16\text{ ms}$, đạt $> 70\text{ FPS}$ khi bám vết 10 lớp.
  3. Thuật toán ước lượng $TTC$ chống nhiễu từ Foundation Model Monocular Metric Depth cho camera đơn giá rẻ ($<\$100$).

---

### 🟢 SLIDE 12: RISKS, CHALLENGES & MITIGATION PLAN
| Rủi ro / Thách thức | Mức độ | Phương án Kỹ thuật Xử lý Triệt để |
| :--- | :---: | :--- |
| **1. Tràn bộ nhớ GPU VRAM khi chạy 3 models** | **High** | Đóng gói qua `BaseAdapter` Context Manager tự động giải phóng bộ nhớ; chọn bản ViT-S $\implies \text{VRAM} < 2.5\text{ GB}$. |
| **2. Rò rỉ dữ liệu giữa Train và Validation** | **High** | Tích hợp kiểm định mã băm SHA-256 `validate_disjoint_manifests()` trước khi huấn luyện $\implies$ Chống leak $100\%$. |
| **3. Độ trễ toàn trình vượt ngưỡng thời gian thực** | **High** | Chuyển đổi mô hình sang TensorRT FP16 trên GPU cục bộ RTX 4060 $\implies \text{p95 Latency} < 33\text{ ms}$. |
| **4. Sai số TTC bị giật cục do rung lắc xe** | **Medium** | Tích hợp bộ lọc làm mịn trung bình trượt Kalman trong `ttc.py` để lọc nhiễu vận tốc tiếp cận $v_z$. |
| **5. Điều kiện thời tiết xấu (Mưa, Sương mù, Đêm)** | **Medium** | Bổ sung Data Augmentation thời tiết trong BDD100K; kích hoạt ngưỡng tin cậy thích ứng ánh sáng. |

---

### 🟢 SLIDE 13: EXPECTED OUTCOMES & DELIVERABLES
1. 🧠 **Bộ 3 Mô hình Deep Learning Đã Tối ưu**: `yolov10s_best.pt`, `ufldv2_culane.pth`, `depth_anything_v2_vits.pth`.
2. 📦 **Khung Phần mềm Gói Thư viện `src/adas_baselines/`**: Chuẩn Clean Architecture, đạt $100\%$ Unit Tests.
3. 📊 **Bộ Báo cáo Nghiệm thu Thực nghiệm**: Tệp `summary.json`, `frames.jsonl` chứng minh $\text{p95 Latency} < 33\text{ ms}$, $\text{FPS} \ge 30$.
4. 🖥️ **Ứng dụng Trình diễn Real-time HUD Dashboard**: Giao diện HUD tích hợp hiển thị vạch làn, hộp bao nhận diện, ID bám vết, heatmap độ sâu và cảnh báo FCW 3 màu (Xanh/Vàng/Đỏ).
5. 📄 **Tài liệu & Học thuật**: Quyển Luận văn Tốt nghiệp hoàn chỉnh và Bản thảo Bài báo Khoa học (Research Paper Draft).

---

### 🟢 SLIDE 14: CONCLUSION (TỔNG KẾT 8 CÂU HỎI BẢO VỆ)
1. **Problem**: Hệ thống ADAS đa nhiệm thời gian thực (Làn đường, Vật thể & Bám vết, Khoảng cách & Va chạm) chỉ dùng 01 camera đơn ($<\$100$).
2. **Research Gap**: Giải quyết sự phân mảnh giữa các nghiên cứu đơn lẻ, nút thắt độ trễ của Monocular Depth và xung đột gradient của mạng đa nhiệm chia sẻ backbone.
3. **Baseline**: Canny-Hough/SCNN (Lane), YOLOv8s/YOLOv10n (Detection), StereoSGBM/DepthAnythingV1 (Depth).
4. **Proposed Method**: UFLDv2 + YOLOv10s NMS-free & ByteTrack + Depth Anything V2 ViT-S qua khung `IntegratedPipeline`.
5. **Dataset**: CULane ($133\text{k}$ frames), BDD100K 10 lớp ($80\text{k}$ ảnh, SHA-256 Anti-Leakage $100\%$), KITTI Raw/CARLA.
6. **Evaluation**: F1-score, mAP@50/50-95, AbsRel, RMSE, TTC Error, p95 Latency, FPS, Peak VRAM.
7. **Expected Outcome**: 3 models fine-tuned, Gói phần mềm `adas_baselines`, Real-time HUD Dashboard, Báo cáo Pareto và Paper Draft.
8. **Risk Management**: Context Manager kiểm soát VRAM, Kalman Filter lọc nhiễu TTC, TensorRT FP16 đảm bảo thời gian thực.

---

### 🟢 SLIDE 15: THANK YOU & Q&A (LỜI CẢM ƠN & CHẤT VẤN)
* **Thông điệp**: NHÓM KLTN-ADAS FA26AI50 XIN CHÂN THÀNH CẢM ƠN HỘI ĐỒNG!
* **Giảng viên Hướng dẫn**: Thầy Nguyễn Xuân Huy & Thầy Nguyễn Quốc Trung.
* **Hội đồng Đánh giá Review 1**: Thầy Nguyễn Trọng Tài & Thầy Lê Phú Nguyên.
* **Thành viên Nhóm**:
  - 🛣️ **Nguyễn Trần Minh Quân** (`SE194342` - Leader): Phân hệ Lane Perception
  - 🚗 **Nguyễn Minh Triết** (`SE194257`): Phân hệ Detection & Tracking
  - 📏 **Đỗ Khang** (`SE196305`): Phân hệ Monocular Depth & FCW Alert
* **Mời Chất vấn**: *"Nhóm sẵn sàng lắng nghe và giải trình mọi câu hỏi chuyên môn từ Hội đồng."*
* **Chứng nhận Kỹ thuật**: `CODEBASE: src/adas_baselines/` | `CONTRACT: FrameRecord v1.0` | `PYTEST: 100% PASS`

---
---

# 🖥️ PHẦN 3: HƯỚNG DẪN SỬ DỤNG SLIDE INTERACTIVE WEB
> **Tệp trình chiếu tương tác trực tiếp**: [adas_review_1_presentation.html](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation.html)

### 1. Hệ thống Điều khiển & Phím tắt Tiện lợi (Interactive Engine):
* **`←` / `→` hoặc `Space` / `Backspace`**: Chuyển slide trước / sau mượt mà.
* **`N` (Notes)**: **Bật/Tắt Thanh trượt Kịch bản Thuyết trình (Speaker Notes Drawer)** hiển thị toàn bộ nội dung học thuật chi tiết của slide hiện hành để tra cứu nhanh khi Hội đồng chất vấn!
* **`O` (Overview)**: **Bật/Tắt Khung Tổng quan (Overview Grid Modal)** xem toàn bộ 14 slide dạng thumbnail và bấm để nhảy ngay tới slide bất kỳ.
* **`F` (Fullscreen)**: Bật/Tắt chế độ Toàn màn hình (Fullscreen Presentation).
* **`Home` / `End`**: Nhảy ngay về Slide đầu tiên hoặc Slide cuối cùng.
* **`Esc`**: Đóng thanh Speaker Notes hoặc đóng Khung Tổng quan Overview.
* **Hỗ trợ Cảm ứng (Touch Support)**: Thao tác vuốt cảm ứng (`Swipe Left` / `Swipe Right`) trên máy tính bảng hoặc màn hình cảm ứng.

### 2. Độc lập Tuyệt đối & Tiện lợi Vận hành (Zero Dependency):
* Tệp HTML tự chứa toàn bộ cấu trúc CSS, Javascript và dữ liệu Speaker Notes tích hợp sẵn.
* Chỉ cần nhấp đúp chuột mở trực tiếp bằng bất kỳ trình duyệt nào (**Google Chrome, Microsoft Edge, Brave**) là có thể trình chiếu ngay lập tức mà không phụ thuộc Internet hay cài đặt phần mềm bên ngoài.

---
---

# 📋 PHẦN 4: RÀ SOÁT & ĐỐI CHIẾU TIÊU CHÍ REVIEW 1

> **Căn cứ rà soát**:
> 1. Khung hướng dẫn logic nghiên cứu Review 1 ([Slide Review Capstone Project.md](file:///e:/KLTN-ADAS/Slide%20Review%20Capstone%20Project.md)).
> 2. Phiếu đánh giá của Hội đồng Review 1 (Thầy Nguyễn Trọng Tài & Thầy Lê Phú Nguyên tại [noi_dung_review_1_2_3.md](file:///e:/KLTN-ADAS/noi_dung_review_1_2_3.md)).

---

## 4.1. ĐỐI CHIẾU VỚI KHUNG HƯỚNG DẪN REVIEW 1 (`Slide Review Capstone Project.md`)

Thầy yêu cầu một chuỗi logic nghiên cứu liền mạch:
$$\textbf{Problem} \rightarrow \textbf{RQ} \rightarrow \textbf{Research Gap} \rightarrow \textbf{SOTA/Related Work} \rightarrow \textbf{Baseline} \rightarrow \textbf{Proposed Method} \rightarrow \textbf{Dataset} \rightarrow \textbf{Experiment} \rightarrow \textbf{Evaluation} \rightarrow \textbf{Expected Contribution}$$

| Thứ tự 14 Slide | Yêu cầu trong Hướng dẫn | Đánh giá Mức độ Đáp ứng trong Tài liệu Hiện tại | Nhận xét Thẳng thắn |
| :---: | :--- | :---: | :--- |
| **Slide 1 & 2** | Title & Team Information | **100% ĐẠT** | Đầy đủ mã đề tài `FA26AI50`, 2 GVHD (Thầy Huy & Thầy Trung), Leader Quân, Member Triết & Khang kèm phân công kỹ thuật riêng biệt. |
| **Slide 3** | Problem Statement & Luồng Input $\rightarrow$ Pipeline $\rightarrow$ Output | **100% ĐẠT** | Làm rõ bài toán camera đơn thay thế LiDAR đắt đỏ ($>\$5.000$), có sơ đồ Mermaid luồng xử lý từ Frame RGB đến HUD & FCW Alerts. |
| **Slide 4** | Research Questions & Research Gap | **100% ĐẠT** | Có 1 Main RQ bao quát, 3 Sub-RQs cho 3 người; chỉ rõ 3 Gap: *Task Isolation*, *Latency Bottleneck*, và *Data Contract Gap*. |
| **Slide 5** | Related Work & SOTA | **100% ĐẠT** | Bảng so sánh 6 mô hình SOTA (YOLOv10, ByteTrack, UFLDv2, CLRNet, Depth Anything V2, YOLOPv2) với đầy đủ metric, kết quả và hạn chế. |
| **Slide 6** | Baseline Models (3 người riêng biệt) | **100% ĐẠT** | Viết riêng biệt 3 người: Quân (Canny-Hough vs SCNN), Triết (YOLOv8s NMS vs YOLOv10n Lower-bound), Khang (StereoSGBM vs DepthAnythingV1). |
| **Slide 7** | Proposed Method (3 người riêng biệt) | **100% ĐẠT** | Trình bày cơ chế UFLDv2 (Quân), YOLOv10s NMS-free + ByteTrack (Triết), Depth Anything V2 + FCW 3 cấp độ (Khang) và khung `IntegratedPipeline`. |
| **Slide 8** | Dataset & Data Engineering (3 người riêng biệt) | **100% ĐẠT** | CULane 133k frames (Quân), BDD100K 10 lớp có SHA-256 chống leak $100\%$ (Triết), KITTI Raw / CARLA (Khang). |
| **Slide 9** | Evaluation Strategy (3 người riêng biệt) | **100% ĐẠT** | F1-score/Accuracy (Quân), mAP/p95 Latency/FPS/MOTA (Triết), AbsRel/RMSE/TTC Error (Khang) + Kế hoạch Ablation TR-10 & Error Analysis. |
| **Slide 10** | Project Plan & Gantt Chart | **100% ĐẠT** | Lộ trình 4 giai đoạn (09/2026 – 03/2027) bằng sơ đồ Gantt trực quan. |
| **Slide 11** | Paper Plan | **100% ĐẠT** | Tên bài báo dự kiến, Target Journal/Conference, 3 đóng góp khoa học chính. |
| **Slide 12** | Risks & Mitigation | **100% ĐẠT** | Ma trận 5 rủi ro cốt lõi (VRAM Leak, Data Leakage, Real-time Latency, TTC Jitter, Thời tiết) và phương án xử lý kỹ thuật triệt để. |
| **Slide 13** | Expected Outcomes | **100% ĐẠT** | 5 nhóm deliverables cụ thể (Models, Codebase `src/adas_baselines`, Artifacts, Dashboard Demo, Paper). |
| **Slide 14** | Conclusion | **100% ĐẠT** | Tóm tắt cô đọng 8 câu hỏi bản chất của Hội đồng. |

---

## 4.2. ĐỐI CHIẾU VỚI PHIẾU ĐÁNH GIÁ CỦA HỘI ĐỒNG REVIEW 1 (`noi_dung_review_1_2_3.md`)

Hội đồng do **Thầy Nguyễn Trọng Tài & Thầy Lê Phú Nguyên** chấm sẽ trực tiếp soi chiếu 4 nhóm câu hỏi sau:

### 1. Tiêu chí 1: Mục tiêu của đề tài (Problem)
* **Câu hỏi của Thầy**: *"Phát biểu bài toán có đủ rõ ràng hay không?"*
* **Hiện trạng đáp ứng**: **RẤT RÕ RÀNG**.
  - Đề tài không nói chung chung là "làm xe tự hành", mà khoanh vùng bài toán cụ thể: **Hệ thống cảnh báo va chạm sớm (FCW) và lệch làn (LDW) thời gian thực chạy trên 01 Camera RGB đơn phía trước xe với chi phí phần cứng thấp ($< \$100$)**.

### 2. Tiêu chí 2: Kết quả cuối cùng (Proposed Solution / Deliverables)
* **Câu hỏi của Thầy**: *"Kết quả mong muốn phải đạt được là gì? Báo cáo khoa học/paper? Software hoàn chỉnh? Software prototype? Framework/platform/library API?"*
* **Hiện trạng đáp ứng**: **ĐÃ LÀM RÕ TỪNG LOẠI HÌNH SẢN PHẨM**.
  - **Báo cáo khoa học / Paper**: Bài báo *"A Real-Time End-to-End Vision-Based ADAS: Integrating Lane Detection, NMS-Free Object Tracking, and Monocular Depth for Forward Collision Warning"*.
  - **Framework / Library API**: Gói thư viện Python mã nguồn mở [`src/adas_baselines/`](file:///e:/KLTN-ADAS/src/adas_baselines/) chuẩn Clean Architecture.
  - **Software Prototype**: Ứng dụng Demo HUD hiển thị Overlay thời gian thực (vạch làn, BBox, độ sâu, bảng cảnh báo va chạm FCW 3 màu).

### 3. Tiêu chí 3: Tính khả thi & Scope của đề tài
* **Câu hỏi 3.1**: *"Dựa trên hướng tiếp cận nào; phương pháp/thuật toán/mô hình nào $\implies$ số lượng tìm hiểu là bao nhiêu?"*
  - $\implies$ **Đáp ứng**: Khảo sát tổng cộng **12 mô hình** qua 3 phân hệ (SOTA: 6 models; Baseline: 6 models).
* **Câu hỏi 3.2**: *"Dự kiến triển khai từ đầu hay tái sử dụng lại API/Framework/Platform có sẵn?"*
  - $\implies$ **Đáp ứng**: Tái sử dụng và đóng gói chuẩn hóa các framework nền tảng (PyTorch, Ultralytics, HuggingFace Transformers, ByteTrack C++ binding) kết hợp **tự phát triển từ đầu** khung điều phối `IntegratedPipeline`, module tính toán vận tốc va chạm `ttc.py`, cơ chế kiểm định dữ liệu `validate_disjoint_manifests()`, và HUD renderer.
* **Câu hỏi 3.3**: *"Có cải tiến hay đưa ra mô hình, thuật toán mới không? Số lượng là bao nhiêu?"*
  - $\implies$ **Đáp ứng**: Có **3 điểm cải tiến kỹ thuật cốt lõi**:
    1. Cơ chế NMS-free Dual Head loại trừ độ trễ NMS cho bài toán bám vết 10 lớp giao thông.
    2. Thuật toán trích xuất Metric Depth và lọc nhiễu vận tốc tiếp cận $v_z$ để tính $TTC$ chống báo động giả khi xe rung lắc.
    3. Kiến trúc tích hợp bất biến (`FrameRecord contract v1.0`) loại bỏ xung đột gradient so với mạng đa nhiệm chia sẻ backbone.
* **Câu hỏi 3.4**: *"Tập dữ liệu mẫu tự xây dựng hay có sẵn? Có thay đổi gì trên tập dữ liệu có sẵn hay không?"*
  - $\implies$ **Đáp ứng**: Sử dụng 3 tập dữ liệu chuẩn quốc tế (**CULane, BDD100K, KITTI Raw / CARLA**). Có thay đổi kỹ thuật trên tập dữ liệu: chuyển đổi nhãn đa giác sang format YOLO 10 lớp, chuẩn hóa tỷ lệ tọa độ vạch làn, và thuật toán mã băm SHA-256 chống rò rỉ dữ liệu giữa Train/Val.

### 4. Tiêu chí 4: Giá trị của đề tài
* **Câu hỏi 4.1**: *"Đề tài có tính thực tế không? Có thể vận dụng được trong thực tế hay không?"*
  - $\implies$ **Đáp ứng**: Rất thực tế, vì giải quyết được bài toán trang bị ADAS cho hàng triệu xe ô tô phổ thông hiện nay mà không cần chi phí lắp đặt Radar/LiDAR đắt đỏ.
* **Câu hỏi 4.2**: *"Đề tài có ý nghĩa khoa học không?"*
  - $\implies$ **Đáp ứng**: Giải quyết bài toán đánh đổi Pareto 4 chiều ($mAP$, Latency, FPS, VRAM) và tích hợp đa nhiệm thị giác trên luồng xử lý đơn.
* **Câu hỏi 4.3**: *"Đề tài có mới, có sáng tạo không?"*
  - $\implies$ **Đáp ứng**: Sáng tạo ở sự kết hợp giữa mô hình Foundation Model Monocular Metric Depth (Depth Anything V2) mới nhất (2024) với cơ chế NMS-free (YOLOv10 2024) vào một chu trình khép kín end-to-end.




---

## 17. SLIDE 17: THANK YOU & Q&A — LỜI CẢM ƠN & PHIÊN CHẤT VẤN
* **Nội dung**: Chân thành cảm ơn Hội đồng Review 1 Khóa luận Tốt nghiệp, Quý Thầy Cô hướng dẫn và Lắng nghe ý kiến đóng góp học thuật.
* **Cam kết**: Tiếp thu 100% phản hồi từ Hội đồng để hoàn thiện quá trình huấn luyện Confirmation 100 epochs và đóng gói Replay Pipeline cho Review 2.
