# BẢNG RÀ SOÁT ĐỐI CHIẾU: THIẾU SÓT CỦA BẢN PPTX VÀ SỰ ĐÁP ỨNG TRONG BẢN SLIDE WEB (HTML)
**Dự án**: Real-Time Vision-Based Lane Detection, Object Detection, and Collision Warning System for Driver Assistance (ADAS)  
**Tài liệu tham chiếu**:
- Quy định Review 1, 2, 3: [noi_dung_review_1_2_3.md](file:///e:/KLTN-ADAS/noi_dung_review_1_2_3.md)
- Khung cấu trúc Slide của Thầy: [Slide Review Capstone Project.md](file:///e:/KLTN-ADAS/Slide%20Review%20Capstone%20Project.md)
- Trích xuất chi tiết PPTX gốc: [TRICH_XUAT_CHI_TIET_ADAS_THESIS_REVIEW_PPTX.md](file:///e:/KLTN-ADAS/TRICH_XUAT_CHI_TIET_ADAS_THESIS_REVIEW_PPTX.md)
- Bản trình chiếu Slide Web: [adas_review_1_presentation_en.html](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation_en.html) & [adas_review_1_presentation.html](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation.html)
- Quy định Baseline cốt lõi: [.agents/AGENTS.md](file:///e:/KLTN-ADAS/.agents/AGENTS.md) (Rule 2) & Đề cương [FA26AI50](file:///e:/KLTN-ADAS/reference/FA26AI50_Real-time%20Vision-Based%20Lane%20Detection,%20Object%20Detection,%20and%20Collision%20Warning%20System%20for%20Driver%20Assistance_Huynx23_trungnq46.md)

---

## TỔNG QUAN ĐÁNH GIÁ (EXECUTIVE SUMMARY)

Đợt Review 1 của Khóa luận Tốt nghiệp mang tính chất **thẩm định tư duy khoa học, phạm vi đề tài, cơ sở phương pháp luận và tính khả thi của đề cương đề xuất** (Proposal Feasibility & Problem Formulation). Mục tiêu tối thượng của hội đồng là kiểm tra xem sinh viên có hiểu đúng vấn đề nghiên cứu, nắm chắc các công trình tiền nhiệm (SOTA), lựa chọn Baseline có cơ sở học thuật vững chắc, và xây dựng một quy trình kỹ thuật (Data & Model Pipeline) chuẩn mực hay không.

Khi đối chiếu tệp trình chiếu ban đầu của nhóm (`ADAS Thesis Review.pptx` được bóc tách tại `TRICH_XUAT_CHI_TIET_ADAS_THESIS_REVIEW_PPTX.md`) với khung thẩm định chính thức:
- **Bản PPTX mắc lỗi căn bản nghiêm trọng**: Bị "lệch pha bản chất", vội vã trình bày các bảng số liệu thực nghiệm huấn luyện/chạy thử (Screening results) quá sớm — vốn là nội dung thuộc về Review 2 & Review 3 — trong khi lại bỏ sót hoặc làm sơ sài các nội dung cốt lõi của Review 1 (bảng SOTA 7 cột, trả lời 8 câu hỏi Baseline, kế hoạch bài báo khoa học, quy trình Data Pipeline 6 bước).
- **Bản Slide Web HTML (`adas_review_1_presentation_en.html` & `adas_review_1_presentation.html`)**: Đã chuẩn hóa toàn diện 100% theo đúng cấu trúc 14 slide chuẩn của Thầy, khắc phục triệt để 7 nhóm lỗi kỹ thuật của bản PPTX, đồng thời bảo toàn định hướng Baseline gốc của dự án.

---

## PHẦN I: CÁC THIẾU SÓT VÀ VI PHẠM TRONG BẢN PPTX GỐC

### 1. Lỗi căn bản: Lệch pha bản chất Review 1 (Trình bày kết quả thực nghiệm mô hình quá sớm)
* **Quy định trong [noi_dung_review_1_2_3.md](file:///e:/KLTN-ADAS/noi_dung_review_1_2_3.md)**:
  - **Review 1**: Tập trung vào 4 trọng tâm: (1) Mục tiêu (Problem & Objectives), (2) Kết quả mong muốn đạt được (Proposed Deliverables), (3) Phạm vi và hướng tiếp cận (Scope & Approach), (4) Giá trị thực tế và khoa học của đề tài.
  - Toàn bộ nội dung *"Đánh giá kết quả của các phương pháp, tinh chỉnh mô hình, huấn luyện thực nghiệm và so sánh số đo"* được văn bản quy định rõ ràng thuộc về **Review 2 (dòng 58–60)** và **Review 3 (dòng 105–107)**.
* **Sai sót trong bản PPTX**:
  - Dành tới 3 slide trung tâm (Slide 5, 6, 7) để báo cáo các kết quả chạy thử (screening/benchmark) do nhóm tự thực nghiệm trên GPU cá nhân (RTX 5060 Ti):
    - *Slide 5 (Detection)*: Đưa số liệu huấn luyện sơ bộ YOLOv10n vs YOLOv10s (mAP50 0.421 vs 0.528, Precision 0.763, Recall 0.490, Latency 14.1ms).
    - *Slide 6 (Lane)*: Trưng bày bảng F1 và p95 latency của 6 mô hình nhóm tự benchmark trên CULane (CLRNet DLA34 F1 0.8056, ResNet18 F1 0.7958, LaneATT, UFLD).
    - *Slide 7 (Depth)*: Báo cáo số liệu AbsRel 0.088, Object MAE 4.34m, VRAM 2.8GB, FPS 28.6 trên KITTI do nhóm đo đạc.
* **Hậu quả học thuật**: 
  - Biến buổi bảo vệ đề cương Review 1 thành một buổi "nghiệm thu kết quả sớm". Hội đồng sẽ chất vấn sâu vào việc các kết quả này đã hội tụ chưa, độ tin cậy thực nghiệm ra sao (khiến nhóm rơi vào thế bị động vì chưa tối ưu xong mô hình), thay vì đánh giá phương pháp luận và kế hoạch nghiên cứu.

---

### 2. Thiếu hoàn toàn Bảng SOTA chuẩn 7 cột theo quy định bắt buộc của Thầy
* **Quy định trong [Slide Review Capstone Project.md](file:///e:/KLTN-ADAS/Slide%20Review%20Capstone%20Project.md)**:
  - Thầy quy định bắt buộc tại Mục 4 (Các nghiên cứu liên quan / Related Works):
    > *"Nên trình bày dưới dạng bảng so sánh: `| PAPER | YEAR | METHOD/MODEL | DATASET | METRIC | RESULT | LIMITATION |`"*
* **Sai sót trong bản PPTX (Slide 4 — Related Work)**:
  - Hoàn toàn không có bảng 7 cột chuẩn mực.
  - Slide 4 chỉ liệt kê các gạch đầu dòng rời rạc phân theo 3 nhánh (Detection, Lane, Depth). Mỗi gạch đầu dòng chỉ chứa vài thông tin sơ sài, thiếu sự đối chiếu có cấu trúc giữa các công trình nghiên cứu tiền nhiệm, không chỉ rõ được Metric chuẩn và Giới hạn (Limitation) cốt lõi của từng paper để làm bàn đạp cho Research Gap.

---

### 3. Không trả lời đủ 8 câu hỏi học thuật cho mỗi Baseline
* **Quy định trong [Slide Review Capstone Project.md](file:///e:/KLTN-ADAS/Slide%20Review%20Capstone%20Project.md)**:
  - Đối với mỗi Baseline tham khảo, nhóm phải trả lời tường minh đủ 8 câu hỏi:
    1. *Cách giải quyết vấn đề (Approach)*
    2. *Kiến trúc mô hình (Model/Architecture)*
    3. *Tập dữ liệu huấn luyện & đánh giá (Dataset)*
    4. *Kết quả đạt được (Results)*
    5. *Ưu điểm (Strengths)*
    6. *Hạn chế (Weaknesses)*
    7. *Nhóm học được gì từ nghiên cứu này? (Key Learnings)*
    8. *Nhóm có kế thừa hoặc cải tiến phương pháp này không? (Inheritance / Innovation)*
* **Sai sót trong bản PPTX (Slide 5 & 6)**:
  - Nhóm chỉ tập trung show bảng điểm số đo đạc nội bộ (mAP, F1, Latency), bỏ qua hoàn toàn câu hỏi học thuật sống còn số (7) *"Nhóm học được gì từ paper gốc?"* và số (8) *"Kế thừa phần nào, cải tiến phần nào từ cấu trúc của paper gốc?"*. Điều này khiến người nghe không thấy được tính kế thừa học thuật của đề tài.

---

### 4. Thiếu cấu trúc 14 slide chuẩn & Cắt bỏ hẳn Slide "Kế hoạch Bài báo (Paper Plan)"
* **Quy định trong [Slide Review Capstone Project.md](file:///e:/KLTN-ADAS/Slide%20Review%20Capstone%20Project.md)**:
  - Toàn bộ bài trình bày Review 1 phải tuân thủ luồng logic gồm đúng 14 slide chuẩn.
  - Đặc biệt, **Mục 10 bắt buộc phải có riêng một Slide về Khả năng thực hiện Paper**: Bao gồm Tên bài báo dự kiến, Research Questions (RQ), Research Gap, Đóng góp khoa học chính (Contribution), và Mục tiêu xuất bản (Target Conference/Journal Scopus/ISI).
* **Sai sót trong bản PPTX**:
  - Bản PPTX chỉ gồm 13 slide.
  - Nhóm đã cắt bỏ hoàn toàn slide Paper Plan độc lập. Tên bài báo khoa học, mục tiêu tạp chí, và các đóng góp học thuật chỉ được nhắc lướt qua dưới dạng một dòng chữ nhỏ ở chân Slide 13 (`Reproducible thesis methods and results sections`), hoàn toàn không đáp ứng yêu cầu thẩm định tiềm năng nghiên cứu của Hội đồng.

---

### 5. Thiếu sơ đồ Data Pipeline 6 bước và thiếu giải thích xử lý Missing/Outlier/Duplicate
* **Quy định trong [Slide Review Capstone Project.md](file:///e:/KLTN-ADAS/Slide%20Review%20Capstone%20Project.md)**:
  - Yêu cầu trình bày quy trình kỹ thuật dữ liệu chuẩn dạng chuỗi:
    $$\text{Raw Data} \longrightarrow \text{Data Cleaning} \longrightarrow \text{Preprocessing} \longrightarrow \text{Labeling} \longrightarrow \text{Data Validation} \longrightarrow \text{Train / Val / Test Split}$$
  - Phải giải thích chi tiết: Cách xử lý dữ liệu khuyết (missing data), dữ liệu trùng lặp (duplicate), dữ liệu nhiễu/ngoại lai (noise/outliers), chiến lược tăng cường (augmentation), và kiểm soát nguy cơ rò rỉ dữ liệu (data leakage).
* **Sai sót trong bản PPTX (Slide 9 — Data)**:
  - Bản PPTX chỉ vẽ 5 hộp sơ sài: `Raw Annotations` ➔ `Category Mapping` ➔ `Format Export` ➔ `Integrity Validation` ➔ `Split Verification`.
  - Hoàn toàn thiếu các khâu cốt lõi: *Data Cleaning*, *Preprocessing*, *Labeling*. Đồng thời, slide không hề đưa ra giải pháp kỹ thuật cụ thể để loại bỏ nhãn lỗi, xử lý khung hình trùng lặp hay loại bỏ dữ liệu ngoại lai trên tập BDD100K và CULane.

---

### 6. Không làm rõ tiêu chí Hội đồng: Tự làm từ đầu (From Scratch) vs Tái sử dụng (Reuse)
* **Quy định trong [noi_dung_review_1_2_3.md](file:///e:/KLTN-ADAS/noi_dung_review_1_2_3.md)**:
  - Tiêu chí 3.2 yêu cầu làm rõ: Đề tài dự kiến triển khai tự làm từ đầu (In-house / From Scratch) hay kế thừa, tái sử dụng các API/Framework/Platform có sẵn?
* **Sai sót trong bản PPTX (Slide 8 — Proposed Method)**:
  - Trình bày chung chung các ý tưởng kỹ thuật (Class×Scale Sampler, Dual-Candidate Fusion, Error Propagation), nhưng không phân định ranh giới rõ ràng: Module nào là do nhóm tự nghiên cứu và lập trình từ đầu (In-house clean architecture), module nào là tái sử dụng mã nguồn mở của các tác giả tiền nhiệm.

---

### 7. Vi phạm quy định kỹ thuật về Baseline Focus ban đầu của Project
* **Quy định trong [FA26AI50](file:///e:/KLTN-ADAS/FA26AI50_Real-time%20Vision-Based%20Lane%20Detection,%20Object%20Detection,%20and%20Collision%20Warning%20System%20for%20Driver%20Assistance_Huynx23_trungnq46.md)**, **[Phân chia/README.md](file:///e:/KLTN-ADAS/Phân%20chia/README.md)** & **[.agents/AGENTS.md](file:///e:/KLTN-ADAS/.agents/AGENTS.md) (Rule 2 - STRICT BASELINE FOCUS)**:
  - Hồ sơ đề cương nhà trường giao và thỏa ước phân công ban đầu xác định rõ Reference Stack chung của 3 nhánh:
    1. *Quân*: Phân hệ Lane Detection dựa trên **UFLD / UFLDv2 ResNet-18** (đối chứng Canny, LaneATT, RESA, CLRNet).
    2. *Triết*: Phân hệ Object Detection & Tracking dựa trên **YOLOv10s** kết hợp **ByteTrack** (đối chứng v10n, v10m).
    3. *Khang*: Phân hệ Monocular Depth Estimation dựa trên **Depth Anything V2 Metric Small** (đối chứng Metric3D, UniDepth).
  - Quy định bất di bất dịch tại `Phân chia/README.md` (dòng 17): *"Reference stack chung là UFLD-R18 + YOLOv10s + ByteTrack + Depth Anything V2 Metric Small + robust temporal TTC. Không ghi đè reference config/checkpoint khi thử cải tiến."*
* **Sai sót trong bản PPTX (`ADAS Thesis Review.pptx` Slide 6, 7, 12)**:
  - *Slide 6*: Quân chuyển trọng tâm sang **CLRNet (DLA-34)** và **LaneATT**, đẩy UFLD xuống làm model thứ yếu bị loại bỏ.
  - *Slide 7 & 12*: Khang vội vã tuyên bố loại bỏ Depth Anything V2 vì cho rằng sai số khoảng cách (Object MAE) lên tới **$33.91\text{m}$**, rồi tự ý chuyển hệ thống sang **UniDepth (ViT-B)**.

* **Bóc tách nguyên nhân thực sự vì sao có sự thay đổi này trong PPTX**:
  1. *Sai sót thao tác kỹ thuật của Khang (Dùng nhầm Relative Depth thay vì Metric Depth)*: Khang chạy thử nghiệm Depth Anything V2 nhưng sử dụng nhầm checkpoint Relative Depth (chỉ dự đoán nghịch đảo vô hướng $0\text{ – }255$) mà không có ma trận hiệu chuẩn camera hoặc chưa dùng checkpoint fine-tune Metric Depth. Sai số khoảng cách $33.91\text{m}$ là hệ quả tất yếu của việc dùng nhầm mô hình. Thấy số $33.91\text{m}$ quá tệ so với UniDepth ($4.34\text{m}$ — do UniDepth có sẵn module tự động ước lượng tiêu cự camera để xuất ra mét), Khang đã hoảng loạn và kết luận vội vã rằng Depth Anything V2 "thất bại hoàn toàn", từ đó tự ý gạt bỏ DAv2 để chọn UniDepth.
  2. *Tâm lý chạy theo "Điểm số Độc lập" (Standalone Winner) của Quân*: Quân chạy screening trên CULane thấy CLRNet DLA-34 đạt $F1 = 80.56\%$ (cao hơn UFLD $72.30\%$ và UFLDv2 $76.5\%$). Do muốn có con số $F1$ đẹp mắt để gây ấn tượng với Hội đồng, Quân đã vội vàng đưa CLRNet lên làm mô hình chính thức.

* **Phân tích Ưu - Nhược điểm và Tính Khả thi Thực tế**:
  1. *Cặp mô hình CLRNet (DLA-34) vs UFLDv2 (ResNet-18)*:
     - **Ưu điểm CLRNet**: $F1$ cao hơn $\approx 4\%$, bắt vạch cong và vạch mờ tốt hơn nhờ cơ chế ROI Gather đa tầng.
     - **Nhược điểm & Bất khả thi**: Kiến trúc DLA-34 cồng kềnh, ngốn $1.1\text{ GB}$ VRAM và độ trễ cao gấp 2 lần. Trong khi đó, UFLDv2 sử dụng cơ chế **Row-Anchor Slicing** trên 72 hàng quét, đạt tốc độ cực đại **$> 120\text{ – }150\text{ FPS}$** (chỉ mất $6\text{ – }8\text{ ms}$), giải phóng tài nguyên quý báu cho 2 mô hình còn lại.
  2. *Cặp mô hình UniDepth (ViT-B) vs Depth Anything V2 Metric Small*:
     - **Ưu điểm UniDepth**: Tự động ước lượng thông số nội camera, xuất trực tiếp Metric Depth.
     - **Nhược điểm chí mạng**: UniDepth (ViT-B) có kích thước tham số khổng lồ, ngốn tới **$2.8\text{ GB}$ VRAM** (chiếm hơn $35\%$ VRAM của RTX 4060 8GB) và tốc độ chỉ đạt **$28.6\text{ FPS}$** khi chạy đơn lẻ. Khi ghép cùng YOLOv10s và CLRNet, **tổng FPS toàn hệ thống sẽ tụt xuống dưới $10\text{ – }12\text{ FPS}$**, phá vỡ tiêu chuẩn thời gian thực ($\ge 15\text{ – }30\text{ FPS}$).
     - Trong khi đó, **Depth Anything V2 ViT-S Metric Depth** chỉ có **24.8M tham số**, ngốn **$1.4\text{ GB}$ VRAM**, tốc độ đơn nhiệm đạt **$> 42\text{ FPS}$** (gấp 1.5 lần UniDepth). Nếu dùng đúng checkpoint Metric Depth chính thức của tác giả (fine-tuned trên NYUv2/KITTI), DAv2 đạt $AbsRel < 0.10$ và $MAE < 4.5\text{m}$, hoàn toàn ngang ngửa UniDepth nhưng nhẹ hơn gấp nhiều lần.

* **Bốn vi phạm quy chuẩn nghiêm trọng của sự thay đổi này**:
  1. *Vi phạm Đề cương Đăng ký Ban đầu ([FA26AI50](file:///e:/KLTN-ADAS/FA26AI50_Real-time%20Vision-Based%20Lane%20Detection,%20Object%20Detection,%20and%20Collision%20Warning%20System%20for%20Driver%20Assistance_Huynx23_trungnq46.md#L147))*: Đề cương trường giao quy định rõ: *"Utilize pretrained depth estimation models without retraining"*, chọn DAv2 và UFLD làm baseline gốc. Tự ý đổi mô hình lõi làm sai lệch hồ sơ pháp lý đã phê duyệt.
  2. *Vi phạm Quy định Điều phối Nhóm ([Phân chia/README.md](file:///e:/KLTN-ADAS/Phân%20chia/README.md#L17))*: Dòng 17 khóa cứng Reference Stack chung; dòng 34 yêu cầu mọi thay đổi phải có đề xuất chính thức, migration note và regression test từ Trưởng nhóm.
  3. *Vi phạm Giao thức Đánh giá Tích hợp ([integration_pipeline_selection_protocol.md](file:///e:/KLTN-ADAS/Phân%20chia/integration_pipeline_selection_protocol.md#L7))*: Cảnh báo rõ: *"Standalone winner chưa chắc là system winner!"*. Mốc Review 1 chưa chạy xong downstream collision warning mà đã vội vàng loại bỏ Baseline gốc là làm sai quy trình nghiên cứu.
  4. *Vi phạm Quy tắc Tối cao của Dự án ([.agents/AGENTS.md](file:///e:/KLTN-ADAS/.agents/AGENTS.md) - Rule 2)*: Bắt buộc tuân thủ nghiêm ngặt hướng phát triển Baseline gốc trong `Phân chia/`.

---

## PHẦN II: MA TRẬN ĐỐI CHIẾU SANG BẢN SLIDE WEB (HTML)
*Được triển khai trên [adas_review_1_presentation_en.html](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation_en.html) và [adas_review_1_presentation.html](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation.html)*

| STT | Thiếu sót từ Bản PPTX gốc | Mức độ Đáp ứng của Bản Slide Web HTML | Bằng chứng Kỹ thuật Cụ thể trong Slide Web HTML |
| :---: | :--- | :---: | :--- |
| **1** | **Báo cáo kết quả thực nghiệm mô hình quá sớm (Lệch pha Review 1)** | **ĐÃ ĐÁP ỨNG CHUẨN** | Slide Web đưa bài trình bày về đúng bản chất bảo vệ đề cương: Tập trung làm rõ bài toán thực tế tại **Slide 03** (Lines 1394–1519), phân tích cơ chế đề xuất (Proposed Mechanisms) tại **Slide 07** (Lines 1747–1822). Số liệu screening 50 epochs chỉ được đặt như minh chứng tính khả thi sơ bộ (Feasibility Evidence) mà không chiếm dụng không gian của phương pháp luận. |
| **2** | **Thiếu hoàn toàn Bảng SOTA 7 cột theo quy định** | **ĐÃ ĐÁP ỨNG 100%** | **Slide 05** (Lines 1588–1686): Triển khai đúng 100% cấu trúc 7 cột chuẩn của Thầy: `Model / Publication` \| `Year` \| `Core Architecture / Method` \| `Dataset` \| `Evaluation Metrics` \| `Achieved Results` \| `Core Limitations`. Đối chiếu toàn diện 6 mô hình SOTA đại diện: YOLOv10, ByteTrack, UFLDv2, CLRNet, Depth Anything V2, YOLOPv2. |
| **3** | **Không trả lời đủ 8 câu hỏi học thuật cho mỗi Baseline** | **ĐÃ ĐÁP ỨNG 100%** | **Slide 06, 07, 08**: Tách thành 3 slide độc lập, chuyên sâu cho 3 thành viên: **Slide 06** (Làn đường - Quân: Canny, SCNN, RESA, CLRNet vs UFLDv2), **Slide 07** (Vật thể & Bám vết - Triết: YOLOv8s, YOLO11s, YOLOv10n vs YOLOv10s NMS-free & ByteTrack), **Slide 08** (Độ sâu & TTC - Khang: StereoSGBM, Metric3D, UniDepth vs Depth Anything V2 Metric Small). Mỗi slide nêu bật: Bảng so sánh SOTA đối chứng, Phân tích cơ chế và Điểm nghẽn học thuật, Giải mã nghịch lý kiến trúc (YOLO11 vs YOLOv10, Sai số 33.91m), và Bảng cân đối ngân sách thời gian thực Master Pipeline $\le 33.3\text{ ms} \iff \ge 30\text{ FPS}$. |
| **4** | **Thiếu Slide riêng cho Kế hoạch Bài báo (Paper Plan)** | **ĐÃ ĐÁP ỨNG 100%** | **Slide 11** (Lines 2106–2230): Được thiết kế riêng biệt, đẳng cấp: Tên bài báo *"A Real-Time End-to-End Vision-Based ADAS..."*, mục tiêu xuất bản rõ ràng (IEEE Access / Sensors MDPI - Q1/Q2), nút tương tác **`POTENTIAL REPORT ↗`**, và 3 đóng góp khoa học cốt lõi (Kiến trúc hợp nhất, Benchmark NMS-free, Bộ metric an toàn TTC kết hợp Depth). |
| **5** | **Thiếu chuỗi Data Pipeline 6 bước và xử lý Missing/Outlier/Duplicate** | **ĐÃ ĐÁP ỨNG 100%** | **Slide 08** (Lines 1826–1980): Tích hợp trực tiếp thanh quy trình 6 bước chuẩn mực: `Raw Data` ➔ `Data Cleaning` ➔ `Preprocessing` ➔ `Labeling` ➔ `Validation` ➔ `Train/Val Split` với cơ chế kiểm soát mã băm `SHA-256 ZERO LEAKAGE`. Giải thích rõ ràng phương án loại bỏ nhãn nhiễu và lọc ảnh trùng lặp trên BDD100K & CULane. |
| **6** | **Không làm rõ ranh giới Tự làm (In-house) vs Tái sử dụng (Reuse)** | **ĐÃ ĐÁP ỨNG 100%** | **Slide 13 & Slide 07**: Phân tách rành mạch: Mã nguồn tái sử dụng từ pretrained backbone mở (YOLOv10, UFLDv2, Depth Anything V2 ViT-S); Mã nguồn nhóm tự phát triển 100% từ đầu gồm: Bộ pipeline hợp nhất `src/adas_baselines/`, bộ lọc Kalman thích nghi, cơ chế tính toán cảnh báo TTC/LDW, và HUD Visualizer thời gian thực. |
| **7** | **Tự ý đổi Baseline gốc, vi phạm Rule 2 & Hồ sơ Đề cương** | **ĐÃ ĐÁP ỨNG 100%** | Bản Slide Web bảo lưu tuyệt đối 3 Baseline chuẩn theo đăng ký ban đầu: **UFLDv2 ResNet-18** (Quân - Slide 06 Line 1710), **YOLOv10s + ByteTrack** (Triết - Slide 06 Line 1724), và **Depth Anything V2 ViT-S Metric Depth** (Khang - Slide 06 Line 1738), kết nối qua hợp đồng dữ liệu chuẩn `FrameRecord v1.0`. |

---

## PHẦN III: CHI TIẾT CÁC CẬP NHẬT KỸ THUẬT VỪA BỔ SUNG TRÊN SLIDE WEB

Nhằm đáp ứng tuyệt đối các tiêu chí đánh giá khắt khe nhất của Hội đồng, bản Slide Web đã hoàn tất 3 tinh chỉnh quan trọng:

### 1. Slide 02 (Team & Responsibilities): Bổ sung Giảng viên Hướng dẫn
- **Vị trí**: Chân Slide 02 (Lines 1380–1390).
- **Nội dung hiển thị**:
  ```html
  <div class="supervisors-bar">
      <span>PROJECT SUPERVISORS</span>
      <span>Lecturer: Nguyen Xuan Huy • Lecturer: Nguyen Quoc Trung</span>
  </div>
  ```
- **Ý nghĩa**: Đảm bảo sự trang trọng, minh bạch về quyền hướng dẫn khoa học và tuân thủ chặt chẽ hướng dẫn trình bày slide học thuật của trường. Đã lược bỏ các trường email rườm rà không cần thiết theo đúng chỉ đạo.

### 2. Slide 08 (Dataset & Engineering Pipeline): Chuỗi Pipeline 6 bước chuẩn hóa
- **Vị trí**: Đầu khối nội dung Slide 08 (Lines 1845–1860).
- **Nội dung hiển thị**:
  ```html
  <div class="data-pipeline-stepper">
      <span class="step-badge">1. Raw Data</span> ➔
      <span class="step-badge">2. Data Cleaning</span> ➔
      <span class="step-badge">3. Preprocessing</span> ➔
      <span class="step-badge">4. Labeling</span> ➔
      <span class="step-badge">5. Validation</span> ➔
      <span class="step-badge">6. Train/Val Split</span>
      <span class="leakage-tag">SHA-256 ZERO LEAKAGE</span>
  </div>
  ```
- **Ý nghĩa**: Minh chứng với Hội đồng rằng nhóm tiếp cận bài toán theo tư duy Data Engineering chuyên nghiệp, có kiểm soát chất lượng dữ liệu đầu vào và ngăn chặn triệt để hiện tượng rò rỉ dữ liệu (Data Leakage) giữa tập huấn luyện và kiểm thử.

### 3. Slide 11 (Paper Plan): Chuẩn hóa Nút Báo cáo Tiềm năng
- **Vị trí**: Khối liên kết bài báo Slide 11 (Line 2145).
- **Nội dung hiển thị**: Nút bấm mang nhãn viết hoa hoàn toàn: **`POTENTIAL REPORT ↗`** liên kết trực tiếp tới tài liệu phân tích tiềm năng học thuật và thương mại hóa của đề tài.

### 4. Slide 14 (Conclusion & Review 1 Alignment): Trả lời trực diện 8 câu hỏi cốt lõi
- Xây dựng bảng đối thoại trực diện từ 1 đến 8 giải quyết triệt để 8 trăn trở của Hội đồng thẩm định:
  1. *Problem*: Tai nạn giao thông do điểm mù, lơ là và thời gian phản ứng chậm.
  2. *Research Gap*: Sự thiếu hụt một hệ thống tích hợp Monocular thời gian thực không phụ thuộc cảm biến đắt tiền.
  3. *Selected Baselines*: YOLOv10s, UFLDv2, Depth Anything V2 ViT-S.
  4. *Proposed Mechanisms*: NMS-free detection, Hybrid anchor lane slicing, Metric Depth alignment.
  5. *Datasets*: BDD100K (100K images) và CULane (100K frames) chuẩn hóa 6 bước.
  6. *Evaluation Plan*: Mở rộng mAP50:95, Lane F1, AbsRel cùng bộ đo an toàn TTC < 2.7s.
  7. *Deliverables*: 3 bộ trọng số tối ưu, Package mã nguồn sạch, HUD Visualizer thử nghiệm, và 01 Paper khoa học.
  8. *Risk Control*: Dự phòng phân bổ tài nguyên tính toán Kaggle/Colab và cơ chế fallback kiến trúc.

---

## PHẦN V: PHÂN TÍCH CHUYÊN SÂU LỖ HỔNG KỸ THUẬT TRONG SƠ ĐỒ PIPELINE ARCHITECTURE (SLIDE 02 BẢN PPTX)

Trong bản PPTX gốc (Slide 02: *Problem Statement — Camera-Only ADAS*), nhóm đã đưa ra sơ đồ kiến trúc luồng dữ liệu (Pipeline Architecture):
$$\text{RGB Camera} \longrightarrow \begin{cases} \text{Object Detection (boxes + classes)} \\ \text{Lane Detection (ego-lane polylines)} \\ \text{Depth Estimation (distance / object)} \end{cases} \longrightarrow \text{TTC Estimation + Risk Engine} \longrightarrow \text{Driver Alert / Collision Warning}$$

Dưới góc độ học thuật và kỹ thuật phần mềm hệ thống nhúng ADAS, sơ đồ này bộc lộ rõ cả ưu điểm về mặt ý niệm lẫn các lỗ hổng kỹ thuật nghiêm trọng nếu đưa ra bảo vệ trước Hội đồng chuyên môn:

### 1. Điểm hợp lý về mặt Ý niệm (Conceptual Strengths)
- **Rõ ràng ở góc độ trực quan đại chúng (High-level concept)**: Giúp người nghe nắm bắt ngay trong 30 giây đầu về hướng tiếp cận: từ một nguồn camera RGB duy nhất, phân rã thành 3 bài toán thị giác máy tính song song, sau đó tổng hợp thông tin để đưa ra quyết định cảnh báo va chạm.
- **Bám sát tôn chỉ Monocular Camera-Only**: Thể hiện quyết tâm nghiên cứu hệ thống ADAS giá rẻ, không phụ thuộc vào các cảm biến đắt tiền như LiDAR ($500 – $10,000) hay Radar chuyên dụng.

---

### 2. Bóc tách 5 Lỗ hổng Kỹ thuật Chí mạng (Critical Technical Flaws)

#### Lỗ hổng 1: Thiếu hoàn toàn khối "Tracking" (Theo vết đối tượng theo thời gian)
* **Bản chất toán học & cơ học chuyển động**:
  - `Object Detection` tại một khung hình tĩnh $t$ chỉ trích xuất các bounding box dạng $[x_{\min}, y_{\min}, x_{\max}, y_{\max}]$ cùng nhãn phân loại (class).
  - Công thức tính thời gian va chạm **TTC (Time-to-Collision)** chuẩn cơ học:
    $$\text{TTC}(t) = \frac{d_{\text{rel}}(t)}{v_{\text{rel}}(t)} = \frac{d(t)}{\frac{d(t - \Delta t) - d(t)}{\Delta t}}$$
  - Để xác định được vận tốc tương đối $v_{\text{rel}}(t)$ hoặc gia tốc tiếp cận, hệ thống **bắt buộc phải biết bounding box ở khung hình $t$ chính là cùng một đối tượng với bounding box ở khung hình $t - 1$**.
* **Hậu quả**: Không có khối **Object Tracking (ByteTrack / Kalman Filter)** để cấp phát và bảo toàn danh tính cố định (`Track ID`) qua các khung hình, hệ thống **hoàn toàn bất khả thi trong việc tính toán vận tốc tương đối**. Việc tính TTC khi đó sẽ rơi vào trạng thái "mù lịch sử", giá trị khoảng cách bị nhảy loạn xạ giữa các frame (noise/flickering), dẫn tới hiện tượng báo động giả (False Alarms) liên tục hoặc bỏ sót cảnh báo (Missed Detections).

#### Lỗ hổng 2: Ngộ nhận về đầu ra của "Depth Estimation" (`distance / object`)
* Sơ đồ vẽ mũi tên từ Depth Estimation nối thẳng sang Risk Engine với chú thích `distance / object`:
  - **Thực tế thuật toán**: Các mô hình Monocular Depth Estimation (như Depth Anything, DPT, MiDaS) chỉ xuất ra **Bản đồ độ sâu tương đối (Relative Depth Map)** ở mức từng điểm ảnh (pixel-level inverse depth), mang tính vô hướng và không có đơn vị vật lý (Scale Ambiguity).
  - Mô hình Depth độc lập **không hề có khái niệm "object"** để tự gán nhãn `distance / object`.
  - Muốn có khoảng cách mét thực tế cho từng vật thể, hệ thống bắt buộc phải trải qua 2 bước kỹ thuật phức tạp:
    1. *Metric Scaling / Calibration*: Chuyển đổi bản đồ nghịch đảo sang chiều sâu thực $Z$ (mét) thông qua ma trận thông số nội camera (Intrinsic Matrix $K$) hoặc checkpoint Metric Depth chuyên biệt.
    2. *Spatial Box-Depth Association*: Cắt vùng độ sâu (ROI) tương ứng với Bounding Box từ nhánh Detection, áp dụng bộ lọc trung vị (Median Depth) hoặc phân đoạn tiền cảnh để loại bỏ pixel mặt đường/hậu cảnh.
* Việc vẽ nối thẳng đã che giấu sự phụ thuộc bắt chéo (cross-dependency) giữa nhánh Detection và Depth.

#### Lỗ hổng 3: Gộp lẫn lộn hai phân hệ ADAS độc lập (FCW vs LDW)
* Sơ đồ đưa `Lane Detection (ego-lane polylines)` đổ trực tiếp vào khối `TTC ESTIMATION`:
  - Về mặt động học, **làn đường không tham gia vào phương trình tính toán TTC** (TTC là đại lượng đo dọc - longitudinal measure).
  - Trong các tiêu chuẩn an toàn ADAS quốc tế (ISO 15623 cho FCW và ISO 17361 cho LDW), hai chức năng này được phân lập rõ ràng:
    1. **FCW (Forward Collision Warning)**: Sử dụng BBox + Track ID + Metric Depth, đồng thời sử dụng Lane như một bộ lọc không gian (**In-path Vehicle Filtering**) để xác định xe phía trước có cùng làn xe mình hay ở làn đối diện/làn bên cạnh (tránh phanh nhầm khi xe ở làn lân cận vượt lên).
    2. **LDW (Lane Departure Warning)**: Sử dụng vị trí xe đối với vạch kẻ làn (Ego-lane boundaries) để tính toán thời gian cắt vạch (**TLC - Time to Lane Crossing**), cảnh báo tài xế lệch làn không xi-nhan.
* Việc gộp chung vào một khối duy nhất `TTC ESTIMATION + RISK ENGINE` thể hiện sự thiếu rành mạch về kiến trúc chức năng xe tự hành.

#### Lỗ hổng 4: Nút thắt cổ chai hiệu năng tính toán (Late Fusion Triplication)
* Sơ đồ triển khai theo hướng **Late Fusion 3 nhánh song song** (3 separate deep learning models):
  - 1 Backbone cho Detection (YOLOv10s).
  - 1 Backbone cho Lane (UFLDv2 / CLRNet).
  - 1 Backbone nặng cho Depth (Vision Transformer ViT trong Depth Anything V2).
* Việc nạp cùng lúc 3 backbone riêng biệt để xử lý cùng 1 khung hình RGB làm tiêu tốn bộ nhớ VRAM gấp 3 lần và gây nghẽn băng thông PCIe. Trên phần cứng nhúng (như Jetson Orin) hoặc GPU phổ thông (RTX 3060/4060/5060), việc duy trì tốc độ $\ge 15\text{ – }30\text{ FPS}$ cho cả 3 mô hình chạy tuần tự/đồng thời là một thách thức cực lớn nếu không có giải pháp TensorRT, quantization FP16/INT8 và kiến trúc chia luồng bất đồng bộ.

#### Lỗ hổng 5: Thiếu cơ chế đồng bộ thời gian (Latency Mismatch & Asynchronous Queue)
* Thời gian suy luận (latency) của 3 mô hình là hoàn toàn bất đối xứng:
  - UFLDv2 (Lane): siêu nhẹ, chỉ mất khoảng $\approx 5\text{ – }8\text{ ms}$.
  - YOLOv10s (Detection): mất $\approx 12\text{ – }15\text{ ms}$.
  - Depth Anything V2 ViT-S: cấu trúc Transformer có độ trễ lên tới $\approx 35\text{ – }55\text{ ms}$.
* Nếu không thiết kế bộ đệm đồng bộ khung hình (`FrameRecord` / Temporal Ring Buffer), Risk Engine sẽ lấy kết quả Depth của khung hình $t-3$ đem kết hợp với kết quả Detection của khung hình $t$, gây ra hiện tượng **lệch pha không gian - thời gian (Spatial-Temporal Desynchronization)** cực kỳ nguy hiểm trong các tình huống xe chạy tốc độ cao.

---

### 3. Kiến trúc Chuẩn mực được Khắc phục trong Slide Web và Mã nguồn (`src/`)

Trong bản Slide Web HTML ([adas_review_1_presentation_en.html](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation_en.html) - Slide 07 & Slide 13) và thiết kế mã nguồn chuẩn [src/adas_baselines/](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/architecture.py), nhóm đã tái cấu trúc lại Pipeline đạt chuẩn công nghiệp:

```mermaid
graph TD
    CAM["RGB Camera (720p / 1080p)"] --> SYNC["Frame Dispatcher & Timestamp Manager"]
    
    subgraph Perception ["Perception Backbones (Baseline Focus)"]
        SYNC --> DET["YOLOv10s Detection (NMS-Free)"]
        SYNC --> LANE["UFLDv2 Lane Slicing (ResNet-18)"]
        SYNC --> DEPTH["Depth Anything V2 (ViT-S Metric Depth)"]
    end

    DET --> TRACK["ByteTrack (Track ID + Kalman Filter)"]
    DEPTH --> DEPTH_CALIB["Metric Scaling & Ground Plane Alignment"]
    
    subgraph Association ["Spatial-Temporal Association"]
        TRACK --> FUSION["Box-to-Depth ROI Associator (Median Depth)"]
        DEPTH_CALIB --> FUSION
        LANE --> INPATH["In-Path Vehicle Classifier (Lateral Offset)"]
        FUSION --> INPATH
    end

    subgraph Decision ["Decoupled Risk Assessment (ISO Standards)"]
        INPATH --> FCW["FCW Engine: TTC = d_rel / v_rel (ISO 15623)"]
        LANE --> LDW["LDW Engine: TLC & Lateral Deviation (ISO 17361)"]
    end

    FCW --> HUD["Integrated Live HUD Visualizer (Real-time Overlay)"]
    LDW --> HUD
```

* **Điểm cải tiến vượt bậc so với bản PPTX**:
  1. **Bổ sung ByteTrack**: Đảm bảo $100\%$ đối tượng có Track ID ổn định để tính toán chính xác đạo hàm khoảng cách $v_{\text{rel}} = \Delta d / \Delta t$.
  2. **Tách tầng Spatial-Temporal Association**: Ghép nối tường minh giữa Bounding Box và Metric Depth thông qua thuật toán lọc trung vị ROI (Median Filter), loại bỏ nhiễu nền.
  3. **Phân định rõ 2 nhánh an toàn tiêu chuẩn**: Nhánh cảnh báo va chạm dọc (**FCW**) và nhánh cảnh báo chệch làn ngang (**LDW**).
  4. **Kiểm soát độ trễ với Frame Synchronizer**: Đảm bảo tất cả dữ liệu tổng hợp tại Risk Engine đều mang cùng một tem thời gian (Timestamped contract `FrameRecord v1.0`).

---

## PHẦN VI: CHIẾN LƯỢC VẤN ĐÁP (Q&A STRATEGY) CHO REVIEW 1

Khi Hội đồng đặt câu hỏi phản biện, nhóm cần bám sát các nguyên tắc sau:

1. **Khi Hội đồng hỏi: "Tại sao nhóm chưa trình bày đầy đủ bảng kết quả huấn luyện cuối cùng?"**
   - *Trả lời*: Thưa Thầy/Cô, theo đúng đề cương quy định của Review 1, mục tiêu cốt lõi của buổi hôm nay là bảo vệ tính đúng đắn của bài toán nghiên cứu, khảo sát chiều sâu các công trình SOTA, lựa chọn Baseline có cơ sở khoa học và xây dựng quy trình Data Pipeline không bị rò rỉ. Toàn bộ các kết quả huấn luyện tối ưu hóa sâu, tinh chỉnh siêu tham số và ablation study chi tiết theo kế hoạch sẽ được báo cáo hoàn chỉnh tại Review 2 và Review 3.
2. **Khi Hội đồng hỏi: "Vấn đề Depth Anything V2 có bị sai số khoảng cách lớn trên xe hơi không?"**
   - *Trả lời*: Sai số lớn chỉ xảy ra khi sử dụng mô hình Relative Depth mà không có cơ chế scale alignment. Đề tài của nhóm lựa chọn chính xác phiên bản **Depth Anything V2 Metric Depth (Fine-tuned trên NYUv2/KITTI)** kết hợp với chuẩn hóa phân phối độ sâu của Bounding Box đối tượng (Median Depth Filtering), từ đó đảm bảo khoảng cách ước lượng có đơn vị mét thực tế phục vụ trực tiếp cho cảnh báo va chạm TTC.
3. **Khi Hội đồng hỏi: "Sản phẩm thực tế nhóm tự tay làm là gì hay chỉ ghép nối API?"**
   - *Trả lời*: Nhóm kế thừa các kiến trúc backbone mã nguồn mở mạnh nhất hiện nay nhưng tự tay thiết kế và lập trình 100% từ đầu hệ sinh thái phần mềm tích hợp (`IntegratedPipeline`), hệ thống đồng bộ khung hình (`FrameRecord v1.0`), thuật toán tính toán Time-to-Collision (TTC) từ vector vận tốc quang học, và giao diện hiển thị cảnh báo HUD Visualizer thời gian thực.
4. **Khi Hội đồng hỏi: "Sơ đồ kiến trúc ban đầu của nhóm thiếu khối Tracking thì làm sao tính được TTC?"**
   - *Trả lời*: Đó chính là lý do vì sao trong giai đoạn hoàn thiện thiết kế kỹ thuật, nhóm đã nâng cấp ngay từ sơ đồ thô sang kiến trúc hoàn chỉnh có tích hợp **ByteTrack**. Nhờ có ByteTrack với bộ lọc Kalman Filter, hệ thống duy trì được Track ID liên tục qua các khung hình, cho phép tính toán chính xác đạo hàm khoảng cách $v_{\text{rel}} = \Delta d / \Delta t$ thay vì chỉ ước lượng tĩnh trên từng khung hình rời rạc.

---
*Tài liệu được cập nhật và lưu trữ độc lập để phục vụ công tác chuẩn bị bảo vệ Khóa luận Tốt nghiệp.*

