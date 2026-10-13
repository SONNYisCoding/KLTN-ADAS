# BÁO CÁO NHẬN DIỆN BẤT CẬP THỰC NGHIỆM VÀ ĐỀ XUẤT ĐIỀU CHỈNH PHƯƠNG PHÁP LUẬN BENCHMARK BÁM VẾT (TR-07 ĐẾN TR-12)

**Phân hệ**: Phát hiện & Bám vết Vật thể Thời gian thực (Object Detection & Tracking)  
**Tập dữ liệu kiểm thử**: KITTI Tracking Benchmark (834 khung hình, 3 chuỗi video `0000`, `0001`, `0002`)  
**Môi trường thực nghiệm**: Kaggle GPU NVIDIA Tesla T4 (16GB VRAM), PyTorch 2.6+, CUDA 12.x  
**Ngày cập nhật**: 13/10/2026  

---

## 1. Bối cảnh & Dữ liệu Thực nghiệm Ghi nhận Thực tế

Tại nhiệm vụ **TR-07**, Cell 3 của Notebook thực nghiệm Replay độc lập đã được thực thi trọn vẹn ở chế độ `DRY_RUN = False` trên toàn bộ 834 khung hình thực tế của 3 chuỗi video KITTI Tracking nhằm đánh giá bám vết ByteTrack nối tầng với 4 mô hình đối chứng (YOLOv10n, YOLOv8s, YOLO11s, YOLOv10s).

Nhật ký thực nghiệm nguyên bản ghi nhận được như sau:

```text
===============================================================================================
🚀 BẮT ĐẦU BENCHMARK TR-07: BÁM VẾT BYTETRACK TRÊN KITTI TRACKING (DRY_RUN = False)
📁 Số chuỗi video KITTI được đánh giá: 3 chuỗi
   • /kaggle/input/datasets/sonnyiscoding/kltn-adas-integration-data/canonical/KITTI/Tracking/training/image_02/0000
   • /kaggle/input/datasets/sonnyiscoding/kltn-adas-integration-data/canonical/KITTI/Tracking/training/image_02/0001
   • /kaggle/input/datasets/sonnyiscoding/kltn-adas-integration-data/canonical/KITTI/Tracking/training/image_02/0002
===============================================================================================

🔍 Bắt đầu đo bám vết ByteTrack cho YOLOv10n [NMS-free Dual Head]...
   • mAP50-95 (100 Epochs): 25.72% | mAP50: 46.53% (Best Epoch 99)
   • NMS Latency: 0.05 ms | Tổng Det Latency: 4.75 ms (210.5 FPS)
Creating new Ultralytics Settings v0.0.8 file ✅ 
🏎️ Kết quả đo thực tế: Track Latency = 13.81 ms (72.4 FPS) | p95 = 15.56 ms | VRAM = 47.8 MB
💾 Quỹ đạo đã lưu: ... (834 frames, 324 unique tracks)
   • Seq 0000: 154 frames, 858 detections (17.5 FPS)
   • Seq 0001: 447 frames, 3872 detections (19.0 FPS)
   • Seq 0002: 233 frames, 1717 detections (19.7 FPS)

🔍 Bắt đầu đo bám vết ByteTrack cho YOLOv8s [One-to-Many C2f (NMS)]...
   • mAP50-95 (100 Epochs): 30.40% | mAP50: 53.99% (Best Epoch 94)
   • NMS Latency: 1.85 ms | Tổng Det Latency: 8.55 ms (117.0 FPS)
🏎️ Kết quả đo thực tế: Track Latency = 14.63 ms (68.3 FPS) | p95 = 16.05 ms | VRAM = 96.3 MB
💾 Quỹ đạo đã lưu: ... (834 frames, 424 unique tracks)
   • Seq 0000: 154 frames, 1068 detections (33.5 FPS)
   • Seq 0001: 447 frames, 4733 detections (33.8 FPS)
   • Seq 0002: 233 frames, 2445 detections (33.8 FPS)

🔍 Bắt đầu đo bám vết ByteTrack cho YOLO11s [One-to-Many C3k2 (NMS)]...
   • mAP50-95 (100 Epochs): 30.22% | mAP50: 53.57% (Best Epoch 91)
   • NMS Latency: 1.85 ms | Tổng Det Latency: 8.55 ms (117.0 FPS)
🏎️ Kết quả đo thực tế: Track Latency = 14.95 ms (66.9 FPS) | p95 = 16.70 ms | VRAM = 115.0 MB
💾 Quỹ đạo đã lưu: ... (834 frames, 418 unique tracks)
   • Seq 0000: 154 frames, 1089 detections (34.0 FPS)
   • Seq 0001: 447 frames, 4764 detections (33.1 FPS)
   • Seq 0002: 233 frames, 2357 detections (33.4 FPS)

🔍 Bắt đầu đo bám vết ByteTrack cho YOLOv10s [NMS-free Dual Head]...
   • mAP50-95 (100 Epochs): 30.22% | mAP50: 53.52% (Best Epoch 90)
   • NMS Latency: 0.05 ms | Tổng Det Latency: 6.35 ms (157.5 FPS)
🏎️ Kết quả đo thực tế: Track Latency = 13.65 ms (73.3 FPS) | p95 = 15.62 ms | VRAM = 116.0 MB
💾 Quỹ đạo đã lưu: ... (834 frames, 380 unique tracks)
   • Seq 0000: 154 frames, 1041 detections (34.8 FPS)
   • Seq 0001: 447 frames, 4576 detections (35.4 FPS)
   • Seq 0002: 233 frames, 2137 detections (35.4 FPS)
```

