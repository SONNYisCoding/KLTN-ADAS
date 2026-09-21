# Kế hoạch Triển khai Chi tiết cho Các bước Tiếp theo: TR-09 ──► TR-12 (Triết - Detection & Tracking)

Dựa trên kết quả thực nghiệm sàng lọc Screening 50 epochs (**TR-04, TR-05, TR-06**) và Bảng so sánh Pareto Trade-off (**TR-07, TR-08**), nhóm đã chính thức tuyển chọn được **Top-2 Mô hình Tối ưu**:
1. **YOLOv10n** (Ứng viên Fast Pipeline / Edge Deployment)
2. **YOLOv10s** (Ứng viên Balanced Pipeline / Chủ lực ADAS)

Dưới đây là kế hoạch chi tiết từng bước từ **TR-09 đến TR-12** theo đúng chuẩn quy trình khoa học và phân công đề tài KLTN-ADAS.

---

## 📅 Tổng quan Lộ trình Thực hiện

```mermaid
flowchart TD
    A["TR-07 & TR-08: Chốt Top-2 Candidates<br>(YOLOv10n & YOLOv10s)"] --> B["TR-09: Confirmation 100 Epochs<br>(3 Seeds: 17, 29, 43)"]
    B --> C["TR-10: Ablation Study<br>(ByteTrack Tuning & Failure Gallery)"]
    C --> D["TR-11: Full Integration Replay<br>(Benchmark Local RTX 4060 / 5060 Ti)"]
    D --> E["TR-12: Clean Rerun, Checksums<br>& Đóng gói Bàn giao Deliverables"]
```

---

## 1. BƯỚC TR-09: Huấn luyện Xác nhận Confirmation 100 Epochs trên 3 Seeds Độc lập

### 🎯 Mục tiêu Khoa học
- Xác minh độ ổn định và tính tái lập khoa học của 2 mô hình chiến thắng khi huấn luyện đầy đủ **100 epochs** (với `patience=15`).
- Huấn luyện trên **3 seeds ngẫu nhiên độc lập (`seed=17`, `seed=29`, `seed=43`)** để tính giá trị trung bình và độ lệch chuẩn $\text{Mean} \pm \text{Std}$ cho các chỉ số $m\text{AP}_{50}$, $m\text{AP}_{50\text{-}95}$, Precision, Recall và Latency, chứng minh kết quả không phụ thuộc vào độ may mắn của việc khởi tạo trọng số.

### 📌 Phân bổ Tài nguyên Huấn luyện (Kaggle Multi-Account)
| Mô hình | Seed | Cấu hình | Thời lượng ước tính | Tài khoản Kaggle |
| :--- | :---: | :---: | :---: | :---: |
| **YOLOv10n** | `17` | 100 epochs, bs 16, imgsz 640 | ~1.5 giờ GPU T4 | Account 1 (Triết chính) |
| **YOLOv10n** | `29` | 100 epochs, bs 16, imgsz 640 | ~1.5 giờ GPU T4 | Account 1 (Triết chính) |
| **YOLOv10n** | `43` | 100 epochs, bs 16, imgsz 640 | ~1.5 giờ GPU T4 | Account 1 (Triết chính) |
| **YOLOv10s** | `17` | 100 epochs, bs 16, imgsz 640 | ~3.0 giờ GPU T4 | Account 2 (Mượn 1) |
| **YOLOv10s** | `29` | 100 epochs, bs 16, imgsz 640 | ~3.0 giờ GPU T4 | Account 3 (Mượn 2) |
| **YOLOv10s** | `43` | 100 epochs, bs 16, imgsz 640 | ~3.0 giờ GPU T4 | Account 4 (Mượn 3) |

> [!NOTE]
> - Do **YOLOv10n** rất nhẹ, một tài khoản Kaggle có thể chạy liên tiếp cả 3 seeds trong ~4.5 giờ mà không lo hết quota tuần.
> - **YOLOv10s** chạy 100 epochs mất khoảng ~3.0 giờ mỗi seed, phân bổ trên 3 tài khoản chạy song song sẽ hoàn thành toàn bộ trong vòng **1 buổi duy nhất**.

