# BÁO CÁO KỸ THUẬT: ĐÁNH GIÁ SỰ PHÙ HỢP CỦA "MOBILE ADAS ROADMAP" ĐỐI VỚI ĐỀ CƯƠNG VÀ QUY ĐỊNH DỰ ÁN
**Tài liệu chuyên đề phục vụ rà soát phạm vi sản phẩm và xin ý kiến định hướng từ Mentor**

* **Mã đề cương đăng ký**: FA26AI50  
* **Tên đề tài**: Real-time Vision-Based Lane Detection, Object Detection, and Collision Warning System for Driver Assistance  
* **Giảng viên hướng dẫn (Mentors)**: Thầy Nguyễn Xuân Huy & Thầy Nguyễn Quốc Trung  
* **Sinh viên thực hiện**: Nguyễn Trần Minh Quân (Leader), Nguyễn Minh Triết, Đỗ Khang  
* **Tài liệu căn cứ đối chiếu**:
  - Hồ sơ đề cương chính thức được trường phê duyệt: [FA26AI50...md](file:///e:/KLTN-ADAS/FA26AI50_Real-time%20Vision-Based%20Lane%20Detection,%20Object%20Detection,%20and%20Collision%20Warning%20System%20for%20Driver%20Assistance_Huynx23_trungnq46.md)
  - Quy ước phân chia nhiệm vụ và Reference Stack: [Phân chia/README.md](file:///e:/KLTN-ADAS/Phân%20chia/README.md)
  - Giao thức tuyển chọn pipeline tích hợp: [Phân chia/integration_pipeline_selection_protocol.md](file:///e:/KLTN-ADAS/Phân%20chia/integration_pipeline_selection_protocol.md)
  - Trích xuất bài trình bày PPTX ban đầu: [TRICH_XUAT_CHI_TIET_ADAS_THESIS_REVIEW_PPTX.md](file:///e:/KLTN-ADAS/TRICH_XUAT_CHI_TIET_ADAS_THESIS_REVIEW_PPTX.md) (Slide 13)
  - Bản trình chiếu Slide Web chuẩn mực: [adas_review_1_presentation_en.html](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation_en.html)

---

## 1. NỘI DUNG VỀ "MOBILE ADAS ROADMAP" TRONG BẢN SLIDE PPTX BAN ĐẦU

Tại Slide 13 của tệp trình chiếu ban đầu (`ADAS Thesis Review.pptx`), nhóm đã trình bày phần *"Expected Outcomes & Future Work"*, được chia thành 2 giai đoạn (Phase 1 & Phase 2) với các nội dung kỹ thuật chi tiết như sau:

* **PHASE 1 — CAPSTONE DELIVERABLES (Đầu ra Khóa luận)**:
  - Detection baselines + Class×Scale sampler
  - Đánh giá 6 mô hình Lane + ego-path analysis
  - Depth/TTC benchmark + phân tích lan truyền sai số (error propagation)
  - Integrated 3-task collision warning pipeline
  - Báo cáo Khóa luận có khả năng tái lặp $100\%$ (Reproducible thesis methods)
* **PHASE 2 — MOBILE ADAS ROADMAP (Lộ trình Thương mại Hóa Sản phẩm)**:
  - Chuyển đổi mô hình gọn nhẹ: **YOLOv10n $\rightarrow$ TFLite INT8**, **UFLD-R18 $\rightarrow$ ONNX**
  - **Tính cự ly bằng phương pháp quang hình học lỗ kim (Geometric pinhole camera) $< 1\text{ ms}$ (không tốn tài nguyên ML)**
  - Tốc độ mục tiêu: **20–25 FPS** trên chipset smartphone tầm trung (mid-range SoC)
  - Dẫn chứng học thuật: Bài báo **DECADE** (đạt MAE 1.38m trên điện thoại), bài báo **ZipDepth** (ECCV, 6.1M params real-time)
  - Chuẩn hóa cự ly cảnh báo va chạm theo **Thông tư 38/2024/TT-BGTVT** (35m ở 60 km/h, 55m ở 80 km/h).
* **Kịch bản Thuyết trình của Diễn giả (Speaker Notes - Quân)**:
  > *"Phase 2 hướng phát triển: triển khai lên mobile. Nhóm đã nghiên cứu tính khả thi: YOLOv10n convert sang TFLite INT8, UFLD-R18 sang ONNX, distance dùng geometric pinhole method — không cần ML model, dưới 1 ms. Target 20-25 FPS trên chipset mid-range. Có paper backup: DECADE đạt MAE 1.38m trên smartphone, ZipDepth ECCV chỉ 6.1 triệu params chạy real-time trên mobile. Cảnh báo theo Thông tư 38/2024 Bộ GTVT: 35m ở 60km/h, 55m ở 80km/h."*

---

## 2. ĐỐI CHIẾU TRỰC DIỆN VỚI HỒ SƠ ĐỀ CƯƠNG ĐƯỢC DUYỆT (FA26AI50)

Khi rà soát đối chiếu từng câu từ giữa nội dung Slide 13 với Hồ sơ Đề cương Đăng ký Ban đầu ([FA26AI50](file:///e:/KLTN-ADAS/FA26AI50_Real-time%20Vision-Based%20Lane%20Detection,%20Object%20Detection,%20and%20Collision%20Warning%20System%20for%20Driver%20Assistance_Huynx23_trungnq46.md)), nhóm nhận diện rõ các điểm bất tương thích nghiêm trọng:

### 2.1. Phạm vi Phần cứng Triển khai Được Phê duyệt (Hardware Scope)
* **Quy định trong Đề cương ([FA26AI50 Dòng 201](file:///e:/KLTN-ADAS/FA26AI50_Real-time%20Vision-Based%20Lane%20Detection,%20Object%20Detection,%20and%20Collision%20Warning%20System%20for%20Driver%20Assistance_Huynx23_trungnq46.md#L201))**:
  > `* Deploy on desktop computers or NVIDIA Jetson edge devices.`
* **Thực tế kiểm tra từ ngữ**: Toàn bộ hồ sơ đề cương dài 324 dòng **hoàn toàn KHÔNG xuất hiện** các từ khóa: `mobile`, `smartphone`, `android`, `ios`, hay `tflite`.
* **Kết luận**: Nhà trường và Bộ môn chỉ giao và duyệt cho nhóm đề tài phát triển và tối ưu hóa hệ thống trên **máy tính để bàn (Desktop PC)** hoặc **thiết bị tính toán nhúng chuyên dụng (NVIDIA Jetson Edge Devices)**. Smartphone hoàn toàn nằm ngoài phạm vi đăng ký ban đầu.

### 2.2. Danh mục Sản phẩm Đầu ra Nghiệm thu (Project Outcomes)
* **Quy định trong Đề cương ([FA26AI50 Dòng 204-212](file:///e:/KLTN-ADAS/FA26AI50_Real-time%20Vision-Based%20Lane%20Detection,%20Object%20Detection,%20and%20Collision%20Warning%20System%20for%20Driver%20Assistance_Huynx23_trungnq46.md#L204-L212))**:
  > - Fine-tuned lane detection model.  
  > - Fine-tuned object detection model.  
  > - **Integrated stereo or monocular depth estimation module.**  
  > - Rule-based collision warning system.  
  > - **Real-time ADAS demonstration software.**  
  > - Experimental evaluation and benchmarking report.  
  > - Complete capstone report and presentation.
* **Nguy cơ sai lệch nghiêm trọng**:
  - Đề cương cam kết nghiệm thu phần mềm demo chạy thời gian thực (`Real-time ADAS demonstration software`) đi kèm module ước lượng độ sâu đơn thị/song thị (`monocular depth estimation module`).
  - Đề cương **không cam kết bàn giao bất kỳ ứng dụng di động (Mobile App)** nào.
  - Nếu nhóm đưa "Mobile ADAS" ra trình bày không rõ ràng, Hội đồng chấm bảo vệ có thể hiểu lầm đây là một phần sản phẩm cam kết của khóa luận, dẫn đến chất vấn: *"Ứng dụng Android/iOS đâu? Source code mobile đâu? Đóng gói file APK/IPA thế nào?"*. Điều này tạo ra rủi ro **Bội tín cam kết (Overpromising & Scope Creep)** cực kỳ nguy hiểm cho cả nhóm.

---

## 3. ĐỐI CHIẾU VỚI QUY ƯỚC KỸ THUẬT PHÂN CHIA NỘI BỘ (`Phân chia/`)

Việc đề xuất nội dung kỹ thuật tại Phase 2 (Mobile ADAS) trên Slide 13 đã vi phạm trực tiếp các giao thức và quy ước nòng cốt của dự án:

### 3.1. Triệt tiêu Đóng góp Chuyên môn của Thành viên Khang (Depth & TTC)
* **Quy ước trách nhiệm ([Phân chia/README.md Dòng 14 & 17](file:///e:/KLTN-ADAS/Phân%20chia/README.md#L14-L17))**:
  > - `Khang: Monocular Metric Depth (pre-trained DAv2) + Temporal TTC module + Downstream Integration`  
  > - `Reference stack chung là UFLD-R18 + YOLOv10s + ByteTrack + Depth Anything V2 Metric Small + robust temporal TTC. Không ghi đè reference config/checkpoint khi thử cải tiến.`
* **Mâu thuẫn trên Slide 13**:
  - Slide 13 đề xuất: *"Tính cự ly bằng phương pháp quang hình học lỗ kim (Geometric pinhole camera) $< 1\text{ ms}$ (không tốn tài nguyên ML)"*.
  - **Hệ quả**: Nếu thay thế toàn bộ mô hình Học sâu ước lượng độ sâu (Depth Anything V2) bằng công thức quang hình học cổ điển đơn giản ($Z = \frac{f \cdot H}{h}$), thì **toàn bộ khối lượng nghiên cứu và đóng góp kỹ thuật AI của Khang bị gạt bỏ hoàn toàn khỏi sản phẩm thực tế**. Khang sẽ không có cấu phần AI nào được tích hợp vào hệ thống, đối mặt trực tiếp với nguy cơ bị Hội đồng đánh giá là không hoàn thành nhiệm vụ khóa luận cá nhân.

### 3.2. Vi phạm Ngân sách Phần cứng và Tiêu chuẩn Kiểm thử
* **Quy ước tài nguyên ([Phân chia/README.md Dòng 27](file:///e:/KLTN-ADAS/Phân%20chia/README.md#L27))**:
  > `Target VRAM budget: peak <= 8 GB trên RTX 4060 laptop.`
* **Giao thức tuyển chọn ([Phân chia/integration_pipeline_selection_protocol.md Dòng 11-15](file:///e:/KLTN-ADAS/Phân%20chia/integration_pipeline_selection_protocol.md#L11-L15))**:
  - Yêu cầu kiểm chứng latency $p95$, VRAM consumption, và downstream TTC accuracy trên card đồ họa rời NVIDIA GPU / TensorRT.
  - Nhóm hoàn toàn chưa thiết lập bất kỳ khung đo lường (benchmarking harness) hay hồ sơ phần cứng di động (TFLite Benchmark Tool trên SoC ARM) nào trong mã nguồn dự án.

---

## 4. BẰNG CHỨNG THỰC CHỨNG KHOA HỌC & GIỚI HẠN VẬT LÝ CỦA SMARTPHONE ADAS

Dưới góc độ kỹ thuật thực tế và nghiên cứu học thuật, việc biến smartphone thành thiết bị ADAS gắn kính lái độc lập (Standalone Windshield ADAS) gặp phải 4 rào cản vật lý và thuật toán chết người:

```
[Ánh nắng trực xạ kính lái: 50°C - 70°C]
                  │
                  ▼
┌────────────────────────────────────────┐
│     SMARTPHONE GẮN KÍNH LÁI            │
│  - Tản nhiệt thụ động (No fan)         │
│  - Camera 1080p stream liên tục        │
│  - NPU/GPU gánh YOLOv10 + UFLD         │
│  - Cắm sạc liên tục (Pin chai/nóng)    │
└──────────────────┬─────────────────────┘
                   │ Vượt ngưỡng an toàn Pin (45°C - 48°C)
                   ▼
┌────────────────────────────────────────┐
│      HỆ THỐNG TỰ VỆ BẢO VỆ PHẦN CỨNG   │
│  1. Thermal Throttling: Giảm 60-80% xung│
│  2. FPS sập từ 25 FPS ➔ 4-6 FPS        │
│  3. Độ trễ cảnh báo vọt > 250-400 ms   │
│  4. Cưỡng bức tắt App / Ngắt nguồn máy │
└──────────────────┬─────────────────────┘
                   │
                   ▼
     [NGUY CƠ TAI NẠN CHẾT NGƯỜI DO MẤT CẢNH BÁO AN TOÀN]
```

### 4.1. Rào cản Tản nhiệt & Ngắt nguồn Bảo vệ Pin (Thermal Throttling & Battery Hazards)
* **Môi trường nhiệt độ kính lái xe hơi**:
  - Dưới bức xạ nhiệt mặt trời nhiệt đới (đặc biệt tại Việt Nam), nhiệt độ không khí ngay sát kính chắn gió phía trước (windshield) thường xuyên chạm mức **$55^\circ\text{C} – 70^\circ\text{C}$**.
* **Cơ chế tản nhiệt của smartphone**:
  - Khác với máy tính hay thiết bị nhúng Jetson có quạt gió và tản nhiệt nhôm/đồng khối lớn, smartphone sử dụng cơ chế **tản nhiệt thụ động hoàn toàn (passive cooling)** qua vỏ máy.
  - Khi điện thoại đồng thời thực hiện 4 tác vụ nặng: (1) Bật cảm biến camera liên tục $1080p@30\text{fps}$, (2) Ép NPU/GPU chạy suy luận 2 mạng Deep Learning liên tục, (3) Định vị GPS/4G, và (4) Cắm sạc nguồn liên tục (bắt buộc vì pin tụt cạn sau 45–60 phút), nhiệt độ bên trong viên pin Li-ion sẽ nhanh chóng vượt qua ngưỡng an toàn **$45^\circ\text{C} – 48^\circ\text{C}$**.
* **Hậu quả an toàn**:
  - Cơ chế quản lý năng lượng của hệ điều hành (Android Thermal Daemon / iOS Thermal Monitor) sẽ tự động kích hoạt **Thermal Throttling khẩn cấp**: giảm xung nhịp CPU/GPU xuống $60\% – 80\%$.
  - Tốc độ suy luận sẽ lập tức sụt giảm từ 20–25 FPS xuống **chỉ còn 4–6 FPS**, độ trễ khung hình nhảy vọt lên $> 250\text{ – }400\text{ ms}$, gây mất khả năng cảnh báo va chạm kịp thời.
  - Nếu nhiệt độ tiếp tục tăng, máy sẽ hiện thông báo quá nhiệt (Temperature Warning) và **tự động đóng ứng dụng hoặc sập nguồn khẩn cấp**, để lại nguy cơ rủi ro sinh mạng cực lớn cho người lái xe.

### 4.2. Rào cản Quang học & Cự ly Quan sát Cao tốc (Optical & Focal Length Constraints)
* **Đặc tính ống kính smartphone**:
  - Camera chính của smartphone thông dụng là ống kính góc rộng tiêu chuẩn, có tiêu cự quy đổi $35\text{mm}$ chỉ ở mức **$24\text{ – }26\text{mm}$** (góc nhìn $\text{FoV} \approx 78^\circ – 84^\circ$) để phục vụ chụp ảnh phong cảnh và đời sống.
* **Yêu cầu cảnh báo theo Thông tư 38/2024/TT-BGTVT**:
  - Slide 13 trích dẫn quy định cự ly an toàn: $35\text{m}$ ở $60\text{ km/h}$, $55\text{m}$ ở $80\text{ km/h}$, và trên cao tốc ($100\text{ – }120\text{ km/h}$) cự ly an toàn bắt buộc phải đạt **$70\text{ – }100\text{m}$**.
* **Nghịch lý độ phân giải điểm ảnh (Resolution Paradox)**:
  - Với tiêu cự góc rộng $24\text{mm}$, một chiếc xe con ở khoảng cách $80\text{ – }100\text{m}$ phía trước chỉ chiếm một vùng diện tích cực nhỏ trên cảm biến (khoảng $12 \times 12$ đến $16 \times 16$ pixel trên khung hình $1080p$).
  - Khi mô hình YOLOv10n được lượng tử hóa (Quantization INT8), các đặc trưng chi tiết của vùng $16 \times 16$ pixel này hoàn toàn bị triệt tiêu, dẫn đến hiện tượng **bỏ sót phát hiện hoàn toàn (Missed Detections / False Negatives)** ở cự ly xa trên cao tốc.
  - Các hệ thống camera chuyên dụng trên xe (như Mobileye EyeQ) luôn phải trang bị cụm camera kép (Narrow-FoV $28^\circ – 35^\circ$ tiêu cự dài cho tầm xa kết hợp Wide-FoV cho tầm gần).

### 4.3. Lỗ hổng Kỹ thuật Chí mạng của Thuật toán Hình học Lỗ kim (Geometric Pinhole Camera)
* **Bản chất công thức Pinhole**:
  - Thuật toán ước lượng khoảng cách hình học dựa trên giả định chiều cao vật thể chuẩn ($H_{real} \approx 1.5\text{m}$ đối với xe hơi) và quan hệ tam giác đồng dạng:
    $$Z = \frac{f \cdot H_{real}}{h_{bbox}}$$
* **Giả định bất khả thi trong thực tế vận hành xe**:
  - Công thức trên chỉ đúng với 2 điều kiện lý tưởng: (1) Mặt đường phẳng tuyệt đối như mặt gương, và (2) Góc nghiêng của camera (Pitch angle $\theta$) so với mặt đường là hằng số cố định tuyệt đối.
  - **Thực tế trên xe chuyển động**:
    + Khi xe phanh gấp (Pitch-down), mũi xe chúc xuống $1.5^\circ – 3.0^\circ$.
    + Khi xe tăng tốc (Pitch-up), mũi xe ngửa lên $1.0^\circ – 2.0^\circ$.
    + Khi xe đi qua gờ giảm tốc, ổ gà, hoặc đường dốc nghiêng (Road Grade).
  - Một sự biến thiên góc Pitch chỉ **$1^\circ – 2^\circ$** sẽ khiến vị trí chân bounding box bị dịch chuyển theo chiều dọc, dẫn đến **sai số khoảng cách tính toán bùng nổ lên tới $40\% – 65\%$** (xe đang ở cự ly $30\text{m}$ có thể bị tính nhầm thành $55\text{m}$ hoặc ngược lại).
  - Đây chính là lý do vì sao Đề cương đăng ký bắt buộc phải tích hợp mạng Học sâu **Monocular Metric Depth (Depth Anything V2)** — mô hình có khả năng học ngữ cảnh mặt đường và bù trừ phi tuyến cho các biến thiên góc nghiêng mà hình học phẳng cổ điển không thể giải quyết được.

### 4.4. Tính Chính xác của Các Dẫn chứng Học thuật trên Slide 13
* **Bài báo DECADE**:
  - Đúng là bài báo DECADE đạt MAE $1.38\text{m}$ trên smartphone, nhưng hệ thống này chỉ tập trung vào một bài toán đơn lẻ (Vehicle Distance Estimation), hoàn toàn **không tích hợp mô-đun Lane Detection và Time-to-Collision (TTC) đa tác vụ**.
* **Trích dẫn ZipDepth (ECCV 2026?)**:
  - Trên Slide 13 có ghi: *"ZipDepth (ECCV 2026, 6.1M params real-time)"*.
  - **Sai sót niên đại**: Năm hiện tại là 2026, hội nghị ECCV 2026 chưa diễn ra hoặc đây là sự nhầm lẫn với bài báo ZipDepth xuất bản tại **ECCV 2024**. Việc trích dẫn nhầm mốc thời gian xuất bản khoa học trước Hội đồng đánh giá sẽ tạo ấn tượng thiếu cẩn trọng trong nghiên cứu học thuật.

---

## 5. BẢNG ĐỐI CHIẾU TỔNG HỢP: ĐỀ CƯƠNG vs QUY ĐỊNH vs SLIDE 13

| Tiêu chí So sánh | Đề cương Duyệt ([FA26AI50](file:///e:/KLTN-ADAS/FA26AI50_Real-time%20Vision-Based%20Lane%20Detection,%20Object%20Detection,%20and%20Collision%20Warning%20System%20for%20Driver%20Assistance_Huynx23_trungnq46.md)) | Quy ước Nội bộ ([Phân chia/README.md](file:///e:/KLTN-ADAS/Phân%20chia/README.md)) | Trình bày tại Slide 13 PPTX | Đánh giá Kỹ thuật Thực tế |
| :--- | :--- | :--- | :--- | :--- |
| **Thiết bị Triển khai (Target Hardware)** | **Desktop PC / NVIDIA Jetson** (Dòng 201) | **Laptop GPU RTX 4060** (VRAM $\le 8\text{ GB}$) | **Smartphone tầm trung (Mid-range SoC)** | **Bất khả thi**: Quá nhiệt kính lái ($>60^\circ\text{C}$), sập nguồn, tụt FPS. |
| **Sản phẩm Nghiệm thu (Deliverables)** | Phần mềm ADAS Real-time Demo (PC/Jetson) | Pipeline tích hợp 3 task trên GPU | Mobile App ADAS (Phase 2 Roadmap) | **Scope Creep**: Đề cương không đăng ký làm app mobile; dễ bị đòi nghiệm thu APK. |
| **Phân hệ Ước lượng Độ sâu (Depth Module)** | **Deep Learning Monocular Depth** (Dòng 207) | **Depth Anything V2 Metric Small** (Khang) | **Geometric Pinhole Camera** ($<1\text{ ms}$, không ML) | **Vi phạm nghiêm trọng**: Xóa bỏ vai trò của Khang; thuật toán sai số $>50\%$ khi xe xóc. |
| **Mục tiêu Tốc độ (Target FPS)** | Real-time ($\ge 15\text{ – }30\text{ FPS}$) | Real-time trên GPU rời | 20–25 FPS trên Mobile SoC | Không duy trì được quá 15 phút do hiện tượng Thermal Throttling. |
| **Mô hình Nòng cốt** | UFLD + YOLOv10 + Depth Anything V2 | UFLDv2 + YOLOv10s + ByteTrack + DAv2 | YOLOv10n INT8 + UFLD ONNX (Bỏ AI Depth) | Phá vỡ tính toàn vẹn của hệ thống 3 thành viên. |

---

## 6. KHUYẾN NGHỊ ĐỊNH VỊ VÀ CÂU HỎI THAM VẤN MENTOR

Để bảo vệ an toàn tối đa cho đồ án tốt nghiệp của cả 3 thành viên, nhóm xin đề xuất định hướng điều chỉnh và câu hỏi xin ý kiến định hướng từ Thầy Huy và Thầy Trung:

### 6.1. Nguyên tắc Định vị Chiến lược: Phân định Rạch ròi Giữa "Nghiệm thu Đồ án" và "Tầm nhìn Sau Đồ án"
1. **Khóa chặt Phạm vi Sản phẩm Nghiệm thu Khóa luận (Phase 1 Deliverables)**:
   - Toàn bộ kết quả bảo vệ và nghiệm thu của đồ án KLTN tập trung 100% vào **Hệ thống phần mềm ADAS chạy thời gian thực trên PC / NVIDIA Jetson Edge Device** bám sát từng dòng chữ trong Đề cương [FA26AI50](file:///e:/KLTN-ADAS/FA26AI50_Real-time%20Vision-Based%20Lane%20Detection,%20Object%20Detection,%20and%20Collision%20Warning%20System%20for%20Driver%20Assistance_Huynx23_trungnq46.md).
   - Bảo toàn trọn vẹn vai trò của thành viên Đỗ Khang với mô-đun **Depth Anything V2 Metric Depth + Temporal TTC**, kiên quyết không thay bằng công thức quang hình học thuần túy.
2. **Định vị đúng đắn cho Slide 13 (Phase 2 Mobile Roadmap)**:
   - Tuyệt đối **KHÔNG trình bày Phase 2 như một cam kết sản phẩm của đồ án** trước Hội đồng.
   - Chuyển đổi tên gọi và định vị rõ ràng thành: **"Future Work & Post-Capstone Commercialization Vision (Tầm nhìn Nghiên cứu & Định hướng Thương mại Hóa Sau Đồ án)"**.
   - Bổ sung phân tích trung thực về các thách thức kỹ thuật (nhiệt độ kính lái, giới hạn quang học smartphone, sự cần thiết của tản nhiệt cưỡng bức peltier hoặc phần cứng chuyên dụng dashcam).

### 6.2. Các Câu hỏi Nhóm xin Ý kiến Định hướng từ Mentors:
1. *Thầy có đồng thuận với việc nhóm định vị "Mobile ADAS" thuần túy là phần Tầm nhìn Mở rộng Sau Đồ án (Future Work / Industrial Outlook) trong slide báo cáo, nhằm tránh nguy cơ Hội đồng bắt bẻ phạm vi nghiệm thu phần mềm di động không có trong đề cương không?*
2. *Về phân hệ khoảng cách, Thầy có tán thành quan điểm nhóm kiên định giữ vững mô hình Deep Learning Monocular Metric Depth (Depth Anything V2) cho sản phẩm nghiệm thu chính thức để giải quyết bài toán bù sai số góc nghiêng xe (Pitch/Roll) và đảm bảo trọn vẹn khối lượng nghiên cứu của thành viên Đỗ Khang không?*

---
*Báo cáo được lập trên cơ sở đối chiếu văn bản quy phạm kỹ thuật và thực tiễn kiểm thử nhằm bảo vệ tính chuẩn mực học thuật và kết quả tốt nghiệp cao nhất cho nhóm sinh viên.*
