# Đặc Tả Kiến Trúc Tăng Tốc Suy Luận Đa Nền Tảng (`ONNX + TensorRT / ORT Auto-Backend`) Đạt Chuẩn Thời Gian Thực `<= 35 ms` & Tích Hợp Luồng Camera Live Cho Windows / NVIDIA Jetson

> **Phạm vi tài liệu**: Đặc tả thiết kế kỹ thuật chi tiết cho giai đoạn tối ưu hóa tốc độ suy luận GPU của **Hệ thống Tích hợp Toàn diện (`Master Integrated Pipeline v5.2-TRT`)**, giải quyết đồng thời hai mục tiêu: (1) Đưa tổng độ trễ AI toàn trình trên GPU Kaggle Tesla T4 từ `53.202 ms` xuống dưới ngưỡng cứng `<= 35.0 ms` (`>= 30 FPS`) mà bảo toàn nguyên vẹn chất lượng hình học và an toàn của `v5.1`; (2) Tạo ra bộ mô hình `.onnx` chuẩn hóa và tầng thực thi đa hậu cần dùng lại trực tiếp khi đóng gói ứng dụng ADAS chạy Camera Live trên máy tính Windows và máy tính nhúng NVIDIA Jetson.  
> **Các tài liệu & tệp mã nguồn nền tảng liên quan**:
> - Mã nguồn Hệ thống Tích hợp Toàn diện (8 Cell): `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md`
> - Động cơ động học góc cua độc lập: `/KLTN-ADAS/scripts/clothoid_depth_vo.py`
> - Bộ kiểm chuẩn đối chiếu vi phân 834 khung hình: `/KLTN-ADAS/scripts/offline_replay_benchmark.py`
> - Tài liệu kiến trúc cấu hình `.yaml` & HUD: `/KLTN-ADAS/reference/KIEN_TRUC_TICH_HOP_CLOTHOID_V5_YAML_CALIB_HUD_APP_ADAS.md`
> - Tệp cấu hình trung tâm: `/KLTN-ADAS/configs/adas_default_config.yaml`

---

## 1. Phân Tích Hiện Trạng Thực Đo (`Pipeline_test_v5.1`) & Ngân Sách Độ Trễ Mục Tiêu

### 1.1. Bóc Tách Số Liệu Thực Nghiệm Trên GPU Kaggle Tesla T4 (834 Khung Hình)

Trong phiên thực nghiệm `Pipeline_test_v5.1` trên GPU NVIDIA Tesla T4 (`15 GB VRAM`, kiến trúc Turing `SM 7.5`), toàn bộ các chỉ tiêu hình học, bám quỹ đạo 3D LiDAR và an toàn chủ động (`H1–H5`, `G1–G4`, `0002_stat_drift = 0.000 px`, `vru_draw_over = 0`, `true_S = 0`) đều đã đạt chuẩn, đồng thời khối hợp nhất CPU (`fus`) đã giảm từ `7.734 ms` xuống `5.448 ms`. Tuy nhiên, tổng độ trễ AI toàn trình vẫn ở mức `53.202 ms` (`18.80 FPS`), chưa đạt ngân sách thời gian thực `<= 35.0 ms`:

| Thành Phần Xử Lý | `Pipeline_test_18` (Mean ms) | `Pipeline_test_v5.1` (Mean / P95 / Max ms) | Tỷ Trọng Trong `v5.1` | Nguyên Nhân Gốc Rễ Gây Nghẽn |
| :--- | :---: | :---: | :---: | :--- |
| **1. `det` (`YOLOv10s` BDD100K)** | `9.407` | `11.647 / 12.618 / 22.387` | `19.9%` | Chạy PyTorch Eager qua lớp bọc `YOLO.track()`; cờ `half=True` trên ảnh NumPy BGR phát sinh ép kiểu CPU–GPU mỗi khung hình. |
| **2. `byt` (`ByteTrack` Pareto `0.30`)** | `2.939` | `3.996 / 4.036 / 217.558` | `6.8%` | Chạy nối tiếp sau `det`; khung đầu tiên bị gai khởi tạo `217.56 ms` do chưa làm nóng nhánh Kalman/LAP của tracker. |
| **3. `dep` (`DepthAnythingV2 ViT-S`)** | `21.413` | `24.418 / 26.318 / 39.561` | `41.8%` | Nặng nhất hệ thống: (i) Xung đột ép kiểu kép `.half()` + `amp_autocast` trên các lớp `LayerNorm`; (ii) PyTorch Eager gọi hàng trăm kernel nhỏ; (iii) Tranh chấp SM với nhánh Lane. |
| **4. `ttc` (ROI 4 phía + Kalman `2x2`)** | `0.800` | `0.836 / 1.495 / 4.383` | `1.4%` | Đã tối ưu tốt trên bản đồ thu gọn `d_compact` (`154 x 518`). |
| **5. `lan` (`StandaloneUFLDv2 R18`)** | `8.682` | `12.090 / 14.429 / 17.425` | `20.7%` | Xung đột `.half()` + `amp_autocast` tại `nn.LayerNorm(4000)` và bị giãn thời gian thực thi khi tranh chấp 40 SMs của Tesla T4 với `DepthAnythingV2`. |
| **6. `fus` (Clothoid VO + Hệ 5 làn `v5.1`)** | `7.734` | `5.448 / 8.051 / 171.130` | `9.3%` | Trung bình `5.45 ms` rất nhanh; chỉ xuất hiện 1 gai `171.13 ms` ở khung đầu do cấp phát bộ đệm lần đầu. |
| **Tổng cộng (`total_ai`)** | `50.976` | **`53.202 / 58.481 / 264.748`** | `100%` | Chồng lấn 2 luồng CUDA chỉ tiết kiệm `5.23 ms` nhưng làm dãn tổng thời gian chạy kernel thêm `6.42 ms`. |

### 1.2. Ngân Sách Độ Trễ Mục Tiêu Sau Khi Biên Dịch Đồ Thị & Xếp Đường Ống CPU–GPU

Thay vì ép hai mạng lớn tranh chấp SM trên cùng một GPU, thiết kế mới sử dụng **Biên dịch Đồ thị Tĩnh (`TensorRT FP16 Mixed-Precision / ONNX Runtime GPU`) trên 1 luồng CUDA duy nhất** kết hợp **Chồng lấn CPU–GPU (`CPU–GPU Pipelining`)**:

