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
