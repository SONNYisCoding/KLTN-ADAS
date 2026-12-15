# Q&A 02 — Điểm Khác Biệt Cốt Lõi Giữa Họ YOLO Và Các Mô Hình Thay Thế

> **Ngữ cảnh tài liệu**: Tiếp nối `QA_01_Why_YOLO_and_Alternatives.md` trong bộ hỏi-đáp bảo vệ đồ án **Only-Vision Real-Time ADAS** (`/KLTN-ADAS/`), phân tích sự khác biệt kiến trúc, cơ chế hậu xử lý, độ ổn định số học (`FP16`/`INT8`) và đánh đổi thực tế giữa họ YOLO sử dụng trong dự án (`YOLOv10s`, `YOLO11n`, `YOLOv8s`) với 5 nhóm mô hình thay thế.

---

## Câu Hỏi

> **"Mô hình YOLO khác những mô hình đó ở những điểm nào?"**

---

## Nội Dung Trả Lời Chi Tiết

Để trả lời ngắn gọn, rõ bản chất và đúng trọng tâm kỹ thuật khi bảo vệ hội đồng, sự khác biệt của họ YOLO (đặc biệt là **`YOLOv10s`** ở nhánh Edge-GPU và **`YOLO11n` / `YOLOv8s`** ở nhánh Mobile/PC) so với 5 nhóm mô hình thay thế thể hiện ở **5 trục kỹ thuật chính**:

### 1. Khác với họ Two-Stage CNN (`Faster R-CNN`, `Cascade R-CNN`)
- **Cơ chế dự đoán (1 giai đoạn vs. 2 giai đoạn)**:
  - `Faster R-CNN` / `Cascade R-CNN` tách bài toán thành 2 bước nối tiếp: (1) sinh hàng trăm vùng đề xuất ứng viên bằng **RPN (Region Proposal Network)**, sau đó (2) cắt đặc trưng từng vùng qua **RoI Align** rồi mới phân loại và tinh chỉnh hộp.
  - **YOLO** dự đoán trực tiếp tọa độ hộp và xác suất lớp trên toàn bộ lưới đặc trưng đa tỷ lệ (`P3 / P4 / P5`) chỉ trong **1 lượt truyền xuôi (single-shot)**.
- **Hệ quả thực tế cho ADAS**: Họ Two-Stage tốn chi phí tính toán tỷ lệ theo số vùng đề xuất (dễ vọt lên `35–80+ ms` trên `Tesla T4`), trong khi `YOLOv10s` hoàn tất chỉ trong `3.46 ms` (TensorRT FP16), chừa đủ ngân sách `<= 35.0 ms` cho `Depth Anything V2`, `UFLDv2` và `Clothoid v5.1`.

---

### 2. Khác với họ Real-Time DETR / Transformer (`RT-DETR`, `D-FINE`, `DEIM`)
- **Kiến trúc lõi & Thiên kiến quy nạp (CNN thuần vs. Transformer Decoder)**:
  - `RT-DETR` / `D-FINE` / `DEIM` dùng bộ giải mã Transformer (**Multi-Head Cross-Attention** giữa các `object queries` cố định và bản đồ đặc trưng) kết hợp **Hungarian Bipartite Matching** để loại bỏ NMS. Nhờ self-attention toàn cục, nhóm này nhìn ngữ cảnh toàn ảnh tốt hơn khi xe cộ che khuất chồng lấn nhau.
  - **YOLO** (`YOLOv10s`, `YOLO11n`, `YOLOv8s`) dựa chủ yếu trên **tích chập cục bộ (CNN + CSP/C2f/C3k2 + PAN-FPN)** (chỉ chèn attention rất nhẹ ở tầng sâu như `PSA` trong `YOLOv10s` hoặc `C2PSA` trong `YOLO11n`).