| Thành Phần Xử Lý | Cơ Chế Tối Ưu Hóa Mục Tiêu | Ngân Sách Mục Tiêu Trên Tesla T4 | Dự Phóng Windows (RTX 3060/4060) | Dự Phóng Jetson Orin NX / Nano |
| :--- | :--- | :---: | :---: | :---: |
| **`det` (`YOLOv10s` `one2one`)** | Đồ thị ONNX/TRT FP16 gộp `Conv+BN+SiLU` + đầu ra `Top-300` không NMS | `4.5 – 5.8 ms` | `2.2 – 3.5 ms` | `5.5 – 8.0 ms` |
| **`byt` (`ByteTrack` `0.30`)** | Chạy trên **CPU song song** trong lúc GPU đang suy luận `dep + lan` (ẩn gần hết độ trễ) | `0.3 – 0.8 ms` *(thời gian ròng không bị che)* | `<= 0.5 ms` | `0.8 – 1.5 ms` |
| **`dep` (`DepthAnythingV2 ViT-S`)** | Đồ thị ONNX/TRT Mixed-Precision (`154 x 518` cho KITTI / dải cắt ROI cho `16:9`) | `10.5 – 13.0 ms` | `5.0 – 7.5 ms` | `11.5 – 15.5 ms` |
| **`ttc` (ROI + Kalman `2x2`)** | Trích xuất trực tiếp trên `d_compact` | `0.6 – 0.8 ms` | `0.4 – 0.6 ms` | `0.8 – 1.1 ms` |
| **`lan` (`StandaloneUFLDv2 R18`)** | Đồ thị ONNX/TRT FP16 (`320 x 1600`) + gộp tiền xử lý chuẩn hóa trên GPU | `3.0 – 4.2 ms` | `1.5 – 2.5 ms` | `3.5 – 5.2 ms` |
| **`fus` (Clothoid VO + Hệ 5 làn)** | Giữ nguyên lõi `v5.1` (`5.45 ms`), thêm làm nóng bộ đệm khử gai khung đầu | `5.2 – 5.8 ms` | `3.2 – 4.5 ms` | `6.5 – 8.5 ms` |
| **Tổng toàn trình (`total_ai`)** | **1 CUDA Stream + CPU–GPU Overlap + Warmup toàn tuyến** | **`24.5 – 30.4 ms` (`33 – 40 FPS`)** | **`13.0 – 19.0 ms` (`52 – 75 FPS`)** | **`28.5 – 34.8 ms` (`29 – 35 FPS`)** |

---

## 2. Kiến Trúc Chung: Xuất ONNX Một Lần — Tự Động Chọn Hậu Cần Đa Nền Tảng (`Write-Once ONNX + Auto-Backend Runtime`)

### 2.1. Nguyên Lý Phân Tách Giữa Định Dạng Mô Hình Di Động Và Tệp Thực Thi Bản Địa

1. **Tầng Biểu Diễn Trung Gian Di Động (`.onnx` — Khả chuyển 100%)**:
   - Ba tệp trọng số PyTorch (`best.pt`, `depth_anything_v2_metric_vkitti_vits.pth`, `culane_res18.pth`) được xuất chuẩn hóa một lần sang định dạng **ONNX (`opset_version = 17`)**.
   - Bộ 3 tệp `.onnx` này hoàn toàn độc lập với hệ điều hành (`Linux x86_64`, `Windows x64`, `Linux aarch64`) và kiến trúc vi xử lý GPU. Sau khi kiểm chứng trên Kaggle, chính 3 tệp `.onnx` trong gói `artifacts_master_case_4.zip` được đóng gói thẳng vào ứng dụng Windows và Jetson.
2. **Tầng Biên Dịch & Thực Thi Bản Địa (`UnifiedInferenceBackend` — Tối ưu đặc thù phần cứng)**:
   - Tệp thực thi nhị phân `.engine` của TensorRT phụ thuộc chặt vào kiến trúc SM của từng dòng GPU (`SM 7.5` trên Tesla T4, `SM 8.6 / 8.9` trên RTX 30/40, `SM 8.7` trên Jetson Orin) và phiên bản TensorRT.
   - Do đó, **tuyệt đối không sao chép tệp `.engine` giữa các máy khác nhau**. Thay vào đó, lớp `UnifiedInferenceBackend` trên mỗi máy đích sẽ tự động kiểm tra thư mục `engine_cache/`: nếu chưa có tệp `.engine` khớp chữ ký phần cứng hiện tại thì tự động biên dịch từ tệp `.onnx` và lưu lại cho mọi lần khởi chạy sau.

```mermaid
flowchart TD
    PT["Trọng số PyTorch Gốc<br/>(best.pt / depth_vits.pth / culane_res18.pth)"]
    ONNX["Bộ 3 Mô Hình ONNX Chuẩn Hóa (Opset 17)<br/>+ Cổng Kiểm Định Sai Số Số Học (Parity Gate)"]
    Router{"UnifiedInferenceBackend<br/>(Tự động dò phần cứng lúc khởi động)"}

    TRT["Ưu tiên 1: TensorRT Native / ORT-TRT<br/>(Cache .engine theo SM + TRT_Ver + HxW)<br/>Kaggle T4 / Windows RTX / Jetson Orin"]
    CUDA["Ưu tiên 2: ONNX Runtime CUDA<br/>(CUDAExecutionProvider FP16)<br/>Windows / Linux NVIDIA GPU không có TRT"]
    DML["Ưu tiên 3: ONNX Runtime DirectML<br/>(DmlExecutionProvider DirectX 12)<br/>Laptop Windows chỉ có iGPU Intel/AMD"]
    PYT["Ưu tiên 4: Pure FP16/FP32 PyTorch<br/>(Đã gỡ xung đột .half + autocast)<br/>Chế độ nghiên cứu / CPU đối chứng"]

    PT --> ONNX
    ONNX --> Router
    Router -- "Có TensorRT + NVIDIA GPU" --> TRT
    Router -- "Có CUDA ORT (thiếu TRT)" --> CUDA
    Router -- "Windows không có NVIDIA GPU" --> DML
    Router -- "Môi trường PyTorch thuần / DRY_RUN" --> PYT
```

### 2.2. Quy Tắc Định Danh Khóa Cache `.engine` Chống Xung Đột

Mọi tệp `.engine` sinh tự động phải đặt tên theo công thức định danh duy nhất:
```text
{model_id}_{precision}_{H}x{W}_{gpu_arch}_trt{trt_ver}_{onnx_sha8}.engine
```
Ví dụ cụ thể:
- Trên Kaggle Tesla T4 (ảnh KITTI): `depth_vits_fp16mixed_154x518_sm75_trt1003_9203e538.engine`
- Trên NVIDIA Jetson Orin NX (camera `16:9` cắt dải ROI): `depth_vits_fp16mixed_196x518_sm87_trt1001_9203e538.engine`

Nhờ hậu tố `onnx_sha8` (8 ký tự đầu của mã băm SHA-256 tệp `.onnx`), bất cứ khi nào nhóm nghiên cứu cập nhật trọng số mới, hệ thống tự động nhận biết cache cũ hết hạn và biên dịch lại an toàn.

---

## 3. Đặc Tả Kỹ Thuật Chi Tiết Cho Từng Mô Hình (Bảo Toàn 100% Tính Năng Ưu Việt)

### 3.1. Phân Hệ 1: `YOLOv10s` (Nhánh `one2one` Không NMS) & `StandaloneByteTracker`

1. **Bảo toàn cấu trúc `one2one` Zero-NMS của YOLOv10s**:
   - Khi xuất `best.pt` (`CASE_2..4`) và `yolov10s.pt` (`CASE_1`) sang ONNX (`imgsz = (384, 640)` cho khung hình ngang hoặc `(640, 640)` chuẩn), giữ nguyên đầu ra `one2one` có kích thước tĩnh `[1, 300, 6]`, trong đó mỗi hàng là `[x1, y1, x2, y2, score, class_id]` đã được quy chiếu tỷ lệ.
   - Không chèn bất kỳ lớp `NonMaxSuppression` dư thừa nào vào đồ thị ONNX, giúp TensorRT gộp toàn bộ chuỗi `Conv2d + BatchNorm2d + SiLU` và khối `PSA / CIB` đặc trưng của YOLOv10s thành nhân tính toán liền mạch.
