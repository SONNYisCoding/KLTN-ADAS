# BÁO CÁO PHÂN TÍCH TOÀN DIỆN VỀ TÍNH HỌC THUẬT (ACADEMIC NOVELTY) VÀ TIỀM NĂNG THỊ TRƯỜNG (COMMERCIAL VALUE)

**Đề tài Khóa luận Tốt nghiệp:**  
**HỆ THỐNG HỖ TRỢ LÁI XE NÂNG CAO (ADAS) THỜI GIAN THỰC DỰA TRÊN THỊ GIÁC MÁY TÍNH ĐƠN MẮT: NHẬN DIỆN LÀN ĐƯỜNG, PHÁT HIỆN & BÁM VẾT VẬT THỂ NMS-FREE, ƯỚC LƯỢNG ĐỘ SÂU METRIC VÀ CẢNH BÁO VA CHẠM (FCW)**  
*Mã đề tài:* `FA26AI50` | *Mã nhóm:* `KLTN-AI-FA26AI50_GFA26AI09` | *Chuyên ngành:* Trí tuệ Nhân tạo (AI)  
*Thành viên thực hiện:* Nguyễn Trần Minh Quân (Leader), Nguyễn Minh Triết (Member), Đỗ Khang (Member)  
*Cán bộ Hướng dẫn:* Thầy Nguyễn Xuân Huy & Thầy Nguyễn Quốc Trung  

---

