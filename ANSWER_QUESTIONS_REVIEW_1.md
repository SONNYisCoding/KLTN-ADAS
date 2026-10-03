# TÀI LIỆU TRẢ LỜI CÁC CÂU HỎI HỘI ĐỒNG REVIEW 1 (ANSWER QUESTIONS REVIEW 1)

---

## 📌 THÔNG TIN ĐỀ TÀI & HỘI ĐỒNG REVIEW

* **Tên đề tài tiếng Việt**: Hệ thống hỗ trợ lái xe thời gian thực dựa trên thị giác máy tính: nhận diện làn đường, vật cản và cảnh báo va chạm
* **Tên đề tài tiếng Anh**: *Real-time Vision-Based Lane Detection, Object Detection, and Collision Warning System for Driver Assistance*
* **Mã ĐATN**: FA26AI50 / FA26AI71
* **Chuyên ngành**: Trí tuệ Nhân tạo (Artificial Intelligence - AI)
* **Thời gian thực hiện**: 09/2026 – 12/2026
* **Giảng viên Hướng dẫn**: 
  * ThS. Nguyễn Xuân Huy (`huynx23@fe.edu.vn`)
  * ThS. Nguyễn Quốc Trung (`trungnq46@fe.edu.vn`)
* **Giảng viên Review**: ThS. Nguyễn Trọng Tài & ThS. Lê Phú Nguyên
* **Thành viên Nhóm ĐATN**:
  1. **Nguyễn Trần Minh Quân** (Leader - MSSV: SE194342) — Phụ trách Nhánh Nhận diện làn đường (Lane Detection) & Điều phối Kiến trúc Tích hợp chung.
  2. **Nguyễn Minh Triết** (Member - MSSV: SE194257) — Phụ trách Nhánh Phát hiện vật thể (Object Detection) & Bám vết đa đối tượng (Multi-Object Tracking).
  3. **Đỗ Khang** (Member - MSSV: SE196305) — Phụ trách Nhánh Ước lượng khoảng cách/độ sâu đơn mục (Monocular Metric Depth) & Thuật toán Đánh giá nguy cơ va chạm (TTC).

---

## 🎯 1. MỤC TIÊU CỦA ĐỀ TÀI (PROBLEM STATEMENT)

### ❓ Câu hỏi: Phát biểu bài toán có đủ rõ ràng hay không?

#### 1.1. Bối cảnh thực tế và Vấn đề cốt lõi
* **Thực trạng**: Các hệ thống Hỗ trợ lái xe nâng cao (ADAS - *Advanced Driver Assistance Systems*) hiện đại (như cảnh báo lệch làn LDW, cảnh báo va chạm phía trước FCW) phần lớn dựa vào các cảm biến phần cứng chuyên dụng đắt tiền như **Radar sóng milimet hoặc LiDAR**. Điều này làm tăng giá thành phương tiện đáng kể, chỉ xuất hiện trên các dòng xe cao cấp và khó tiếp cận với thị trường xe phổ thông hoặc giải pháp thiết bị gắn ngoài (dashcam) tại các nước đang phát triển như Việt Nam.
* **Câu hỏi nghiên cứu trọng tâm**:
  > *Liệu chỉ với **duy nhất 01 camera đơn (Monocular RGB Camera)** hướng về phía trước, hệ thống có thể tích hợp đồng thời 3 tác vụ thị giác máy tính phức tạp: **(1) Nhận diện làn đường**, **(2) Phát hiện & bám vết vật thể**, và **(3) Ước lượng khoảng cách mét đơn mục để cảnh báo va chạm (TTC)** ở tốc độ thời gian thực ($\ge 15 - 20\text{ FPS}$) trên phần cứng thương mại phổ thông với độ tin cậy chấp nhận được hay không?*

#### 1.2. Luồng xử lý dữ liệu tường minh (Input $\rightarrow$ AI Pipeline $\rightarrow$ Output)
```
[Input: Video Camera Đơn (720p/1080p)]
                  │
                  ▼
┌────────────────────────────────────────────────────────────────────────┐
│           HỆ THỐNG ĐIỀU PHỐI ADAS ĐA NHÁNH (INTEGRATED PIPELINE)       │
├────────────────────────┬────────────────────────┬──────────────────────┤
│  Nhánh 1: Làn Đường    │  Nhánh 2: Vật Thể      │ Nhánh 3: Độ Sâu & TTC│
│  (UFLD-ResNet18)       │  (YOLOv10s + ByteTrack)│ (Depth Anything V2)  │
│  • Tọa độ biên làn     │  • Bounding boxes      │ • Bản đồ độ sâu mét  │
│  • Tâm làn & lệch làn  │  • Class & Track ID    │ • Khoảng cách vật lý │
└───────────┬────────────┴───────────┬────────────┴──────────┬───────────┘
            │                        │                       │
            └────────────────────────┼───────────────────────┘
                                     ▼
      ┌─────────────────────────────────────────────────────────────┐
      │   BỘ DUNG HỢP KHÔNG GIAN & ĐÁNH GIÁ RỦI RO (RISK ENGINE)    │
      │   • Lọc vật thể nằm trong hành lang làn xe (In-ego path)    │
      │   • Tính toán Time-to-Collision (TTC) & Phân cấp nguy cơ    │
      └──────────────────────────────┬──────────────────────────────┘
                                     │
                                     ▼
[Output: Visual Overlay Dashboard + Cảnh báo HUD + Âm thanh cảnh báo Real-time]
```

