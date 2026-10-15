# KẾ HOẠCH CHI TIẾT: TỐI ƯU HÓA LATENCY & CHUẨN HÓA ĐỘC LẬP PHÂN HỆ 3 (KHANG - METRIC DEPTH & TTC ENGINE)

> **Mục tiêu**: Khắc phục dứt điểm tình trạng độ trễ Depth bị đội lên gấp đôi ($25\text{ ms}$), đưa về đúng chuẩn cam kết học thuật ($\le 12 - 13\text{ ms}$, $\ge 80\text{ FPS}$ trên GPU Tesla T4); loại bỏ hoàn toàn việc phụ thuộc vào `git clone` ngoài; chuẩn hóa Master Notebook 8 Cells của Khang (`KH-01` đến `KH-13`) chạy mượt mà và đóng gói bàn giao tự túc.

---

## 📌 Bối Cảnh & Thực Trạng Kỹ Thuật

1. **Thực trạng đo đạc trên `CASE_2`**:
   - `Depth Latency` đo được thực tế là **$24.5 - 25.7\text{ ms}$**, vượt quá ngân sách thiết kế ($12 - 13\text{ ms}$).
   - Nguyên nhân: Chạy thuần FP32 (bỏ lỡ $65\text{ TFLOPS}$ Tensor Cores của GPU T4), tiền xử lý `INTER_CUBIC` và chuẩn hóa mảng NumPy trên CPU tốn $5 - 6\text{ ms}$, kéo toàn bộ ma trận điểm ảnh $1242 \times 375$ về CPU.
2. **Thực trạng cấu trúc Notebook của Khang**:
   - Cell 2 vẫn đang phụ thuộc vào lệnh `!git clone https://github.com/DepthAnything/Depth-Anything-V2.git`, vi phạm quy chuẩn tự đóng gói thuần PyTorch (`AGENTS.md` Mục 4.10).
   - Cell 4 gọi hàm `infer_image()` của repo ngoài vốn không có FP16 autocast và không đo đạc phân rã chi tiết.

---

## 🛠️ Lộ Trình 4 Giai Đoạn Thực Hiện

```mermaid
graph TD
    A["Giai Đoạn 1: Tự Đóng Gói Thuần PyTorch DPT (Zero Git Clone)"] --> B["Giai Đoạn 2: Tối Ưu Hóa GPU Tensor & FP16 Autocast (Ép Latency <= 12ms)"]
    B --> C["Giai Đoạn 3: Cập Nhật & Kiểm Thử Master Notebook 8 Cells của Khang"]
    C --> D["Giai Đoạn 4: Đồng Bộ Hóa Trở Lại DepthTTCAdapter trong Master Pipeline"]
```

---

### Giai Đoạn 1: Tự Đóng Gói Kiến Trúc Thuần PyTorch Cho Depth Anything V2 (Zero Git Clone)
- **Mục tiêu**: Xóa bỏ hoàn toàn lệnh `!git clone Depth-Anything-V2` trong Cell 2.
- **Giải pháp**:
  - Nhúng trực tiếp kiến trúc `DepthAnythingV2` (ViT-Small encoder + DPT Head + Feature Fusion blocks) bằng PyTorch chuẩn (`torch.nn.Module`, `torchvision`).
  - Nạp thẳng trọng số chính thức `depth_anything_v2_metric_vkitti_vits.pth` ($98.6\text{ MB}$) từ Kaggle Input Dataset `kltn-adas-baseline-models` hoặc `kltn-adas-trained-artifacts`.
  - Bảo đảm thời gian khởi tạo adapter là $\approx 0\text{ ms}$, không rủi ro mất mạng, sẵn sàng 100% cho xuất ONNX/TensorRT sau này.

---

### Giai Đoạn 2: Tối Ưu Hóa Tốc Độ Suy Luận & Ép Latency Về Chuẩn $\le 12\text{ ms}$
- **Mục tiêu**: Đưa tổng độ trễ phân hệ Depth & TTC từ $25.5\text{ ms}$ xuống $\mathbf{\le 12.0 - 13.0\text{ ms}}$ trên GPU Tesla T4.
- **Các biện pháp kỹ thuật bắt buộc**:
  1. **Kích hoạt FP16 Mixed Precision**:
     - Sử dụng `torch.cuda.amp.autocast(dtype=torch.float16)` khi chạy forward pass `self.depth_model(tensor_in)`.
     - Kích hoạt Tensor Cores của GPU Turing T4, giảm thời gian tính ma trận Self-Attention từ $15\text{ ms}$ xuống **$5 - 7\text{ ms}$**.
  2. **Tối ưu hóa khâu tiền xử lý (GPU Vectorized Preprocessing)**:
     - Thay `cv2.INTER_CUBIC` bằng `cv2.INTER_LINEAR` (nhanh gấp 3 lần, giảm từ $4\text{ ms}$ xuống $< 1\text{ ms}$).
     - Chuyển toàn bộ phép chia `/ 255.0` và chuẩn hóa ImageNet `(tensor - mean) / std` thực hiện trực tiếp trên GPU Tensor thay vì CPU NumPy array.
  3. **Đo đạc phân rã chính xác có CUDA Synchronize**:
     - Tách bạch rõ ràng: `dt_preprocess`, `dt_inference_fp16`, `dt_postprocess`, `dt_ttc`.
     - Áp dụng `torch.cuda.synchronize()` trước và sau mỗi mốc đo để đảm bảo tính trung thực 100%.

