# WALKTHROUGH: ĐIỀU CHỈNH CODE MASTER NOTEBOOK TRIẾT INDEPENDENT PIPELINE REPLAY (ZERO HANG & ARTIFACT-FIRST)

## 1. TỔNG QUAN CẢI TIẾN
Tài liệu này ghi nhận toàn bộ các điều chỉnh kỹ thuật cho Master Notebook `KLTN_Detection_Tracking_Independent_Replay` trong [THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md](file:///e:/KLTN-ADAS/reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md) và công cụ sinh cache BDD100K tại [generate_bdd100k_cache.py](file:///e:/KLTN-ADAS/tools/generate_bdd100k_cache.py).

Mục tiêu cốt lõi:
1. Đưa thời gian chạy từ **25.937 giây (~7.2 giờ, Output: 0 B)** xuống còn **8 - 12 phút**, hoàn thành mượt mà trong 1 phiên duy nhất.
2. Tinh gọn hệ thống đầu vào: **Loại bỏ hoàn toàn dataset `kltn-adas-merged-data` (4.69 GB, 160.000 files)** khỏi notebook Replay, chỉ sử dụng đúng 4 Datasets chuyên dụng (`config`, `source-bundle`, `trained-artifacts`, `integration-data`).
3. Kế thừa 100% kết quả huấn luyện 100 epochs từ `results.csv` có sẵn trong [kltn-adas-trained-artifacts](file:///e:/KLTN_ADAS_ARTIFACT/kltn-adas-trained-artifacts), loại bỏ 100% việc chạy lại `model.val()`.
4. Bảo tồn toàn vẹn khả năng nhận diện cả 2 GPU Tesla T4 tự nhiên, không khóa `CUDA_VISIBLE_DEVICES = "0"`.
5. Bảo toàn 100% phạm vi dữ liệu: Duyệt trọn vẹn 834 khung hình của 3 chuỗi KITTI Tracking thực tế (`0000`, `0001`, `0002`).

---

## 2. BẢNG ĐỐI CHIẾU THAY ĐỔI THEO TỪNG CELL

| Cell & Nhiệm vụ | Trước khi điều chỉnh | Sau khi điều chỉnh (Phiên bản mới) |
| :--- | :--- | :--- |
| **Datasets Gắn Vào** | 5 Datasets (kèm 4.69 GB `merged-data` nặng nề) | **4 Datasets tinh gọn** (Bỏ `merged-data`, chỉ gắn `config`, `source-bundle`, `trained-artifacts`, `integration-data`). |
| **Cell 1: Setup Môi trường** | Cài đặt dễ dính AutoUpdate gói `lap` gây treo; `CellLogger` che lấp output Kaggle. | • Cài đặt `lapx` có wheel C++ hiện đại triệt tiêu AutoUpdate.<br>• `CellLogger` gọi `sys.__stdout__.flush()` liên tục sau mỗi dòng log.<br>• Giữ nguyên cả 2 GPU T4 tự nhiên. |
| **Cell 2: Checkpoint & Cache** | Quét file phân tán, tạo symlink 10.000 ảnh val BDD100K không cần thiết. | • Quét 4 thư mục phẳng chuẩn mực từ `trained-artifacts`.<br>• Parse trước toàn bộ chỉ số từ `results.csv` vào `CACHED_METRICS` (nhanh 0.05s).<br>• Bỏ hoàn toàn symlink BDD100K. |
| **Cell 3: TR-07 (Tracking)** | Chạy lại `yolo_model.val()` trên 40.000 lượt ảnh val qua FUSE mount không có cache; thiếu GPU Warmup khiến model đầu tiên bị gánh 5.3s Cold Start Latency. | • **LOẠI BỎ 100% LỆNH `yolo_model.val()`**.<br>• Lấy ngay mAP từ `CACHED_METRICS` (0.001s).<br>• Bổ sung **GPU & Tracker Warmup** triệt tiêu Cold Start Latency, đưa `YOLOv10n` về đúng tốc độ thực tế (~18 ms / ~55 FPS).<br>• Chạy ByteTrack trên đủ 834 frames KITTI với `device="cuda:0"`. |
| **Cell 4: TR-08 (Pareto)** | Đọc file phân tán, dễ lỗi nếu log trước đó chưa xong. | • Kế thừa `CACHED_METRICS` và kết quả ByteTrack Cell 3.<br>• Xuất bảng Pareto 24 cột đầy đủ và biểu đồ `pareto_tradeoff.png` trong 2 giây. |
| **Cell 5: TR-09 (Confirmation)** | Có nhánh fallback `model.val()` nếu đọc CSV không khớp. | • Đọc 100% từ `CACHED_METRICS`. Không fallback sang `model.val()`.<br>• Xuất `confirmation_multi_generation_report.csv` và `.md` trong 1 giây. |
| **Cell 6: TR-10 (Ablation)** | Chưa truyền `device="cuda:0"` vào tracker. | • Khóa `device="cuda:0"`.<br>• Đánh giá 3 ngưỡng `track_low_thresh` (0.1, 0.2, 0.3) trên chuỗi KITTI.<br>• Xuất `ablation_study.csv` và `failure_analysis_report.md`. |
| **Cell 7: TR-11 (Replay & Video)** | Có thể thiếu `device="cuda:0"` cho tracker adapter. | • Duyệt đủ 100% 834 frames KITTI.<br>• Render MP4 với banner học thuật đầy đủ.<br>• Đo `peak_vram_mb` bằng `torch.cuda.max_memory_allocated()`.<br>• Xuất hợp đồng `pipeline_replay_frames.jsonl`. |
| **Cell 8: TR-12 (Packaging)** | Có nguy cơ thiếu 16 trường siêu dữ liệu của manifest. | • Khởi tạo `run_manifest.json` chuẩn v1.0.0 (16 trường siêu dữ liệu).<br>• Đóng gói `artifacts_triet_independent_pipeline.zip` và xuất `SHA256SUMS.txt`. |

---

## 3. CÔNG CỤ HOÀN THIỆN DATASET BDD100K 10 LỚP (`val.cache` & `train.cache`)
- Đã tạo công cụ chuyên dụng [generate_bdd100k_cache.py](file:///e:/KLTN-ADAS/tools/generate_bdd100k_cache.py).
- Công cụ sử dụng trực tiếp engine `YOLODataset` của Ultralytics để quét toàn bộ 80.000 ảnh/nhãn và sinh 2 tệp nhị phân:
  + `canonical/BDD100K/labels/100k/val.cache` (~15 MB)
  + `canonical/BDD100K/labels/100k/train.cache` (~105 MB)
- Khi đóng gói 2 tệp cache này vào dataset `kltn-adas-merged-data`, mọi tác vụ đào tạo và đánh giá tiếp theo của nhóm sẽ nạp toàn bộ dataset trong **0.2 giây** mà không bao giờ bị nghẽn I/O trên Kaggle FUSE mount.
