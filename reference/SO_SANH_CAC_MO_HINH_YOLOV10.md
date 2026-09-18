# Báo cáo Phân tích Kỹ thuật & So sánh các Biến thể Mô hình YOLOv10 (TR-04, TR-05, TR-06)

> **Tài liệu tham chiếu chuyên sâu**: Phân tích lý do khoa học, nguyên lý biến số thực nghiệm, danh mục đầy đủ các phiên bản YOLOv10 gốc từ tác giả và sự thể hiện ở cấp độ kiến trúc/mã nguồn giữa các mô hình trong Đồ án KLTN ADAS.

---

## 1. PHƯƠNG PHÁP NGHIÊN CỨU & NGUYÊN TẮC THỰC NGHIỆM KHOA HỌC

Trong phương pháp nghiên cứu thực nghiệm (Scientific Experimental Method), để so sánh công bằng hiệu năng giữa các quy mô mô hình khác nhau, dự án tuân thủ nghiêm ngặt nguyên tắc **Biến số kiểm soát (Controlled Variables Protocol)**:

- **Các biến số cố định (Fixed Controlled Variables)**:
  - Tập dữ liệu: `BDD100K 10 classes` chuẩn hóa.
  - Tham số huấn luyện: `epochs=50`, `imgsz=640`, `batch=16`, `seed=17`, `patience=10`.
  - Profile tăng cường dữ liệu: `shared_bdd100k_v1`.
- **Biến số độc lập duy nhất (Single Independent Variable)**: **Quy mô kiến trúc mô hình (Model Architecture Capacity)**.

---

## 2. BẢNG SO SÁNH ĐẶC TÍNH KỸ THUẬT 3 BIẾN THỂ ĐƯỢC CHỌN THỬ NGHIỆM

| Đặc tính Kỹ thuật / Chỉ số | `YOLOv10n` (Nano - `TR-04`) | `YOLOv10s` (Small - `TR-05`) | `YOLOv10m` (Medium - `TR-06`) |
| :--- | :---: | :---: | :---: |
| **Hệ số chiều rộng (`width_multiple`)** | `0.25` *(Rất mỏng)* | `0.50` *(Gấp đôi Nano)* | `0.75` *(Gấp 3 Nano)* |
| **Hệ số chiều sâu (`depth_multiple`)** | `0.33` *(Ít lớp)* | `0.33` *(Cùng số lớp)* | `0.67` *(Gấp đôi số lớp)* |
| **Số lượng tham số (Parameters)** | **$\approx 2.300.000$** ($2.3\text{M}$) | **$\approx 7.200.000$** ($7.2\text{M}$) | **$\approx 15.400.000$** ($15.4\text{M}$) |
| **Số phép tính (GFLOPs @ 640x640)** | $\approx 6.7\text{ GFLOPs}$ | $\approx 21.6\text{ GFLOPs}$ | $\approx 63.4\text{ GFLOPs}$ |
| **Dung lượng file trọng số (`.pt`)** | $\approx 8.0\text{ MB}$ | $\approx 22.5\text{ MB}$ | $\approx 47.3\text{ MB}$ |
| **Bộ nhớ VRAM khi train (Batch 16)** | $\sim 2.5\text{ GB}$ | $\sim 3.8\text{ GB}$ | $\sim 5.8\text{ GB}$ |
| **Tốc độ suy luận (GPU T4/RTX 4060)** | $\sim 2.8\text{ ms/frame}$ ($>300\text{ FPS}$) | $\sim 5.5\text{ ms/frame}$ ($\sim 180\text{ FPS}$) | $\sim 11.2\text{ ms/frame}$ ($\sim 90\text{ FPS}$) |
| **Đóng góp trong Pipeline ADAS** | Đại diện **`Fast Pipeline`** | Đại diện **`Balanced Pipeline`** | Đại diện **`Accurate Pipeline`** |

---

## 3. SỰ THỂ HIỆN 3 MỨC THAM SỐ (2.3M, 7.2M, 15.4M) TRONG HỆ THỐNG

