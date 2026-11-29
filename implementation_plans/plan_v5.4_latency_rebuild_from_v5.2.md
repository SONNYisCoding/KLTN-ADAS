# Kế hoạch v5.4 (bản hiệu chỉnh) — Khôi phục đúng định hướng Write-Once ONNX + Auto-Backend trên nền v5.2

> **Căn cứ định hướng (bất biến)**:
> - `/KLTN-ADAS/reference/DAC_TA_KIEN_TRUC_TANG_TOC_ONNX_TENSORRT_DA_NEN_TANG.md` (Mục 2, 3, 5, 6 — Bước 2 & 3, cổng `L1–L3`, `P1–P3`)
> - `/KLTN-ADAS/reference/DAC_TA_UNG_DUNG_ADAS_WINDOWS_VA_NVIDIA_JETSON.md` (Mục 1.1, 2 `models/exported_onnx/`, 8.1–8.2, 9 Chặng M2)
>
> **Nền mã nguồn**: commit `64ce318` (đã xác minh trùng 100% với notebook Kaggle v5.2).
> **Bằng chứng thực đo**: `/KLTN_ADAS_ARTIFACT/Pipeline_test_v5.2/`, `/KLTN_ADAS_ARTIFACT/Pipeline_test_v5.3/`.

---

## 0. Tự rà soát bản nháp v5.4 trước đó — các điểm LỆCH định hướng

| Bản nháp trước đề xuất | Mâu thuẫn với đặc tả | Hệ quả |
|---|---|---|
| Bỏ ORT/TensorRT khỏi đường chính trên Kaggle, mặc định `pytorch_fp16` | Đặc tả tăng tốc Mục 2: Kaggle là nơi **xuất và kiểm chứng bộ 3 `.onnx`** để bàn giao; cổng `P3` bắt buộc có 3 `.onnx` hợp lệ | Phá vỡ Bước 3 → không có đầu vào cho Bước 4 / Chặng M2 |
| Tối ưu chính bằng CUDA Graph + FP16 trong PyTorch | Ứng dụng Jetson dùng `TensorRT Native` từ JetPack (Mục 8.2), Windows dùng `ORT-CUDA / DirectML` (Mục 8.1) — **không mang PyTorch theo app** | Mức giảm độ trễ chỉ có trên Kaggle, **không chuyển giao** được sang sản phẩm |
| Không cài gói lúc chạy | Đúng một phần (D4), nhưng giải pháp đúng là **ghim phiên bản + gói wheel offline**, không phải bỏ tăng tốc | — |

**Kết luận rà soát**: Bản nháp trước chỉ tối ưu con số trên Kaggle, đi ngược mục tiêu "chuyển giao sang ứng dụng". Bản này thay thế hoàn toàn bản nháp đó.

---

## 1. Ý tưởng gốc có dùng được không? — Có. v5.3 thất bại do 7 lỗi triển khai, không phải do kiến trúc

