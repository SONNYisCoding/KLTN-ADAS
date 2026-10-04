# BÁO CÁO PHÂN TÍCH KỸ THUẬT: SO SÁNH GIỮA HUẤN LUYỆN TỪ ĐẦU (TRAIN FROM SCRATCH) VÀ TINH CHỈNH TIẾP TỤC (FINE-TUNE) 100 EPOCHS CHO YOLOv10s TRÊN BDD100K

---

| **Thuộc tính** | **Nội dung chi tiết** |
| :--- | :--- |
| **Dự án** | Khóa luận Tốt nghiệp KLTN-ADAS (Autonomous Driving Assistance System) |
| **Thành viên phụ trách** | Huỳnh Triết (Object Detection & Multi-Object Tracking) |
| **Vấn đề kỹ thuật** | Lựa chọn chiến lược huấn luyện sau khi khắc phục lỗi alias nhãn BDD100K (`person`, `motor`, `bike`) |
| **Đối tượng so sánh** | **Phương án A**: Huấn luyện từ đầu 100 epochs (`yolov10s.pt` gốc từ COCO) vs. **Phương án B**: Fine-tune tiếp tục 100 epochs từ `best.pt` (checkpoint 100 epochs cũ của YOLOv10s) |
| **Trạng thái tài liệu** | Phê duyệt kỹ thuật / Cơ sở quyết định thực nghiệm |

---

## 1. BỐI CẢNH VÀ ĐẶT VẤN ĐỀ

Sau khi rà soát và phát hiện lỗi lệch tên khóa nhãn trong bộ chuyển đổi `src/adas_baselines/detection/bdd100k.py` khiến 3 nhóm đối tượng (`person`, `motor`, `bike`) bị bỏ qua trong lần huấn luyện trước, tập dữ liệu huấn luyện BDD100K hiện tại đã được khôi phục đầy đủ 10 lớp mục tiêu.

Để cập nhật trọng số cho mô hình hạt nhân **YOLOv10s** phục vụ downstream tracking (ByteTrack) và tích hợp hệ thống, nhóm đứng trước hai lựa chọn kỹ thuật:
1. **Phương án A (Train from Scratch 100 Epochs)**: Khởi tạo lại từ trọng số Pre-trained chính thức `yolov10s.pt` (COCO pre-trained backbone) và huấn luyện trọn vẹn 100 epochs trên tập dữ liệu đầy đủ 10 nhãn BDD100K.
2. **Phương án B (Fine-tuning 100 Epochs từ `best.pt`)**: Nạp checkpoint `best.pt` (kết quả sau 100 epochs của YOLOv10s ở lần chạy trước, vốn chỉ nhận diện 7 nhãn) và huấn luyện tiếp tục thêm 100 epochs trên tập dữ liệu đã bổ sung 3 nhãn.

Báo cáo này phân tích chi tiết cơ chế toán học, động học tối ưu hóa mạng nơ-ron, rủi ro học thuật, chi phí tài nguyên tính toán và đưa ra khuyến nghị kỹ thuật tối ưu.

---

## 2. BẢNG SO SÁNH TỔNG QUAN GIỮA HAI PHƯƠNG ÁN