### 📦 Đầu ra Nghiệm thu TR-09:
1. 6 bộ weights `best.pt` của 2 models $\times$ 3 seeds.
2. Bảng tổng hợp thống kê khoa học $\text{Mean} \pm \text{Std}$ chuẩn format IEEE/KLTN:
   $$\text{mAP}_{50} = \mu \pm \sigma, \quad \text{mAP}_{50\text{-}95} = \mu \pm \sigma, \quad \text{FPS} = \mu \pm \sigma$$

---

## 2. BƯỚC TR-10: Thí nghiệm Bóc tách Thành phần (Ablation Study)

### 🎯 Mục tiêu Khoa học
- Bóc tách độc lập hiệu năng của phần **Detector-only** và phần **Tracking Association (ByteTrack)**.
- Trả lời câu hỏi nghiên cứu: *"Những yếu tố nào ảnh hưởng nhiều nhất đến độ chính xác và độ ổn định của hệ thống bám vết ADAS?"*

### 🧪 Các Thí nghiệm Bóc tách Trọng tâm:
1. **Ablation 1 - Ngưỡng phát hiện cấp 1 & cấp 2 của ByteTrack**:
   - Khảo sát lưới tham số: `track_high_thresh` $\in \{0.5, 0.6, 0.7\}$ và `track_low_thresh` $\in \{0.1, 0.2, 0.3\}$.
   - Đánh giá tác động đến số lượng **ID Switches** và tỷ lệ mất dấu đối tượng khi xe di chuyển qua vùng bóng râm / góc khuất.
2. **Ablation 2 - Độ dài bộ đệm nhớ vết (`track_buffer`)**:
   - Thử nghiệm `track_buffer` $\in \{15, 30, 60\}$ frames (tương đương 0.5s, 1.0s, 2.0s trên video 30 FPS).
   - Đánh giá khả năng khôi phục vết sau khi vật thể bị che khuất tạm thời (Occlusion Recovery).
3. **Ablation 3 - Xây dựng Bộ sưu tập Thất bại (Failure Gallery)**:
   - Trích xuất và phân tích ảnh các ca khó: Nhận diện vật thể nhỏ ở khoảng cách xa (>50m), đối tượng bị che khuất một phần (partial occlusion), và điều kiện ban đêm chói đèn pha (glare).

### 📦 Đầu ra Nghiệm thu TR-10:
1. File cấu hình tối ưu `configs/detection/tracker_config.yaml`.
2. Bảng so sánh tham số Baseline vs Proposed Ablation.
3. Thư mục ảnh minh họa phân tích lỗi `docs/failure_gallery/` cho báo cáo KLTN.

---

## 3. BƯỚC TR-11: Tích hợp Đa nhiệm & Đo đạc Benchmark trên GPU Local

### 🎯 Mục tiêu Khoa học
- Chuyển toàn bộ trọng số chiến thắng từ Kaggle về máy trạm Local (trang bị GPU **RTX 4060 / 5060 Ti**) của nhóm đồ án.
- Thực thi Replay toàn bộ `IntegratedPipeline` gồm đủ 3 thành phần:
  - **Lane Detection**: UFLDv2 (do Quân phụ trách)
  - **Object Detection & ByteTrack**: YOLOv10s (do Triết phụ trách)
  - **Metric Depth & TTC**: Depth Anything V2 / Geometry (do Khang phụ trách)
- Đo đạc độ trễ đầu cuối (End-to-End Latency), thông lượng (FPS) và bộ nhớ đồ họa (Peak VRAM) trên cùng một cấu hình phần cứng thực tế thống nhất.

