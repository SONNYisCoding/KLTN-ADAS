# Walkthrough: Hoàn tất Biên soạn Toàn văn Nội dung Slide Báo cáo Review 1 Khóa luận Tốt nghiệp (KLTN-ADAS)

## 1. Tóm tắt Nội dung Thực hiện
Đã khởi tạo và hoàn thiện trọn vẹn tệp tài liệu tham chiếu học thuật [NOI_DUNG_SLIDE_REVIEW_1_CAPSTONE_PROJECT.md](file:///e:/KLTN-ADAS/reference/NOI_DUNG_SLIDE_REVIEW_1_CAPSTONE_PROJECT.md) bám sát $100\%$ cấu trúc 14 slide yêu cầu trong [Slide Review Capstone Project.md](file:///e:/KLTN-ADAS/Slide%20Review%20Capstone%20Project.md) và thông tin đề cương [FA26AI50_...md](file:///e:/KLTN-ADAS/reference/FA26AI50_Real-time%20Vision-Based%20Lane%20Detection,%20Object%20Detection,%20and%20Collision%20Warning%20System%20for%20Driver%20Assistance_Huynx23_trungnq46.md):

1. **Thông tin Đề tài & Phân công Thành viên (Slide 1 & 2)**:
   - Mã FA26AI50, GVHD: Thầy Nguyễn Xuân Huy & Thầy Nguyễn Quốc Trung.
   - Leader: Nguyễn Trần Minh Quân (SE194342) - Phân hệ Lane Detection & Core Pipeline.
   - Member: Nguyễn Minh Triết (SE194257) - Phân hệ Object Detection & Tracking (BDD100K 10 classes, YOLOv10, ByteTrack).
   - Member: Đỗ Khang (SE196305) - Phân hệ Monocular Metric Depth & Time-to-Collision (TTC).
2. **Problem Statement (Slide 3)**:
   - Làm rõ luồng $\text{Input (1x Monocular RGB)} \rightarrow \text{AI Pipeline (IntegratedPipeline)} \rightarrow \text{Output (HUD & FCW Alerts)}$.
3. **Research Questions & Research Gap (Slide 4)**:
   - 1 Main RQ và 3 Sub RQs chi tiết cho từng thành viên; làm rõ 3 Research Gaps định lượng.
4. **Related Work & SOTA (Slide 5)**:
   - Bảng so sánh học thuật 7 cột chuẩn mực (YOLOv10, ByteTrack, UFLDv2, CLRNet, Depth Anything V2, YOLOPv2).
5. **Baseline Models (Slide 6 — Viết riêng biệt 3 người)**:
   - Quân: Canny-Hough classical vs SCNN/UFLDv1.
   - Triết: YOLOv8s NMS-based vs YOLOv10n Nano.
   - Khang: StereoSGBM vs Depth Anything V1 relative depth.
6. **Proposed Method (Slide 7 — Viết riêng biệt 3 người)**:
   - Quân: UFLDv2 Row-based anchor classification.
   - Triết: YOLOv10s NMS-free Dual Label Assignment + ByteTrack.
   - Khang: Depth Anything V2 ViT-S Metric Depth + 4 công thức TTC và cảnh báo FCW 3 cấp độ.
   - Core: Khung tích hợp `IntegratedPipeline` và Data Contracts v1.0.
7. **Dataset & Data Engineering (Slide 8 — Viết riêng biệt 3 người)**:
   - Quân: CULane (133k frames, 9 scenarios, Line IoU).
   - Triết: BDD100K 10 classes (80k ảnh, `validate_disjoint_manifests` chống 100% Data Leakage, Focal Loss).
   - Khang: KITTI LiDAR projection & CARLA optical simulation.
8. **Evaluation Strategy (Slide 9 — Viết riêng biệt 3 người)**:
   - Bộ độ đo khoa học: F1-score/Accuracy (Quân), mAP/p95 Latency/FPS/MOTA (Triết), AbsRel/RMSE/TTC error (Khang).
   - Kế hoạch Ablation Study (TR-10 tuning ByteTrack, UFLDv2 backbone, TTC smoothing) và Phân tích lỗi (Error Analysis).
9. **Project Plan & Gantt Chart (Slide 10)**:
   - Lộ trình 4 giai đoạn chi tiết từ 09/2026 đến 03/2027.
10. **Paper Plan (Slide 11)**:
    - Bài báo khoa học dự kiến hướng tới IEEE Access / Sensors MDPI.
11. **Risks, Challenges & Mitigation (Slide 12)**:
    - Bảng ma trận quản lý 5 rủi ro cốt lõi và giải pháp kỹ thuật triệt để.
12. **Expected Outcomes (Slide 13)** & **Conclusion (Slide 14)**:
    - Tổng kết 5 nhóm sản phẩm bàn giao và trả lời trọn vẹn 8 câu hỏi cốt lõi của Hội đồng.

## 2. Cập nhật Hiệu chỉnh Chuyên sâu & Tính Trung thực Thực nghiệm
- **Định vị Học thuật 2 Baseline của Triết (Mục 5.2)**: Khảo sát sàng lọc 3 quy mô (Nano, Small, Medium), loại bỏ Medium do độ trễ cao; định nghĩa chuẩn xác vai trò của YOLOv8s (Standard NMS Benchmark) và YOLOv10n (Lower-bound Complexity Benchmark).
- **Phân định Minh bạch Số liệu Thực nghiệm (Mục 6.2)**: Cập nhật đúng $100\%$ kết quả thực tế đo đạc từ đợt Screening 50 epochs ($mAP_{50} = 52.87\%$, $mAP_{50-95} = 31.41\%$, Detector Latency $7.15\text{ ms}$, ByteTrack Pipeline $72.2\text{ FPS}$, $\text{p95 Latency} = 15.38\text{ ms}$) và tách riêng mục tiêu kỳ vọng 100 epochs ($mAP_{50} \ge 58 \sim 60\%$).
- **Bổ sung Phân tích Khoa học Chuyên sâu vào Báo cáo Tham số**: Bổ sung cơ chế *Dual Label Assignment* (One-to-Many vs One-to-One) và sơ đồ ASCII vào Mục 2.2 của [BAO_CAO_PHAN_TICH_THAM_SO_YOLOV10_ADAS.md](file:///e:/KLTN-ADAS/reference/BAO_CAO_PHAN_TICH_THAM_SO_YOLOV10_ADAS.md).
- **Hoàn thiện Cấu trúc 4 Phần Toàn diện** trong [NOI_DUNG_SLIDE_REVIEW_1_CAPSTONE_PROJECT.md](file:///e:/KLTN-ADAS/reference/NOI_DUNG_SLIDE_REVIEW_1_CAPSTONE_PROJECT.md):
  + **Phần 1: Speaker Notes**: Giữ nguyên toàn bộ diễn giải chi tiết, phân tích toán học, lập luận kỹ thuật cho người thuyết trình.
  + **Phần 2: Slide Display Content**: 14 slide tinh gọn, tối giản chữ (minimal text), tập trung từ khóa cốt lõi, bảng số liệu và sơ đồ luồng trực quan cho màn hình chiếu.
  + **Phần 3: Hướng dẫn Sử dụng Slide Interactive Web**: Cung cấp cẩm nang phím tắt (`←/→`, `Space`, `N`, `O`, `F`, `Esc`), thao tác cảm ứng và tính độc lập Zero-dependency của [adas_review_1_presentation.html](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation.html).
  + **Phần 4: Rà soát & Đối chiếu Tiêu chí Review 1**: Đối chiếu toàn diện $100\%$ với Khung hướng dẫn 14 slide và 4 nhóm tiêu chí của Hội đồng (Thầy Nguyễn Trọng Tài & Thầy Lê Phú Nguyên).
- **Lưu trữ Đối chiếu Tiêu chí Review 1**: Ghi nhận toàn bộ nội dung đối chiếu 14 slide và 4 nhóm tiêu chí của Hội đồng vào [noi_dung_review_1_2_3.md](file:///e:/KLTN-ADAS/noi_dung_review_1_2_3.md).
- **Chuẩn hóa Dự toán Chi phí & Khắc phục Phantom Braking**:
  + Hiệu chỉnh tổng chi phí phần cứng biên (BOM) về ngưỡng thực tế **$< \$800$** (bao gồm 01 Camera RGB đơn $< \$100$ và máy tính AI nhúng NVIDIA Jetson Orin Nano).
  + Bổ sung cơ sở khoa học về việc tận dụng **Ngữ nghĩa Hình ảnh (Vision Semantics)** của Camera để triệt tiêu hiện tượng cảnh báo giả & phanh gấp (**Phantom Braking**) do radar truyền thống bị tán xạ bởi nắp cống kim loại hoặc khe co giãn mố cầu.

- **Thiết kế Giao diện Biểu đồ Gantt Chart Đồ họa Chuyên nghiệp (Slide 10)**:
  + Chuyển đổi toàn bộ mốc thời gian đề tài về Học kỳ FA26 (**09/2026 – 12/2026**, mốc bảo vệ chính thức **Tháng 12/2026**).
  + Tách biệt rõ 4 cột mốc đánh giá chính thức trên **Thanh Cột Mốc Đỉnh Biểu Đồ (Milestone Track)**: 🚩 **Review 1 (25/09)**, 🚩 **Review 2 (10/2026)**, 🚩 **Review 3 (11/2026)**, 🏆 **BẢO VỆ CHÍNH THỨC (12/2026)**.
- **Nâng cấp Hệ thống Speaker Notes 2 Tầng Chuyên sâu (Phím N)**:
  + Tầng 1 — `🗣️ KỊCH BẢN NÓI`: Kịch bản thuyết trình cô đọng, lưu loát (~1 phút/slide) cho người thuyết trình trình bày trước Hội đồng.
  + Tầng 2 — `🔬 GIẢNG GIẢI CHI TIẾT & CƠ SỞ KỸ THUẬT`: Hệ thống hóa toàn bộ lý thuyết, bản chất toán học ($F_1$, $\text{AbsRel}$, $\text{TTC} = \frac{Z}{v_z}$, $\mathcal{M} = s^\alpha \cdot \text{IoU}^\beta$), nguyên lý cơ học quang học (chiếu 3D $\rightarrow$ 2D, Phantom Braking Radar mmWave do tán xạ nắp cống/gờ cầu), và cơ sở thực nghiệm định lượng từ repository để người mới/người cũ tra cứu tức thì khi bảo vệ.
  + Loại bỏ hoàn toàn các phỏng đoán câu hỏi xoáy không cần thiết, tập trung $100\%$ vào cơ sở khoa học kỹ thuật thực tế và giữ nguyên giao diện hiển thị tối giản của Slide.
- **Tối ưu Kích thước Chữ Trình chiếu Máy chiếu (Projector Optimization)**:
  + Khởi tạo bản sao lưu an toàn [adas_review_1_presentation_backup.html](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation_backup.html).
  + Tăng cỡ chữ mô tả chi tiết từ `12.5px` lên `14.5px`, nâng độ sáng màu chữ `#cbd5e1`.
  + Tăng cỡ chữ tiêu đề mục (`15px` font-mono bold), cỡ chữ thẻ Badge (`12.5px`), và nhãn chỉ số phụ (`11.5px`).
  + Mở rộng khoảng cách thẻ (`gap: 11px`, `padding: 18px 22px`) tạo độ tương phản cao và dễ đọc từ cự ly xa $3 - 5\text{m}$.
  + **Tái cấu trúc Slide 11 (Paper Plan)**: Triệt tiêu hoàn toàn khoảng trống thừa ở giữa các card; bổ sung tiêu đề phụ in đậm, thẻ Badge định danh (`ARCHITECTURE`, `NMS-FREE BENCHMARK`, `METRIC TTC`) và hộp chỉ số đo đạc dưới đáy card.
  + **Đồng bộ Slide 14 (Conclusion)**: Tăng kích thước chữ danh sách 8 câu hỏi cốt lõi lên `15px`, nâng độ tương phản và chuẩn hóa ngân sách phần cứng biên $< \$800$.
- **Nhân bản & Chuyển ngữ Phiên bản Tiếng Anh (English Slide Version)**:
  + Khởi tạo tệp độc lập [adas_review_1_presentation_en.html](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation_en.html).
  + Toàn bộ nội dung hiển thị trên 15 slides (tiêu đề, thẻ card, bullet points, bảng số liệu, luồng AI pipeline, biểu đồ Gantt) được chuyển sang tiếng Anh học thuật chuẩn mực theo phong cách IEEE/Scopus.
  + Đồng bộ chuẩn xác $100\%$ bố cục Biểu đồ Gantt Chart Slide 10 (gồm 7 hàng nhiệm vụ phân kỳ + 1 thanh cột mốc hội đồng trên cùng) khớp hoàn toàn với bản gốc tiếng Việt.
  + Sửa triệt để lỗi hiển thị công thức LaTeX MathJax trên Slide 06, Slide 09 (Bảng độ đo $\text{F}_1$, $\text{mAP}$, $\text{AbsRel}$, $T_{\text{total}}$) và Slide 11 ($p95\text{ Latency}$, $TTC = \frac{Z}{v_z}$).
  + Chuẩn hóa bố cục Bảng Đánh giá Slide 09 trên cả hai bản Tiếng Việt và Tiếng Anh: cố định tỉ lệ cột (`22% - 28% - 18% - 32%`), thêm `white-space: nowrap` cho cột thành viên/phân hệ để triệt tiêu việc xuống dòng cụt, căn giữa cột công thức toán học và tối ưu khoảng đệm hàng giúp các card Ablation & Error Analysis bên dưới hiển thị trọn vẹn $100\%$ không bị tràn/cắt xén.
  + **Tối ưu Kích thước Chữ & Giao diện Bảng Quản trị Rủi ro Slide 12**: Tăng cỡ chữ chi tiết lên `14.5px` ~ `15px`, nâng padding hàng lên `13px 18px`, làm nổi bật tên 5 rủi ro kỹ thuật bằng màu trắng sáng (`font-weight: 700`, `color: #ffffff`), đóng gói bảng trong thẻ Card viền neon sang trọng, lấp đầy không gian màn chiếu cân đối và đồng bộ hoàn toàn với các slide khác trên cả hai bản Tiếng Việt & Tiếng Anh.
  + **Biên soạn & Thiết kế Báo cáo Phân tích Tính Học thuật & Tiềm năng Thị trường (Academic & Commercial Analysis Report)**:
    * Khởi tạo tệp tham chiếu chuyên sâu [PHAN_TICH_TINH_HOC_THUAT_VA_TIEM_NANG_THUONG_MAI_KLTN_ADAS.md](file:///e:/KLTN-ADAS/reference/PHAN_TICH_TINH_HOC_THUAT_VA_TIEM_NANG_THUONG_MAI_KLTN_ADAS.md) và ấn bản Web báo cáo độc lập [PHAN_TICH_TINH_HOC_THUAT_VA_TIEM_NANG_THUONG_MAI_KLTN_ADAS.html](file:///e:/KLTN-ADAS/reference/PHAN_TICH_TINH_HOC_THUAT_VA_TIEM_NANG_THUONG_MAI_KLTN_ADAS.html) với giao diện HUD Dark Theme, tích hợp render công thức KaTeX, bảng đối sánh và 11 bài báo khoa học quốc tế đỉnh cao (CVPR, ECCV, TPAMI, IEEE Access, Sensors MDPI, ISO 15623).
    * **Gán Liên kết Nội bộ Tương tác (Internal Anchor Links)**: Toàn bộ tên tác giả, công trình và tiêu chuẩn kỹ thuật trong Bảng đối chiếu học thuật và các mục phân tích đều được gắn thẻ liên kết nội bộ (`#ref-1` đến `#ref-11`) với hiệu ứng cuộn mượt (smooth scrolling), viền phát sáng và đổi màu nền khi nhảy tới trích dẫn trong danh mục Mục 05.
    * Làm rõ 3 làn sóng công nghệ ADAS, 3 đóng góp học thuật tiên phong, tiềm năng thương mại hóa Retrofit AI Dashcam $< \$800$, giải quyết Phantom Braking của Radar mmWave.
    * Nhúng đường dẫn tra cứu trực quan trực tiếp vào phần cuối Speaker Notes của Slide 11 trên cả hai bản Tiếng Việt và Tiếng Anh (`adas_review_1_presentation.html` & `adas_review_1_presentation_en.html`).
    * **Tích hợp Nút Truy cập Trực tiếp Báo cáo Tiềm năng (Slide 11 — POTENTIAL REPORT ↗)**: Thay thế thẻ nhãn tĩnh `TARGET: SCOPUS / ISI` ở góc trên card `PROPOSED RESEARCH PAPER` thành nút bấm tương tác phát sáng màu tím neon **`POTENTIAL REPORT ↗`** (`.badge-potential-report`), liên kết trực tiếp một chạm đến [adas_PHAN_TICH_TINH_HOC_THUAT_VA_TIEM_NANG_THUONG_MAI_KLTN_ADAS.html](file:///e:/KLTN-ADAS/reference/adas_PHAN_TICH_TINH_HOC_THUAT_VA_TIEM_NANG_THUONG_MAI_KLTN_ADAS.html) để người thuyết trình mở ngay ấn bản báo cáo chuyên sâu khi Hội đồng cần xem xét chi tiết.
    * **Bổ sung Thanh Giảng viên Hướng dẫn tại Chân Slide 02 (Team & Roles)**: Thiết kế thanh Card chân trang hiển thị đầy đủ thông tin Thầy Nguyễn Xuân Huy (`huynx23@fe.edu.vn`) và Thầy Nguyễn Quốc Trung (`trungnq46@fe.edu.vn`) đồng bộ theo đúng hướng dẫn Mục 1 của Thầy tại [Slide Review Capstone Project.md](file:///e:/KLTN-ADAS/Slide%20Review%20Capstone%20Project.md).
    * **Bổ sung Thanh Luồng Chuẩn 6 Bước tại Chân Slide 08 (Dataset & Data Engineering)**: Tích hợp thanh điều phối dữ liệu mini trực quan: `1. Raw Data ➔ 2. Data Cleaning ➔ 3. Preprocessing ➔ 4. Labeling ➔ 5. Validation ➔ 6. Train/Val Split` kèm nhãn bảo chứng `SHA-256 ZERO LEAKAGE`, đáp ứng $100\%$ quy định về Data Pipeline trong hướng dẫn Review 1.
  + **Tích hợp Thẻ Minh chứng Khoa học & Nguồn Dữ liệu (Clickable Evidence Badges - Slide 7 & 8)**:
    * **Slide 7 (Proposed Method)**: Gắn trực tiếp các thẻ Badge phát sáng tương tác mở bài báo gốc: `[📄 IEEE TPAMI 2022]` cho UFLDv2 (Quân); `[📄 YOLOv10 (2024)]` & `[📄 ByteTrack (ECCV)]` (Triết); `[📄 Depth Anything V2]` & `[📋 ISO 15623]` (Khang).
    * **Slide 8 (Dataset & Data Pipeline)**: Gắn các thẻ Badge liên kết cổng dữ liệu chính thức và bài báo công bố: `[📦 CULane Portal]` & `[📄 CVPR 2018]` (Quân); `[📦 BDD100K Portal]` & `[📄 CVPR 2020]` (Triết); `[📦 KITTI Benchmark]` & `[🌐 CARLA Simulator]` (Khang).
    * **Đồng bộ Mục Trích dẫn Chuẩn IEEE trong Speaker Notes (Phím N)**: Bổ sung riêng mục `📚 MINH CHỨNG HỌC THUẬT & TRÍCH DẪN CHUẨN IEEE` (đầy đủ tác giả, tên bài báo, hội nghị/tạp chí TPAMI/CVPR/ECCV/CoRL, năm, DOI, link arXiv/ISO/Portal) vào ghi chú Slide 7 và Slide 8 để người thuyết trình tra cứu tức thì khi Hội đồng chất vấn.
    * Đồng bộ trọn vẹn trên cả 2 bản [adas_review_1_presentation.html](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation.html) và [adas_review_1_presentation_en.html](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation_en.html).
  + Bảo lưu nguyên vẹn $100\%$ hệ thống ghi chú Speaker Notes tiếng Việt (Phím N) để người thuyết trình tra cứu nhanh chóng, cùng cơ chế điều khiển phím tắt (`←/→`, `N`, `O`, `F`).

## 3. Kết quả Đạt được
Toàn bộ hệ thống tài liệu slide báo cáo tham chiếu (4 phần hoàn chỉnh), hai phiên bản trình chiếu Web Presentation tương tác (Tiếng Việt & Tiếng Anh) và báo cáo phân tích tính học thuật & tiềm năng thương mại hóa độc lập đạt độ chuẩn xác học thuật cao nhất, trung thực với dữ liệu thực nghiệm trong repository và sẵn sàng $100\%$ cho buổi bảo vệ Review 1 trước Hội đồng.
