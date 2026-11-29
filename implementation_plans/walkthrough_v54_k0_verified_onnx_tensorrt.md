# Báo Cáo Nghiệm Thu & Phân Tích Thực Nghiệm (`walkthrough`) — Phiên Bản `v5.4`: Hiệu Chuẩn Kiến Trúc Tăng Tốc `ONNX + TensorRT / ORT` Từ Dữ Liệu Thực Đo `v5.2`, `v5.3` & `K0 Probe`

> **Tệp kế hoạch cặp đôi**:
> - `/KLTN-ADAS/implementation_plans/implementation_plan_v54_k0_verified_onnx_tensorrt.md`
> - `/KLTN-ADAS/implementation_plans/plan_v5.4_latency_rebuild_from_v5.2.md`
>
> **Các tệp mã nguồn & tài liệu đặc tả đã cập nhật**:
> - `/KLTN-ADAS/configs/adas_default_config.yaml`
> - `/KLTN-ADAS/scripts/unified_inference_backend.py`
> - `/KLTN-ADAS/scripts/kaggle_probe_k0.py`
> - `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` (khôi phục từ nền `v5.2` commit `64ce318`, cập nhật Cell 1, 3, 4, 5, 7)
> - `/KLTN-ADAS/reference/DAC_TA_KIEN_TRUC_TANG_TOC_ONNX_TENSORRT_DA_NEN_TANG.md` (bổ sung Mục 7 lưu trữ đầy đủ kết quả chẩn đoán `v5.2` → `v5.3` → `K0`)

---

## 1. Tổng Hợp Chẩn Đoán Gốc Rễ Từ Nhật Ký Thực Nghiệm `Pipeline_test_v5.3`

Đối chiếu trực tiếp nhật ký chạy trên GPU Tesla T4 giữa `Pipeline_test_v5.2` (`55.52 ms`, `18.01 FPS`, `4,782` lượt đối tượng) và `Pipeline_test_v5.3` (`214.99 ms`, `4.65 FPS`, `0` đối tượng) đã xác định chính xác 7 nguyên nhân kỹ thuật:

1. **Thay đổi API trên `TensorRT 11.5.0.63` (Dòng `14, 80, 92, 195` của log `v5.3`)**:
   - Lệnh `pip install tensorrt` không ghim phiên bản đã cài `TensorRT 11.5.0.63`, nơi NVIDIA gỡ bỏ hoàn toàn cơ chế kiểu yếu (`Builder.platform_has_fast_fp16` và `BuilderFlag.FP16`), khiến cả 3 mô hình trượt khỏi nhánh TensorRT sang `onnx_cuda`.
2. **Cờ `cudnn_conv_algo_search = "DEFAULT"` gây `Fallback mode` trên ONNX Runtime `1.32.0` (Dòng `96–525` của log `v5.3`)**:
   - Việc đặt `"DEFAULT"` toàn cục để tránh lỗi cuDNN 9 ở 2 nút tích chập kích thước lẻ (`44x148`) của `DepthAnythingV2` đã khiến `conv.cc:439` của ONNX Runtime đẩy toàn bộ `414` lượt khởi tạo toán tử `Conv` vào chế độ dự phòng chậm: `YOLOv10s` (103 lớp `Conv`) tăng từ `10.73 ms` lên `169.81 ms`; `StandaloneUFLDv2` (ResNet-18) tăng từ `13.13 ms` lên `22.26 ms`; riêng `DepthAnythingV2` (ViT-S chủ yếu là `MatMul`) vẫn giảm từ `24.30 ms` xuống `15.40 ms`.
3. **Thuộc tính `_end2end = False` bên trong tệp trọng số `best.pt` gây mất `100%` đối tượng (Dòng `68` của log `v5.3`)**:
   - Phân rã nhị phân pickle của `yolov10s_confirm_seed17/weights/best.pt` (`sha256: ec10d544...`) xác nhận lớp `23` là `v10Detect` (có đủ nhánh `one2one_cv2`, `one2one_cv3` và `max_det = 300`), nhưng thuộc tính lưu sẵn trong checkpoint là `_end2end = False`. Khi gọi `export()` mặc định, Ultralytics cắt bỏ nhánh `one2one` lúc `fuse()` và xuất nhánh `one2many` kích thước `(1, 14, 8400)` thay vì `(1, 300, 6)`. Bộ giải mã đọc sai chiều mà không có chốt chặn Fail-Fast.