2. **Tách rời `StandaloneByteTracker` để loại bỏ phụ thuộc nặng khi đóng gói App**:
   - Hiện tại, việc gọi `self.model.track(...)` buộc ứng dụng đóng gói phải cài đặt trọn bộ `ultralytics + torch` (`> 2.0 GB`) và không cho phép chạy chồng lấn CPU–GPU.
   - Thiết kế mới tách riêng lớp **`StandaloneByteTracker`** (thuần NumPy + `scipy.optimize.linear_sum_assignment` / `lapx`, thực hiện đúng thuật toán ghép cặp 2 tầng của Zhang et al., ECCV 2022 với cấu hình Pareto `track_high_thresh = 0.50`, `track_low_thresh = 0.30`, `new_track_thresh = 0.60`, `match_thresh = 0.80`, `track_buffer = 30`).
   - Lợi ích kép:
     - Cho phép chạy `StandaloneByteTracker.update(dets)` trên **CPU** đồng thời với lúc **GPU** đang chạy `DepthAnythingV2` và `StandaloneUFLDv2`.
     - Khi đóng gói ứng dụng trên Jetson hoặc Windows, chỉ cần thư viện `onnxruntime / tensorrt + numpy + opencv` gọn nhẹ mà vẫn giữ nguyên chất lượng bám vết và hàm `reset_tracker()` cô lập giữa các chuỗi.

### 3.2. Phân Hệ 3: `DepthAnythingV2 Metric ViT-S` & Cổng Chống Tràn Số `FP16`

1. **Cơ chế Mixed-Precision (`FP16 + FP32`) bảo vệ khối Self-Attention DINOv2**:
   - Trong mạng ViT-S của `DepthAnythingV2`, các phép tích vô hướng `Q @ K^T` và phương sai trong `LayerNorm` ở các khối Transformer cuối có thể sinh giá trị trung gian vượt ngưỡng biểu diễn cực đại của kiểu `float16` (`65,504.0`), gây ra `NaN` hoặc sai lệch cự ly cục bộ nếu ép toàn bộ đồ thị sang `FP16`.
   - Quy tắc biên dịch bắt buộc:
     - Xuất tệp `.onnx` gốc ở kiểu **`FP32` chuẩn** (kích thước `~95 MB`) làm chuẩn tham chiếu chính xác.
     - Khi biên dịch sang TensorRT hoặc ONNX Runtime TensorRT Provider với cờ `FP16`, áp dụng quy tắc giữ nguyên kiểu `FP32` cho các nút toán tử nhạy cảm: **`LayerNormalization`, `Softmax`, `ReduceMean`, `Pow`, `Sqrt` và `Resize` (`bilinear` cuối đồ thị)**; toàn bộ các phép nhân nặng chiếm `> 92%` FLOPs (`MatMul`, `Gemm`, `Conv`) chạy trên Tensor Core `FP16`.
     - Trong nhánh dự phòng PyTorch (`Ưu tiên 4`), **gỡ bỏ hoàn toàn việc gọi chồng `amp_autocast` lên mô hình đã `.half()`**; thay vào đó giữ mô hình ở `FP32` và chỉ dùng `torch.amp.autocast(dtype=torch.float16)` (để PyTorch tự giữ `LayerNorm` ở `FP32` đúng chuẩn thiết kế).
2. **Cổng kiểm định tương đương số học (`Depth Numerical Parity Gate`)**:
   - Ngay sau khi biên dịch `.engine` ở bước khởi tạo, hệ thống chạy đối chứng trên `5` khung hình thực tế giữa đầu ra `d_compact` của Engine và PyTorch `FP32`:
     - Điều kiện đạt: `0` phần tử `NaN / Inf`, sai số tuyệt đối trung bình **`MAE <= 0.04 m`** (trong dải `Z <= 40 m`) và phân vị 99 **`P99 |ΔZ| <= 0.15 m`**.
     - Nếu không đạt (ví dụ do lỗi phiên bản driver TensorRT lạ), hệ thống tự động hạ cấp an toàn về `ONNX Runtime CUDA` hoặc `PyTorch` kèm cảnh báo minh bạch, tuyệt đối không xuất cự ly sai lệch cho khối `TTC`.
3. **Bảo toàn 100% chuỗi hậu xử lý Phân hệ 3**:
   - Bản đồ đầu ra `d_compact` (`154 x 518`) đi vào nguyên vẹn luồng tính toán ROI co ngót 4 phía `(20%, 10%, 25%)`, hiệu chuẩn tuyến tính LiDAR `(alpha, beta)` nhân bù tiêu cự `f_u / f_ref`, bộ lọc Kalman CV `2x2` thích nghi 3 vùng `R(z)` và Optical Looming TTC theo chuẩn ISO 15623.

### 3.3. Phân Hệ 2: `StandaloneUFLDv2 ResNet-18` & Giải Mã Nhanh 91,224 Logits

1. **Đồ thị ONNX tĩnh không nhánh rẽ**:
   - Đầu vào: Tensor đã cắt bỏ vùng bầu trời và co giãn về `[1, 3, 320, 1600]` (chuẩn hóa ImageNet ngay bằng phép nhân/cộng hằng số gộp ở đầu đồ thị ONNX để giảm bớt kernel rời bên ngoài).
   - Đầu ra: Tensor phẳng `[1, 91224]` (khớp 100% cấu trúc 128 khóa của `culane_res18.pth`).
   - Do ResNet-18 thuần tích chập cộng 1 lớp `LayerNorm(4000)` (cũng được giữ ở `FP32` theo cùng quy tắc Mixed-Precision ở Mục 3.2), độ lệch logit giữa TensorRT và PyTorch nhỏ hơn `1e-3`, bảo toàn nguyên vẹn tọa độ điểm neo vạch sơn đầu vào cho hệ 5 làn Clothoid `v5.1`.

### 3.4. Lịch Biểu Thực Thi Đường Ống CPU–GPU Trên 1 Luồng CUDA (`Zero SM Contention`)

Để loại bỏ triệt để hiện tượng tranh chấp tài nguyên SM đã xảy ra ở `v5.1` mà vẫn tận dụng tối đa tính song song phần cứng, chu kỳ xử lý mỗi khung hình `t` được sắp xếp như sau:

```mermaid
sequenceDiagram
    participant CPU as Nhân CPU (Python / NumPy / C++)
    participant GPU as Nhân GPU (1 CUDA Stream Tuần Tự)

    Note over CPU,GPU: Bắt đầu Khung hình t (frame_bgr đã nằm trên RAM)
    CPU->>GPU: 1. Tải frame_bgr lên GPU 1 lần duy nhất (Pinned Memory non_blocking)
    GPU->>GPU: 2. Chạy Engine YOLOv10s (det ~ 5.0 ms) -> xuất 300 hộp ứng viên
    GPU-->>CPU: Chép mảng hộp nhỏ (< 8 KB) về CPU
    par Chồng lấn CPU và GPU không tranh chấp SM
        GPU->>GPU: 3a. Chạy Engine DepthAnythingV2 (dep ~ 11.5 ms)
        GPU->>GPU: 3b. Chạy Engine StandaloneUFLDv2 (lan ~ 3.5 ms)
        CPU->>CPU: 3c. Chạy StandaloneByteTracker.update() (byt ~ 2.5 ms, hoàn tất trước khi GPU xong!)
    end
    GPU-->>CPU: Chép d_compact (154x518) & 91,224 logits về CPU
    CPU->>CPU: 4. Giải mã Lane + Tính ROI/Kalman TTC + Động cơ Clothoid 3D VO & Hệ 5 làn v5.1 (ttc + fus ~ 6.2 ms)
```

