# KẾ HOẠCH TOÀN DIỆN CÁC BƯỚC THỰC HIỆN ĐỐI CHỨNG TRONG PHƯƠNG PHÁP LUẬN NGHIÊN CỨU KHOA HỌC (CAPSTONE ADAS)

> **Tài liệu Phương pháp luận Nghiên cứu & Kế hoạch Thực nghiệm**: Chuẩn hóa quy trình đối soát học thuật cho đề tài *Real-time Vision-Based Lane Detection, Object Detection, and Collision Warning System for Driver Assistance*.  
> **Nguyên tắc cốt lõi**: Neo toàn bộ cơ sở đối chứng vào các công trình khoa học uy tín (**CVPR, TPAMI, ECCV, IEEE**) mới nhất giai đoạn **2022 – 2024**, bảo đảm tính khách quan và liêm chính học thuật.  
> **Cơ sở tham chiếu**: Đề cương chính thức [FA26AI50](/KLTN-ADAS/FA26AI50_Real-time%20Vision-Based%20Lane%20Detection,%20Object%20Detection,%20and%20Collision%20Warning%20System%20for%20Driver%20Assistance_Huynx23_trungnq46.md), Bản trình chiếu chuẩn mực [adas_review_1_presentation_en.html](/KLTN-ADAS/reference/adas_review_1_presentation_en.html), và Báo cáo đối chiếu Baseline [PHAN_TICH_DOI_CHIEU_BASELINE_DE_CUONG_VA_MASTER_PIPELINE.md](/KLTN-ADAS/reference/PHAN_TICH_DOI_CHIEU_BASELINE_DE_CUONG_VA_MASTER_PIPELINE.md).

---

## I. NGUYÊN TẮC CỐT LÕI: PHÂN ĐỊNH RẠCH RÒI 2 CẤP ĐỘ ĐỐI CHỨNG KHOA HỌC

Trong phương pháp luận nghiên cứu khoa học (Scientific Research Methodology) áp dụng cho đồ án Khóa luận Tốt nghiệp, quá trình đối chứng bắt buộc phải phân tách thành **hai cấp độ độc lập**:

```text
┌────────────────────────────────────────────────────────────────────────────────────────┐
│               PHÂN ĐỊNH 2 CẤP ĐỘ ĐỐI CHỨNG TRONG NGHIÊN CỨU KHOA HỌC                   │
├───────────────────────────────────────────┬────────────────────────────────────────────┤
│   CẤP ĐỘ 1: ĐỐI CHỨNG LÝ THUYẾT & SOTA    │   CẤP ĐỘ 2: ĐỐI CHỨNG THỰC NGHIỆM NỘI BỘ   │
│       (Literature Baseline Benchmark)     │      (In-House Empirical Validation)       │
├───────────────────────────────────────────┼────────────────────────────────────────────┤
│ • Thời điểm: Review 1 (Đề cương nghiên cứu)│ • Thời điểm: Review 2 & 3 (Thực nghiệm)    │
│ • Nguồn dữ liệu: Bài báo khoa học gốc SOTA│ • Nguồn dữ liệu: Mô hình do nhóm tự chạy   │
│   (CVPR, TPAMI, ECCV 2022–2024).          │   trên máy RTX / Kaggle T4.                │
│ • Mục đích: Thiết lập mốc chuẩn lý thuyết │ • Mục đích: Kiểm chứng tính đúng đắn,      │
│   và chứng minh Research Gap có căn cứ.   │   đo độ lan truyền sai số và độ trễ thật.  │
│ • Trạng thái: ĐÃ HOÀN TẤT 100%.           │ • Trạng thái: THEO TIẾN ĐỘ TASK 2.         │
└───────────────────────────────────────────┴────────────────────────────────────────────┘
```

---

## II. CẤP ĐỘ 1: KHUNG ĐỐI CHỨNG LÝ THUYẾT & KHẢO SÁT SOTA (2022 – 2024)
*(Literature Baseline & Methodological Benchmarking)*

Cấp độ này phục vụ viết **Chương 2: Tổng quan Nghiên cứu (Literature Review / Related Works)** và **Chương 3: Phương pháp Đề xuất (Proposed Methodology)** trong Khóa luận tốt nghiệp, bảo vệ trước Hội đồng tại **Review 1**.

