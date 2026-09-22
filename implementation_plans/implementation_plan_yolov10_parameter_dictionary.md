# Implementation Plan: Từ điển Tham số Toàn diện và Phân tích Cơ chế Hoạt động YOLOv10 ADAS (TR-04 ──► TR-08)

## 1. Mục tiêu và Bối cảnh
- Xây dựng tài liệu phân tích chuyên sâu, chi tiết 100% toàn bộ các tham số thiết lập trước khi train, tham số cấu trúc nội tại, tham số hoạt động bám vết và các chỉ số kết quả thực tế trong `results.csv` cũng như `pareto_screening_report.csv`.
- Bổ sung các ví dụ thực tiễn sinh động, dễ hiểu, gắn liền trực tiếp với bài toán an toàn giao thông ADAS (Phanh khẩn cấp AEB, Cảnh báo va chạm FCW, Nhận diện người đi bộ ban đêm, Ràng buộc phần cứng nhúng Jetson / Laptop RTX 4060).
- Sử dụng số liệu thực tế đo đạc chính xác từ các thư mục kết quả trên Google Drive (`yolov10n_screening`, `yolov10s_screening`, `yolov10m_screening`, `benchmark_yolov10*` và `pareto_screening_report.csv`).

## 2. Cấu trúc Tài liệu Chi tiết
- **Phần 1: Toàn bộ Tham số Cấu hình Huấn luyện & Hoạt động (Hyperparameters & Operational Config)**: Tối ưu hóa, Lịch trình học, Tăng cường dữ liệu (Augmentation), Trọng số hàm Loss, và Ràng buộc tài nguyên.
- **Phần 2: Toàn bộ Tham số Đặc tính Kiến trúc Mô hình (Model Architecture & Capacity)**: Hệ số kênh/lớp, Dual Label Assignment (NMS-free), FLOPs, VRAM, và vai trò 3 Pipeline ADAS.
- **Phần 3: Toàn bộ Tham số Kết quả Huấn luyện (`results.csv`) & Đánh giá Sàng lọc (`pareto_screening_report.csv`)**: 20 cột chỉ số epoch, các độ đo an toàn (Precision vs Recall vs mAP), độ trễ phân rã (Latency Breakdown) và Phân tích Pareto.

## 3. Kế hoạch Kiểm tra
- Đối chiếu 100% số liệu thực nghiệm từ file `args.yaml`, `results.csv`, `pareto_screening_report.csv` thực tế.
- Trình bày mạch lạc, thuần khoa học, không phỏng đoán, có ví dụ minh họa trực quan.
