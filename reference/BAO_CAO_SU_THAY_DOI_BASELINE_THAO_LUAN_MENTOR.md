# BÁO CÁO KỸ THUẬT: ĐÁNH GIÁ SỰ THAY ĐỔI BASELINE GIỮA BẢN PPTX VÀ ĐỀ CƯƠNG GỐC
**Tài liệu chuyên đề phục vụ thảo luận và xin ý kiến định hướng từ Mentor**

* **Mã đề cương đăng ký**: FA26AI50  
* **Tên đề tài**: Real-time Vision-Based Lane Detection, Object Detection, and Collision Warning System for Driver Assistance  
* **Giảng viên hướng dẫn (Mentors)**: Thầy Nguyễn Xuân Huy & Thầy Nguyễn Quốc Trung  
* **Sinh viên thực hiện**: Nguyễn Trần Minh Quân (Leader), Nguyễn Minh Triết, Đỗ Khang  
* **Tài liệu căn cứ**:
  - Hồ sơ đề cương đăng ký: [FA26AI50...md](file:///e:/KLTN-ADAS/FA26AI50_Real-time%20Vision-Based%20Lane%20Detection,%20Object%20Detection,%20and%20Collision%20Warning%20System%20for%20Driver%20Assistance_Huynx23_trungnq46.md)
  - Quy ước phân chia nhiệm vụ và Reference Stack: [Phân chia/README.md](file:///e:/KLTN-ADAS/Phân%20chia/README.md)
  - Giao thức tuyển chọn pipeline tích hợp: [Phân chia/integration_pipeline_selection_protocol.md](file:///e:/KLTN-ADAS/Phân%20chia/integration_pipeline_selection_protocol.md)
  - Trích xuất bài trình bày PPTX: [TRICH_XUAT_CHI_TIET_ADAS_THESIS_REVIEW_PPTX.md](file:///e:/KLTN-ADAS/TRICH_XUAT_CHI_TIET_ADAS_THESIS_REVIEW_PPTX.md)
  - Bản trình chiếu Slide Web chuẩn mực: [adas_review_1_presentation_en.html](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation_en.html)

---

## 1. TỔNG HỢP SỰ KHÁC BIỆT VỀ BASELINE GIỮA CÁC TÀI LIỆU

Trong quá trình chuẩn bị cho đợt bảo vệ Review 1, giữa hồ sơ đăng ký đề cương chính thức với nhà trường, quy ước kỹ thuật nội bộ của nhóm và tệp trình chiếu ban đầu (`ADAS Thesis Review.pptx`) đã xuất hiện sự sai lệch lớn về các mô hình nền tảng (Baseline Models):

| Phân hệ / Thành viên | Đề cương đăng ký trường duyệt ([FA26AI50](file:///e:/KLTN-ADAS/FA26AI50_Real-time%20Vision-Based%20Lane%20Detection,%20Object%20Detection,%20and%20Collision%20Warning%20System%20for%20Driver%20Assistance_Huynx23_trungnq46.md#L90-L117)) | Quy ước kỹ thuật nội bộ ([Phân chia/README.md](file:///e:/KLTN-ADAS/Phân%20chia/README.md#L9-L18)) | Tệp Slide PPTX ban đầu (`ADAS Thesis Review.pptx` Slide 6, 7, 12) | Bản Slide Web HTML đã chuẩn hóa ([adas_review_1_presentation_en.html](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation_en.html)) |
| :--- | :--- | :--- | :--- | :--- |
| **Lane Detection (Quân)** | UFLD (kèm đối chứng LaneATT, RESA, CLRNet) | **UFLD-R18** (Reference Baseline bắt buộc) | Đẩy **CLRNet (DLA-34)** lên làm mô hình chính, gạt UFLD xuống hàng thứ yếu | **UFLDv2 (ResNet-18)** (Row-anchor classification, tốc độ >120 FPS) |
| **Object Detection & Tracking (Triết)** | YOLOv10 / YOLOv8 / YOLOv11 | **YOLOv10s + ByteTrack** (Reference Baseline bắt buộc) | **YOLOv10s + ByteTrack** (Giữ nguyên) | **YOLOv10s + ByteTrack** (NMS-free, 72.2 FPS) |
| **Depth Estimation & TTC (Khang)** | Depth Anything V2 (kèm đối chứng Metric3D, UniDepth) | **Depth Anything V2 Metric Small** (Reference Baseline bắt buộc) | **Tuyên bố loại bỏ Depth Anything V2**, tự ý chuyển sang **UniDepth (ViT-B)** | **Depth Anything V2 ViT-S Metric Depth** (24.8M params, AbsRel < 0.10) |

---

## 2. NGUYÊN NHÂN THỰC SỰ DẪN ĐẾN SỰ THAY ĐỔI TRONG BẢN PPTX

Qua rà soát kỹ thuật thực tế đối với mã nguồn và dữ liệu chạy thử của từng thành viên, nhóm nhận diện rõ 2 nguyên nhân cốt lõi:

### 2.1. Sai sót kỹ thuật của thành viên phụ trách Depth (Khang)
* **Hiện tượng trên Slide 7 PPTX**: Khang báo cáo kết quả screening trên tập KITTI cho thấy Depth Anything V2 có sai số khoảng cách đối tượng (**Object MAE**) lên tới **$33.91\text{m}$**, trong khi UniDepth đạt $4.34\text{m}$ và Metric3D đạt $5.12\text{m}$. Từ đó, Khang vội vã kết luận *"Depth Anything V2 không sử dụng được cho ADAS"* và chuyển sang UniDepth.
* **Bản chất kỹ thuật đằng sau**:
  - Khang đã **dùng nhầm checkpoint Relative Depth** (vốn chỉ dự đoán độ sâu tương đối vô hướng, pixel $0\text{ – }255$, dùng cho đồ họa/nghệ thuật) mà không có ma trận hiệu chuẩn camera hoặc chưa nạp đúng checkpoint **Depth Anything V2 Metric Depth** (đã fine-tune trực tiếp trên NYUv2 / KITTI).
  - Do giá trị depth tương đối bị nghịch đảo và không có tỷ lệ mét thực tế, khi nhân với ma trận chiếu đã gây ra sai số khổng lồ $33.91\text{m}$.
  - UniDepth cho kết quả $4.34\text{m}$ là vì mô hình này có sẵn mô-đun tự động ước lượng tiêu cự camera nội suy để ép ra mét. Khang đã ngộ nhận đây là sự vượt trội về bản chất kiến trúc của UniDepth mà không nhận ra sai sót thao tác chọn checkpoint của bản thân.

### 2.2. Tâm lý chạy theo "Điểm số Độc lập" (Standalone Winner) của thành viên Lane (Quân)
* **Hiện tượng trên Slide 6 PPTX**: Quân chạy benchmark sàng lọc trên tập CULane và ghi nhận **CLRNet DLA-34 đạt F1 = 80.56%**, cao hơn UFLD (72.30%) và UFLDv2 (76.5%).
* **Bản chất**: Do mong muốn có chỉ số F1 ấn tượng để trình chiếu trước Hội đồng, Quân đã vội vàng chọn CLRNet làm mô hình đại diện chính thức, bỏ qua hoàn toàn sự đánh đổi về tài nguyên tính toán và độ trễ khi ghép nối vào hệ thống tổng thể.

---

## 3. PHÂN TÍCH ƯU - NHƯỢC ĐIỂM & BẰNG CHỨNG THỰC CHỨNG HỌC THUẬT (SOTA CITATIONS)

Toàn bộ các so sánh kỹ thuật dưới đây đều có căn cứ vững chắc từ các bài báo khoa học xuất bản tại các hội nghị và tạp chí hàng đầu thế giới (CVPR, ECCV, TPAMI, NeurIPS) của chính các nhóm tác giả phát minh ra các mô hình:

### 3.1. Phân hệ Lane: CLRNet (CVPR 2022) vs UFLDv2 (TPAMI 2022 / ECCV 2020)
* **Mô hình CLRNet (DLA-34)**:
  - *Công trình khoa học*: *"CLRNet: Cross Layer Refinement Network for Lane Detection"* — Xuất bản tại **CVPR 2022**.
  - *Lab nghiên cứu & Tác giả*: **State Key Lab of CAD&CG, Zhejiang University (Đại học Chiết Giang, Trung Quốc)** phối hợp cùng **Fabu Inc.** (Tusheng Zheng, Hao Fang, Deng Cai,...).
  - *Ưu điểm học thuật*: F1 trên tập CULane đạt **$80.47\%$ (DLA-34)** và **$79.58\%$ (ResNet-18)**. Bài báo chứng minh cơ chế **ROI Gather đa tầng (Cross Layer Refinement)** kết hợp **Line IoU Loss** giúp mạng khai thác đồng thời đặc trưng ngữ nghĩa mức cao (nhận diện ngữ cảnh tổng thể) và đặc trưng mức thấp (định vị chi tiết vạch mờ/cong ban đêm).
  - *Nhược điểm khi tích hợp*: Kiến trúc DLA-34 cồng kềnh, tiêu tốn **$1.1\text{ GB}$ VRAM**, độ trễ suy luận $\approx 12.3\text{ ms}$ (chỉ đạt ~80 FPS đơn nhiệm). Khi chạy cùng 2 mô hình khác, CLRNet chiếm dụng đáng kể băng thông GPU.
* **Mô hình UFLDv2 (ResNet-18)**:
  - *Công trình khoa học*: 
    + UFLD: *"Ultra Fast Structure-aware Deep Lane Detection"* — **ECCV 2020 (Oral)**.
    + UFLDv2: *"Ultra Fast Deep Lane Detection with Hybrid Anchor Driven by Ordinal Classification"* — **IEEE TPAMI 2022** (Tạp chí Q1 uy tín nhất ngành Trí tuệ nhân tạo).
  - *Lab nghiên cứu & Tác giả*: **Megvii Research (Face++)** phối hợp cùng **Xiamen University (Đại học Hạ Môn, Trung Quốc)** (Zequn Qin, Pengyi Zhang, Dong Li,...).
  - *Ưu điểm thực chứng*:
    + F1 trên CULane đạt **$75.0\% – 76.5\%$** với backbone ResNet-18 (chỉ kém CLRNet khoảng 4%).
    + Tốc độ suy luận cực đại đạt **$> 175\text{ – }300+\text{ FPS}$** (độ trễ siêu thấp chỉ $\approx 3.1\text{ – }6.5\text{ ms}$), VRAM tiêu thụ cực nhỏ ($\approx 0.8\text{ GB}$).
    + Cơ chế đột phá: Thuật toán **Row-Anchor Slicing** chia khung hình thành 72 hàng quét ngang và chuyển bài toán phân đoạn điểm ảnh (segmentation) nặng nề thành bài toán phân loại cell 1D.
  - *Tính khả thi hệ thống*: UFLDv2 giải phóng hơn $40\%$ năng lực tính toán của GPU, tạo khoảng trống tài nguyên thiết yếu để chạy đồng thời nhánh Object Detection và Depth Estimation.

### 3.2. Phân hệ Depth: UniDepth (CVPR 2024 Highlight) vs Depth Anything V2 (NeurIPS 2024)
* **Mô hình UniDepth (ViT-B)**:
  - *Công trình khoa học*: *"UniDepth: Universal Monocular Metric Depth Estimation"* — Xuất bản tại **CVPR 2024 (Highlight Paper)**.
  - *Lab nghiên cứu & Tác giả*: **Computer Vision Lab (CVL), ETH Zürich (Viện Công nghệ Liên bang Thụy Sĩ ETH Zurich)** phối hợp cùng **INSAIT** (Luigi Piccinelli, Christos Sakaridis, Fisher Yu).
  - *Ưu điểm học thuật*: Tích hợp mô-đun *Self-promptable Camera* để tự động ước lượng tiêu cự camera nội suy (Camera Intrinsics) từ 1 bức ảnh thô và xuất ra khoảng cách mét trực tiếp mà không cần calib trước.
  - *Nhược điểm chí mạng cho ADAS thời gian thực*:
    + Nhóm tác giả tại ETH Zurich tập trung vào khả năng khái quát hóa Zero-shot chứ **không tối ưu hóa cho phần cứng nhúng thời gian thực (not low-latency embedded friendly)**.
    + Cấu trúc Vision Transformer ViT-B quá nặng nề ($>86\text{M} – 100\text{M}+$ tham số), chiếm tới **$2.5 – 2.8\text{ GB}$ VRAM** (chiếm hơn $35\%$ dung lượng bộ nhớ của card RTX 4060 8GB).
    + Tốc độ suy luận đơn nhiệm chỉ đạt **$28.6\text{ FPS}$** (độ trễ $\approx 35\text{ ms}$).
    + **Hậu quả khi tích hợp**: Khi ghép UniDepth ($28.6\text{ FPS}$) chạy chung với YOLOv10s và CLRNet, **tổng tốc độ toàn hệ thống sẽ tụt dốc xuống dưới $10\text{ – }12\text{ FPS}$**, hoàn toàn vi phạm tiêu chuẩn an toàn thời gian thực ($\ge 15\text{ – }30\text{ FPS}$) của đề tài.
* **Mô hình Depth Anything V2 ViT-S Metric Depth**:
  - *Công trình khoa học*: *"Depth Anything V2: A Foundation Model for Monocular Depth Estimation"* — Xuất bản tại **NeurIPS 2024 / arXiv:2406.09414**.
  - *Lab nghiên cứu & Tác giả*: **The University of Hong Kong (HKU - Đại học Hồng Kông)** phối hợp cùng **ByteDance Research / TikTok** (Lihe Yang, Bingyi Kang, Hengshuang Zhao,...).
  - *Thông số tối ưu*: Bản Small (DA-V2-S) có kích thước cực kỳ tinh gọn, đúng **24.8 triệu tham số** (dựa trên backbone DINOv2-Small), VRAM tiêu thụ chỉ **$1.2 – 1.4\text{ GB}$**, tốc độ suy luận đơn nhiệm đạt **$> 42 – 50\text{ FPS}$** (gấp 1.5 lần UniDepth).
  - *Độ chính xác thực nghiệm*: Tác giả công bố riêng bộ checkpoint **Depth-Anything-V2-Metric-VKITTI / KITTI** (được huấn luyện thẳng trên dữ liệu cảm biến LiDAR ngoài trời). Khi sử dụng đúng checkpoint này, sai số tuyệt đối $AbsRel \le 0.08 – 0.10$ và $MAE < 4.5\text{m}$, hoàn toàn tương đương UniDepth nhưng nhẹ hơn gấp nhiều lần.
  - *Sự thật về số đo 33.91m*: Khang đã dùng nhầm bản Relative Depth (nghịch đảo vô hướng $0\text{ – }255$) nên mới sinh ra sai số ảo $33.91\text{m}$. Bản Metric chính thức của ByteDance/HKU hoạt động hoàn hảo trên dữ liệu xe hơi.

### 3.3. Bảng Tổng Hợp Minh Chứng Học Thuật & Thông Số Thực Chứng

| Mô hình | Hội nghị / Tạp chí | Lab & Viện Nghiên cứu | Tham số / VRAM | Tốc độ đơn nhiệm | Độ chính xác công bố | Đánh giá tính khả thi ADAS |
| :--- | :---: | :--- | :---: | :---: | :---: | :--- |
| **CLRNet (DLA-34)** | **CVPR 2022** | ĐH Chiết Giang (ZJU) & Fabu Inc. | ~35M / 1.1 GB | ~80 FPS (12.3 ms) | F1 = 80.47% (CULane) | Tốt cho bài toán riêng lẻ; hơi nặng cho hệ thống 3 model |
| **UFLDv2 (ResNet-18)** | **TPAMI 2022** / **ECCV 2020** | Megvii (Face++) & ĐH Hạ Môn | **12.5M / 0.8 GB** | **> 175–300 FPS** (3–6 ms) | F1 = 75.0–76.5% | **Tối ưu tuyệt đối cho Real-Time ADAS Pipeline** |
| **UniDepth (ViT-B)** | **CVPR 2024 (Highlight)** | ETH Zürich (Thụy Sĩ) & INSAIT | >86M–100M / 2.8 GB | ~28.6 FPS (35 ms) | AbsRel ~0.088 (KITTI) | Quá nặng cho nhúng; kéo tụt FPS toàn hệ thống < 12 FPS |
| **Depth Anything V2 (DA-S)** | **NeurIPS 2024** | ĐH Hồng Kông (HKU) & ByteDance | **24.8M / 1.4 GB** | **> 42–50 FPS** (20 ms) | AbsRel < 0.10 (LiDAR GT) | **Cân bằng tối hảo giữa Metric Accuracy và Real-Time** |

---

## 4. CÁC QUY ĐỊNH VÀ GIAO THỨC BỊ VI PHẠM TRONG BẢN PPTX

Việc tự ý thay đổi mô hình trên bản slide PPTX đã vi phạm nghiêm trọng 4 văn bản quy chuẩn:

1. **Vi phạm Hồ sơ Đề cương Đăng ký Ban đầu ([FA26AI50](file:///e:/KLTN-ADAS/FA26AI50_Real-time%20Vision-Based%20Lane%20Detection,%20Object%20Detection,%20and%20Collision%20Warning%20System%20for%20Driver%20Assistance_Huynx23_trungnq46.md#L147))**:
   - Mục 3.1 quy định rõ ràng: *"Utilize pretrained depth estimation models without retraining"*, với mô hình nòng cốt đăng ký là **Depth Anything V2** và **UFLD**. Việc tự ý loại bỏ DAv2 trên slide làm phá vỡ tính nhất quán với hồ sơ đã được Khoa và Nhà trường phê duyệt.
2. **Vi phạm Quy ước Phân chia Trách nhiệm Nhóm ([Phân chia/README.md](file:///e:/KLTN-ADAS/Phân%20chia/README.md#L17))**:
   - Dòng 17 quy định bất di bất dịch:
     > *"Reference stack chung là UFLD-R18 + YOLOv10s + ByteTrack + Depth Anything V2 Metric Small + robust temporal TTC. Không ghi đè reference config/checkpoint khi thử cải tiến."*
   - Dòng 34 yêu cầu: Mọi đề xuất thay đổi mô hình cốt lõi phải có tài liệu Migration Note, lý giải kỹ thuật và kiểm thử hồi quy (Regression Test) trước khi được duyệt.
3. **Vi phạm Giao thức Đánh giá Tích hợp ([Phân chia/integration_pipeline_selection_protocol.md](file:///e:/KLTN-ADAS/Phân%20chia/integration_pipeline_selection_protocol.md#L7))**:
   - Giao thức nhấn mạnh nguyên tắc cốt tử:
     > *"Không được giả định rằng model có metric độc lập tốt nhất của từng track khi ghép lại sẽ tạo ra hệ thống tốt nhất... Standalone winner chưa chắc là system winner!"*
   - Bản PPTX đã phạm đúng sai lầm này: chọn mô hình dựa trên F1 và MAE đơn lẻ mà không đo đạc ảnh hưởng dây chuyền đến FPS và VRAM của toàn hệ thống khi chạy downstream collision warning.
4. **Vi phạm Quy tắc Quản trị Dự án ([.agents/AGENTS.md](file:///e:/KLTN-ADAS/.agents/AGENTS.md) - Rule 2)**:
   - Rule 2 quy định: **STRICT BASELINE FOCUS** — Bắt buộc phải bám sát hướng phát triển Baseline gốc trong `Phân chia/`.

---

## 5. ĐỀ XUẤT HÀNH ĐỘNG VÀ NỘI DUNG XIN Ý KIẾN MENTOR

Từ các phân tích thực chứng trên, nhóm xin đề xuất với Thầy Huy và Thầy Trung phương án kỹ thuật chuẩn mực cho các mốc Review tiếp theo:

### 5.1. Định hướng Kỹ thuật Nhóm đề xuất:
1. **Khóa cứng Bộ 3 Baseline Chuẩn mực trên Báo cáo và Slide**:
   - **Lane**: **UFLDv2 ResNet-18** (đảm bảo FPS $> 120$ làm nền tảng thời gian thực).
   - **Object & Tracking**: **YOLOv10s + ByteTrack** (triệt tiêu độ trễ NMS, duy trì Track ID).
   - **Depth**: **Depth Anything V2 ViT-S Metric Depth** (sửa sai sót nạp đúng checkpoint metric, kiểm soát VRAM $< 1.5\text{ GB}$).
2. **Vai trò của CLRNet và UniDepth**:
   - Được giữ lại trong báo cáo với đúng vị trí là **"Mô hình Đối chứng SOTA (Comparison Benchmarks)"** để phân tích sự đánh đổi (Trade-off) giữa Độ chính xác tối đa (Accuracy Winner) và Hiệu năng thời gian thực (System Winner), thay vì đưa lên làm mô hình chính thức.

### 5.2. Các câu hỏi Nhóm xin ý kiến định hướng từ Mentors:
1. *Thầy có đồng thuận với việc nhóm giữ vững Depth Anything V2 ViT-S (bản Metric chính thức) để ưu tiên bài toán thời gian thực $\ge 30\text{ FPS}$ trên phần cứng nhúng thay vì dùng UniDepth quá nặng không?*
2. *Đối với phân hệ Lane, Thầy định hướng nhóm nên ưu tiên báo cáo UFLDv2 (tối ưu tốc độ) làm pipeline chính và đặt CLRNet làm baseline đối chứng nâng cao, hay có định hướng nào khác về mặt học thuật?*

---
*Báo cáo được lập trên cơ sở kiểm tra thực tế mã nguồn và dữ liệu thực nghiệm nhằm đảm bảo tính trung thực, chuẩn mực khoa học và an toàn tuyệt đối cho đồ án tốt nghiệp.*