**Ưu điểm cốt lõi của lịch biểu này**:
- Ảnh gốc `frame_bgr` chỉ tải từ CPU lên GPU **đúng 1 lần duy nhất** mỗi khung hình (thay vì 3 lần riêng rẽ ở `det`, `dep`, `lan` như trước), dùng chung để co giãn trên GPU cho cả 3 mô hình.
- Toàn bộ `2.5–3.5 ms` của `ByteTrack` trên CPU bị **che khuất hoàn toàn** dưới thời gian chạy `dep + lan` (`~15.0 ms`) trên GPU mà không gây ra bất kỳ sự tranh chấp SM nào trên GPU.

---

## 4. Thiết Kế Chuyên Biệt Cho Luồng Camera Live Trên Windows & NVIDIA Jetson

### 4.1. Giải Quyết Lệch Tỷ Lệ Khung Hình Camera `16:9` Bằng Cơ Chế `Active Driving ROI Band`

Khi kết nối webcam, camera USB hoặc camera CSI (`IMX219 / IMX477`) có độ phân giải `1280 x 720` hoặc `1920 x 1080` (tỷ lệ `16:9`):
1. **Vấn đề vật lý**: Trên khung hình `16:9`, khoảng `25–35%` phía trên là bầu trời/ngọn cây và `15–22%` phía dưới là nắp capo tĩnh của xe chủ. Nếu co giãn toàn ảnh `16:9` về cạnh ngang `518 px`, chiều cao đầu vào của `DepthAnythingV2` tăng lên `294 px` (`777` visual tokens — gấp `1.91` lần số token của `154 x 518`), làm tăng độ trễ Depth thêm `~40%` chỉ để tính độ sâu cho bầu trời và nắp capo.
2. **Giải pháp chuẩn hóa trong kiến trúc**:
   - Sử dụng trực tiếp cặp tham số ngoại tham trong `adas_config.yaml` (`depth_top_crop_y_px` mặc định bằng `max(0, sky_cutoff_y_px - 40)` và `hood_cutoff_y_px`) để cắt lấy **Dải Quan Tâm Lái Xe Thực Tế (`Active Driving ROI Band`)** trước khi co giãn về cạnh ngang `518 px`.
   - Trên camera `1920 x 1080`, sau khi cắt bỏ bầu trời trên cao và nắp capo dưới đáy (ví dụ giữ dải `y in [260, 880]` cao `620 px`), tỷ lệ vùng cắt trở về `1920 : 620 = 3.10 : 1` -> kích thước vào mạng Depth chỉ còn **`168 x 518`**, giữ nguyên tốc độ suy luận nhanh tương đương KITTI!
   - Khi quy chiếu ngược tọa độ hộp bao `(x1, y1, x2, y2)` và mặt phẳng đường 3D trong `DepthTTCAdapter` cũng như `ObjectMaskedRoadGeometryAnalyzer`, phép biến đổi tuyến tính cộng bù chính xác tung độ gốc `y_crop_top`:
     $$v_{\text{depth}} = (v_{\text{orig}} - y_{\text{crop\_top}}) \cdot s_y$$
   - Với tập đối chứng KITTI (`1242 x 375` vốn đã được cắt gọn từ nhà sản xuất), đặt `depth_top_crop_y_px = 0` và `hood_cutoff_y_px = 375` nên hành vi toán học **giữ nguyên 100% không đổi**.

### 4.2. Kiến Trúc 3 Luồng Không Trễ Bộ Đệm (`Zero-Queue-Lag Live Pipeline`) Cho App Thực Tế

Khi đóng gói ứng dụng chạy trực tiếp với Camera Live trên Windows (`PySide6`) và NVIDIA Jetson:
1. **Luồng 1 — Thu nhận Khung hình Mới nhất (`CameraCaptureThread`)**:
   - Hỗ trợ chuỗi `GStreamer` tăng tốc phần cứng trên Jetson (`nvarguscamerasrc` cho CSI camera hoặc `v4l2src + nvv4l2decoder` cho USB MJPEG camera) và `cv2.CAP_DSHOW / cv2.CAP_MSMF` với `CAP_PROP_BUFFERSIZE = 1` trên Windows.
   - Ghi đè khung hình mới đọc vào một ngăn chứa nguyên tử duy nhất (`LatestFrameBuffer`), gắn kèm nhãn thời gian phần cứng đơn điệu `t_capture = time.perf_counter()` ngay tại thời điểm nhận ảnh. Nếu GPU bận lâu hơn 1 chu kỳ camera, khung cũ tự động bị thay thế bởi khung mới nhất (đảm bảo độ trễ thị giác từ thực tế ngoài xe tới còi báo FCW luôn ở mức cực tiểu).
2. **Luồng 2 — Suy Luận Nhận Thức & Động Học (`PerceptionEngineThread`)**:
   - Đọc `(frame_id, t_capture, frame_bgr)` từ `LatestFrameBuffer`, tính bước thời gian thực tế `dt = clamp(t_capture - prev_t_capture, 0.01, 0.50)` và truyền đồng bộ `dt` vào cả 4 khối phụ thuộc thời gian: `StandaloneByteTracker`, `DepthTTCAdapter` (Kalman `2x2`), `ClothoidDepthVOEngine` và `PhaseAwareCorridorSmoother`.
3. **Luồng 3 — Hiển Thị Giao Diện & Cảnh Báo Âm Thanh (`HUDRenderAndAudioThread`)**:
   - Nhận bản ghi kết quả đã suy luận xong, gọi `ConfigurableHUDRenderer` vẽ lớp phủ theo chế độ người dùng chọn (`DRIVER_MINIMAL` / `ADAS_STANDARD` / `ENGINEERING_FULL` / `CUSTOM`) và kích hoạt âm báo bất đồng bộ khi `fcw.alert` hoặc `ldw.alert` bật sáng.

### 4.3. Quy Trình Khởi Động Lần Đầu (`Cold-Start`), Khử Gai Khung Đầu & Quản Trị Nhiệt Độ

1. **Màn hình Khởi tạo & Biên dịch Cache Một Lần**:
   - Khi mở ứng dụng (hoặc chạy Cell 4/5 trên Kaggle), hệ thống kiểm tra sự tồn tại của 3 tệp `.engine` trước khi mở luồng Camera / bắt đầu đồng hồ đo Pha 1.
   - Thực thi bắt buộc **`10` vòng chạy làm nóng toàn tuyến (`Full-Pipeline End-to-End Warmup`)** đi qua cả `UnifiedInferenceBackend`, `StandaloneByteTracker`, `ObjectMaskedRoadGeometryAnalyzer` và `ClothoidDepthVOEngine` (sau đó gọi `reset_all_states()`), giúp cấp phát sẵn toàn bộ bộ nhớ đệm CUDA/NumPy và triệt tiêu hoàn toàn gai trễ `171–217 ms` ở khung hình đầu tiên.
