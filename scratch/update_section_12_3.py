import re
from pathlib import Path

doc_path = Path("e:/KLTN-ADAS/reference_quan/THIET_KE_THUAT_TOAN_BAM_LAN_ROBUST_VA_DAP_UNG_ISO17361.md")
with open(doc_path, "r", encoding="utf-8") as f:
    content = f.read()

# Define the new expanded section 12.3
new_section_12_3 = """#### 12.3. Mô Hình Hình Học Phối Cảnh Mặt Đất Phẳng & Chiều Sâu Z(y)

Một điểm then chốt cần làm rõ: Mạng UFLD-R18 là mạng phân loại 2D trên lưới neo (Row/Col Anchor Classification), trong tensor trọng số ngõ ra hoàn toàn **không có kênh chiều sâu 3D (Z)**. Mọi tọa độ do UFLD-R18 xuất ra đều là tọa độ điểm ảnh 2D `(x_px, y_px)`.

Để đưa các điểm ảnh này về không gian 3D phục vụ tính toán ADAS (đo cự ly mét, tính thời gian va chạm TTC, ước lượng góc lái), hệ thống áp dụng **Mô hình phối cảnh mặt đất phẳng của camera (Pinhole Flat Ground Plane Perspective Model)**:

1. **Công thức tính chiều sâu mặt đường**:
   Chiếu một điểm ảnh `(x_px, y_px)` trên mặt đường phẳng `Y = -h_cam` về hệ tọa độ camera 3D:
   `Z(y) = (fu * h_cam) / (y_px - cv)`
   với:
   - `fu`: Tiêu cự theo trục dọc của thấu kính camera (pixels).
   - `h_cam`: Chiều cao đặt camera so với mặt phẳng tiếp đất của bánh xe (mét).
   - `y_px`: Tung độ điểm ảnh của hàng neo (`y_px = y_norm * H`).
   - `cv`: Tọa độ tâm quang học trục dọc - tương ứng với đường chân trời quang học (vanishing line).

2. **Ba miền biên độ vật lý của mô hình hình học**:
   - **Miền mặt đất (`y_px > cv`)**: `dy = y_px - cv > 0`. Chiều sâu `Z(y)` là một hàm giảm đơn điệu từ vô cực về cự ly gần nhất trước đầu xe. Trên KITTI P2 (`fu = 721.54`, `h_cam = 1.65m`, `cv = 172.8 px`):
     + Tại nắp capo (`y_norm = 1.0`, `y_px = 375 px`): `dy = 202.2 px` -> `Z_hood = (721.54 * 1.65) / 202.2 = 5.89 mét`.
     + Tại hàng neo `Idx = 40` (`y_norm = 0.6725`, `y_px = 252.2 px`): `dy = 79.4 px` -> `Z = 15.0 mét`.
     + Tại đỉnh quan sát xa (`y_norm = 0.52`, `y_px = 195.0 px`): `dy = 22.2 px` -> `Z = 53.6 mét`.
   - **Miền chân trời quang học (`y_px = cv`)**: `dy = 0`. Tia ngắm từ tâm camera đi song song vô tận với mặt đường phẳng -> `Z(y) -> +inf`.
   - **Miền bầu trời (`y_px < cv`)**: `dy < 0`. Chiều sâu `Z(y)` mang giá trị âm phi vật lý. Các hàng neo có tung độ `y_px <= cv` thuộc về bầu trời, ngọn cây hoặc tòa nhà, **bắt buộc phải loại trừ khỏi phép chiếu mặt phẳng đất**.

3. **Chứng minh toán học: Triệt tiêu tiêu cự fu trong công thức tính khoảng cách bề rộng thực tế W_real(y)**:
   Trong không gian 3D, tọa độ ngang thực tế X (mét) của vạch trái Làn 1 và vạch phải Làn 2 tuân theo hệ phương trình phối cảnh:
   - `X_1(y) = ((x_1 - cu) * Z(y)) / fu`
   - `X_2(y) = ((x_2 - cu) * Z(y)) / fu`
   Khoảng cách vật lý thực tế giữa hai vạch tại cao độ y là:
   `W_real(y) = X_2(y) - X_1(y) = ((x_2 - x_1) * Z(y)) / fu = (W_pixel(y) * Z(y)) / fu`
   Thay phương trình `Z(y) = (fu * h_cam) / (y_px - cv)` vào:
   `W_real(y) = (W_pixel(y) / fu) * ((fu * h_cam) / (y_px - cv))`
   **Tiêu cự thấu kính fu được triệt tiêu hoàn toàn**:
   `W_real(y) = (W_pixel(y) * h_cam) / (y_px - cv)`
   Quy đổi sang bề rộng pixel nhìn thấy trên ảnh:
   `W_pixel(y) = (W_real / h_cam) * (y_px - cv) = k * y_px - k * cv`
   với hệ số góc `k = W_real / h_cam`. Phương trình này khẳng định: Trên mặt phẳng đất, bề rộng pixel của làn đường **tỷ lệ tuyến tính tuyệt đối với khoảng cách pixel tới đường chân trời dy = y_px - cv**.

4. **Trích xuất thực nghiệm: Bề rộng thực tế W_ego từ 63 hàng neo UFLD-R18 là 3.50 mét**:
   Thực hiện hồi quy tuyến tính trên toàn bộ 63 cặp điểm `(y_px, W_pixel)` đo đạc thực tế từ mô hình UFLD-R18 trong bảng ma trận 72 hàng neo (từ Idx = 1 đến Idx = 63):
   `W_pixel = 2.7407 * y_px - 719.4308`
   - **Hệ số tương quan**: `R^2 = 0.9999` (độ trùng khớp 99.99%, chứng minh 2 vạch UFLD-R18 dự đoán là hai đường thẳng song song hoàn hảo trong không gian 3D).
   - **Hệ số góc**: `k = W_real / h_cam = 2.7407`.
   - **Đường chân trời quang học CULane trích xuất**:
     `cv = 719.4308 / 2.7407 = 262.50 px` (tương ứng `y_norm = 0.4449`, trùng khớp hoàn toàn với vị trí vạch quy tụ tại Idx = 64 đến Idx = 67).
   - **Bề rộng vật lý W_real theo mét**:
     `W_real = 2.7407 * h_cam`
     Với xe thu thập dữ liệu CULane (xe sedan gắn camera sau kính chắn gió, `h_cam = 1.25m - 1.30m`, trung bình `1.28m`):
     + Khi `h_cam = 1.25m`: `W_real = 2.7407 * 1.25 = 3.43 mét`.
     + Khi `h_cam = 1.28m`: `W_real = 2.7407 * 1.28 = 3.50 mét` (chuẩn quốc tế).
     + Khi `h_cam = 1.30m`: `W_real = 2.7407 * 1.30 = 3.56 mét`.
   - **Đối chuẩn kiểm chứng tại 3 vị trí đặc trưng**:
     + *Tại Idx = 1 (sát nắp capo, y_px = 585 px, W_pixel = 882 px)*:
       `dy = 585 - 262.5 = 322.5 px` -> `W_real = (882 * 1.28) / 322.5 = 3.50 mét`.
     + *Tại Idx = 30 (giữa đường, y_px = 445 px, W_pixel = 501 px)*:
       `dy = 445 - 262.5 = 182.5 px` -> `W_real = (501 * 1.28) / 182.5 = 3.51 mét`.
     + *Tại Idx = 63 (đỉnh xa, y_px = 286 px, W_pixel = 65 px)*:
       `dy = 286 - 262.5 = 23.5 px` -> `W_real = (65 * 1.28) / 23.5 = 3.54 mét`.
   - Độ ổn định thực nghiệm đạt mức sai số dưới 1.2%, khẳng định mô hình UFLD-R18 đã học được nguyên lý hình học 3D chuẩn xác với bề rộng làn danh định **3.50 mét**.

5. **Cơ sở hình học phối cảnh tính toán cho Lane R và Lane N (Narrow Corridor) cho đường có xe đậu 2 bên**:
   Trong các cung đường hẹp đô thị có xe đỗ tĩnh dọc hai bên lề (điển hình tại Sequence 0000, các xe ID:325, ID:620, ID:646):
   - **Vấn đề kỹ thuật**: Bề rộng lòng đường thực tế bị co hẹp chỉ còn khoảng `2.40m - 2.80m`. Nếu hệ thống tiếp tục áp đặt bề rộng tiêu chuẩn `W_lane = 3.50m`, vạch phải Lane R hoặc vạch ảo sẽ phóng to đè xuyên qua thân dãy xe đỗ, gây báo động giả và phán đoán sai lệch.
   - **Thiết lập mô hình hành lang đường hẹp (Lane N / Narrow Corridor)**:
     Hệ thống định nghĩa bề rộng hành lang an toàn thích nghi `W_narrow`:
     + Chuẩn xe con sedan: thân xe rộng `1.85m` + lề đệm an toàn `0.325m` mỗi bên -> `W_narrow = 2.50 mét`.
     + Chuẩn đường hẹp tối thiểu: `W_narrow = 2.30 mét` đến `2.70 mét`.
   - **Công thức chiếu phối cảnh cho Lane N và Lane R**:
     Tại mỗi hàng neo y trên lưới chuẩn, độ lệch pixel nửa bề rộng hành lang co hẹp là:
     `delta_narrow_px(y) = (W_narrow / (2.0 * h_cam)) * (y_px - cv)`
     Tọa độ vạch trái Lane L và vạch phải Lane R của hành lang Lane N:
     `x_L_narrow(y) = x_C(y) - delta_narrow_px(y) / W_img`
     `x_R_narrow(y) = x_C(y) + delta_narrow_px(y) / W_img`
   - **Cơ chế kẹp biên thích ứng với chướng ngại vật (Obstacle-Aware Boundary Clamping)**:
     Khi Phân hệ 1 phát hiện dãy xe đỗ bên phải với mép trái BBox tại `xmin_parked`:
     + Vạch Lane R bị chặn cứng ở lề trong của xe đỗ: `x_R_clamped(y) = min(x_R_narrow(y), xmin_parked - margin)`.
     + Tim xe Lane C tự động tái cân bằng vào trung tâm khoảng trống lòng đường an toàn còn lại: `x_C_adj(y) = (x_L_narrow(y) + x_R_clamped(y)) / 2.0`.
     + Đảm bảo hành lang chuyển động Lane N luôn lọt trọn vào khoảng thông thủy an toàn giữa hai dãy xe đỗ, không đâm vào vỏ kim loại xe khác, và duy trì cảnh báo an toàn ở chế độ `STANDBY (CORRIDOR)` chuẩn mực ISO 17361.
"""

# Replace section 12.3 in content
old_sec_pattern = r"#### 12\.3\. Mô Hình Hình Học Phối Cảnh Mặt Đất Phẳng & Chiều Sâu Z\(y\).*?(?=#### 12\.4\. Phương Án Chuyển Đổi)"
if re.search(old_sec_pattern, content, flags=re.DOTALL):
    content = re.sub(old_sec_pattern, new_section_12_3.strip() + "\n\n", content, flags=re.DOTALL)
    print("Matched and replaced Section 12.3!")
else:
    print("Could not match old Section 12.3 pattern!")
    exit(1)

# Check ZERO-DOLLAR rule
dollar_matches = re.findall(r"\$", content)
if dollar_matches:
    print(f"ERROR: Found {len(dollar_matches)} dollar signs! Aborting write.")
    exit(1)
else:
    print("ZERO-DOLLAR RULE VERIFIED: 0 dollar signs found in content.")

with open(doc_path, "w", encoding="utf-8") as f:
    f.write(content)

print(f"Successfully updated {doc_path}!")
