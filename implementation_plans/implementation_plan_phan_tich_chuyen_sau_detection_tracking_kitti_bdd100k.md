# Kế Hoạch Triển Khai: Tài Liệu Phân Tích Chuyên Sâu Phương Pháp Đối Chuẩn Object Detection & Tracking và Giải Pháp Điều Chỉnh Sai Số

---

## 1. Mục Tiêu & Bối Cảnh
- **Bối cảnh**:
  - Đã hoàn thành 2 tài liệu chuyên sâu cho Phân hệ 3 (Depth & TTC) và Phân hệ 2 (Lane Detection & LDW).
  - Để hoàn thiện bộ ba tài liệu chuyên khảo khoa học cho toàn bộ hệ thống ADAS, người dùng yêu cầu soạn thảo tài liệu tương ứng cho Phân hệ 1: **Phát hiện & Bám vết Vật thể Thời gian thực (Object Detection & Tracking)**.
- **Mục tiêu**:
  1. Soạn thảo tài liệu kỹ thuật chuẩn mực: `reference/PHAN_TICH_PHUONG_PHAP_DOI_CHUAN_DETECTION_TRACKING_VA_GIAI_PHAP_DIEU_CHINH_SAI_SO.md`.
  2. Phân tích rõ phương pháp đối chuẩn định lượng:
     - Đánh giá phát hiện 2D trên BDD100K 10 lớp và KITTI Detection (mAP50, mAP50-95 theo chuẩn COCO, Val Box Loss, Best Epoch, Latency NMS-free).
     - Đánh giá bám vết đa mục tiêu trên KITTI Tracking (CLEAR MOT: MOTA, IDF1, HOTA, ID Switches, MT/ML) theo chuẩn quốc tế.
  3. Bóc tách 3 nguồn sai lệch vật lý thực tế và giải pháp kỹ thuật đã cài đặt trong code:
     - Hiện tượng che khuất tương hỗ giữa các phương tiện (Inter-object Occlusion) -> Cơ chế liên kết dữ liệu 2 tầng ByteTrack (High-score matching & Low-score recovery).
     - Sự đánh đổi giữa Nhảy ID (ID Switches) và Vết bám rác (False Positive Tracks) do chói đèn ban đêm -> Khóa điểm ngọt thực nghiệm `track_low_thresh = 0.20` và bộ đệm trạng thái `max_time_lost = 30 frames` (3 giây).
     - Nghẽn cổ chai thời gian thực do thuật toán NMS truyền thống -> Kiến trúc YOLOv10 Dual-label Assignment (One-to-One Head NMS-free), đưa độ trễ Detector xuống 6.8 - 8.5 ms.
  4. Đề xuất 3 phát hiện kỹ thuật chuyên sâu nâng tầm đồ án:
     - Phân loại hành vi động lực học xe trước (Vehicle Motion Dynamics: Dừng đỗ, Lấn làn Cut-in, Thoát làn Cut-out, Phanh gấp) từ vector Kalman Covariance.
     - Quản lý định danh bất biến toàn cục (Persistent Global Re-ID Management) qua không gian nhúng đặc trưng 128 chiều.
     - Cân chỉnh hộp bao đa tỷ lệ cho người đi bộ ở xa (Far-field Pedestrian Multi-scale Anchor Tuning).
  5. Tuân thủ tuyệt đối Rule 5.1 (không ghi tên riêng) và Rule 5.3 (dùng ký tự Unicode toán học trực quan).

---

## 2. Các Bước Thực Hiện
1. Tạo tệp kế hoạch `implementation_plans/implementation_plan_phan_tich_chuyen_sau_detection_tracking_kitti_bdd100k.md`.
2. Soạn thảo toàn diện tài liệu tại `reference/PHAN_TICH_PHUONG_PHAP_DOI_CHUAN_DETECTION_TRACKING_VA_GIAI_PHAP_DIEU_CHINH_SAI_SO.md`.
3. Kiểm tra tính toàn vẹn cú pháp và nội dung học thuật.
4. Lập báo cáo nghiệm thu `implementation_plans/walkthrough_phan_tich_chuyen_sau_detection_tracking_kitti_bdd100k.md`.