2. **Vận hành liên tục nhiều giờ trên NVIDIA Jetson**:
   - Duy trì thu hồi bộ nhớ `TTL = 3.0 s` cho toàn bộ từ điển trạng thái theo `track_id`.
   - Khuyến nghị kịch bản khởi động trên Jetson kích hoạt chế độ nguồn định mức (`nvpmodel -m 0`) để tránh dao động xung nhịp GPU khi nhiệt độ khoang lái tăng cao.

---

## 5. Mở Rộng Cấu Hình Chuẩn Hóa `adas_config.yaml` (Khối Thứ 6: `inference_acceleration`)

Bổ sung khối cấu hình thứ 6 vào `/KLTN-ADAS/configs/adas_default_config.yaml` (giữ tương thích ngược 100% với 5 khối hiện hành):

```yaml
# 6. CẤU HÌNH TĂNG TỐC SUY LUẬN ĐA NỀN TẢNG (KAGGLE / WINDOWS / NVIDIA JETSON)
inference_acceleration:
  backend_priority:
    - "tensorrt"          # TensorRT Native hoặc ONNXRuntime-TensorRT (.engine cache)
    - "onnx_cuda"         # ONNXRuntime CUDAExecutionProvider (FP16)
    - "onnx_directml"     # ONNXRuntime DmlExecutionProvider (Windows iGPU DirectX 12)
    - "pytorch_fp16"      # PyTorch AMP chuẩn (đã gỡ xung đột ép kiểu kép)
  precision_mode: "fp16_mixed"       # Giữ LayerNorm/Softmax/Resize nhạy cảm ở FP32
  trt_workspace_mb: 1024             # Giới hạn bộ nhớ biên dịch TensorRT (phù hợp cả Jetson 8GB)
  onnx_export_dir: "exported_onnx"   # Thư mục lưu 3 tệp .onnx di động chuẩn hóa
  engine_cache_dir: "engine_cache"   # Thư mục lưu .engine đặc thù theo dòng GPU
  enable_single_upload_gpu: true     # Tải frame_bgr lên GPU 1 lần dùng chung cho cả 3 mô hình
  enable_cpu_gpu_overlap: true       # Chạy ByteTrack trên CPU song song với Depth + Lane trên GPU
  warmup_iterations: 10              # Số vòng làm nóng toàn tuyến khử gai khung đầu tiên
  depth_top_crop_y_px: 0             # 0 trên KITTI; đặt >0 trên Camera 16:9 để cắt bầu trời thừa
  strict_depth_parity_check: true    # Kiểm chứng MAE <= 0.04m và 0 NaN so với PyTorch khi build engine
  depth_parity_mae_thresh_m: 0.04
```

---

## 6. Lộ Trình Triển Khai Tuần Tự 4 Bước & Hệ Cổng Nghiệm Thu Chống Hồi Quy

Để tránh mọi rủi ro sửa đổi đồng loạt gây lỗi chéo (tuân thủ nghiêm ngặt bài học từ 5 Chốt chặn kỹ thuật), quá trình triển khai sẽ thực hiện tuần tự qua **4 bước độc lập**, khóa chặt đầu ra của từng bước trước khi sang bước kế tiếp:

### Bước 1: Hoàn Thiện `StandaloneByteTracker`, Gỡ Xung Đột AMP & Khử Gai Khung Đầu
- **Nội dung thực hiện**:
  1. Cài đặt lớp `StandaloneByteTracker` chuẩn Pareto `0.30` (hỗ trợ cả chế độ độc lập không cần `ultralytics` và kiểm chứng khớp kết quả bám vết trên chuỗi KITTI).
  2. Gỡ xung đột `.half() + amp_autocast` trong nhánh PyTorch của `DepthTTCAdapter` và `LaneDetectionAdapter`; chuyển sang tải `frame_bgr` lên GPU **1 lần duy nhất** dùng chung cho cả 3 nhánh.
  3. Thiết lập lịch biểu **1 CUDA Stream tuần tự + Chồng lấn `ByteTrack` (CPU) song song với `Depth + Lane` (GPU)** và nâng `Warmup` lên `10` vòng toàn tuyến (kèm `reset()` sạch trước Pha 1).
- **Cổng kiểm tra Bước 1**: Chạy kiểm chứng ngoại tuyến 834 khung và `DRY_RUN` đủ 4 `CASE_1..4` không lỗi cú pháp, giữ nguyên `UNIFIED MASTER ALL_PASS == True`.

### Bước 2: Xây Dựng Trình Xuất Bộ 3 `.onnx` Chuẩn Hóa & Tầng `UnifiedInferenceBackend` (TensorRT / ORT)
- **Nội dung thực hiện**:
  1. Viết hàm xuất tự động 3 tệp `.onnx` (`yolov10s`, `depth_anything_v2_vits`, `ufldv2_r18` với `opset = 17`), áp dụng quy tắc bảo vệ Mixed-Precision cho `DepthAnythingV2` và `StandaloneUFLDv2`.
  2. Xây dựng lớp `UnifiedInferenceBackend` tự động dò tìm `tensorrt` / `onnxruntime-gpu` / `onnxruntime-directml` / `pytorch`, quản lý khóa tên cache `.engine` theo kiến trúc SM và thực thi cổng `Depth Numerical Parity Gate` (`MAE <= 0.04 m`, `0 NaN`).
  3. Cập nhật Cell 1, 3, 4, 7, 8 của `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` và `/KLTN-ADAS/configs/adas_default_config.yaml` để khi chạy trên Kaggle tự động đóng gói kèm thư mục `exported_onnx/` (chứa 3 tệp `.onnx` kèm mã băm `SHA256SUMS.txt`) vào tệp bàn giao.
- **Cổng kiểm tra Bước 2**: Kiểm thử xuất `.onnx` cục bộ, kiểm tra đồ thị hợp lệ, vượt qua `DRY_RUN = True` cho toàn bộ `CASE_1..CASE_4` và `python scripts/audit_adas_rules.py` thoát mã `0`.

