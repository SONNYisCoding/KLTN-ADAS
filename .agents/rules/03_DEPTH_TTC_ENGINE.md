# RULE 03: MONOCULAR DEPTH ESTIMATION & TTC COLLISION ENGINE

> **Phân hệ**: Phân hệ 3 — Ước lượng Độ sâu Đơn mục & Tính toán Thời gian Va chạm Thời gian thực.  
> **Kiến trúc cốt lõi**: Metric Depth Anything V2 (Metric ViT-S) + 1D Adaptive Kalman Filter + ISO 15623 TTC Engine.  
> **Bộ dữ liệu chuẩn**: KITTI Depth / Raw Sequences (LiDAR 64-beam Ground Truth) & CARLA / CCD.

---

## 1. Khóa Cạnh Dài Tối Đa 518px (Chống Bùng Nổ Token Vision Transformer)

- **Nguyên Lý ViT Complexity**:
  + Độ phức tạp tính toán Self-Attention trong Vision Transformer tỷ lệ thuận với bình phương số token $O(N^2)$.
- **Ràng Buộc Cứng**:
  + Kích thước ảnh đầu vào cho Metric Depth Anything V2 BẮT BỘC phải khóa cạnh dài tối đa ở mức **518 pixels** (ví dụ chuẩn KITTI: 154 x 518 pixels, tương ứng ~407 visual tokens).
  + Giữ vững độ trễ suy luận depth trên GPU NVIDIA T4 trong phạm vi **12.0 - 15.0 ms**.
  + Tuyệt đối CẤM truyền ảnh gốc full-HD (1242x375 hoặc 1920x1080) vào mạng Depth gây tràn VRAM và rớt FPS nghiêm trọng.

---

## 2. Co Ngót Bounding Box Thích Nghi (Adaptive ROI Inset)

- **Trích Xuất Độ Sâu Đối Tượng**:
  + Để loại bỏ nhiễu từ nền đường, bầu trời hoặc phương tiện phía sau xuyên qua cửa kính, BẮT BỘC co ngót Bounding Box 2D:
    * Co ngót 20% mỗi cạnh ngang: `[x1 + 0.2*w, y1, x2 - 0.2*w, y2]`.
    * Trích xuất vùng thân xe vỏ kim loại.
  + Tính trung vị tensor GPU thuần bằng `torch.median` trên vùng ROI đã co ngót để đạt độ ổn định thống kê cao nhất.

---

## 3. Hiệu Chuẩn Tuyến Tính Đối Chuẩn LiDAR 64 Tia

- Cự ly thô dự đoán từ camera đơn mục qua mạng nơ-ron phải được hiệu chuẩn với ground truth LiDAR 64 tia:
  $$\text{Z}_{\text{calib}} = \alpha \cdot \text{Z}_{\text{pred}} + \beta$$
- Các tham số $\alpha$ và $\beta$ phải được xác lập thông qua hồi quy tuyến tính trên tập validation có đo đạc LiDAR thực tế.
- Tuyệt đối CẤM nhân hệ số tùy tiện hoặc gán tĩnh cảm tính.

---

## 4. Bộ Lọc 1D Adaptive Kalman Filter & Tính Toán TTC (ISO 15623)

1. **Ma Trận Hiệp Phương Sai Đo Lường Thích Nghi $R(z)$**:
   - $R(z)$ điều chỉnh động theo khoảng cách thực đo với LiDAR:
     * Cự ly gần ($z < 15\text{m}$): $R \approx 0.05$ (độ tin cậy camera cao, bám sát số đo).
     * Cự ly xa ($z > 40\text{m}$): $R \approx 3.39$ (độ tin cậy camera giảm, tin vào quán tính động học).
2. **Cơ Chế Bảo Toàn Quán Tính (Inertial State Latching / Coasting)**:
   - Duy trì vận tốc tương đối $v_{\text{rel}}$ qua 1–3 khung hình khi số đo độ sâu tạm thời bị che khuất hoặc nhiễu, loại bỏ triệt để hiện tượng gián đoạn `TTC = None` khi xe đang chạy ổn định.
3. **Ràng Buộc Vật Lý Gia Tốc**:
   - Giới hạn gia tốc tương đối $|a| \le 6.0\text{ m/s}^2$ để triệt tiêu các cú nhảy vọt số đo bất thường.
4. **Quy Chuẩn Tính TTC Chuẩn ISO 15623**:
   - Khi vận tốc tiếp cận âm ($v_{\text{rel}} < -0.5\text{ m/s}$): $\text{TTC} = \frac{d}{-v_{\text{rel}}}$.
   - Ngưỡng cảnh báo:
     * $\text{TTC} \le 1.6\text{s}$: Kích hoạt **FCW Level 2 (Critical / Urgent)**.
     * $1.6\text{s} < \text{TTC} \le 2.7\text{s}$: Kích hoạt **FCW Level 1 (Caution / Early Warning)**.
     * $\text{TTC} > 2.7\text{s}$ hoặc $v_{\text{rel}} \ge -0.5\text{ m/s}$: Trạng thái **Safe / Non-closing**.
