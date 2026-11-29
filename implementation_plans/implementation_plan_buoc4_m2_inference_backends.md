# Kế Hoạch Triển Khai (`implementation_plan`) — Bước 4 / Chặng M2: Tầng Tăng Tốc Suy Luận Đa Nền Tảng (`adas_app/inference/`)

> **Đặc tả tham chiếu**:
> - `/KLTN-ADAS/reference/DAC_TA_UNG_DUNG_ADAS_WINDOWS_VA_NVIDIA_JETSON.md` (Mục 2, 8, 9 — Chặng M2)
> - `/KLTN-ADAS/reference/DAC_TA_KIEN_TRUC_TANG_TOC_ONNX_TENSORRT_DA_NEN_TANG.md` (Mục 2, 3, 5, 7.1–7.4 `v5.4 K0-Verified`)
> - Tuân thủ **Cách 1** (`/KLTN-ADAS/adas_app/` tự chủ 100%) và **Bất biến 1** (Không trùng lặp mã nguồn).

---

## 1. Mục Tiêu Kỹ Thuật Chặng M2

Xây dựng trọn bộ 4 mô-đun tăng tốc suy luận đa nền tảng bên trong `/KLTN-ADAS/adas_app/inference/` (vận hành tự chủ không cần `ultralytics` hay `torch` khi triển khai thực tế, đồng thời tương thích zero-copy GPU khi có `torch.cuda` / `TensorRT`):

1. **`/KLTN-ADAS/adas_app/inference/standalone_bytetrack.py`**:
   - Bản gốc duy nhất của `StandaloneByteTracker` thuần NumPy (`track_high_thresh = 0.50`, `track_low_thresh = 0.30`, `new_track_thresh = 0.60`, `match_thresh = 0.80`, `track_buffer = 30`, `fuse_score = True`), bộ lọc `_ByteKalman8D`, ghép cặp Hungary (`lap` -> `scipy` -> dự phòng NumPy) và hàm `warmup_tracker()` khử gai khung đầu.
2. **`/KLTN-ADAS/adas_app/inference/onnx_exporter.py`**:
   - Bộ công cụ xuất PyTorch sang ONNX Opset 17 (`export_torch_module_to_onnx`, `export_yolov10_one2one_onnx` ép `head.end2end = True` + kiểm tra cứng `[1, 300, 6]`, `UFLDv2DirectMixedFP16Wrapper`).
   - Chuyển đổi hai chiều đồ thị Mixed-FP16 (`convert_onnx_fp32_to_mixed_fp16` giữ `LayerNormalization / Softmax / ReduceMean / Pow / Sqrt / Resize` ở `FP32`, và `upcast_onnx_mixed_fp16_to_fp32` phục vụ biên dịch TensorRT cho `DepthAnythingV2` trên NVIDIA Jetson không bị trôi nhánh `RefineNet`).
   - Kiểm tra siêu dữ liệu đồ thị `inspect_onnx_io_contract`, khóa an toàn `onnx_exceeds_trt_gemm_guard` (`max_gemm_dim = 32768`, hoạt động cả khi không cài gói `onnx`), và quản lý `SHA256SUMS.txt`.
3. **`/KLTN-ADAS/adas_app/inference/trt_engine_builder.py`**:
   - Tự động nhận diện cấu hình phần cứng đích (`detect_host_hardware_profile`, `detect_gpu_sm_arch`, `detect_trt_version_tag`, `get_cuda_vram_usage_mb` hỗ trợ cả Windows RTX/GTX, Linux CUDA và NVIDIA Jetson Orin Nano qua `/proc/device-tree/model` + `ctypes` `cudart` khi không cài PyTorch).
   - Khóa tên cache `.engine` chuẩn `{model_id}_{prec}_{HxW}_{sm}_trt{ver}_{sha8}.engine` (`build_engine_cache_path`).
   - `TensorRTNativeRunner` tương thích TensorRT `8.x / 10.x / 11.x` (`STRONGLY_TYPED`, luồng CUDA riêng, chạy được cả zero-copy `torch.Tensor` lẫn mảng `np.ndarray` qua `cudart`).
4. **`/KLTN-ADAS/adas_app/inference/backend_router.py`**:
   - Chuẩn hóa tiền xử lý & giải mã dùng chung cho mọi hậu cần: `preprocess_yolo_letterbox_nchw`, `decode_yolov10_one2one_output` (kèm Fail-Fast `[1, 300, 6]`), `preprocess_imagenet_nchw` (hỗ trợ cắt dải `Active Driving ROI Band` `[y_top:y_bottom]`).
   - Cổng kiểm định `verify_depth_numerical_parity` (`MAE <= 0.04 m`, `P99 <= 0.15 m`, `0 NaN`) và `measure_runner_latency_ms`.
   - `ONNXRuntimeRunner` tối ưu chuyên biệt cho từng Execution Provider:
     - `CUDAExecutionProvider`: `cudnn_conv_algo_search = "HEURISTIC"` + Zero-Copy IO-Binding.
     - `DmlExecutionProvider` (DirectX 12 cho GTX 950M / iGPU): tự động bật `enable_mem_pattern = False` và `ORT_SEQUENTIAL`.
     - `CPUExecutionProvider`: dự phòng tự động an toàn.
   - `UnifiedInferenceBackend` tự động định tuyến theo phần cứng (`TensorRT` -> `ORT-CUDA` -> `ORT-DirectML` -> `ORT-CPU` / `PyTorch`).
5. **Cầu nối tương thích ngược trong `/KLTN-ADAS/scripts/`**:
   - Chuyển `/KLTN-ADAS/scripts/standalone_bytetrack.py` và `/KLTN-ADAS/scripts/unified_inference_backend.py` thành cầu nối re-export mỏng trỏ về `adas_app.inference.*`.

---

## 2. Kế Hoạch Kiểm Chứng (Zero Mock)

1. Nạp bộ 3 tệp `.onnx` thực nghiệm từ mốc `v5.4` vào `/KLTN-ADAS/adas_app/models/exported_onnx/` và sinh tệp kiểm toàn vẹn `SHA256SUMS.txt`.
2. Viết bộ kiểm thử `/KLTN-ADAS/adas_app/tests/test_inference_m2.py` kiểm tra thực tế:
   - `StandaloneByteTracker`: duy trì `track_id` qua pha sụt điểm tin cậy `0.35` và che khuất tạm thời, cô lập trạng thái sau `reset()`, độ trễ sau `warmup_tracker()`.
   - Kiểm tra hợp đồng hình dạng và chạy suy luận thật bằng `ONNXRuntimeRunner` trên cả **3 tệp `.onnx` v5.4** (`yolov10s_custom_640.onnx` -> `[1, 300, 6]`, `depth_anything_v2_vits_154x518.onnx` -> `[1, 154, 518]` hữu hạn `0 NaN`, `ufldv2_culane_r18_320x1600.onnx` -> `[1, 91224]` hữu hạn + kích hoạt đúng khóa bảo vệ `onnx_exceeds_trt_gemm_guard` tại chiều `91224 > 32768`).
   - Kiểm tra cổng Fail-Fast `decode_yolov10_one2one_output` với tensor sai hợp đồng `(1, 14, 8400)` và cổng `verify_depth_numerical_parity`.
   - Kiểm tra cách ly gói `adas_app.inference` (`0` import ngược ra `scripts/`).
3. Chạy hồi quy 834 khung `python scripts/offline_replay_benchmark.py --out-img=` và kiểm toán tĩnh `python scripts/audit_adas_rules.py` thoát mã `0`.