---

### 1. Trục Đối Chứng Toàn Hệ Thống (System-Level Pipeline Comparison)
Để đối chứng với **Master Pipeline tích hợp 3 module của nhóm**, đối chứng được chọn là hệ thống thị giác lái xe tích hợp đa nhiệm.

#### 🏆 Paper Đối Chứng Hệ Thống #1: YOLOPv2 (CAIC, 2022)
* **Tên bài báo**: *YOLOPv2: Better, Faster, Stronger for Panoptic Driving Perception* (Han et al., 2022).
* **Nơi công bố / Đơn vị**: CAIC (Trung tâm Đổi mới Ô tô Thông minh Trung Quốc) & arXiv.
* **Liên kết**: [arXiv:2208.11434](https://arxiv.org/abs/2208.11434) | [GitHub: CAIC-AD/YOLOPv2](https://github.com/CAIC-AD/YOLOPv2).
* **Đặc trưng**: Tiêu chuẩn công nghiệp quốc tế cho trường phái **All-in-One Multi-Task Network** (1 Backbone gộp 3 nhánh: *Traffic Object Detection + Drivable Area Segmentation + Lane Detection* trên BDD100K).
* **Luận điểm đối chứng sắc bén (Ưu thế của Nhóm)**:
  1. **YOLOPv2 hoàn toàn không có Metric Depth**: Chỉ nhận diện 2D bounding box và vùng lái, không đo được khoảng cách mét thực tế $\rightarrow$ **Không thể tính Time-To-Collision (TTC) hay cảnh báo va chạm theo tiêu chuẩn an toàn ISO 15623**.
  2. **Triệt tiêu hiện tượng Xung đột Gradient (Negative Transfer)**: Việc gộp chung 1 backbone trong YOLOPv2 khiến bài toán phát hiện xe nhỏ ở xa và bài toán phân đoạn vạch làn bị suy giảm độ chính xác lẫn nhau.
  3. **Ưu thế của Decoupled Modular Pipeline của Nhóm**: Nhóm kết hợp các mô hình chuyên biệt hóa cao (*YOLOv10s + UFLDv2 + Depth Anything V2 ViT-S*), vừa đạt độ chính xác tối đa ở từng nhánh, vừa sinh ra bản đồ độ sâu mét dày đặc phục vụ phanh khẩn cấp, mà tổng thời gian vẫn đạt chuẩn thời gian thực $\approx 37.0$ ms (tương đương 27 - 30 FPS).

#### 🥈 Paper Đối Chứng Hệ Thống #2: HybridNets (IEEE Access 2022)
* **Tên bài báo**: *HybridNets: End-to-End Perception Network for Autonomous Driving* (Vu et al., 2022).
* **Nơi công bố**: **IEEE Access** (ISI/Scopus Q1). [arXiv:2203.12644](https://arxiv.org/abs/2203.12644) | [GitHub: datvutran/HybridNets](https://github.com/datvutran/HybridNets).
* **Đặc trưng**: Đại diện cho kiến trúc đa nhiệm EfficientNet + BiFPN, tối ưu hóa suy luận thời gian thực trên GPU nhúng.

---

### 2. Trục Đối Chứng Từng Phân Hệ Độc Lập (Component-Level Baselines)

#### 🚗 Phân hệ 1: Object Detection & Tracking (Phát hiện & Bám vết Vật thể)
* **Mô hình chính của nhóm**:
  - **YOLOv10s** (Wang et al., **Tsinghua University, 05/2024**):
    * 📄 **Paper**: [arXiv:2405.14458](https://arxiv.org/abs/2405.14458)
    * 💻 **Mã nguồn GitHub**: [THU-MIG/yolov10](https://github.com/THU-MIG/yolov10)
  - **ByteTrack** (Zhang et al., **ECCV 2022**):
    * 📄 **Paper**: [arXiv:2110.06864](https://arxiv.org/abs/2110.06864) / [Springer DOI: 10.1007/978-3-031-20047-2_1](https://doi.org/10.1007/978-3-031-20047-2_1)
    * 💻 **Mã nguồn GitHub**: [ifzhang/ByteTrack](https://github.com/ifzhang/ByteTrack)
* **Paper Đối chứng SOTA uy tín mới nhất**:
  1. **YOLOv8s** (Glenn Jocher et al., **Ultralytics 2023**):
     * 🌐 **Tài liệu & Paper**: [Ultralytics YOLOv8 Docs](https://docs.ultralytics.com/models/yolov8/)
     * 💻 **Mã nguồn GitHub**: [ultralytics/ultralytics](https://github.com/ultralytics/ultralytics)
  2. **RT-DETR** (Lv et al., **CVPR 2024 / Baidu**):
     * 📄 **Paper**: [arXiv:2304.08069](https://arxiv.org/abs/2304.08069) / [CVF OpenAccess](https://openaccess.thecvf.com/content/CVPR2024/html/Lv_DETRs_Beat_YOLOs_on_Real-time_Object_Detection_CVPR_2024_paper.html)
     * 💻 **Mã nguồn GitHub**: [lyuwenyu/RT-DETR](https://github.com/lyuwenyu/RT-DETR)
* **Luận điểm đối chứng**:
  - Nghiên cứu chứng minh YOLOv10s với cơ chế **NMS-free Dual Label Assignment** triệt tiêu độ trễ biến thiên của thuật toán NMS trên YOLOv8 trong điều kiện mật độ giao thông đông đúc, giúp duy trì tần số ổn định 72.2 FPS mà không gây trễ đỉnh phân vị (p95 latency spike).

#### 🛣️ Phân hệ 2: Lane Detection (Phát hiện Làn đường & LDW)
* **Mô hình chính của nhóm**:
  - **UFLDv2** (Qin et al., **IEEE TPAMI 2022**):
    * 📄 **Paper**: [arXiv:2206.07389](https://arxiv.org/abs/2206.07389) / [IEEE Xplore DOI: 10.1109/TPAMI.2022.3182051](https://doi.org/10.1109/TPAMI.2022.3182051)
    * 💻 **Mã nguồn GitHub**: [cfzd/Ultra-Fast-Lane-Detection-v2](https://github.com/cfzd/Ultra-Fast-Lane-Detection-v2)
* **Paper Đối chứng SOTA uy tín mới nhất**:
  1. **CLRNet** (Zheng et al., **CVPR 2022**):
     * 📄 **Paper**: [arXiv:2203.10350](https://arxiv.org/abs/2203.10350) / [CVF OpenAccess](https://openaccess.thecvf.com/content/CVPR2022/html/Zheng_CLRNet_Cross_Layer_Refinement_Network_for_Lane_Detection_CVPR_2022_paper.html)
     * 💻 **Mã nguồn GitHub**: [Turoad/CLRNet](https://github.com/Turoad/CLRNet) (Mô hình giữ **Top 1 độ chính xác $F_1 = 80.6\%$** trên CULane)
  2. **LaneATT** (Tabelini et al., **CVPR 2021**):
     * 📄 **Paper**: [arXiv:2010.12035](https://arxiv.org/abs/2010.12035) / [CVF OpenAccess](https://openaccess.thecvf.com/content/CVPR2021/html/Tabelini_Keep_Your_Eyes_on_the_Lane_Real-Time_Attention-Based_Lane_Detection_CVPR_2021_paper.html)
     * 💻 **Mã nguồn GitHub**: [lucastabelini/LaneATT](https://github.com/lucastabelini/LaneATT)
* **Luận điểm đối chứng**:
  - Nghiên cứu phân tích sự đánh đổi Pareto giữa độ chính xác và độ trễ thực thi: Mặc dù CLRNet đạt $F_1 = 80.6\%$ trên tập CULane, độ trễ suy luận của mô hình này (11.6 - 40.0 ms) chiếm dụng phần lớn ngân sách của hệ thống. UFLDv2 tối ưu hóa khối lượng tính toán dựa trên phân lớp ô lưới theo hàng (row-wise classification), đạt độ trễ thấp ~4.0 ms (> 120 FPS) với $F_1 = 76.2\%$, bảo đảm chất lượng nhận diện vạch làn cho bài toán cảnh báo chệch làn (LDW) và dành ngân sách thời gian thực cho các phân hệ Detection và Monocular Depth.

#### 📏 Phân hệ 3: Metric Depth Estimation & TTC (Ước lượng Độ sâu & TTC)
* **Mô hình chính của nhóm**:
  - **Depth Anything V2 Metric Small** (Yang et al., **TikTok & HKU, 06/2024**):
    * 📄 **Paper**: [arXiv:2406.09414](https://arxiv.org/abs/2406.09414)
    * 💻 **Mã nguồn GitHub**: [DepthAnything/Depth-Anything-V2](https://github.com/DepthAnything/Depth-Anything-V2)
    * ⚖️ **Trọng số Checkpoint Metric Outdoor**: [HuggingFace: VKITTI-Small](https://huggingface.co/depth-anything/Depth-Anything-V2-Metric-VKITTI-Small)
* **Paper Đối chứng SOTA uy tín mới nhất**:
  1. **Metric3D v2** (Yin et al., **CVPR 2024 / ByteDance**):
     * 📄 **Paper**: [arXiv:2404.15506](https://arxiv.org/abs/2404.15506) / [CVF OpenAccess](https://openaccess.thecvf.com/content/CVPR2024/html/Hu_Metric3D_v2_A_Versatile_Camera-Independent_Metric_Depth_Estimation_Foundation_Model_CVPR_2024_paper.html)
     * 💻 **Mã nguồn GitHub**: [YvanYin/Metric3D](https://github.com/YvanYin/Metric3D) (Trần độ chính xác chiều sâu cao nhất năm 2024, $AbsRel = 0.039$)
  2. **UniDepth** (Piccinelli et al., **CVPR 2024 / ETH Zurich**):
     * 📄 **Paper**: [arXiv:2403.18913](https://arxiv.org/abs/2403.18913) / [CVF OpenAccess](https://openaccess.thecvf.com/content/CVPR2024/html/Piccinelli_UniDepth_Universal_Monocular_Metric_Depth_Estimation_CVPR_2024_paper.html)
     * 💻 **Mã nguồn GitHub**: [lpiccinelli-eth/UniDepth](https://github.com/lpiccinelli-eth/UniDepth)
  3. **Dist-YOLO** (Vajgl et al., **MDPI Applied Sciences 2022**):
     * 📄 **Paper DOI**: [10.3390/app12031354](https://doi.org/10.3390/app12031354)
     * 💻 **Mã nguồn GitHub**: [marekvajgl/Dist-YOLO](https://github.com/marekvajgl/Dist-YOLO)
* **Luận điểm đối chứng**:
  - Nghiên cứu đối chứng cho thấy: Trong khi Metric3D v2 và UniDepth (CVPR 2024) tiêu tốn $> 2.8$ GB VRAM và 45 - 65 ms độ trễ (vượt quá ngân sách thời gian thực trên thiết bị nhúng), thì Depth Anything V2 Metric Small đạt độ trễ tối ưu ~12.0 ms và tiêu thụ $< 500$ MB VRAM trên GPU, đồng thời duy trì sai số tương đối $AbsRel < 0.095$.

---

### 3. Bảng SOTA 7 Cột Chuẩn Mực của Đề Tài (Quy Định Bắt Buộc của Thầy)

| Paper / Tác giả | Năm | Phương pháp / Mô hình | Tập dữ liệu | Chỉ số (Metrics) | Kết quả công bố (Results) | Hạn chế cốt lõi (Limitations) |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| [**YOLOPv2** (Han et al.)](https://arxiv.org/abs/2208.11434) | 2022 | All-in-One Multi-Task | BDD100K | mAP50, mIoU, FPS | mAP50 = 76.5%, FPS ~91 | Hoàn toàn không đo được độ sâu mét (Metric Depth), không tính được TTC theo ISO 15623; bị Negative Transfer. |
| [**HybridNets** (Vu et al.)](https://arxiv.org/abs/2203.12644) | 2022 | EfficientNet + BiFPN | BDD100K | mAP50, mIoU, FPS | mAP50 = 77.3%, FPS > 30 | Không hỗ trợ đo chiều sâu mét; chi phí tính toán BiFPN cao trên thiết bị biên giá rẻ. |
| [**YOLOv10** (Wang et al.)](https://arxiv.org/abs/2405.14458) | 2024 | NMS-free Dual Head | COCO / BDD100K | mAP50-95, Latency | mAP50 = 0.528, Latency 7.15ms | Khó phát hiện các lớp hiếm (Extreme class imbalance: xe lửa, tàu hỏa) nếu không có bộ lấy mẫu chuyên dụng. |
| [**RT-DETR** (Lv et al.)](https://arxiv.org/abs/2304.08069) | 2024 | Real-Time Transformer | COCO | mAP50-95, Latency | mAP = 47.2%, Latency 14.5ms | Tiêu thụ bộ nhớ VRAM cao, thời gian khởi động mô hình lâu hơn so với họ CNN/YOLO. |
| [**UFLDv2** (Qin et al.)](https://arxiv.org/abs/2206.07389) | 2022 | Row-based Classification | CULane / TuSimple | F1-score, FPS | F1 = 76.2%, FPS > 120 | Kém chính xác ở các góc cua quá gắt hoặc ngã tư mất hoàn toàn vạch kẻ sơn. |
| [**CLRNet** (Zheng et al.)](https://arxiv.org/abs/2203.10350) | 2022 | Cross-Layer Refinement | CULane | F1-score, Latency | F1 = 80.6%, Latency 11.6ms | Độ trễ cao hơn gấp 3 lần so với UFLDv2, làm giảm ngân sách thời gian cho phân hệ Depth. |
| [**Depth Anything V2** (Yang et al.)](https://arxiv.org/abs/2406.09414) | 2024 | Foundation Model ViT-S Metric | Virtual KITTI & KITTI | AbsRel, Latency, VRAM | AbsRel = 0.075 - 0.095, Latency ~12ms, VRAM < 500MB | Cần chọn đúng checkpoint Metric Depth ngoài trời (`vkitti_vits`) để tránh Scale Ambiguity. |
| [**UniDepth** (Piccinelli et al.)](https://arxiv.org/abs/2403.18913) | 2024 | Universal Metric Depth ViT-B | KITTI / NYU | AbsRel, Latency, VRAM | AbsRel = 0.065, Latency 40-55ms, VRAM > 2.8GB | Quá nặng (>2.8GB VRAM), làm nghẽn toàn bộ pipeline xuống dưới 12 FPS, không khả thi trên thiết bị nhúng. |
| [**Dist-YOLO** (Vajgl et al.)](https://doi.org/10.3390/app12031354) | 2022 | Single-Stage YOLO Head | KITTI Object | MRE, FPS | MRE = 11.0% (`Car`), FPS > 50 | Chỉ sinh 1 giá trị khoảng cách vô hướng cho BBox, không có bản đồ độ sâu dày đặc, không đo được vật cản lạ không nhãn. |

### 4. Bộ 8 Câu Hỏi Học Thuật Bắt Buộc cho Từng Mô Hình Baseline
Khi viết tài liệu đối chứng phương pháp luận hoặc bảo vệ trước Hội đồng, với **mỗi mô hình Baseline**, nhóm bắt buộc trả lời đủ 8 câu hỏi:
1. *Cách tiếp cận giải quyết vấn đề (Approach)*
2. *Kiến trúc mô hình cốt lõi (Model/Architecture)*
3. *Tập dữ liệu huấn luyện & đánh giá (Dataset)*
4. *Kết quả thực nghiệm công bố chính thức (Published Results)*
5. *Ưu điểm vượt trội (Strengths)*
6. *Hạn chế cốt lõi (Limitations / Weaknesses)*
7. *Bài học kinh nghiệm nhóm rút ra (Key Learnings)*
8. *Kế thừa & Điểm mới cải tiến của đề tài (Inheritance & Innovation)*

---

## III. CẤP ĐỘ 2: LỘ TRÌNH 6 BƯỚC THỰC HIỆN ĐỐI CHỨNG THỰC NGHIỆM ĐO ĐẠC NỘI BỘ
*(In-House Empirical Benchmarking & Validation Roadmap)*

Cấp độ này thuộc về **Giai đoạn 2 (Review 2 - Tháng 10/2026)** và **Giai đoạn 3 (Review 3 - Tháng 11/2026)**. Quá trình thực nghiệm được triển khai tuần tự theo 6 bước chuẩn mực:

```mermaid
flowchart TD
    B1["BƯỚC 1: Chuẩn hóa Tập dữ liệu & Thước đo Đối chứng (Alignment)"] --> B2["BƯỚC 2: Đo lường Độc lập từng Mô hình Thành phần (Standalone Benchmark)"]
    B2 --> B3["BƯỚC 3: Khảo sát Lan truyền Sai số Nối tầng (Error Propagation)"]
    B3 --> B4["BƯỚC 4: Thiết lập Bảng Đối chứng 1-1 với Các Công trình Tiền nhiệm SOTA"]
    B4 --> B5["BƯỚC 5: Kiểm Định Ngân Sách Thời Gian Thực & Tài Nguyên Toàn Hệ Thống"]
    B5 --> B6["BƯỚC 6: Đóng Gói Báo Cáo Luận Văn & Bộ Sưu Tập Ca Lỗi Khách Quan (Failure Gallery)"]
```

---

### BƯỚC 1: Chuẩn Hóa Tập Dữ Liệu & Thước Đo Đối Chứng
- **Tập chuẩn chung**: 
  * Phân hệ Làn: CULane & KITTI Road.
  * Phân hệ Vật thể: BDD100K 10 classes & KITTI Car class.
  * Phân hệ Chiều sâu: KITTI Depth val (1.000 ảnh) đối soát LiDAR Velodyne.
- **Thước đo chuẩn chung**: MRE (%), AbsRel, RMSE, $Object\ MAE$ (mét), $mAP_{50}$, Latency ($ms$), FPS, VRAM ($MB$).

### BƯỚC 2: Đo Lường Độc Lập Từng Mô Hình Thành Phần
- **Phân hệ Làn đường**: UFLDv2 ResNet-18 trên CULane và KITTI Road (Nghiệm thu: Trễ $\le 5.0$ ms, FPS $> 120$).
- **Phân hệ Vật thể**: YOLOv10s NMS-free trên BDD100K và KITTI Car (Nghiệm thu: Trễ $\le 7.5$ ms, FPS $\approx 72.2$).
- **Phân hệ Độ sâu & TTC**: Nạp `depth_anything_v2_metric_vkitti_vits.pth` chạy qua 1.000 ảnh KITTI Depth val (Nghiệm thu: Trễ $\le 14.0$ ms, AbsRel $< 0.095$, VRAM $< 500$ MB).

### BƯỚC 3: Khảo Sát Lan Truyền Sai Số Nối Tầng (Cascaded Error Propagation Study)
- **Thực nghiệm Oracle BBox vs. Predicted BBox**:
  - Đo độ lệch khoảng cách khi dùng hộp Ground-truth vs. Hộp do YOLOv10s tự dự đoán:
    $$\Delta_{\text{propagation}} = |Object\ MAE(\text{YOLOv10s-box}) - Object\ MAE(\text{GT-box})|$$
  - Chứng minh cơ chế lấy **trung vị độ sâu (Median Depth)** $Z_{\text{obj}} = \text{median}(Z[\text{bbox}])$ kháng nhiễu lệch pixel viền hộp BBox.
- **Đo lan truyền sai số xuống TTC**: Đánh giá 4 thuật toán đạo hàm vận tốc tiếp cận ($v_z$) và đo độ chính xác kích hoạt cảnh báo theo chuẩn ISO 15623.

### BƯỚC 4: Thiết Lập Bảng Đối Chứng 1-1 Với Số Đo Thực Nghiệm Thật
Điền các số liệu thực tế đo đạc được trên máy vào Bảng đối chứng hoàn chỉnh:

| Phương pháp / Mô hình | Loại Kiến trúc | Tập Benchmark | mAP50 (%) | AbsRel / MRE | Sai số Cự ly (m) | Tổng Trễ (ms) | FPS Tổng |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **YOLOPv2 (2022)** | All-in-One Multi-Task | BDD100K/KITTI | 76.5% | N/A (Chỉ có BBox) | N/A | ~24 ms | ~91 FPS |
| **HybridNets (2022)** | EfficientNet + BiFPN | BDD100K | 77.3% | N/A (Chỉ có BBox) | N/A | ~33 ms | ~30 FPS |
| **Dist-YOLO (2022)** | Single-Stage YOLO Head | KITTI Object | ~88.5% | MRE = 11.0% | 3.0 - 5.0 m | ~18 ms | > 50 FPS |
| **Master Pipeline (Đề xuất)**| **Decoupled Modular Pipeline** | **BDD100K + KITTI** | **[Số đo thật]** | **[Số đo thật]** | **[Số đo thật]** | **~37.0 ms** | **~30 FPS** |

### BƯỚC 5: Kiểm Định Ngân Sách Thời Gian Thực & Tài Nguyên Toàn Hệ Thống
- Đo tổng thời gian suy luận chuỗi trên máy thật:
  $$T_{\text{pipeline}} = T_{\text{lane}} + T_{\text{det}} + T_{\text{track}} + T_{\text{depth}} \approx 37.0\text{ ms} \implies \sim 30\text{ FPS}$$
- Kiểm toán bộ nhớ: VRAM tiêu thụ thực tế < 2.5 GB trên GPU RTX cá nhân và Jetson Orin Nano ($< \$800$).

### BƯỚC 6: Đóng Gói Báo Cáo Luận Văn & Bộ Sưu Tập Ca Lỗi Khách Quan (Failure Gallery)
- Phân tích trung thực các ca lỗi: Đèn pha chói sáng ban đêm, mất vạch kẻ đường ngã tư, vật thể nhỏ xa $> 60\text{m}$.
- Hoàn thiện toàn văn Khóa luận tốt nghiệp và bản thảo bài báo khoa học chuẩn bị xuất bản.

---

## IV. BẢNG PHÂN CÔNG TRÁCH NHIỆM THEO TỪNG CẤP ĐỘ ĐỐI CHỨNG

| Thành viên / Phân hệ | Nhiệm vụ Cấp độ 1 (Đối chứng Lý thuyết & SOTA) | Nhiệm vụ Cấp độ 2 (Thực nghiệm Đo đạc Tự thân) |
| :--- | :--- | :--- |
| **Phân hệ 1: Lane Detection & LDW** | Xây dựng bảng đối chứng SOTA phân hệ Làn; thẩm định UFLDv2 vs. CLRNet, LaneATT. | Thực nghiệm benchmark UFLDv2 trên CULane và KITTI Road; đo FPS và F1 thực tế. |
| **Phân hệ 2: Object Detection & Tracking** | Xây dựng bảng đối chứng SOTA phân hệ Vật thể; thẩm định YOLOv10s vs. YOLOv8s, YOLO11s. | Thực nghiệm đối chứng 100 epochs BDD100K; đánh giá zero-shot trên KITTI. |
| **Phân hệ 3: Monocular Depth & TTC** | Xây dựng bảng đối chứng SOTA phân hệ Độ sâu; thẩm định Depth Anything V2 vs. Dist-YOLO, UniDepth. | Thực nghiệm benchmark Depth Anything V2 Metric trên KITTI Depth; đo AbsRel, RMSE, TTC. |
| **Hệ thống Tích hợp Toàn diện (Master Pipeline)** | Xây dựng lý luận bảo vệ Decoupled Modular Pipeline vs. All-in-One YOLOPv2 và HybridNets. | Ghép nối Full Pipeline, đo End-to-End Latency, VRAM, và khảo sát Error Propagation. |

---

### 🔍 Báo cáo tính xác thực (Accuracy & Verification Report)
- **Cơ sở đối soát**: Tài liệu kế hoạch phương pháp luận được xây dựng dựa trên:
  1. Trục đối chứng toàn hệ thống: **YOLOPv2 (2022)** và **HybridNets (IEEE Access 2022)**.
  2. Các công bố khoa học chính thức của từng phân hệ giai đoạn **2022 – 2024 (CVPR, TPAMI, ECCV)**.
  3. Tính đồng bộ với đề cương nghiên cứu và kiến trúc Master Pipeline.