| # | Triệu chứng v5.3 (thực đo) | Nguyên nhân gốc | Lỗi kiến trúc? | Khắc phục |
|---|---|---|---|---|
| E1 | TensorRT không chạy cả 3 mô hình: `'Builder' object has no attribute 'platform_has_fast_fp16'` | `pip install tensorrt` không ghim → kéo **TensorRT 11.5**. TRT 11 **gỡ hẳn mô hình kiểu yếu** (`BuilderFlag.FP16`, `OBEY_PRECISION_CONSTRAINTS`, `platform_has_fast_fp16`) — chỉ còn mạng kiểu mạnh (strongly typed) | Không | (a) **Ghim TRT 10.x** — mẫu số chung với JetPack 6 (TRT 10.3) và Windows; (b) thêm nhánh **strongly typed** cho TRT ≥ 11: xuất ONNX đã mang sẵn kiểu FP16 + đảo FP32 cho LayerNorm/Softmax/ReduceMean/Pow/Sqrt/Resize (đúng quy tắc Mục 3.2), build bằng cờ `STRONGLY_TYPED` |
| E2 | Det `169.81 ms` (v5.2: `10.73 ms`), Lane `22.26 ms` (v5.2: `13.13 ms`), Depth `15.40 ms` (v5.2: `24.30 ms`), kèm **414 dòng `conv.cc:439 UpdateState OP Conv(...) running in Fallback mode. May be extremely slow`** | Do bản sửa `v5.3` gán cứng `"cudnn_conv_algo_search": "DEFAULT"` cho **toàn bộ** phiên `ONNXRuntimeRunner` để né lỗi cuDNN 9 trên 2 nút Conv lẻ của `DepthAnythingV2`. Trong ORT ≥ 1.20 (`conv.cc`), cờ `"DEFAULT"` trên cuDNN 9 Graph API ép mọi lớp `Conv` rơi vào `Fallback mode` cực chậm (YOLO 103 lớp Conv nổ lên `169.8 ms`; Depth ViT-S chủ yếu là `MatMul` nên vẫn đạt `15.4 ms`, chứng minh `CUDAExecutionProvider` vẫn chạy GPU thật). Dòng `No registered plugin EP device found` chỉ là cảnh báo API Plugin EP v2 của ORT 1.32 | Không | Bỏ gán cứng `"DEFAULT"` toàn cục: dùng `"HEURISTIC"` / `"EXHAUSTIVE"` cho YOLOv10s và UFLDv2; ưu tiên chạy cả 3 mô hình trên **TensorRT**; mọi nhánh ORT phải qua Cổng tốc độ (E5) |
| E3 | **0 đối tượng / 834 khung** (v5.2: `4,782` lượt = `5.73` đối tượng/khung, `24` khung `FCW CAUTION`) | Log dòng 68 ghi nhận ONNX xuất ra shape **`(1, 14, 8400)`** thay vì `[1, 300, 6]`. Kiểm tra nhị phân trực tiếp `yolov10s_confirm_seed17/weights/best.pt` cho thấy lớp `23` (`v10Detect`) có đủ `one2one_cv2/cv3` và `max_det=300`, nhưng thuộc tính lưu trong checkpoint là **`_end2end = False`**. Khi gọi `export()` mặc định, Ultralytics cắt nhánh `one2one` lúc `fuse()` (còn `7.22M` tham số) và xuất nhánh `one2many` `(1, 14, 8400)`; hàm `decode_yolov10_one2one_output` đọc sai chiều mà không Fail-Fast | Không | Kiểm chứng đối chiếu trên khung KITTI thật giữa 2 phương án xuất `[1, 300, 6]`: (a) bật `end2end=True` (nhánh `one2one`), hoặc (b) xuất `nms=True` trên nhánh `one2many` (khớp 100% hành vi `predict()` của `v5.2`), chọn phương án giữ nguyên chuẩn xác `FCW CAUTION`; **khẳng định cứng shape `[1, 300, 6]`** sau xuất |
| E4 | Parity Depth PASS với MAE 0.0000 m nhưng không bắt được E3 | Cổng chỉ chạy trên nhiễu `randn`, và chỉ có cho Depth | Không | Cổng chính xác chạy trên **5 khung KITTI thật** (đúng Mục 3.2.2) cho **cả 3 mô hình**: Det (khớp hộp IoU ≥ 0.9, lệch số hộp ≤ 1), Depth (MAE ≤ 0.04 m, P99 ≤ 0.15 m, 0 NaN), Lane (lệch logit / lệch x ≤ 1 px) |
| E5 | Backend chậm hơn PyTorch vẫn được nhận | Không có cổng tốc độ | Không | **Cổng tốc độ**: đo median 30 lần trên khung thật; chỉ nhận backend nếu nhanh hơn PyTorch ≥ 10 %, nếu không hạ cấp kèm log minh bạch |
| E6 | Peak VRAM 55 MB | `torch.cuda.max_memory_allocated` không thấy bộ nhớ TRT/ORT | Không | Đo VRAM toàn tiến trình bằng `torch.cuda.mem_get_info` / NVML (khớp `hardware_monitor.py` của app) |
| E7 | Cell 1 mất ~114 s cài gói, phụ thuộc Internet | Cài từ PyPI mỗi lần | Không | Dataset Kaggle chứa **wheel offline đã ghim phiên bản** (`tensorrt-cu13 10.x`, ORT tương thích); lưu `engine_cache/` vào dataset để lần sau không biên dịch lại |

Bằng chứng ý tưởng gốc có hiệu quả ngay cả khi bị lỗi môi trường: Depth qua ORT đạt **15.4 ms** (v5.2 PyTorch: 24.3 ms), đầu ra Lane ORT khớp v5.2 (lệch x trung bình **0.06 px**) — dù đang chạy với kernel Conv dự phòng.

---

## 2. Kiến trúc giữ nguyên theo đặc tả, chỉ gia cố