| Tiêu chí kỹ thuật | Phương án A: Train lại từ đầu 100 Epochs (Khuyên dùng) | Phương án B: Fine-tune 100 Epochs từ `best.pt` cũ |
| :--- | :--- | :--- |
| **Trọng số khởi tạo** | Pre-trained `yolov10s.pt` chính thức từ MS-COCO | `best.pt` (Đã train 100 epochs BDD100K nhưng thiếu 3 nhãn) |
| **Định kiến nền âm tính (Negative Bias Drift)** | **Hoàn toàn KHÔNG bị**. Lớp 0, 6, 7 được đối xử bình đẳng và đồng bộ với các lớp khác ngay từ epoch 1. | **RẤT NẶNG**. Mạng đã bị ép học suốt 100 epochs trước đó rằng người và xe hai bánh là "Background" (nhãn âm). Cần tốn nhiều gradient để đảo ngược định kiến này. |
| **Cân bằng phân phối Gradient** | **Đồng nhất**. Hàm mất mát $L_{cls}$ phân bổ đạo hàm đều qua One-to-many và One-to-one heads của YOLOv10. | **Bất đối xứng**. Các lớp cũ đã đạt loss cực tiểu, gradient chủ yếu kéo dồn về 3 lớp mới, dễ gây mất ổn định các lớp xe cộ. |
| **Nguy cơ Quên thảm họa (Catastrophic Forgetting)** | **Không có**. Cả 10 lớp cùng hội tụ đồng thời trong không gian tham số. | **Nguy cơ cao**. Để nhận diện lại người đi bộ/xe máy, biểu diễn đặc trưng ở backbone có thể bị trôi lệch, làm giảm AP của `car`, `truck`, `bus`. |
| **Hiện tượng Quá khớp (Overfitting)** | **Thấp / Bình thường**. Mô hình chỉ quét qua 70,000 ảnh đúng 100 lần (chuẩn quy ước thực nghiệm). | **RẤT CAO**. Tập ảnh 70k BDD100K bị quét tổng cộng **200 epochs** (100 cũ + 100 mới), dễ bị ghi nhớ nền cảnh thay vì học tổng quát. |
| **Thời gian & Chi phí GPU** | **~11.0 - 11.5 giờ** trên Kaggle GPU T4 x 2 (hoặc 1 session GPU P100/T4). | **~11.0 - 11.5 giờ** (Chạy đủ 100 epochs tốn thời gian tính toán hoàn toàn tương đương). |
| **Tính hợp lệ học thuật (Academic Rigor)** | **Hoàn hảo**. Độc lập, minh bạch, so sánh công bằng (Fair Benchmark) với các mô hình Baseline khác. | **Gây tranh cãi khi phản biện**. Hội đồng sẽ chất vấn: "Tại sao mô hình này lại được train tích lũy 200 epochs trong khi các mô hình khác chỉ 100 epochs?". |
| **Độ tin cậy của Đồ thị Huấn luyện (Artifacts)** | **Tuyệt đối chuẩn xác**. Đồ thị loss, PR curve, Confusion Matrix xuất ra trọn vẹn từ Epoch 1 đến 100. | **Đứt gãy / Khập khiễng**. Metric 100 epoch đầu không có lớp 0, 6, 7; metric 100 epoch sau bị gián đoạn baseline so sánh. |

---

## 3. PHÂN TÍCH CHUYÊN SÂU BẢN CHẤT HỌC MÁY (DEEP LEARNING MECHANISMS)

### 3.1. Hiện tượng "Định kiến Nền Âm tính" (Negative Bias Drift)
Trong cấu trúc của YOLO (đặc biệt là YOLOv10 không dùng NMS với Dual Label Assignment):
- Mỗi khi một bounding box của người đi bộ xuất hiện trong ảnh ở 100 epoch trước mà không có nhãn ground-truth tương ứng, nhãn đích của vị trí đó được gán là **Background (nền)**.
- Hàm mất mát phân loại (Classification Loss - BCE/Focal Loss) đã liên tục phạt nặng mô hình mỗi khi nó kích hoạt nơ-ron nhận diện dạng người, ép trọng số phân loại tại các vị trí đó về gần $0$.
- **Hệ quả ở Phương án B**: Sau 100 epochs, các trọng số ở lớp phân loại (Detection Head) đối với các đặc trưng "dáng người", "bánh xe máy" đã bị đóng băng ở mức định kiến âm rất sâu. Khi fine-tune lại, bộ tối ưu hóa (AdamW/SGD) phải mất từ 20 đến 40 epochs đầu chỉ để triệt tiêu độ lệch âm tính này (Unlearning Background Bias) trước khi thực sự học được đặc trưng dương.
- **Ưu thế của Phương án A**: Khi bắt đầu từ `yolov10s.pt` (vốn đã có sẵn nhận thức về Person, Bicycle, Motorcycle từ 80 lớp của COCO), mô hình chỉ cần chuyển giao miền (Domain Adaptation) từ ảnh tự nhiên sang ảnh đường phố BDD100K một cách mượt mà và tự nhiên nhất.

### 3.2. Cân bằng Gradient trong Cấu trúc Dual-Head của YOLOv10
YOLOv10 loại bỏ NMS trong quá trình inference nhờ cơ chế huấn luyện kép:
1. **One-to-many branch**: Cung cấp tín hiệu giám sát dồi dào để tối ưu hóa backbone và neck.
2. **One-to-one branch**: Đảm bảo mỗi đối tượng thực tế chỉ ghép cặp với đúng một dự đoán dương (Hungarian-style matching).

