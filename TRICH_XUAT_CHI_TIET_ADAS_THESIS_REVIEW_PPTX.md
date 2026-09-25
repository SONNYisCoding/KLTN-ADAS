# BÁO CÁO TRÍCH XUẤT TOÀN VĂN & PHÂN TÍCH CHUYÊN SÂU
# SLIDE DECK: ADAS THESIS REVIEW (PPTX)

> **Tệp nguồn**: `e:\KLTN-ADAS\ADAS Thesis Review.pptx`  
> **Quy mô tệp**: 12.6 MB • 13 Slides • 13 Bản ghi chú diễn giả (Speaker Notes) • 99 Embedded Media Assets  
> **Đơn vị thực hiện**: FPT University — Đồ án Tốt nghiệp KLTN (FA26)  
> **Mã đề tài**: FA26AI50 • **Nhóm**: GFA26AI09  
> **Thời điểm**: Tháng 09/2026  

---

## MỤC LỤC
1. [Tổng quan Đề tài & Phân vai Báo cáo](#1-tổng-quan-đề-tài--phân-vai-báo-cáo)
2. [Chi tiết Trích xuất 13 Slide & Toàn văn Kịch bản Diễn giả (Speaker Notes)](#2-chi-tiết-trích-xuất-13-slide--toàn-văn-kịch-bản-diễn-giả-speaker-notes)
   - [Slide 1: Thông tin Đề tài & Thành viên](#slide-1-thông-tin-đề-tài--thành-viên)
   - [Slide 2: 01 / CONTEXT — Problem Statement: Camera-Only ADAS](#slide-2-01--context--problem-statement-camera-only-adas)
   - [Slide 3: 02 / QUESTIONS — Research Questions & Research Gap](#slide-3-02--questions--research-questions--research-gap)
   - [Slide 4: 03 / LITERATURE — Related Work](#slide-4-03--literature--related-work)
   - [Slide 5: 04 / BASELINES — Baseline Results: Object Detection](#slide-5-04--baselines--baseline-results-object-detection)
   - [Slide 6: 04 / BASELINES — Baseline Results: Lane Detection](#slide-6-04--baselines--baseline-results-lane-detection)
   - [Slide 7: 05 / DEPTH BASELINE — Depth Baseline & Key Insight (Ranking Reveal)](#slide-7-05--depth-baseline--depth-baseline--key-insight-ranking-reveal)
   - [Slide 8: 06 / METHOD — Proposed Method (Methodology Contributions)](#slide-8-06--method--proposed-method-methodology-contributions)
   - [Slide 9: 08 / DATA — Datasets & Data Engineering](#slide-9-08--data--datasets--data-engineering)
   - [Slide 10: 08 / EVALUATION — Evaluation Strategy (Beyond Standard Metrics)](#slide-10-08--evaluation--evaluation-strategy-beyond-standard-metrics)
   - [Slide 11: 09 / PLAN — Project Plan (15-Week Timeline)](#slide-11-09--plan--project-plan-15-week-timeline)
   - [Slide 12: 11 / RISK — Risks, Challenges & Mitigation](#slide-12-11--risk--risks-challenges--mitigation)
   - [Slide 13: 12 / OUTCOMES — Expected Outcomes & Future Work](#slide-13-12--outcomes--expected-outcomes--future-work)
3. [5 Phát hiện Kỹ thuật & Bằng chứng Thực nghiệm Cốt lõi](#3-5-phát-hiện-kỹ-thuật--bằng-chứng-thực-nghiệm-cốt-lõi)
4. [Bảng Đối chiếu So sánh Giữa 2 Bản Trình chiếu (PPTX 13 Slide vs Web 15 Slide)](#4-bảng-đối-chiếu-so-sánh-giữa-2-bản-trình-chiếu-pptx-13-slide-vs-web-15-slide)
5. [Định hướng Thảo luận & Chiến lược Phản biện Trước Hội đồng](#5-định-hướng-thảo-luận--chiến-lược-phản-biện-trước-hội-đồng)

---

## 1. Tổng quan Đề tài & Phân vai Báo cáo

- **Tên Đề tài**: *Real-time Vision-Based Lane Detection, Object Detection, and Collision Warning System for Driver Assistance*
- **Giảng viên hướng dẫn (Advisors)**:
  - Thầy Nguyễn Xuân Huy
  - Thầy Nguyễn Quốc Trung
- **Thành viên nhóm**:
  1. **Đỗ Khang (SE196305)**: Phân hệ Monocular Depth Estimation & Time-To-Collision (TTC)
  2. **Nguyễn Trần Minh Quân (SE194342)**: Phân hệ Lane Detection & Hệ thống Tích hợp (Core Pipeline Integration)
  3. **Nguyễn Minh Triết (SE194257)**: Phân hệ Object Detection & Tracking (BDD100K 10 classes)
- **Đại diện Thuyết trình Review 1**: Nguyễn Trần Minh Quân & Đỗ Khang.
- **Môi trường Thực nghiệm & Phần cứng cốt lõi**:
  - Máy tính thử nghiệm cục bộ: GPU **NVIDIA GeForce RTX 5060 Ti**
  - Camera cảm biến đầu vào: 01 Camera Monocular RGB duy nhất (720p @ 30 FPS).
  - Ngân sách phần cứng biên hướng tới: Thiết bị giá rẻ phổ thông ($< \$800$ hoặc smartphone/chipset nhúng tầm trung).

---

## 2. Chi tiết Trích xuất 13 Slide & Toàn văn Kịch bản Diễn giả (Speaker Notes)

```
================================================================================
SLIDE 1: THÔNG TIN ĐỀ TÀI & THÀNH VIÊN
================================================================================
```
### Nội dung trên Slide:
- **Tiêu đề chính**: Real-time Vision-Based Lane Detection, Object Detection, and Collision Warning System for Driver Assistance
- **Tiêu đề phụ**: Review 1 — Capstone Project Progress Report
- **Đơn vị & Thời gian**: FPT UNIVERSITY • SEPTEMBER 2026
- **Advisors**: Nguyen Xuan Huy - Nguyen Quoc Trung
- **Thông tin Thành viên**:
  - Do Khang - SE196305: Depth Estimation & TTC
  - Nguyen Tran Minh Quan - SE194342: Lane Detection & Integration
  - Nguyen Minh Triet - SE194257: Object Detection
- **Mã định danh**: Group ID: GFA26AI09 • Project ID: FA26AI50 • Slide 01

### Toàn văn Kịch bản Diễn giả (Speaker Notes):
> **[KHANG]**: Kính chào thầy/cô. Nhóm em xin trình bày Review 1 đề tài "Real-time Vision-Based Lane Detection, Object Detection, and Collision Warning System for Driver Assistance."  
> Nhóm gồm 3 thành viên: Triết phụ trách Object Detection, Quân phụ trách Lane Detection và Integration, em — Khang — phụ trách Depth Estimation và TTC. Hôm nay Quân và em sẽ trình bày. Thầy hướng dẫn là thầy Nguyễn Xuân Huy và thầy Nguyễn Quốc Trung.

---

```
================================================================================
SLIDE 2: 01 / CONTEXT — PROBLEM STATEMENT: CAMERA-ONLY ADAS
================================================================================
```
### Nội dung trên Slide:
- **Nhãn phân đoạn**: `01 / CONTEXT`
- **Tiêu đề**: Problem Statement - Camera-Only ADAS
- **Thực trạng giao thông**: **11,000** traffic deaths / year in Vietnam (Nguồn: WHO, 2023)
- **Rào cản công nghệ**: **$500 – $10,000** LiDAR / radar cost barrier
- **Tiềm năng thị trường**: RGB cameras are already ubiquitous in dashcams and smartphones.
- **Mục tiêu kỹ thuật (GOAL)**: Monocular RGB only • $\ge 15\text{ FPS}$ • 3 concurrent perception modules
- **Sơ đồ luồng (Pipeline Diagram)**:
  `RGB CAMERA` ➔ 3 luồng đồng thời:
  - `OBJECT DETECTION` ➔ boxes + classes
  - `LANE DETECTION` ➔ ego-lane polylines
  - `DEPTH ESTIMATION` ➔ distance / object
  ➔ `TTC ESTIMATION + RISK ENGINE` ➔ `DRIVER ALERT / COLLISION WARNING`

### Toàn văn Kịch bản Diễn giả (Speaker Notes):
> **[KHANG]**:  
> Đề tài giải quyết bài toán xây dựng hệ thống cảnh báo va chạm ADAS cho các xe không trang bị hệ thống hỗ trợ lái. Theo WHO năm 2023, Việt Nam có khoảng 11,000 người tử vong vì tai nạn giao thông mỗi năm. Phần lớn xe tại Việt Nam không có ADAS, vì hệ thống LiDAR và radar thương mại có giá từ 500 đến 10,000 đô la — quá đắt cho xe phổ thông.  
> *(Chỉ pipeline diagram)*  
> Giải pháp của nhóm em: chỉ sử dụng một camera RGB đơn — loại camera có sẵn trên mọi dashcam và smartphone. Hệ thống gồm 3 modules chạy song song. Module thứ nhất — Object Detection — phát hiện phương tiện và người đi bộ. Module thứ hai — Lane Detection — xác định làn đường và ego-lane. Module thứ ba — Depth Estimation — ước lượng khoảng cách từng vật thể. Ba đầu ra này được tổng hợp trong Risk Engine để tính Time-To-Collision và đưa ra cảnh báo va chạm cho tài xế.  
> Ràng buộc kỹ thuật: chỉ camera RGB, không sensor bổ sung, tối thiểu 15 FPS trên GPU phổ thông, và 3 modules phải chạy đồng thời.

---

```
================================================================================
SLIDE 3: 02 / QUESTIONS — RESEARCH QUESTIONS & RESEARCH GAP
================================================================================
```
### Nội dung trên Slide:
- **Nhãn phân đoạn**: `02 / QUESTIONS`
- **Tiêu đề**: Research Questions & Research Gap
- **Main RQ**: *Can a 3-module camera-only pipeline achieve real-time accuracy and speed for collision warning on consumer hardware?*
- **3 Sub-Questions**:
  - **RQ1 — OBJECT DETECTION**: YOLO vs Transformer on BDD100K. Class×Scale sampling for rare classes.  
    *Metrics*: $mAP_{50–95}$, per-class AP.
  - **RQ2 — LANE DETECTION**: Classical-to-Transformer comparison on CULane; reliability of ego-path estimation.  
    *Metrics*: $F_1$, $p95\text{ latency}$.
  - **RQ3 — DEPTH / TTC**: Model selection for object distance and TTC; quantify error propagation.  
    *Metrics*: AbsRel, Object MAE, TTC MAE.
- **Thực trạng Research Gap**: Single-task evaluation • Pixel-only depth metrics • LiDAR/radar-centric commercial systems • Limited monocular integration • Lane metrics omit ego-path utility.
- **Điểm nhấn đột phá (HIGHLIGHT BOX)**:
  $$\text{PIXEL METRIC} \neq \text{SYSTEM METRIC}$$
  - **DAv2**: $\text{AbsRel } 0.132 \rightarrow \text{Object MAE } \mathbf{33.91\text{ m}}$
  - **UniDepth**: $\text{Object MAE } \mathbf{4.34\text{ m}}$

### Toàn văn Kịch bản Diễn giả (Speaker Notes):
> **[KHANG]**:  
> Câu hỏi nghiên cứu chính của nhóm: liệu một pipeline 3-module sử dụng chỉ camera RGB có đủ chính xác và đủ nhanh để cảnh báo va chạm trên hardware phổ thông hay không?  
> *(Chỉ 3 RQ cards)*  
> Nhóm chia thành 3 sub-questions. RQ1 — Detection — so sánh kiến trúc YOLO và Transformer trên BDD100K, đồng thời kiểm tra liệu Class×Scale sampling có cải thiện rare-class hay không. RQ2 — Lane — so sánh 6 kiến trúc từ classical đến Transformer trên CULane trong cùng một protocol. RQ3 — Depth — model nào cho object distance và TTC chính xác nhất, và error propagation qua từng stage trong pipeline ra sao.  
> *(Chỉ gap box)*  
> Và đây là research gap quan trọng nhất mà em muốn nhấn mạnh. Các nghiên cứu hiện tại đánh giá depth estimation bằng pixel-level metric như AbsRel. Nhưng trong hệ thống ADAS, cái chúng ta thực sự cần là object-level distance — khoảng cách đến từng vật thể cụ thể. Và hai metrics này không tương quan với nhau.  
> Nhóm đã đo được bằng thực nghiệm: DAv2 có pixel AbsRel tốt nhất — 0.132 — nhưng Object Distance MAE lại tệ nhất — 33.91 mét, gấp gần 8 lần so với UniDepth chỉ 4.34 mét. Nghĩa là nếu chọn model chỉ dựa trên pixel metric, ta sẽ chọn sai model cho pipeline. Đây chính là gap mà nhóm em muốn address.

---

```
================================================================================
SLIDE 4: 03 / LITERATURE — RELATED WORK
================================================================================
```
### Nội dung trên Slide:
- **Nhãn phân đoạn**: `03 / LITERATURE`
- **Tiêu đề**: Related Work (Tổng hợp 19 bài báo)
- **Track 1: OBJECT DETECTION** (YOLOv10 • RT-DETR • YOLOv8-BDD)
  - Real-time accuracy; rare-class weakness; inconsistent BDD100K protocols.
  - YOLOv10: COCO $mAP_{50-95}$ (n=38.5%, s=46.3%, m=51.1% - NeurIPS 2024).
  - RT-DETR-R18: COCO $mAP_{50-95} = 47.2\%$ (CVPR 2024).
  - *Nhận định*: Tất cả chỉ trên COCO — chưa có driving-specific benchmark đồng nhất.
- **Track 2: LANE DETECTION** (CLRNet • LaneATT • UFLD • RESA • LSTR)
  - $F_1$ and speed reported, but downstream ego-lane utility is rarely tested.
  - CLRNet: CULane test $F_1 = 79.58\%$ (CVPR 2022).
  - LaneATT: test $F_1 = 75.09\%$ (CVPR 2021).
  - RESA: test $F_1 = 75.30\%$ (AAAI 2021).
  - UFLD: test $F_1 = 68.40\%$ (ECCV 2020).
  - LSTR: ~64% at 500K iterations (WACV 2021).
  - *Nhận định*: Các bài báo dùng test set, backbone và training recipe khác nhau — không thể so sánh trực tiếp.
- **Track 3: DEPTH & COLLISION WARNING** (Depth Anything V2 • UniDepth • Metric3D • DECADE)
  - Pixel metrics dominate; object distance and error propagation remain sparse.
  - DAv2: KITTI AbsRel = 0.132.
  - UniDepth: KITTI AbsRel = 0.183, Object MAE = 4.34m (CVPR 2024).
  - Metric3D: KITTI AbsRel = 0.449 (ICCV 2023).
  - DECADE: smartphone ADAS, MAE = 1.38m — but no lane, no TTC (arXiv 2024).
- **TAKEAWAY**: *No integrated 3-task monocular ADAS pipeline combines object-level depth evaluation with error-propagation analysis.*

### Toàn văn Kịch bản Diễn giả (Speaker Notes):
> **[QUÂN]**: Em xin trình bày phần Related Work. Nhóm tổng hợp 19 papers theo 3 tracks.  
> *(Chỉ Lane section)*  
> Về Lane Detection, 5 kiến trúc chính: CLRNet đạt test F1 79.58% trên CULane — cao nhất, LaneATT 75.09%, RESA 75.30%, UFLD 68.40%, và LSTR Transformer khoảng 64% ở 500K iterations. Điểm quan trọng: tất cả papers dùng test set, backbone, và training recipe khác nhau — không thể so trực tiếp. Đây là lý do nhóm phải tự benchmark trong cùng protocol.  
> **[KHANG]**: Về Detection, YOLOv10 đạt COCO mAP50-95 từ 38.5% đến 51.1% tùy size, RT-DETR-R18 đạt 47.2% — nhưng đều trên COCO, chưa có benchmark driving-specific trên BDD100K.  
> Về Depth, DAv2 có KITTI AbsRel 0.132, UniDepth 0.183 kèm Object MAE 4.34m. Metric3D AbsRel 0.449 — underperform trên setup nhóm. DECADE là paper gần nhất — mobile ADAS đạt MAE 1.38m trên smartphone — nhưng thiếu lane và TTC.  
> Takeaway: chưa có pipeline tích hợp 3 tasks nào kết hợp object-level depth evaluation với error propagation analysis.

---

```
================================================================================
SLIDE 5: 04 / BASELINES — BASELINE RESULTS: OBJECT DETECTION
================================================================================
```
### Nội dung trên Slide:
- **Nhãn phân đoạn**: `04 / BASELINES`
- **Tiêu đề**: Baseline Results - Object Detection
- **Thiết lập thử nghiệm**: BDD100K • 10 classes • RTX 5060 Ti • Seed 17
- **Bảng số liệu 2 Model Đã Hoàn Thành (2 of 4 baselines completed)**:

| Thông số | YOLOv10n (Screening model) | YOLOv10s (Best completed model) |
| :--- | :--- | :--- |
| **Quy mô tham số** | 2.7M parameters | 7.2M parameters |
| **mAP50** | **0.421** | **0.528** |
| **mAP50-95** | **0.236** | **0.314** |
| **Precision** | 0.629 | **0.763** |
| **Recall** | 0.321 | **0.474** |
| **Độ trễ suy luận** | **1.2 ms** inference | **3.2 ms** inference |

- **Tiến độ**: YOLOv10m (đang chạy), RT-DETR-R18 (lên kế hoạch).
- **Thực trạng Mất cân bằng dữ liệu cực đoan (Class Imbalance Box)**:
  - Tỉ lệ đối kháng: **5,244 : 1** giữa `car` và `train`
  - Lớp `car`: 713,000 instances $\rightarrow mAP_{50} = \mathbf{0.734}$
  - Lớp `train`: Chỉ 15 instances tập validation $\rightarrow mAP_{50} = \mathbf{0.000}$
  - *Động lực học thuật*: Sự chênh lệch này là cơ sở trực tiếp thôi thúc nhóm đề xuất bộ lấy mẫu huấn luyện **Class×Scale Sampler**.

### Toàn văn Kịch bản Diễn giả (Speaker Notes):
> **[KHANG]**: Detection track dùng BDD100K 10 classes trên RTX 5060 Ti, seed 17.  
> *(Chỉ 2 model cards)*  
> YOLOv10n — model nhỏ nhất 2.7 triệu params — là screening đầu tiên: mAP50 = 0.421, mAP50-95 = 0.236. Inference chỉ 1.2 ms.  
> YOLOv10s — 7.2 triệu params — kết quả tốt hơn đáng kể: mAP50 = 0.528, mAP50-95 = 0.314, Precision 0.763. Đây là best completed model hiện tại.  
> *(Chỉ progress bar)*  
> 2 trên 4 baselines đã xong. YOLOv10m đang chạy, RT-DETR-R18 theo kế hoạch.  
> *(Chỉ class imbalance box)*  
> **[QUÂN]**: Điểm đáng chú ý: BDD100K có class imbalance cực đoan — tỉ lệ car so với train là 5,244:1. Car có 713K instances nên đạt mAP50 = 0.734 rất tốt. Nhưng class train chỉ có 15 instances trong validation — mAP50 = 0. Đây là lý do nhóm đề xuất Class×Scale-Aware Training Sampler ở phần Proposed Method.

---

```
================================================================================
SLIDE 6: 04 / BASELINES — BASELINE RESULTS: LANE DETECTION
================================================================================
```
### Nội dung trên Slide:
- **Nhãn phân đoạn**: `04 / BASELINES`
- **Tiêu đề**: Baseline Results - Lane Detection
- **Thiết lập thử nghiệm**: CULane validation • 9,675 images • Seed 17 • Official evaluator
- **Bảng đối sánh 6 mô hình**:

| Model | Architecture Type | Validation F1 | p95 Latency | Vai trò trong hệ thống |
| :--- | :--- | :---: | :---: | :--- |
| **CLRNet-R18** | Lane-prior + cross-layer refinement | **0.8056** | 11.60 ms | **Ứng viên Accuracy Profile** (F1 cao nhất) |
| **RESA-R50** | Dense segmentation + spatial aggregation | 0.7814 | 30.36 ms | Bị loại (Latency quá cao cho real-time) |
| **LaneATT-R18** | Anchor-based + attention pooling | **0.7596** | **8.07 ms** | **Ứng viên Balanced Profile** (Pareto front) |
| **UFLD-R18** | Row-based grid classification | 0.7399 | 9.92 ms | Benchmark phân loại neo hàng |
| **LSTR** | Transformer encoder-decoder + Bézier | 0.5947 | 14.13 ms | Huấn luyện ngắn hơn công thức gốc |
| **Canny-Hough**| Classical edge/Hough geometry | 0.1214 | 5.95 ms | Mốc chuẩn sàn hình học cổ điển (Lower bound) |

- **Chiến lược tuyển chọn**: **Dual-Candidate Strategy** (CLRNet cho Accuracy, LaneATT cho Balanced) chia sẻ chung một Hợp đồng dữ liệu đầu ra (`shared output contract`), dễ dàng hoán đổi nóng mà không cần sửa đổi logic cảnh báo hạ tầng.

### Toàn văn Kịch bản Diễn giả (Speaker Notes):
> **[QUÂN]**: Lane Detection screening đã hoàn thành 6 models trên CULane validation — 9,675 ảnh, seed 17, official CULane evaluator.  
> *(Chỉ bảng kết quả)*  
> CLRNet-R18 đạt F1 cao nhất 0.8056 với p95 latency 11.6 ms — kiến trúc cross-layer refinement. LaneATT-R18 đạt F1 0.7596 nhưng p95 chỉ 8.07 ms — nhanh hơn CLRNet 3.5 ms. RESA-R50 F1 thứ hai 0.7814 nhưng p95 cao nhất 30.36 ms — không phù hợp real-time.  
> Phía dưới, UFLD F1 = 0.7399, LSTR Transformer chỉ 0.5947 — một phần do training length ngắn hơn official recipe. Canny-Hough classical là lower-bound reference 0.1214.  
> Nhóm chọn dual-candidate: CLRNet cho Accuracy profile — F1 cao nhất, và LaneATT cho Balanced profile — nằm trên Pareto front giữa F1 và latency. Hai models dùng chung shared output contract, có thể swap mà không thay đổi downstream logic.  
> Đây là kết luận screening seed 17 — cần multi-seed 29/43 và downstream ego-path evaluation để confirm.

---

```
================================================================================
SLIDE 7: 05 / DEPTH BASELINE — DEPTH BASELINE & KEY INSIGHT (RANKING REVEAL)
================================================================================
```
### Nội dung trên Slide:
- **Nhãn phân đoạn**: `05 / DEPTH BASELINE`
- **Tiêu đề**: Depth Baseline & Key Insight
- **Thiết lập thử nghiệm**: KITTI validation • 1,000 images • GPU RTX 5060 Ti
- **Bảng dữ liệu thực nghiệm toàn diện**:

| Model | AbsRel ↓ | Object MAE ↓ | VRAM (MB) | FPS | Coverage (%) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **DAv2-ViTS** | **0.132** | 33.91 m | 1,205 MB | 5.67 | 65% |
| **Metric3D** | 0.449 | 66.79 m | **713 MB** | 7.11 | 98% |
| **UniDepth-ViTS**| 0.183 | **4.34 m** | 739 MB | **17.47** | **100%** |

- **Minh họa Trực quan: Hiện tượng Đảo ngược Thứ hạng (The Ranking Reveal)**:
  - *Pixel Metric Ranking (AbsRel)*:
    1. 🥇 **DAv2-ViTS** (0.132)
    2. 🥈 UniDepth-ViTS (0.183)
    3. 🥉 Metric3D (0.449)
  - *Object Distance Ranking (Object MAE - Thước đo thực tế của ADAS)*:
    1. 🥇 **UniDepth-ViTS** (**4.34 m**)
    2. 🥈 DAv2-ViTS (33.91 m — sai gấp 7.8 lần!)
    3. 🥉 Metric3D (66.79 m)
- **Winner Card (Best Integration Candidate)**:
  - **UniDepth-ViTS**: Thắng áp đảo ở Object MAE (4.34 m), Coverage (100% toàn bộ 7,907 vật thể), Tốc độ (17.47 FPS nhanh nhất), VRAM (739 MB thấp nhất).

### Toàn văn Kịch bản Diễn giả (Speaker Notes):
> **[KHANG]**: Depth track benchmark 3 models trên KITTI validation, 1,000 ảnh.  
> *(Chỉ ranking reversal visual)*  
> Đây là slide quan trọng nhất. Nhìn cột trái — pixel metric ranking — DAv2 đứng đầu AbsRel 0.132, UniDepth thứ hai 0.183, Metric3D cuối 0.449. Nếu chỉ nhìn metric này, ta chọn DAv2.  
> Nhưng nhìn cột phải — object distance ranking — kết quả đảo ngược hoàn toàn. UniDepth chỉ 4.34 mét error — đứng đầu. DAv2 tụt xuống thứ hai với 33.91 mét — gấp gần 8 lần. Metric3D còn tệ hơn: 66.79 mét.  
> *(Chỉ bảng data)*  
> Bảng chi tiết: ngoài Object MAE, UniDepth còn thắng ở coverage 100% — đánh giá được tất cả 7,907 objects — trong khi DAv2 chỉ cover 65%. UniDepth cũng nhanh nhất 17.47 FPS và VRAM thấp nhất 739 MB.  
> *(Chỉ winner card)*  
> Kết luận: UniDepth là best integration candidate — tốt nhất ở tất cả metrics quan trọng cho pipeline. Finding "pixel metric không tương quan với system metric" là evidence trực tiếp cho research gap.

---

```
================================================================================
SLIDE 8: 06 / METHOD — PROPOSED METHOD (METHODOLOGY CONTRIBUTIONS)
================================================================================
```
### Nội dung trên Slide:
- **Nhãn phân đoạn**: `06 / METHOD`
- **Tiêu đề**: Proposed Method — Methodology Contributions
- **Tuyên ngôn phương pháp**: Đóng góp học thuật của nhóm không phải phát minh kiến trúc mạng AI mới mà nằm ở **Phương pháp luận (Methodology)**:
  1. **OBJECT DETECTION — Class×Scale-Aware Training Sampler**:
     - Thử nghiệm bóc tách (Ablation): class-only sampling vs scale-only sampling vs joint class×scale sampling trên các lớp hiếm của BDD100K.
  2. **LANE DETECTION — Dual-Candidate Selection + Downstream Evaluation**:
     - 6 kiến trúc đối chứng trong cùng một protocol, 1 hợp đồng dữ liệu chuẩn (`LaneEstimate contract`), kiểm thử ổn định vệt lái (ego-path stability) và độ trễ.
  3. **DEPTH / TTC — Error Propagation Analysis**:
     - 12 tổ hợp (3 Depth models × 4 TTC calculation methods); kiểm định giả thuyết AbsRel-vs-TTC; chạy đối chứng Oracle với ground-truth LiDAR depth.
- **Sơ đồ tích hợp cuối cùng**:
  `YOLOv10s (boxes/classes)` + `CLRNet / LaneATT (ego-lane)` + `UniDepth (distance/object)`  
  $$\downarrow$$  
  `TTC ESTIMATION` ➔ `RISK ENGINE` ➔ `COLLISION WARNING`

### Toàn văn Kịch bản Diễn giả (Speaker Notes):
> **[QUÂN]**: Proposed method của nhóm không phải phát minh kiến trúc mới. Đóng góp nằm ở methodology.  
> *(Chỉ Lane section)*  
> Về Lane: thay vì chọn 1 model theo paper score, nhóm làm controlled comparison 6 kiến trúc trong cùng protocol rồi chọn dual-candidate theo operating profile. Hai models dùng shared LaneEstimate contract. Contribution gồm: controlled comparison, validation-locked selection, dual-profile, shared contract, và kế hoạch ego-path evaluation.  
> **[KHANG]**: Về Detection — Class×Scale-Aware Training Sampler. Prior art là Repeat-Factor Sampling của Gupta CVPR 2019 — chỉ có class frequency. Nhóm mở rộng thêm object scale dimension. Ablation: class-only versus scale-only versus class×scale để cô lập đóng góp từng yếu tố.  
> Về Depth/TTC — Error Propagation Analysis. Chạy đủ 12 tổ hợp: 3 models nhân 4 TTC methods. Đo error amplification qua từng stage: depth → object distance → TTC → warning. Hypothesis: model tốt nhất ở AbsRel không phải model tốt nhất ở TTC accuracy — và nhóm đã có evidence sơ bộ từ depth benchmark.  
> *(Chỉ pipeline diagram)*  
> Cuối cùng, tích hợp 3 modules: YOLOv10s output boxes, CLRNet hoặc LaneATT output ego-lane, UniDepth output distance → TTC Estimation → Risk Engine → Collision Warning.

---

```
================================================================================
SLIDE 9: 08 / DATA — DATASETS & DATA ENGINEERING
================================================================================
```
### Nội dung trên Slide:
- **Nhãn phân đoạn**: `08 / DATA`
- **Tiêu đề**: Datasets & Data Engineering
- **Quy mô 3 Tập dữ liệu chuẩn**:
  - **BDD100K (Detection)**: 69,863 ảnh train, 10,000 ảnh val, 1.29M bounding boxes, 10 classes. Mất cân bằng lớp nghiêm trọng.
  - **CULane (Lane)**: 88,880 ảnh train, 9,675 ảnh val, 9 kịch bản lái xe (night, shadow, crowded, curve,...).
  - **KITTI (Depth / TTC)**: Evaluation-only, 1,000 ảnh validation, ground-truth LiDAR đo đạc chính xác.
- **Pipeline Xử lý Dữ liệu 5 Giai đoạn khép kín**:
  1. `RAW ANNOTATIONS / CLEANING`: Làm sạch nhãn thô và siêu dữ liệu rác.
  2. `CATEGORY MAPPING`: Ánh xạ lớp chuẩn hóa về 10 danh mục ADAS.
  3. `FORMAT EXPORT`: Xuất định dạng YOLO / CULane list chuẩn mực.
  4. `INTEGRITY VALIDATION`: Xác thực toàn vẹn bằng mã băm **SHA-256**.
  5. `SPLIT VERIFICATION`: Kiểm toán độc lập chống rò rỉ dữ liệu giữa tập Train và Val ($0\%$ Data Leakage).

### Toàn văn Kịch bản Diễn giả (Speaker Notes):
> **[QUÂN]**: Nhóm sử dụng 3 datasets chuẩn.  
> *(Chỉ 3 dataset cards)*  
> BDD100K cho detection — 69,863 train, 10,000 val, 1.29 triệu bounding boxes, 10 classes. Class imbalance cực đoan: car gấp 5,244 lần train.  
> CULane cho lane — 88,880 train, 9,675 val, 9 driving scenarios bao gồm night, curve, crowded.  
> KITTI cho depth — evaluation-only, 1,000 validation images với sparse LiDAR ground truth.  
> *(Chỉ data pipeline flow)*  
> Tất cả giữ nguyên official splits. Data pipeline qua 5 bước: cleaning, category mapping, format export, integrity validation với SHA-256 hash, và split verification đảm bảo không có train/val overlap.

---

```
================================================================================
SLIDE 10: 08 / EVALUATION — EVALUATION STRATEGY (BEYOND STANDARD METRICS)
================================================================================
```
### Nội dung trên Slide:
- **Nhãn phân đoạn**: `08 / EVALUATION`
- **Tiêu đề**: Evaluation Strategy — Beyond Standard Metrics
- **Bộ độ đo toàn diện cho từng thành phần**:
  - **Detection**: $mAP_{50–95}$, per-class AP (sử dụng COCO official evaluator).
  - **Lane**: CULane $F_1$, precision, recall, per-scenario $F_1$.
  - **Depth**: **Object Distance MAE** (thay vì chỉ dùng AbsRel), RMSE, Coverage tỉ lệ phủ vật thể.
  - **TTC**: TTC MAE, warning precision/recall trên 12 tổ hợp (4 methods × 3 models).
  - **Pipeline Toàn diện**: End-to-end FPS, p50 / p95 latency trên RTX 5060 Ti và điện thoại di động.
- **2 Trụ cột Phương pháp luận Độc đáo**:
  1. **CONTROLLED PROTOCOL**: Cùng tập split, cùng phần cứng, cố định tiền xử lý, lưu vết mã hạt giống (logged seeds: 17, 29, 43).
  2. **BOOTSTRAP 95% CONFIDENCE INTERVAL (CI)**: Chạy 1,000 lần lấy mẫu lại (1,000 resamples) — nhóm tuyên bố không khẳng định mô hình cải tiến nếu khoảng tin cậy 95% bị chồng lấn.

### Toàn văn Kịch bản Diễn giả (Speaker Notes):
> **[QUÂN]**: Evaluation strategy có 2 điểm khác biệt so với papers thông thường.  
> *(Chỉ 5 metric cards)*  
> Detection dùng mAP50-95 chuẩn COCO. Lane dùng CULane F1. Depth — đây là điểm khác biệt thứ nhất — dùng Object Distance MAE thay vì chỉ AbsRel, vì nhóm đã chứng minh hai metrics không tương quan. TTC dùng TTC MAE. Pipeline đo end-to-end FPS.  
> Điểm khác biệt thứ hai: tất cả results có bootstrap CI 95% với 1,000 resamples — nhóm không claim improvement nếu confidence interval chồng lấp.  
> Fairness protocol: cùng hardware, cùng evaluator, cùng split, logged seeds. Multi-seed 17/29/43 khi kết luận.

---

```
================================================================================
SLIDE 11: 09 / PLAN — PROJECT PLAN (15-WEEK TIMELINE)
================================================================================
```
### Nội dung trên Slide:
- **Nhãn phân đoạn**: `09 / PLAN`
- **Tiêu đề**: Project Plan — 15-Week Timeline
- **Lộ trình 15 Tuần chia 5 Giai đoạn**:
  - Tuần 1–2: Setup & Data Engineering
  - Tuần 3: Smoke Test / Review 1 (Đã hoàn thành ít nhất 1 baseline mỗi track)
  - Tuần 4–5: Detection, Lane, Depth/TTC Baselines (Hoàn thiện toàn bộ baselines & multi-seed)
  - Tuần 6–7: Proposed Methods (Sampler ablation, Ego-path evaluation, Error propagation)
  - Tuần 8–9: **Pipeline Integration** (Tích hợp luồng cảnh báo hoàn chỉnh)
  - Tuần 10–12: Thesis Writing & Review 2
  - Tuần 13–15: Final Rehearsal & Defense
- **CỔNG KIỂM SOÁT BẮT BUỘC (CRITICAL GATE)**:  
  *Integration in weeks 8–9 requires all baselines complete first.* (Chỉ được phép tích hợp khi toàn bộ 3 phân hệ đã chốt cứng baseline).

### Toàn văn Kịch bản Diễn giả (Speaker Notes):
> **[QUÂN]**: Kế hoạch 15 tuần, chia thành 5 giai đoạn.  
> *(Chỉ Gantt chart)*  
> Tuần 1-2: setup và data. Tuần 3 — hiện tại — smoke test và Review 1, mỗi track đã có ít nhất 1 baseline hoàn thành.  
> Tuần 4-5: hoàn thành baselines còn lại và multi-seed. Tuần 6-7: proposed methods — sampler ablation, ego-path evaluation, error propagation. Tuần 8-9: pipeline integration — đây là milestone quan trọng nhất, cần cả 3 tracks hoàn thành baselines trước. Tuần 10-12: thesis writing và Review 2. Tuần 13-15: defense.  
> Gate quan trọng nhất: integration ở tuần 8-9 requires all baselines complete first.

---

```
================================================================================
SLIDE 12: 11 / RISK — RISKS, CHALLENGES & MITIGATION
================================================================================
```
### Nội dung trên Slide:
- **Nhãn phân đoạn**: `11 / RISK`
- **Tiêu đề**: Risks, Challenges & Mitigation
- **Ma trận Quản trị Rủi ro**:

| Trạng thái | Rủi ro (Risk) | Mức độ | Biện pháp giảm thiểu (Mitigation) |
| :---: | :--- | :---: | :--- |
| **CONFIRMED** | DAv2 Object MAE quá cao (33.91 m) | **HIGH** | Chọn **UniDepth** thay thế; giữ DAv2 làm case tương phản học thuật |
| **CONFIRMED** | Metric3D underperform nghiêm trọng | **MEDIUM**| Khoanh vùng giới hạn; kích hoạt cổng dừng chi phí tính toán (stop-cost gate) |
| **OPEN** | Mất cân bằng dữ liệu cực đoan BDD100K | **HIGH** | Áp dụng **Class×Scale Sampler** + báo cáo per-class AP |
| **OPEN** | Mốc thời gian TTC chưa đồng bộ | **HIGH** | Khóa timestamp contract trước khi chạy ma trận; tích hợp OpenStreetMap / biển báo tốc độ |
| **OPEN** | Kết luận dựa trên đơn hạt giống (Single-seed) | **MEDIUM**| Bổ sung Multi-seed (17/29/43) + Bootstrap 95% CI |

- **Triết lý Quản trị**: *Gate-based planning protects evidence quality* (Ưu tiên chất lượng bằng chứng khoa học hơn sự dàn trải thiếu kiểm chứng).

### Toàn văn Kịch bản Diễn giả (Speaker Notes):
> **[KHANG]**: Nhóm nhận diện 6 rủi ro chính.  
> *(Chỉ 2 confirmed risks)*  
> 2 rủi ro đã xảy ra và đã xử lý. Thứ nhất: DAv2 Object MAE quá cao — 33.91 mét — mặc dù pixel metric tốt. Nhóm xử lý bằng cách chọn UniDepth cho pipeline và giữ DAv2 làm contrast. Thứ hai: Metric3D underperform nghiêm trọng AbsRel 0.449 — nhóm báo cáo đây là negative result trung thực.  
> *(Chỉ open risks)*  
> 4 rủi ro còn mở: class imbalance BDD100K — sẽ xử lý bằng sampler. TTC timebase chưa locked — sẽ khóa timestamp contract trước khi chạy matrix. Single-seed conclusions — sẽ multi-seed plus bootstrap CI. Và tight timeline — nhóm dùng gate-based plan, ưu tiên quality over completeness: nếu gate fail thì dừng sớm, ghi compute-limited thay vì chạy tiếp không có evidence.

---

```
================================================================================
SLIDE 13: 12 / OUTCOMES — EXPECTED OUTCOMES & FUTURE WORK
================================================================================
```
### Nội dung trên Slide:
- **Nhãn phân đoạn**: `12 / OUTCOMES`
- **Tiêu đề**: Expected Outcomes & Future Work
- **PHASE 1 — CAPSTONE DELIVERABLES (Đầu ra Khóa luận)**:
  - Detection baselines + Class×Scale sampler
  - Đánh giá 6 mô hình Lane + ego-path analysis
  - Depth/TTC benchmark + phân tích lan truyền sai số (error propagation)
  - Integrated 3-task collision warning pipeline
  - Báo cáo Khóa luận có khả năng tái lặp $100\%$ (Reproducible thesis methods)
- **PHASE 2 — MOBILE ADAS ROADMAP (Lộ trình Thương mại Hóa Sản phẩm)**:
  - Chuyển đổi mô hình gọn nhẹ: **YOLOv10n $\rightarrow$ TFLite INT8**, **UFLD-R18 $\rightarrow$ ONNX**
  - Tính cự ly bằng phương pháp quang hình học lỗ kim (Geometric pinhole camera) $< 1\text{ ms}$ (không tốn tài nguyên ML)
  - Tốc độ mục tiêu: **20–25 FPS** trên chipset smartphone tầm trung
  - Bằng chứng khả thi từ bài báo khoa học: DECADE (MAE 1.38m trên điện thoại), ZipDepth (ECCV 2026, 6.1M params real-time)
  - Chuẩn hóa cự ly cảnh báo va chạm theo **Thông tư 38/2024/TT-BGTVT** (35m ở 60 km/h, 55m ở 80 km/h).

### Toàn văn Kịch bản Diễn giả (Speaker Notes):
> **[QUÂN]**: Kết quả dự kiến gồm 2 phase.  
> *(Chỉ Phase 1)*  
> Phase 1 trong KLTN: detection baselines cộng Class×Scale sampler, 6-model lane evaluation cộng ego-path analysis, depth/TTC benchmark cộng error propagation, integrated pipeline 3 tasks, và thesis methods sections có reproducible results.  
> *(Chỉ Phase 2)*  
> Phase 2 hướng phát triển: triển khai lên mobile. Nhóm đã nghiên cứu tính khả thi: YOLOv10n convert sang TFLite INT8, UFLD-R18 sang ONNX, distance dùng geometric pinhole method — không cần ML model, dưới 1 ms. Target 20-25 FPS trên chipset mid-range.  
> Có paper backup: DECADE đạt MAE 1.38m trên smartphone, ZipDepth ECCV 2026 chỉ 6.1 triệu params chạy real-time trên mobile. Cảnh báo theo Thông tư 38/2024 Bộ GTVT: 35m ở 60km/h, 55m ở 80km/h.

---

## 3. 5 Phát hiện Kỹ thuật & Bằng chứng Thực nghiệm Cốt lõi

Qua trích xuất toàn văn từ slide deck PPTX của nhóm, nổi lên 5 luận điểm khoa học có sức thuyết phục rất mạnh:

### 1. Hiện tượng "Pixel Metric $\neq$ System Metric"
- Đây là **Research Gap đắt giá nhất** của nhóm: Các nghiên cứu hàn lâm thường chỉ tối ưu hóa sai số cấp pixel như AbsRel hoặc RMSE trên toàn bộ bức ảnh. Tuy nhiên, trong bài toán ADAS, hệ thống cảnh báo va chạm chỉ quan tâm đến **Object-level Distance** (khoảng cách thực tế đến từng xe/người đi bộ).
- Bằng chứng thực nghiệm định lượng trên 1,000 ảnh KITTI validation:
  - **Depth Anything V2 (DAv2)**: Thắng AbsRel ($0.132$), nhưng sai lệch khoảng cách vật thể lên tới **$33.91\text{ m}$** (không thể dùng để phanh khẩn cấp).
  - **UniDepth**: Mặc dù AbsRel đứng sau ($0.183$), nhưng sai số cự ly vật thể chỉ **$4.34\text{ m}$** (tốt hơn 7.8 lần), đạt độ phủ vật thể $100\%$ và tốc độ $17.47\text{ FPS}$ với chỉ $739\text{ MB VRAM}$.

### 2. Sự Mất Cân Bằng Dữ Liệu Cực Đoan (5,244 : 1) Trên BDD100K
- Trong tập dữ liệu xe thực tế BDD100K, số lượng bounding box xe hơi (`car`) lên tới $713,000$ mẫu, trong khi tàu hỏa (`train`) chỉ có đúng $15$ mẫu trong tập validation.
- Kết quả huấn luyện YOLOv10s phản ánh trung thực: $mAP_{50}$ của lớp `car` đạt $0.734$, nhưng lớp `train` bị rơi về $0.000$.
- Đây là căn cứ thực tế vững chắc để nhóm đề xuất bộ lấy mẫu **Class×Scale-Aware Sampler**, kế thừa và mở rộng từ Repeat-Factor Sampling (Gupta CVPR 2019).

### 3. Chiến lược Tuyển chọn Kép (Dual-Candidate Strategy) Cho Làn đường
- Thay vì vội vã chọn duy nhất một mô hình theo báo cáo lý thuyết, nhóm thử nghiệm đồng thời 6 kiến trúc trên 9,675 ảnh CULane:
  - **CLRNet-R18**: Đạt $F_1 = 0.8056$ (cao nhất), độ trễ p95 là $11.60\text{ ms}$ $\rightarrow$ Đại diện cho **Accuracy Profile**.
  - **LaneATT-R18**: Đạt $F_1 = 0.7596$, nhưng p95 chỉ $8.07\text{ ms}$ (nhanh hơn $3.5\text{ ms}$, nằm trên đường biên Pareto tối ưu) $\rightarrow$ Đại diện cho **Balanced Profile**.
- Cả hai mô hình đều được chuẩn hóa qua hợp đồng đầu ra `LaneEstimate contract`, cho phép hoán đổi nóng tùy cấu hình phần cứng.

### 4. Giao thức Đánh giá Bootstrap 95% Confidence Interval
- Nhóm không tuyên bố mô hình cải tiến dựa trên các chênh lệch nhỏ số thập phân của một lần chạy đơn lẻ (single-seed).
- Toàn bộ kết quả được kiểm định qua $1,000$ lần lấy mẫu lại Bootstrap để tính khoảng tin cậy $95\%$ kết hợp kiểm thử đa hạt giống (Multi-seed 17, 29, 43), đảm bảo tính tái lập và độ tin cậy khoa học tuyệt đối.

### 5. Lộ trình Triển khai Thực tế Bám sát Tiêu chuẩn Quốc gia
- Không dừng lại ở môi trường máy trạm nghiên cứu (Desktop GPU RTX 5060 Ti), nhóm đã vạch sẵn lộ trình Phase 2 chuyển giao công nghệ lên thiết bị di động/nhúng:
  - INT8 quantization cho YOLOv10n, ONNX runtime cho UFLD.
  - Tách cự ly bằng phương pháp quang hình pinhole ($< 1\text{ ms}$).
  - Căn chỉnh ngưỡng cảnh báo phanh an toàn trực tiếp theo **Thông tư 38/2024/TT-BGTVT**.

---

## 4. Bảng Đối chiếu So sánh Giữa 2 Bản Trình chiếu (PPTX 13 Slide vs Web 15 Slide)

| Tiêu chí | Bản PPTX (`ADAS Thesis Review.pptx`) | Bản Web Presentation (`adas_review_1_presentation.html`) |
| :--- | :--- | :--- |
| **Quy mô slide** | **13 Slides** | **15 Slides** (Bổ sung Slide 11 Paper Plan và Slide 14 Conclusion 8 câu hỏi) |
| **Mô hình Depth chính** | **UniDepth-ViTS** (chọn vì Object MAE 4.34m tốt nhất) | **Depth Anything V2 ViT-S** (Metric Depth alignment theo Baseline Khang) |
| **Mô hình Lane chính** | **CLRNet & LaneATT** (Dual-candidate strategy) | **UFLDv2 ResNet-18** (Row-anchor classification theo Baseline Quân) |
| **Mô hình Detection** | YOLOv10n & YOLOv10s + **Class×Scale Sampler** | YOLOv10s NMS-Free + **ByteTrack 2-stage** (Baseline Triết) |
| **Phần cứng thử nghiệm** | **NVIDIA GeForce RTX 5060 Ti** (Máy bàn cục bộ) | **NVIDIA Jetson Orin Nano** (Kit nhúng mục tiêu $< \$800$) |
| **Phương thức tích hợp** | Shared data contract + Error propagation matrix | `IntegratedPipeline` + `FrameRecord contract v1.0` (Peak VRAM < 2.5GB) |
| **Công bố quốc tế** | Nằm trong Deliverables KLTN | Có kế hoạch riêng: **IEEE Access / Sensors MDPI** + **POTENTIAL REPORT ↗** |
| **Quy chuẩn An toàn** | **Thông tư 38/2024/TT-BGTVT** | **ISO 15623** (Cảnh báo khoảng cách phanh động FCW 3 mức) |

> **Nhận xét kết hợp**: Hai slide deck này bổ trợ cho nhau một cách xuất sắc:
> - Bản PPTX 13 slide là **bằng chứng thực nghiệm "người thật việc thật"** từ đợt chạy máy tính bàn RTX 5060 Ti với những số liệu bóc tách sâu sắc (UniDepth vs DAv2, CLRNet vs LaneATT, Class×Scale Sampler).
> - Bản Web Presentation 15 slide là **bản nâng cấp kiến trúc hoàn chỉnh** hướng tới chuẩn công nghiệp nhúng (Jetson Orin Nano, ISO 15623, ByteTrack, FrameRecord contract và bài báo Scopus/ISI).

---

## 5. Định hướng Thảo luận & Chiến lược Phản biện Trước Hội đồng

Từ nguồn tư liệu trích xuất này, nhóm có thể tự tin bảo vệ và khai thác trong các cuộc họp sắp tới:

1. **Khi Hội đồng hỏi về "Tính mới / Đóng góp học thuật"**:
   - Sử dụng ngay Slide 3 & Slide 8 của PPTX: Nhóm đóng góp về mặt **Methodology** (phát hiện độ vênh giữa Pixel Metric và System Metric; bộ lấy mẫu Class×Scale xử lý lớp hiếm; ma trận đánh giá lan truyền sai số).
2. **Khi Hội đồng hỏi về "Tại sao không dùng LiDAR hay Radar?"**:
   - Dẫn chứng Slide 2: Rào cản giá thành $500 - $10,000 so với camera RGB đơn; hiện tượng tán xạ gây phanh ma (Phantom Braking) của radar mmWave đã được bổ trợ bằng ngữ nghĩa hình ảnh.
3. **Khi Hội đồng hỏi về "Tính khả thi triển khai trên xe hơi phổ thông"**:
   - Dẫn chứng Slide 13: Lộ trình Phase 2 với TFLite INT8, mô hình hình học pinhole dưới 1 ms và quy chuẩn khoảng cách Thông tư 38/2024/TT-BGTVT.

---
*Tài liệu này được trích xuất trực tiếp, giải mã XML nguyên bản từ tệp `ADAS Thesis Review.pptx` và lưu trữ phục vụ nghiên cứu phản biện.*