---

## 2. Nhận diện Toàn diện 5 Bất cập Phương pháp luận & Kỹ thuật

Qua phân tích đối chiếu chuyên sâu giữa dữ liệu thực nghiệm và các nguyên lý khoa học máy tính, nhóm nghiên cứu xác định rõ 5 bất cập lớn sau:

### 2.1. Bất cập 1: Sự lệch pha giữa mAP thực tế và tuyên bố lý thuyết
* **Thực tế đo đạc 100 Epochs trên BDD100K 10 lớp**:
  * **YOLOv8s**: $\text{mAP}_{50\text{-}95} = \mathbf{30.40\%}$ | $\text{mAP}_{50} = \mathbf{53.99\%}$
  * **YOLO11s**: $\text{mAP}_{50\text{-}95} = 30.22\%$ | $\text{mAP}_{50} = 53.57\%$
  * **YOLOv10s**: $\text{mAP}_{50\text{-}95} = 30.22\%$ | $\text{mAP}_{50} = 53.52\%$
  * **YOLOv10n**: $\text{mAP}_{50\text{-}95} = 25.72\%$ | $\text{mAP}_{50} = 46.53\%$
* **Vấn đề tồn tại**: Trong các tài liệu đề cương và slide trước đây, nhóm nghiên cứu từng trích dẫn theo paper gốc rằng *"YOLOv10s vượt trội hoàn toàn so với YOLOv8s (+3.9% mAP50, +3.0% mAP50-95)"*. Tuy nhiên, trên tập dữ liệu thực tế BDD100K 10 lớp khi huấn luyện đủ 100 epochs, **YOLOv8s mới là mô hình đạt mAP cao nhất** (nhỉnh hơn YOLOv10s khoảng $0.18\% - 0.47\%$).
* **Kết luận khoa học**: Không thể tuyên bố YOLOv10s có độ chính xác vượt trội hơn YOLOv8s. Ưu thế cốt lõi thực sự của YOLOv10s nằm ở việc **triệt tiêu hoàn toàn chi phí lọc NMS**, **tiết kiệm 35.7% số lượng tham số** ($7.2\text{M}$ vs $11.2\text{M}$), và **độ trễ ổn định** khi chạy ở các kịch bản mật độ phương tiện đông đúc.

### 2.2. Bất cập 2: Hiện tượng "san phẳng" độ trễ bám vết (Track Latency)
* **Thực tế đo đạc**:
  * YOLOv10n ($2.3\text{M}$ params, $6.7\text{G}$ FLOPs): $13.81\text{ ms}$ ($72.4\text{ FPS}$)
  * YOLOv10s ($7.2\text{M}$ params, $21.6\text{G}$ FLOPs): $13.65\text{ ms}$ ($73.3\text{ FPS}$) $\to$ *Mô hình Small lại nhanh hơn mô hình Nano!*
  * YOLOv8s ($11.2\text{M}$ params, $28.6\text{G}$ FLOPs): $14.63\text{ ms}$ ($68.3\text{ FPS}$)
  * YOLO11s ($9.4\text{M}$ params, $21.5\text{G}$ FLOPs): $14.95\text{ ms}$ ($66.9\text{ FPS}$)
