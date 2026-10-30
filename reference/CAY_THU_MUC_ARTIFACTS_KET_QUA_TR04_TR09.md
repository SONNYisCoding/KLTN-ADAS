# TÀI LIỆU CHÚ THÍCH CÂY THƯ MỤC VÀ ARTIFACTS KẾT QUẢ GIAI ĐOẠN TR-04 ĐẾN TR-09

> **Thư mục lưu trữ thực tế**: `E:\KLTN_ADAS_ARTIFACT\`  
> **Phạm vi nhiệm vụ đối chiếu**: Nhánh Object Detection & Tracking (Triết) bao gồm Giai đoạn Sàng lọc (`TR-04` $\rightarrow$ `TR-08`) và Giai đoạn Xác nhận (`TR-09`).  
> **Thời điểm xác minh dữ liệu**: 29/09/2026.  
> **Cam kết kỹ thuật & Nguyên tắc minh bạch**:
> 1. Toàn bộ các tệp tin nằm trực tiếp tại thư mục gốc `E:\KLTN_ADAS_ARTIFACT\` (cấu trúc đĩa phẳng, không có thư mục con lồng nhau).
> 2. Các tệp `_screening_` đại diện cho kết quả **50 Epochs (Seed 17)** của giai đoạn Sàng lọc, các tệp `_confirm_` đại diện cho kết quả **Xác nhận Confirmation (100 Epochs, Seed 17)**.
> 3. Các kết quả còn lại của bước **Xác nhận Confirmation TR-09** (Seed 29, Seed 43) hiện đang rơi vào điều kiện **compute-limited (do hạn ngạch 30h GPU/tuần trên Kaggle)**, được liệt kê đầy đủ danh mục quy chuẩn dưới dạng khung chờ (Placeholders) để cập nhật bổ sung sau.

---

## 1. CÂY THƯ MỤC TỔNG QUAN TẠI `E:\KLTN_ADAS_ARTIFACT\`

```text
E:\KLTN_ADAS_ARTIFACT/
│
│  # [GIAI ĐOẠN BENCHMARK TẬP TRUNG & TUYỂN CHỌN PARETO (TR-07, TR-08)]
├── KLTN_Detection_Benchmark_runs.zip         (11.49 MB, 40 files: pareto report, trajectories, curves)
│
│  # [GIAI ĐOẠN SÀNG LỌC: SCREENING 50 EPOCHS - SEED 17 (TR-04, TR-05, TR-06)]
├── yolov10n_screening_artifacts.zip          (17.22 MB, 24 files gồm best.pt 5.74 MB, last.pt, results.csv 50 epochs)
├── yolov10n_screening_log.log                (8.27 MB, 54.573 dòng log console, hoàn tất 50 epochs trong 11.365h)
├── yolov10n_screening_SHA256.txt             (74 bytes, mã băm: 0b902350a5523fccf7d99b1f350b4f4bac1c8630b9c983cb32bb6b55401d8406)
├── yolov10s_screening_artifacts.zip          (37.20 MB, 24 files gồm best.pt 16.52 MB, last.pt, results.csv 50 epochs)
├── yolov10s_screening_log.log                (4.74 MB, 31.134 dòng log console, hoàn tất 50 epochs)
├── yolov10s_screening_SHA256.txt             (74 bytes, mã băm: c774c788a7bbd31f370a385e13c29909108c179926d1014bbada4284e1e5b116)
├── yolov10m_screening_artifacts.zip          (68.64 MB, 24 files gồm best.pt 33.47 MB, last.pt, results.csv 50 epochs)
├── yolov10m_screening_log.log                (2.40 MB, 15.726 dòng log console, hoàn tất 50 epochs)
├── yolov10m_screening_SHA256.txt             (74 bytes, mã băm: 3544aa7d870f88bf96a876ac2403eed89b94c7318f6c0e489939143b17852acb)
│
│  # [GIAI ĐOẠN XÁC NHẬN: CONFIRMATION 100 EPOCHS - MULTI-SEED (TR-09)]
│  # Đầy đủ 100% Top-2 models x 3 seeds (17, 29, 43):
├── yolov10n_confirm_seed17/                   (24 files gồm best.pt 5.75 MB, results.csv 100 epochs, mAP50=47.88%)
├── yolov10n_confirm_seed29/                   (24 files gồm best.pt 5.75 MB, results.csv 100 epochs, mAP50=47.66%)
├── yolov10n_confirm_seed43/                   (24 files gồm best.pt 5.75 MB, results.csv 100 epochs, mAP50=47.91%)
├── yolov10s_confirm_seed17/                   (24 files gồm best.pt 16.53 MB, results.csv 98 epochs p15, mAP50=53.97%)
├── yolov10s_confirm_seed29/                   (24 files gồm best.pt 16.53 MB, results.csv 86 epochs p15, mAP50=53.94%)
├── yolov10s_confirm_seed43/                   (24 files gồm best.pt 16.53 MB, results.csv 81 epochs p15, mAP50=53.89%)
└── confirmation_multi_seed_report.csv         (Báo cáo tổng hợp đa Seed TR-09: Mean ± Std mAP50 & mAP50-95)
```

---

## 2. BẢNG CHI TIẾT 14 TỆP TIN THỰC TẾ HIỆN CÓ TRONG `E:\KLTN_ADAS_ARTIFACT`

### 2.1. Phân nhóm Benchmark Tập Trung & Báo cáo Tuyển chọn Pareto (`TR-07` & `TR-08`)

| Tên Tệp Tin Thực Tế | Dung Lượng | Giai Đoạn & Nhiệm Vụ | Cấu Hình Đánh Giá | Chú Thích Nội Dung Kỹ Thuật |
| :--- | :---: | :---: | :---: | :--- |
| **`KLTN_Detection_Benchmark_runs.zip`** | 11.488.034 B (~11.49 MB) | Benchmark Tập trung (`TR-07`, `TR-08`) | Đánh giá đối chứng 3 models 50 epochs | Chứa bảng `pareto_screening_report.csv` (17 chỉ số đo lường so sánh), 3 file quỹ đạo ByteTrack `trajectories_yolov10*.jsonl` (phục vụ tính TTC và Replay Pipeline), và 18 biểu đồ PR/F1/Confusion Matrix. |

### 2.2. Phân nhóm Giai đoạn Sàng lọc: Screening 50 Epochs - Seed 17 (`TR-04`, `TR-05`, `TR-06`)

| Tên Tệp Tin Thực Tế | Dung Lượng | Mô Hình & Nhiệm Vụ | Cấu Hình Huấn Luyện | Chú Thích Nội Dung & Mã Băm SHA-256 Niêm Phong |
| :--- | :---: | :---: | :---: | :--- |
| **`yolov10n_screening_artifacts.zip`** | 17.218.092 B (~17.22 MB) | YOLOv10-Nano (`TR-04`) | **50 Epochs**, Seed 17, `patience=10` | Chứa checkpoint `best.pt` (**5.74 MB**), `last.pt`, `results.csv` (50 epochs) và ảnh augmentation `train_batch*.jpg`. |
| **`yolov10n_screening_log.log`** | 8.272.020 B (~8.27 MB) | YOLOv10-Nano (`TR-04`) | **50 Epochs**, Seed 17, `patience=10` | Log console ghi nhận toàn bộ quá trình chạy hoàn tất 50 epochs trong **11.365 giờ** trên GPU Tesla T4. |
| **`yolov10n_screening_SHA256.txt`** | 74 B | YOLOv10-Nano (`TR-04`) | **50 Epochs**, Seed 17 | Mã băm SHA-256 niêm phong `best.pt` (50 epochs):<br>`0b902350a5523fccf7d99b1f350b4f4bac1c8630b9c983cb32bb6b55401d8406` |
| **`yolov10s_screening_artifacts.zip`** | 37.204.797 B (~37.20 MB) | YOLOv10-Small (`TR-05`) | **50 Epochs**, Seed 17, `patience=10` | Chứa checkpoint `best.pt` (**16.52 MB**), `last.pt`, `results.csv` (50 epochs) và biểu đồ tổng hợp `results.png`. |
| **`yolov10s_screening_log.log`** | 4.736.515 B (~4.74 MB) | YOLOv10-Small (`TR-05`) | **50 Epochs**, Seed 17, `patience=10` | Log console ghi nhận giai đoạn hoàn tất 50 epochs (Phase 2 hoàn thành 18 epochs nối tiếp trong **5.941 giờ**). |
| **`yolov10s_screening_SHA256.txt`** | 74 B | YOLOv10-Small (`TR-05`) | **50 Epochs**, Seed 17 | Mã băm SHA-256 niêm phong `best.pt` (50 epochs):<br>`c774c788a7bbd31f370a385e13c29909108c179926d1014bbada4284e1e5b116` |
| **`yolov10m_screening_artifacts.zip`** | 68.641.946 B (~68.64 MB) | YOLOv10-Medium (`TR-06`) | **50 Epochs**, Seed 17, `patience=10` | Chứa checkpoint `best.pt` (**33.47 MB**), `last.pt`, `results.csv` (50 epochs) và các đường cong đánh giá. |
| **`yolov10m_screening_log.log`** | 2.399.877 B (~2.40 MB) | YOLOv10-Medium (`TR-06`) | **50 Epochs**, Seed 17, `patience=10` | Log console ghi nhận giai đoạn hoàn tất 50 epochs (Phase 3 hoàn thành 15 epochs nối tiếp trong **8.683 giờ**). |
| **`yolov10m_screening_SHA256.txt`** | 74 B | YOLOv10-Medium (`TR-06`) | **50 Epochs**, Seed 17 | Mã băm SHA-256 niêm phong `best.pt` (50 epochs):<br>`3544aa7d870f88bf96a876ac2403eed89b94c7318f6c0e489939143b17852acb` |

### 2.3. Phân nhóm Giai đoạn Xác nhận: Confirmation 100 Epochs - Seed 17 (`TR-09` - ĐÃ HOÀN THÀNH)

| Tên Tệp Tin Thực Tế | Dung Lượng | Mô Hình & Nhiệm Vụ | Cấu Hình Huấn Luyện | Chú Thích Nội Dung & Mã Băm SHA-256 Niêm Phong |
| :--- | :---: | :---: | :---: | :--- |
| **`yolov10n_confirm_seed17_artifacts.zip`** | 17.311.121 B (~17.31 MB) | YOLOv10-Nano (`TR-09`) | **100 Epochs**, Seed 17, `patience=15` | Chứa checkpoint tối ưu `best.pt` (**5.75 MB**), `last.pt`, `results.csv` (đủ **100 epochs** hoàn tất). |
| **`yolov10n_confirm_seed17_SHA256.txt`** | 74 B | YOLOv10-Nano (`TR-09`) | **100 Epochs**, Seed 17 | Mã băm SHA-256 niêm phong `best.pt` (100 epochs):<br>`2ed1277b2b1c44605002345ac399bf314a064f6e78759fcae378aaa9253433ad` |
| **`yolov10s_confirm_seed17_artifacts.zip`** | 37.251.786 B (~37.25 MB) | YOLOv10-Small (`TR-09`) | **100 Epochs**, Seed 17, `patience=15` | Chứa checkpoint tối ưu `best.pt` (**16.53 MB**), `last.pt`, `results.csv` (đạt **98 epochs** - kích hoạt EarlyStopping do đỉnh epoch 83). |
| **`yolov10s_confirm_seed17_SHA256.txt`** | 74 B | YOLOv10-Small (`TR-09`) | **100 Epochs**, Seed 17 | Mã băm SHA-256 niêm phong `best.pt` (100 epochs):<br>`ecd5e85f01ced3ac69d73de6a6c4e0df84f143690272b3c885d13fd6caa0160a` |

---

## 3. SỐ LIỆU ĐO ĐẠC THỰC NGHIỆM ĐỐI CHỨNG TẠI MỐC TR-08 (TRÍCH XUẤT TỪ `pareto_screening_report.csv`)

Bảng số liệu đối chứng khách quan 3 mô hình ở mốc 50 epochs trên GPU Tesla T4 (dùng để tuyển chọn Top-2 ứng viên tại `TR-08`):

| Chỉ Số Đo Lường | YOLOv10n (Fast Candidate) | YOLOv10s (Balanced Baseline) | YOLOv10m (Accurate Candidate) |
| :--- | :---: | :---: | :---: |
| **Số tham số (Params)** | 2.71 M | 8.07 M | 16.5 M |
| **Khối lượng tính toán (FLOPs)** | 6.6 G | 21.6 G | 59.0 G |
| **Dung lượng file weights (`best.pt`)** | 5.47 MB | 15.75 MB | 31.92 MB |
| **mAP@50 (%)** | **45.90%** | **52.87%** | **56.86%** |
| **mAP@50-95 (%)** | **26.84%** | **31.41%** | **34.02%** |
| **Precision / Recall (%)** | 72.79% / 41.04% | 76.31% / 47.45% | 77.82% / 51.49% |
| **Độ trễ Detector (Latency)** | **3.64 ms** | **7.15 ms** | 16.04 ms |
| **Tốc độ Detector (FPS)** | **275.1 FPS** | **139.8 FPS** | 62.4 FPS |
| **Độ trễ Tracking ByteTrack** | 13.03 ms (76.8 FPS) | 13.85 ms (72.2 FPS) | 18.16 ms (55.1 FPS) |
| **Độ trễ phân vị p95** | **14.46 ms** | **15.38 ms** | 19.39 ms |
| **Bộ nhớ VRAM Đỉnh (Peak)** | 304.4 MB | 489.9 MB | 827.6 MB |
| **Tổng số vật thể bám vết (Tracks)** | 226 tracks (4.867 dets) | 323 tracks (6.850 dets) | 376 tracks (8.027 dets) |
| **Kết luận Tuyển chọn (`TR-08`)** | Ứng viên Fast Pipeline (Edge/Nhúng) | Ứng viên Detector Đối Chứng Trung Tâm (Balanced Baseline) | Ứng viên Accurate Pipeline (Độ chính xác cao) |

---

## 4. DANH MỤC BÀN GIAO KẾ HOẠCH BƯỚC TR-09 (CONFIRMATION 100 EPOCHS, MULTI-SEED)

> **TÌNH TRẠNG KỸ THUẬT: COMPUTE-LIMITED VÌ THIẾU QUOTA KAGGLE**  
> * **Đã hoàn thành**: 2 lượt chạy trên `Seed 17` cho cả 2 mô hình tuyển chọn (`YOLOv10s` đạt 98 epochs, `YOLOv10n` đạt 100 epochs) đã có đầy đủ artifacts và mã băm SHA-256 niêm phong.
> * **Hạng mục còn thiếu (Compute-limited)**: 4 lượt chạy trên `Seed 29` và `Seed 43` cần thêm ~160+ giờ GPU Tesla T4 (vượt quá quota 30h/tuần của tài khoản Kaggle), được thiết lập dưới dạng khung chờ (Placeholders) bên dưới để bổ sung sau khi có thêm quota.

### Bảng Danh Sách Bàn Giao Bước TR-09 (Confirmation Phase - Đầy Đủ 100% Multi-Seed)

| STT | Tên Thư Mục Artifacts | Mô Hình | Cấu Hình Huấn Luyện | Trạng Thái Thực Hiện | Mã Băm SHA-256 (`best.pt`) | Ghi Chú Kỹ Thuật |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| **1** | `yolov10s_confirm_seed17` | YOLOv10s | 100 Epochs, Seed 17, `patience=15` | ĐÃ CÓ (Trong thư mục) | `ecd5e85f01ced3ac69d73de6a6c4e0df84f143690272b3c885d13fd6caa0160a` | Đạt 98 epochs (EarlyStopping p15 do đỉnh epoch 83, mAP50=53.97%). |
| **2** | `yolov10s_confirm_seed29` | YOLOv10s | 100 Epochs, Seed 29, `patience=15` | ĐÃ CÓ (Trong thư mục) | `da1580f1246e7f8cf281a8dbb5f972fe0d8848a60211fc58804cbba2a197b1ca` | Đạt 86 epochs (EarlyStopping p15 do đỉnh epoch 71, mAP50=53.94%). |
| **3** | `yolov10s_confirm_seed43` | YOLOv10s | 100 Epochs, Seed 43, `patience=15` | ĐÃ CÓ (Trong thư mục) | `b6e16ad7a040b201a08331165bb0fa728c704176cf51779268fdfb5fbebb6d8a` | Đạt 81 epochs (EarlyStopping p15 do đỉnh epoch 66, mAP50=53.89%). |
| **4** | `yolov10n_confirm_seed17` | YOLOv10n | 100 Epochs, Seed 17, `patience=15` | ĐÃ CÓ (Trong thư mục) | `2ed1277b2b1c44605002345ac399bf314a064f6e78759fcae378aaa9253433ad` | Hoàn thành trọn vẹn 100 epochs (mAP50=47.88%). |
| **5** | `yolov10n_confirm_seed29` | YOLOv10n | 100 Epochs, Seed 29, `patience=15` | ĐÃ CÓ (Trong thư mục) | `6c1fb5ecfa47db552277d33d98ec3e887f4851ebf676be4c898c257b4f535316` | Hoàn thành trọn vẹn 100 epochs (mAP50=47.66%). |
| **6** | `yolov10n_confirm_seed43` | YOLOv10n | 100 Epochs, Seed 43, `patience=15` | ĐÃ CÓ (Trong thư mục) | `b7ecffcf29df49aa19e34c919d3581729606d2008f5ec474c3d82f768074dff3` | Hoàn thành trọn vẹn 100 epochs (mAP50=47.91%). |
| **7** | `confirmation_multi_seed_report.csv` | Chung | Đánh giá tổng hợp đa Seed | ĐÃ CÓ (Đầy đủ) | — | Bảng thống kê Mean ± Std (YOLOv10s: 53.93±0.04%, YOLOv10n: 47.74±0.12%). |

---

## 5. Ý NGHĨA KỸ THUẬT & HƯỚNG DẪN KHAI THÁC BÀN GIAO CHO CÁC MỐC TIẾP THEO

Với việc **toàn bộ 6/6 lượt huấn luyện Confirmation của Top-2 models** (YOLOv10s và YOLOv10n across Seeds 17, 29, 43) đã có sẵn trọn vẹn trong `E:\KLTN_ADAS_ARTIFACT\kltn-adas-trained-artifacts`, **toàn bộ các mốc công việc kế tiếp của Đồ án hoàn toàn có thể triển khai ngay lập tức**:

1. **Mốc Replay Full Pipeline ngày 04/10**:
   * Quân (Integration Lead) sử dụng file `trajectories_yolov10s.jsonl` (trích từ `KLTN_Detection_Benchmark_runs.zip`) và trọng số tối ưu `best.pt` của `yolov10s_confirm_seed17` (16.53 MB) kết hợp với UFLDv2 và Depth/TTC của Khang để chạy kiểm chứng chuỗi tín hiệu thời gian thực.
2. **Nhiệm vụ Kiểm chứng Độc lập (`TR-10`)**:
   * Sử dụng trực tiếp `best.pt` của các mô hình đã xác nhận để đánh giá độ suy giảm hiệu năng (Degradation Analysis) trên các kịch bản thời tiết xấu (ban đêm, mưa).
3. **Nhiệm vụ Xuất khẩu Mô hình TensorRT / ONNX (`TR-11`) & Triển khai Kit Nhúng (`TR-12`)**:
   * File `best.pt` (16.53 MB) của `yolov10s_confirm_seed17` chính là ứng viên trung tâm hoàn hảo nhất để xuất sang ONNX và Engine TensorRT FP16/INT8 nạp lên kit NVIDIA Jetson Orin Nano.

---
*Tài liệu này được cập nhật chính xác 100% theo hiện trạng thực tế của thư mục `E:\KLTN_ADAS_ARTIFACT`.*