- **Độ ổn định khi lượng tử hóa & triển khai biên (`FP16` / `INT8` / `DirectML` / `TFLite`)**:
  - Các lớp `LayerNorm`, `Softmax` và `Multi-Head Attention` của họ DETR nhạy cảm hơn với sai số làm tròn `FP16` (dễ tràn `NaN` nếu không giữ `FP32` cẩn thận) và thường có chi phí thực thi cao hơn trên `ONNX Runtime DirectML` (iGPU Windows) hoặc `TFLite` (điện thoại).
  - Các toán tử tích chập chuẩn của YOLO được tối ưu phần cứng cực sâu trên `TensorRT`, `DirectML`, `TFLite` và `Jetson`, nên dễ đạt `Parity Gate` (`Recall@IoU50 = 94.64%`) mà ít rủi ro lệch số học.

---

### 3. Khác với các CNN 1-Giai đoạn Anchor-Free khác (`RTMDet`, `PP-YOLOE+`, `YOLOX`, `EfficientDet`)
- **Khác biệt lớn nhất của `YOLOv10s` — Loại bỏ NMS (`0.00 ms`)**:
  - `RTMDet`, `PP-YOLOE+`, `YOLOX` và `EfficientDet` vẫn gán **nhiều hộp dự đoán cho 1 vật thể (one-to-many)** khi huấn luyện và bắt buộc phải chạy thuật toán tham lam **NMS (Non-Maximum Suppression)** ở pha suy luận. NMS không chỉ tốn thêm ~`0.9 ms` (`0.91–0.93 ms` như đo trên `YOLOv8s`/`YOLO11s` trong dự án) mà còn có độ trễ **biến thiên theo mật độ xe** và dễ làm "giật hộp" khi hai xe đi sát nhau (gây tăng `ID Switches` cho ByteTrack).
  - **`YOLOv10s`** áp dụng **Consistent Dual Assignments**: giữ nhánh *one-to-many* lúc huấn luyện để học đặc trưng giàu thông tin, nhưng dùng nhánh *one-to-one* lúc suy luận để mỗi vật thể chỉ sinh đúng 1 hộp duy nhất (`0.00 ms` NMS). Điều này giúp `YOLOv10s` đạt `ID_Sw` thấp hơn `YOLOv8s` trên kiểm chứng 3 hạt giống `KITTI` (`46.0` so với `53.7`).
- **Tối ưu cấu trúc khối (`Rank-Guided` & `Spatial-Channel Decoupled Downsampling`)**:
  - `YOLOv10s` cắt giảm dư thừa kênh ở các tầng sâu, đưa số tham số xuống còn **`7.2M`** (`21.6 GFLOPs`) — nhẹ hơn `YOLOv8s` (`11.2M`, `28.6 GFLOPs`) `35.7%` nhưng giữ `mAP50-95 = 30.22%` trên 10 lớp `BDD100K`.

---

### 4. Khác với các mô hình siêu nhẹ cho Mobile / NPU (`NanoDet-Plus`, `PicoDet`, `MobileNetV3-SSDLite`)
- **Dung lượng mạng cổ (`Neck`) và đầu hồi quy hộp (`Head`)**:
  - Các mô hình siêu nhẹ như `MobileNetV3-SSDLite` hay `NanoDet-Plus` cắt giảm rất mạnh độ sâu mạng trộn đặc trưng (`Ghost-PAN` / `Lite-FPN`) và dùng tích chập tách chiều sâu (depthwise separable conv) mỏng để đạt FLOPs cực thấp trên CPU di động.
  - **YOLO (`YOLO11n` ở nhánh Mobile, `YOLOv10s` ở nhánh Edge-GPU)** giữ cấu trúc `PAN-FPN` đa tỷ lệ đầy đủ hơn cùng cơ chế hồi quy phân phối cạnh hộp (**DFL — Distribution Focal Loss**), giúp bảo toàn tốt hơn các vật thể nhỏ và hẹp theo phương đứng (`pedestrian`, `rider`, `motorcycle`, `bicycle`) ở độ phân giải `544 × 960` hoặc `640 × 640`.

