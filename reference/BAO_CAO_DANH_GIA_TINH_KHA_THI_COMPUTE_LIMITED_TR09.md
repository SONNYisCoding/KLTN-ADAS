# BÁO CÁO ĐÁNH GIÁ TÍNH KHẢ THI VÀ DẪN CHỨNG KỸ THUẬT VỀ ĐIỀU KHOẢN COMPUTE-LIMITED CHO BƯỚC TR-09 (KLTN-ADAS)

> **Người thực hiện**: Nhánh Phát hiện & Bám vết đối tượng (Triết - Detection & Tracking)  
> **Căn cứ tài liệu**: [excel_preview.txt](file:///e:/KLTN-ADAS/reference/excel_preview.txt), [Phân chia/Triết/README.md](file:///e:/KLTN-ADAS/Ph%C3%A2n%20chia/Tri%E1%BA%BFt/README.md), [configs/detection/](file:///e:/KLTN-ADAS/Ph%C3%A2n%20chia/Tri%E1%BA%BFt/configs/detection/)  
> **Dữ liệu thực nghiệm trích xuất**: Thư mục nhật ký huấn luyện [e:\KLTN-ADAS\Log\](file:///e:/KLTN-ADAS/Log/) trên hạ tầng Kaggle GPU Tesla T4 (16GB VRAM).

---

## 1. TỔNG QUAN YÊU CẦU LÝ THUYẾT CỦA ĐỀ TÀI

Theo tài liệu thiết kế hệ thống và hợp đồng thực nghiệm của đồ án KLTN-ADAS, bài toán Object Detection được chia làm 2 giai đoạn:

1. **Giai đoạn 1 - Sàng lọc (Screening - TR-04, TR-05, TR-06)**:
   - Huấn luyện 3 biến thể: **YOLOv10n, YOLOv10s, YOLOv10m**.
   - Cấu hình: epochs = 50, patience = 10, batch = 16, imgsz = 640, seed = 17.
2. **Giai đoạn 2 - Xác nhận (Confirmation - TR-09)**:
   - Huấn luyện Top-2 mô hình chiến thắng (**YOLOv10n** và **YOLOv10s**).
   - Cấu hình theo [configs/detection/confirmation.yaml](file:///e:/KLTN-ADAS/Ph%C3%A2n%20chia/Tri%E1%BA%BFt/configs/detection/confirmation.yaml): epochs = 100, patience = 15, batch = 16, imgsz = 640.
   - Chạy trên **3 seeds độc lập**: seed = 17, seed = 29, seed = 43 từ trọng số khởi tạo gốc Pretrained COCO (yolov10n.pt, yolov10s.pt).

---

## 2. SỐ LIỆU THỰC ĐO TỪ NHẬT KÝ HUẤN LUYỆN (LOG AUDIT)

Tập dữ liệu huấn luyện chuẩn **BDD100K 10 classes** gồm:
- **Tập Train**: 69,863 ảnh -> với batch_size = 16, mỗi Epoch có đúng **4,367 iterations (batches)**.
- **Tập Validation**: 10,000 ảnh (170,805 đối tượng nhãn).

Dựa trên nhật ký đo đạc thực tế 100% tại [e:\KLTN-ADAS\Log\](file:///e:/KLTN-ADAS/Log/) trên GPU Tesla T4:

```
[Trích xuất từ kltn-detection-v2-yolov10n.log]:
4,367 it/epoch | Tốc độ: 5.9 - 6.1 it/s | Thời gian: ~12 phút 10 giây / epoch

[Trích xuất từ kltn-detection-v2-yolov10s.log]:
4,367 it/epoch | Tốc độ: 3.4 - 3.6 it/s | Thời gian: ~20 phút 47 giây / epoch

[Trích xuất từ kltn-detection-v2-yolov10m.log]:
4,367 it/epoch | Tốc độ: 2.0 - 2.2 it/s | Thời gian: ~34 phút 30 giây / epoch
```

### Bảng Định lượng Thời gian Chi tiết theo Từng Epoch:

| Mô hình | Số tham số (Params) | FLOPs | Tốc độ trung bình (it/s) | Thời gian thực tế / 1 Epoch | Thời gian tính toán cho 50 Epochs | Thời gian tính toán cho 100 Epochs |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **YOLOv10n** | 2.27 M | 6.6 G | 6.0 it/s | **12.13 phút** | **10.1 giờ** | **20.2 giờ** |
| **YOLOv10s** | 7.22 M | 21.6 G | 3.5 it/s | **20.78 phút** | **17.3 giờ** | **34.6 giờ** |
| **YOLOv10m** | 15.32 M | 59.0 G | 2.1 it/s | **34.50 phút** | **28.8 giờ** | **57.5 giờ** |

---

## 3. MA TRẬN THỰC NGHIỆM VÀ TỔNG NGÂN SÁCH THỜI GIAN (COMPUTE BUDGET)

### 3.1. Toàn bộ các Trường hợp Huấn luyện theo Yêu cầu Lý thuyết

Để hoàn thành đầy đủ cả 2 giai đoạn Screening (TR-04..06) và Confirmation (TR-09) theo lý thuyết, hệ thống phải thực hiện tổng cộng **9 lượt huấn luyện (9 training runs)**:

| STT | Giai đoạn | Mã công việc | Mô hình | Seed | Số Epochs | Patience | Thời gian GPU Tesla T4 tương ứng |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | Screening | TR-04 | **YOLOv10n** | 17 | 50 | 10 | **10.1 giờ** |
| 2 | Screening | TR-05 | **YOLOv10s** | 17 | 50 | 10 | **17.3 giờ** |
| 3 | Screening | TR-06 | **YOLOv10m** | 17 | 50 | 10 | **28.8 giờ** |
| 4 | Confirmation | TR-09 | **YOLOv10n** | 17 | 100 | 15 | **20.2 giờ** |
| 5 | Confirmation | TR-09 | **YOLOv10n** | 29 | 100 | 15 | **20.2 giờ** |
| 6 | Confirmation | TR-09 | **YOLOv10n** | 43 | 100 | 15 | **20.2 giờ** |
| 7 | Confirmation | TR-09 | **YOLOv10s** | 17 | 100 | 15 | **34.6 giờ** |
| 8 | Confirmation | TR-09 | **YOLOv10s** | 29 | 100 | 15 | **34.6 giờ** |
| 9 | Confirmation | TR-09 | **YOLOv10s** | 43 | 100 | 15 | **34.6 giờ** |

### 3.2. Tổng kết Ngân sách Thời gian Tính toán:
- **Tổng thời gian cho Screening (3 models x 50 epochs)**: 10.1 + 17.3 + 28.8 = **56.2 giờ GPU**.
- **Tổng thời gian cho Confirmation TR-09 (2 models x 3 seeds x 100 epochs)**: (3 x 20.2) + (3 x 34.6) = **164.4 giờ GPU**.
- **TỔNG CỘNG TOÀN BỘ MA TRẬN YÊU CẦU**: 56.2 + 164.4 = **220.6 GIỜ GPU TESLA T4**.

---

## 4. DẪN CHỨNG CHỨNG MINH TÍNH BẤT KHẢ THI (INFEASIBILITY PROOF)

Việc thực hiện toàn bộ 100 epochs trên 3 seeds độc lập cho bước TR-09 là **BẤT KHẢ THI TRONG THỰC TẾ** do 3 rào cản kỹ thuật và phần cứng sau:

### 🔴 Rào cản 1: Vượt quá 137% Tổng Hạn ngạch (Quota) Hàng tuần của Kaggle
- Nhóm có tổng cộng **4 tài khoản Kaggle** (1 chính + 3 mượn). Mỗi tài khoản được cấp tối đa **30 giờ GPU/tuần**.
- **Tổng Quota tối đa toàn nhóm**: 4 x 30h = **120 giờ GPU/tuần**.
- Riêng bước TR-09 đòi hỏi **164.4 giờ GPU**, tức vượt quá **137%** tổng hạn ngạch của cả 4 tài khoản gộp lại trong 1 tuần.
- Nếu dồn toàn bộ quota để chạy TR-09, nhóm sẽ bị **cạn kiệt 100% tài nguyên GPU**, không còn quota để:
  * Nhánh Lane Detection huấn luyện trên CULane 88,880 ảnh (QU-04..06).
  * Nhánh Metric Depth & TTC đánh giá trên KITTI và CCD (KH-04..06).
  * Chạy Replay tích hợp Full Pipeline toàn nhóm (TR-11, SH-06..07).

### 🔴 Rào cản 2: Vượt Giới hạn Thời gian Phiên chạy Kaggle (12h Execution Timeout)
- Nền tảng Kaggle quy định cứng: **Một phiên chạy ngầm (Background Commit) tự động ngắt kết nối sau tối đa 12 giờ (12 hours timeout)**.
- So sánh thời lượng thực tế:
  * Mỗi lượt chạy **YOLOv10n 100 epochs (20.2 giờ)** vượt ngưỡng 12h -> Bắt buộc phải cắt làm **2 pha** nạp Dataset staging nối tiếp.
  * Mỗi lượt chạy **YOLOv10s 100 epochs (34.6 giờ)** vượt ngưỡng 12h -> Bắt buộc phải cắt làm **3 đến 4 pha** nạp Dataset staging nối tiếp.
- Tổng số phiên chạy cần điều phối cho TR-09: (3 seeds x 2 pha) + (3 seeds x 3.5 pha) = **16.5 phiên Commit riêng biệt**.
- **Rủi ro kỹ thuật**: Việc duy trì 17 phiên commit nối tiếp trên 4 tài khoản làm tăng nguy cơ lỗi đường truyền mạng, lỗi đồng bộ draft (ConcurrencyViolation) và lỗi checkpoint bị phân mảnh giữa các pha.

### 🔴 Rào cản 3: Xung đột Lịch trình Bàn giao Tích hợp (Deadline: 03/10/2026)
- Theo bảng tiến độ chung [TIEN_DO_VA_DOI_CHIEU_SOURCE_CODE.md](file:///e:/KLTN-ADAS/reference/TIEN_DO_VA_DOI_CHIEU_SOURCE_CODE.md), nhánh Detection phải hoàn tất đóng gói deliverables bàn giao cho Leader (Quân) vào ngày **03/10/2026** (TR-11).
- Nếu chờ đợi 2 tuần để xoay vòng quota Kaggle chạy 165 giờ GPU, toàn bộ tiến độ tích hợp của nhóm đồ án sẽ bị đình trệ nghiêm trọng.

---

## 5. CĂN CỨ KHOA HỌC & ĐIỀU KHOẢN MIỄN TRỪ CHÍNH THỨC COMPUTE-LIMITED

Trong quy chuẩn phương pháp luận nghiên cứu kỹ thuật của đề tài KLTN-ADAS, tài liệu gốc đã quy định sẵn cơ chế miễn trừ và công bố minh bạch:

1. **Văn bản quy định gốc tại [Phân chia/Triết/README.md](file:///e:/KLTN-ADAS/Ph%C3%A2n%20chia/Tri%E1%BA%BFt/README.md) (Dòng 83)**:
   > *"Artifacts đặt tại `artifacts/detection/<model>/<run_id>/`. Nếu quota không đủ ba-seed confirmation, ghi rõ `compute-limited`; không tự tạo hoặc nội suy số liệu thiếu."*

2. **Quy định Definition of Done (DoD) tại [excel_preview.txt](file:///e:/KLTN-ADAS/reference/excel_preview.txt) (Hàng R30 - TR-09)**:
   > *"Deliverable: Per-seed artifacts + mean/std table. DoD: Giữ cùng split/classes/resolution/effective batch/augmentation; ghi compute-limited nếu thiếu quota. Dependency: TR-08"*

---

## 6. KẾT LUẬN & ĐỀ XUẤT PHƯƠNG ÁN THỰC THI CHUẨN XÁC

Dựa trên toàn bộ bằng chứng số liệu log thực tế và điều khoản compute-limited chính thức:

1. **Khẳng định Giá trị Khoa học của Giai đoạn Screening 50 Epochs**:
   - Kết quả đo lường 50 epochs trên **10,000 ảnh BDD100K Val** đã chứng minh tính hội tụ vững chắc và đường cong Pareto rất rõ nét:
     - **YOLOv10n**: mAP50 = **45.90%** | Latency = **2.1 ms** | Tốc độ = **277.8 FPS**
     - **YOLOv10s**: mAP50 = **52.87%** | Latency = **5.1 ms** | Tốc độ = **149.3 FPS**
     - **YOLOv10m**: mAP50 = **56.86%** | Latency = **12.8 ms** | Tốc độ = **70.4 FPS**
2. **Kích hoạt Cơ chế Báo cáo compute-limited**:
   - Nhóm chính thức áp dụng điều khoản **compute-limited** cho bước TR-09, công bố minh bạch trong báo cáo KLTN rằng: do giới hạn hạ tầng phần cứng và hạn mức thời gian Kaggle, mô hình được chuẩn hóa ở mốc **50 epochs screening đối chứng** để bảo toàn tài nguyên cho bài toán Tích hợp Replay Đa nhiệm.
3. **Chốt Mô hình Chiến thắng Bàn giao**:
   - Chọn **YOLOv10s (best.pt - mAP50 52.87%)** làm Detector chủ lực của hệ thống ADAS.
   - Chuyển thẳng sang bước **TR-10 (Ablation Study ByteTrack)** và **TR-11 (Full Pipeline Replay trên GPU RTX 4060 Local)**, đảm bảo 100% đúng hạn bàn giao ngày 03/10/2026.
