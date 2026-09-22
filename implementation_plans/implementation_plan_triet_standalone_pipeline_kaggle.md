# Implementation Plan: Hướng dẫn Triết Chạy Test Độc lập IntegratedPipeline trên Kaggle (Step-by-Step from Zero to Video Output)

Tài liệu thiết kế chi tiết các bước triển khai độc lập dành riêng cho Triết để chạy kiểm thử `IntegratedPipeline` với mô hình thật `YOLOv10s + ByteTrack` kết hợp Mock Adapters trên môi trường Kaggle GPU Tesla T4.

## User Review Required
- Không có rủi ro phá vỡ code; bổ sung tài liệu hướng dẫn từng bước chi tiết vào `PHAN_TICH_CHAY_PIPELINE_INTEGRATION_KAGGLE.md`.

## Proposed Changes

### Reference Documentation
#### [MODIFY] [PHAN_TICH_CHAY_PIPELINE_INTEGRATION_KAGGLE.md](file:///e:/KLTN-ADAS/reference/PHAN_TICH_CHAY_PIPELINE_INTEGRATION_KAGGLE.md)
- Thêm Mục 5: "HƯỚNG DẪN STEP-BY-STEP DÀNH CHO TRIẾT: CHẠY TEST ĐỘC LẬP PIPELINE TRÊN KAGGLE TỪ ZERO ĐẾN XUẤT VIDEO DEMO".
- Bao gồm đầy đủ 7 bước:
  1. Chuẩn bị môi trường, dataset Kaggle, file trọng số `yolov10s_best.pt` và video test.
  2. Tạo các Mock Adapters (`MockLaneAdapter`, `MockDepthTTCAdapter`) tuân thủ `FrameRecord contract v1.0`.
  3. Khởi tạo `UltralyticsDetectorAdapter` (mô hình thật của Triết).
  4. Nạp vào `IntegratedPipeline` và chạy vòng lặp xử lý video replay.
  5. Đánh giá độ đo hiệu năng bằng `compute_run_metrics()` (`metrics.py`).
  6. Xuất trọn bộ file nghiệm thu (`frames.jsonl`, `summary.json`, `frames.csv`).
  7. Render video demo hoàn chỉnh có đầy đủ HUD vạch làn, hộp bao BBox, Track ID, khoảng cách mét, Inset Depth Map và cảnh báo FCW nhấp nháy 3 cấp độ.

## Verification Plan
- Kiểm tra tính logic và hoàn chỉnh của mã Python mẫu.
- Đảm bảo các import và phương thức khớp 100% với `src/adas_baselines/`.
