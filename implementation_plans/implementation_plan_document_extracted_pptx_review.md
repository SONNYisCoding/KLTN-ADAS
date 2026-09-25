# Implementation Plan: Biên soạn Tài liệu Trích xuất & Phân tích Chuyên sâu ADAS Thesis Review PPTX

## 1. Mục tiêu
Biên soạn và cấu trúc hóa toàn bộ kết quả trích xuất từ tệp `ADAS Thesis Review.pptx` thành một tài liệu tham chiếu kỹ thuật toàn diện, có hệ thống và chiều sâu học thuật cao tại:
- `reference/TRICH_XUAT_CHI_TIET_ADAS_THESIS_REVIEW_PPTX.md`
- Đồng bộ và hoàn thiện `scratch/adas_thesis_review_extracted.md`

## 2. Các phần nội dung chính
1. **Metadata & Bối cảnh đề tài**: Đề tài FA26AI50, GFA26AI09, giảng viên hướng dẫn, phân vai 3 thành viên, phần cứng RTX 5060 Ti.
2. **Chi tiết 13 Slide & Toàn văn Speaker Notes**: Trích xuất nguyên văn slide content, bảng số liệu thực nghiệm, kịch bản thuyết trình có phân vai (`[KHANG]`, `[QUÂN]`) và chỉ dẫn cử chỉ (`Chỉ 3 RQ cards`, `Chỉ ranking reversal visual`,...).
3. **Phân tích Bản chất Kỹ thuật & Bằng chứng Định lượng**:
   - Hiện tượng đảo ngược thứ hạng: Pixel Metric $\neq$ System Metric (DAv2 vs UniDepth).
   - Mất cân bằng dữ liệu cực đoan BDD100K (5,244:1) và giải pháp Class×Scale Sampler.
   - Dual-candidate Lane Detection (CLRNet vs LaneATT).
   - Giao thức Bootstrap 95% CI (1,000 resamples).
   - Lộ trình 2 Phase (Desktop Capstone ➔ Mobile ADAS bám sát Thông tư 38/2024/TT-BGTVT).
4. **Bảng Đối chiếu So sánh**:
   - So sánh giữa bản PPTX 13 slide và bản Web Presentation 15 slide (`adas_review_1_presentation.html`) để nhóm có đầy đủ cơ sở đối thoại, phản biện trước Hội đồng.

## 3. Kế hoạch thực hiện
- [x] Phân tích và trích xuất cấu trúc XML từ `ADAS Thesis Review.pptx`.
- [ ] Soạn thảo toàn văn tài liệu `reference/TRICH_XUAT_CHI_TIET_ADAS_THESIS_REVIEW_PPTX.md`.
- [ ] Cập nhật tệp `scratch/adas_thesis_review_extracted.md`.
- [ ] Tạo walkthrough tương ứng.