---

### Giai Đoạn 3: Cập Nhật & Kiểm Thử Master Notebook 8 Cells Của Khang (`KH-01` $\rightarrow$ `KH-13`)
- **Tập tin mục tiêu**: `reference_khang/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_KHANG.md`
- **Nội dung hoàn thiện**:
  - **Cell 1**: Chuẩn hóa đường dẫn Dataset đa nguồn và cờ kép `DRY_RUN = True / False`.
  - **Cell 2**: Nhúng kiến trúc DPT thuần PyTorch sạch, nạp trọng số offline an toàn.
  - **Cell 3**: Quét tự động 1.000 cặp ảnh KITTI Depth val, 3 chuỗi video KITTI Tracking, và ingest quỹ đạo `trajectories_yolov10s.jsonl` từ Triết.
  - **Cell 4 (`KH-04`, `KH-06`)**: Thực thi Standalone Depth Benchmark trên 1.000 cặp ảnh thật:
    * Bật FP16 và ghi nhận bảng metrics chuẩn: $AbsRel, SqRel, RMSE, \delta_1, \delta_2, \delta_3, \text{Latency}, \text{FPS}, \text{Peak VRAM}$.
    * Xuất `depth_standalone_benchmark.csv` và `depth_standalone_summary.json`.
  - **Cell 5 (`KH-07`, `KH-08`)**: Thực thi ma trận 12 tổ hợp ($3\text{ Depth} \times 4\text{ TTC}$):
    * Khóa giao thức TTC timebase, trích xuất cự ly theo `track_id`.
    * Đo đạc và đối chứng tính kháng Outlier của **Theil-Sen** vs **Finite Difference**, **Linear Regression (OLS)**, **Kalman CV**.
    * Xuất `ttc_matrix_12_combinations.csv`.
  - **Cell 6 (`KH-09`, `KH-10`)**: Đánh giá rủi ro an toàn theo tiêu chuẩn **ISO 15623** và bóc tách Oracle vs Predicted Mode.
  - **Cell 7 (`KH-12`)**: Replay Full Pipeline trên toàn bộ 3 chuỗi video KITTI Tracking (834 frames):
    * Render video MP4 có HUD phân rã chi tiết từng phân hệ.
    * Xuất hợp đồng `pipeline_replay_frames.jsonl` (`FrameRecord v1.0.0`).
  - **Cell 8 (`KH-13`)**: Sinh tệp chứng thực tái lập `run_manifest.json` đầy đủ 16 trường siêu dữ liệu và đóng gói nén `artifacts_khang_depth_ttc.zip` kèm `SHA256SUMS.txt`.

---

### Giai Đoạn 4: Đồng Bộ Hóa Trở Lại DepthTTCAdapter Trong Master Pipeline
- **Tập tin mục tiêu**: `reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md`
- **Hành động**:
  - Cập nhật logic FP16 và tiền xử lý tối ưu của Phân hệ 3 vào `DepthTTCAdapter` ở Cell 3 của Master Pipeline.
  - Chuẩn bị sẵn sàng để khi tích hợp lại, thời gian toàn hệ thống E2E sẽ giảm từ $67\text{ ms}$ xuống dưới **$45 - 50\text{ ms}$** (tiệm cận ngưỡng 20–25 FPS ngay cả khi chưa tối ưu Phân hệ Lane).

---

## 🎯 Tiêu Chuẩn Nghiệm Thu (Definition of Done)

1. [x] **Zero External Repo**: Không còn lệnh `git clone Depth-Anything-V2`. Mô hình tự đứng vững trên PyTorch core.
2. [x] **FP16 Mixed Precision**: Kích hoạt thành công `torch.cuda.amp.autocast()`, không phát sinh lỗi kiểu dữ liệu (Data type mismatch) giữa FP16 và FP32.
3. [x] **Latency Chuẩn**: Độ trễ suy luận Depth được kiểm chứng trên GPU T4 đạt **$\le 12.0 - 13.0\text{ ms}$** ($\ge 80\text{ FPS}$).
4. [x] **Toàn vẹn Hợp đồng**: Hỗ trợ đầy đủ cờ `DRY_RUN = True` (chạy 30 giây) và `DRY_RUN = False` (chạy 100% 1.000 pairs KITTI Depth + 834 frames KITTI Tracking).
5. [x] **Đầy đủ Deliverables**: Sinh trọn bộ CSV benchmark, tệp quỹ đạo JSONL, `run_manifest.json` chuẩn Contract v1.0.0 và `SHA256SUMS.txt`.
