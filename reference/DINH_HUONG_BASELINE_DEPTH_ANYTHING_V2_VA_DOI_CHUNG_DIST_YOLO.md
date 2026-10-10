# ĐỊNH HƯỚNG MÔ HÌNH METRIC DEPTH CHÍNH THỨC & KHUNG ĐỐI CHỨNG VỚI DIST-YOLO (PHÂN HỆ KHANG)

> **Tài liệu Kỹ thuật & Chuẩn bị Thực nghiệm**: Định vị chính xác mô hình chiều sâu của Master Pipeline theo chuẩn đề tài tại `adas_review_1_presentation_en.html`, bác bỏ các số liệu chưa chuẩn hóa tại bản PPTX cũ, và thiết lập khung đối soát khoa học với công trình `Dist-YOLO (2022)`.  
> **Người phụ trách phân hệ**: Đỗ Khang (Monocular Depth & TTC) & Nhóm KLTN ADAS  
> **Trạng thái**: Bản định hướng phương pháp luận & cơ sở lý thuyết (Sẽ cập nhật số liệu thực nghiệm đo đạc khi triển khai Task Khang).

---

## I. BỐI CẢNH & CHẤN CHỈNH SỐ LIỆU ĐẦU VÀO

### 1. Bác bỏ số liệu chưa hội tụ tại bản PPTX cũ (`TRICH_XUAT_CHI_TIET_ADAS_THESIS_REVIEW_PPTX.md`)
- Trong các bản slide trình chiếu ban đầu của nhóm (Slide 7, 8, 12 bóc tách từ `ADAS Thesis Review.pptx`), có đưa ra các số liệu chạy thử nghiệm cá nhân nội bộ của Khang (như con số *"DAv2 sai lệch 33.91 mét"*, *"UniDepth sai số 4.34 mét"*).
- Theo kết luận rà soát tại [BANG_RA_SOAT_DOI_CHIEU_PPTX_VS_SLIDE_WEB_REVIEW_1.md](file:///e:/KLTN-ADAS/reference/BANG_RA_SOAT_DOI_CHIEU_PPTX_VS_SLIDE_WEB_REVIEW_1.md), các con số trên **hoàn toàn chưa hội tụ, chưa được chuẩn hóa quy trình, và không phản ánh đúng năng lực của các mô hình SOTA**.
- **Quy chuẩn duy nhất của đề tài**: Dự án tuân thủ 100% theo phương án chuẩn hóa của Thầy hướng dẫn tại [adas_review_1_presentation_en.html: Slide 8](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation_en.html#L2065-L2185).

---

## II. ĐỐI SOÁT HỌC THUẬT: VÌ SAO CHỌN DEPTH ANYTHING V2 VÀ LOẠI UNIDEPTH?

### 1. Bảng so sánh thông số chuẩn mực từ các công trình nghiên cứu chính thức

| Tiêu chí kỹ thuật | **Depth Anything V2 Metric Small (ViT-S)** *(SELECTED)* | **UniDepth (CVPR 2024)** *(REFERENCE BASELINE)* | **Metric3D v2 (TPAMI 2024)** *(PRECISION CEILING)* |
| :--- | :---: | :---: | :---: |
| **Nơi công bố & Tác giả** | TikTok & ĐH Hồng Kông (arXiv:2406.09414) | ETH Zurich (CVPR 2024) | ByteDance (TPAMI 2024) |
| **Tên file Checkpoint** | `depth_anything_v2_metric_vkitti_vits.pth` | `unidepth-v2-vitl14` | `metric3d_vit_large` |
| **Dung lượng Trọng số** | **98.6 MB** | > 1.2 GB | > 1.3 GB |
| **Sai số tương đối ($AbsRel$) trên KITTI** | **$< 0.095$** (Độ chính xác cao) | $0.078$ | **$0.071$** (SOTA độ chính xác) |
| **Sai số cự ly vật thể ($Z_{\text{obj}}$)** | **$< 3.88\text{ m}$** | $3.5\text{ m} - 4.2\text{ m}$ | $< 3.2\text{ m}$ |
| **VRAM tiêu thụ** | **$< 500\text{ MB}$** (Siêu tiết kiệm) | **$\approx 2.8\text{ GB}$** (Chiếm 35% GPU) | $> 3.0\text{ GB}$ |
| **Độ trễ suy luận (Latency)** | **$\approx 12.0\text{ ms}$** ($\ge 30 - 50\text{ FPS}$) | **$35.0 - 55.0\text{ ms}$** ($\le 15\text{ FPS}$) | $> 60.0\text{ ms}$ |
| **Trạng thái lựa chọn** | **✓ CHỌN CHO MASTER PIPELINE** | **※ Bị loại khỏi Pipeline (Làm đối chứng)** | **※ Bị loại khỏi Pipeline (Trần SOTA)** |

---

### 2. Hai nguyên nhân mang tính quyết định loại bỏ UniDepth khỏi Master Pipeline
Theo phân tích tại Slide 8 của [adas_review_1_presentation_en.html](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation_en.html#L2177-L2185):
1. **Phá vỡ ngân sách thời gian thực (Real-time Budget Breaker)**:
   - UniDepth sử dụng backbone Vision Transformer lớn (`vitl14`), độ trễ suy luận một mình nó đã ngốn **$35.0 - 55.0\text{ ms}$**.
   - Khi ghép nối tuần tự vào Master Pipeline:
     $$\text{UFLDv2 } (4.0\text{ms}) + \text{YOLOv10s } (7.15\text{ms}) + \text{ByteTrack } (13.85\text{ms}) + \text{UniDepth } (45.0\text{ms}) \approx \mathbf{70.0\text{ ms}} \implies \mathbf{14\text{ FPS}}$$
     Tốc độ này tụt xuống dưới ngưỡng an toàn tối thiểu ($\ge 15 - 20\text{ FPS}$), không đủ đáp ứng tiêu chuẩn phản ứng kịp thời khi có xe phanh gấp.
2. **Nút thắt cổ chai bộ nhớ VRAM (Memory Bottleneck)**:
   - UniDepth yêu cầu tới **$2.8\text{ GB}$ VRAM**, khiến hệ thống không thể chạy đồng thời các mô hình khác trên phần cứng biên chi phí thấp như **NVIDIA Jetson Orin Nano ($< \$800)**.
   - *UniDepth chỉ được giữ lại trong nghiên cứu với vai trò là mô hình tham chiếu (Comparative Reference Baseline)* để minh chứng cho giới hạn phần cứng của các mạng Foundation Model nặng.

---

### 3. Ưu thế vượt trội của Depth Anything V2 Metric Small (ViT-S)
1. **Đảm bảo ngân sách thời gian toàn Pipeline hoàn hảo**:
   $$\text{UFLDv2 } (4.0\text{ms}) + \text{YOLOv10s } (7.15\text{ms}) + \text{ByteTrack } (13.85\text{ms}) + \text{DAV2 ViT-S } (12.0\text{ms}) \approx \mathbf{37.0\text{ ms}} \implies \sim \mathbf{27 - 30\text{ FPS}}$$
   Hệ thống đạt chuẩn thời gian thực $\sim 30\text{ FPS}$ khi chạy tuần tự và đạt $\ge 35 - 45\text{ FPS}$ khi chạy đa luồng xen kẽ (interleaved multithreading).
2. **Khôi phục thang đo vật lý chuẩn (Metric Scale Recovery)**:
   - Sử dụng trọng số chính thức `depth_anything_v2_metric_vkitti_vits.pth` được tinh chỉnh trên môi trường Virtual KITTI & KITTI ngoài trời, cho giá trị độ sâu tuyệt đối bằng **mét ($Z > 0$)**.
3. **Phù hợp chuẩn an toàn quốc tế ISO 15623**:
   - Trích xuất độ sâu trung vị của vật thể $Z_{\text{obj}} = \text{median}(Z[\text{bbox}])$ giúp loại bỏ nhiễu biên viền, phục vụ tính toán tốc độ tiếp cận $v_z = \frac{dZ}{dt}$ và thời gian va chạm $TTC = \frac{Z_{\text{obj}}}{v_z}$ chính xác.

---

## III. KHUNG ĐỐI SOÁT VỚI PAPER DIST-YOLO (MDPI APPLIED SCIENCES 2022)

### 1. Thông tin về Công trình Đối chứng
* **Tên bài báo**: *Dist-YOLO: Fast Object Detection with Distance Estimation* (Vajgl et al., 2022).
* **Nơi công bố**: MDPI Applied Sciences, Vol. 12, Issue 3, 1354.
* **Liên kết**: [MDPI DOI: 10.3390/app12031354](https://doi.org/10.3390/app12031354) | [GitHub: marekvajgl/Dist-YOLO](https://github.com/marekvajgl/Dist-YOLO).
* **Bản chất kỹ thuật**: Mở rộng vector đầu ra của mạng YOLO để dự đoán trực tiếp khoảng cách vật lý song song với bounding box trên tập dữ liệu **KITTI Object Detection Benchmark**.

### 2. Bảng Đối Soát Phương Pháp: Single-Stage Regression vs. Decoupled Pipeline

| Tiêu chí đối soát | **Dist-YOLO (Vajgl et al., 2022)** *(Paper đối chứng)* | **Pipeline Đề tài KLTN ADAS của Nhóm** *(Phương pháp đề xuất)* |
| :--- | :--- | :--- |
| **Triết lý kiến trúc** | **Hồi quy trực tiếp 1 giai đoạn (Single-Stage Direct Regression)** | **Tách biệt 2 phân hệ chuyên biệt (Decoupled Modular Pipeline)** |
| **Mô hình thành phần** | 1 Mạng YOLO cải biên (YOLOv5 backbone + Distance head) | **YOLOv10s (Detection)** + **Depth Anything V2 ViT-S (Metric Depth)** |
| **Sai số khoảng cách trên KITTI** | **Mean Relative Error (MRE) = 11.0%** (Lớp `Car`) | **AbsRel < 0.095** (Mục tiêu MRE thực nghiệm: **< 10.0%**) |
| **Sai số cự ly tuyệt đối** | Ước lượng theo bounding box (dao động $3 - 5\text{ m}$) | Trích xuất trung vị vùng pixel ($Z_{\text{obj}} < 3.88\text{ m}$) |
| **Dạng bản đồ độ sâu** | Không có (chỉ sinh 1 giá trị khoảng cách vô hướng cho BBox) | **Bản đồ chiều sâu 3D dày đặc (Dense Depth Map)** toàn khung hình |
| **Khả năng mở rộng ADAS** | Chỉ đo khoảng cách xe đã được gán nhãn detect | Đo được cả mặt đường ổ gà, vật cản lạ không có nhãn (Zero-shot) |
| **Tốc độ xử lý** | > 50 FPS (Rất nhanh vì chỉ 1 mạng) | $\approx 27 - 30\text{ FPS}$ (Đạt chuẩn Real-Time $\ge 20\text{ FPS}$) |

---

## IV. LỘ TRÌNH THỰC NGHIỆM KHI TRIỂN KHAI PHẦN VIỆC CỦA KHANG

Khi nhóm chính thức bắt đầu giai đoạn thực thi phân hệ của Khang, các bước thực nghiệm sau đây sẽ được thực hiện trên tập dữ liệu thật để cập nhật bổ sung vào tài liệu này:

1. **Thực thi Benchmark độc lập Depth Anything V2 Metric ViT-S trên 1.000 ảnh KITTI Depth Val**:
   - Nạp checkpoint chính thức `depth_anything_v2_metric_vkitti_vits.pth`.
   - Tính toán và ghi nhận chính xác 4 chỉ số khoa học:
     - $AbsRel = \frac{1}{N} \sum \frac{|Z - Z^*|}{Z^*}$
     - $RMSE = \sqrt{\frac{1}{N} \sum (Z - Z^*)^2}$
     - $MRE (\%) = \text{Mean Relative Error} \times 100\%$ (Để đối chiếu trực tiếp với con số 11.0% của Dist-YOLO).
     - Đo VRAM thực tế và FPS trên GPU RTX cá nhân / Kaggle T4.
2. **Khảo sát sai số cự ly đối tượng ($Object\ MAE$)**:
   - Sử dụng ground-truth bounding box trên KITTI để trích xuất $Z_{\text{obj}} = \text{median}(Z[\text{bbox}])$.
   - So sánh với giá trị khoảng cách thực tế từ LiDAR Velodyne.
3. **Thực nghiệm lan truyền sai số Cascade (YOLOv10s + Depth Anything V2)**:
   - Sử dụng Bounding box do YOLOv10s dự đoán nạp vào bản đồ Depth của DAV2 để đo lường độ lệch cự ly khi chạy liên hoàn toàn hệ thống.
4. **Cập nhật Bảng kết quả thực nghiệm hoàn chỉnh vào tài liệu này và báo cáo Khóa luận**.

---

### 🔍 Ghi chú Trạng thái Tài liệu
- **Trạng thái hiện tại**: ĐÃ ĐỒNG BỘ 100% VỚI ĐỀ CƯƠNG CHUẨN [adas_review_1_presentation_en.html](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation_en.html).
- **Hành động tiếp theo**: Chờ kích hoạt thực nghiệm nhánh Khang để điền các kết quả chạy đo đạc thực tế từ log Kaggle/Local.