### 📌 Các Hạng mục Triển khai:
1. Tải file `best.pt` của seed tối ưu nhất về đặt tại `weights/detection/best_yolov10s.pt`.
2. Chạy module tích hợp chuẩn `adas_baselines.detection.external` thông qua `IntegratedPipeline`.
3. Đo đạc độ trễ các thành phần theo bảng phân bổ thời gian (Latency Breakdown):
   $$\text{Latency}_{\text{Total}} = T_{\text{preprocess}} + T_{\text{detect}} + T_{\text{track}} + T_{\text{lane}} + T_{\text{depth}} + T_{\text{ttc}} + T_{\text{render}}$$
4. Xác minh hệ thống đạt chuẩn Real-time **$\ge 30\text{ FPS}$** với mức chiếm dụng VRAM an toàn ($< 6\text{ GB}$).

### 📦 Đầu ra Nghiệm thu TR-11:
1. File kết quả `benchmark_local_rtx4060.jsonl` / `.csv`.
2. Video demo kết quả ghép nối hoàn chỉnh hiển thị Bounding Box, Track ID, Lane Lines, Depth Heatmap và Cảnh báo TTC màu đỏ/vàng.

---

## 4. BƯỚC TR-12: Clean Rerun, Tính Mã băm SHA-256 & Đóng gói Bàn giao Toàn diện

### 🎯 Mục tiêu Khoa học
- Đảm bảo tính toàn vẹn 100% của mã nguồn, mô hình và dữ liệu trước khi nghiệm thu đồ án.
- Đóng gói deliverables theo chuẩn hợp đồng giao diện `Output Contract v1` để bàn giao cho Leader (Quân).

### 📌 Các Hạng mục Triển khai:
1. **Chạy Clean Rerun toàn bộ Test Suite**:
   ```powershell
   # Chạy kiểm thử tự động trên máy Local
   pytest -v tests/detection/
   .\scripts\verify.ps1
   ```
2. **Tính toán và niêm phong Mã băm SHA-256**:
   - Tạo file `SHA256SUMS.txt` chứa mã băm của tất cả trọng số `best.pt`, file cấu hình `.yaml`, và các báo cáo `.csv`.
3. **Đóng gói Deliverables bàn giao cho Leader**:
   - `best_yolo.pt`: Trọng số chính thức của nhánh Detection.
   - `tracker_config.yaml`: Cấu hình ByteTrack tối ưu.
   - `detection_adapter.py`: Module adapter chuẩn contract.
   - `pareto_screening_report.csv` & `confirmation_seeds_report.csv`: Dữ liệu gốc minh chứng cho đồ án.
4. **Hoàn thiện Văn bản Báo cáo KLTN**:
   - Viết chương "Phát hiện đối tượng và Bám vết đa đối tượng trong hệ thống ADAS".
   - Chèn đầy đủ biểu đồ PR-curves, F1-curves, bảng Pareto trade-off 4 chiều, bảng phân tích ANOVA/Mean $\pm$ Std của 3 seeds, và failure cases gallery.

---

## 📋 Bảng Tóm tắt Tiến độ & Deliverables (TR-09 ──► TR-12)

| Bước | Nhiệm vụ | Thời hạn | Deliverables Chính |
| :---: | :--- | :---: | :--- |
| **TR-09** | Confirmation 100 Epochs (Top-2 x 3 Seeds) | 29/09 – 02/10 | 6 Checkpoints `best.pt` + Bảng thống kê $\text{Mean} \pm \text{Std}$ |
| **TR-10** | Ablation Study & Failure Analysis | 02/10 – 03/10 | `tracker_config.yaml` tối ưu + Báo cáo bóc tách + Failure Gallery |
| **TR-11** | Full Integration Replay trên GPU Local | 04/10 – 06/10 | Bảng End-to-End Latency/FPS trên RTX 4060 + Demo Video Full Pipeline |
| **TR-12** | Clean Rerun, SHA-256 & Bàn giao Deliverables | 07/10 – 10/10 | Gói Deliverables có mã băm SHA-256 + Chương báo cáo KLTN hoàn chỉnh |
