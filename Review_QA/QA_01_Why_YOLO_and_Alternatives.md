# Q&A 01 — Lý Do Lựa Chọn Họ Mô Hình YOLO Và Các Mô Hình Có Thể Thay Thế Trong Dự Án KLTN-ADAS

> **Ngữ cảnh tài liệu**: Tổng hợp câu hỏi và lời giải đáp bảo vệ hội đồng KLTN dựa trên số liệu thực nghiệm và kiến trúc thực tế của hệ thống **Only-Vision Real-Time ADAS** (`/KLTN-ADAS/`), bao gồm cả nhánh **Edge-GPU (`KLTN-FA26AI50-ADAS` — Phụ lục F / `adas_app v1.0.0`)** và nhánh **Mobile HTP / PC (`FA26AI50_GFA26AI09`)**.

---

## Câu Hỏi

> **"Tại sao chọn mô hình YOLO (`YOLOv10s` / `YOLO11n` / `YOLOv8s`) cho dự án này mà không phải các mô hình khác? Những mô hình tương ứng nào có thể thay thế YOLO cho dự án này?"**

---

## Nội Dung Trả Lời Chi Tiết

### 1. Vì sao dự án chọn họ YOLO thay vì các họ mô hình phát hiện vật thể khác?

Quyết định lựa chọn họ YOLO được đặt trên **ba ràng buộc kỹ thuật thực tế** và **số liệu đo đạc trực tiếp trong dự án**, thay vì cảm tính:

#### 1.1. Áp lực ngân sách độ trễ thời gian thực (`<= 35.0 ms`) và bộ nhớ (`< 2.0 GB VRAM`) khi chạy đa mô hình song song
Trong hệ thống ADAS đơn mục đa tác vụ (`KLTN-FA26AI50-ADAS`), bộ phát hiện vật thể **không chạy độc lập** mà phải chia sẻ chung ngân sách **`<= 35.0 ms` (`>= 30 FPS`)** và **`< 2.0 GB VRAM`** với các phân hệ khác:
- Ước lượng độ sâu đơn mục dày (`Depth Anything V2 Metric ViT-S`): `6.90 ms` (`ONNX-CUDA`).
- Phát hiện làn đường (`UFLDv2 ResNet-18`): `8.86 ms` (`PyTorch FP16` giữ qua `Speed Gate`).
- Bám vết đa mục tiêu (`StandaloneByteTracker` thuần NumPy): `0.90 ms`.
- Tính `TTC` (`1D Adaptive Kalman` + `Optical Looming`): `0.76 ms`.
- Hợp nhất động học 3D (`ClothoidDepthVOEngine v5.1`): `5.27 ms`.

Do đó, phân hệ phát hiện vật thể chỉ còn quỹ thời gian khoảng **`<= 5 ms` (TensorRT)** và dấu chân VRAM tối thiểu. Khi đối chiếu với các họ mô hình khác:
- **Họ Two-Stage (`Faster R-CNN`, `Cascade R-CNN`)**: Phải chạy thêm giai đoạn đề xuất vùng (RPN + RoI Align), độ trễ thường `35–80+ ms` trên `Tesla T4` và tốn nhiều VRAM — riêng phân hệ phát hiện đã vượt toàn bộ trần `35.0 ms` của cả hệ thống.
- **Họ Transformer thuần (`DETR`, `Deformable DETR`)**: Chi phí tính toán attention cao, khó triển khai tối ưu đồng thời trên `DirectML` (laptop Windows iGPU), `TFLite FP16` (điện thoại tầm trung Galaxy A73) và `Jetson Orin Nano 8 GB`.
- **Họ All-in-One Panoptic (`YOLOP`, `HybridNets`, `YOLOPv2`)**: Dù đạt tốc độ cao trên bài toán 2D, các mô hình này **không có đầu ra độ sâu mét (metric depth)** để tính `TTC` theo chuẩn ISO 15623 và gặp xung đột gradient đa tác vụ, làm giảm độ nhạy đối với đối tượng dễ tổn thương (VRU: người đi bộ, xe đạp) so với detector chuyên biệt huấn luyện trên 10 lớp giao thông `BDD100K`.