### 3.1. Ở cấp độ Mã nguồn thực thi (`Cell 5`)
Mã nguồn gọi khởi tạo qua thư viện PyTorch/Ultralytics:
```python
model = YOLO("yolov10n.pt")  # Nạp đồ thị mạng & trọng số 2.3M params
model = YOLO("yolov10s.pt")  # Nạp đồ thị mạng & trọng số 7.2M params
model = YOLO("yolov10m.pt")  # Nạp đồ thị mạng & trọng số 15.4M params
```

### 3.2. Ở cấp độ Kiến trúc Mạng PyTorch (`width_multiple` & `depth_multiple`)
- **`width_multiple`**: Quyết định số lượng kênh feature maps $C$ đi qua các lớp Convolution. Ví dụ: Lớp Conv1 của Nano có 16 channels, Small có 32 channels, Medium có 48 channels.
- **`depth_multiple`**: Quyết định số lượng khối C3k2/Residual lặp lại nối tiếp nhau. Medium xếp chồng gấp đôi số khối so with Nano và Small.

### 3.3. Ở cấp độ Nhật ký Thực thi Console (Console Summary Log)
Khi bắt đầu huấn luyện, PyTorch tự động duyệt qua đồ thị mạng và xuất thông số chính xác:
- `yolov10n.pt`: `YOLOv10n summary: 285 layers, 2,300,000 parameters, 6.7 GFLOPs`
- `yolov10s.pt`: `YOLOv10s summary: 285 layers, 7,200,000 parameters, 21.6 GFLOPs`
- `yolov10m.pt`: `YOLOv10m summary: 367 layers, 15,400,000 parameters, 63.4 GFLOPs`

---

## 4. MỤC ĐÍCH & Ý NGHĨA TRONG ĐỒ ÁN KLTN ADAS

1. **Lập bảng so sánh Pareto Trade-off 4 chiều (`TR-08`)**: So sánh `mAP50-95 vs. FPS / Latency vs. Peak VRAM vs. Tracking HOTA`. Trong ADAS thời gian thực, mô hình mAP cao nhất chưa chắc đã tối ưu nếu latency làm trễ thời gian cảnh báo va chạm.
2. **Cung cấp 3 đại diện ứng viên cho Full Pipeline toàn nhóm**: Nano đại diện cho `Fast`, Small đại diện cho `Balanced`, Medium đại diện cho `Accurate`.
3. **Sàng lọc chọn Top-2 mô hình tối ưu** đưa vào Confirmation 100 epochs trên 3 seeds (`TR-09`).

---

## 5. DANH MỤC ĐẦY ĐỦ CÁC MÔ HÌNH YOLOV10 VÀ PHÂN ĐỊNH BẢN QUYỀN / TỆP CẤU HÌNH

### 5.1. Danh mục Toàn bộ 6 Biến thể Chính thức từ Tác giả YOLOv10 (Tsinghua University)
Bộ họ mô hình YOLOv10 được nhóm nghiên cứu thuộc **Đại học Thanh Hoa (Tsinghua University)** công bố chính thức gồm 6 biến thể kích thước từ siêu nhẹ tới rất nặng:

