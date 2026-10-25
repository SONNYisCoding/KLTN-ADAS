import re
from pathlib import Path

# Paths
target_file = Path("e:/KLTN-ADAS/reference_quan/THIET_KE_THUAT_TOAN_BAM_LAN_ROBUST_VA_DAP_UNG_ISO17361.md")
table_file = Path("e:/KLTN-ADAS/scratch/table_72_rows.md")

with open(target_file, "r", encoding="utf-8") as f:
    content = f.read()

with open(table_file, "r", encoding="utf-8") as f:
    table_rows = f.read().strip()

# Section 10.3 replacement text
section_10_3_old_pattern = r"#### 10\.3\. Đồng Bộ Tuyệt Đối Cao Độ \(y, z\) Trên Đúng 72 Row Anchors Của UFLD-R18.*?(?=#### 10\.4\. Cảnh Báo Lệch Làn)"

section_10_3_new = """#### 10.3. Đồng Bộ Tuyệt Đối Cao Độ (y, z) Trên Đúng 72 Row Anchors Của UFLD-R18
- **Khắc phục lỗi vạch ảo lơ lửng / không bám mặt đường**:
  - Trước đây, vạch ảo được sinh bằng phép chia rời rạc 24 điểm (`np.linspace(1.0, 0.48, 24)`), dẫn đến việc lệch pha cao độ so với 72 hàng neo quét ngang của UFLD-R18, làm vạch có cảm giác bị "bay" hoặc đứt gãy.
  - Giải pháp chuẩn hóa: **Khóa cố định đúng 72 hàng neo quét ngang của UFLD-R18** làm hệ quy chiếu chung cho toàn bộ vạch thật, vạch ảo và phép chiếu độ sâu.
- **Quy chuẩn thứ tự hàng neo thống nhất từ nắp capo lên chân trời**:
  - Hàng neo bắt đầu từ nắp capo là `Idx = 0` (`y_norm = 1.0`, `y_px = 590 px` trên CULane, `375 px` trên KITTI) tiến dần về đường chân trời quang học là `Idx = 71` (`y_norm = 0.42`, `y_px = 247 px` trên CULane).
  - Điểm chỉ số `0` luôn là điểm tiếp xúc mặt đường gần đầu xe nhất, có độ phân giải quang học cao nhất và độ tin cậy pixel lớn nhất.
- **Mô hình hình học phối cảnh mặt đất phẳng của camera (Pinhole Flat Ground Plane Projection)**:
  - Chiều sâu mặt phẳng tiếp đất phía trước xe tại mỗi hàng neo `y` tuân theo phương trình phối cảnh:
    `Z(y) = (fu * h_cam) / (y_px - cv) = (fu * h_cam) / (y_norm * H - cv)`
    trong đó:
    + `fu`: Tiêu cự camera theo phương dọc (pixels, `721.54 px` trên KITTI P2).
    + `h_cam`: Chiều cao đặt camera so với mặt đường (`1.65m` trên KITTI).
    + `y_px`: Tung độ pixel của hàng neo (`y_norm * H`).
    + `cv`: Tung độ tâm quang học - đường chân trời quang học (`172.8 px` trên KITTI).
- **Phân tích 3 miền biên độ vật lý của mô hình hình học**:
  + **Miền 1: Mặt đường phía trước xe (`y_px > cv`)**:
    Khoảng cách pixel tới chân trời `dy = y_px - cv > 0`. Chiều sâu `Z(y)` xác định, mang giá trị dương hữu hạn. Càng gần nắp capo (`y_px -> H`), `dy` đạt cực đại dẫn đến `Z(y)` đạt cự ly tối thiểu ngay trước đầu xe (`Z_hood = 5.89m` trên KITTI).
  + **Miền 2: Đường chân trời quang học (`y_px = cv`)**:
    Tia nhìn song song tuyệt đối với mặt phẳng đường, `dy = 0`. Chiều sâu `Z(y)` tiến tới dương vô cực (`Z -> +inf`). Đây là ranh giới hội tụ của hai vạch song song vô tận.
  + **Miền 3: Bầu trời và cảnh vật trên cao (`y_px < cv`)**:
    Tia nhìn hướng lên không gian phía trên chân trời, `dy < 0`. Chiều sâu `Z(y)` mang giá trị âm phi vật lý. **Bắt buộc phải lọc bỏ toàn bộ các hàng neo `y_px <= cv` khỏi phép chiếu mặt đường** để triệt tiêu hiện tượng vạch bị lật ngược hoặc đâm thẳng lên trời.
- **Tọa độ tim xe (`lane C`) và hành lang ảo (`lane L, lane R`) đồng phẳng 100%**:
  - Trục tim xe chủ trên mặt đường phẳng luôn có tọa độ vật lý `X_c = 0`. Trên mặt phẳng ảnh, tim xe `lane C` là đường thẳng đứng đi qua tâm quang học `x_C = cu = 609.56 px`.
  - Độ lệch pixel của nửa bề rộng hành lang xe chủ `(W_corridor / 2)` tại hàng quét `y` là:
    `delta_px(y) = (W_corridor / 2) * (y_norm * H - cv) / h_cam`
  - Tọa độ hai vạch ảo `lane L` và `lane R` bám dính tuyệt đối vào mặt đường:
    `x_L(y) = cu - delta_px(y)`
    `x_R(y) = cu + delta_px(y)`
  - Đảm bảo 100% đồng phẳng mặt đường, vạch ảo mở rộng tự nhiên về phía nắp capo và hội tụ hoàn hảo về điểm chân trời `cv`.
"""