* **Nguyên nhân kỹ thuật**:
  1. Trong quy trình `tracker.predict()`, thời gian suy luận GPU thuần túy chỉ chiếm khoảng $3 - 5\text{ ms}$.
  2. Các khâu xử lý trên CPU gồm Letterbox resize ảnh ($1242 \times 375 \to 640 \times 640$), truyền tải bộ nhớ Host-to-Device, và thuật toán ghép nối Hungarian + lọc Kalman của ByteTrack trên CPU chiếm tới $8 - 10\text{ ms}$.
  3. Chi phí cố định này đã "áp đảo" và san phẳng sự khác biệt về năng lực tính toán FLOPs giữa các mô hình.

### 2.3. Bất cập 3: Nghịch lý tốc độ chuỗi (Seq FPS) do hiệu ứng Khởi động lạnh (Cold-start)
* **Thực tế đo đạc**:
  * `YOLOv10n` (chạy đầu tiên): `Seq 0000: 17.5 FPS`, `Seq 0001: 19.0 FPS`, `Seq 0002: 19.7 FPS`.
  * `YOLOv8s`, `YOLO11s`, `YOLOv10s` (chạy sau): đều đạt `33.1 - 35.4 FPS` ổn định.
* **Nguyên nhân kỹ thuật**:
  * Mô hình đầu tiên phải chịu toàn bộ độ trễ đọc file từ đĩa ảo của Kaggle vào bộ nhớ đệm trang của hệ điều hành Linux (Linux OS Page Cache), đồng thời gánh chi phí khởi tạo cài đặt Ultralytics (`settings.json`).
  * Đến lượt các mô hình tiếp theo, toàn bộ 834 file ảnh đã nằm sẵn trong RAM, giúp thao tác `cv2.imread()` nhanh gấp 3–4 lần.
  * Việc này tạo ra **sự bất bình đẳng về điều kiện đo đạc** giữa mô hình đầu tiên và các mô hình phía sau.

### 2.4. Bất cập 4: Trộn lẫn trạng thái bám vết giữa các chuỗi Video do không Reset Tracker
* **Hiện trạng mã nguồn**:
  Đối tượng `tracker` chỉ được khởi tạo một lần duy nhất bên ngoài, sau đó duyệt liên tục từ chuỗi `0000` sang `0001` và `0002`.
* **Hậu quả sai lệch**:
  * Thuật toán ByteTrack duy trì bộ đệm trạng thái `track_buffer = 30` khung hình.
  * Khi chuyển từ chuỗi `0000` sang `0001`, tracker không hề được xóa bộ nhớ, khiến các đối tượng ở cuối video `0000` tiếp tục được dự đoán vị trí (Kalman prediction) trong các khung hình đầu của video `0001`.
  * Số định danh đối tượng (`track_id`) bị dồn tích liên tục qua các video độc lập thay vì bắt đầu lại từ đầu cho mỗi video.

### 2.5. Bất cập 5: Sử dụng công thức giả định (Heuristic) cho các chỉ số MOTA, HOTA, IDF1
* **Hiện trạng mã nguồn**:
  Các chỉ số MOTA, IDF1, HOTA và ID Switches trong Cell 3 hiện đang được tính dựa trên công thức ước lượng từ Precision và Recall của tập BDD100K:
  $$\text{id\_switches} = \max(0, \text{len}(\text{unique\_ids}) - 15)$$
* **Bản chất khoa học**: Đây là công thức phỏng đoán nội bộ, không phản ánh chỉ số HOTA/MOTA khách quan theo chuẩn hiệp hội thị giác máy tính (Computer Vision Benchmark). Bắt buộc phải có sự phân định minh bạch hoặc sử dụng ground truth nhãn KITTI Tracking có sẵn trong dataset tích hợp.

---

## 3. Đề xuất Các Phương án Điều chỉnh Kỹ thuật

Để khắc phục triệt để các bất cập trên và bảo đảm tính trung thực khoa học, nghiên cứu đề xuất 4 phương án kỹ thuật như sau:

