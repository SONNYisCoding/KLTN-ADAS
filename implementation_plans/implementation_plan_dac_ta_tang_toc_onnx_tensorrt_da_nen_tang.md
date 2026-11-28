# Kế Hoạch Thực Hiện — Xây Dựng Tài Liệu Đặc Tả Kiến Trúc Tăng Tốc Suy Luận ONNX + TensorRT Đa Nền Tảng (`<= 35 ms`) & Luồng Camera Live

## 1. Mục Tiêu Nhiệm Vụ
Soạn thảo tài liệu đặc tả kỹ thuật chi tiết tại `/KLTN-ADAS/reference/DAC_TA_KIEN_TRUC_TANG_TOC_ONNX_TENSORRT_DA_NEN_TANG.md` làm cơ sở thiết kế chuẩn trước khi triển khai tuần tự việc tối ưu tốc độ GPU (`<= 35.0 ms` / `>= 30 FPS` trên Kaggle Tesla T4) và tái sử dụng trực tiếp cho ứng dụng ADAS chạy Camera Live trên Windows và NVIDIA Jetson.

## 2. Cấu Trúc Nội Dung Đặc Tả
1. **Phân tích hiện trạng thực đo từ `Pipeline_test_v5.1` trên Tesla T4**: Bóc tách độ trễ 6 thành phần (`53.202 ms`), xác định 3 nguyên nhân gốc rễ gây chậm GPU và thiết lập bảng ngân sách độ trễ mục tiêu (`~26.0–31.0 ms`).
2. **Kiến trúc `Write-Once ONNX + Auto-Backend Runtime`**: Chuẩn hóa trung gian `.onnx` độc lập phần cứng kết hợp tầng nạp tự động theo thứ tự ưu tiên (`TensorRT Engine -> ONNX Runtime CUDA -> ONNX Runtime DirectML -> Pure FP16 PyTorch`).
3. **Đặc tả bảo toàn chất lượng cho từng mô hình**:
   - `YOLOv10s` (nhánh `one2one` không NMS + `StandaloneByteTracker` Pareto `0.30`).
   - `DepthAnythingV2 Metric ViT-S` (chế độ Mixed-Precision `FP16 + FP32` cho `LayerNorm / Softmax` chống tràn số `FP16 > 65504`, kèm cổng kiểm chứng sai số cự ly).
   - `StandaloneUFLDv2 ResNet-18` (91,224 logits tĩnh + hệ 5 làn Clothoid `v5.1`).
   - Chiến lược thực thi **1 CUDA Stream tuần tự + Chồng lấn CPU–GPU (`ByteTrack` song song với `Depth + Lane`)** chống tranh chấp SM.
4. **Thiết kế chuyên biệt cho Camera Live trên Windows & NVIDIA Jetson**: Giải quyết tỷ lệ khung hình `16:9` (`Active Driving ROI Band`), kiến trúc 3 luồng `Latest-Frame-Only` không trễ bộ đệm, khởi tạo `.engine` lần đầu và quản lý bộ nhớ/nhiệt độ đường dài.
5. **Mở rộng cấu hình `adas_config.yaml`** (khối `inference_acceleration`) và **Lộ trình triển khai tuần tự 4 bước kèm hệ cổng nghiệm thu (`L1–L3`, `P1–P3`, `H1–H5`, `G1–G6`)**.

## 3. Kiểm Chứng Tuân Thủ Quy Tắc
- Tuân thủ đường dẫn khả chuyển `/KLTN-ADAS/...`, văn phong học thuật trung lập, không tên riêng cá nhân.
- Chạy `python scripts/audit_adas_rules.py` xác nhận thoát mã `0` (`PASS`).
