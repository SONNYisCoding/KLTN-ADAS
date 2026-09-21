# Walkthrough: Hoàn thiện Báo cáo Đánh giá Tính Khả thi Compute-Limited theo Quy chuẩn Khoa học (1 Tài khoản Kaggle)

## 1. Tóm tắt Nội dung Điều chỉnh
- **Chuẩn hóa đường dẫn**: Rà soát và chuyển đổi toàn bộ các đường dẫn có thư mục tiếng Việt sang định dạng Unicode trực tiếp với dấu gạch chéo xuôi (`file:///e:/KLTN-ADAS/Phân chia/Triết/...`), loại bỏ hoàn toàn các ký tự mã hóa URL (`%C3%A2`, `%20`, `%E1%BA%BF`).
- **Chuẩn hóa văn phong học thuật**: Loại bỏ toàn bộ các biểu tượng cảm xúc (emojis) và phong cách viết AI; giữ văn phong báo cáo nghiên cứu kỹ thuật chuẩn mực.
- **Tính toán trên 01 tài khoản Kaggle tiêu chuẩn (30h GPU/tuần)**:
  - Phân hóa tốc độ thực tế theo từng bộ siêu tham số:
    - Screening (patience = 10, seed = 17, 50 epochs): YOLOv10n (12.12 phút/epoch -> 10.1h), YOLOv10s (20.78 phút/epoch -> 17.3h), YOLOv10m (34.50 phút/epoch -> 28.8h).
    - Confirmation (patience = 15, 100 epochs, 3 seeds): YOLOv10n (16.21 - 17.52 phút/epoch -> 84.7h cho 3 seeds), YOLOv10s (29.70 - 32.52 phút/epoch -> 155.5h cho 3 seeds).
  - Tổng thời gian Confirmation TR-09: **240.2 giờ GPU** -> Cần **8.01 tuần (~56 ngày)** hạn ngạch liên tục.
  - Tổng thời gian toàn bộ ma trận (296.4 giờ GPU) -> Cần **9.88 tuần (~69 ngày)**, vượt quá **430%** giới hạn thời gian 16 ngày của đề tài.
- **Cập nhật Mục 6 thành "KẾT LUẬN VÀ ĐỀ XUẤT"**:
  - *Mục 3 (Phương án cơ sở an toàn)*: Đề xuất sử dụng trọng số Screening 50 epochs của YOLOv10s (mAP50 = 52.87%, 5.1 ms) làm đối chứng trung tâm bàn giao đúng hạn cho TR-11.
  - *Mục 4 (Phương án tối ưu thay thế có điều kiện)*: Đề xuất phương án tập trung huấn luyện duy nhất mô hình tốt nhất YOLOv10s (seed = 17, epochs = 100, patience = 15, 49.5 giờ GPU) để thay thế nếu hoàn thành trước thời hạn bàn giao (deadline).

## 2. Tệp Tin Cập Nhật
- [`reference/BAO_CAO_DANH_GIA_TINH_KHA_THI_COMPUTE_LIMITED_TR09.md`](file:///e:/KLTN-ADAS/reference/BAO_CAO_DANH_GIA_TINH_KHA_THI_COMPUTE_LIMITED_TR09.md)