* **Đầu vào (Input)**: Luồng khung hình video RGB từ camera hành trình phía trước (độ phân giải 720p/1080p).
* **Đầu ra (Output)**:
  * Khung hình hiển thị trực quan (Visual Overlay): Vạch làn, bounding box có ID theo vết, nhãn khoảng cách (mét), chỉ số TTC.
  * Tín hiệu cảnh báo thị giác (Visual HUD banner) và cảnh báo âm thanh (Audio alert) theo 3 cấp độ: **Bình thường (Safe) $\rightarrow$ Chú ý (Caution) $\rightarrow$ Nguy hiểm (Warning)**.
* **Đối tượng sử dụng**: Tài xế ô tô trong điều kiện giao thông đô thị và đường cao tốc; các nhà phát triển giải pháp an toàn giao thông chi phí thấp.

---

## 📦 2. KẾT QUẢ CUỐI CÙNG & SẢN PHẨM MONG MUỐN (DELIVERABLES)

### ❓ Câu hỏi: Kết quả mong muốn phải đạt được của đề tài là gì?

Đề tài hướng tới việc nghiệm thu **bộ sản phẩm tích hợp hoàn chỉnh** gồm 3 cấu phần cụ thể:

| Phân loại Sản phẩm | Trạng thái / Hình thức bàn giao | Mô tả chi tiết |
| :--- | :---: | :--- |
| **1. Software Prototype** | **Sản phẩm cốt lõi (Bắt buộc)** | Ứng dụng demo hoàn chỉnh chạy thời gian thực trên máy tính cá nhân (GPU phổ thông RTX 4060) hoặc thiết bị nhúng (NVIDIA Jetson). Ứng dụng nhận luồng video webcam/dashcam hoặc video offline, hiển thị giao diện HUD cảnh báo va chạm và phát âm thanh thời gian thực. |
| **2. Framework / Core Library** | **Sản phẩm kỹ thuật** | Thư viện mã nguồn độc lập `adas_baselines` được xây dựng theo chuẩn công nghệ phần mềm: Hợp đồng dữ liệu chuẩn hóa (`FrameRecord Contract v1.0`), các Base Adapter độc lập, bộ ghi nhật ký Snapshot Diff và pipeline nạp/đóng tự động. |
| **3. Báo cáo Khoa học / Paper** | **Tài liệu học thuật chuyên sâu** | Toàn văn Khóa luận Tốt nghiệp (Capstone Thesis) trình bày phương pháp luận, cơ sở lý thuyết toán học, các bảng đối sánh Pareto đa chiều, biên bản kiểm chứng đa hạt giống (Multi-seed confirmation) và phân tích lỗi (Failure Gallery). Nhóm có định hướng trích xuất công bố bài báo khoa học nếu kết quả thực nghiệm đạt độ tin cậy cao. |

---

## 🔬 3. TÍNH KHẢ THI & XÁC ĐỊNH PHẠM VI (FEASIBILITY & SCOPE)

### ❓ Câu hỏi 1: Dựa trên hướng tiếp cận nào; phương pháp/thuật toán/mô hình nào? Số lượng tìm hiểu là bao nhiêu?
* **Số lượng khảo sát tổng thể**: Nhóm đã tìm hiểu và làm rõ **hơn 10 mô hình và thuật toán SOTA** trên cả 3 nhánh chuyên biệt:
  * **Nhận diện làn đường (05 phương pháp)**:
    * Phương pháp xử lý ảnh cổ điển: Canny Edge Detection kết hợp Hough Transform.
    * Mô hình Deep Learning: UFLD (Ultra Fast Lane Detection), LaneATT, RESA, CLRNet.
  * **Nhận diện vật thể & Bám vết (04 mô hình + Thuật toán Tracker)**:
    * Mô hình phát hiện: YOLOv8, YOLOv10 (các biến thể Nano, Small, Medium), YOLOv11.
    * Thuật toán bám vết: ByteTrack (đo lường toàn diện HOTA, MOTA, IDF1, ID Switches).
  * **Ước lượng độ sâu & Cảnh báo va chạm (04 mô hình/phương pháp)**:
    * Thị giác hai mắt (Stereo Vision): Semi-Global Matching (SGM).
    * Thị giác đơn mắt (Monocular Depth): Depth Anything V2, Metric3D, UniDepth.
    * Thuật toán tính toán Time-to-Collision (TTC) dựa trên mô hình biến thiên độ sâu theo thời gian.
