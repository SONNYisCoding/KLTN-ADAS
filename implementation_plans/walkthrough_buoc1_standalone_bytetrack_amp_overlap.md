# Báo Cáo Kết Quả (Walkthrough) — Bước 1: `StandaloneByteTracker` Chuẩn Pareto `0.30`, Gỡ Xung Đột AMP, Tải Ảnh GPU 1 Lần & Chồng Lấn CPU–GPU

## 1. Tóm Tắt Triển Khai Bước 1
Đã hoàn tất triển khai trọn vẹn Bước 1 theo đúng đặc tả tại `/KLTN-ADAS/reference/DAC_TA_KIEN_TRUC_TANG_TOC_ONNX_TENSORRT_DA_NEN_TANG.md`:

1. **`StandaloneByteTracker` chuẩn Pareto `0.30` thuần NumPy**:
   - Xây dựng mô-đun tái sử dụng đa nền tảng tại `/KLTN-ADAS/scripts/standalone_bytetrack.py` (ghép cặp 2 tầng `track_high_thresh = 0.50`, `track_low_thresh = 0.30`, `new_track_thresh = 0.60`, `match_thresh = 0.80`, `track_buffer = 30`, `fuse_score = True`, Kalman 8 trạng thái, không phụ thuộc `ultralytics`/`torch`).
   - Đồng bộ trực tiếp vào Cell 3 của `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` và tách `DetectionTrackingAdapter` thành 2 phương thức độc lập `detect_gpu()` (bỏ cờ `half=True` thừa gây overhead trên ảnh NumPy BGR) và `track_cpu()`.
2. **Gỡ xung đột ép kiểu kép `.half() + amp_autocast` & Tải ảnh GPU 1 lần duy nhất (`Single GPU Upload`)**:
   - Trong `DepthTTCAdapter` và `LaneDetectionAdapter` (Cell 3): giữ trọng số mô hình ở `FP32` và dùng `torch.inference_mode() + amp_autocast(enabled=use_fp16)` để các lớp `Conv2d / Linear` chạy trên Tensor Core `FP16` còn các lớp `LayerNorm / Softmax` chạy tự nhiên ở `FP32` (triệt tiêu kernel cast thừa và ngăn tràn số `FP16 > 65,504` trên ViT-S).
   - Hỗ trợ tái sử dụng tensor ảnh GPU dùng chung `t_bgr_gpu` (tải từ CPU lên GPU đúng 1 lần duy nhất mỗi khung) và hỗ trợ cắt dải `Active Driving ROI Band` (`depth_top_crop_y_px : hood_cutoff_y_px`).
3. **Lịch biểu 1 CUDA Stream tuần tự + Chồng lấn CPU–GPU & Warmup 10 vòng toàn tuyến**:
   - Trong `MasterIntegratedPipeline` (Cell 4): gỡ bỏ 2 CUDA Stream tranh chấp SM trên Tesla T4; đẩy `DepthAnythingV2` và `StandaloneUFLDv2` tuần tự trên 1 CUDA Stream và chạy chồng lấn `StandaloneByteTracker.update()` trên CPU song song với GPU trước khi `synchronize()`.
   - Nâng `pipeline.warmup()` lên `10` vòng toàn tuyến (đi qua cả 3 mô hình GPU + `StandaloneByteTracker` + `ObjectMaskedRoadGeometryAnalyzer` + `ClothoidDepthVOEngine` rồi `reset_sequence_state()`) nhằm khử gai trễ khung đầu tiên.
4. **Đồng bộ khối cấu hình thứ 6 `inference_acceleration`**:
   - Cập nhật đồng nhất tại `/KLTN-ADAS/configs/adas_default_config.yaml`, `/KLTN-ADAS/scripts/adas_config_hud.py` và Cell 1 (tương thích ngược 100%).

## 2. Kết Quả Kiểm Chứng Bước 1
- **Kiểm thử đơn vị `StandaloneByteTracker`**: Giữ nguyên `ID = 1` xuyên suốt vùng sụt tin cậy (`conf = 0.35`) và che khuất hoàn toàn 2 khung, `reset()` sạch ID (`0.338 ms/khung`).
- **Kiểm chuẩn `StandaloneByteTracker` trên 834 khung hình thực tế KITTI (`0000`, `0001`, `0002`)**: Độ trễ trung bình `1.493 ms`, P95 `3.228 ms`, cực đại `7.172 ms` (không còn gai `217.56 ms`), tổng `4,208` lượt bám vết (`0000: 29 IDs`, `0001: 101 IDs`, `0002: 23 IDs`).
- **Kiểm thử cú pháp & `DRY_RUN = True` toàn bộ 8 Cell cho 4 kịch bản (`CASE_1..CASE_4`)**: `AST PASS` 8/8 Cell, `DRY_RUN PASS` đủ cả 4 kịch bản, giữ nguyên `DRY_RUN = False` và `ACTIVE_CASE = "CASE_4"`.
- **Kiểm chứng chống hồi quy 834 khung (`offline_replay_benchmark.py`) & Kiểm toán tĩnh (`audit_adas_rules.py`)**: Giữ vững `UNIFIED MASTER ALL_PASS: True` và `audit_adas_rules.py` thoát mã `0` (`PASS`).
