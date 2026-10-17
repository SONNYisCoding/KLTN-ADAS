# Kế Hoạch Triển Khai: Tài Liệu Phân Tích Chuyên Sâu Phương Pháp Đối Chuẩn Lane Detection & LDW và Giải Pháp Điều Chỉnh Sai Số

---

## 1. Mục Tiêu & Bối Cảnh
- **Bối cảnh**:
  - Tương tự như phân hệ Depth & TTC, phân hệ Phát hiện Làn đường (Lane Detection) và Cảnh báo Chệch làn (LDW) là một trụ cột cốt lõi của hệ thống ADAS.
  - Người dùng yêu cầu rà soát, tìm hiểu và biên soạn tài liệu phân tích chuyên sâu tương tự cho phân hệ Lane Detection: phương pháp so sánh đối chuẩn với Ground Truth (CULane Benchmark & KITTI Road/Tracking), các sai lệch vật lý thực tế trong quá trình chạy, các giải pháp điều chỉnh đang dùng trong code, và các phát hiện kỹ thuật nâng cao.
- **Mục tiêu**:
  1. Soạn thảo tài liệu kỹ thuật chuẩn mực: `reference/PHAN_TICH_PHUONG_PHAP_DOI_CHUAN_LANE_DETECTION_VA_GIAI_PHAP_DIEU_CHINH_SAI_SO.md`.
  2. Phân tích rõ phương pháp đối chuẩn định lượng:
     - Đánh giá trên bộ chuẩn CULane Benchmark (9 kịch bản) theo chuẩn Pan et al. (CVPR 2018) với IoU vạch kẻ đường, Precision, Recall, F1-score và penalty ngã tư crossroad.
     - Đánh giá cảnh báo chệch làn đường theo tiêu chuẩn quốc tế ISO 17361 trên chuỗi thực tế KITTI (độ lệch tâm d_offset, vận tốc ngang v_lat, Time-to-Lane-Crossing TLC).
  3. Bóc tách 3 nguồn sai lệch vật lý thực tế và giải pháp kỹ thuật đã cài đặt trong code:
     - Mất vạch kẻ đường, đường phố không vạch sơn, ngã tư hoặc bị che khuất -> Cơ chế Ego-path Corridor Fallback.
     - Hiện tượng rung giật vạch làn theo thời gian (Temporal Lane Jitter) -> Bộ lọc Cubic B-Spline và Temporal EMA Smoother.
     - Sai số phối cảnh từ Pixel sang Mét vật lý (Perspective Distortion) -> Mô hình hình học Pinhole / Inverse Perspective Mapping (IPM) dựa trên Camera P2.
  4. Đề xuất 3 phát hiện kỹ thuật chuyên sâu nâng tầm đồ án:
     - Bán kính cong (Curvature Radius) và cảnh báo vào cua nguy hiểm khi chạy tốc độ cao.
     - Hợp nhất biên dạng làn đường và hộp bao vật thể để lọc vật cản cùng làn (Ego-Lane Object Filtering), triệt tiêu báo động giả cho phân hệ FCW.
     - Tự động hiệu chỉnh đường chân trời và góc đặt camera thông qua Điểm Triệt Tiêu (Vanishing Point).
  5. Tuân thủ tuyệt đối Rule 5.1 (không ghi tên riêng) và Rule 5.3 (dùng ký tự Unicode toán học trực quan).

---

## 2. Các Bước Thực Hiện
1. Tạo tệp kế hoạch `implementation_plans/implementation_plan_phan_tich_chuyen_sau_lane_detection_kitti_culane.md`.
2. Soạn thảo toàn diện tài liệu tại `reference/PHAN_TICH_PHUONG_PHAP_DOI_CHUAN_LANE_DETECTION_VA_GIAI_PHAP_DIEU_CHINH_SAI_SO.md`.
3. Kiểm tra tính toàn vẹn cú pháp và nội dung học thuật.
4. Lập báo cáo nghiệm thu `implementation_plans/walkthrough_phan_tich_chuyen_sau_lane_detection_kitti_culane.md`.
