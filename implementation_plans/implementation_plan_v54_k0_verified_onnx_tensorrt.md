# Kế Hoạch Triển Khai (`implementation_plan`) — Phiên Bản `v5.4`: Khôi Phục & Hiệu Chuẩn Tầng Tăng Tốc `ONNX + TensorRT / ORT` Dựa Trên Thực Nghiệm `K0`

> **Tài liệu định hướng liên kết**:
> - `/KLTN-ADAS/reference/DAC_TA_KIEN_TRUC_TANG_TOC_ONNX_TENSORRT_DA_NEN_TANG.md` (Mục 1–7)
> - `/KLTN-ADAS/reference/DAC_TA_UNG_DUNG_ADAS_WINDOWS_VA_NVIDIA_JETSON.md`
> - Nền mã nguồn khôi phục: commit `64ce318` (`Pipeline_test_v5.2` notebook trùng khớp 100% — `0` dòng sai khác).

## 1. Mục Tiêu Cần Đạt
1. Bảo toàn định hướng kiến trúc **Write-Once ONNX + Auto-Backend Runtime** dùng chung cho nghiệm thu trên Kaggle GPU Tesla T4 và đóng gói ứng dụng trực tiếp trên Windows / NVIDIA Jetson.
2. Khắc phục triệt để toàn bộ 7 nguyên nhân gây suy giảm hiệu năng và mất đối tượng ở `Pipeline_test_v5.3` dựa trên số liệu thực đo từ `kaggle_probe_k0.log`.
3. Đưa tổng độ trễ AI toàn trình trên Tesla T4 xuống dưới ngưỡng `<= 35.0 ms` (`>= 30 FPS`), giữ VRAM toàn tiến trình dưới `1,500 MB`, và duy trì `UNIFIED MASTER ALL_PASS == True` trên 834 khung hình KITTI.

## 2. Các Hạng Mục Triển Khai Đã Chốt Từ `kaggle_probe_k0.log`
- **K1**: Khôi phục `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` về đúng commit `64ce318`.
- **K2**: Chuẩn hóa trình xuất bộ 3 tệp `.onnx` Mixed-FP16 kiểu mạnh (`yolov10s_custom_640.onnx` `13.95 MB` với `end2end=True` cố định `[1, 300, 6]`; `depth_anything_v2_vits_154x518.onnx` `48.32 MB` kèm bản `FP32` cache cho TensorRT thuần; `ufldv2_culane_r18_320x1600.onnx` `393.51 MB` qua `UFLDv2DirectMixedFP16Wrapper`).
- **K3**: Nâng cấp `/KLTN-ADAS/scripts/unified_inference_backend.py` và Cell 3 hỗ trợ TensorRT `11.x` (`STRONGLY_TYPED` + luồng CUDA riêng), ORT-CUDA `cudnn_conv_algo_search = "HEURISTIC"`, khóa bảo vệ `trt_max_gemm_out_dim = 32768`, và hệ cổng kép (Parity Gate trên 5 khung KITTI thật + Speed Gate) cho cả 3 phân hệ.
- **K4**: Cập nhật Cell 5 và Cell 7 đo VRAM thực toàn thiết bị qua `torch.cuda.mem_get_info(0)`, bổ sung cổng Fail-Fast nhận thức rỗng và ghi `subsystem_parity_gates` vào `run_manifest.json`.
- **K5**: Lưu trữ toàn bộ phân tích thực nghiệm vào Mục 7 của `/KLTN-ADAS/reference/DAC_TA_KIEN_TRUC_TANG_TOC_ONNX_TENSORRT_DA_NEN_TANG.md` và báo cáo nghiệm thu tương ứng.
