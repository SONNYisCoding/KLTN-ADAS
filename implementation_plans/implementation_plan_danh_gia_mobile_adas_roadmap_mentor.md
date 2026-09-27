# KẾ HOẠCH TRIỂN KHAI: ĐÁNH GIÁ SỰ PHÙ HỢP CỦA "MOBILE ADAS ROADMAP" ĐỐI VỚI ĐỀ CƯƠNG VÀ QUY ĐỊNH DỰ ÁN

## 1. Mục tiêu và Bối cảnh
* Xây dựng báo cáo kỹ thuật chuyên đề: `BAO_CAO_DANH_GIA_MOBILE_ADAS_ROADMAP_MENTOR.md` tại `reference/` tương tự tài liệu `BAO_CAO_SU_THAY_DOI_BASELINE_THAO_LUAN_MENTOR.md`.
* Phân tích, rà soát đối chiếu toàn diện Slide 13 ("Phase 2 - Mobile ADAS Roadmap") trong `ADAS Thesis Review.pptx` với:
  1. Đề cương đăng ký chính thức với Nhà trường: [FA26AI50...md](file:///e:/KLTN-ADAS/FA26AI50_Real-time%20Vision-Based%20Lane%20Detection,%20Object%20Detection,%20and%20Collision%20Warning%20System%20for%20Driver%20Assistance_Huynx23_trungnq46.md).
  2. Quy ước kỹ thuật và phân chia trách nhiệm: [Phân chia/README.md](file:///e:/KLTN-ADAS/Phân%20chia/README.md) và [Phân chia/integration_pipeline_selection_protocol.md](file:///e:/KLTN-ADAS/Phân%20chia/integration_pipeline_selection_protocol.md).
  3. Bằng chứng khoa học, vật lý và tiêu chuẩn kỹ thuật (Nhiệt độ kính lái, giới hạn quang học smartphone, rủi ro thuật toán hình học lỗ kim).
* Xác định rõ những điểm vi phạm, rủi ro học thuật (đặc biệt là nguy cơ triệt tiêu đóng góp chuyên môn của thành viên Khang), và đưa ra giải pháp định vị chuẩn mực (Future Work vs Capstone Deliverable).

## 2. Các nội dung cốt lõi của Báo cáo
1. **Tổng hợp nội dung Slide 13 Phase 2 (Mobile ADAS Roadmap) và Kịch bản Diễn giả**.
2. **Đối chiếu trực diện với Đề cương Đăng ký (FA26AI50)**:
   - Phần cứng phê duyệt: Desktop/Jetson vs Smartphone.
   - Sản phẩm nghiệm thu: Demonstration Software vs Mobile App.
3. **Đối chiếu với Quy ước Kỹ thuật Phân chia Nội bộ (`Phân chia/`)**:
   - Vấn đề triệt tiêu vai trò của thành viên Khang (thay AI Depth bằng Geometric Pinhole <1ms).
   - Phần cứng chuẩn hóa: Laptop RTX 4060 VRAM <= 8GB.
4. **Phân tích Bằng chứng Khoa học, Vật lý & Giới hạn Thực tế của Smartphone ADAS**:
   - Rào cản tản nhiệt kính lái ($50^\circ\text{C}-70^\circ\text{C}$), Thermal Throttling, sạc pin liên tục gây nguy hiểm cháy nổ.
   - Giới hạn tiêu cự ống kính góc rộng ($24-26\text{mm}$) và cự ly an toàn $70-100\text{m}$ theo Thông tư 38/2024/TT-BGTVT.
   - Sai số cực lớn của phương pháp hình học thuần túy (Pinhole) khi xe xóc, phanh (Pitch/Roll).
5. **Khuyến nghị Chiến lược Định vị và Câu hỏi Tham vấn Mentors**:
   - Phân định ranh giới rạch ròi: Phase 1 (Nghiệm thu Đồ án) vs Phase 2 (Tầm nhìn Thương mại Hóa Mở rộng).
   - Câu hỏi xin ý kiến định hướng từ Thầy Huy và Thầy Trung.

## 3. Các bước thực hiện
- [ ] Soạn thảo và lưu trữ tài liệu `reference/BAO_CAO_DANH_GIA_MOBILE_ADAS_ROADMAP_MENTOR.md`.
- [ ] Tạo walkthrough `implementation_plans/walkthrough_danh_gia_mobile_adas_roadmap_mentor.md` ghi nhận kết quả.
- [ ] Báo cáo tóm tắt với người dùng.
