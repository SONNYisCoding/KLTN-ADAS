# Walkthrough: Hoàn thiện Báo cáo Đánh giá Tính Khả thi Compute-Limited theo Quy chuẩn Khoa học (1 Tài khoản Kaggle)

## 1. Tóm tắt Nội dung Điều chỉnh
- **Chuẩn hóa văn phong**: Chuyển toàn bộ văn phong sang phong cách học thuật, khách quan, chính xác theo cấu trúc báo cáo nghiên cứu khoa học; loại bỏ hoàn toàn các ký tự cảm xúc (emojis) và các cách hành văn dạng AI.
- **Tính toán trên 1 tài khoản Kaggle tiêu chuẩn**:
  - Hạn ngạch định mức: **30 giờ GPU Tesla T4 / tuần**.
  - Giai đoạn Xác nhận TR-09 (164.4 giờ GPU) đòi hỏi **5.48 tuần (~38 ngày)** hạn ngạch liên tục.
  - Toàn bộ ma trận nghiên cứu (220.6 giờ GPU) đòi hỏi **7.35 tuần (~51 ngày)** hạn ngạch liên tục.
  - So sánh với thời hạn phân bổ cho phân hệ Detection (16 ngày), nhu cầu tính toán vượt quá **320%** giới hạn cho phép của đề tài.
- **Chứng minh tính bất khả thi về mặt kỹ thuật**:
  - Giới hạn 12h session timeout của Kaggle so với thời gian 1 run (YOLOv10n: 20.2h, YOLOv10s: 34.6h).
  - Khó khăn trong việc đảm bảo tính toàn vẹn của chu kỳ `patience = 15` và Learning Rate Scheduler khi bị cưỡng bức phân mảnh.
- **Dẫn chứng điều khoản `compute-limited`**:
  - Căn cứ quy chuẩn tại `Phân chia/Triết/README.md` (Mục 4, Dòng 83) và `excel_preview.txt` (Hàng R30).

## 2. Tệp Tin Cập Nhật
- [`reference/BAO_CAO_DANH_GIA_TINH_KHA_THI_COMPUTE_LIMITED_TR09.md`](file:///e:/KLTN-ADAS/reference/BAO_CAO_DANH_GIA_TINH_KHA_THI_COMPUTE_LIMITED_TR09.md)