4. **Độ chính xác hình học vạch làn trên ONNX được bảo toàn**:
   - So khớp `65,380` điểm vạch trong `raw_lanes_dict` trên 834 khung giữa `v5.2` và `v5.3` cho sai lệch hoành độ trung bình chỉ `0.063 px` (`P99 = 0.100 px`).
5. **Lỗ hổng ở Cổng kiểm chứng Parity và thiếu Cổng tốc độ**:
   - Chỉ có `Depth` được kiểm tra trên nhiễu ngẫu nhiên `randn`; không có kiểm tra trên khung KITTI thật cho `Det` và `Lane`, và không có cổng loại bỏ backend chạy chậm hơn PyTorch.
6. **Sai lệch cách đo VRAM (`55.42 MB` so với `1,317.31 MB`)**:
   - `torch.cuda.max_memory_allocated()` không ghi nhận vùng nhớ GPU do ONNX Runtime / TensorRT cấp phát riêng.
7. **Chi phí cài gói trực tuyến ở Cell 1 (`114.0 giây`) và dung lượng ONNX `FP32` lớn (`910 MB` tổng cộng, riêng UFLDv2 chiếm `786.97 MB`)**.

---

## 2. Kết Quả Thực Đo Từ Phiên Thăm Dò `K0` (`kaggle_probe_k0.log`)

Thực thi kịch bản `/KLTN-ADAS/scripts/kaggle_probe_k0.py` trên GPU Tesla T4 với **6 khung KITTI thực tế** (`0000_000000`, `0000_000030`, `0000_000037` có người đi xe đạp trong làn kích hoạt `FCW CAUTION`, `0001_000100`, `0001_000242`, `0002_000030`):

1. **Phân hệ 1 — `YOLOv10s` (`best.pt`)**:
   - Chuẩn `v5.2` (`YOLO.predict` FP32): `median = 8.885 ms` (`p95 = 10.055 ms`), tổng `66` hộp trên 6 khung, bắt `5` VRU tại `0000_000030`.
   - `one2one_640x640` (`end2end = True`, Mixed-FP16 `13.95 MB`, đầu ra `[1, 300, 6]`):
     - **TensorRT 11.5 (`STRONGLY_TYPED`)**: **`3.832 ms`** (`p95 = 4.603 ms`, VRAM `382.9 MB`), `Recall@IoU0.5 = 95.5%`, bắt chuẩn xe đạp trong làn ở `0000_000030` (`conf = 0.8354`).
     - **ORT-CUDA (`HEURISTIC`)**: **`5.791 ms`** (`p95 = 5.937 ms`), `0` cảnh báo `Fallback mode`.
   - `one2one_224x640` (`13.90 MB`): TensorRT đạt **`2.634 ms`** (`p95 = 2.649 ms`), ORT-CUDA đạt **`3.699 ms`**, `Recall@IoU0.5 = 97.0%`.
   - `one2many_nms_640x640` (`nms = True`): lỗi thực thi `Error Code 8` trên TensorRT 11.5 do nút NMS động → loại bỏ.
2. **Phân hệ 3 — `DepthAnythingV2 ViT-S` (`154x518`)**:
   - Chuẩn `v5.2` (`PyTorch AMP`): `median = 22.083 ms` (`p95 = 23.287 ms`).
   - `fp16_mixed_std` (`48.32 MB`) trên **ORT-CUDA (`HEURISTIC`)**: **`6.970 ms`** (`p95 = 7.057 ms`), **`MAE = 0.02058 m <= 0.04 m`**, **`P99 = 0.14062 m <= 0.15 m`**, `0 NaN` (**ĐẠT**, không còn lỗi cuDNN 9 tại kích thước `44x148`). Cùng tệp này trên TensorRT 11.5 bị `MAE = 0.20699 m` do tích lũy phép cộng `RefineNet` ở `FP16`.
   - `fp32` (`94.36 MB`) trên **TensorRT 11.5 (`STRONGLY_TYPED`)**: biên dịch trong `19 giây`, đạt **`11.147 ms`** (`p95 = 11.199 ms`), **`MAE = 0.02528 m <= 0.04 m`**, **`P99 = 0.13533 m <= 0.15 m`**, `0 NaN` (**ĐẠT**, đảm bảo tương thích trên NVIDIA Jetson thuần TensorRT).