* **Bộ mô hình Baseline chốt thực thi trong đồ án**:
  * *Làn đường*: **UFLD-ResNet18** (đảm bảo độ trễ suy luận $\le 5\text{ ms}$).
  * *Vật thể*: **YOLOv10s + ByteTrack** (được chốt qua thực nghiệm Pareto: đạt điểm cân bằng tối ưu giữa mAP@50-95 và FPS, không cần NMS giúp tiết kiệm thời gian trễ).
  * *Độ sâu*: **Depth Anything V2 Metric Small** (cung cấp giá trị khoảng cách mét thực tế mà không cần huấn luyện lại).

### ❓ Câu hỏi 2: Dự kiến triển khai từ đầu hay tái sử dụng lại API/Framework có sẵn?
* **Tái sử dụng có chọn lọc (Transfer Learning & Fine-tuning)**:
  * Nhóm **không viết lại kiến trúc mạng nơ-ron từ đầu (*from scratch*)**, vì bài toán ADAS đòi hỏi tính hội tụ và độ chính xác rất cao. Nhóm kế thừa các kiến trúc và trọng số pre-trained SOTA đã công bố (PyTorch, Ultralytics YOLOv10, UFLD, Depth Anything V2).
* **Tự phát triển từ đầu (Custom System Engineering)**:
  * Tự thiết kế hệ thống **Hợp đồng dữ liệu bất biến (`FrameRecord Contract v1.0`)** nhằm chuẩn hóa cấu trúc dữ liệu đầu ra giữa 3 nhánh nghiên cứu độc lập.
  * Tự viết module **Bộ điều phối Pipeline tích hợp (`IntegratedPipeline`)** quản lý vòng đời tài nguyên GPU và kết nối 3 mô hình.
  * Tự xây dựng **Thuật toán Đánh giá rủi ro & Cảnh báo (Risk Assessment Engine)**: Dung hợp không gian giữa vạch làn và hộp bao vật thể để phát hiện chính xác xe đang chạy cùng làn phía trước (*in-ego path*), loại bỏ các báo động giả ngoài làn.

### ❓ Câu hỏi 3: Có cải tiến hay đưa ra mô hình, thuật toán mới không? Số lượng là bao nhiêu?
* **Quan điểm trung thực**: Nhóm **không sáng chế ra một kiến trúc mạng AI hoàn toàn mới** (không phát minh backbone mới) vì điều này không khả thi trong thời gian 1 học kỳ của đồ án tốt nghiệp.
* **Các điểm cải tiến và đóng góp kỹ thuật thực tế (03 đóng góp)**:
  1. *Cải tiến Logic dung hợp không gian - thời gian (In-Ego Corridor Risk Assessment)*: Kết hợp động giữa biên làn của nhánh Lane và tọa độ hộp bao của nhánh Detection để xác định xe có đang cản trở hành lang di chuyển của xe mình hay không, triệt tiêu hiện tượng cảnh báo giả đối với các xe ở làn bên cạnh.
  2. *Thực nghiệm bóc tách và tối ưu siêu tham số bám vết (Ablation Hyperparameter Tuning)*: Tinh chỉnh ngưỡng confidence, ngưỡng ghép cặp IoU trong ByteTrack nhằm giảm thiểu tối đa hiện tượng nhảy định danh (ID Switches) và rớt bám vết khi xe đi vào điều kiện ánh sáng phức tạp (đêm tối, chói sáng).
  3. *Tối ưu hóa ngân sách độ trễ thời gian thực (End-to-End Latency Budget)*: Phân bổ và kiểm soát độ trễ từng nhánh (preprocess, inference, postprocess) để đảm bảo tổng thời gian xử lý cả 3 tác vụ trên 1 frame luôn $\le 50 - 65\text{ ms}$ (đạt $\ge 15 - 20\text{ FPS}$).

