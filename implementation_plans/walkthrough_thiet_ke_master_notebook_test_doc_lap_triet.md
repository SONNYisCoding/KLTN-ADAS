# Walkthrough - Thiết Kế Master Notebook Kiểm Thử Độc Lập & Pipeline Replay (Nhánh Triết)

## 1. Mục tiêu và Bối cảnh
Để hoàn thành các nhiệm vụ từ **`TR-07` đến `TR-12`** theo [`reference/Tiến độ.txt`](file:///e:/KLTN-ADAS/reference/Tiến%20độ.txt) mà không phải phân tán qua nhiều notebook rời rạc hay tốn hàng chục giờ train lại, chúng ta đã thiết lập một tài liệu kỹ thuật chuyên biệt hướng dẫn dựng Notebook Kaggle hoàn chỉnh mang tên:
**`KLTN_Triet_Independent_Pipeline_Replay.ipynb`**.

Notebook này hoạt động ở chế độ **Đo lường & Kiểm định Độc lập (Inference / Evaluation & Independent Replay)**, chạy trọn gói một mạch duy nhất bằng lệnh **`Save Version` $\rightarrow$ `Save & Run All (Commit)`** trong khoảng **25 – 35 phút** trên GPU Tesla T4.

---

## 2. Các tệp đã tạo và cập nhật

### 2.1. Tài liệu chuyên biệt mới: [`reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md`](file:///e:/KLTN-ADAS/reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md)
Tài liệu cung cấp cẩm nang tự đóng gói gồm:
1. **Bảng chuẩn bị Kaggle Input Datasets**:
   - `kltn-adas-merged-data`: Cung cấp ảnh BDD100K val, KITTI Tracking sequences và video 18 sequences của Integration.
   - `kltn-adas-config`: Cung cấp `bdd100k.yaml` và `timebase.template.yaml`.
   - `kltn-adas-source-bundle`: Cung cấp codebase `adas_baselines` qua `FULL_SOURCE_BUNDLE.md`.
   - `kltn-adas-trained-artifacts`: Cung cấp 7 thư mục runs phẳng chuẩn mực (`yolov10n_screening`, `yolov10s_screening`, `yolov10m_screening`, `yolov10n_confirm_seed17`, `yolov10n_confirm_seed29`, `yolov10s_confirm_seed17`, `yolov10s_confirm_seed29`), mỗi run chứa đầy đủ weights, args.yaml, results.csv, biểu đồ results/confusion_matrix và ảnh validation predictions.
2. **Chi tiết 8 Cells code chuẩn mực**:
   - **Cell 1**: Khai báo cờ `DRY_RUN = True` (cho phép giả lập dữ liệu để chạy kiểm thử 8 Cells trong 30-60 giây mà không cần dataset nặng), cài đặt dependencies theo công thức Bước 11 (`!pip install -q --no-build-isolation cython_bbox lapx ultralytics` giữ nguyên NumPy 2.x của Kaggle Python 3.12 để triệt tiêu 100% xung đột C-ABI), phục dựng mã nguồn, thiết lập biến môi trường `ADAS_DATA_ROOT` & `ADAS_CONFIG_ROOT`, và vá lỗi PyTorch 2.6+ `weights_only=False`.
   - **Cell 2**: Chuẩn bị dữ liệu và checkpoints: Nếu `DRY_RUN = True`, tự động sinh 3 ảnh val 640x640 kèm nhãn YOLO, 5 frames giả lập video KITTI Tracking, và mock checkpoints/artifacts nếu chưa gắn dataset; kết nối trực tiếp phẳng tới `/kaggle/input/datasets/sonnyiscoding/kltn-adas-trained-artifacts`, tự động lập `RUN_REGISTRY` liên kết 7 runs, kiểm tra mã băm SHA-256 niêm phong, và khởi tạo class ghi log kép `CellLogger` (Dual logging + Snapshot Diff) để sinh **File Inventory List** không trùng lặp cho từng Cell.
   - **Cell 3 (TR-07)**: Ghi log vào `cell3_tr07_tracking_benchmark.log`, chạy bám vết `UltralyticsByteTrackAdapter` trên chuỗi KITTI Tracking, đo mAP50, mAP50-95, P/R, FPS, p95 latency, peak VRAM và xuất các file quỹ đạo `trajectories_yolov10*.jsonl`.
   - **Cell 4 (TR-08)**: Ghi log vào `cell4_tr08_pareto_screening.log`, nạp metadata từ `results.csv` (Best Epoch, Train/Val Loss thực tế lúc train), kết hợp số liệu benchmark TR-07 lập bảng Pareto 17 chỉ số, vẽ biểu đồ phân tán Pareto (mAP@50-95 vs Detector Latency), xuất `pareto_screening_report.csv` và `pareto_tradeoff.png`, chốt Top-2: `YOLOv10s` (Balanced) và `YOLOv10n` (Fast).
   - **Cell 5 (TR-09)**: Ghi log vào `cell5_tr09_confirmation.log`, xác thực siêu tham số `seed` từ `args.yaml` và trích xuất số liệu lịch sử từ `results.csv` cho 4 runs đã hoàn tất (Nano: Seed 17, Seed 29; Small: Seed 17, Seed 29), áp dụng điều khoản `compute-limited` minh bạch theo đúng quy chuẩn DoD cho các seeds còn lại (Seed 43), xuất `confirmation_multi_seed_report.csv`.
   - **Cell 6 (TR-10)**: Ghi log vào `cell6_tr10_ablation_failure.log`, Ablation Study trên `YOLOv10s` với các ngưỡng confidence khác nhau (0.1, 0.25, 0.5), xuất `ablation_study.csv` và thu thập toàn bộ ảnh phân tích lỗi gốc (`val_batch*_pred.jpg`, `confusion_matrix*.png`, curves) cùng các mẫu runtime failure vào thư viện ảnh lỗi tập trung `failure_gallery/`.
   - **Cell 7 (TR-11)**: Ghi log vào `cell7_tr11_pipeline_replay.log`, Full Pipeline Replay độc lập tích hợp mô hình của Triết (`YOLOv10s + ByteTrack`) với **Frozen Reference Stack** (`UFLD-R18`, `DAV2 Metric Small`, `robust TTC`) trên 18 sequences của `00_SHARED_INTEGRATION`, xuất bộ 3 file hợp đồng bất biến (`pipeline_replay_frames.jsonl`, `pipeline_replay_frames.csv`, `pipeline_replay_summary.json`) và render **Video demo MP4 hoàn chỉnh**.
   - **Cell 8 (TR-12)**: Ghi log vào `cell8_tr12_final_packaging.log`, tập trung toàn bộ biểu đồ & logs huấn luyện của cả 7 models vào `training_plots_summary/`, ghi nhận nhật ký tái lập `run_manifest.json`, đóng gói toàn bộ kết quả kèm `failure_gallery/` và `training_plots_summary/` vào `artifacts_triet_independent_pipeline.zip` và xuất file niêm phong `SHA256SUMS.txt`.

### 2.2. Cơ chế Ghi Log Kép và Danh Mục File Inventory Độc Lập
- **Tập trung hóa thư mục đầu ra**: Toàn bộ kết quả thực thi được ghi trực tiếp vào `WORKSPACE/runs/detect/` và đồng bộ tạo bản sao phẳng tại `/kaggle/working/` để tiện tải về từ tab Output.
- **Cơ chế Snapshot Diff**: `CellLogger` chụp ảnh danh sách tệp tin trong thư mục output tại thời điểm vào context (`__enter__`) và thời điểm kết thúc context (`__exit__`). Bằng phép trừ tập hợp `after_files - before_files`, bảng File Inventory in ở cuối file log chỉ chứa chính xác các file do Cell đó sinh ra, hoàn toàn loại trừ nguy cơ tích lũy trùng lặp từ các Cell chạy trước.
- **Minh bạch cảnh báo Kaggle Cache**: Cảnh báo `val: WARNING Cache directory ... is not writeable` xuất hiện do dataset trên Kaggle ở chế độ Read-Only; YOLO tự động quét trực tiếp vào bộ nhớ RAM và không ảnh hưởng 0% nào đến độ chính xác của chỉ số.

### 2.3. Cập nhật tài liệu tổng thể: [`reference/CONG_VIEC_TRIET_DETECTION_TRACKING.md`](file:///e:/KLTN-ADAS/reference/CONG_VIEC_TRIET_DETECTION_TRACKING.md)
- Bổ sung callout box dẫn chiếu trực tiếp sang [**`THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md`**](file:///e:/KLTN-ADAS/reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md) tại:
  - BƯỚC 5 (`TR-07: Tích hợp và đánh giá bám vết ByteTrack`).
  - Mục 5 (`Hướng dẫn thực thi Notebook Benchmark độc lập TR-07 & TR-08`).
  - BƯỚC 9 (`TR-11: Tích hợp và đo đạc benchmark trên GPU Local`).

---

## 3. Danh mục sản phẩm bàn giao (Deliverables Checklist)

Sau khi tạo Notebook trên Kaggle và bấm `Save & Run All (Commit)`, tab Output sẽ tự động xuất trọn vẹn:
1. `cell3_tr07_tracking_benchmark.log`, `cell4_tr08_pareto_screening.log`, `cell5_tr09_confirmation.log`, `cell6_tr10_ablation_failure.log`, `cell7_tr11_pipeline_replay.log`, `cell8_tr12_final_packaging.log` (Hệ thống 6 file log chuyên biệt kèm File Inventory List ở cuối).
2. `tracking_summary.json` & `trajectories_yolov10*.jsonl` (Quỹ đạo và chỉ số HOTA, MOTA, IDF1, ID Switches TR-07).
3. `pareto_screening_report.csv` (Bảng so sánh 17 chỉ số TR-08).
4. `pareto_tradeoff.png` (Biểu đồ phân tán Pareto chuẩn bị cho Slide & Báo cáo TR-08).
5. `confirmation_multi_seed_report.csv` (Báo cáo đa seed & compute-limited TR-09).
6. `ablation_study.csv` (Báo cáo bóc tách thành phần confidence thresholds TR-10).
7. `failure_gallery/` (Thư viện các ảnh mẫu phân tích lỗi phát hiện/bám vết TR-10).
8. Bộ 3 tệp hợp đồng bất biến: `pipeline_replay_frames.jsonl`, `pipeline_replay_frames.csv`, `pipeline_replay_summary.json` (Chuẩn FrameRecord v1.0 TR-11).
9. `triet_independent_pipeline_demo.mp4` (Video MP4 demo Full Pipeline Replay TR-11).
10. `run_manifest.json` (Nhật ký môi trường, phần cứng, weights hashes và DoD status TR-12).
11. `artifacts_triet_independent_pipeline.zip` (Gói nén deliverables nghiệm thu tổng thể TR-12).
12. `SHA256SUMS.txt` (Mã băm niêm phong toàn vẹn dữ liệu cho toàn bộ các file đầu ra).
