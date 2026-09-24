# Implementation Plan: Biên soạn Toàn diện Nội dung Slide Báo cáo Review 1 Khóa luận Tốt nghiệp (KLTN-ADAS)

Kế hoạch xây dựng bộ tài liệu nội dung chi tiết theo đúng cấu trúc 14 phần của Hướng dẫn Giảng viên [Slide Review Capstone Project.md](file:///e:/KLTN-ADAS/Slide%20Review%20Capstone%20Project.md) và thông tin đăng ký đề tài chính thức [FA26AI50_...md](file:///e:/KLTN-ADAS/reference/FA26AI50_Real-time%20Vision-Based%20Lane%20Detection,%20Object%20Detection,%20and%20Collision%20Warning%20System%20for%20Driver%20Assistance_Huynx23_trungnq46.md).

## User Review Required
- Tài liệu phân tách độc lập và chi tiết $100\%$ nội dung của cả 3 thành viên: **Quân (Lane)**, **Triết (Detection & Tracking)**, và **Khang (Depth & TTC)** tại các Mục 5, 6, 7, 8.

## Proposed Changes

### Reference Documentation
#### [NEW] [NOI_DUNG_SLIDE_REVIEW_1_CAPSTONE_PROJECT.md](file:///e:/KLTN-ADAS/reference/NOI_DUNG_SLIDE_REVIEW_1_CAPSTONE_PROJECT.md)
Biên soạn toàn bộ 14 mục nội dung slide theo logic nghiên cứu học thuật chuẩn:
1. Thông tin Đề tài & Thành viên (Mã FA26AI50, GVHD: Thầy Nguyễn Xuân Huy, Thầy Nguyễn Quốc Trung, Leader: Quân, Members: Triết, Khang).
2. Problem Statement (Input camera đơn -> AI Pipeline đa nhiệm -> Output cảnh báo HUD).
3. Research Questions & Research Gap (Main RQ, 3 Sub RQs, Research Gap có bằng chứng định lượng).
4. Related Work & SOTA (Bảng so sánh 7 cột chuẩn học thuật).
5. Baseline Models (*Phân tách riêng biệt 3 người*).
6. Proposed Method (*Phân tách riêng biệt 3 người* + Khung tích hợp `IntegratedPipeline`).
7. Dataset & Data Engineering (*Phân tách riêng biệt 3 người*: CULane, BDD100K, KITTI/CARLA).
8. Evaluation Strategy (*Phân tách riêng biệt 3 người*: F1/IoU, mAP/MOTA/Latency, AbsRel/RMSE/TTC + Ablation Study & Error Analysis).
9. Project Plan & Gantt Chart (09/2026 - 03/2027).
10. Paper Plan (Kế hoạch bài báo khoa học).
11. Risks, Challenges & Mitigation Plan (Bảng ma trận rủi ro & giải pháp).
12. Expected Outcomes (Sản phẩm bàn giao).
13. Conclusion (Tổng kết 8 câu hỏi cốt lõi).

## Verification Plan
- Đối chiếu chéo từng mục với `Slide Review Capstone Project.md` và `FA26AI50_...md`.
- Kiểm tra tính chính xác của các công thức toán, chỉ số mAP/FPS/TTC và cấu trúc hợp đồng dữ liệu.