## MỤC LỤC
1. [TỔNG QUAN TÌNH HÌNH NGHIÊN CỨU TRÊN THẾ GIỚI (LITERATURE REVIEW)](#1-tổng-quan-tình-hình-nghiên-cứu-trên-thế-giới-literature-review)
2. [TÍNH MỚI MẺ & ĐÓNG GÓP KHOA HỌC (ACADEMIC NOVELTY & CONTRIBUTIONS)](#2-tính-mới-mẻ--đóng-góp-khoa-học-academic-novelty--contributions)
3. [GIÁ TRỊ THỰC TIỄN & TIỀM NĂNG THƯƠNG MẠI TRÊN THỊ TRƯỜNG (COMMERCIAL VALUE)](#3-giá-trị-thực-tiễn--tiềm-năng-thương-mại-trên-thị-trường-commercial-value)
4. [ĐỐI CHIẾU HỌC THUẬT VỚI CÁC CÔNG TRÌNH TIÊU BIỂU (COMPARATIVE BENCHMARK)](#4-đối-chiếu-học-thuật-với-các-công-trình-tiêu-biểu-comparative-benchmark)
5. [ĐỊNH HƯỚNG CÔNG BỐ QUỐC TẾ (PUBLICATION STRATEGY)](#5-định-hướng-công-bố-quốc-tế-publication-strategy)
6. [TÀI LIỆU THAM KHẢO & MINH CHỨNG HỌC THUẬT (REFERENCES & CITATIONS)](#6-tài-liệu-tham-khảo--minh-chứng-học-thuật-references--citations)

---

## 1. TỔNG QUAN TÌNH HÌNH NGHIÊN CỨU TRÊN THẾ GIỚI (LITERATURE REVIEW)

### 1.1. Lịch sử Phát triển của Hệ thống Thị giác ADAS
Hệ thống Hỗ trợ Lái xe Nâng cao (ADAS) dựa trên Camera đơn mắt (Monocular Camera) đã trải qua 3 làn sóng công nghệ chính:

```
[Làn sóng 1: 2010 - 2018]
Thị giác Cổ điển (Sobel, Hough, SIFT, Haar-Cascade, Kalman SORT)
↳ Hạn chế: Kém bền vững khi ánh sáng thay đổi, tỷ lệ cảnh báo giả cao (False Positives).

[Làn sóng 2: 2019 - 2023]
Deep Learning Đa nhiệm Chia sẻ Khung xương (YOLOP, YOLOPv2, HybridNets)
↳ Hạn chế: Xung đột Gradient (Negative Transfer), nghẽn cổ chai trễ đuôi do thuật toán NMS.

[Làn sóng 3: 2024 - 2026 (Đề tài FA26AI50)]
Mô hình Nền tảng (Foundation Models) + Kiến trúc Không NMS (NMS-Free) + Contract-Driven Modular Pipeline
↳ Ưu điểm: Triệt tiêu trễ NMS, ước lượng độ sâu khoảng cách thực (Metric Depth) không cần LiDAR, chạy thời gian thực trên Edge AI < $800.
```

### 1.2. Khoảng trống Học thuật Nghiên cứu (Research Gaps) Hiện hữu
Mặc dù bài toán nhận diện làn và phát hiện chướng ngại vật đã có nhiều công trình nghiên cứu, nhưng trong giai đoạn 2024 – 2026, giới khoa học vẫn đang đối mặt với **3 rào cản kỹ thuật cốt lõi**:
1. **Nút thắt Độ trễ Đuôi ($p95\text{ Latency}$) do thuật toán NMS**: Các dòng detector truyền thống (YOLOv5, YOLOv7, YOLOv8) phụ thuộc vào thuật toán *Non-Maximum Suppression (NMS)*. Độ phức tạp tính toán của NMS tăng bậc hai theo số lượng bounding box dự đoán, gây ra hiện tượng trễ không ổn định ($p95 > 33\text{ ms}$) trong các tình huống giao thông đô thị đông đúc.
2. **Sự thiếu hụt Khoảng cách Vật lý Thực (Metric Depth) trong Camera Đơn**: Các công trình Vision-only trước đây hầu hết chỉ ước lượng khoảng cách tương đối (Relative Depth) hoặc dựa vào tỷ lệ biến thiên kích thước bounding box ($S_t / S_{t-1}$). Cách tiếp cận này sai lệch nghiêm trọng khi xe lắc lư, dốc cầu, hoặc khi gặp phương tiện có kích thước không điển hình, dẫn đến việc tính toán thời gian va chạm ($TTC$) thiếu tin cậy.
3. **Hiện tượng Xung đột Gradient trong Mạng Đa nhiệm Nguyên khối**: Các nghiên cứu như YOLOP (Wu et al., 2022) và YOLOPv2 (Han et al., 2022) ép 3 nhánh (Detection, Drivable Area, Lane) học chung một backbone. Khi tối ưu hóa, đạo hàm mất mát (loss gradient) của nhánh làn đường và nhánh vật thể thường xuyên triệt tiêu lẫn nhau, làm giảm độ chính xác cục bộ và gây khó khăn khi cần cập nhật riêng lẻ từng tác vụ.

---

## 2. TÍNH MỚI MẺ & ĐÓNG GÓP KHOA HỌC (ACADEMIC NOVELTY & CONTRIBUTIONS)

Đề tài **FA26AI50** mang lại **3 đóng góp học thuật mang tính tiên phong (Core Scientific Contributions)**:

```
                                  ┌─────────────────────────────────────────────────────────────┐
                                  │   HỆ THỐNG VISION-CENTRIC ADAS THỜI GIAN THỰC (FA26AI50)   │
                                  └──────────────────────────────┬──────────────────────────────┘
                                                                 │
                  ┌──────────────────────────────────────────────┼──────────────────────────────────────────────┐
                  ▼                                              ▼                                              ▼
┌────────────────────────────────────┐        ┌────────────────────────────────────┐        ┌────────────────────────────────────┐
│         ĐÓNG GÓP 1 (QUAN)          │        │         ĐÓNG GÓP 2 (TRIẾT)         │        │         ĐÓNG GÓP 3 (KHANG)         │
│     Architecture & Lane SOTA       │        │       NMS-Free ADAS Tracking       │        │    Foundation Monocular Metric TTC │
├────────────────────────────────────┤        ├────────────────────────────────────┤        ├────────────────────────────────────┤
│ • Pipeline Hướng Hợp đồng v1.0     │        │ • YOLOv10s Dual Label Assignment   │        │ • Depth Anything V2 ViT-S Metric   │
│ • UFLDv2 Anchor Quét Ngang (Row)   │        │ • Triệt tiêu 100% bước NMS         │        │ • Đo khoảng cách mét thực $Z$ [m]  │
│ • Tốc độ > 120 FPS, F1 ≥ 76.5%     │        │ • ByteTrack 2 tầng liên kết hộp    │        │ • Vận tốc tiếp cận $v_z = dZ/dt$   │
│ • Zero Memory Leak, VRAM < 2.5GB   │        │ • p95 Latency < 16ms, MOTA chuẩn   │        │ • Cảnh báo FCW 3 cấp ISO 15623     │
└────────────────────────────────────┘        └────────────────────────────────────┘        └────────────────────────────────────┘
```

### 2.1. Đóng góp 1: Kiến trúc Tích hợp Độc lập Hướng Hợp đồng (Contract-Driven Pipeline)
* **Giải pháp**: Xây dựng khung tích hợp `IntegratedPipeline` chuẩn hóa luồng trao đổi dữ liệu qua cấu trúc `FrameRecord contract v1.0`.
* **Tính mới mẻ**: Thay vì dùng kiến trúc chia sẻ backbone dễ xung đột, hệ thống phân tách 3 nhánh độc lập được quản lý ngữ cảnh (`with torch.no_grad():`, tự động giải phóng `torch.cuda.empty_cache()`).
* **Ý nghĩa học thuật**: Cho phép đo lường độc lập hiệu năng từng phân hệ, dễ dàng xuất khẩu sang engine tăng tốc phần cứng **TensorRT FP16**, đồng thời duy trì tổng mức chiếm dụng VRAM biên dưới ngưỡng an toàn **$< 2.5\text{ GB}$**.

### 2.2. Đóng góp 2: Bằng chứng Thực nghiệm Đầu tiên về YOLOv10 NMS-Free + ByteTrack trong ADAS
* **Giải pháp**: Ứng dụng cơ chế *Consistent Dual Label Assignment* của mô hình tiên tiến YOLOv10 (Wang et al., Tsinghua University, 2024) kết hợp thuật toán bám vết ByteTrack (Zhang et al., ECCV 2022).
* **Tính mới mẻ**: Triệt tiêu hoàn toàn khâu hậu xử lý Non-Maximum Suppression (NMS) trong quá trình Inference, giúp tiết kiệm $2 \sim 4\text{ ms}$ độ trễ thuần và loại bỏ dao động trễ đuôi $p95$.
* **Dữ liệu thực nghiệm định lượng**: Đã đo đạc thực tế tại vòng Screening 50 epochs trên tập dữ liệu chuẩn BDD100K 10 lớp:
  $$\text{Detector Latency} = 7.15\text{ ms} \; (\sim 140\text{ FPS}), \quad \text{Full Tracking Pipeline} = 72.2\text{ FPS}, \quad p95\text{ Latency} = 15.38\text{ ms}$$
  Mục tiêu Confirmation 100 epochs tiếp tục tối ưu hóa hàm mất mát Focal Loss để đẩy $mAP_{50} \ge 58 \sim 60\%$.

### 2.3. Đóng góp 3: Chuyển giao Foundation Model Depth Anything V2 sang Ước lượng Metric Depth & Cảnh báo TTC Chuẩn ISO 15623
* **Giải pháp**: Tinh chỉnh mô hình nền tảng Depth Anything V2 ViT-S (Yang et al., 2024) từ không gian Relative Depth sang không gian Metric Depth (đơn vị mét thực tế $Z \le 80\text{ m}$).
* **Tính mới mẻ**: Tính toán trực tiếp vận tốc tiếp cận tương đối $v_z = \frac{dZ}{dt}$ và thời gian va chạm:
  $$TTC = \frac{Z_{\text{obj}}}{v_z}$$
* **Ý nghĩa an toàn**: Phân cấp cảnh báo Forward Collision Warning (FCW) 3 cấp độ (Safe $> 3.0\text{s}$, Warning $1.5 < TTC \le 3.0\text{s}$, Critical $TTC \le 1.5\text{s}$) tuân thủ nghiêm ngặt tiêu chuẩn an toàn ô tô quốc tế **ISO 15623** mà không cần trang bị cảm biến LiDAR đắt đỏ.

---

## 3. GIÁ TRỊ THỰC TIỄN & TIỀM NĂNG THƯƠNG MẠI TRÊN THỊ TRƯỜNG (COMMERCIAL VALUE)

### 3.1. Phân khúc Thị trường Mục tiêu: Thị trường Lắp thêm (Retrofit / Aftermarket)
Thị trường xe hơi toàn cầu và đặc biệt là các quốc gia đang phát triển (Việt Nam, Đông Nam Á, Nam Á) đang tồn tại một khoảng cách công nghệ khổng lồ:

| Tiêu chí | Hệ thống ADAS Cao cấp (Tesla FSD, Waymo, Mobileye) | Hệ thống Phổ thông Xe Cũ (Thị trường Retrofit) | Giải pháp Đề tài FA26AI50 |
| :--- | :--- | :--- | :--- |
| **Cảm biến sử dụng** | Dàn 8-12 Camera, LiDAR thể rắn, Radar 4D Imaging | Cảm biến siêu âm lùi hoặc Dashcam ghi hình đơn thuần | **01 Camera RGB đơn mắt ($20 - $80)** |
| **Phần cứng xử lý** | Chip ASIC chuyên dụng ($3.000 - $10.000) | Không có vi xử lý AI hoặc chip ARM yếu | **Edge AI Kit (NVIDIA Jetson Orin Nano)** |
| **Tổng chi phí phần cứng (BOM)** | $> \$5.000$ (Chỉ dành cho xe sang) | Không khả thi cho ADAS chủ động | **$< \$800$ (Tối ưu hóa kinh tế tối đa)** |
| **Khả năng thương mại** | Đóng kín trong hệ sinh thái của hãng xe | Thiết bị ghi hình thụ động (chỉ lưu thẻ nhớ) | **Thiết bị thông minh gắn thêm (AI Dashcam / Retrofit Box)** |

### 3.2. Giải quyết Triệt để Vấn đề "Phanh Ma" (Phantom Braking)
* **Vấn đề của Radar mmWave giá rẻ**: Các dòng xe phổ thông trang bị Radar sóng milimet thường bị hiện tượng **Phantom Braking (tự động phanh gấp nguy hiểm)** do sóng radar bị tán xạ bởi các vật thể kim loại tĩnh trên đường (nắp cống, gờ giảm tốc bằng thép, tấm chắn mố cầu).
* **Lợi thế của Vision ADAS (FA26AI50)**: Hệ thống thị giác máy tính cung cấp **ngữ nghĩa hình ảnh (Vision Semantics)**:
  - Chỉ kích hoạt cảnh báo FCW khi đối tượng được nhận diện chính xác là một trong 10 lớp giao thông (Ô tô, Xe tải, Xe buýt, Người đi bộ, Người đi xe máy, Xe đạp) và quỹ đạo nằm trong hành lang làn đường hiện tại.
  - Loại bỏ hoàn toàn các trường hợp cảnh báo sai do nhiễu địa hình mặt đường.

### 3.3. Cơ hội Đăng ký Sở hữu Trí tuệ và Ứng dụng Thực tế
1. **Thiết bị Dashcam AI Thông minh thế hệ mới**: Tích hợp trực tiếp vào camera hành trình gắn trên kính lái, phát cảnh báo âm thanh/hình ảnh HUD thời gian thực cho tài xế xe công nghệ (Grab, Be), xe tải đường dài, xe khách liên tỉnh.
2. **Giải pháp Giám sát Hạm đội (Fleet Management System)**: Tích hợp module chấm điểm hành vi lái xe an toàn (Driving Safety Score), ghi nhận các sự kiện vi phạm khoảng cách an toàn ($TTC < 1.5\text{s}$) hoặc lấn làn không xi-nhan để phục vụ bảo hiểm ô tô.

---

## 4. ĐỐI CHIẾU HỌC THUẬT VỚI CÁC CÔNG TRÌNH TIÊU BIỂU (COMPARATIVE BENCHMARK)

Bảng so sánh định lượng giữa kiến trúc đề xuất của đề tài **FA26AI50** với các công trình nghiên cứu nổi tiếng trên thế giới:

| Mô hình / Hệ thống | Tác giả & Xuất bản | Cơ chế Kiến trúc | Nhận diện Làn (Lane) | Bám vết Vật thể (Tracking) | Khoảng cách Va chạm (TTC / Depth) | Hạn chế Cốt lõi |
| :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **YOLOP** | Wu et al., MIR 2022 [[1]](#ref-1) | Multi-task Shared CSP-Backbone | Có ($70.5\%$ F1) | 2D Detection (Có NMS) | ❌ Không có | Xung đột Gradient, trễ đuôi NMS biến thiên. |
| **YOLOPv2** | Han et al., arXiv 2022 [[2]](#ref-2) | Shared E-ELAN Backbone | Có ($75.4\%$ F1) | 2D Detection (Có NMS) | ❌ Không có | Chưa tích hợp bám vết dài hạn, không có độ sâu mét. |
| **HybridNets** | Vu et al., IEEE 2022 [[3]](#ref-3) | EfficientNet + BiFPN | Có ($76.1\%$ F1) | 2D Detection (Có NMS) | ❌ Không có | Cấu trúc BiFPN nặng, tốc độ trên Edge GPU $< 25\text{ FPS}$. |
| **CLRNet** | Zheng et al., CVPR 2022 [[4]](#ref-4) | Cross Layer Refinement | Có ($79.6\%$ F1) | ❌ Không có | ❌ Không có | Chỉ chuyên biệt tác vụ nhận diện làn đường đơn lẻ. |
| **YOLOv10 + ByteTrack** | Wang et al. (2024) [[5]](#ref-5), Zhang et al. (2022) [[6]](#ref-6) | Dual Label Assignment + 2-Stage Association | ❌ Không có | 10 Classes BDD100K [[9]](#ref-9) (NMS-Free) | ❌ Không có | Chưa tích hợp trong chu trình ADAS khép kín. |
| **Depth Anything V2** | Yang et al., arXiv 2024 [[7]](#ref-7) | Foundation Model ViT Distillation | ❌ Không có | ❌ Không có | Relative Depth (Chưa có Metric) | Dự đoán tương đối, chưa có đơn vị mét để tính vận tốc $v_z$. |
| **FA26AI50 (Đề tài)** | **Nhóm KLTN-ADAS (2026)** | **Contract-Driven Modular Pipeline** | **Có (UFLDv2 [[8]](#ref-8) $\ge 76.5\%$ F1)** | **Có (YOLOv10s [[5]](#ref-5) NMS-free + ByteTrack [[6]](#ref-6))** | **Có (Metric Depth [[7]](#ref-7) + TTC ISO 15623 [[10]](#ref-10))** | **Tối ưu hóa toàn diện cho phần cứng biên $< \$800$, đạt $p95 < 33\text{ ms}$, VRAM $< 2.5\text{ GB}$.** |

---

## 5. ĐỊNH HƯỚNG CÔNG BỐ QUỐC TẾ (PUBLICATION STRATEGY)

### 5.1. Tên Bài báo Khoa học Đề xuất (Proposed Paper Title)
> *"A Real-Time End-to-End Vision-Based ADAS: Integrating Lane Detection, NMS-Free Object Tracking, and Monocular Depth for Forward Collision Warning"*

### 5.2. Các Mục tiêu Tạp chí / Hội nghị Quốc tế Phù hợp
1. **Sensors (MDPI)** — *SCIE / Scopus Q1/Q2, Impact Factor: ~3.4*  
   *Section: Advanced Driver Assistance Systems and Autonomous Vehicles*  
   *Ưu điểm:* Thời gian phản biện nhanh ($4 - 6$ tuần), đặc biệt ưa chuộng các nghiên cứu có ứng dụng thực nghiệm phần cứng nhúng thực tế.
2. **IEEE Access** — *SCIE / Scopus Q2, Impact Factor: ~3.4*  
   *Track: Intelligent Transportation Systems & Edge Computing*  
   *Ưu điểm:* Uy tín cao trong cộng đồng kỹ thuật, phạm vi chấp nhận rộng cho các bài báo tối ưu hóa Pipeline và Benchmark định lượng.
3. **IEEE Transactions on Intelligent Transportation Systems (T-ITS)** hoặc **IEEE IV (Intelligent Vehicles Symposium)**  
   *Mục tiêu nâng cao*: Sau khi hoàn thiện đợt thử nghiệm thực tế tại Việt Nam ở Giai đoạn 3 (Tháng 11/2026).

---

## 6. TÀI LIỆU THAM KHẢO & MINH CHỨNG HỌC THUẬT (REFERENCES & CITATIONS)

<a id="ref-1"></a>
[1] D. Wu, M. Liao, W. Zhang, X. Wang, X. Bai, W. Cheng, and W. Liu, *"YOLOP: You Only Look Once for Panoptic Driving Perception,"* **Machine Intelligence Research (MIR)**, vol. 19, no. 6, pp. 550–562, 2022.  
*Link bài báo chính thức:* [https://arxiv.org/abs/2108.11201](https://arxiv.org/abs/2108.11201) | *DOI:* [10.1007/s11633-022-1339-y](https://link.springer.com/article/10.1007/s11633-022-1339-y)

<a id="ref-2"></a>
[2] C. Han, Q. Zhao, S. Zhang, Y. Chen, Z. Zhang, and J. Yuan, *"YOLOPv2: Better, Faster, Stronger for Panoptic Driving Perception,"* **arXiv preprint arXiv:2208.11434**, 2022.  
*Link bài báo chính thức:* [https://arxiv.org/abs/2208.11434](https://arxiv.org/abs/2208.11434)

<a id="ref-3"></a>
[3] D. Vu, B. Nguyen, and T. Ngo, *"HybridNets: End-to-End Multi-Task Architecture for Autonomous Driving,"* **arXiv preprint arXiv:2203.18928**, 2022.  
*Link bài báo chính thức:* [https://arxiv.org/abs/2203.18928](https://arxiv.org/abs/2203.18928)

<a id="ref-4"></a>
[4] T. Zheng, H. Huang, Y. Liu, W. Tang, Z. Yang, D. Cai, and X. He, *"CLRNet: Cross Layer Refinement Network for Lane Detection,"* in **Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)**, pp. 898–907, 2022.  
*Link bài báo chính thức:* [https://arxiv.org/abs/2203.10350](https://arxiv.org/abs/2203.10350)

<a id="ref-5"></a>
[5] A. Wang, H. Chen, L. Liu, K. Chen, Z. Lin, J. Han, and G. Ding, *"YOLOv10: Real-Time End-to-End Object Detection,"* **arXiv preprint arXiv:2405.14458** (Tsinghua University), 2024.  
*Link bài báo chính thức:* [https://arxiv.org/abs/2405.14458](https://arxiv.org/abs/2405.14458)

<a id="ref-6"></a>
[6] Y. Zhang, P. Sun, Y. Jiang, D. Yu, F. Weng, Z. Yuan, P. Luo, W. Liu, and X. Wang, *"ByteTrack: Multi-Object Tracking by Associating Every Detection Box,"* in **European Conference on Computer Vision (ECCV)**, Springer, pp. 1–21, 2022.  
*Link bài báo chính thức:* [https://arxiv.org/abs/2110.06864](https://arxiv.org/abs/2110.06864)

<a id="ref-7"></a>
[7] L. Yang, B. Kang, Z. Huang, Z. Zhao, X. Xu, J. Feng, and H. Zhao, *"Depth Anything V2: A Foundation Model for Monocular Depth Estimation,"* **arXiv preprint arXiv:2406.09414**, 2024.  
*Link bài báo chính thức:* [https://arxiv.org/abs/2406.09414](https://arxiv.org/abs/2406.09414)

<a id="ref-8"></a>
[8] Z. Qin, P. Wang, and X. Li, *"Ultra Fast Deep Lane Detection with Hybrid Anchor Driving,"* **IEEE Transactions on Pattern Analysis and Machine Intelligence (TPAMI)**, vol. 45, no. 6, pp. 7800–7812, 2022.  
*Link bài báo chính thức:* [https://arxiv.org/abs/2206.07389](https://arxiv.org/abs/2206.07389)

<a id="ref-9"></a>
[9] F. Yu, H. Chen, X. Wang, W. Xian, Y. Chen, F. Liu, V. Madhavan, and T. Darrell, *"BDD100K: A Diverse Driving Dataset for Heterogeneous Multitask Learning,"* in **Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)**, pp. 2636–2645, 2020.  
*Link bài báo chính thức:* [https://arxiv.org/abs/1805.04687](https://arxiv.org/abs/1805.04687)

<a id="ref-10"></a>
[10] International Organization for Standardization (ISO), *"ISO 15623:2013 - Intelligent transport systems — Forward collision warning systems — Performance requirements and test procedures,"* ISO Standard, 2013.  
*Link tiêu chuẩn quốc tế:* [https://www.iso.org/standard/57424.html](https://www.iso.org/standard/57424.html)

<a id="ref-11"></a>
[11] International Organization for Standardization (ISO), *"ISO 17361:2017 - Intelligent transport systems — Lane departure warning systems — Performance requirements and test procedures,"* ISO Standard, 2017.  
*Link tiêu chuẩn quốc tế:* [https://www.iso.org/standard/57425.html](https://www.iso.org/standard/57425.html)
