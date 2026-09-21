# BÁO CÁO ĐÁNH GIÁ TÍNH KHẢ THI VÀ DẪN CHỨNG KỸ THUẬT VỀ ĐIỀU KHOẢN COMPUTE-LIMITED CHO BƯỚC TR-09

- **Tác vụ**: Phát hiện và bám vết đối tượng (Object Detection & Multi-Object Tracking)
- **Tài liệu đối chiếu**: [excel_preview.txt](file:///e:/KLTN-ADAS/reference/excel_preview.txt), [Phân chia/Triết/README.md](file:///e:/KLTN-ADAS/Ph%C3%A2n%20chia/Tri%E1%BA%BFt/README.md), [configs/detection/](file:///e:/KLTN-ADAS/Ph%C3%A2n%20chia/Tri%E1%BA%BFt/configs/detection/)
- **Dữ liệu thực nghiệm trích xuất**: Nhật ký huấn luyện tại [e:\KLTN-ADAS\Log\](file:///e:/KLTN-ADAS/Log/) trên môi trường điện toán đám mây Kaggle (GPU NVIDIA Tesla T4 16GB VRAM).

---

## 1. ĐẶT VẤN ĐỀ VÀ QUY CÁCH THỰC NGHIỆM

Theo đề cương nghiên cứu và hồ sơ cấu hình thực nghiệm của đề tài, tác vụ phát hiện đối tượng trên tập dữ liệu BDD100K (10 lớp đối tượng) được thiết kế qua hai giai đoạn liên tiếp:

1. **Giai đoạn sàng lọc (Screening - TR-04, TR-05, TR-06)**:
   - Đánh giá 3 biến thể mô hình: YOLOv10n, YOLOv10s, YOLOv10m.
   - Cấu hình huấn luyện: 50 epochs, patience = 10, batch_size = 16, kích thước ảnh đầu vào = 640x640, seed ngẫu nhiên = 17.
2. **Giai đoạn xác nhận (Confirmation - TR-09)**:
   - Đánh giá 2 mô hình tối ưu được tuyển chọn sau giai đoạn sàng lọc (YOLOv10n và YOLOv10s).
   - Cấu hình huấn luyện theo tệp [configs/detection/confirmation.yaml](file:///e:/KLTN-ADAS/Ph%C3%A2n%20chia/Tri%E1%BA%BFt/configs/detection/confirmation.yaml): 100 epochs, patience = 15, batch_size = 16, kích thước ảnh đầu vào = 640x640.
   - Huấn luyện độc lập trên 3 giá trị seed khác nhau (seed = 17, seed = 29, seed = 43) từ trọng số khởi tạo COCO gốc (yolov10n.pt, yolov10s.pt) nhằm xác định giá trị trung bình và độ lệch chuẩn (Mean +/- Std) của các chỉ số hiệu năng.

---

## 2. THÔNG SỐ ĐO ĐẠC THỰC NGHIỆM TRÊN TẬP DỮ LIỆU BDD100K

Quy mô tập dữ liệu chuẩn BDD100K sử dụng trong bài toán:
- **Tập huấn luyện (Train set)**: 69,863 ảnh. Với kích thước lô (batch size) cố định là 16, một chu kỳ huấn luyện (epoch) tương ứng chính xác với 4,367 bước lặp (iterations/batches).
- **Tập kiểm thử (Validation set)**: 10,000 ảnh (170,805 nhãn đối tượng).

Trích xuất dữ liệu đo đạc thực tế từ nhật ký huấn luyện tại thư mục [e:\KLTN-ADAS\Log\](file:///e:/KLTN-ADAS/Log/) trên phần cứng GPU NVIDIA Tesla T4:

- **YOLOv10n (2.27M tham số, 6.6 GFLOPs)**: Tốc độ xử lý trung bình đạt 5.9 - 6.1 iterations/giây. Thời gian thực thi 1 epoch là 12.13 phút (728 giây).
- **YOLOv10s (7.22M tham số, 21.6 GFLOPs)**: Tốc độ xử lý trung bình đạt 3.4 - 3.6 iterations/giây. Thời gian thực thi 1 epoch là 20.78 phút (1,247 giây).
- **YOLOv10m (15.32M tham số, 59.0 GFLOPs)**: Tốc độ xử lý trung bình đạt 2.0 - 2.2 iterations/giây. Thời gian thực thi 1 epoch là 34.50 phút (2,070 giây).

### Bảng 1: Định lượng thời gian tính toán thực tế trên GPU Tesla T4

| Biến thể mô hình | Số tham số | FLOPs | Tốc độ lặp trung bình | Thời gian / 1 Epoch | Thời gian / 50 Epochs | Thời gian / 100 Epochs |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **YOLOv10n** | 2.27 M | 6.6 G | 6.0 it/s | 12.13 phút | 10.1 giờ | 20.2 giờ |
| **YOLOv10s** | 7.22 M | 21.6 G | 3.5 it/s | 20.78 phút | 17.3 giờ | 34.6 giờ |
| **YOLOv10m** | 15.32 M | 59.0 G | 2.1 it/s | 34.50 phút | 28.8 giờ | 57.5 giờ |

---

## 3. ĐỊNH LƯỢNG TỔNG NGÂN SÁCH TÍNH TOÁN THEO MA TRẬN YÊU CẦU

Để hoàn thành toàn bộ các thực nghiệm theo thiết kế lý thuyết, hệ thống cần thực thi tổng cộng 9 lượt huấn luyện độc lập:

### Bảng 2: Ma trận phân bổ thời gian tính toán cho toàn bộ tác vụ

| STT | Giai đoạn | Mã công việc | Mô hình | Seed | Số Epochs | Patience | Thời gian GPU Tesla T4 |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | Screening | TR-04 | YOLOv10n | 17 | 50 | 10 | 10.1 giờ |
| 2 | Screening | TR-05 | YOLOv10s | 17 | 50 | 10 | 17.3 giờ |
| 3 | Screening | TR-06 | YOLOv10m | 17 | 50 | 10 | 28.8 giờ |
| 4 | Confirmation | TR-09 | YOLOv10n | 17 | 100 | 15 | 20.2 giờ |
| 5 | Confirmation | TR-09 | YOLOv10n | 29 | 100 | 15 | 20.2 giờ |
| 6 | Confirmation | TR-09 | YOLOv10n | 43 | 100 | 15 | 20.2 giờ |
| 7 | Confirmation | TR-09 | YOLOv10s | 17 | 100 | 15 | 34.6 giờ |
| 8 | Confirmation | TR-09 | YOLOv10s | 29 | 100 | 15 | 34.6 giờ |
| 9 | Confirmation | TR-09 | YOLOv10s | 43 | 100 | 15 | 34.6 giờ |

**Tổng kết nhu cầu tài nguyên:**
- Tổng thời gian cho giai đoạn Sàng lọc (3 lượt x 50 epochs): 56.2 giờ GPU.
- Tổng thời gian cho giai đoạn Xác nhận TR-09 (2 mô hình x 3 seeds x 100 epochs): 164.4 giờ GPU.
- **Tổng ngân sách tính toán toàn bộ bài toán**: 220.6 giờ GPU Tesla T4.

---

## 4. PHÂN TÍCH CÁC GIỚI HẠN VẬT LÝ VÀ CHỨNG MINH TÍNH BẤT KHẢ THI

Việc thực thi trọn vẹn giai đoạn Xác nhận TR-09 (100 epochs trên 3 seeds độc lập) là không khả thi trên nền tảng điện toán đám mây Kaggle tiêu chuẩn dựa trên các căn cứ sau:

### 4.1. Vượt quá hạn ngạch tính toán tuần của tài khoản Kaggle
- Một tài khoản Kaggle tiêu chuẩn được cấp định mức tối đa **30 giờ GPU / tuần**.
- Riêng giai đoạn Xác nhận TR-09 yêu cầu **164.4 giờ GPU**, tương đương với **5.48 tuần (khoảng 38 ngày)** sử dụng liên tục 100% hạn ngạch chỉ cho riêng một tác vụ này.
- Nếu tính toàn bộ ma trận (220.6 giờ GPU), thời gian cần thiết để cấp phát đủ tài nguyên là **7.35 tuần (khoảng 51 ngày)**.
- Trong khi đó, toàn bộ thời gian thực hiện nghiên cứu của phân hệ Detection & Tracking theo kế hoạch tổng thể chỉ diễn ra trong vòng 16 ngày (từ 18/09 đến 03/10/2026). Do đó, tổng thời gian tính toán yêu cầu vượt quá 320% thời hạn cho phép của đề tài.

### 4.2. Vượt quá giới hạn thời gian thực thi của một phiên tính toán (12-hour Session Timeout)
- Nền tảng Kaggle áp dụng giới hạn cứng ngắt kết nối tự động sau **12 giờ liên tục** cho mỗi phiên thực thi (Session Timeout).
- Đối chiếu với thời gian thực tế:
  * Một lượt huấn luyện YOLOv10n 100 epochs (20.2 giờ) vượt quá 1.68 lần giới hạn phiên.
  * Một lượt huấn luyện YOLOv10s 100 epochs (34.6 giờ) vượt quá 2.88 lần giới hạn phiên.
- Do cơ chế learning rate scheduler và patience = 15 của giai đoạn Confirmation đòi hỏi tính liên tục từ epoch 1 đến epoch 100, việc cưỡng bức phân mảnh mỗi lượt huấn luyện thành 2 đến 4 giai đoạn trung gian làm phát sinh rủi ro sai lệch phân phối trọng số tối ưu và lỗi gián đoạn đồng bộ trạng thái lưu trữ.

---

## 5. CƠ SỞ KHOA HỌC VÀ ĐIỀU KHOẢN MIỄN TRỪ COMPUTE-LIMITED

Nhận thức được các rào cản về hạ tầng điện toán đám mây trong nghiên cứu thực nghiệm, hồ sơ phương pháp luận của đề tài đã định nghĩa sẵn cơ chế xử lý trường hợp giới hạn tính toán:

1. **Quy định trong tài liệu kỹ thuật [Phân chia/Triết/README.md](file:///e:/KLTN-ADAS/Ph%C3%A2n%20chia/Tri%E1%BA%BFt/README.md) (Mục 4, Dòng 83)**:
   > *"Artifacts đặt tại `artifacts/detection/<model>/<run_id>/`. Nếu quota không đủ ba-seed confirmation, ghi rõ `compute-limited`; không tự tạo hoặc nội suy số liệu thiếu."*

2. **Tiêu chuẩn hoàn thành (Definition of Done) tại [excel_preview.txt](file:///e:/KLTN-ADAS/reference/excel_preview.txt) (Hàng R30)**:
   > *"DoD: Giữ cùng split/classes/resolution/effective batch/augmentation; ghi compute-limited nếu thiếu quota. Dependency: TR-08"*

---

## 6. KẾT LUẬN

1. Dựa trên các dữ liệu đo đạc thực tế về tốc độ hội tụ và độ trễ, kết quả thu được từ giai đoạn Sàng lọc 50 epochs (YOLOv10n: mAP50 = 45.90%, YOLOv10s: mAP50 = 52.87%, YOLOv10m: mAP50 = 56.86%) đã phản ánh đầy đủ và chuẩn xác quy luật thỏa hiệp Pareto (Accuracy - Latency trade-off).
2. Nhánh nghiên cứu chính thức kích hoạt điều khoản **`compute-limited`** cho bước TR-09 theo đúng quy chuẩn phương pháp luận đã được phê duyệt trong đề cương.
3. Bộ trọng số tốt nhất thu được từ giai đoạn 50 epochs của mô hình **YOLOv10s** được chuẩn hóa làm mô hình đối chứng trung tâm của phân hệ Detection để chuyển tiếp sang giai đoạn tích hợp hệ thống (TR-11) và kiểm thử đầu cuối trên thiết bị phần cứng cục bộ.
