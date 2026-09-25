# Walkthrough: Hoàn tất Báo cáo Rà soát Đối chiếu PPTX vs Slide Web Review 1

## 1. Mục đích thực hiện
Lưu trữ toàn diện biên bản thẩm định, phân tích các sai lệch giữa bài trình chiếu ban đầu (`ADAS Thesis Review.pptx` trích xuất tại `TRICH_XUAT_CHI_TIET_ADAS_THESIS_REVIEW_PPTX.md`) so với các yêu cầu quy định trong `noi_dung_review_1_2_3.md` và `Slide Review Capstone Project.md`, đồng thời chứng minh giải pháp khắc phục triệt để trên bản Slide Web HTML (`adas_review_1_presentation_en.html` và `adas_review_1_presentation.html`).

---

## 2. Các tệp tin đã tạo và cập nhật
- **Tài liệu phân tích đối chiếu chuyên sâu mới**:
  - [BANG_RA_SOAT_DOI_CHIEU_PPTX_VS_SLIDE_WEB_REVIEW_1.md](file:///e:/KLTN-ADAS/reference/BANG_RA_SOAT_DOI_CHIEU_PPTX_VS_SLIDE_WEB_REVIEW_1.md)
- **Tệp kế hoạch thực hiện**:
  - [implementation_plan_ra_soat_doi_chieu_pptx_vs_web_review_1.md](file:///e:/KLTN-ADAS/implementation_plans/implementation_plan_ra_soat_doi_chieu_pptx_vs_web_review_1.md)
- **Các tệp trình chiếu Slide Web đã tích hợp**:
  - [adas_review_1_presentation_en.html](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation_en.html)
  - [adas_review_1_presentation.html](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation.html)

---

## 3. Nội dung cốt lõi của tài liệu phân tích đối chiếu
1. **Lỗi lệch pha bản chất Review 1**:
   - Bản PPTX tự ý đưa các kết quả chạy thử (screening/benchmark) của nhóm trên GPU RTX 5060 Ti vào các Slide 5, 6, 7 (vốn thuộc về Review 2 & Review 3).
   - Bản Slide Web HTML đã đưa cấu trúc về đúng bản chất thẩm định tính khả thi của đề cương, phân tích bài toán (Slide 03) và phương pháp luận đề xuất (Slide 07), chỉ để số liệu sơ bộ làm bằng chứng khả thi.
2. **Khắc phục thiếu Bảng SOTA 7 cột**:
   - Slide 05 của bản Web hiển thị 100% chuẩn cấu trúc 7 cột bắt buộc của Thầy (`Paper | Year | Method/Model | Dataset | Metric | Result | Limitation`).
3. **Trả lời 8 câu hỏi học thuật cho mỗi Baseline**:
   - Slide 06 của bản Web phân định rõ 3 nhánh (Lane, Object, Depth), trả lời cụ thể Baseline 1, Baseline 2, Selected Baseline và lý do học thuật (Rationale).
4. **Bổ sung Slide Kế hoạch Bài báo (Paper Plan)**:
   - Slide 11 của bản Web dành riêng cho kế hoạch bài báo khoa học với tên bài báo, mục tiêu tạp chí Q1/Q2, và nút liên kết `POTENTIAL REPORT ↗`.
5. **Chuẩn hóa Data Pipeline 6 bước**:
   - Slide 08 của bản Web tích hợp thanh luồng chuẩn 6 bước: `Raw Data ➔ Data Cleaning ➔ Preprocessing ➔ Labeling ➔ Validation ➔ Train/Val Split` với nhãn kiểm soát `SHA-256 ZERO LEAKAGE`.
6. **Làm rõ ranh giới Tự làm (In-house) vs Kế thừa (Reuse)**:
   - Phân định rõ backbone mở kế thừa và hệ thống tích hợp `IntegratedPipeline`, bộ lọc an toàn TTC/LDW do nhóm tự viết.
7. **Bảo toàn Rule 2 (STRICT BASELINE FOCUS)**:
   - Giữ nguyên 3 Baseline đã đăng ký ban đầu: UFLDv2 (Quân), YOLOv10s + ByteTrack (Triết), Depth Anything V2 ViT-S Metric Depth (Khang).
8. **Phân tích chuyên sâu sơ đồ Pipeline Architecture (Slide 02 PPTX)**:
   - Chỉ ra 5 lỗ hổng kỹ thuật chí mạng: thiếu Object Tracking (ByteTrack) dẫn đến không thể tính vận tốc tương đối $v_{rel}$ cho công thức TTC; ngộ nhận về đầu ra của Depth Estimation; gộp lẫn lộn hai bài toán ADAS độc lập FCW vs LDW; nút thắt cổ chai hiệu năng Late Fusion 3 backbone; và thiếu cơ chế đồng bộ thời gian (Latency Mismatch).
   - Minh họa sơ đồ chuẩn mực đạt chuẩn công nghiệp đã được khắc phục trong bản Slide Web và mã nguồn `src/adas_baselines/`.
9. **Chiến lược vấn đáp (Q&A Strategy)**:
   - Cung cấp câu trả lời mẫu khi Hội đồng chất vấn về việc tại sao chưa có kết quả cuối cùng, về tính chính xác của Depth Anything V2, phần đóng góp tự làm của sinh viên, và cách khắc phục khi sơ đồ ban đầu thiếu khối Tracking.

---
*Biên bản được hoàn tất và tuân thủ tuyệt đối quy định lưu trữ của dự án.*