3. **Phân hệ 2 — `StandaloneUFLDv2 ResNet-18` (`320x1600`)**:
   - Chuẩn `v5.2` (`PyTorch AMP` trên mô hình `FP32`): `median = 12.182 ms`, chiếm tới **`1,824.9 MB` VRAM** do ép kiểu ma trận `Linear(2048, 91224)` (`747 MB`) mỗi khung hình.
   - `UFLDv2DirectMixedFP16Wrapper` xuất trực tiếp tệp `.onnx` Mixed-FP16 chỉ còn **`393.51 MB` trong `6.45 giây`** (giảm `50%` dung lượng, giữ `LayerNorm(4000)` ở `FP32`).
   - Phát hiện tại dòng `605`: đưa ma trận `Gemm` `2048 x 91224` vào `trt.Builder` in-process làm treo/tràn RAM tiến trình C++. Đã bổ sung khóa bảo vệ `trt_max_gemm_out_dim = 32768` để định tuyến trực tiếp sang `ORT-CUDA (HEURISTIC)` / `DirectML` / `UFLDv2DirectMixedFP16Wrapper`.

---

## 3. Tóm Tắt Các Thay Đổi Đã Triển Khai Trong `v5.4` (Chuỗi `K1 → K5`)

1. **Khôi phục nền chuẩn `v5.2` (`64ce318`)**: Đưa toàn bộ `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` về đúng trạng thái sạch của `v5.2` trước khi áp dụng các bản sửa cục bộ ở Cell 1, 3, 4, 5, 7.
2. **Đồng bộ cấu hình trung tâm `/KLTN-ADAS/configs/adas_default_config.yaml` & Cell 1**: Bổ sung `trt_max_gemm_out_dim: 32768`, `ort_conv_algo_search: "HEURISTIC"`, `depth_parity_p99_thresh_m: 0.15`, `enable_speed_gate: true` và cơ chế ưu tiên cài đặt từ thư mục wheel offline nếu được gắn kèm trên Kaggle.
3. **Nâng cấp `/KLTN-ADAS/scripts/unified_inference_backend.py` & Cell 3**:
   - Bật tường minh `head.end2end = True` khi xuất `YOLOv10s`, kiểm tra cứng kích thước `[1, 300, 6]` và chuyển sang Mixed-FP16 (`13.95 MB`).
   - Hỗ trợ đồng thời TensorRT `8.x / 10.x` và `11.x` (`STRONGLY_TYPED`) với `Logger` dùng chung và luồng `torch.cuda.Stream` riêng cho `execute_async_v3()`.
   - Tích hợp `UFLDv2DirectMixedFP16Wrapper` (`393.51 MB`) + khóa bảo vệ `onnx_exceeds_trt_gemm_guard`.
   - Định tuyến `DepthAnythingV2` ưu tiên `onnx_cuda` Mixed-FP16 (`6.97 ms`, `MAE = 0.0206 m`) và dự phòng `tensorrt` trên tệp `FP32` tham chiếu (`11.15 ms`, `MAE = 0.0253 m`).
   - Thực thi **Cổng Parity trên 5 khung KITTI thật + Cổng tốc độ** cho cả 3 phân hệ.
4. **Gia cố Cell 4, Cell 5 & Cell 7**:
   - Làm nóng an toàn trong `warmup()` kèm `gc.collect()` trước Pha 1.
   - Đo `PEAK_VRAM_MB` thực tế toàn thiết bị qua `torch.cuda.mem_get_info(0)` và bổ sung cổng Fail-Fast dừng ngay bằng `RuntimeError` nếu toàn bộ chuỗi trả về `0` đối tượng bám vết.
   - Ghi nhận đầy đủ `subsystem_parity_gates` vào `run_manifest.json` (`master_integrated_v5.4_k0_verified_onnx_trt`).

