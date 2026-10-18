# IMPLEMENTATION PLAN: TỐI ƯU HÓA HIỆU CHUẨN ĐỘ SÂU & TTC DỰA TRÊN ĐỐI CHUẨN LIDAR 64 TIA (KITTI)

## 1. Bối Cảnh & Mục Tiêu Kỹ Thuật
- **Vấn đề cốt tử**: Mô hình Phân hệ 3 (Depth Anything V2 pre-trained Outdoor) khi kết hợp với Phân hệ 1 (YOLOv10s huấn luyện trên BDD100K) gặp hiện tượng lệch miền phân phối (Domain Gap) và lệch hộp bao (Bounding Box Alignment Error). Cự ly đo ở vùng xa (> 40m) có sai số MAE lên tới 1.84m so với Ground Truth LiDAR 64 tia (Velodyne HDL-64E). Khi vi phân qua Delta t = 0.1s, sai số vận tốc bị khuếch đại, gây ra 74 lần nhảy vọt TTC và khiến 41.4% khung hình bị gián đoạn thành N/A.
- **Mục tiêu**: Bổ sung trọn vẹn 3 giải pháp tối ưu hóa dựa trên thực nghiệm đối chuẩn 4.294 mẫu LiDAR 64 tia vào mã nguồn Notebook của Phân hệ 3 (Khang), bảo đảm hệ thống đo đạc cự ly chính xác, TTC biến thiên êm ái, đạt chuẩn an toàn ISO 15623 và triệt tiêu hoàn toàn hiện tượng chớp tắt N/A.

---

## 2. Chi Tiết 3 Giải Pháp Tối Ưu Hóa Bắt Buộc

### Giải pháp 1: Co ngót vùng trích xuất độ sâu ROI (Adaptive ROI Inset / Shrinkage)
- **Cơ chế**: Bounding Box 2D của YOLOv10s bao trùm cả bóng đổ gầm xe (mặt đường) và kính xe (phông nền trời).
- **Thuật toán**: Cắt lùi vào trong 20% mỗi cạnh ngang (x_min + 0.2*w đến x_max - 0.2*w) và lấy ở phần thân trên (y_min + 0.1*h đến y_max - 0.3*h).
- **Lấy mẫu**: Tính trung vị tensor GPU thuần (torch.median) trên vùng lõi vỏ kim loại xe, triệt tiêu 100% hiện tượng nhiễm bẩn độ sâu nền.

### Giải pháp 2: Hiệu chuẩn cự ly tuyến tính dựa trên tham số hồi quy LiDAR 64 tia
- **Cơ chế**: Từ 4.294 cặp mẫu đo đạc thực tế giữa Depth Anything V2 và LiDAR 64 tia, xác lập hàm hồi quy tuyến tính tối ưu:
  `Z_calib = alpha * Z_pred + beta`
- **Loại bỏ**: Chấm dứt hoàn toàn việc nhân các hệ số gán tay cảm tính cos(1.2 deg) = 0.984 (vốn làm tăng sai số từ 0.52m lên 0.66m).

### Giải pháp 3: Bộ lọc Kalman CV 1D với Ma trận Hiệp phương sai Đo lường R(z) Thích nghi theo LiDAR
- **Mô hình trạng thái**: Vector trạng thái x = [z, v]^T (cự ly mét và vận tốc tương đối m/s).
- **Ma trận chuyển trạng thái**: F = [[1, dt], [0, 1]] với dt = 0.1s.
- **Ma trận đo lường**: H = [[1, 0]].
- **Ma trận hiệp phương sai thích nghi R(z)**:
  + Khi z < 15m (vùng gần): Sai số LiDAR MAE = 0.23m -> R = (0.23)^2 = 0.05 (Kalman tin tưởng camera).
  + Khi 15m <= z <= 40m (vùng trung): Sai số LiDAR MAE = 0.52m -> R = (0.52)^2 = 0.27.
  + Khi z > 40m (vùng xa): Sai số LiDAR MAE = 1.84m -> R = (1.84)^2 = 3.39 (Kalman tin tưởng mô hình quán tính).
- **Cơ chế Bảo toàn Quán tính (Inertial State Latching / Coasting)**:
  + Khi vận tốc tương đối dao động quanh 0 hoặc mất tín hiệu tạm thời trong 1-3 khung hình, Kalman thực hiện bước Predict để duy trì TTC liên tục, loại bỏ triệt để hiện tượng gián đoạn N/A.
- **Ràng buộc gia tốc vật lý ô tô (Physical Clamping)**:
  + Giới hạn gia tốc tương đối |a| <= 6.0 m/s^2, triệt tiêu toàn bộ 74 lần nhảy vọt biên độ lớn (> 5s).
- **Làm trơn Optical Looming**:
  + Áp dụng bộ lọc trung bình trượt EMA trên diện tích BBox A(t) trước khi tính dA/dt.

---

## 3. Danh Mục Các Bước Thực Hiện (Work Breakdown Structure)

- [ ] **Task 1: Cập nhật Quy tắc Agent trong `.agents/AGENTS.md`**:
  + Bổ sung điều khoản bắt buộc về việc cấm tuyệt đối thẻ KaTeX trong văn bản chat (dùng 100% ký tự Unicode).
  + Ghi nhận cơ chế chuẩn hóa đối chuẩn LiDAR 64 tia làm căn cứ kỹ thuật bất biến cho Phân hệ 3.
- [ ] **Task 2: Tính toán chính xác cặp tham số hồi quy alpha và beta từ 4.294 mẫu LiDAR**:
  + Chạy script tính hồi quy tuyến tính bình phương tối thiểu (OLS / RANSAC) giữa Z_pred_raw và Z_GT_LiDAR trên file benchmark.
  + Khóa cặp giá trị alpha, beta chính thức.
- [ ] **Task 3: Cập nhật mã nguồn Cell 7 trong `reference_khang/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_KHANG.md`**:
  + Cài đặt class `AdaptiveKalmanCVFilter` cho từng `track_id` tích hợp R(z) thích nghi theo LiDAR.
  + Cài đặt cơ chế co ngót ROI (Adaptive ROI Inset) trong `ActiveDepthTTCAdapter`.
  + Tích hợp công thức hiệu chuẩn `Z_calib = alpha * Z_raw + beta`.
  + Tích hợp cơ chế Latching quán tính và EMA diện tích BBox cho Optical Looming.
  + Bảo đảm giữ vững kiến trúc Decoupled: Pha 1 thuần GPU và Pha 2 Render HUD.
- [ ] **Task 4: Chạy kiểm thử giả lập (Validation Test)**:
  + Chạy script kiểm tra cú pháp và logic trên 834 khung hình để đo lường độ mượt mà của TTC mới.
  + Đo lường tỷ lệ giảm số lượng frames N/A và số lần nhảy vọt.
- [ ] **Task 5: Cập nhật tài liệu đối chứng và hướng dẫn người dùng thực thi**:
  + Ghi nhận phương pháp hiệu chuẩn và kết quả đối chứng vào tài liệu nghiên cứu.
  + Cung cấp hướng dẫn cập nhật Notebook trên Kaggle.
