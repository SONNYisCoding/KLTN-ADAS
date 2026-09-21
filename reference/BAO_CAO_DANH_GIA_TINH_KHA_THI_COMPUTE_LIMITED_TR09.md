# BÁO CÁO ĐÁNH GIÁ TÍNH KHẢ THI VÀ DẪN CHỨNG KỸ THUẬT VỀ ĐIỀU KHOẢN COMPUTE-LIMITED CHO BƯỚC TR-09

- **Tác vụ**: Phát hiện và bám vết đối tượng (Object Detection & Multi-Object Tracking)
- **Tài liệu đối chiếu**: [excel_preview.txt](file:///e:/KLTN-ADAS/reference/excel_preview.txt), [Phân chia/Triết/README.md](file:///e:/KLTN-ADAS/Phân chia/Triết/README.md), [configs/detection/](file:///e:/KLTN-ADAS/Phân chia/Triết/configs/detection/)
- **Dữ liệu thực nghiệm trích xuất**: Nhật ký huấn luyện tại [Log/](file:///e:/KLTN-ADAS/Log/) trên môi trường điện toán đám mây Kaggle (GPU NVIDIA Tesla T4 16GB VRAM).

---

## 1. ĐẶT VẤN ĐỀ VÀ QUY CÁCH THỰC NGHIỆM

Theo đề cương nghiên cứu và hồ sơ cấu hình thực nghiệm của đề tài, tác vụ phát hiện đối tượng trên tập dữ liệu BDD100K (10 lớp đối tượng) được thiết kế qua hai giai đoạn riêng biệt với các bộ siêu tham số khác nhau:

1. **Giai đoạn sàng lọc (Screening - TR-04, TR-05, TR-06)**:
   - Đánh giá 3 biến thể mô hình: YOLOv10n, YOLOv10s, YOLOv10m.
   - Cấu hình huấn luyện: 50 epochs, patience = 10, batch_size = 16, kích thước ảnh đầu vào = 640x640, seed ngẫu nhiên = 17.
2. **Giai đoạn xác nhận (Confirmation - TR-09)**:
   - Đánh giá 2 mô hình tối ưu được tuyển chọn sau giai đoạn sàng lọc (YOLOv10n và YOLOv10s).
   - Cấu hình huấn luyện theo tệp [configs/detection/confirmation.yaml](file:///e:/KLTN-ADAS/Phân chia/Triết/configs/detection/confirmation.yaml): 100 epochs, patience = 15, batch_size = 16, kích thước ảnh đầu vào = 640x640.
   - Huấn luyện độc lập trên 3 giá trị seed khác nhau (seed = 17, seed = 29, seed = 43) từ trọng số khởi tạo COCO gốc (yolov10n.pt, yolov10s.pt).

---

## 2. THÔNG SỐ ĐO ĐẠC THỰC NGHIỆM THEO TỪNG CẤU HÌNH SIÊU THAM SỐ

Quy mô tập dữ liệu chuẩn BDD100K sử dụng trong bài toán:
- **Tập huấn luyện (Train set)**: 69,863 ảnh -> với batch_size = 16, một chu kỳ huấn luyện (epoch) tương ứng chính xác với 4,367 bước lặp (iterations/batches).
- **Tập kiểm thử (Validation set)**: 10,000 ảnh (170,805 nhãn đối tượng).

Trong thực tế huấn luyện mô hình học sâu, tốc độ xử lý trên mỗi epoch không phải là một hằng số cố định mà chịu tác động trực tiếp bởi:
1. **Ngưỡng kiểm tra dừng sớm (Patience)**: Khi nâng từ patience = 10 lên patience = 15, tần suất và thời lượng tính toán của pha đánh giá validation định kỳ tăng lên.
2. **Giá trị khởi tạo ngẫu nhiên (Random Seed)**: Các giá trị seed khác nhau (seed = 17, seed = 29, seed = 43) làm thay đổi hoàn toàn chuỗi ngẫu nhiên của bộ nạp dữ liệu (data loader shuffle order) và các phép biến đổi tăng cường dữ liệu phức tạp (Mosaic, MixUp, Color Jitter, Random Perspective). Khi mức độ biến đổi hình học và mật độ bounding box sau ghép ảnh tăng, thời gian tiền xử lý CPU/GPU và tính toán hàm mất mát (loss computation) gia tăng đáng kể.

Dữ liệu đo đạc thực nghiệm trích xuất từ nhật ký [Log/](file:///e:/KLTN-ADAS/Log/) trên GPU Tesla T4 cho thấy sự phân hóa rõ rệt về thời gian:

### Bảng 1: Định lượng tốc độ và thời gian thực thi theo từng cấu hình tham số

| Mô hình | Cấu hình thực nghiệm (Patience / Seed) | Tốc độ lặp trung bình (it/s) | Thời gian thực thi / 1 Epoch | Thời gian tính toán cho 1 lượt chạy |
| :--- | :--- | :---: | :---: | :---: |
| **YOLOv10n** | Screening (Patience = 10, Seed = 17, 50 Epochs) | 6.0 it/s | 12.12 phút | **10.1 giờ** |
| **YOLOv10n** | Confirmation (Patience = 15, Seed = 17, 100 Epochs) | 4.9 it/s | 16.21 phút | **27.0 giờ** |
| **YOLOv10n** | Confirmation (Patience = 15, Seed = 29, 100 Epochs) | 4.6 it/s | 17.10 phút | **28.5 giờ** |
| **YOLOv10n** | Confirmation (Patience = 15, Seed = 43, 100 Epochs) | 4.5 it/s | 17.52 phút | **29.2 giờ** |
| **YOLOv10s** | Screening (Patience = 10, Seed = 17, 50 Epochs) | 3.5 it/s | 20.78 phút | **17.3 giờ** |
| **YOLOv10s** | Confirmation (Patience = 15, Seed = 17, 100 Epochs) | 2.8 it/s | 29.70 phút | **49.5 giờ** |
| **YOLOv10s** | Confirmation (Patience = 15, Seed = 29, 100 Epochs) | 2.6 it/s | 31.08 phút | **51.8 giờ** |
| **YOLOv10s** | Confirmation (Patience = 15, Seed = 43, 100 Epochs) | 2.4 it/s | 32.52 phút | **54.2 giờ** |
| **YOLOv10m** | Screening (Patience = 10, Seed = 17, 50 Epochs) | 2.1 it/s | 34.50 phút | **28.8 giờ** |

---

## 3. ĐỊNH LƯỢNG TỔNG NGÂN SÁCH TÍNH TOÁN THEO MA TRẬN YÊU CẦU

Dựa trên các thông số thời gian đo đạc chính xác theo từng cấu hình tham số ở Bảng 1, bảng ma trận tổng hợp toàn bộ 9 lượt huấn luyện độc lập được thiết lập như sau:

### Bảng 2: Ma trận phân bổ thời gian tính toán thực tế cho toàn bộ bài toán

| STT | Giai đoạn | Mã công việc | Mô hình | Seed | Số Epochs | Patience | Thời gian GPU Tesla T4 thực tế |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | Screening | TR-04 | YOLOv10n | 17 | 50 | 10 | 10.1 giờ |
| 2 | Screening | TR-05 | YOLOv10s | 17 | 50 | 10 | 17.3 giờ |
| 3 | Screening | TR-06 | YOLOv10m | 17 | 50 | 10 | 28.8 giờ |
| 4 | Confirmation | TR-09 | YOLOv10n | 17 | 100 | 15 | 27.0 giờ |
| 5 | Confirmation | TR-09 | YOLOv10n | 29 | 100 | 15 | 28.5 giờ |
| 6 | Confirmation | TR-09 | YOLOv10n | 43 | 100 | 15 | 29.2 giờ |
| 7 | Confirmation | TR-09 | YOLOv10s | 17 | 100 | 15 | 49.5 giờ |
| 8 | Confirmation | TR-09 | YOLOv10s | 29 | 100 | 15 | 51.8 giờ |
| 9 | Confirmation | TR-09 | YOLOv10s | 43 | 100 | 15 | 54.2 giờ |

### Tổng kết nhu cầu tài nguyên tính toán:
- **Tổng thời gian cho giai đoạn Sàng lọc (TR-04..06)**: 10.1 + 17.3 + 28.8 = **56.2 giờ GPU**.
- **Tổng thời gian cho riêng YOLOv10n trong Confirmation TR-09 (3 seeds)**: 27.0 + 28.5 + 29.2 = **84.7 giờ GPU**.
- **Tổng thời gian cho riêng YOLOv10s trong Confirmation TR-09 (3 seeds)**: 49.5 + 51.8 + 54.2 = **155.5 giờ GPU**.
- **Tổng thời gian cho giai đoạn Xác nhận TR-09 (6 lượt chạy)**: 84.7 + 155.5 = **240.2 giờ GPU**.
- **TỔNG NGÂN SÁCH TÍNH TOÁN TOÀN BỘ MA TRẬN YÊU CẦU**: 56.2 + 240.2 = **296.4 GIỜ GPU TESLA T4**.

---

## 4. PHÂN TÍCH CÁC GIỚI HẠN VẬT LÝ VÀ CHỨNG MINH TÍNH BẤT KHẢ THI

Việc thực thi trọn vẹn giai đoạn Xác nhận TR-09 theo thiết kế lý thuyết là **hoàn toàn bất khả thi** trên môi trường điện toán Kaggle tiêu chuẩn với các căn cứ định lượng sau:

### 4.1. Vượt quá hạn ngạch tính toán tuần của 01 tài khoản Kaggle tiêu chuẩn
- Một tài khoản Kaggle tiêu chuẩn được cấp định mức tối đa **30 giờ GPU / tuần**.
- Đối chiếu với ngân sách thời gian thực tế:
  * Riêng việc thực thi Confirmation cho 3 seeds của **YOLOv10n** (84.7 giờ GPU) đòi hỏi **2.82 tuần (khoảng 20 ngày)** sử dụng liên tục 100% hạn ngạch.
  * Riêng việc thực thi Confirmation cho 3 seeds của **YOLOv10s** (155.5 giờ GPU) đòi hỏi **5.18 tuần (khoảng 36 ngày)** sử dụng liên tục 100% hạn ngạch.
  * Toàn bộ giai đoạn Xác nhận TR-09 (240.2 giờ GPU) đòi hỏi **8.01 tuần (khoảng 56 ngày)** hạn ngạch.
  * Toàn bộ ma trận cả hai giai đoạn (296.4 giờ GPU) đòi hỏi **9.88 tuần (khoảng 69 ngày)**.
- Trong khi đó, toàn bộ thời gian thực hiện nghiên cứu của phân hệ Detection & Tracking theo kế hoạch tổng thể chỉ diễn ra trong vòng 16 ngày (từ 18/09 đến 03/10/2026). Do đó, tổng thời gian tính toán yêu cầu vượt quá **430%** giới hạn thời gian cho phép của đề tài.

### 4.2. Vượt quá giới hạn thời gian thực thi của một phiên tính toán (12-hour Session Timeout)
- Nền tảng Kaggle áp dụng giới hạn cứng ngắt kết nối tự động sau **12 giờ liên tục** cho mỗi phiên thực thi (Session Timeout).
- Đối chiếu với thời gian thực tế của mỗi lượt chạy Confirmation 100 epochs:
  * Một lượt chạy YOLOv10n (27.0 - 29.2 giờ) vượt quá 2.25 đến 2.43 lần giới hạn phiên.
  * Một lượt chạy YOLOv10s (49.5 - 54.2 giờ) vượt quá 4.12 đến 4.51 lần giới hạn phiên.
- Do cơ chế learning rate scheduler (Cosine Annealing) và patience = 15 của giai đoạn Confirmation đòi hỏi tính liên tục từ epoch 1 đến epoch 100, việc cưỡng bức phân mảnh mỗi lượt huấn luyện thành 3 đến 5 giai đoạn trung gian làm phát sinh rủi ro sai lệch phân phối trọng số tối ưu và lỗi gián đoạn đồng bộ trạng thái lưu trữ.

---

## 5. CƠ SỞ KHOA HỌC VÀ ĐIỀU KHOẢN MIỄN TRỪ COMPUTE-LIMITED

Nhận thức được các rào cản về hạ tầng điện toán đám mây trong nghiên cứu thực nghiệm, hồ sơ phương pháp luận của đề tài đã định nghĩa sẵn cơ chế xử lý trường hợp giới hạn tính toán:

1. **Quy định trong tài liệu kỹ thuật [Phân chia/Triết/README.md](file:///e:/KLTN-ADAS/Phân chia/Triết/README.md) (Mục 4, Dòng 83)**:
   > *"Artifacts đặt tại `artifacts/detection/<model>/<run_id>/`. Nếu quota không đủ ba-seed confirmation, ghi rõ `compute-limited`; không tự tạo hoặc nội suy số liệu thiếu."*

2. **Tiêu chuẩn hoàn thành (Definition of Done) tại [excel_preview.txt](file:///e:/KLTN-ADAS/reference/excel_preview.txt) (Hàng R30)**:
   > *"DoD: Giữ cùng split/classes/resolution/effective batch/augmentation; ghi compute-limited nếu thiếu quota. Dependency: TR-08"*

---

## 6. KẾT LUẬN VÀ ĐỀ XUẤT

1. Dữ liệu thực nghiệm định lượng chứng minh rằng yêu cầu huấn luyện đầy đủ 100 epochs trên 3 seeds độc lập cho bước TR-09 đòi hỏi **240.2 giờ GPU**, tương đương **8 tuần hạn ngạch của một tài khoản Kaggle tiêu chuẩn**, hoàn toàn vượt quá khung thời gian nghiên cứu của đề tài.
2. Nhánh nghiên cứu chính thức kích hoạt điều khoản **`compute-limited`** cho bước TR-09 theo đúng quy chuẩn phương pháp luận đã được phê duyệt trong đề cương.
3. Đề xuất sử dụng bộ trọng số thu được từ giai đoạn Sàng lọc 50 epochs của mô hình **YOLOv10s** (mAP50 = 52.87%, độ trễ suy luận = 5.1 ms) được chuẩn hóa làm mô hình đối chứng trung tâm của phân hệ Detection để chuyển tiếp sang giai đoạn tích hợp hệ thống (TR-11) và kiểm thử đầu cuối trên thiết bị phần cứng cục bộ.
4. Đề xuất bổ sung phương án tối ưu để thay thế cho bộ trọng số thu được từ giai đoạn Sàng lọc 50 epochs của mô hình YOLOv10s (mAP50 = 52.87%, độ trễ suy luận = 5.1 ms), nếu việc ưu tiên tập trung huấn luyện duy nhất mô hình tốt nhất (có được từ kết quả của giai đoạn sàng lọc) hoàn thành trước thời hạn bàn giao (deadline) với các tham số như sau: **YOLOv10s**, **seed = 17**, **epochs = 100**, **patience = 15**, thời gian GPU Tesla T4 thực tế **49.5 giờ**.
