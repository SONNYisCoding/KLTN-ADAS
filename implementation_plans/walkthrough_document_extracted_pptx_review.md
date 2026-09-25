# Walkthrough: Hoàn tất Trích xuất & Hệ thống hóa Báo cáo ADAS Thesis Review PPTX

## 1. Mục tiêu Đã hoàn thành
Đã giải mã toàn bộ dữ liệu nhị phân OpenXML từ tệp trình chiếu [ADAS Thesis Review.pptx](file:///e:/KLTN-ADAS/ADAS%20Thesis%20Review.pptx) (12.6 MB, 13 slides, 13 bản ghi chú diễn giả, 99 tệp media) và chuyển hóa thành tài liệu tham chiếu chuyên sâu chuẩn mực tại:
- [TRICH_XUAT_CHI_TIET_ADAS_THESIS_REVIEW_PPTX.md](file:///e:/KLTN-ADAS/reference/TRICH_XUAT_CHI_TIET_ADAS_THESIS_REVIEW_PPTX.md)
- Tệp lưu trữ bản nháp kỹ thuật tại: `scratch/adas_thesis_review_extracted.md`

## 2. Toàn văn Cấu trúc 13 Slide Đã Được Lưu Trữ
1. **Slide 1**: Title, Group GFA26AI09, Project FA26AI50, Advisors & phân công thành viên (Khang & Quân trình bày).
2. **Slide 2**: Bối cảnh TNGT (11,000 người chết/năm theo WHO 2023), chi phí LiDAR $500–$10,000, mục tiêu Camera đơn $\ge 15\text{ FPS}$.
3. **Slide 3**: 3 RQ và Research Gap cốt lõi: $\text{PIXEL METRIC} \neq \text{SYSTEM METRIC}$ (DAv2 AbsRel 0.132 vs Object MAE 33.91m; UniDepth Object MAE 4.34m).
4. **Slide 4**: Related Work tổng hợp 19 bài báo chia 3 track (Detection, Lane, Depth).
5. **Slide 5**: Baseline Detection trên BDD100K (YOLOv10n vs YOLOv10s mAP50=0.528; mất cân bằng car vs train 5,244:1).
6. **Slide 6**: Baseline Lane trên CULane (6 mô hình; chiến lược Dual-candidate: CLRNet $F_1=0.8056$ và LaneATT $F_1=0.7596$, p95 $8.07\text{ ms}$).
7. **Slide 7**: Hiện tượng "Ranking Reveal" trên KITTI val: UniDepth thắng áp đảo DAv2 về sai số cự ly (4.34m vs 33.91m), 100% coverage, 17.47 FPS.
8. **Slide 8**: Proposed Method tập trung vào Phương pháp luận (Class×Scale Sampler, Dual-Candidate selection, Error propagation matrix 12 tổ hợp).
9. **Slide 9**: Data Engineering qua 5 bước (Cleaning, Mapping, Export, SHA-256 integrity, Split verification).
10. **Slide 10**: Đánh giá kiểm thử có đối chứng (Controlled Protocol) + Bootstrap 95% Confidence Interval (1,000 resamples).
11. **Slide 11**: Lộ trình 15 tuần với Cổng kiểm soát bắt buộc (Integration Gate ở tuần 8–9).
12. **Slide 12**: Ma trận Quản lý Rủi ro (2 rủi ro đã xác nhận xử lý: DAv2 sai số cao & Metric3D underperform; 4 rủi ro đang mở).
13. **Slide 13**: Đầu ra Khóa luận (Phase 1) & Lộ trình thương mại di động (Phase 2) với TFLite INT8, mô hình pinhole $< 1\text{ ms}$ và Thông tư 38/2024/TT-BGTVT.

## 3. Giá trị Sử dụng Để Thảo Luận Sâu
Tài liệu cung cấp nền tảng số liệu và lập luận thực tế 100% không suy diễn:
- Có đầy đủ câu thoại diễn giải của từng người (có chỉ dẫn tay trỏ vào biểu đồ).
- Bảng đối chiếu giữa bản PPTX 13 slide và bản Web Presentation 15 slide giúp nhóm thống nhất chiến lược bảo vệ trước Hội đồng.
