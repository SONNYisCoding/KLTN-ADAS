# Kế Hoạch Thực Hiện — Bước 2: Trình Xuất Bộ 3 `.onnx` Chuẩn Hóa & Tầng `UnifiedInferenceBackend` (`TensorRT FP16 Mixed-Precision / ONNX Runtime GPU`)

## 1. Phạm Vi & Cơ Sở Đặc Tả
Triển khai trọn vẹn Bước 2 trong `/KLTN-ADAS/reference/DAC_TA_KIEN_TRUC_TANG_TOC_ONNX_TENSORRT_DA_NEN_TANG.md` (Mục 2, 3 & 6):
1. Xây dựng mô-đun độc lập dùng chung đa nền tảng `/KLTN-ADAS/scripts/unified_inference_backend.py` (tái sử dụng trực tiếp cho cả Kaggle, App Windows và NVIDIA Jetson):
   - Trình xuất chuẩn hóa `opset = 17` cho 3 mô hình: `YOLOv10s` (nhánh `one2one` `[1, 300, 6]` không NMS), `DepthAnythingV2 Metric ViT-S` (`[1, 3, H_d, 518]`) và `StandaloneUFLDv2 ResNet-18` (`[1, 3, 320, 1600] -> [1, 91224]`).
   - Lớp `UnifiedInferenceBackend` định tuyến tự động 4 mức ưu tiên:
     `TensorRT Native FP16 Mixed-Precision (.engine cache khóa theo SM + TRT_Ver + HxW + ONNX SHA-8) -> ONNX Runtime GPU (CUDAExecutionProvider IO-Binding zero-copy) -> ONNX Runtime DirectML (Windows iGPU) -> PyTorch AMP-Mixed Fallback`.
   - Quy tắc bảo vệ Mixed-Precision cho `DepthAnythingV2` và `StandaloneUFLDv2`: giữ `LayerNorm`, `Softmax`, `Reduce`, `Sqrt`, `Pow`, `Resize` ở `FP32` để triệt tiêu nguy cơ tràn số `FP16 > 65,504`.
   - Cổng kiểm định `Depth Numerical Parity Gate` (`0 NaN/Inf`, `MAE <= 0.04 m`, `P99 <= 0.15 m` so với PyTorch chuẩn) — tự động hạ cấp an toàn nếu không đạt.
2. Tích hợp đồng bộ vào Cell 1, Cell 3, Cell 4, Cell 7 và Cell 8 của `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md`:
   - Tự động kiểm tra/cài đặt `onnx`, `onnxruntime-gpu`, `tensorrt` an toàn trên Kaggle GPU (có fallback mượt nếu chạy Offline).
   - Lưu bộ 3 tệp `.onnx` vào `RUN_DIR/exported_onnx/`, ghi nhận `active_backends` trong `summary_metrics` & `run_manifest.json`, băm vào `SHA256SUMS.txt` và đóng gói vào `artifacts_master_{ACTIVE_CASE}.zip`.

## 2. Cổng Nghiệm Thu Bước 2
1. Chạy unit test `/KLTN-ADAS/scripts/unified_inference_backend.py` (kiểm tra khóa tên cache `.engine`, Letterbox thuần GPU/NumPy, `Depth Numerical Parity Gate` và fallback routing).
2. Kiểm thử cú pháp `ast.parse` 8/8 Cell và chạy thông suốt `DRY_RUN = True` cho đủ 4 kịch bản `CASE_1..CASE_4` (giữ nguyên `DRY_RUN = False`, `ACTIVE_CASE = "CASE_4"`).
3. Chạy `python scripts/offline_replay_benchmark.py --out-img=` xác nhận `UNIFIED MASTER ALL_PASS: True`.
4. Chạy `python scripts/audit_adas_rules.py` đạt mã thoát `0` (`PASS`).