```mermaid
flowchart TD
    PT["Trọng số PyTorch gốc (3 tệp)"] --> EXP["Bộ xuất ONNX Opset 17 + khẳng định shape cứng"]
    EXP --> ONNX["Bộ 3 .onnx (FP32 tham chiếu + biến thể FP16 kiểu mạnh)"]
    ONNX --> PROBE["Thăm dò môi trường: TRT ver (10.x vs 11.x), cuDNN algo search theo mô hình, SM"]
    PROBE --> R{"UnifiedInferenceBackend"}
    R --> TRT["TensorRT 10.x kiểu yếu + ràng buộc FP32 / hoặc TRT 11 kiểu mạnh"]
    R --> ORT["ORT-CUDA (tách cấu hình cuDNN search: HEURISTIC cho CNN, an toàn cho Depth)"]
    R --> DML["ORT-DirectML (Windows iGPU)"]
    R --> PYT["PyTorch AMP (dự phòng cuối)"]
    TRT --> G["Cổng chính xác trên khung thật + Cổng tốc độ"]
    ORT --> G
    G -- "Đạt" --> RUN["Chạy Pha 1 834 khung"]
    G -- "Không đạt" --> R
```

Những phần đã làm đúng ở v5.3 được **giữ lại** (port vào nền v5.2): sao chép `.pt` sang thư mục ghi được trước khi xuất, `dynamo=False` cho PyTorch ≥ 2.6, khóa cache `.engine` theo SM + TRT + SHA8, Parity Gate có `try/except` hạ cấp, chuyển mô hình PyTorch về CPU khi engine đạt cổng.

---

## 3. Lộ trình triển khai

| Bước | Nội dung | Cổng kiểm tra |
|---|---|---|
| **K0 — Thăm dò môi trường Kaggle** (1 cell độc lập, ~3 phút) | In: phiên bản torch/CUDA/cuDNN, các wheel `tensorrt` khả dụng; xuất `best.pt` theo cả 2 chế độ (`end2end=True` nhánh `one2one` vs `nms=True` nhánh `one2many`) và so khớp hộp trên 5 khung KITTI với `v5.2`; đo tốc độ thực tế TRT vs ORT (`HEURISTIC`) | Người dùng gửi log → chốt phiên bản ghim & chế độ xuất Det |
| **K1 — Khôi phục nền v5.2** | Đưa Cell 1/3/4 về `64ce318`; lưu bản v5.3 làm tệp đối chứng | `ast.parse` 8 cell, `offline_replay_benchmark.py` ALL_PASS |
| **K2 — Bộ xuất ONNX gia cố** | YOLOv10 `[1, 300, 6]` bắt buộc; Depth/Lane xuất FP32 + biến thể FP16 kiểu mạnh có đảo FP32 | Kiểm tra shape, `onnx.checker`, DRY_RUN 4 CASE |
| **K3 — Backend router gia cố** | Nhánh TRT 10 (kiểu yếu + `layer.precision` FP32) và TRT ≥ 11 (kiểu mạnh); tách cấu hình `cudnn_conv_algo_search` theo từng mô hình cho ORT; Cổng chính xác 3 mô hình trên khung thật; Cổng tốc độ | Kiểm thử cục bộ đường fallback |
| **K4 — Đo lường & Fail-Fast** | VRAM toàn tiến trình; ghi `active_backend`, kết quả 2 cổng, phiên bản TRT/ORT vào `run_manifest.json`; Fail-Fast khi Det trả 0 đối tượng bất thường | `audit_adas_rules.py` mã 0 |
| **K5 — Cell 1 offline** | Cài từ wheel ghim trong dataset; tái sử dụng `engine_cache/` | Thời gian Cell 1 giảm rõ rệt |
| **K6 — Nghiệm thu Kaggle 834 khung** | Chạy đủ 8 cell | Cổng `L1–L3`, `P1–P3`, `H1–H5`, `G1–G6` theo đặc tả Mục 6 Bước 3 |

Các tối ưu phía PyTorch của bản nháp trước (Lane FP16 thuần, CUDA Graph) được **hạ xuống phụ lục tùy chọn** — chỉ cải thiện nhánh dự phòng "Ưu tiên 4", không thuộc đường chính.

---

## 4. Kết quả thực nghiệm K0 đã khóa trên Kaggle GPU Tesla T4 (`kaggle_probe_k0.log`)

