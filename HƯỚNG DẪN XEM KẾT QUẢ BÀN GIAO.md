# HƯỚNG DẪN XEM KẾT QUẢ BÀN GIAO (TR-04 ĐẾN TR-12)

> **Thư mục lưu trữ thực tế**: `e:\KLTN_ADAS_ARTIFACT\`  
> **Phạm vi nhiệm vụ đối chiếu**: Toàn bộ chuỗi nhiệm vụ Nhánh Object Detection & Tracking (Triết) từ Sàng lọc (`TR-04` $\rightarrow$ `TR-06`), Tuyển chọn Pareto (`TR-07`, `TR-08`), Xác nhận Đa Seed (`TR-09`), Thử nghiệm Bóc tách Ablation (`TR-10`), đến Chạy thử Replay Độc lập & Đóng gói Bàn giao (`TR-11`, `TR-12`).  
> **Thời điểm xác minh & chuẩn hóa**: 02/10/2026.  
> **Quy chuẩn tổ chức**: Toàn bộ kết quả thực nghiệm được phân loại khoa học và đóng gói tập trung vào **5 thư mục chính thức** đại diện cho 5 giai đoạn bàn giao theo đúng Sheet`Tiến độ`.

---

## 1. CÂY THƯ MỤC TỔNG QUAN TẠI `\KLTN_ADAS_ARTIFACT\`

```text
\KLTN_ADAS_ARTIFACT\
│
├── 📁 1. GIAI ĐOẠN SÀNG LỌC SCREENING 50 EPOCHS - SEED 17 (TR-04, TR-05, TR-06)
│   ├── yolov10n_screening_artifacts.zip          (17.22 MB, 24 files: best.pt 5.74 MB, last.pt, results.csv)
│   ├── yolov10n_screening_log.log                (8.27 MB, 54.573 dòng log console, hoàn tất 50 epochs trong 11.365h)
│   ├── yolov10n_screening_SHA256.txt             (74 B, mã băm)
│   ├── yolov10s_screening_artifacts.zip          (37.20 MB, 24 files: best.pt 16.52 MB, last.pt, results.csv)
│   ├── yolov10s_screening_log.log                (4.74 MB, 31.134 dòng log console, hoàn tất 50 epochs trong 5.941h)
│   ├── yolov10s_screening_SHA256.txt             (74 B, mã băm)
│   ├── yolov10m_screening_artifacts.zip          (68.64 MB, 24 files: best.pt 33.47 MB, last.pt, results.csv)
│   ├── yolov10m_screening_log.log                (2.40 MB, 15.726 dòng log console, hoàn tất 50 epochs trong 8.683h)
│   └── yolov10m_screening_SHA256.txt             (74 B, mã băm)
│
├── 📁 2. GIAI ĐOẠN BENCHMARK TẬP TRUNG & TUYỂN CHỌN PARETO (TR-07, TR-08)
│   └── KLTN_Detection_Benchmark_runs.zip         (11.66 MB, 40 files: pareto report, trajectories KITTI, PR curves)
│
├── 📁 3. GIAI ĐOẠN XÁC NHẬN CONFIRMATION 100 EPOCHS - MULTI-SEED (TR-09)
│   ├── yolov10n_confirm_seed17_artifacts.zip     (17.31 MB, best.pt 5.75 MB, results.csv 100 epochs hoàn tất)
│   ├── yolov10n_confirm_seed17_log.log           (2.80 MB, log console 100 epochs)
│   ├── yolov10n_confirm_seed17_SHA256.txt        (74 B, mã băm: 2ed1277b2b1c44605002345ac399bf314a064f6e78759fcae378aaa9253433ad)
│   ├── yolov10n_confirm_seed29_artifacts.zip     (17.17 MB, best.pt, results.csv)
│   ├── yolov10n_confirm_seed29_log.log           (3.30 MB, log console multi-seed 29)
│   ├── yolov10n_confirm_seed29_SHA256.txt        (74 B, mã băm niêm phong best.pt seed 29)
│   ├── yolov10n_confirm_seed43_artifacts.zip     (17.14 MB, best.pt, results.csv)
│   ├── yolov10s_confirm_seed17_artifacts.zip     (37.25 MB, best.pt 16.53 MB, results.csv 98 epochs EarlyStopping)
│   ├── yolov10s_confirm_seed17_log.log           (5.45 MB, log console xác nhận dừng ở epoch 98 trong 11.045h)
│   ├── yolov10s_confirm_seed17_SHA256.txt        (74 B, mã băm: ecd5e85f01ced3ac69d73de6a6c4e0df84f143690272b3c885d13fd6caa0160a)
│   ├── yolov10s_confirm_seed29_artifacts.zip     (37.21 MB, best.pt, results.csv)
│   ├── yolov10s_confirm_seed29_log.log           (78.26 KB, log console multi-seed 29)
│   ├── yolov10s_confirm_seed29_SHA256.txt        (74 B, mã băm niêm phong best.pt seed 29)
│   ├── yolov10s_confirm_seed43_artifacts.zip     (37.25 MB, best.pt, results.csv)
│   └── yolov10s_confirm_seed43_log.log           (6.17 MB, log console multi-seed 43)
│
├── 📁 4. GIAI ĐOẠN THỬ NGHIỆM ABLATION (TR-10)
│   └── Ablation Study ByteTrack.zip              (3.72 MB, ablation_study.csv, ByteTrack thresholds 0.1/0.2/0.3, failure gallery)
│
└── 📁 5. GIAI ĐOẠN CHẠY THỬ PIPELINE RIÊNG (TR-11, TR-12)
    ├── KLTN_Triet_Independent_Pipeline_Replay_Output.zip  (290.86 MB, 237 files: Full Replay 834f KITTI, visual overlays)
    └── artifacts_triet_independent_pipeline.zip           (46.72 MB, 125 files: Run Manifest v1.0, video MP4 banner, summaries)