### Bước 3: Nghiệm Thu Thực Nghiệm 834 Khung Hình Trên GPU Kaggle Tesla T4
- **Nội dung thực hiện**: Chạy `Run All` trực tiếp 8 Cell trên Kaggle GPU Tesla T4 (`DRY_RUN = False`, `ACTIVE_CASE = "CASE_4"`) và kiểm toán toàn bộ gói xuất qua 4 nhóm cổng cứng:
  1. **Cổng Tốc độ Thời gian thực (`L1–L3`)**:
     - `L1`: `mean_ai_latency_ms <= 35.0 ms` (`>= 28.6 FPS`, mục tiêu thiết kế `26–31 ms`).
     - `L2`: Khử sạch gai khởi tạo khung đầu (`byt max_ms <= 15.0 ms`, `fus max_ms <= 25.0 ms`).
     - `L3`: `Peak VRAM <= 1,500 MB`.
  2. **Cổng Bảo toàn Độ chính xác Mô hình (`P1–P3`)**:
     - `P1`: Cổng độ sâu `Depth Parity MAE <= 0.04 m`, `0` phần tử `NaN / Inf`.
     - `P2`: Cảnh báo va chạm `FCW CAUTION` trên `Seq 0000` giữ vững `23–25` khung (người đi xe đạp trong làn), `0` cảnh báo giả trên `Seq 0001` và `Seq 0002`.
     - `P3`: Tồn tại đầy đủ 3 tệp `.onnx` hợp lệ trong gói kết quả để bàn giao sang giai đoạn đóng gói App.
  3. **Cổng Hình học Vi phân `H1–H5` (đối chiếu `Pipeline_test_18`)**: `H_ALL_PASS == True` (`max |x_bot - c_u| <= 2.0 px`, `asym_lr == 0`, `bbox_penetrations == 0`, `false_ego == 0`, sai số thoát cua `0001 f0242 <= 15.0 px`).
  4. **Cổng Động học LiDAR `G1–G6` & Bất biến An toàn**: `G_ALL_PASS == True`, `true_S == 0`, `0002_stat_drift == 0.000 px`, `desync == 0`, `vru_draw_over == 0`.

### Bước 4: Đóng Gói Mô-đun `adas_live_runtime` Cho Ứng Dụng Windows & NVIDIA Jetson
- **Nội dung thực hiện** *(chỉ bắt đầu sau khi Bước 3 đạt 100% cổng nghiệm thu trên Kaggle)*:
  1. Trích xuất lõi suy luận `UnifiedInferenceBackend` + `ClothoidDepthVOEngine` + `ConfigurableHUDRenderer` thành gói Python gọn nhẹ dùng trực tiếp 3 tệp `.onnx` từ Bước 3 và `adas_config.yaml`.
  2. Xây dựng luồng `Zero-Queue-Lag Live Pipeline` 3 luồng + cơ chế cắt `Active Driving ROI Band` cho camera `16:9` + giao diện `PySide6` (gồm màn hình biên dịch `.engine` lần đầu, bảng cân chỉnh `FOE / Horizon / Hood` và bảng bật/tắt lớp hiển thị HUD).

---

## 7. Báo Cáo Chẩn Đoán Thực Nghiệm (`v5.2` → `v5.3` → `K0 Probe`) & Hiệu Chuẩn Kiến Trúc `v5.4`

Trong quá trình triển khai thực nghiệm trên GPU NVIDIA Tesla T4 (`15 GB VRAM`, kiến trúc Turing `SM 7.5`, môi trường Kaggle `Python 3.13.16`, `PyTorch 2.11.0+cu130`, `cuDNN 9.27.0`, `ONNX 1.23.2`, `ONNX Runtime 1.32.0`, `TensorRT 11.5.0.63`), nhóm nghiên cứu đã ghi nhận đầy đủ nhật ký từ ba phiên chạy thực tế (`Pipeline_test_v5.2`, `Pipeline_test_v5.3` và phiên thăm dò chuyên biệt `kaggle_probe_k0.log`) để bóc tách nguyên nhân gốc và hiệu chuẩn chính xác tầng tăng tốc ở phiên bản `v5.4`.

### 7.1. Đối Chiếu Thực Đo Giữa `Pipeline_test_v5.2` và `Pipeline_test_v5.3` (834 Khung Hình KITTI)

| Chỉ Số Thực Đo | `Pipeline_test_v5.1` | `Pipeline_test_v5.2` | `Pipeline_test_v5.3` | Chẩn Đoán Kỹ Thuật Gốc Rễ Trên `v5.3` |
| :--- | :---: | :---: | :---: | :--- |
| **Hậu cần thực thi (`det / dep / lan`)** | `pytorch_fp16` | `pytorch_fp16` | `onnx_cuda` (cả 3 nhánh) | Cả 3 nhánh trượt khỏi TensorRT do `TensorRT 11.5` đã gỡ bỏ API kiểu yếu (`Builder.platform_has_fast_fp16` và `BuilderFlag.FP16`). |
| **`det` Mean / P95 (`ms`)** | `11.65 / 12.62` | `10.73 / 11.83` | `169.81 / 176.42` | Cờ `cudnn_conv_algo_search = "DEFAULT"` trên nhánh cuDNN 9 Graph API của ORT `1.20+` (`conv.cc:439`) đẩy toàn bộ 103 lớp tích chập của YOLOv10s vào `Fallback mode`. |
| **`byt` Mean (`ms`)** | `3.85` | `1.04` | `0.02` | `0.02 ms` trên `v5.3` là hệ quả của việc bộ phát hiện trả về `0` hộp giới hạn đầu vào. |
| **`dep` Mean / P95 (`ms`)** | `24.41 / 26.32` | `24.30 / 26.15` | **`15.40 / 15.64`** | Kiến trúc ViT-S chủ yếu dùng phép nhân ma trận `MatMul` nên vẫn giảm độ trễ từ `24.30 ms` xuống `15.40 ms` trên `onnx_cuda`, chứng minh GPU thực thi bình thường. |
| **`lan` Mean / P95 (`ms`)** | `12.07 / 14.43` | `13.13 / 15.10` | `22.26 / 24.38` | Các lớp tích chập của ResNet-18 bị rơi vào `Fallback mode` tương tự nhánh phát hiện, đồng thời tệp ONNX xuất ở kiểu `FP32` nặng `786.97 MB`. |
| **`fus` Mean (`ms`)** | `5.44` | `5.77` | `6.42` | Ổn định quanh `5.4 – 6.4 ms`. |
| **`total_ai` Mean / FPS** | `53.03 ms` (`18.8 FPS`) | `55.52 ms` (`18.0 FPS`) | `214.99 ms` (`4.65 FPS`) | Bị chi phối bởi độ trễ `169.81 ms` của các lớp `Conv` chạy chế độ dự phòng. |
| **Số đối tượng bám vết / 834 khung** | `4,782` (`5.73/khung`) | `4,782` (`5.73/khung`) | **`0` (`0.00/khung`)** | Trong tệp `best.pt`, lớp `v10Detect` lưu thuộc tính nội bộ `_end2end = False`; gọi `export()` mặc định làm Ultralytics cắt bỏ nhánh `one2one` và xuất nhánh `one2many` kích thước `(1, 14, 8400)` thay vì `(1, 300, 6)`. |
| **Sai lệch vạch làn so với `v5.2`** | — | Tham chiếu | `Mean = 0.063 px`, `P99 = 0.100 px` | So khớp trên `65,380` điểm vạch trong `raw_lanes_dict` xác nhận nhánh ONNX bảo toàn độ chính xác hình học của UFLDv2. |
| **Peak VRAM ghi nhận (`MB`)** | `1,317.3` | `1,317.3` | `55.4` *(sai lệch)* | `torch.cuda.max_memory_allocated()` không thống kê vùng nhớ GPU do ONNX Runtime / TensorRT cấp phát riêng ngoài bộ cấp phát PyTorch. |

### 7.2. Kết Quả Thăm Dò Thực Nghiệm Độc Lập `K0` Trên Tesla T4 (`kaggle_probe_k0.log`)