### ❓ Câu hỏi 4: Tập dữ liệu mẫu tự xây dựng hay có sẵn? Có thay đổi gì trên tập dữ liệu có sẵn hay không?
* **Tập dữ liệu nền tảng có sẵn**:
  * Sử dụng các bộ dữ liệu mở quy chuẩn hàng đầu thế giới: **BDD100K** (100.000 ảnh lái xe phong phú về thời tiết: nắng, mưa, sương mù, ban ngày, ban đêm, đô thị, cao tốc); tập **KITTI Tracking** cho kiểm định bám vết đối tượng; tập **Integration Sequences** cho đánh giá tái lập pipeline.
* **Thay đổi & Tiền xử lý tự thực hiện (Data Engineering Pipeline)**:
  * *Chuẩn hóa nhãn (Canonical Label Standardization)*: Nhóm đã viết script tự động chuẩn hóa 69.863 nhãn Train và 10.000 nhãn Val của BDD100K sang định dạng YOLO chuẩn (10 classes), chuẩn hóa tọa độ bounding box $[0, 1]$, cắt gọn box tràn viền, loại bỏ box lỗi và kiểm soát rò rỉ dữ liệu tuyệt đối (`Missing images = 0`, `Leakage = 0`).
  * *Đóng gói tập dữ liệu kiểm định tích hợp (`00_SHARED_INTEGRATION`)*: Ghép nối đồng bộ các chuỗi khung hình có đầy đủ ground-truth vạch làn, vật thể và độ sâu tương ứng để làm bộ test kiểm định đồng bộ toàn hệ thống.

---

## 💎 4. GIÁ TRỊ CỦA ĐỀ TÀI (VALUES & SIGNIFICANCE)

### ❓ Câu hỏi 1: Đề tài có tính thực tế không? Có thể vận dụng được trong thực tế hay không?
* **Tính thực tế rất cao**:
  * Rào cản lớn nhất của các hệ thống an toàn chủ động (ADAS) hiện nay tại Việt Nam là chi phí trang bị phần cứng (xe phải có Radar/LiDAR nguyên bản từ nhà sản xuất).
  * Đề tài giải quyết bài toán bằng phương pháp **"Vision-only"**, có khả năng triển khai thực tế trên một chiếc camera hành trình thông minh gắn kính lái (dashcam) hoặc máy tính nhúng nhỏ gọn với chi phí chỉ bằng một phần nhỏ so với cảm biến phần cứng, giúp nâng cao an toàn giao thông cho hàng triệu phương tiện phổ thông.

### ❓ Câu hỏi 2: Đề tài có ý nghĩa khoa học không?
* **Ý nghĩa khoa học và phương pháp luận**:
  * Đánh giá và chứng minh thực nghiệm giới hạn của thị giác đơn mục (Monocular Depth) khi thay thế cảm biến vật lý trong bài toán tính toán Time-to-Collision (TTC).
  * Xây dựng bộ số liệu đối sánh công bằng (Fairness Benchmarking) đa chiều giữa các kiến trúc SOTA (Pareto Curve so sánh Precision, Recall, mAP50, mAP50-95, FPS, Độ trễ p95 và Bộ nhớ VRAM).
  * Quy trình thực nghiệm nghiêm ngặt: Áp dụng huấn luyện đa hạt giống độc lập (Seed 17, 29, 43) để khẳng định kết quả đo lường là ổn định, có ý nghĩa thống kê, không phải do ngẫu nhiên may mắn.

### ❓ Câu hỏi 3: Đề tài có mới? Có sáng tạo không?
* Từng bài toán riêng lẻ (Lane detection, Object detection, Monocular depth) trên thế giới đã có nhiều công trình nghiên cứu độc lập.
* **Tính mới và sáng tạo của đề tài nằm ở KHÂU TÍCH HỢP HỆ THỐNG VÀ TỐI ƯU HÓA ĐỒNG THỜI (System Integration & Real-time Edge Optimization)**:
  * Tích hợp thành công 3 mô hình Deep Learning nặng vào một luồng xử lý duy nhất mà vẫn đạt tốc độ thời gian thực trên 1 GPU thương mại phổ thông.
  * Thiết kế kiến trúc hợp đồng dữ liệu module hóa mở (`FrameRecord Contract`), giúp việc phát triển phần mềm AI đạt tiêu chuẩn kỹ thuật phần mềm công nghiệp.
  * Logic cảnh báo rủi ro va chạm thông minh, kết hợp không gian - thời gian giữa vạch làn và vật thể để loại bỏ tối đa các cảnh báo sai làm phiền tài xế.

---

## 📊 5. BẢNG ĐỐI CHIẾU TRỰC TIẾP VỚI KHUNG REVIEW 1 CỦA HỘI ĐỒNG

