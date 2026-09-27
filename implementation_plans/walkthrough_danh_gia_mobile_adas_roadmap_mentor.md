# WALKTHROUGH: ĐÁNH GIÁ SỰ PHÙ HỢP CỦA "MOBILE ADAS ROADMAP" ĐỐI VỚI ĐỀ CƯƠNG VÀ QUY ĐỊNH DỰ ÁN

## 1. Mục tiêu Đã Hoàn Thành
Đã tạo tài liệu chuyên đề mới: [BAO_CAO_DANH_GIA_MOBILE_ADAS_ROADMAP_MENTOR.md](file:///e:/KLTN-ADAS/reference/BAO_CAO_DANH_GIA_MOBILE_ADAS_ROADMAP_MENTOR.md) nhằm phục vụ thảo luận, đối thoại kỹ thuật với Mentors (Thầy Huy & Thầy Trung) về tính pháp lý và tính khả thi kỹ thuật của slide "Mobile ADAS Roadmap" (Slide 13 bản PPTX).

## 2. Các Luận Điểm Kỹ Thuật Đã Được Rà Soát & Đối Chiếu

### 2.1. Vi phạm Đề cương Duyệt ([FA26AI50](file:///e:/KLTN-ADAS/FA26AI50_Real-time%20Vision-Based%20Lane%20Detection,%20Object%20Detection,%20and%20Collision%20Warning%20System%20for%20Driver%20Assistance_Huynx23_trungnq46.md))
* **Phần cứng cam kết (Dòng 201)**: Đề cương ghi rõ `Deploy on desktop computers or NVIDIA Jetson edge devices`. Tuyệt đối không đề cập đến thiết bị di động hay ứng dụng smartphone.
* **Sản phẩm nghiệm thu (Dòng 204-212)**: Sản phẩm là `Real-time ADAS demonstration software` và `monocular depth estimation module`. Việc tuyên bố sản phẩm là ứng dụng Mobile sẽ tạo rủi ro Scope Creep và Overpromising trước Hội đồng.

### 2.2. Vi phạm Quy ước Phân chia Trách nhiệm (`Phân chia/`)
* **Triệt tiêu vai trò của thành viên Khang**: Việc Slide 13 đề xuất *"distance dùng geometric pinhole method — không cần ML model, dưới 1 ms"* làm vứt bỏ mô hình AI Depth Estimation (Depth Anything V2), khiến Khang mất đóng góp AI trong sản phẩm cốt lõi.
* **Ngân sách phần cứng**: `Phân chia/README.md` (dòng 27) và `integration_pipeline_selection_protocol.md` quy định rõ chuẩn đo kiểm trên GPU rời RTX 4060 VRAM $\le 8\text{ GB}$, không có profile smartphone.

### 2.3. Bằng chứng Khoa học & Rào cản Vật lý Smartphone ADAS
* **Nhiệt độ kính lái $50^\circ\text{C}-70^\circ\text{C}$ & Thermal Throttling**: Smartphone tản nhiệt thụ động, chạy liên tục camera 1080p + 2 model AI + sạc pin sẽ vượt ngưỡng bảo vệ $45^\circ\text{C}-48^\circ\text{C}$, dẫn đến tụt xung (FPS sập từ 25 xuống 4-6 FPS) hoặc tự ngắt nguồn.
* **Hạn chế tiêu cự góc rộng $24-26\text{mm}$**: Không phát hiện được xe ở khoảng cách $70-100\text{m}$ trên cao tốc theo Thông tư 38/2024/TT-BGTVT.
* **Lỗ hổng của thuật toán Pinhole**: Sai số bùng nổ $>40\%-60\%$ khi xe xóc, phanh hoặc lên dốc do góc nghiêng Pitch/Roll biến thiên.

## 3. Khuyến nghị Định vị
* Đưa toàn bộ nội dung Mobile ADAS về đúng vị trí: **"Future Work & Post-Capstone Commercialization Vision"**.
* Khóa chặt sản phẩm bảo vệ khóa luận là hệ thống tích hợp chạy trên PC/Jetson với đầy đủ 3 phân hệ AI: UFLDv2 (Quân) + YOLOv10s ByteTrack (Triết) + Depth Anything V2 Metric Depth (Khang).