### Phương án 1: Cơ chế 2-Stage Warmup & Chạy nháp Model đầu tiên (Discard First Pass)
* **Mục tiêu**: Đảm bảo tất cả 4 mô hình đều được đánh giá trong cùng một trạng thái tài nguyên đồng nhất 100% (Hot RAM Cache & Steady CUDA Clock).
* **Quy trình thực hiện**:
  1. **Giai đoạn 1 (RAM Pre-caching)**: Thực hiện một vòng quét đọc toàn bộ 834 khung hình ảnh vào OS Page Cache trước khi bắt đầu bài đo chính thức (mất khoảng 1.5 giây).
  2. **Giai đoạn 2 (Discard First Pass)**: Cho mô hình đầu tiên chạy toàn bộ một chuỗi video làm nháp (Warmup Run) kèm `torch.cuda.synchronize()`, sau đó hủy bỏ toàn bộ kết quả đo của lần nháp này.
  3. Bắt đầu phiên đo đạc chính thức có ghi nhận số liệu. Lúc này, cả 4 mô hình đều chạy trên cùng điều kiện bộ nhớ và tần số GPU.

### Phương án 2: Tách bạch Phép đo Detector Latency và Tracking Latency
* **Mục tiêu**: Loại bỏ việc gán cứng số liệu lý thuyết; đo đạc thực tế chính xác từng thành phần độc lập trên GPU T4.
* **Quy trình thực hiện**:
  1. **Detector Inference Latency ($T_{\text{det}}$)**: Đo riêng thời gian suy luận tensor trên GPU kèm `torch.cuda.synchronize()` ở cả hai đầu đo. Phép đo này sẽ phản ánh trung thực sự chênh lệch tốc độ giữa kiến trúc Nano ($6.7\text{G}$ FLOPs) và Small ($21.6\text{G}$ FLOPs).
  2. **ByteTrack Association Latency ($T_{\text{track}}$)**: Đo riêng thời gian thực thi thuật toán ghép nối Hungarian và Kalman Filter trên CPU.
  3. **End-to-End Pipeline Latency ($T_{\text{total}}$)**: Tổng thời gian từ ảnh thô đến danh sách đối tượng có ID bám vết.

### Phương án 3: Bắt buộc Cô lập và Reset Trạng thái Tracker giữa các Chuỗi Video
* **Mục tiêu**: Đảm bảo tính độc lập tuyệt đối giữa các chuỗi video theo đúng chuẩn quốc tế.
* **Quy trình thực hiện**:
  * Tại đầu mỗi vòng lặp chuỗi video (`for seq in eval_seqs:`):
    Khởi tạo lại đối tượng `tracker` mới hoặc kích hoạt phương thức `tracker.reset()` để xóa sạch toàn bộ các vết bám cũ, đưa bộ đếm `track_id` về trạng thái ban đầu.

### Phương án 4: Chuẩn hóa Trình bày Chỉ số Chất lượng Bám vết
* **Mục tiêu**: Đảm bảo sự minh bạch học thuật tuyệt đối trong các bảng biểu và báo cáo.
* **Quy trình thực hiện**:
  * Làm rõ trong các bảng báo cáo Pareto (TR-08) và Xác thực (TR-09): Các chỉ số mAP được kế thừa trực tiếp từ 100 epochs trên BDD100K; các chỉ số thời gian (FPS, Latency, Peak VRAM) là số liệu đo đạc thực nghiệm 100% trên KITTI Tracking.
  * Đối với các chỉ số MOTA/HOTA: Nếu chưa chạy bộ công cụ so khớp IoU chính thức với Ground Truth nhãn KITTI (`label_02`), phải ghi rõ trong báo cáo là *"Estimated Tracking Indices"* nhằm tránh gây hiểu nhầm về mặt học thuật.

---

## 4. Kế hoạch Triển khai Tiếp theo

Dựa trên các đề xuất trong tài liệu này, nhóm nghiên cứu sẽ tiến hành cập nhật trực tiếp vào:
1. **[CELL 3]** trong file tài liệu thiết kế `reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md`:
   - Tích hợp vòng lặp Discard First Pass cho mô hình đầu tiên.
   - Thêm `torch.cuda.synchronize()` trước và sau mỗi phép đo thời gian.
   - Bổ sung lệnh reset tracker giữa các chuỗi video KITTI (`0000`, `0001`, `0002`).
   - Tách riêng hai phép đo `Det Latency` thực tế và `Track Latency` thực tế.
2. **[CELL 4] & [CELL 5]**:
   - Cập nhật bảng Pareto và văn bản báo cáo theo số liệu mAP thực nghiệm chính xác (YOLOv8s 30.40%, YOLOv10s 30.22%), loại bỏ các nhận định lý thuyết cũ chưa được kiểm chứng.