Nếu thực hiện Phương án B (Fine-tune 100 epochs từ `best.pt`):
- Các lớp xe hơi (`car`), xe tải (`truck`), biển báo (`traffic sign`) vốn đã đạt độ hội tụ rất cao, khiến gradient mất mát của các lớp này rất nhỏ ($\nabla L_{car} \approx 0$).
- Gradient chủ yếu xuất phát từ 3 lớp mới ($\nabla L_{vru} \gg 0$).
- Sự mất cân đối độ lớn gradient đột ngột này trong cơ chế One-to-one matching dễ gây hiện tượng **loạn gán nhãn cục bộ (Local Assignment Oscillation)**: bộ ghép cặp one-to-one có xu hướng ưu tiên gán các anchor dự đoán người đi bộ đè lên các dự đoán xe cộ ở các khu vực đông đúc, làm suy giảm đột ngột Precision của các lớp phương tiện vốn đang ổn định.

### 3.3. Rủi ro Quá khớp (Overfitting) khi Fine-tune Quá Dài (100 Epochs)
- Fine-tuning thường chỉ được thiết kế cho các chu kỳ ngắn (**10 - 20 epochs**) với tốc độ học nhỏ ($\text{lr} \approx 10^{-4}$ hoặc $10^{-5}$) nhằm mục đích tinh chỉnh nhẹ trọng số cho miền dữ liệu mới.
- Việc thực hiện **100 epochs đầy đủ** trên một mô hình đã hội tụ (`best.pt`) đồng nghĩa với việc đưa tổng số chu kỳ quét ảnh lên tới **200 epochs**.
- Dung lượng tham số của YOLOv10s là 8.0M tham số. Khi bị ép học 200 epochs trên cùng 70,000 ảnh BDD100K, nguy cơ mô hình chuyển từ "học đặc trưng tổng quát" sang "ghi nhớ từng điểm ảnh nhiễu trên tập train" (Memorization) là gần như chắc chắn. Hệ quả là mAP trên tập Train có thể rất cao nhưng mAP và Recall trên tập Test ngoài đời thực (như video KITTI) sẽ bị tụt dốc.

---

## 4. ĐÁNH GIÁ TÍNH HỢP LỆ VÀ MINH BẠCH HỌC THUẬT (ACADEMIC RIGOR)

Đối với một đề tài Khóa luận Tốt nghiệp Đại học / Báo cáo Nghiên cứu:

```mermaid
graph TD
    subgraph Phương_án_A [Phương Án A: Huấn Luyện Chuẩn Từ Đầu]
        A1["Pre-trained yolov10s.pt (COCO)"] --> A2["Train 100 Epochs (Full 10 nhãn BDD100K)"]
        A2 --> A3["Checkpoint best.pt Chuẩn"]
        A3 --> A4["Artifacts đồng nhất: Loss, PR Curve, Confusion Matrix trọn vẹn 100 Epochs"]
        A4 --> A5["Bảo vệ Hội đồng: 100% Minh bạch, Công bằng với 8 mô hình còn lại"]
    end

    subgraph Phương_án_B [Phương Án B: Fine-tune Tiếp Tục]
        B1["best.pt cũ (Đã train 100 Epochs, thiếu 3 nhãn)"] --> B2["Fine-tune 100 Epochs tiếp"]
        B2 --> B3["Checkpoint lai (Tổng 200 Epochs bất thường)"]
        B3 --> B4["Artifacts đứt đoạn: Đồ thị loss nhảy vọt, không khớp lịch sử 100 epoch đầu"]
        B4 --> B5["Bảo vệ Hội đồng: Bị chất vấn về tính công bằng thực nghiệm và Overfitting"]
    end
```

1. **Tính nhất quán của Biểu đồ Huấn luyện (Training Plots)**:
   - Ultralytics tự động sinh ra các tệp `results.png`, `results.csv`, `BoxPR_curve.png`, `confusion_matrix.png`.
   - Nếu train từ đầu 100 epochs, đồ thị sẽ có dạng chuẩn mực: loss giảm dần đều đặn, mAP50 và mAP50-95 tăng mượt mà theo hàm sigmoid/cosine từ epoch 1 đến 100.
   - Nếu fine-tune tiếp 100 epochs, đồ thị loss ở epoch 1 sẽ đột ngột nhảy vọt lên do xuất hiện 3 nhãn mới, gây khó khăn lớn trong việc trình bày báo cáo hoặc bị hội đồng đánh giá là dữ liệu thực nghiệm bất thường.