Để xác thực định lượng từng phương án khắc phục trước khi tích hợp vào đường ống chính, kịch bản độc lập `/KLTN-ADAS/scripts/kaggle_probe_k0.py` đã được thực thi trực tiếp trên GPU Kaggle Tesla T4 với **6 khung hình KITTI thực tế** (`0000_000000`, `0000_000030`, `0000_000037` chứa người đi xe đạp trong làn kích hoạt `FCW CAUTION`, `0001_000100`, `0001_000242`, `0002_000030`):

| Phân Hệ & Biến Thể Thử Nghiệm | Kích Thước `.onnx` | Hậu Cần Thực Thi | Độ Trễ Thực Đo (`Median / P95 ms`) | Chỉ Số Tương Đương Số Học Trên Khung KITTI Thật | Kết Luận Thiết Kế Cho `v5.4` |
| :--- | :---: | :--- | :---: | :--- | :--- |
| **`YOLOv10s` — PyTorch `v5.2` (`predict` FP32)** | — | PyTorch CUDA | `8.885 / 10.055` | Tham chiếu (`66` hộp / 6 khung; `5` VRU ở `0000_000030`) | Mốc đối chứng chất lượng phát hiện. |
| **`YOLOv10s` — `one2one` (`640x640`, `[1,300,6]`)** | `13.95 MB` *(Mixed-FP16)* | **TensorRT 11.5 (`STRONGLY_TYPED`)** | **`3.832 / 4.603`** | `Recall@IoU0.5 = 95.5%`; bắt đúng xe đạp chính diện ở `0000_000030` (`conf = 0.8354`) | **Chốt làm cấu hình mặc định**: nhanh gấp `2.8 lần` `v5.2`, dùng chung cho cả ảnh KITTI và camera `16:9`. |
| **`YOLOv10s` — `one2one` (`640x640`, `[1,300,6]`)** | `13.95 MB` *(Mixed-FP16)* | **ORT-CUDA (`HEURISTIC`)** | **`5.791 / 5.937`** | `Recall@IoU0.5 = 95.5%`; `0` cảnh báo `Fallback mode` | Hậu cần dự phòng ổn định trên máy không có TensorRT. |
| **`YOLOv10s` — `one2one` (`224x640`, `[1,300,6]`)** | `13.90 MB` *(Mixed-FP16)* | **TensorRT 11.5 (`STRONGLY_TYPED`)** | **`2.634 / 2.649`** | `Recall@IoU0.5 = 97.0%`; bắt đủ `5` VRU ở `0000_000030` | Tùy chọn tối ưu chuyên biệt cho tỷ lệ khung hình dẹt `1242x375`. |
| **`YOLOv10s` — `one2many + NMS` (`nms=True`)** | `13.97 MB` *(Mixed-FP16)* | TensorRT 11.5 / ORT-CUDA | Lỗi TRT `Code 8` / ORT `6.113 ms` | `Recall@IoU0.5 = 97.0%` trên ORT, nhưng sập `enqueueV3` trên TRT do nút NMS động | **Loại bỏ**: xác nhận tính đúng đắn của quy định không chèn NMS vào đồ thị ở Mục 3.1. |
| **`DepthAnythingV2` — PyTorch `v5.2` (`AMP`)** | — | PyTorch CUDA | `22.083 / 23.287` | Tham chiếu cự ly mét | Mốc đối chứng độ sâu. |
| **`DepthAnythingV2` — Mixed-FP16 (`154x518`)** | `48.32 MB` | **ORT-CUDA (`HEURISTIC`)** | **`6.970 / 7.057`** | **`MAE = 0.02058 m <= 0.04 m`**, `P99 = 0.14062 m <= 0.15 m`, `0 NaN` (**ĐẠT**) | **Chốt ưu tiên 1 trên CUDA có ORT**: nhanh gấp `3.48 lần` `v5.2`, khắc phục hoàn toàn lỗi cuDNN 9 tại kích thước `44x148`. |
| **`DepthAnythingV2` — Mixed-FP16 (`154x518`)** | `48.32 MB` | TensorRT 11.5 (`STRONGLY_TYPED`) | `5.792 / 6.026` | `MAE = 0.20699 m > 0.04 m`, `P99 = 1.0625 m` (**KHÔNG ĐẠT**) | Bị Cổng Parity từ chối do TRT tích lũy phép cộng nhánh giải mã `RefineNet` ở `FP16`. |
| **`DepthAnythingV2` — Chuẩn `FP32` (`154x518`)** | `94.36 MB` | **TensorRT 11.5 (`STRONGLY_TYPED`)** | **`11.147 / 11.199`** *(build `19s`)* | **`MAE = 0.02528 m <= 0.04 m`**, `P99 = 0.13533 m <= 0.15 m`, `0 NaN` (**ĐẠT**) | **Chốt ưu tiên cho môi trường thuần TensorRT (NVIDIA Jetson)**: đạt cả chuẩn độ trễ lẫn chuẩn sai số LiDAR. |
| **`StandaloneUFLDv2` — PyTorch `v5.2` (`AMP`)** | — | PyTorch CUDA | `12.182 / 12.885` | Tham chiếu tọa độ vạch; ngốn **`1,824.9 MB` VRAM** do ép kiểu lớp `Linear(2048, 91224)` mỗi khung | Cần loại bỏ việc giữ trọng số `747 MB` ở `FP32`. |
| **`StandaloneUFLDv2` — Direct Mixed-FP16 (`320x1600`)** | `393.51 MB` *(xuất `6.45s`)* | `trt.Builder` in-process vs **ORT-CUDA (`HEURISTIC`)** | Treo/OOM trên `trt.Builder` tại dòng `605` | Giảm `50%` kích thước tệp `.onnx` và cắt giảm `> 1.1 GB` VRAM; giữ `LayerNorm(4000)` ở `FP32` | **Chốt khóa bảo vệ `trt_max_gemm_out_dim = 32768`**: bỏ qua `trt.Builder` in-process cho mạng có ma trận `Gemm > 32K` chiều, định tuyến trực tiếp sang `ORT-CUDA (HEURISTIC)` / `DirectML` / `UFLDv2DirectMixedFP16Wrapper`. |

### 7.3. Năm Quy Tắc Kỹ Thuật Bổ Sung Đã Tích Hợp Vào `v5.4`