---

## 4. Kết Quả Kiểm Chứng Cục Bộ Trước Khi Đẩy Lên Kaggle (`K6`)
- Kiểm thử đơn vị `/KLTN-ADAS/scripts/unified_inference_backend.py`: **PASS** (`shape_guard=True`, `parity={'mae_m': 0.015, 'p99_m': 0.015, 'has_nan': 0.0}`).
- Kiểm tra cú pháp `ast.parse` trên toàn bộ `8/8` Cell của `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md`: **8/8 PASS**.
- Kiểm chuẩn hồi quy hình học & động học 834 khung `/KLTN-ADAS/scripts/offline_replay_benchmark.py`: **`UNIFIED MASTER ALL_PASS: True`**.
- Kiểm toán quy tắc tĩnh `/KLTN-ADAS/scripts/audit_adas_rules.py`: thoát mã `0` (`PASS`).

---

## 5. Kết Quả Nghiệm Thu Thực Tế `K6` Trên Kaggle GPU Tesla T4 (`Pipeline_test_v5.4`)

- **Mã chạy & Phạm vi**: `master_case_4_20261129T073527Z`, `CASE_4`, `DRY_RUN = False`, đủ `834/834` khung KITTI (`0000 / 0001 / 0002`), thời gian Pha 1 toàn trình `22.93s`.
- **Độ trễ thời gian thực (`L1` — ĐẠT)**:
  - `mean_ai_latency_ms = 27.24 ms` (**`36.71 FPS`**), `p95_ai_latency_ms = 32.92 ms` (`816/834 = 97.8%` khung `<= 35.0 ms`; giảm `50.9%` so với `55.52 ms` của `v5.2`).
  - Phân rã Mean (`ms`): `Det = 3.46` (`tensorrt_fp16_mixed`), `ByT = 1.25` (max `3.21 ms` — đạt `L2`), `Dep = 6.79` (`onnx_cuda` Mixed-FP16), `TTC = 1.03`, `Lan = 8.74` (`pytorch_fp16` qua `UFLDv2DirectMixedFP16Wrapper` do Speed Gate tự động giữ nhánh `6.78 ms` nhanh hơn `10.40 ms` của ORT), `Fus = 6.37`.
- **Bảo toàn chất lượng nhận thức & độ ổn định liên khung (`P1–P3` — ĐẠT)**:
  - `P1` (Depth Parity trên 5 khung KITTI thật): `MAE = 0.02166 m <= 0.04 m`, `P99 = 0.14062 m <= 0.15 m`, `0 NaN`.
  - `P2` (FCW & nhận thức): **`fcw_by_seq = {'0000': 24}`** (`0` cảnh báo giả ở `Seq 0001` & `0002`, khớp tuyệt đối `24` khung của `v5.2`), `5,040` lượt đối tượng (`6.04/khung`), `|ΔZ|/frame` trung bình `1.137 m` (so với `1.097 m` của `v5.2`), `narrow_corridor_frames = 114` (so với `111`), `mean_abs_lateral_offset_m = 0.620 m` (so với `0.607 m`).
  - `P3` (Bộ 3 `.onnx` bàn giao sang Windows / Jetson): đủ 3 tệp Mixed-FP16 (`13.95 MB + 48.32 MB + 393.51 MB = 455.8 MB`), gói nén `artifacts_master_case_4.zip` nặng `447.71 MB` kèm `9` mã băm `SHA256SUMS.txt`.
- **Đo VRAM toàn thiết bị (`cudaMemGetInfo`)**: `1,736.9 MB` (đã phản ánh trung thực cả PyTorch + TensorRT + ORT CUDA Context).
- **Trạng thái**: Sẵn sàng chuyển sang **Bước 4** (đóng gói mô-đun ứng dụng ADAS thời gian thực trên Windows & NVIDIA Jetson theo `/KLTN-ADAS/reference/DAC_TA_UNG_DUNG_ADAS_WINDOWS_VA_NVIDIA_JETSON.md`).