2. **Nguyên tắc "Biến số Độc lập" (Controlled Variables)**:
   - Toàn bộ 8 mô hình Baseline khác trong dự án (YOLOv8s, YOLOv9-C, RT-DETR, Faster R-CNN,...) đều được huấn luyện chuẩn 100 epochs.
   - Nếu YOLOv10s được train tích lũy 200 epochs, kết quả so sánh trên Bảng Pareto (TR-08) sẽ mất đi tính khách quan khoa học. Người phản biện có quyền cho rằng: *"YOLOv10s đạt kết quả cao hơn không phải vì kiến trúc tốt hơn, mà vì nó được train gấp đôi thời gian so với các mô hình khác"*.

---

## 5. ĐÁNH GIÁ VỀ THỜI GIAN VÀ TÀI NGUYÊN TÍNH TOÁN

Một lầm tưởng phổ biến là *"Fine-tuning sẽ nhanh hơn Train từ đầu"*. Tuy nhiên:
- **Nếu cùng chạy 100 epochs**: Tốc độ tính toán của GPU (Forward pass + Backward pass + Loss calculation) phụ thuộc hoàn toàn vào số lượng ảnh ($70,000$) và kích thước batch ($32$), **không phụ thuộc vào việc trọng số ban đầu là ngẫu nhiên hay đã hội tụ**.
- Do đó:
  $$\text{Thời gian Train from Scratch 100 epochs} \approx \text{Thời gian Fine-tune 100 epochs} \approx 11.2\text{ giờ}$$
- **Kết luận**: Cả hai phương án tiêu tốn tài nguyên và thời gian chạy GPU trên Kaggle là **hoàn toàn như nhau** (đều tiêu tốn khoảng $11$ giờ trong hạn mức $30$ giờ/tuần của 1 tài khoản Kaggle). 
- Vì vậy, việc bỏ ra 11 giờ để nhận lại một mô hình sạch, chuẩn học thuật 100% (Phương án A) có giá trị kỹ thuật vượt trội so với việc tiêu tốn 11 giờ cho một mô hình fine-tune tiềm ẩn rủi ro thiên lệch và quá khớp (Phương án B).

---

## 6. KẾT LUẬN VÀ KHUYẾN NGHỊ KỸ THUẬT

### 6.1. Kết luận dứt khoát
- **Phương án A (Train lại từ đầu 100 Epochs từ `yolov10s.pt`) là phương án vượt trội và chính xác nhất cả về mặt lý thuyết học máy lẫn thực tiễn công nghệ ADAS.**
- Nó loại bỏ hoàn toàn hiện tượng Negative Bias Drift, đảm bảo phân phối gradient đồng nhất, tránh được Overfitting và cung cấp trọn bộ artifacts minh bạch, chuẩn chỉnh để đưa vào Đề cương, Slide Review 1 và Khóa luận Tốt nghiệp.

### 6.2. Kế hoạch Hành động Đề xuất (Action Plan)
1. **Khắc phục triệt để code chuyển đổi nhãn**: Áp dụng từ điển ánh xạ `CLASS_ALIASES` vào `bdd100k.py` để nhặt đủ $100\%$ các bounding box của `person`, `motor`, `bike`.
2. **Khởi chạy Huấn luyện Độc lập cho YOLOv10s**:
   - Sử dụng checkpoint khởi tạo: `yolov10s.pt` (COCO).
   - Số epochs: `100`.
   - Batch size: `32` (hoặc `16` tùy VRAM).
   - Image size: `640x640`.
3. **Thu hoạch Deliverables**:
   - Xuất file trọng số chuẩn mực `best.pt` mới (đầy đủ 10 lớp).
   - Xuất trọn bộ đồ thị huấn luyện mới: `results.png`, `BoxPR_curve.png`, `confusion_matrix.png` có đầy đủ 10 lớp từ Person đến Train.
4. **Cập nhật Downstream Replay**:
   - Nạp `best.pt` mới vào Cell 7 của notebook chạy độc lập để trích xuất lại video demo `triet_independent_pipeline_demo.mp4` trên chuỗi KITTI sequence `0019`. Khi đó, toàn bộ người đi bộ trên vỉa hè và băng qua đường sẽ được nhận diện và bám vết mượt mà.
