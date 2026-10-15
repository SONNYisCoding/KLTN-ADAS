# Kế Hoạch Triển Khai: Thiết Kế Module Đối Chuẩn Định Lượng Toàn Diện (KITTI Quantitative Benchmarking Engine)

---

## 1. Mục Tiêu & Bối Cảnh
- **Bối cảnh**:
  - Hệ thống thực nghiệm hiện tại đã có khả năng chạy Replay trên chuỗi video KITTI Tracking (834 khung hình cơ bản và mở rộng 18 sequences, 6.551 khung hình), nhưng chủ yếu dừng lại ở mức hiển thị thị giác (Visual HUD Demo).
  - Để đáp ứng tiêu chuẩn nghiên cứu khoa học hàn lâm cho đề tài tốt nghiệp, hệ thống cần một **Module Đối Chuẩn Định Lượng (KITTI Quantitative Benchmarking Engine)** đối chiếu trực tiếp kết quả dự đoán của AI với Ground Truth chuẩn thế giới của KITTI (`label_02` LiDAR 3D, camera `calib`, CLEAR MOT).
- **Mục tiêu**:
  1. Thiết kế kiến trúc module đánh giá định lượng chuyên biệt cho từng phân hệ:
     - **Phân hệ 1 (Object Detection & Tracking)**: CLEAR MOT (MOTA, IDF1, HOTA, ID Switches, MT/ML) đối chiếu KITTI Track GT.
     - **Phân hệ 2 (Lane Detection & LDW)**: Đánh giá độ ổn định hành lang Ego-path, độ lệch tâm, Time-to-Lane-Crossing (TLC), và phân loại cảnh báo chệch làn ISO 17361.
     - **Phân hệ 3 (Monocular Depth & TTC Engine)**: Đối chiếu cự ly $Z_{\text{pred}}$ với LiDAR Ground Truth ($loc\_z$), sai số vận tốc tiếp cận $v_{\text{closing}}$, sai số thời gian va chạm $TTC$, và ma trận nhầm lẫn cảnh báo va chạm sớm FCW theo chuẩn ISO 15623.
  2. Xây dựng tài liệu kỹ thuật hoàn chỉnh: `reference/THIET_KE_MODULE_DOI_CHUAN_DINH_LUONG_KITTI_BENCHMARK_ENGINE.md`.
  3. Cung cấp mã nguồn Python độc lập (Drop-in Ready) và hướng dẫn chi tiết cách nhúng vào các Notebook thực nghiệm của nhóm.

---

## 2. Cấu Trúc Tài Liệu Thiết Kế
1. **Phần 1: Cơ Sở Khoa Học & Chuẩn Đo Lường Quốc Tế**:
   - Đặc tả cấu trúc Ground Truth KITTI Tracking (`label_02/*.txt` và `calib/*.txt`).
   - Công thức toán học và ý nghĩa vật lý của từng chỉ số (HOTA, MOTA, IDF1, AbsRel, RMSE, $v_{\text{closing}}$, TTC, TLC).
2. **Phần 2: Kiến Trúc 3 Engine Đối Chuẩn Thành Phần**:
   - `KITTITrackingEvaluator`: Engine đo bám vết cho Phân hệ 1.
   - `KITTILaneLDWEvaluator`: Engine đo lệch làn & hành lang an toàn cho Phân hệ 2.
   - `KITTIDepthTTCEvaluator`: Engine đối chiếu LiDAR 3D & cảnh báo va chạm FCW cho Phân hệ 3.
3. **Phần 3: Mã Nguồn Python Tự Đóng Gói Thuần PyTorch / NumPy (Standalone Engine)**:
   - Viết sẵn toàn bộ class, tính toán song song, tối ưu hóa I/O, xuất báo cáo JSON / CSV / Markdown summary.
4. **Phần 4: Hướng Dẫn Chi Tiết Nhúng Vào Các Notebook**:
   - Hướng dẫn nhúng vào Cell 3 / Cell 7 của Triết, Khang, Quân và Master Pipeline.
   - Bảng đối chuẩn mẫu so sánh với các công bố SOTA quốc tế trên KITTI Leaderboard.

---

## 3. Các Bước Thực Hiện
1. Tạo tệp kế hoạch `implementation_plans/implementation_plan_thiet_ke_kitti_quantitative_benchmarking_engine.md`.
2. Soạn thảo và biên chế toàn bộ nội dung tài liệu chuẩn mực tại `reference/THIET_KE_MODULE_DOI_CHUAN_DINH_LUONG_KITTI_BENCHMARK_ENGINE.md`.
3. Kiểm tra tính toàn vẹn cú pháp và sự tương thích với Hợp đồng Bất biến v1.0.0.
4. Lập báo cáo nghiệm thu `implementation_plans/walkthrough_thiet_ke_kitti_quantitative_benchmarking_engine.md`.
