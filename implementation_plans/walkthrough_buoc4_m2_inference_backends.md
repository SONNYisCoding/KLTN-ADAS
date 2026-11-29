# Báo Cáo Nghiệm Thu (`walkthrough`) — Bước 4 / Chặng M2: Tầng Tăng Tốc Suy Luận Đa Nền Tảng (`adas_app/inference/`)

> **Tệp kế hoạch liên kết**: `/KLTN-ADAS/implementation_plans/implementation_plan_buoc4_m2_inference_backends.md`  
> **Đặc tả tham chiếu**:
> - `/KLTN-ADAS/reference/DAC_TA_UNG_DUNG_ADAS_WINDOWS_VA_NVIDIA_JETSON.md` (Mục 2, 8, 9 — Chặng M2)
> - `/KLTN-ADAS/reference/DAC_TA_KIEN_TRUC_TANG_TOC_ONNX_TENSORRT_DA_NEN_TANG.md` (Mục 2, 3, 5, 7.1–7.4 `v5.4 K0-Verified`)

---

## 1. Các Mô-Đun Đã Hoàn Thiện Trong Chặng M2 (`adas_app/inference/`)

1. **`/KLTN-ADAS/adas_app/inference/standalone_bytetrack.py`**:
   - Bản gốc duy nhất của `StandaloneByteTracker` thuần NumPy (`track_high_thresh = 0.50`, `track_low_thresh = 0.30`, `new_track_thresh = 0.60`, `match_thresh = 0.80`, `track_buffer = 30`, `fuse_score = True`), bộ lọc `_ByteKalman8D`, ghép cặp Hungary (`lap` -> `scipy` -> dự phòng NumPy) và hàm `warmup_tracker()` khử sạch gai khởi tạo khung đầu tiên mà không cần `ultralytics` hay `torch`.
2. **`/KLTN-ADAS/adas_app/inference/onnx_exporter.py`**:
   - Bộ quét siêu dữ liệu nhị phân `mmap` không sao chép `inspect_onnx_io_contract` & `onnx_exceeds_trt_gemm_guard` (`max_gemm_dim = 32768`): đọc chính xác hợp đồng vào/ra và chiều ma trận `initializer` của cả 3 tệp `.onnx` (`456 MB`) chỉ trong `~198 ms` với `0 MB` RAM phụ, hoạt động độc lập ngay cả khi môi trường triển khai không cài đặt gói `onnx`.
   - Đầy đủ bộ xuất chuẩn Opset 17 `v5.4`: `export_yolov10_one2one_onnx` (ép `head.end2end = True`, khẳng định cứng `[1, 300, 6]`), `export_torch_module_to_onnx`, `UFLDv2DirectMixedFP16Wrapper`, `convert_onnx_fp32_to_mixed_fp16`, `upcast_onnx_mixed_fp16_to_fp32` (phục vụ biên dịch TensorRT `FP32` cho `DepthAnythingV2` trên NVIDIA Jetson Orin Nano tránh trôi nhánh `RefineNet`), cùng `write_onnx_sha256sums` / `verify_onnx_sha256sums`.
3. **`/KLTN-ADAS/adas_app/inference/trt_engine_builder.py`**:
   - Dò phần cứng tự động `detect_host_hardware_profile`, `detect_jetson_board_model`, `detect_gpu_sm_arch`, `get_cuda_vram_usage_mb` và khóa tên cache `.engine` `{model_id}_{prec}_{HxW}_{sm}_trt{ver}_{sha8}.engine`.
   - `TensorRTNativeRunner` tương thích TensorRT `8.x / 10.x / 11.x` (`STRONGLY_TYPED` + luồng CUDA riêng), hỗ trợ đồng thời cả tensor GPU zero-copy (`infer_gpu_tensor`) và mảng `np.ndarray` độc lập qua `ctypes` `cudart` (`_CudaRtLite`) khi máy nhúng Jetson không cài đặt PyTorch.
4. **`/KLTN-ADAS/adas_app/inference/backend_router.py`**:
   - Tiền xử lý & giải mã chuẩn hóa: `preprocess_yolo_letterbox_nchw`, `decode_yolov10_one2one_output` (kèm Fail-Fast `[1, 300, 6]`), `preprocess_imagenet_nchw` (cắt dải `Active Driving ROI Band` `[y_top:y_bottom]`), `verify_depth_numerical_parity` (`MAE <= 0.04 m`, `P99 <= 0.15 m`, `0 NaN`).
   - `ONNXRuntimeRunner` tối ưu riêng cho `CUDAExecutionProvider` (`cudnn_conv_algo_search = "HEURISTIC"`), `DmlExecutionProvider` (DirectX 12 trên GTX 950M / iGPU với `enable_mem_pattern = False` & `ORT_SEQUENTIAL`) và `CPUExecutionProvider`.
   - `UnifiedInferenceBackend` (`build_runner` và `build_app_runner`) định tuyến tự động đa nền tảng.
5. **Đồng bộ Bộ 3 Mô Hình `.onnx` `v5.4` & Cầu Nối Tương Thích Ngược**:
   - Nạp 3 tệp `.onnx` từ mốc `v5.4` vào `/KLTN-ADAS/adas_app/models/exported_onnx/` kèm `SHA256SUMS.txt`.
   - Chuyển `/KLTN-ADAS/scripts/standalone_bytetrack.py` và `/KLTN-ADAS/scripts/unified_inference_backend.py` thành cầu nối re-export mỏng (0 trùng lặp mã nguồn).

---

## 2. Kết Quả Kiểm Chứng Chặng M2
- Chạy `python -m pytest adas_app/tests/ -v`: **15/15 bài kiểm thử M1 + M2 PASS 100%** (bao gồm chạy suy luận thật không giả lập qua `ONNXRuntimeRunner` trên cả 3 tệp `.onnx` `v5.4`: `yolov10s_custom_640.onnx` -> `(1, 300, 6)`, `depth_anything_v2_vits_154x518.onnx` -> `(1, 154, 518)`, `ufldv2_culane_r18_320x1600.onnx` -> `(1, 91224)` + kích hoạt đúng khóa `onnx_exceeds_trt_gemm_guard` tại `91224 > 32768`).
- Kiểm chuẩn hồi quy 834 khung `python scripts/offline_replay_benchmark.py --out-img=`: **`UNIFIED MASTER ALL_PASS (H1-H5 + G1-G6 + SAFETY): True`**.
- Kiểm toán quy tắc tĩnh `python scripts/audit_adas_rules.py`: **PASS (Thoát mã `0`)**.