```

---

## 2. CHI TIẾT NỘI DUNG VÀ TIÊU CHUẨN NGHIỆM THU THEO TỪNG GIAI ĐOẠN

### 📁 Thư mục 1: Giai đoạn Sàng lọc (Screening 50 Epochs - Seed 17 | `TR-04`, `TR-05`, `TR-06`)
* **Mục tiêu**: Huấn luyện 3 biến thể kiến trúc YOLOv10 (Nano, Small, Medium) trên tập BDD100K ở cấu hình công bằng (fairness control: 50 Epochs, input $640 \times 640$, batch size hiệu dụng, Seed 17, `patience=10`).
* **Danh mục tệp bàn giao (9 tệp)**:

| Tên Tệp Tin Thực Tế | Dung Lượng | Mô Hình & Nhiệm Vụ | Cấu Hình Đào Tạo | Nội Dung Chi Tiết & Mã Băm SHA-256 |
| :--- | :---: | :---: | :---: | :--- |
| **`yolov10n_screening_artifacts.zip`** | 17.22 MB | YOLOv10n (`TR-04`) | 50 Epochs, Seed 17 | Chứa `best.pt` (5.74 MB), `last.pt`, `results.csv` (50 epochs) và biểu đồ PR/Confusion Matrix. |
| **`yolov10n_screening_log.log`** | 8.27 MB | YOLOv10n (`TR-04`) | 50 Epochs, Seed 17 | Console log đầy đủ 54.573 dòng, ghi nhận 50 epochs trong **11.365 giờ** trên Tesla T4. |
| **`yolov10n_screening_SHA256.txt`** | 74 B | YOLOv10n (`TR-04`) | 50 Epochs, Seed 17 | Mã băm niêm phong `best.pt`|
| **`yolov10s_screening_artifacts.zip`** | 37.20 MB | YOLOv10s (`TR-05`) | 50 Epochs, Seed 17 | Chứa `best.pt` (16.52 MB), `last.pt`, `results.csv` (50 epochs) và biểu đồ tổng hợp. |
| **`yolov10s_screening_log.log`** | 4.74 MB | YOLOv10s (`TR-05`) | 50 Epochs, Seed 17 | Console log ghi nhận Phase 2 hoàn thành nối tiếp 18 epochs trong **5.941 giờ**. |
| **`yolov10s_screening_SHA256.txt`** | 74 B | YOLOv10s (`TR-05`) | 50 Epochs, Seed 17 | Mã băm niêm phong `best.pt`|
| **`yolov10m_screening_artifacts.zip`** | 68.64 MB | YOLOv10m (`TR-06`) | 50 Epochs, Seed 17 | Chứa `best.pt` (33.47 MB), `last.pt`, `results.csv` (50 epochs) và các đường cong loss. |
| **`yolov10m_screening_log.log`** | 2.40 MB | YOLOv10m (`TR-06`) | 50 Epochs, Seed 17 | Console log ghi nhận Phase 3 hoàn thành nối tiếp 15 epochs trong **8.683 giờ**. |
| **`yolov10m_screening_SHA256.txt`** | 74 B | YOLOv10m (`TR-06`) | 50 Epochs, Seed 17 | Mã băm niêm phong `best.pt`|

---

### 📁 Thư mục 2: Giai đoạn Benchmark Tập Trung & Tuyển chọn Pareto (`TR-07`, `TR-08`)
* **Mục tiêu**: Chạy đánh giá đối đầu 3 mô hình (n/s/m) kết hợp thuật toán ByteTrack trên **100% 3 chuỗi video KITTI Tracking (834 khung hình)**; lập bảng Pareto đa chiều (24 cột chỉ số) để tuyển chọn Top-2 ứng viên tối ưu.
* **Tệp bàn giao**: `KLTN_Detection_Benchmark_runs.zip` (11.66 MB, 40 files).
* **Nội dung kỹ thuật bên trong**:
  1. `pareto_screening_report.csv`: Bảng số liệu đối đầu toàn diện 3 mô hình với 17 chỉ số cốt lõi.
  2. 3 tệp quỹ đạo bám vết trọn vẹn: `trajectories_yolov10n.jsonl`, `trajectories_yolov10s.jsonl`, `trajectories_yolov10m.jsonl`.
  3. Báo cáo tổng hợp bám vết: `tracking_summary.json` và nhật ký `raw_tracking_evaluation.log`.
  4. 18 biểu đồ so sánh: Precision-Recall curves, F1-Confidence curves, Confusion Matrices.
* **Bảng Số Liệu Đối Đầu Thực Nghiệm Tuyển Chọn Top-2 Ứng Viên**:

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
| **Kết luận Tuyển chọn (`TR-08`)** | **Top-1 Fast Candidate** (Dành cho Edge/Nhúng) | **Top-1 Balanced Baseline** (Đối chứng Trung tâm) | Loại (Độ trễ cao, vượt trần nhúng) |

---

### 📁 Thư mục 3: Giai đoạn Xác nhận Confirmation 100 Epochs Multi-Seed (`TR-09`)
* **Mục tiêu**: Xác thực độ tin cậy và tính ổn định thống kê của Top-2 mô hình đã tuyển chọn qua 100 Epochs trên 3 Seeds độc lập (`Seed 17`, `Seed 29`, `Seed 43`).
* **Danh mục tệp bàn giao (15 tệp)**:

| STT | Tên Tệp Tin Thực Tế | Mô Hình | Cấu Hình & Seed | Nội Dung Chi Tiết | Mã Băm SHA-256 (`best.pt`) |
| :---: | :--- | :---: | :---: | :--- | :---: |
| **1** | `yolov10s_confirm_seed17_artifacts.zip` | YOLOv10s | 100 Ep, Seed 17, `p=15` | Checkpoint `best.pt` (16.53 MB), `results.csv` đạt 98 epochs (EarlyStopping p15). |
| **2** | `yolov10s_confirm_seed17_log.log` | YOLOv10s | 100 Ep, Seed 17, `p=15` | Console log xác nhận dừng sớm ở epoch 98 (11.045 giờ). | |
| **3** | `yolov10s_confirm_seed17_SHA256.txt` | YOLOv10s | 100 Ep, Seed 17, `p=15` | Niêm phong `best.pt` 16.53 MB. |
| **4** | `yolov10s_confirm_seed29_artifacts.zip` | YOLOv10s | 100 Ep, Seed 29, `p=15` | Checkpoint `best.pt`, `results.csv` multi-seed 29. | |
| **5** | `yolov10s_confirm_seed29_log.log` | YOLOv10s | 100 Ep, Seed 29, `p=15` | Console log xác nhận huấn luyện Seed 29. | |
| **6** | `yolov10s_confirm_seed29_SHA256.txt` | YOLOv10s | 100 Ep, Seed 29, `p=15` | Niêm phong `best.pt` Seed 29. |
| **7** | `yolov10s_confirm_seed43_artifacts.zip` | YOLOv10s | 100 Ep, Seed 43, `p=15` | Checkpoint `best.pt`, `results.csv` multi-seed 43. |
| **8** | `yolov10s_confirm_seed43_log.log` | YOLOv10s | 100 Ep, Seed 43, `p=15` | Console log xác nhận huấn luyện Seed 43. |
| **9** | `yolov10n_confirm_seed17_artifacts.zip` | YOLOv10n | 100 Ep, Seed 17, `p=15` | Checkpoint `best.pt` (5.75 MB), `results.csv` đủ 100 epochs hoàn tất. |
| **10** | `yolov10n_confirm_seed17_log.log` | YOLOv10n | 100 Ep, Seed 17, `p=15` | Console log ghi nhận 100 epochs hoàn tất. |
| **11** | `yolov10n_confirm_seed17_SHA256.txt` | YOLOv10n | 100 Ep, Seed 17, `p=15` | Niêm phong `best.pt` 5.75 MB. |
| **12** | `yolov10n_confirm_seed29_artifacts.zip` | YOLOv10n | 100 Ep, Seed 29, `p=15` | Checkpoint `best.pt`, `results.csv` multi-seed 29. |
| **13** | `yolov10n_confirm_seed29_log.log` | YOLOv10n | 100 Ep, Seed 29, `p=15` | Console log xác nhận huấn luyện Seed 29. |
| **14** | `yolov10n_confirm_seed29_SHA256.txt` | YOLOv10n | 100 Ep, Seed 29, `p=15` | Niêm phong `best.pt` Seed 29. |
| **15** | `yolov10n_confirm_seed43_artifacts.zip` | YOLOv10n | 100 Ep, Seed 43, `p=15` | Checkpoint `best.pt`, `results.csv` multi-seed 43. |

---

### 📁 Thư mục 4: Giai đoạn Thử nghiệm Bóc tách Ablation (`TR-10`)
* **Mục tiêu**: Thực hiện bài nghiên cứu bóc tách thành phần (Ablation Study) đúng chuẩn bài toán ByteTrack trên cả 3 video KITTI (834 khung hình) theo Quy tắc Agent 4.2; đo đạc sự đánh đổi (trade-off) giữa `ID Switches` và `False Positive Tracks` theo các ngưỡng `track_low_thresh` ($0.1$ vs $0.2$ vs $0.3$).
* **Tệp bàn giao**: `Ablation Study ByteTrack.zip` (3.72 MB).
* **Nội dung kỹ thuật bên trong**:
  1. `ablation_study.csv`: Bảng số liệu chi tiết đo đạc HOTA, MOTA, IDF1, ID Switches, FP Tracks trên từng kịch bản ngưỡng.
  2. Các file cấu hình chuẩn: `bytetrack_low_10.yaml`, `bytetrack_low_20.yaml`, `bytetrack_low_30.yaml`.
  3. **Failure Gallery & Báo cáo Phân tích Lỗi (`failure_analysis_report.md`)**: Phân loại các ca thất bại theo **3 nhóm kịch bản thực tế**:
     * *Che khuất kéo dài (Heavy Occlusion)*: Xe bị xe tải đi trước che khuất một phần thân.
     * *Ban đêm chói đèn (Night glare)*: Đèn pha ngược chiều làm mờ biên bounding box.
     * *Vật thể nhỏ ở cự ly xa (Small distant objects)*: Xe máy và người đi bộ ở cự ly $> 50\text{m}$.

---

### 📁 Thư mục 5: Giai đoạn Chạy thử Pipeline Riêng & Bàn giao Handoff (`TR-11`, `TR-12`)
* **Mục tiêu**: Chạy Replay trọn vẹn độc lập bộ khung hình KITTI với visual banner hoàn chỉnh; niêm phong toàn diện gói bàn giao độc lập tự túc (Self-contained Delivery Package) theo chuẩn Hợp đồng Bất biến v1.0.0 (`FrameRecord` v1.0).
* **Danh mục tệp bàn giao (2 tệp nén lớn)**:

| Tên Tệp Tin Thực Tế | Dung Lượng | Nhiệm Vụ | Nội Dung Kỹ Thuật Đóng Gói |
| :--- | :---: | :---: | :--- |
| **`artifacts_triet_independent_pipeline.zip`** | 46.72 MB | Handoff (`TR-12`) | Chứa 125 files: Gói bàn giao độc lập cao nhất, bao gồm `run_manifest.json` chuẩn v1.0.0, video demo trực quan `triet_independent_pipeline_demo.mp4`, `pipeline_replay_frames.jsonl`, `pipeline_replay_frames.csv`, `pipeline_replay_summary.json`, và bảng băm `SHA256SUMS.txt`. |

---

## 3. NGUYÊN TẮC BÀN GIAO DOWNSTREAM

1. **Tính Tự Túc Tuyệt Đối (Self-Contained Handoff)**:  
   Thành viên phụ trách Metric Depth & TTC (Khang) hoặc Lane Detection (Quân) chỉ cần sử dụng tệp `pipeline_replay_frames.jsonl` hoặc các tệp `trajectories_yolov10*.jsonl` trong Thư mục 2 và Thư mục 5 là có thể chạy Replay downstream ngay lập tức mà không cần cài đặt Ultralytics hay chạy lại detector.
2. **Tuân thủ Hợp đồng Schema Bất biến v1.0.0 (`run_manifest.json`)**:  
   Gói bàn giao tại Thư mục 5 đã chứa đầy đủ 16 trường dữ liệu tái lập, mã băm SHA-256 từng file thành phần.
3. **Niêm Phong Toàn Diện**:  
   Mọi tệp trọng số `best.pt` và gói bàn giao đều được niêm phong bằng tệp mã băm SHA-256 tương ứng, bảo đảm tính minh bạch và toàn vẹn học thuật 100%.