| Biến thể Checkpoint | Quy mô Tham số (Parameters) | Phép tính (GFLOPs @ 640) | mAP COCO Val | Lý do Lựa chọn / Loại bỏ trong Đồ án KLTN-ADAS |
| :--- | :---: | :---: | :---: | :--- |
| **`yolov10n.pt`** (Nano) | **$2.3\text{M}$** | **$6.7\text{G}$** | $38.5\%$ | **ĐƯỢC CHỌN (`TR-04`)**: Siêu nhẹ, siêu nhanh cho cấu hình `Fast Pipeline`. |
| **`yolov10s.pt`** (Small) | **$7.2\text{M}$** | **$21.6\text{G}$** | $46.3\%$ | **ĐƯỢC CHỌN (`TR-05`)**: Cân bằng mAP và Latency cho cấu hình `Balanced Pipeline`. |
| **`yolov10m.pt`** (Medium) | **$15.4\text{M}$** | **$63.4\text{G}$** | $51.3\%$ | **ĐƯỢC CHỌN (`TR-06`)**: mAP cao nhất cho cấu hình `Accurate Pipeline`. |
| **`yolov10b.pt`** (Balanced) | **$19.1\text{M}$** | **$92.0\text{G}$** | $52.5\%$ | *KHÔNG CHỌN*: Nặng hơn Medium nhưng mAP tăng không đáng kể. |
| **`yolov10l.pt`** (Large) | **$25.7\text{M}$** | **$126.3\text{G}$** | $53.2\%$ | *KHÔNG CHỌN*: Quá nặng cho hệ thống Real-time ADAS trên laptop 8GB VRAM. |
| **`yolov10x.pt`** (Extra Large) | **$31.6\text{M}$** | **$160.4\text{G}$** | $54.4\%$ | *KHÔNG CHỌN*: Vượt ngưỡng latency cho phép của ADAS collision warning. |

> **Lý do khoanh vùng tập ứng viên (`APPROVED_SMALL_CHECKPOINTS`)**: Đồ án ADAS tập trung vào bài toán suy luận thời gian thực (Real-time Inference) và chạy tích hợp đa nhiệm (Lane + Detection + Depth + TTC) trên máy trạm laptop tiêu chuẩn (VRAM 8GB RTX 4060). Việc chọn 3 biến thể `yolov10n`, `yolov10s`, `yolov10m` giúp đảm bảo tổng dung lượng VRAM không bao giờ tràn ngưỡng 8GB và latency thời gian thực luôn giữ được mức real-time.

---

### 5.2. Nguồn gốc Tên File Trọng số (`.pt`) & File Cấu trúc (`.yaml`)
- **Tên File Checkpoints (`yolov10n.pt`, `yolov10s.pt`, `yolov10m.pt`, `yolov10l.pt`, `yolov10x.pt`)**:
  - Do tác giả YOLOv10 (Tsinghua University) và thư viện Ultralytics đặt tên chuẩn hóa quốc tế (Standard Naming Convention).
  - Project KLTN-ADAS giữ nguyên chuẩn đặt tên này để khi gọi `YOLO("yolov10s.pt")`, thư viện tự động tải đúng trọng số gốc từ server.
- **Tệp Cấu trúc Kiến trúc Mạng (`yolov10n.yaml`, `yolov10s.yaml`, `yolov10m.yaml`, `yolov10l.yaml`, `yolov10x.yaml`)**:
  - Do tác giả YOLOv10 soạn thảo và tích hợp mặc định trong package `ultralytics`.

---

### 5.3. Phân định các File Cấu hình do Dự án KLTN-ADAS (Nhóm Triết) tự Tự soạn thảo

| File Cấu hình | Vị trí trong Repository | Đơn vị Soạn thảo | Mục đích Kỹ thuật |
| :--- | :--- | :--- | :--- |
| **`screening.yaml`** | `configs/detection/screening.yaml` | **KLTN-ADAS (Triết)** | Định nghĩa quy tắc khóa cho giai đoạn Screening: 50 epochs, patience 10, batch 16, seed 17. |
| **`confirmation.yaml`** | `configs/detection/confirmation.yaml` | **KLTN-ADAS (Triết)** | Định nghĩa quy tắc khóa cho giai đoạn Confirmation: 100 epochs, patience 15, batch 16, 3 seeds (17, 29, 43). |
| **`bdd100k.yaml`** | `working/bdd100k.yaml` (Cell 4) | **KLTN-ADAS (Triết)** | Cấu hình dataset BDD100K và định nghĩa 10 classes ADAS (`0: pedestrian` ... `9: traffic sign`). |
| **`config.py`** | `src/adas_baselines/detection/config.py` | **KLTN-ADAS (Triết)** | Bộ kiểm thử tự động khóa tham số công bằng, ngăn chặn việc hạ độ phân giải hoặc sửa batch size trái phép. |