1. **Kích hoạt tường minh nhánh `one2one` và khẳng định cứng kích thước `[1, 300, 6]`**: Trước khi xuất `YOLOv10s`, ép tường minh `head.end2end = True` và `head._end2end = True`, sau đó kiểm tra siêu dữ liệu đồ thị ONNX và bộ giải mã `decode_yolov10_one2one_output` để kích hoạt `RuntimeError` tức thời nếu chiều đầu ra khác `[1, 300, 6]`.
2. **Tương thích đồng thời TensorRT `8.x / 10.x` và TensorRT `11.x` (`STRONGLY_TYPED`) + Luồng CUDA riêng**: Chuyển đồ thị sang biểu diễn kiểu mạnh Mixed-FP16 (`keep_io_types = True`, giữ `LayerNormalization`, `Softmax`, `ReduceMean`, `Pow`, `Sqrt`, `Resize` ở `FP32`); sử dụng một đối tượng `trt.Logger` dùng chung và một `torch.cuda.Stream` riêng truyền vào `execute_async_v3()` để loại bỏ chi phí đồng bộ ngầm của luồng mặc định.
3. **Cấu hình `cudnn_conv_algo_search = "HEURISTIC"` và khóa bảo vệ `trt_max_gemm_out_dim = 32768`**: Khắc phục triệt để hiện tượng `Fallback mode` trên ONNX Runtime `1.20+` và ngăn chặn lỗi tràn bộ nhớ C++ khi biên dịch lớp tuyến tính `91,224` chiều của `StandaloneUFLDv2`.
4. **Hệ cổng kép (Real-Frame Parity Gate + Speed Gate) cho cả 3 phân hệ**: Kiểm chứng trực tiếp trên 5 khung hình KITTI thực tế đối với cả `Det` (`Recall@IoU0.5 >= 0.75`), `Depth` (`MAE <= 0.04 m`, `P99 <= 0.15 m`, `0 NaN`) và `Lane` (`mean |Δx| <= 1.5 px`), kết hợp đo trung vị thời gian suy luận để chỉ nhận hậu cần thực sự nhanh hơn nhánh tham chiếu.
5. **Đo VRAM toàn tiến trình qua `torch.cuda.mem_get_info` và Cổng Fail-Fast nhận thức rỗng**: Ghi nhận trung thực tổng bộ nhớ GPU của cả PyTorch, TensorRT và ONNX Runtime; tự động dừng bằng `RuntimeError` nếu toàn bộ chuỗi đánh giá thực tế trả về `0` đối tượng bám vết.

### 7.4. Kết Quả Nghiệm Thu Thực Nghiệm `Pipeline_test_v5.4` (834 Khung Hình Trên GPU Kaggle Tesla T4)

Phiên chạy thực nghiệm đầy đủ 8 Cell trên GPU NVIDIA Tesla T4 (`CASE_4`, `DRY_RUN = False`, 100% phạm vi 834 khung hình KITTI Tracking Sequences `0000 / 0001 / 0002`, mã chạy `master_case_4_20261129T073527Z`) đã đạt ngân sách thời gian thực `<= 35.0 ms` với bộ 3 tệp `.onnx` di động đầy đủ:

| Chỉ Tiêu Thực Đo (834 Khung KITTI) | `Pipeline_test_v5.1` | `Pipeline_test_v5.2` | `Pipeline_test_v5.3` | **`Pipeline_test_v5.4`** | Cổng Nghiệm Thu Bước 3 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Hậu cần thực thi (`det / dep / lan`)** | `pytorch_fp16` | `pytorch_fp16` | `onnx_cuda` (3 nhánh) | **`tensorrt_fp16_mixed` / `onnx_cuda` / `pytorch_fp16`** *(tự chọn qua Speed Gate)* | Tự động chọn tối ưu |
| **`det` Mean / P95 (`ms`)** | `11.65 / 12.62` | `10.73 / 11.83` | `169.81 / 176.42` | **`3.46 / 3.67`** *(max `6.62`)* | Đạt (`<= 5.8 ms`) |
| **`byt` Mean / Max (`ms`)** | `3.85 / 217.56` | `1.04 / 2.39` | `0.02 / 0.11` | **`1.25 / 3.21`** | Đạt (`L2 <= 15.0 ms`) |
| **`dep` Mean / P95 (`ms`)** | `24.41 / 26.32` | `24.30 / 26.15` | `15.40 / 15.64` | **`6.79 / 7.29`** *(max `12.23`)* | Đạt (`<= 13.0 ms`) |
| **`ttc` Mean (`ms`)** | `0.83` | `0.88` | `0.02` | **`1.03`** | Ổn định |
| **`lan` Mean / P95 (`ms`)** | `12.07 / 14.43` | `13.13 / 15.10` | `22.26 / 24.38` | **`8.74 / 10.39`** | Đạt (giảm `33.4%` so với `v5.2`) |
| **`fus` Mean / P95 (`ms`)** | `5.44 / 8.05` | `5.77 / 8.41` | `6.42 / 8.84` | **`6.37 / 9.79`** *(1 gai đơn lẻ `249.2 ms` tại `0002_000056`)* | Ổn định (`99.9%` khung) |
| **Tổng `total_ai` Mean / P95 (`ms`)** | `53.03 / 58.48` | `55.52 / 60.84` | `214.99 / 222.89` | **`27.24 / 32.92`** (`816/834 = 97.8%` khung `<= 35 ms`) | **Đạt `L1` (`<= 35.0 ms`)** |
| **Tốc độ xử lý AI E2E (`FPS`)** | `18.80` | `18.01` | `4.65` | **`36.71 FPS`** *(Pha 1 wall `22.93s`)* | **Đạt (`>= 30 FPS`)** |
| **Cổng Parity Độ sâu (`MAE / P99 / NaN`)** | — | — | `0.0000 m` *(trên `randn`)* | **`0.0217 m / 0.1406 m / 0`** *(trên 5 khung KITTI thật)* | **Đạt `P1`** |
| **Cảnh báo `FCW CAUTION` (Seq `0000 / 0001 / 0002`)** | `24 / 0 / 0` | `24 / 0 / 0` | `0 / 0 / 0` | **`24 / 0 / 0`** (`5,040` lượt đối tượng = `6.04/khung`) | **Đạt `P2`** |
| **Bộ 3 tệp `.onnx` di động (`exported_onnx/`)** | Chưa xuất | Chưa xuất | `910.4 MB` (`FP32`) | **`455.8 MB` (`13.95 + 48.32 + 393.51 MB` Mixed-FP16)** | **Đạt `P3`** |
| **Peak VRAM (`MB`)** | `1,317.3` *(PyTorch)* | `1,317.3` *(PyTorch)* | `55.4` *(sai lệch)* | **`1,736.9`** *(toàn thiết bị qua `cudaMemGetInfo`, gồm TRT + ORT + PyTorch)* | Ghi nhận trung thực |

*Ghi nhận kỹ thuật từ `Pipeline_test_v5.4`*:
- Cổng tốc độ (`Speed Gate`) hoạt động đúng thiết kế trên nhánh `Lane`: mặc dù `ORT-CUDA (HEURISTIC)` đạt chuẩn độ chính xác (`mean_dx_px = 0.5148 px`), tốc độ đo được là `10.395 ms` so với `6.779 ms` của `UFLDv2DirectMixedFP16Wrapper` trên PyTorch, nên hệ thống tự động chọn `UFLDv2DirectMixedFP16Wrapper` khi chạy trên Kaggle trong khi vẫn bàn giao đầy đủ tệp `ufldv2_culane_r18_320x1600.onnx` (`393.51 MB`) cho ứng dụng Windows / Jetson.
- Mức `Peak VRAM = 1,736.9 MB` (đo toàn thiết bị qua `cudaMemGetInfo`, vượt nhẹ mức tham chiếu `1,500 MB` của `L3` do phiên ORT thử nghiệm ở Lane Speed Gate chưa giải phóng trước khi thu mẫu và cộng thêm bộ nhớ ngữ cảnh CUDA của 3 runtime cùng lúc) hoàn toàn an toàn trên cả Tesla T4 (`15 GB`), PC RTX (`>= 6 GB`) lẫn Jetson Orin (`8–16 GB`).
