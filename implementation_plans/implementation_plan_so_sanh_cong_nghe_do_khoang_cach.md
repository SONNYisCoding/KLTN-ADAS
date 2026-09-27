# KẾ HOẠCH TRIỂN KHAI: BIÊN SOẠN TÀI LIỆU KỸ THUẬT SO SÁNH CÁC CÔNG NGHỆ ĐO KHOẢNG CÁCH TRONG ADAS

## 1. Mục tiêu
* Biên soạn một tài liệu kỹ thuật chuyên đề chuẩn mực: `SO_SANH_CONG_NGHE_DO_KHOANG_CACH_STEREO_PINHOLE_DEEP_LEARNING.md` tại thư mục `reference/`.
* Hệ thống hóa, phân tích so sánh chuyên sâu 3 trường phái đo khoảng cách / độ sâu trong hệ thống ADAS:
  1. **Stereo Vision** (Stereo Geometry + Stereo Matching qua 2 camera).
  2. **Monocular Geometric Distance Method < 1ms** (Công thức hình học lỗ kim / giả định mặt đường phẳng từ 1 camera).
  3. **Monocular Deep Learning Depth Estimation** (Depth Anything V2 Metric - mô hình được chọn trong đề cương đồ án).
* Làm rõ bản chất toán học, yêu cầu phần cứng, độ trễ thời gian thực, sai số khi xe vận hành thực tế (Pitch/Roll), và lý giải vì sao Đề cương [FA26AI50](file:///e:/KLTN-ADAS/FA26AI50_Real-time%20Vision-Based%20Lane%20Detection,%20Object%20Detection,%20and%20Collision%20Warning%20System%20for%20Driver%20Assistance_Huynx23_trungnq46.md) chọn mô hình Deep Learning Metric Depth cho thành viên Đỗ Khang.

## 2. Cấu trúc Tài liệu Đã Hoàn Thiện
1. **Tổng quan 3 Trường phái Đo khoảng cách trong Thị giác Máy tính ADAS**.
2. **Phân tích Chuyên sâu Stereo Vision (Stereo Geometry & Stereo Matching)**:
   - Hình học đối cực (Epipolar Geometry), nắn chỉnh ảnh (Stereo Rectification), baseline $B$.
   - Thuật toán khớp ảnh (SGM, Deep Stereo) và công thức tam giác đạc $Z = \frac{f \cdot B}{d}$.
   - Ưu nhược điểm phần cứng (Genlock, rung lắc cơ khí, chi phí tính toán).
3. **Phân tích Chuyên sâu Monocular Geometric Distance Method (< 1ms)**:
   - Công thức kích thước đối tượng chuẩn ($Z = \frac{f \cdot H}{h}$) và hình chiếu mặt đường phẳng (Flat-ground IPM).
   - Vì sao đạt tốc độ $< 1\text{ms}$ (phép chia đại số sau YOLO).
   - Các lỗ hổng chí mạng: bùng nổ sai số khi xe lắc (Pitch/Roll), mù vật thể lạ, ảo ảnh kích thước.
4. **Phân tích Chuyên sâu 3 Mô hình Monocular Metric Depth Nổi bật**:
   - **Depth Anything V2 (NeurIPS 2024 / HKU & ByteDance)**: DINOv2 ViT-S, 24.8M tham số, VRAM $1.2-1.4\text{ GB}$, FPS $>42-50$, giải mã sai số $33.91\text{m}$.
   - **Metric3D / Metric3D v2 (ICCV 2023 / IEEE TPAMI 2024 / ByteDance)**: Canonical Camera Space ($f_{canon}$), Normal-guided loss, VRAM $>2.5\text{ GB}$, $\sim 15-20\text{ FPS}$.
   - **UniDepth (CVPR 2024 Highlight / ETH Zürich & INSAIT)**: Self-promptable camera module, ViT-B $>86\text{M}$ tham số, VRAM $2.8\text{ GB}$, kéo tụt FPS pipeline $<12\text{ FPS}$.
   - Bảng so sánh trực diện 3 mô hình Monocular Depth Foundation.
5. **Bảng Đối chiếu So sánh Kỹ thuật Đa Chiều Toàn diện**.
6. **Ý nghĩa Học thuật đối với Đồ án Tốt nghiệp & Đề cương FA26AI50**.

## 3. Các bước thực hiện
- [x] Soạn thảo và lưu trữ tài liệu `reference/SO_SANH_CONG_NGHE_DO_KHOANG_CACH_STEREO_PINHOLE_DEEP_LEARNING.md`.
- [x] Mở rộng Mục 4 với phân tích chi tiết, số liệu thực chứng của Depth Anything V2, Metric3D, UniDepth.
- [x] Cập nhật walkthrough `implementation_plans/walkthrough_so_sanh_cong_nghe_do_khoang_cach.md`.
- [ ] Báo cáo kết quả và tóm tắt với người dùng.