---

### 5. Khác với các mạng Panoptic All-in-One (`YOLOP`, `HybridNets`, `YOLOPv2`)
- **Kiến trúc chuyên biệt tách rời (Decoupled) vs. Chia sẻ Backbone đa nhiệm (Shared Multi-Task)**:
  - `YOLOP`, `HybridNets`, `YOLOPv2` dùng **chung 1 backbone** kéo ra 3 nhánh (phát hiện xe + phân vùng mặt đường + phân vùng làn). Thiết kế này gây **xung đột gradient đa tác vụ** giữa phân loại hộp rời rạc và phân đoạn điểm ảnh dày, đồng thời các mô hình này thường chỉ phát hiện nhóm xe lớn (thiếu lớp VRU chi tiết) và **không xuất ra bản đồ độ sâu mét** để tính `TTC`.
  - Việc dùng **YOLO độc lập** chỉ chuyên trách phát hiện 10 lớp giao thông `BDD100K` giúp hàm mất mát hội tụ tối ưu cho riêng bài toán vật cản (đặc biệt là người đi bộ/xe hai bánh), đồng thời cho phép nâng cấp/thay thế detector độc lập mà không làm ảnh hưởng đến nhánh độ sâu hay nhánh làn đường.

---

### Bảng Tổng Hợp So Sánh Nhanh (6 Tiêu Chí)

| Tiêu chí | `YOLOv10s` / `YOLO11n` (Dự án) | Two-Stage (`Faster R-CNN`) | Real-Time DETR (`RT-DETR`, `D-FINE`) | CNN 1-Stage khác (`RTMDet`, `YOLOX`) | Mobile siêu nhẹ (`NanoDet`, `SSDLite`) | Panoptic All-in-One (`YOLOPv2`, `HybridNets`) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Cơ chế dự đoán** | 1-stage Anchor-Free | 2-stage (RPN + RoI) | End-to-End Query Decoding | 1-stage Anchor-Free | 1-stage siêu nhẹ | 1 backbone chung 3 nhánh |
| **Hậu xử lý NMS** | **Không (`0.00 ms` ở `YOLOv10s`)** / Có ở `YOLO11n` | Có (NMS nặng) | **Không (Hungarian)** | Có (~`0.9 ms`, biến thiên) | Có | Có |
| **Kiến trúc lõi** | CNN (`CSP` / `C3k2`) + `PAN-FPN` + attention rất nhẹ | CNN nặng + RPN | CNN + Transformer Decoder | CNN (`CSPNeXt` / `CSPDarknet`) | `MobileNet` / `ShuffleNet` mỏng | `E-ELAN` / `EfficientNet + BiFPN` |
| **Độ ổn định `FP16`/`INT8`** | **Rất cao** (TRT, DirectML, TFLite) | Trung bình–Cao | Nhạy hơn ở `LayerNorm`/Attention | Cao | Rất cao | Trung bình–Cao |
| **Điểm mạnh nhất** | Cân bằng tốc độ (`3.46 ms` TRT), VRAM thấp, độ trễ ổn định, đa nền tảng | Độ chính xác hộp cao ở cảnh phức tạp | Hiểu ngữ cảnh toàn cục, xử lý che khuất tốt | Chính xác tốt, mã nguồn sạch | Siêu nhẹ trên CPU yếu | Gộp Det + Drivable + Lane vào 1 mạng |
| **Điểm yếu nhất** | Hạn chế vật thể `< 32×32 px` xa `> 55 m` ở `640 px` | Quá chậm (`> 35 ms`), phá vỡ ngân sách ADAS | Tốn VRAM/khó tối ưu hơn trên DirectML & Phone | Độ trễ phụ thuộc mật độ xe do NMS | Tụt `Recall` trên VRU nhỏ | Không có độ sâu mét, xung đột gradient, yếu VRU |
