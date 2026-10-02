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
   - **Cell 1**: Khởi tạo môi trường, cài đặt `lapx cython_bbox ultralytics==8.2.50`, phục dựng mã nguồn, thiết lập biến môi trường `ADAS_DATA_ROOT` & `ADAS_CONFIG_ROOT`, và vá lỗi PyTorch 2.6+ `weights_only=False`.
   - **Cell 2**: Kết nối trực tiếp phẳng tới `/kaggle/input/datasets/sonnyiscoding/kltn-adas-trained-artifacts`, tự động lập `RUN_REGISTRY` liên kết 7 runs (best.pt, args.yaml, results.csv, results.png, confusion_matrix.png), kiểm tra mã băm SHA-256 niêm phong, và tạo symlinks BDD100K Val.
   - **Cell 3 (TR-07)**: Chạy bám vết `UltralyticsByteTrackAdapter` trên chuỗi KITTI Tracking, đo mAP50, mAP50-95, P/R, FPS, p95 latency, peak VRAM và xuất các file quỹ đạo `trajectories_yolov10*.jsonl`.
   - **Cell 4 (TR-08)**: Nạp metadata từ `results.csv` (Best Epoch, Train/Val Loss thực tế lúc train), kết hợp số liệu benchmark TR-07 lập bảng Pareto 17 chỉ số, vẽ biểu đồ phân tán Pareto (mAP@50-95 vs Detector Latency), xuất `pareto_screening_report.csv` và chốt Top-2: `YOLOv10s` (Balanced) và `YOLOv10n` (Fast).
   - **Cell 5 (TR-09)**: Xác thực siêu tham số `seed` từ `args.yaml` và trích xuất số liệu lịch sử từ `results.csv` cho 4 runs đã hoàn tất (Nano: Seed 17, Seed 29; Small: Seed 17, Seed 29), áp dụng điều khoản `compute-limited` minh bạch theo đúng quy chuẩn DoD cho các seeds còn lại (Seed 43), xuất `confirmation_multi_seed_report.csv`.
   - **Cell 6 (TR-10)**: Ablation Study trên `YOLOv10s` với các ngưỡng confidence khác nhau (0.1, 0.25, 0.5), xuất `ablation_study.csv` và thu thập toàn bộ ảnh phân tích lỗi gốc (`val_batch*_pred.jpg`, `confusion_matrix*.png`, curves) cùng các mẫu runtime failure vào thư viện ảnh lỗi `failure_gallery/`.
   - **Cell 7 (TR-11)**: Full Pipeline Replay độc lập tích hợp mô hình của Triết (`YOLOv10s + ByteTrack`) với **Frozen Reference Stack** (`UFLD-R18`, `DAV2 Metric Small`, `robust TTC`) trên 18 sequences của `00_SHARED_INTEGRATION`, xuất bộ 3 file hợp đồng bất biến (`pipeline_replay_frames.jsonl`, `pipeline_replay_frames.csv`, `pipeline_replay_summary.json`) và render **Video demo MP4 hoàn chỉnh**.
   - **Cell 8 (TR-12)**: Tập trung toàn bộ biểu đồ & logs huấn luyện của 6 models vào `training_plots_summary/`, ghi nhận nhật ký tái lập `run_manifest.json`, đóng gói toàn bộ kết quả kèm `failure_gallery/` và `training_plots_summary/` vào `artifacts_triet_independent_pipeline.zip` và xuất file niêm phong `SHA256SUMS.txt`.

### 2.2. Cập nhật tài liệu tổng thể: [`reference/CONG_VIEC_TRIET_DETECTION_TRACKING.md`](file:///e:/KLTN-ADAS/reference/CONG_VIEC_TRIET_DETECTION_TRACKING.md)
- Bổ sung callout box dẫn chiếu trực tiếp sang [**`THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md`**](file:///e:/KLTN-ADAS/reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md) tại:
  - BƯỚC 5 (`TR-07: Tích hợp và đánh giá bám vết ByteTrack`).
  - Mục 5 (`Hướng dẫn thực thi Notebook Benchmark độc lập TR-07 & TR-08`).
  - BƯỚC 9 (`TR-11: Tích hợp và đo đạc benchmark trên GPU Local`).

---

## 3. Danh mục sản phẩm bàn giao (Deliverables Checklist)

Sau khi tạo Notebook trên Kaggle và bấm `Save & Run All (Commit)`, tab Output sẽ tự động xuất trọn vẹn:
1. `tracking_summary.json` & `trajectories_yolov10*.jsonl` (Quỹ đạo và chỉ số HOTA, MOTA, IDF1, ID Switches TR-07).
2. `pareto_screening_report.csv` (Bảng so sánh 17 chỉ số TR-08).
3. `pareto_tradeoff.png` (Biểu đồ phân tán Pareto chuẩn bị cho Slide & Báo cáo TR-08).
4. `confirmation_multi_seed_report.csv` (Báo cáo đa seed & compute-limited TR-09).
5. `ablation_study.csv` (Báo cáo bóc tách thành phần confidence thresholds TR-10).
6. `failure_gallery/` (Thư viện các ảnh mẫu phân tích lỗi phát hiện/bám vết TR-10).
7. Bộ 3 tệp hợp đồng bất biến: `pipeline_replay_frames.jsonl`, `pipeline_replay_frames.csv`, `pipeline_replay_summary.json` (Chuẩn FrameRecord v1.0 TR-11).
8. `triet_independent_pipeline_demo.mp4` (Video MP4 demo Full Pipeline Replay TR-11).
9. `run_manifest.json` (Nhật ký môi trường, phần cứng, weights hashes và DoD status TR-12).
10. `artifacts_triet_independent_pipeline.zip` (Gói nén deliverables nghiệm thu tổng thể TR-12).
11. `SHA256SUMS.txt` (Mã băm niêm phong toàn vẹn dữ liệu cho toàn bộ các file đầu ra).
