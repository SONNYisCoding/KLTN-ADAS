# Implementation Plan: Thiết kế Trang Minh chứng Baseline Benchmark & Cập nhật Slide 06 (KLTN-ADAS)

## 1. Mục tiêu & Bối cảnh
- Thiết lập một trang HTML độc lập [adas_baseline_verification.html](file:///e:/KLTN-ADAS/reference/adas_baseline_verification.html) chuyên biệt hiển thị toàn bộ hồ sơ minh chứng khoa học, bài báo gốc, kết quả công bố và điểm nghẽn lý thuyết của 6 mô hình Baseline đối chứng (thuộc 3 phân hệ).
- Cập nhật Slide 06 trong cả 2 bản trình chiếu ([adas_review_1_presentation.html](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation.html) và [adas_review_1_presentation_en.html](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation_en.html)) với badge `🔗 Link connect source ↗` cho từng người/nhánh.
- Không gắn nút chuyển chéo giữa 2 trang tài liệu theo đúng chỉ đạo của người dùng.

## 2. Kế hoạch triển khai chi tiết
1. **Khởi tạo trang `reference/adas_baseline_verification.html`**:
   - Giao diện Dark UI hiện đại, chuẩn Full English.
   - Bảng 5 cột: Subsystem / Member, Baseline Model / Technique, Scientific Reference & Venue, Published Performance Benchmark, Critical Bottlenecks & Scientific Rationale.
   - Đầy đủ 6 Baseline: Canny-Hough, SCNN, YOLOv8s, YOLOv10n, StereoSGBM, Depth Anything V1.
   - Hỗ trợ deep-linking anchors (`#quan-baseline`, `#triet-baseline`, `#khang-baseline`) kèm hiệu ứng highlight.
2. **Cập nhật Slide 06 trong 2 bản slide**:
   - Thêm badge `🔗 Link connect source ↗` vào 3 card phân hệ.