content = re.sub(section_10_3_old_pattern, section_10_3_new, content, flags=re.DOTALL)

# Section 12 text
section_12 = f"""
---

### 12. HỆ THỐNG MA TRẬN 72 HÀNG NEO UFLD-R18, HÌNH HỌC PHỐI CẢNH MẶT ĐẤT & PHƯƠNG ÁN CHUYỂN ĐỔI CULANE SANG KITTI

Nhằm hoàn thiện nền tảng toán học và cơ sở thực nghiệm vững chắc cho Phân hệ 2 (Bám làn & LDW), mục này công bố toàn bộ ma trận 72 hàng neo trích xuất thực nghiệm từ mô hình UFLDv2 ResNet-18 trên ảnh kiểm chứng CULane, phân tích sâu mô hình hình học phối cảnh mặt đất phẳng của camera và thiết lập phương án chuyển giao chuẩn xác sang tập dữ liệu KITTI.

#### 12.1. Ma Trận Tọa Độ 72 Hàng Neo Giải Mã Thực Nghiệm Từ UFLD-R18

Bảng số liệu dưới đây được trích xuất trực tiếp 100% từ mô hình UFLD-R18 chạy trên GPU với ảnh kiểm chứng CULane `ufldv2_cell2_5_verification.jpg` (ảnh 4 làn tiêu chuẩn có nhãn Ground Truth 4 dòng hợp lệ theo Rule 1 trong `AGENTS.md`). Thứ tự hàng neo được sắp xếp nghiêm ngặt từ nắp capo (`Idx = 0`) lên chân trời (`Idx = 71`):

| Idx | y_norm | y_px (CULane) | x0 (px) | x1 (px) | xc (px) | x2 (px) | x3 (px) | W_ego (px) | W_norm | Z_kitti (m) | W_kitti (px) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
{table_rows}

#### 12.2. Phân Tích Bản Chất Hình Học Qua 4 Vùng Đặc Trưng

Quan sát ma trận thực nghiệm 72 hàng neo, các quy luật thị giác máy tính và hình học phối cảnh được thể hiện rõ nét qua 4 phân vùng:

1. **Vùng 1: Cận nắp capo (`Idx = 0` đến `Idx = 15`, `y_norm` từ 1.0000 đến 0.8772)**:
   - Tại `Idx = 0` (`y_norm = 1.0`, `y_px = 590 px`): Mép sát gầm nắp capo bị khuất một phần góc nhìn, các vạch sơn xuất hiện ổn định từ `Idx = 1` (`y_norm = 0.9918`, `y_px = 585 px`).
   - Tại `Idx = 1`: Tọa độ vạch trái `x1 = 300 px`, vạch phải `x2 = 1182 px`. Khoảng cách giữa hai vạch chủ đạt cực đại: `W_ego = 882 px` (chiếm `53.78%` chiều rộng ảnh CULane 1640 px).
   - Tọa độ tim xe: `xc = (300 + 1182) / 2 = 741 px`.

2. **Vùng 2: Quan sát chính mặt đường (`Idx = 16` đến `Idx = 50`, `y_norm` từ 0.8690 đến 0.5907)**:
   - Đây là dải quan sát tối ưu nhất của mô hình, phát hiện đầy đủ cả 4 làn: Làn 0 (biên ngoài trái), Làn 1 (trái chủ), Làn 2 (phải chủ), Làn 3 (biên ngoài phải).
   - Bề rộng làn xe chủ `W_ego` thu hẹp đều đặn từ `566 px` xuống `171 px` theo đúng tính chất thu nhỏ phối cảnh nón (foreshortening).
   - Tính song song hình học 3D được bảo toàn xuất sắc: Khoảng cách giữa Làn 0 và Làn 1 xấp xỉ bằng bề rộng `W_ego`, khoảng cách giữa Làn 2 và Làn 3 cũng xấp xỉ `W_ego`.

3. **Vùng 3: Đỉnh cự ly quan sát xa (`Idx = 51` đến `Idx = 63`, `y_norm` từ 0.5825 đến 0.4854, `y_px = 286 px`)**:
   - Tại `Idx = 63` (hàng neo cao nhất mà mô hình phát hiện được cả hai vạch chủ): `x1 = 730 px`, `x2 = 795 px`.
   - Khoảng cách giữa hai vạch chủ tại đỉnh xa là: `W_ego = 65 px` (chiếm `3.96%` chiều rộng ảnh).
   - Tọa độ tim xe tại đỉnh xa: `xc = (730 + 795) / 2 = 762 px`.
   - **Độ dao động tim xe trên ảnh 2D**: Trong suốt toàn bộ chiều dọc từ nắp capo (`xc = 741 px`) lên đến đỉnh xa (`xc = 762 px`), tọa độ tim xe chỉ dạt ngang vỏn vẹn `21 pixels` (tương đương `1.28%` chiều rộng ảnh). Điều này chứng minh trục tim đường chạy thẳng tắp dọc theo trục quang học camera.

4. **Vùng 4: Vùng chân trời và bầu trời (`Idx = 64` đến `Idx = 71`, `y_norm` từ 0.4772 đến 0.4200, `y_px` từ 281 đến 247 px)**:
   - Các vạch sơn quy tụ vào điểm tụ và mờ dần do giới hạn phân giải quang học.
   - Tại `Idx = 71` (`y_norm = 0.42`, `y_px = 247 px`): Nằm sát đường chân trời quang học của CULane, không còn vạch sơn mặt đường hợp lệ.

#### 12.3. Mô Hình Hình Học Phối Cảnh Mặt Đất Phẳng & Chiều Sâu Z(y)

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

3. **Công thức bề rộng làn pixel trên ảnh (Pixel Lane Width Formula)**:
   Từ mô hình phối cảnh nón, bề rộng pixel nhìn thấy của một làn đường có độ rộng vật lý `W_lane` (mét) tại cao độ `y` được tính bởi:
   `W_pixel(y) = (W_lane / Z(y)) * fu`
   Thay phương trình `Z(y)` vào:
   `W_pixel(y) = (W_lane / ((fu * h_cam) / (y_px - cv))) * fu = (W_lane / h_cam) * (y_px - cv)`
   Phương trình này chỉ rõ:
   - Trên mặt đất phẳng, bề rộng pixel của làn đường **tỷ lệ tuyến tính tuyệt đối với khoảng cách pixel tới đường chân trời `dy = y_px - cv`**.
   - Tại nắp capo: `dy` lớn nhất -> bề rộng pixel cực đại (882 px trên CULane, 428.9 px trên KITTI).
   - Tại đỉnh xa quan sát được (`Idx = 63` trên CULane, `y_px = 286 px`): khoảng cách giữa Lane 1 và Lane 2 đo được là `65 px` do vạch kẻ hữu hạn trước đầu xe (~50m) chứ chưa kéo dài tới vô cực.

#### 12.4. Phương Án Chuyển Đổi Từ CULane Sang KITTI (Cross-Dataset Metric Transfer)

Một sai lầm phổ biến là mang trực tiếp khoảng cách pixel thô từ bộ dữ liệu CULane (`1640 x 590 px`) sang áp đặt cho bộ dữ liệu KITTI (`1242 x 375 px`). Nếu lấy bề rộng `882 px` đặt vào ảnh KITTI, làn xe sẽ chiếm tới `882 / 1242 = 70.9%` chiều rộng toàn cảnh, dẫn đến việc vạch làn phình to bất thường và đè bẹp lên vỉa hè hai bên đường.

Phương án giải quyết chuẩn tắc công nghiệp ADAS là **Chuyển giao thông qua Hệ quy chiếu Vật lý Mặt đất (Metric Ground Plane Transfer)**:

1. **Chuẩn hóa thông số nội/ngoại camera KITTI P2**:
   - Độ phân giải: `W_kitti = 1242 px`, `H_kitti = 375 px`.
   - Tiêu cự: `fu = 721.54 px`, `fv = 721.54 px`.
   - Điểm quang học: `cu = 609.56 px`, `cv = 172.8 px`.
   - Chiều cao đặt camera: `h_cam = 1.65 mét`.

2. **Quy đổi bề rộng làn chuẩn mực trên KITTI**:
   Áp dụng bề rộng tiêu chuẩn quốc tế `W_lane = 3.50 mét` (hoặc bề rộng hành lang xe chủ `W_corridor = 2.50 mét` cho xe con sedan):
   `W_kitti(y) = (W_lane / h_cam) * (y_norm * H_kitti - cv) = (3.50 / 1.65) * (y_norm * 375 - 172.8) = 2.1212 * dy_kitti`
   - Tại nắp capo KITTI (`y_norm = 1.0`, `y_px = 375 px`): `dy_kitti = 202.2 px` -> `W_kitti = 428.9 px` (chiếm `34.53%` chiều rộng ảnh KITTI, hoàn toàn tương thích với phối cảnh lòng đường đô thị).
   - Tại cự ly `Z = 20m` (`dy_kitti = 59.5 px`): `W_kitti = 126.2 px` (chiếm `10.16%` ảnh).
   - Tại cự ly `Z = 50m` (`dy_kitti = 23.8 px`): `W_kitti = 50.5 px` (chiếm `4.07%` ảnh).

3. **Tính chất bảo toàn phối cảnh tương đương (Normalized Perspective Invariance)**:
   Cả CULane và KITTI đều tuân theo cùng một quy luật tỷ lệ co ngót phối cảnh:
   - Tại nắp capo: Bề rộng chiếm từ `34.5%` (KITTI) đến `53.8%` (CULane) chiều rộng ảnh tùy thuộc góc mở FOV và chiều cao đặt camera.
   - Tại cự ly xa (~50m): Cả hai đều hội tụ về khoảng `3.9%` đến `4.1%` chiều rộng ảnh.

#### 12.5. Thuật Toán Tổng Hợp 4 Làn Chuẩn Từ 1 Làn Tốt Nhất (Single Best Lane Synthesis)

Dựa trên ma trận 72 hàng neo chuẩn và mô hình bề rộng phối cảnh `W_px(y)`, hệ thống triển khai thuật toán tổng hợp 4 làn đối xứng và song song hoàn hảo trong mọi tình huống khiếm khuyết vạch:

1. **Trường hợp phát hiện Làn 1 (Vạch trái chủ)**:
   - Vạch phải chủ: `x_R(y) = x_1(y) + W_px(y)`
   - Tim xe chủ: `x_C(y) = x_1(y) + W_px(y) / 2`
   - Vạch biên ngoài trái: `x_0(y) = x_1(y) - W_px(y)`
   - Vạch biên ngoài phải: `x_3(y) = x_R(y) + W_px(y)`

2. **Trường hợp phát hiện Làn 2 (Vạch phải chủ)**:
   - Vạch trái chủ: `x_L(y) = x_2(y) - W_px(y)`
   - Tim xe chủ: `x_C(y) = x_2(y) - W_px(y) / 2`
   - Vạch biên ngoài trái: `x_0(y) = x_L(y) - W_px(y)`
   - Vạch biên ngoài phải: `x_3(y) = x_2(y) + W_px(y)`

3. **Trường hợp phát hiện Làn 0 (Vạch biên ngoài trái)**:
   - Vạch trái chủ: `x_L(y) = x_0(y) + W_px(y)`
   - Vạch phải chủ: `x_R(y) = x_0(y) + 2 * W_px(y)`
   - Tim xe chủ: `x_C(y) = x_0(y) + 1.5 * W_px(y)`
   - Vạch biên ngoài phải: `x_3(y) = x_0(y) + 3 * W_px(y)`

4. **Trường hợp phát hiện Làn 3 (Vạch biên ngoài phải)**:
   - Vạch phải chủ: `x_R(y) = x_3(y) - W_px(y)`
   - Vạch trái chủ: `x_L(y) = x_3(y) - 2 * W_px(y)`
   - Tim xe chủ: `x_C(y) = x_3(y) - 1.5 * W_px(y)`
   - Vạch biên ngoài trái: `x_0(y) = x_3(y) - 3 * W_px(y)`

5. **Trường hợp mất hoàn toàn cả 4 vạch (Đường không vạch / Ngã tư)**:
   - Tim xe chủ: `x_C(y) = cu = 609.56 px` (khóa cứng trục quang học)
   - Vạch trái ảo: `x_L(y) = cu - W_px(y) / 2`
   - Vạch phải ảo: `x_R(y) = cu + W_px(y) / 2`

**Ưu điểm vượt trội**: Toàn bộ các điểm neo của 4 làn (Làn 0, 1, C, 2, 3) đều chia sẻ chung một danh sách 72 cao độ `y` và có cùng cự ly chiều sâu `Z(y)` trùng khít tuyệt đối với lưới quét của UFLD-R18, triệt tiêu 100% hiện tượng vạch bị lệch pha, lơ lửng hoặc đứt gãy.
"""

# Check if section 12 already exists or append
if "### 12. HỆ THỐNG MA TRẬN 72 HÀNG NEO" in content:
    # replace section 12
    content = re.sub(r"### 12\. HỆ THỐNG MA TRẬN 72 HÀNG NEO.*", section_12.strip(), content, flags=re.DOTALL)
else:
    content = content.rstrip() + "\n" + section_12

# Check ZERO-DOLLAR rule
dollar_matches = re.findall(r"\$", content)
if dollar_matches:
    print(f"WARNING: Found {len(dollar_matches)} dollar signs! Removing them...")
    content = content.replace("$", "")
else:
    print("ZERO-DOLLAR RULE VERIFIED: 0 dollar signs found in content.")

with open(target_file, "w", encoding="utf-8") as f:
    f.write(content)

print(f"Successfully updated {target_file}")
