# GIẢI THÍCH Ý NGHĨA SIÊU THAM SỐ HUẤN LUYỆN VÀ BẢN CHẤT TỆP TRỌNG SỐ BEST.PT TRONG PIPELINE ADAS

- **Tác vụ**: Phát hiện và bám vết đối tượng (Object Detection & Multi-Object Tracking)
- **Tài liệu tham chiếu**: [CONG_VIEC_TRIET_DETECTION_TRACKING.md](file:///e:/KLTN-ADAS/reference/CONG_VIEC_TRIET_DETECTION_TRACKING.md)
- **Nội dung trọng tâm**: Giải thích chi tiết các siêu tham số huấn luyện (`SEED=17`, `EPOCHS=100`, `PATIENCE=15`, `IMGSZ=640`, `BATCH=16`) và bản chất tệp trọng số tối ưu (`best.pt`) kèm ví dụ trực quan.

---

## 1. GIẢI THÍCH CHI TIẾT CÁC SIÊU THAM SỐ HUẤN LUYỆN

Hình tượng hóa: Quá trình huấn luyện giống như **một học viên đang ôn luyện bộ đề 70.000 tình huống giao thông BDD100K** để chuẩn bị cho kỳ sát hạch lái xe tự hành.

```
┌────────────────────────────────────────────────────────────────────────┐
│                        TẬP DỮ LIỆU BDD100K                            │
│                  (69.863 ảnh huấn luyện thực tế)                       │
└──────────────────────────────────┬─────────────────────────────────────┘
                                   │
                     ┌─────────────▼─────────────┐
                     │     BATCH = 16 ảnh        │  (Nạp từng xấp nhỏ vào GPU)
                     │ (4.367 bước cập nhật/vòng)│
                     └─────────────┬─────────────┘
                                   │
                     ┌─────────────▼─────────────┐
                     │    EPOCHS = 100 vòng      │  (Ôn luyện tối đa 100 lượt)
                     └─────────────┬─────────────┘
                                   │
      ┌────────────────────────────┴────────────────────────────┐
      ▼                                                         ▼
[PATIENCE = 15]                                           [SEED = 17]
Sau 15 vòng liên tiếp không                             Mã hạt giống toán học
vượt kỷ lục mAP trên tập val:                           khởi tạo chuỗi số ngẫu nhiên;
Tự động ngắt (Early Stopping)                           đảm bảo tái lập 100%.
```

### 1.1. `BATCH = 16` (Kích thước lô xử lý mỗi bước lặp)
- **Ví dụ trực quan**: Bộ đề có gần 70.000 câu hỏi. Học viên không thể làm từng câu một rồi lật đáp án (quá chậm), cũng không thể làm một lèo 70.000 câu rồi mới chấm điểm (não bị quá tải). Thay vào đó, học viên chia thành từng tập **16 câu một lần**. Làm xong 16 câu, học viên nhìn đáp án, rút kinh nghiệm sửa sai một lần, rồi mới lấy tiếp 16 câu tiếp theo.
- **Bản chất kỹ thuật**: Bộ nhớ VRAM của GPU Tesla T4 (16GB) có giới hạn. `BATCH = 16` quy định GPU nạp đúng 16 tensor ảnh vào bộ nhớ, tính toán forward pass, đo hàm mất mát trung bình, và thực hiện lan truyền ngược (Backpropagation) để cập nhật trọng số một lần.
  $$\text{Số bước lặp trong 1 Epoch} = \frac{69.863 \text{ ảnh}}{16} \approx 4.367 \text{ iterations}.$$

### 1.2. `EPOCHS = 100` (Tổng số vòng ôn tập tối đa)
- **Ví dụ trực quan**: Học viên học hết toàn bộ 70.000 câu hỏi (qua 4.367 tập nhỏ) thì hoàn thành 1 vòng ôn tập. `EPOCHS = 100` là kế hoạch cho phép học viên lặp lại chu trình ôn tập toàn bộ tài liệu tối đa 100 lần.
- **Bản chất kỹ thuật**: 1 Epoch tương ứng với việc toàn bộ tập dữ liệu đã được mô hình quan sát và tối ưu đúng 1 lần. 100 Epochs là ngưỡng đủ lớn để thuật toán suy giảm tốc độ học (Cosine Annealing LR Scheduler) đưa trọng số về vùng cực tiểu tối ưu toàn cục.

### 1.3. `PATIENCE = 15` (Tính kiên nhẫn kiểm tra dừng sớm - Early Stopping)
- **Ví dụ trực quan**: Cứ sau mỗi vòng học, học viên phải làm bài thi thử trên 10.000 câu độc lập (tập Validation) để chấm điểm:
  * Giả sử tại vòng 70, học viên đạt điểm kỷ lục **85/100 điểm**.
  * Từ vòng 71 đến vòng 85 (trải qua đúng **15 vòng liên tiếp**), điểm thi thử chỉ đạt 84 hoặc 84.5 điểm, **không một lần nào vượt qua được kỷ lục 85 điểm**.
  * Người giám sát nhận định học viên đã chạm ngưỡng bão hòa (học thêm dễ bị học vẹt - *overfitting*), lập tức ra lệnh **dừng ôn luyện sớm tại vòng 85**, lấy kết quả tốt nhất của vòng 70 đem đi thi.
- **Bản chất kỹ thuật**: Cứ sau mỗi epoch, YOLO đánh giá chỉ số mAP trên 10.000 ảnh val. Nếu sau 15 epochs liên tiếp chỉ số này không vượt qua giá trị tốt nhất từng ghi nhận, quá trình huấn luyện tự động ngắt nhằm bảo vệ tài nguyên tính toán.

### 1.4. `IMGSZ = 640` (Kích thước chuẩn hóa ảnh đầu vào)
- **Ví dụ trực quan**: Ảnh từ camera hành trình BDD100K có kích thước gốc HD $1280 \times 720$. Nếu để nguyên, mắt học viên quét rất chậm. Toàn bộ ảnh được thu phóng và đệm viền (letterbox) về dạng vuông chuẩn **$640 \times 640$ pixel**.
- **Bản chất kỹ thuật**: 640x640 là tỷ lệ cân bằng tối ưu giữa độ nét nhận diện vật thể nhỏ (đèn tín hiệu, người đi bộ từ xa) và tốc độ xử lý thời gian thực trên chip nhúng Jetson Orin Nano. Nếu tăng lên 1280, GPU sẽ tràn VRAM (OOM); nếu giảm xuống 320, độ chính xác nhận diện vật thể xa giảm nghiêm trọng.

### 1.5. `SEED = 17` (Bản chất toán học của hạt giống ngẫu nhiên)

> [!IMPORTANT]
> **Khẳng định chuẩn xác**: `SEED = 17` **KHÔNG PHẢI** là "cách xáo trộn thứ 17" của 69.863 bức ảnh.

* **Vì sao không thể có "cách xáo trộn thứ 17"?**
  Số hoán vị của 69.863 bức ảnh là $69.863!$ (một con số có hàng trăm nghìn chữ số). Hệ điều hành và phần mềm không thể lưu trữ một danh bạ liệt kê các cách xáo trộn từ số 1 đến số 17.
* **Bản chất toán học của con số 17**:
  Trong máy tính, các thuật toán không thể tự tạo ra sự ngẫu nhiên tuyệt đối mà sử dụng **Bộ sinh số giả ngẫu nhiên** (Pseudo-Random Number Generator - PRNG). 
  * Đây là một cỗ máy toán học xác định: khi đưa vào một con số ban đầu (gọi là **Seed / Hạt mầm**), cỗ máy sẽ thực hiện các phép biến đổi toán học để xuất ra một chuỗi số trông như ngẫu nhiên: $s_1, s_2, s_3, \dots$
  * Con số **`17`** là chiếc chìa khóa khởi động cỗ máy. Vì cỗ máy hoạt động theo quy tắc xác định, nên **cứ hễ nạp vào số 17, chuỗi số sinh ra sẽ giống nhau 100% qua mọi lần chạy trên bất kỳ máy tính nào**.
* **Chuỗi số ngẫu nhiên từ `SEED = 17` điều khiển những gì?**
  1. **Thứ tự xáo trộn ảnh qua từng Epoch**: Epoch 1 xáo theo quy luật $R_1$, Epoch 2 xáo theo quy luật $R_2$ (mỗi epoch thứ tự đều khác nhau, nhưng quy luật biến đổi qua 100 epoch được lặp lại y hệt nếu chạy lại lần sau).
  2. **Các phép tăng cường hình học (Mosaic, MixUp)**: Cắt ảnh ở tọa độ nào, xoay nghiêng bao nhiêu độ, ghép 4 ảnh nào với nhau.
  3. **Biến đổi màu sắc (Color Jitter / HSV)**: Mức độ tăng sáng, bão hòa màu của từng ảnh.
* **Tác dụng**: Cố định `SEED = 17` giúp triệt tiêu hoàn toàn yếu tố may rủi, đảm bảo tính công bằng tuyệt đối khi so sánh năng lực giữa YOLOv10n, YOLOv10s và YOLOv10m.

---

## 2. BẢN CHẤT TỆP TRỌNG SỐ `BEST.PT` VÀ VAI TRÒ TRONG PIPELINE ADAS

### 2.1. Tệp `best.pt` chứa những gì bên trong?
- **Hình tượng hóa**: Nếu quá trình huấn luyện là 100 vòng học tập, thì `best.pt` chính là **"Bản chụp đông lạnh bộ não ở phong độ đỉnh cao nhất"** của người học viên tại vòng thi thử đạt điểm kỷ lục.
- **Thành phần kỹ thuật bên trong tệp**:
  1. **Ma trận trọng số mạng nơ-ron (State Dictionary)**: Gồm khoảng **8,07 triệu tham số** (với YOLOv10s), tương ứng khoảng 16 MB dữ liệu nhị phân. Đây là các hệ số lọc tích chập đại diện cho các đặc trưng thị giác (cạnh góc, bánh xe, mặt kính, biển báo...).
  2. **Kiến trúc mạng (Model Architecture)**: Bản vẽ các kết nối giữa các khối xử lý và các đầu phát hiện (One-to-One Head cho suy luận trực tiếp không cần NMS).
  3. **Từ điển phân loại (Class Metadata)**: 10 nhãn đối tượng chuẩn BDD100K:
     `{0: pedestrian, 1: rider, 2: car, 3: truck, 4: bus, 5: train, 6: motorcycle, 7: bicycle, 8: traffic light, 9: traffic sign}`.

### 2.2. Vai trò cung cấp dữ liệu của `best.pt` khi đưa vào Pipeline ADAS
Khi triển khai trên hệ thống nhúng Jetson Orin Nano, `best.pt` đóng vai trò là **Bộ não thị giác sơ cấp (Vision Engine)**:

```
                      [Camera hành trình]
                              │
                              ▼ (Khung hình 640x640)
┌─────────────────────────────────────────────────────────────┐
│ PHÂN HỆ PHÁT HIỆN ĐỐI TƯỢNG (Triết) - Sử dụng best.pt        │
│                                                             │
│ Trả về trong 5 - 10 ms:                                     │
│ 1. Bounding Box: [x1, y1, x2, y2] (Tọa độ hộp bao)          │
│ 2. Class ID:     2 (Loại đối tượng: Xe ô tô con)            │
│ 3. Confidence:   0.95 (Độ tin cậy: 95%)                     │
└─────────────────────────────┬───────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│ PHÂN HỆ BÁM VẾT BYTE TRACK (Triết)                           │
│ Gán mã định danh duy nhất "Track ID #07", theo dõi quỹ đạo  │
└─────────────────────────────┬───────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│ PHÂN HỆ ĐO KHOẢNG CÁCH & THỜI GIAN CHẠM VA TTC (Khang)      │
│ • Nhận tọa độ đáy hộp bao Track ID #07                      │
│ • Ước lượng khoảng cách Z = 16.5 mét                        │
│ • Tính vận tốc tiếp cận v = 11 m/s                          │
│ • Tính thời gian chạm va: TTC = Z / v = 1.5 giây            │
└─────────────────────────────┬───────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│ PHÂN HỆ RA QUYẾT ĐỊNH & CẢNH BÁO VA CHẠM FCW (Quân)         │
│ TTC = 1.5s < Ngưỡng an toàn 2.5s                            │
│ ➔ KÍCH HOẠT CHUÔNG BÁO ĐỘNG & HIỂN THỊ PHANH KHẨN CẤP       │
└─────────────────────────────────────────────────────────────┘
```

### 2.3. Tóm lược nguyên lý
* `best.pt` **không tự ra quyết định phanh và không tự đo mét/giây**.
* `best.pt` đóng vai trò là **"người quan sát chỉ điểm"**: Nó trả lời chính xác và nhanh nhất câu hỏi: *"Trong khung hình, ở vị trí pixel nào đang có vật thể gì, và mức độ chắc chắn là bao nhiêu?"*.
* Mọi phân hệ bám vết phía sau (ByteTrack), đo chiều sâu khoảng cách và cảnh báo nguy cơ đâm va (TTC/FCW) đều hoàn toàn phụ thuộc vào tính chuẩn xác của các hộp bao do `best.pt` cung cấp.