#### 1.2. Tính quyết định về độ trễ (`NMS-Free`) và bằng chứng thực nghiệm nội bộ
- **Trên nhánh Edge-GPU (`KLTN-FA26AI50-ADAS`)**: Nhóm đã huấn luyện đối chứng có kiểm soát 4 kiến trúc (`YOLOv10n`, `YOLOv8s`, `YOLO11s`, `YOLOv10s`) trong `100` epochs trên 10 lớp `BDD100K` (`imgsz = 640`, `NVIDIA Tesla T4`) và kiểm chứng chéo sang `KITTI Tracking` qua 3 hạt giống độc lập (`seeds 17, 29, 43`):
  - **`YOLOv10s`** (`7.2M` tham số, `21.6 GFLOPs`, tệp trọng số `15.76 MB`) sử dụng cơ chế **Consistent Dual Assignments** giúp loại bỏ hoàn toàn bước hậu xử lý **Non-Maximum Suppression (`0.00 ms` NMS)** ở pha suy luận.
  - Nhờ loại bỏ NMS, độ trễ phát hiện giữ tính quyết định (**`3.46 ms` trung bình / `3.75 ms` `P95`** trên `TensorRT FP16`, so với `8.82 ms` trên PyTorch), không bị tăng vọt độ trễ khi mật độ phương tiện đông đúc.
  - So với `YOLOv8s` (`11.2M` tham số, `28.6 GFLOPs`), `YOLOv10s` giảm **`35.7%` tham số** và **`24.5%` GFLOPs**, đồng thời đạt kết quả bám vết 3 hạt giống trên `KITTI` tốt hơn (**`MOTA = 55.09 ± 0.87%`** so với `53.02 ± 1.07%`; **`ID_Sw = 46.0`** so với `53.7`), và mở rộng lên **`58.57%` Car `MOTA`** (`62.95%` `HOTA`) trên toàn bộ 21 chuỗi (`8,008` khung hình) `KITTI Tracking`.
- **Trên nhánh Mobile / PC (`FA26AI50_GFA26AI09`)**:
  - **`YOLOv8s` (`D1`, `960 px`)** kết hợp Repeat-Factor Sampling (`RFS`, `t = 0.2`) đóng vai trò detector PC / Teacher.
  - **`YOLO11n` (`D-d`, `2.59M` tham số, `8.3 GFLOPs`, `544 × 960`)** vượt cổng độ chính xác `G1` và đạt trung vị **`28.5 ms`** ở `TFLite FP16` trên GPU của Samsung Galaxy A73.

#### 1.3. Độ sẵn sàng triển khai đa nền tảng (`ONNX` / `TensorRT` / `DirectML` / `TFLite`)
Cấu trúc tích chập tiêu chuẩn của họ YOLO xuất sạch sang `ONNX Opset 17 (Mixed-FP16)`, `NVIDIA TensorRT`, `ONNX Runtime DirectML` (Windows không có CUDA), `TFLite FP16` (Android) và `JetPack aarch64` (Jetson Orin Nano) với sai lệch số học rất thấp (đạt **`Recall@IoU50 = 94.64% >= 90%`** tại cổng kiểm định `Numerical Parity Gate`).

---

### 2. Những mô hình tương ứng nào có thể thay thế YOLO trong dự án này?

Nếu thay thế YOLO trong khi vẫn bảo toàn mục tiêu thời gian thực của hệ thống, có **3 nhóm mô hình thay thế khả thi nhất** tùy theo nền tảng đích:

| Nhóm thay thế | Mô hình cụ thể | Nhánh phù hợp | Ưu điểm nổi bật so với YOLO hiện tại | Đánh đổi / Rủi ro kỹ thuật cần lưu ý |
| :--- | :--- | :--- | :--- | :--- |
| **1. Real-Time DETR (NMS-Free)** | **`RT-DETR` (`R18` / `v2-S`)**, **`D-FINE-S`**, **`DEIM-S`** | Edge-GPU (`Tesla T4`, `Windows RTX`, `Jetson Orin Nano`) | Cùng cơ chế **end-to-end không dùng NMS** giống `YOLOv10s`; tận dụng self-attention toàn cục nên xử lý tốt các cảnh đông đúc, che khuất một phần. | Các lớp Transformer (`LayerNorm`, attention) nhạy cảm hơn với `FP16` (đòi hỏi cấu hình Mixed-FP16 chặt chẽ giống `Depth Anything V2`); khó tối ưu trên `DirectML`/điện thoại và độ trễ thường nhỉnh hơn `YOLOv10s` ở cấu hình nhỏ. |
| **2. CNN 1-Giai đoạn Anchor-Free khác** | **`RTMDet` (`tiny` / `s`)**, **`PP-YOLOE+-s`**, **`YOLOX` (`s` / `nano`)**, **`EfficientDet-D0/D1`** | Edge-GPU và PC | Kiến trúc tích chập dễ xuất `ONNX` / `TensorRT` / `TFLite`; `RTMDet-s` và `PP-YOLOE+-s` có đường biên chính xác/tốc độ tiệm cận `YOLOv8s`/`YOLOv10s`. | Vẫn cần hậu xử lý **NMS** (tốn thêm ~`0.9 ms` và độ trễ có thể dao động khi mật độ vật thể cao); riêng `YOLOX-nano` (đã đối chứng gián tiếp qua hệ thống `SDI` trong báo cáo chính) bị suy giảm độ chính xác trên vật thể nhỏ/xa. |
| **3. Siêu nhẹ chuyên cho Mobile / NPU** | **`NanoDet-Plus`**, **`PicoDet`**, **`MobileNetV3-SSDLite`**, **`YOLO26n`** | Mobile (`Galaxy A73`, `Hexagon HTP` / `TFLite`) | Rất gọn về FLOPs và bộ nhớ, thuận lợi cho lượng tử hóa `INT8` trên NPU/CPU di động. | Thường suy giảm `Recall` đáng kể trên các lớp nhỏ quan trọng về an toàn (`pedestrian`, `motorcycle`, `bicycle`) so với `YOLO11n` (`544 × 960`) tinh chỉnh RFS. |

---

### 3. Ghi Chú Chiến Lược Khi Trả Lời Hội Đồng

1. **Thừa nhận thẳng thắn giới hạn kỹ thuật của lựa chọn hiện tại**: Ở độ phân giải `640 × 640`, `YOLOv10s` vẫn có giới hạn với các vật thể nhỏ dưới `32 × 32 px` ở khoảng cách xa `> 55–60 m`. Đây là lý do thiết kế hệ thống không phụ thuộc tuyệt đối vào detector mà bổ sung thêm cổng lọc xa `H4 (> 40 m)`, vùng trích xuất độ sâu `ROI 20% inset` và bộ đệm bám vết `track_buffer = 30` khung hình.
2. **Nhấn mạnh kiến trúc tách rời Plug-and-Play**: Nhờ hợp đồng dữ liệu bất biến **`FrameRecord v1.0.0`** (`adas_app/core/contracts.py`) và tầng định tuyến `UnifiedInferenceBackend` (`adas_app/inference/backend_router.py`), bộ phát hiện vật thể là một thành phần có thể hoán đổi độc lập. Dự án hoàn toàn có thể thay `YOLOv10s` bằng **`RT-DETRv2-S`**, **`D-FINE-S`** hoặc **`RTMDet-s`** chỉ bằng cách thay tệp `.onnx` và hàm giải mã đầu ra mà **không phải chỉnh sửa** `StandaloneByteTracker`, `Depth Anything V2`, `UFLDv2-R18`, lõi `ClothoidDepthVOEngine v5.1` hay giao diện `adas_app`.
