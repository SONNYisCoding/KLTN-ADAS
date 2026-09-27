# WALKTHROUGH: SO SÁNH CÁC CÔNG NGHỆ ĐO KHOẢNG CÁCH TRONG ADAS

## 1. Mục tiêu Đã Hoàn Thành
Đã biên soạn và lưu trữ thành công tài liệu kỹ thuật chuyên đề:
👉 [SO_SANH_CONG_NGHE_DO_KHOANG_CACH_STEREO_PINHOLE_DEEP_LEARNING.md](file:///e:/KLTN-ADAS/reference/SO_SANH_CONG_NGHE_DO_KHOANG_CACH_STEREO_PINHOLE_DEEP_LEARNING.md)

Tài liệu so sánh đa chiều 3 trường phái đo khoảng cách:
1. **Stereo Vision** (Stereo Geometry, Stereo Rectification, Stereo Matching SGM/Deep Stereo).
2. **Monocular Geometric Distance Method < 1ms** (Công thức Pinhole đồng dạng & Chiếu mặt đường phẳng IPM).
3. **Monocular Deep Learning Metric Depth** (Depth Anything V2 ViT-S Metric Depth).

## 2. Các Luận Điểm Kỹ Thuật Chính Được Hệ Thống Hóa

1. **Stereo Vision**:
   - Sử dụng 2 camera, đường cơ sở $B$.
   - Ép đường cực ngang (Rectification), tính Disparity $d = x_L - x_R$, công thức $Z = \frac{f \cdot B}{d}$.
   - Kháng dao động thân xe cực tốt nhưng nặng tính toán ($20-80\text{ ms}$), phần cứng đắt tiền, dễ lệch cơ khí.
2. **Monocular Geometric Method (< 1ms)**:
   - Dùng 1 camera duy nhất, chỉ là 1 phép chia số học vô hướng sau khi YOLO trích xuất Bounding Box ($< 0.05\text{ ms}$).
   - Lỗ hổng chí mạng: Biến thiên góc Pitch khi xe phanh/xóc ($1.5^\circ - 3^\circ$) làm sai số bùng nổ $> 40\% - 65\%$, gây nguy hiểm cho tính mạng; mù vật cản lạ không có nhãn Bbox.
3. **So sánh 3 Mô hình Monocular Foundation Depth (Mục 4 mở rộng)**:
   - **Depth Anything V2 (DA-V2-S)**: Backbone DINOv2 (24.8M tham số), tiêu thụ VRAM siêu nhẹ ($1.2-1.4\text{ GB}$), tốc độ cao ($>42-50\text{ FPS}$). Fine-tune trực tiếp trên dữ liệu LiDAR ô tô. Giải mã sai số $33.91\text{m}$ trên PPTX của Khang là do nạp nhầm relative checkpoint.
   - **Metric3D / Metric3D v2**: Dùng Canonical Camera Space ($f_{canon}$) và Normal Surface Loss. Hình học 3D rất sắc nét nhưng mô hình quá nặng ($>200\text{M}$ tham số, VRAM $2.2-3.5\text{ GB}$, $\sim 15-20\text{ FPS}$), không phù hợp đa nhiệm thời gian thực.
   - **UniDepth**: Tích hợp Self-Promptable Camera tự ước lượng tiêu cự camera $K$. ViT-B quá nặng ($>86\text{M}$ tham số, VRAM $2.8\text{ GB}$, đơn nhiệm $28.6\text{ FPS}$). Khi ghép vào pipeline đa nhiệm sẽ kéo tụt FPS toàn hệ thống xuống $<10-12\text{ FPS}$.
   - Bảng đối chiếu định lượng học thuật giữa 3 mô hình.

## 3. Giá Trị Thực Tiễn
Tài liệu cung cấp nền tảng lý thuyết và số liệu thực chứng sắc bén để:
- Trả lời chất vấn của Hội đồng bảo vệ về việc lựa chọn công nghệ ước lượng khoảng cách.
- Bảo vệ định hướng kỹ thuật của đề tài: giữ vững Depth Anything V2 Metric Small làm baseline chính thức của Đỗ Khang, định vị Metric3D và UniDepth làm baseline đối chứng nâng cao.

