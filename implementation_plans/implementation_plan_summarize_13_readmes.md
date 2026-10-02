# Implementation Plan: Tổng hợp Hướng dẫn, Yêu cầu và Quy định trong 13 file README.md thuộc Phân chia

## 1. Mục tiêu
- Xây dựng tài liệu cẩm nang tổng hợp chi tiết toàn bộ các hướng dẫn, yêu cầu, quy định kỹ thuật và giao thức thực nghiệm được quy định trong 13 tệp `README.md` và tệp `integration_pipeline_selection_protocol.md` tại `e:\KLTN-ADAS\Phân chia`.
- Hệ thống hóa các quy định bất biến: bảo vệ contracts, cấu hình Conda tách biệt, cấm commit checkpoints vào repo, cơ chế prediction interface, và giao thức ghép 45 tổ hợp offline.

## 2. Các bước thực hiện
- [x] Rà soát và đọc toàn bộ 13 tệp `README.md` và `integration_pipeline_selection_protocol.md` trong `Phân chia/`.
- [x] Trích xuất các quy tắc chung, các quy tắc theo từng track (Triết, Quân, Khang).
- [x] Làm rõ cơ chế tháo gỡ trạng thái `blocked` để chuyển từ smoke mode sang thực nghiệm thật.
- [x] Viết tài liệu tổng hợp: `reference/TONG_HOP_QUY_DINH_HUONG_DAN_13_FILE_README_PHAN_CHIA.md`.
- [x] Tạo walkthrough xác nhận hoàn thành theo quy định workspace.
