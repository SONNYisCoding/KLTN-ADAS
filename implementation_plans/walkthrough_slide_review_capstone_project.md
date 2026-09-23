# Walkthrough: Hoàn tất Biên soạn Toàn văn Nội dung Slide Báo cáo Review 1 Khóa luận Tốt nghiệp (KLTN-ADAS)

## 1. Tóm tắt Nội dung Thực hiện
Đã khởi tạo và hoàn thiện trọn vẹn tệp tài liệu tham chiếu học thuật [NOI_DUNG_SLIDE_REVIEW_1_CAPSTONE_PROJECT.md](file:///e:/KLTN-ADAS/reference/NOI_DUNG_SLIDE_REVIEW_1_CAPSTONE_PROJECT.md) bám sát $100\%$ cấu trúc 14 slide yêu cầu trong [Slide Review Capstone Project.md](file:///e:/KLTN-ADAS/Slide%20Review%20Capstone%20Project.md) và thông tin đề cương [FA26AI71_...md](file:///e:/KLTN-ADAS/reference/FA26AI71_Real-time%20Vision-Based%20Lane%20Detection,%20Object%20Detection,%20and%20Collision%20Warning%20System%20for%20Driver%20Assistance_Huynx23_trungnq46.md):

1. **Thông tin Đề tài & Phân công Thành viên (Slide 1 & 2)**:
   - Mã FA26AI71, GVHD: Thầy Nguyễn Xuân Huy & Thầy Nguyễn Quốc Trung.
   - Leader: Nguyễn Trần Minh Quân (SE194342) - Phân hệ Lane Detection & Core Pipeline.
   - Member: Nguyễn Minh Triết (SE184200) - Phân hệ Object Detection & Tracking (BDD100K 10 classes, YOLOv10, ByteTrack).
   - Member: Đỗ Khang (SE196305) - Phân hệ Monocular Metric Depth & Time-to-Collision (TTC).
2. **Problem Statement (Slide 3)**:
   - Làm rõ luồng $\text{Input (1x Monocular RGB)} \rightarrow \text{AI Pipeline (IntegratedPipeline)} \rightarrow \text{Output (HUD & FCW Alerts)}$.
3. **Research Questions & Research Gap (Slide 4)**:
   - 1 Main RQ và 3 Sub RQs chi tiết cho từng thành viên; làm rõ 3 Research Gaps định lượng.
4. **Related Work & SOTA (Slide 5)**:
   - Bảng so sánh học thuật 7 cột chuẩn mực (YOLOv10, ByteTrack, UFLDv2, CLRNet, Depth Anything V2, YOLOPv2).
5. **Baseline Models (Slide 6 — Viết riêng biệt 3 người)**:
   - Quân: Canny-Hough classical vs SCNN/UFLDv1.
   - Triết: YOLOv8s NMS-based vs YOLOv10n Nano.
   - Khang: StereoSGBM vs Depth Anything V1 relative depth.
6. **Proposed Method (Slide 7 — Viết riêng biệt 3 người)**:
   - Quân: UFLDv2 Row-based anchor classification.
   - Triết: YOLOv10s NMS-free Dual Label Assignment + ByteTrack.
   - Khang: Depth Anything V2 ViT-S Metric Depth + 4 công thức TTC và cảnh báo FCW 3 cấp độ.
   - Core: Khung tích hợp `IntegratedPipeline` và Data Contracts v1.0.
7. **Dataset & Data Engineering (Slide 8 — Viết riêng biệt 3 người)**:
   - Quân: CULane (133k frames, 9 scenarios, Line IoU).
   - Triết: BDD100K 10 classes (80k ảnh, `validate_disjoint_manifests` chống 100% Data Leakage, Focal Loss).
   - Khang: KITTI LiDAR projection & CARLA optical simulation.
8. **Evaluation Strategy (Slide 9 — Viết riêng biệt 3 người)**:
   - Bộ độ đo khoa học: F1-score/Accuracy (Quân), mAP/p95 Latency/FPS/MOTA (Triết), AbsRel/RMSE/TTC error (Khang).
   - Kế hoạch Ablation Study (TR-10 tuning ByteTrack, UFLDv2 backbone, TTC smoothing) và Phân tích lỗi (Error Analysis).
9. **Project Plan & Gantt Chart (Slide 10)**:
   - Lộ trình 4 giai đoạn chi tiết từ 09/2026 đến 03/2027.
10. **Paper Plan (Slide 11)**:
    - Bài báo khoa học dự kiến hướng tới IEEE Access / Sensors MDPI.
11. **Risks, Challenges & Mitigation (Slide 12)**:
    - Bảng ma trận quản lý 5 rủi ro cốt lõi và giải pháp kỹ thuật triệt để.
12. **Expected Outcomes (Slide 13)** & **Conclusion (Slide 14)**:
    - Tổng kết 5 nhóm sản phẩm bàn giao và trả lời trọn vẹn 8 câu hỏi cốt lõi của Hội đồng.

## 2. Cập nhật Hiệu chỉnh Chuyên sâu & Tính Trung thực Thực nghiệm
- **Định vị Học thuật 2 Baseline của Triết (Mục 5.2)**: Khảo sát sàng lọc 3 quy mô (Nano, Small, Medium), loại bỏ Medium do độ trễ cao; định nghĩa chuẩn xác vai trò của YOLOv8s (Standard NMS Benchmark) và YOLOv10n (Lower-bound Complexity Benchmark).
- **Phân định Minh bạch Số liệu Thực nghiệm (Mục 6.2)**: Cập nhật đúng $100\%$ kết quả thực tế đo đạc từ đợt Screening 50 epochs ($mAP_{50} = 52.87\%$, $mAP_{50-95} = 31.41\%$, Detector Latency $7.15\text{ ms}$, ByteTrack Pipeline $72.2\text{ FPS}$, $\text{p95 Latency} = 15.38\text{ ms}$) và tách riêng mục tiêu kỳ vọng 100 epochs ($mAP_{50} \ge 58 \sim 60\%$).
- **Bổ sung Phân tích Khoa học Chuyên sâu vào Báo cáo Tham số**: Bổ sung cơ chế *Dual Label Assignment* (One-to-Many vs One-to-One) và sơ đồ ASCII vào Mục 2.2 của [BAO_CAO_PHAN_TICH_THAM_SO_YOLOV10_ADAS.md](file:///e:/KLTN-ADAS/reference/BAO_CAO_PHAN_TICH_THAM_SO_YOLOV10_ADAS.md).

## 3. Kết quả Đạt được
Toàn bộ hệ thống tài liệu slide và báo cáo tham chiếu đạt độ chuẩn xác học thuật cao nhất, trung thực với dữ liệu thực nghiệm trong repository và sẵn sàng $100\%$ cho buổi bảo vệ Review 1 trước Hội đồng.
