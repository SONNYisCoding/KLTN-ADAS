# Walkthrough: Hoàn tất Báo cáo Đánh giá Sự Thay đổi Baseline Thảo luận với Mentor

## 1. Mục đích thực hiện
Lập báo cáo kỹ thuật toàn diện, khách quan và có bằng chứng xác thực $100\%$ giải thích lý do vì sao bản PPTX ban đầu tự ý thay đổi Baseline (chuyển sang CLRNet và UniDepth, gạt bỏ UFLD và Depth Anything V2), phân tích ưu nhược điểm, tính khả thi hệ thống, và 4 văn bản quy chuẩn bị vi phạm; đồng thời chuẩn bị cơ sở tài liệu vững chắc để nhóm làm việc với hai Giảng viên hướng dẫn (Thầy Nguyễn Xuân Huy & Thầy Nguyễn Quốc Trung).

---

## 2. Các tệp tin đã tạo và cập nhật
- **Tài liệu rà soát đối chiếu được cập nhật**:
  - [BANG_RA_SOAT_DOI_CHIEU_PPTX_VS_SLIDE_WEB_REVIEW_1.md](file:///e:/KLTN-ADAS/reference/BANG_RA_SOAT_DOI_CHIEU_PPTX_VS_SLIDE_WEB_REVIEW_1.md) *(Mục I.7)*
- **Tài liệu chuyên biệt mới phục vụ thảo luận Mentor**:
  - [BAO_CAO_SU_THAY_DOI_BASELINE_THAO_LUAN_MENTOR.md](file:///e:/KLTN-ADAS/reference/BAO_CAO_SU_THAY_DOI_BASELINE_THAO_LUAN_MENTOR.md)
- **Kế hoạch triển khai**:
  - [implementation_plan_bao_cao_thay_doi_baseline_mentor.md](file:///e:/KLTN-ADAS/implementation_plans/implementation_plan_bao_cao_thay_doi_baseline_mentor.md)

---

## 3. Tóm tắt nội dung cốt lõi của tài liệu báo cáo
1. **Đối chiếu 3 nguồn tài liệu**: Bảng so sánh 4 cột đối chiếu trực diện giữa *Đề cương trường duyệt FA26AI50*, *Quy ước nội bộ Phân chia/*, *Bản PPTX cũ* và *Bản Slide Web HTML*.
2. **Bóc tách nguyên nhân thực sự**:
   - Khang dùng nhầm checkpoint Relative Depth thay vì Metric Depth của Depth Anything V2 ➔ tạo ra sai số ảo Object MAE 33.91m ➔ hoảng loạn kết luận DAv2 thất bại và đổi sang UniDepth.
   - Quân chạy theo điểm số F1 độc lập 80.56% trên CULane mà gạt bỏ UFLDv2.
3. **Phân tích Ưu - Nhược điểm & Bằng chứng thực chứng SOTA**:
   - **CLRNet (CVPR 2022 - ĐH Chiết Giang & Fabu Inc.)**: F1 = 80.47% trên CULane nhờ ROI Gather đa tầng, nhưng ngốn 1.1GB VRAM và độ trễ cao hơn đáng kể.
   - **UFLDv2 (TPAMI 2022 / ECCV 2020 - Megvii & ĐH Hạ Môn)**: Tốc độ cực đại $>175\text{ – }300+\text{ FPS}$ nhờ Row-anchor slicing, VRAM siêu nhẹ 0.8GB, F1 = 75.0–76.5%, tối ưu hoàn hảo cho Real-Time Pipeline.
   - **UniDepth (CVPR 2024 Highlight - ETH Zürich & INSAIT)**: ViT-B quá nặng (>86M–100M params, 2.8GB VRAM, ~28.6 FPS đơn nhiệm), khi ghép toàn hệ thống làm tụt FPS xuống $<10-12\text{ FPS}$.
   - **Depth Anything V2 (NeurIPS 2024 - HKU & ByteDance)**: Bản Small đúng 24.8M params, VRAM chỉ 1.4GB, $>42–50\text{ FPS}$, AbsRel $<0.10$ và MAE $<4.5\text{m}$, chứng minh sai số 33.91m trong PPTX là do dùng nhầm relative checkpoint.
   - **Bảng tổng hợp trích dẫn học thuật 4 bài báo đỉnh cao thế giới**.
4. **Bốn quy định & giao thức bị vi phạm**:
   - Vi phạm hồ sơ đăng ký chính thức với Khoa (FA26AI50).
   - Vi phạm thỏa ước Reference Stack khóa cứng tại `Phân chia/README.md`.
   - Vi phạm giao thức chọn pipeline tích hợp `integration_pipeline_selection_protocol.md` (*"Standalone winner chưa chắc là system winner"*).
   - Vi phạm quy tắc tối cao Rule 2 trong `AGENTS.md`.
5. **Đề xuất chiến lược làm việc với Mentor**:
   - Khóa cứng bộ 3 Baseline chuẩn: UFLDv2 + YOLOv10s/ByteTrack + Depth Anything V2 Metric Small.
   - Đưa CLRNet và UniDepth về đúng vai trò là các mô hình đối chứng SOTA (Comparison Benchmarks) để phân tích trade-off.
   - Khung 2 câu hỏi trọng tâm xin định hướng của Mentors.

---
*Biên bản được hoàn tất theo đúng quy định Rule 1 của dự án.*
