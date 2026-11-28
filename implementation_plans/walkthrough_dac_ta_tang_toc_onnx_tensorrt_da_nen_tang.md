# Báo Cáo Kết Quả (Walkthrough) — Tài Liệu Đặc Tả Kiến Trúc Tăng Tốc Suy Luận ONNX + TensorRT Đa Nền Tảng (`<= 35 ms`) & Camera Live

## 1. Tóm Tắt Kết Quả Thực Hiện
Đã xây dựng hoàn chỉnh tài liệu đặc tả kỹ thuật chi tiết tại `/KLTN-ADAS/reference/DAC_TA_KIEN_TRUC_TANG_TOC_ONNX_TENSORRT_DA_NEN_TANG.md` nhằm chuẩn hóa toàn bộ thiết kế trước khi bắt tay vào triển khai tuần tự.

## 2. Các Nội Dung Trọng Tâm Đã Đặc Tả
1. **Chẩn đoán định lượng từ dữ liệu chạy thật `Pipeline_test_v5.1` trên Tesla T4**: Phân tích bảng độ trễ thực đo (`53.202 ms`) và xác lập bảng ngân sách mục tiêu (`24.5–30.4 ms` trên Tesla T4, `13.0–19.0 ms` trên RTX 3060/4060, `28.5–34.8 ms` trên Jetson Orin).
2. **Kiến trúc `Write-Once ONNX + Auto-Backend Runtime`**: Xuất 1 lần 3 mô hình `.onnx` (`opset = 17`) di động đa nền tảng kết hợp bộ định tuyến hậu cần 4 mức ưu tiên (`TensorRT -> ONNX CUDA -> ONNX DirectML -> PyTorch FP16`) và quy tắc khóa tên cache `.engine` gắn kèm kiến trúc SM + kích thước + mã băm `SHA-256`.
3. **Cơ chế bảo toàn 100% chất lượng và tính năng ưu việt của 3 mô hình**:
   - Bảo toàn nhánh `one2one` không NMS của `YOLOv10s` và tách độc lập `StandaloneByteTracker` Pareto `0.30`.
   - Bảo vệ khối Self-Attention DINOv2 của `DepthAnythingV2` bằng chế độ Mixed-Precision (`LayerNorm / Softmax / Resize` giữ ở `FP32`) kèm cổng kiểm chứng `Depth Numerical Parity Gate` (`MAE <= 0.04 m`, `0 NaN`).
   - Lịch biểu **1 CUDA Stream tuần tự + tải ảnh lên GPU 1 lần duy nhất + chồng lấn `ByteTrack` (CPU) song song với `Depth + Lane` (GPU)** để triệt tiêu tranh chấp SM trên Tesla T4 và Jetson.
4. **Thiết kế luồng Camera Live trên Windows & NVIDIA Jetson**: Cơ chế cắt dải `Active Driving ROI Band` cho khung hình `16:9`, kiến trúc 3 luồng `Latest-Frame-Only` chống trễ bộ đệm camera và quy trình `10` vòng làm nóng toàn tuyến khử gai khung đầu.
5. **Mở rộng cấu hình `adas_config.yaml`** (khối thứ 6 `inference_acceleration`) và **Lộ trình triển khai tuần tự 4 bước** kèm hệ cổng nghiệm thu định lượng (`L1–L3`, `P1–P3`, `H1–H5`, `G1–G6`).

## 3. Kiểm Chứng Quy Tắc
- Toàn bộ tài liệu tuân thủ đường dẫn khả chuyển `/KLTN-ADAS/...`, không chứa tên riêng cá nhân và vượt qua kiểm toán tĩnh `python scripts/audit_adas_rules.py` với mã thoát `0` (`PASS`).
