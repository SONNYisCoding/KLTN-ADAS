# Implementation Plan: Thiết kế Trang Minh chứng Bài báo, Model Weights & Dataset Chuẩn xác (KLTN-ADAS)

## 1. Mục tiêu & Bối cảnh
- Thiết lập một trang HTML độc lập `reference/adas_sources_verification.html` hiển thị toàn bộ hồ sơ minh chứng khoa học (Paper / Conference / DOI) và kỹ thuật (Official GitHub / Checkpoints / Dataset Portal) được kiểm chứng 100%.
- Cập nhật Slide 7 và Slide 8 trong cả 2 bản trình chiếu (`adas_review_1_presentation.html` và `adas_review_1_presentation_en.html`): Mỗi phân hệ gom lại thành 1 thẻ duy nhất `🔗 Link connect source` với cơ chế Deep-linking neo trực tiếp `#anchor` đến hàng tương ứng.
- Đính chính toàn bộ các link lỗi/sai tên tài khoản (`cf99` ➔ `cfzd/Ultra-Fast-Lane-Detection-v2`, `bdd-data.berkeley.edu`, `DepthAnything/Depth-Anything-V2`).

## 2. Kế hoạch triển khai chi tiết
1. **Khởi tạo trang `reference/adas_sources_verification.html`**:
   - Giao diện Dark theme hiện đại, đồng bộ màu neon và typography với bộ slide.
   - Bảng 5 cột: Phân hệ/Thành viên, Đối tượng (Model/Dataset), Đơn vị/Tác giả & Năm, Bài báo/Tiêu chuẩn (kèm link học thuật), Link Model Weights/Dataset Repository.
   - Cung cấp neo deep link (`#quan-ufldv2`, `#triet-yolov10`, `#khang-depth`, etc.) kèm hiệu ứng CSS `:target` pulse animation.
   - Nút điều hướng nhanh quay lại slide tiếng Việt và tiếng Anh.
2. **Cập nhật Slide 7 & Slide 8 trong bộ slide**:
   - File tiếng Việt: `adas_review_1_presentation.html`.
   - File tiếng Anh: `adas_review_1_presentation_en.html`.
   - Chuyển đổi các badge rời rạc thành 1 badge duy nhất `🔗 Link connect source ↗` cho từng người/nhánh.
3. **Kiểm tra và Xác minh**:
   - Kiểm tra liên kết local, target tab mới (`target="_blank"`), và tính toàn vẹn cú pháp HTML.