- **Môi trường thực tế (`K0.1`)**: Python `3.13.16`, PyTorch `2.11.0+cu130`, cuDNN `9.27.0`, `onnx 1.23.2`, `onnxruntime-gpu 1.32.0`, `tensorrt 11.5.0.63` (`STRONGLY_TYPED = True`, `weak_fp16 = False`; PyPI có cả bản `10.16.1.11` và `11.5.0.63`).
- **Phân hệ 1 — `YOLOv10s` (`best.pt`, `K0.3`)**:
  - `one2one_640x640` (`end2end=True`, Mixed-FP16 `13.95 MB`, đầu ra `[1, 300, 6]`): **TensorRT 11.5 Native đạt `3.83 ms`** (`p95 = 4.60 ms`, giảm từ `10.73 ms` của `v5.2`), **ORT-CUDA (`HEURISTIC`) đạt `5.79 ms`** (`0` cảnh báo `Fallback mode`). So khớp 6 khung KITTI thật đạt `Recall@IoU0.5 = 95.5%`, bắt chuẩn người đi xe đạp trong làn ở `0000_000030` (`bicycle conf = 0.8354` so với `0.6720` của `v5.2`).
  - `one2one_224x640`: **TRT đạt `2.63 ms`**, **ORT đạt `3.70 ms`**, `Recall@IoU0.5 = 97.0%`. (Giữ mặc định `640x640` `3.83 ms` để tương thích đồng thời cả camera `16:9` trên Windows/Jetson mà không phải xuất lại `.onnx`).
  - `one2many_nms_640x640` (`nms=True`): **bị lỗi thực thi trên TensorRT 11.5** (`Error Code 8: shape calculation overflow` tại nút NMS động) → loại bỏ, chốt cứng nhánh `one2one` Zero-NMS theo đúng Đặc tả Mục 3.1.
- **Phân hệ 3 — `DepthAnythingV2 ViT-S` (`154x518`, `K0.4`)**:
  - `fp16_mixed_std` (`48.32 MB`) trên **ORT-CUDA (`HEURISTIC`)**: đạt **`6.97 ms`** (`p95 = 7.06 ms`, giảm **3.48 lần** so với `24.30 ms` của `v5.2`), **`MAE = 0.02058 m <= 0.04 m`**, **`P99 = 0.14062 m <= 0.15 m`**, `0 NaN`, không còn lỗi cuDNN 9 `44x148`. (Cùng tệp `fp16_mixed` trên TRT 11.5 bị `MAE = 0.207 m` do tích lũy phép cộng `RefineNet` ở FP16 → bị Cổng Parity tự động từ chối).
  - `fp32` (`94.36 MB`) trên **TensorRT 11.5 Native**: biên dịch trong `19 giây`, đạt **`11.15 ms`** (`p95 = 11.20 ms`), **`MAE = 0.02528 m <= 0.04 m`**, **`P99 = 0.13533 m <= 0.15 m`**, `0 NaN` (đảm bảo Jetson không cài ORT vẫn đạt chuẩn tốc độ & độ chính xác trên TensorRT).
- **Phân hệ 2 — `StandaloneUFLDv2 R18` (`320x1600`, `K0.5`)**:
  - Phát hiện `v5.2` PyTorch FP32 + `autocast` chiếm tới **`1824.9 MB` VRAM** (`12.18 ms`).
  - Bọc `UFLDv2DirectMixedFP16Wrapper` (giữ `LayerNorm(4000)` ở FP32, `Conv + Linear` ở FP16) xuất thành công tệp `.onnx` chỉ **`393.51 MB` trong `6.45 giây`** (giảm 50% từ `786.97 MB`).
  - Tại dòng `605`, việc đưa ma trận khổng lồ `Linear(2048, 91224)` vào `trt.Builder` in-process làm treo/OOM tiến trình C++. **Quyết định chốt**: định tuyến `StandaloneUFLDv2` qua **`ORT-CUDA (HEURISTIC)`** trên tệp Mixed-FP16 `393.51 MB` (dự phòng `ORT-DirectML` → `UFLDv2DirectMixedFP16Wrapper` PyTorch `~450 MB` VRAM); không gọi `trt.Builder` in-process cho mạng có lớp `Gemm` > `32,768` chiều (hoặc chỉ biên dịch trong tiến trình con có timeout).
- **Tối ưu luồng CUDA cho TRT 11.5**: dùng 1 `torch.cuda.Stream()` riêng không mặc định truyền vào `execute_async_v3()` để khử cảnh báo đồng bộ ngầm của `enqueueV3()`.

## 5. Xác nhận triển khai K1 → K5
1. Khôi phục Cell 1, 3, 4 của `THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` về đúng gốc `v5.2` (commit `64ce318`) rồi tích hợp chính xác cấu hình đã khóa từ `K0` (cùng đồng bộ sang `scripts/unified_inference_backend.py` và `configs/adas_default_config.yaml`).
2. Bổ sung Cổng chính xác trên khung thật + Cổng tốc độ cho cả 3 phân hệ, đo VRAM toàn tiến trình qua `torch.cuda.mem_get_info`, và Fail-Fast nếu bộ phát hiện trả rỗng bất thường.
