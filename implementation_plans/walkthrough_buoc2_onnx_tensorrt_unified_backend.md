# Báo Cáo Kết Quả (Walkthrough) — Bước 2: Trình Xuất Bộ 3 `.onnx` Chuẩn Hóa & Tầng `UnifiedInferenceBackend` (`TensorRT FP16 Mixed-Precision / ONNX Runtime GPU`)

## 1. Tóm Tắt Triển Khai Bước 2
Đã hoàn tất triển khai trọn vẹn Bước 2 theo đúng đặc tả tại `/KLTN-ADAS/reference/DAC_TA_KIEN_TRUC_TANG_TOC_ONNX_TENSORRT_DA_NEN_TANG.md`:

1. **Mô-đun tăng tốc đa nền tảng dùng chung `/KLTN-ADAS/scripts/unified_inference_backend.py`** (và đồng bộ tự túc trong Cell 3 của `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md`):
   - **Trình xuất ONNX chuẩn hóa (`opset = 17`)**: Tự động xuất 3 tệp `.onnx` di động vào `RUN_DIR/exported_onnx/` (`yolov10s_{mode}_640.onnx` giữ nguyên nhánh `one2one` `[1, 300, 6]` không NMS; `depth_anything_v2_vits_{H}x518.onnx`; `ufldv2_culane_r18_320x1600.onnx`).
   - **Định tuyến hậu cần tự động 4 mức (`UnifiedInferenceBackend.build_runner`)**:
     `TensorRT Native FP16 Mixed-Precision (.engine cache khóa theo SM + TRT_Ver + HxW + ONNX SHA-8) -> ONNX Runtime CUDA (IO-Binding zero-copy) -> ONNX Runtime DirectML (Windows iGPU) -> PyTorch AMP-Mixed Fallback`.
   - **Bảo vệ Mixed-Precision chống tràn `FP16 > 65,504`**: Trong `TensorRTNativeRunner`, mọi lớp thuộc nhóm `NORMALIZATION`, `SOFTMAX`, `REDUCE`, `RESIZE`, `UNARY` của `DepthAnythingV2` và `StandaloneUFLDv2` được giữ ở `FP32`, trong khi các phép nhân ma trận `Conv / MatMul / Gemm` chạy trên Tensor Core `FP16`.
   - **Cổng kiểm định tương đương số học (`verify_depth_numerical_parity`)**: Kiểm tra trực tiếp `0 NaN/Inf`, `MAE <= 0.04 m` và `P99 <= 0.15 m` so với PyTorch `FP32` ngay khi biên dịch engine `DepthAnythingV2`; tự động hạ cấp an toàn nếu không đạt.
   - **Tải ảnh GPU 1 lần dùng chung cho cả 3 mô hình**: `MasterIntegratedPipeline` tải `t_bgr_gpu` một lần duy nhất mỗi khung và cấp cho cả `DetectionTrackingAdapter` (Letterbox GPU thuần + giải mã `one2one`), `DepthTTCAdapter` và `LaneDetectionAdapter`.
2. **Mở rộng Cell 1, Cell 7 và Cell 8 cho quy trình Kaggle -> Windows / Jetson**:
   - Cell 1 kiểm tra và cài đặt an toàn `onnx`, `onnxruntime-gpu`, `tensorrt-cu12` khi chạy trên Kaggle GPU (không lỗi nếu tắt Internet).
   - Cell 7 ghi nhận `active_backends` và `depth_parity_stats` vào `run_manifest.json`, đồng thời đưa toàn bộ tệp `.onnx` trong `exported_onnx/` vào `SHA256SUMS.txt` và gói nén `artifacts_master_{ACTIVE_CASE}.zip` ở Cell 8.

## 2. Kết Quả Kiểm Chứng Bước 2
- **Kiểm thử đơn vị `scripts/unified_inference_backend.py`**: PASS (`letterbox=(640, 193, 223)`, giải mã `one2one`, `Depth Parity Gate` chấp nhận sai số `0.015 m` và chặn `NaN`, fallback mượt về `pytorch_fp16`).
- **Kiểm thử cú pháp `ast.parse` 8/8 Cell & `DRY_RUN = True` cho đủ `CASE_1..CASE_4`**: PASS 4/4 kịch bản (giữ nguyên `DRY_RUN = False`, `ACTIVE_CASE = "CASE_4"`).
- **Kiểm chứng chống hồi quy 834 khung (`offline_replay_benchmark.py`)**: Giữ vững `UNIFIED MASTER ALL_PASS: True`.
- **Kiểm toán tĩnh (`python scripts/audit_adas_rules.py`)**: PASS (mã thoát `0`).