| Tiêu chí Review 1 | Gợi ý đánh giá / Câu hỏi của Hội đồng | Câu trả lời tóm tắt của Nhóm ĐATN |
| :--- | :--- | :--- |
| **Mục tiêu đề tài (Problem)** | Phát biểu bài toán có đủ rõ ràng hay không? | **Đủ rõ ràng**: Xây dựng hệ thống ADAS thời gian thực dùng **duy nhất 1 camera đơn (Monocular RGB)** tích hợp đồng thời 3 tác vụ: Nhận diện làn đường, Phát hiện & bám vết vật thể, Ước lượng độ sâu khoảng cách mét $\rightarrow$ Cảnh báo nguy cơ va chạm (TTC). |
| **Kết quả cuối cùng (Proposed Solution)** | Báo cáo khoa học / Paper? | Có: Khóa luận Tốt nghiệp toàn văn phân tích đối sánh Pareto, đa seed và bài báo khoa học trích xuất. |
| | Software hoàn chỉnh? | Có: Ứng dụng demo thời gian thực xử lý video camera hành trình, hiển thị HUD và phát âm thanh cảnh báo. |
| | Software prototype? | Có: Prototype tích hợp 3 nhánh AI trên máy tính cá nhân / Jetson đạt FPS thời gian thực. |
| | Framework / Platform / Library API? | Có: Thư viện `adas_baselines` với kiến trúc Adapter và Hợp đồng dữ liệu `FrameRecord v1.0`. |
| | Khác? | Bộ dataset tiền xử lý chuẩn mực (`BDD100K 10 classes`, `KITTI Tracking`) và bộ deliverables niêm phong SHA-256. |
| **Tính khả thi & Scope** | Dựa trên hướng tiếp cận nào? Số lượng tìm hiểu là bao nhiêu? | Khảo sát **hơn 10 mô hình SOTA**: Làn (Canny/Hough, UFLD, LaneATT, RESA, CLRNet), Vật thể (YOLOv8/10/11 + ByteTrack), Độ sâu (Stereo SGM, Depth Anything V2, Metric3D, UniDepth). Chốt baseline: **UFLD-ResNet18 + YOLOv10s + Depth Anything V2**. |
| | Triển khai từ đầu hay tái sử dụng API/Framework có sẵn? | **Kết hợp cả hai**: Tái sử dụng trọng số pre-trained SOTA qua Transfer Learning; tự xây dựng từ đầu Bộ hợp đồng dữ liệu `FrameRecord`, Bộ điều phối `IntegratedPipeline` và Thuật toán đánh giá rủi ro cảnh báo va chạm. |
| | Có cải tiến hay đưa ra mô hình, thuật toán mới không? Số lượng? | **03 đóng góp kỹ thuật thực tế**: (1) Thuật toán lọc va chạm theo hành lang làn xe (*In-ego corridor*), (2) Tối ưu hóa siêu tham số bám vết (Ablation), (3) Tối ưu hóa ngân sách độ trễ thời gian thực ($\le 50 - 65\text{ ms}$). Không phát minh kiến trúc mạng AI mới. |
| | Tập dữ liệu mẫu tự xây dựng hay có sẵn? Có thay đổi gì không? | Sử dụng tập dữ liệu có sẵn chuẩn mực quốc tế (**BDD100K, KITTI Tracking**). Nhóm tự viết pipeline chuẩn hóa nhãn 10 classes, xử lý box tràn viền, kiểm soát rò rỉ dữ liệu và đóng gói tập tích hợp `00_SHARED_INTEGRATION`. |
| **Giá trị của đề tài** | Đề tài có tính thực tế không? Vận dụng được không? | **Rất thực tế**: Hướng tới giải pháp ADAS chi phí thấp chỉ cần camera đơn, có thể áp dụng ngay trên camera hành trình (dashcam) cho các dòng xe phổ thông tại Việt Nam. |
| | Đề tài có ý nghĩa khoa học không? | **Có ý nghĩa khoa học**: Khảo sát giới hạn thực nghiệm của Monocular Depth thay thế LiDAR/Radar; xây dựng đường cong Pareto đa chiều và quy trình thực nghiệm đa hạt giống (Multi-seed confirmation) minh bạch, có thể tái lập 100%. |
| | Đề tài có mới? Có sáng tạo không? | **Tính mới nằm ở khâu tích hợp hệ thống thời gian thực**: Gom 3 mô hình Deep Learning vào một pipeline chạy mượt mà trên 1 GPU phổ thông, thiết kế kiến trúc hợp đồng dữ liệu mở và logic cảnh báo thông minh chống báo động giả. |
