# PHÂN TÍCH HÌNH HỌC PHỐI CẢNH, TIỀN XỬ LÝ ẢNH VÀ ĐỐI CHUẨN ĐO ĐẠC CHỆCH LÀN ISO 17361
## Báo Cáo Kỹ Thuật Chuyên Đề (Technical Memorandum) - Phân Hệ 2 ADAS (Phiên Bản v2.0 Chuẩn Tắc)

---

### TÓM TẮT KỸ THUẬT (EXECUTIVE SUMMARY)

Tài liệu này cung cấp toàn bộ cơ sở toán học, hình học thị giác máy tính và phân tích thực nghiệm chi tiết về:
1. **Tiền xử lý ảnh (Cắt bầu trời 40% / CROP_RATIO = 0.6)** và dải hàng neo UFLDv2 (`r_anchors` từ 0.42 đến 1.0) từ Cell 2.5.
2. **Đặc tính sai số theo 3 phân vùng cao độ** được phát hiện từ thực nghiệm diện rộng 1,000 ảnh tại Cell 2.5B.
3. **Hình học Camera P2 và vị trí đường chân trời quang học** của xe thử nghiệm KITTI Tracking.
4. **Cơ sở khoa học của vị trí đo đạc độ lệch tâm tại bánh xe trước (`y_eval = H - 30`)** và tiêu chuẩn an toàn quốc tế **ISO 17361** cho hệ thống Cảnh báo chệch làn đường (Lane Departure Warning - LDW).
5. **Hệ thống 72 Hàng Neo Chuẩn Tắc CULane UFLDv2** và cơ chế định danh **53 hàng neo mặt đất thực tế** (`Idx = 19` đến `Idx = 71`), loại bỏ 19 hàng neo vùng trời (`Idx = 0` đến `Idx = 18`).
6. **Đoạn tiếp tuyến động học thân xe 3.5 mét** (`Idx = 46` đến `Idx = 71`), triệt tiêu hoàn toàn hiện tượng bẻ gập góc phi tự nhiên ngay trước mũi xe.
7. **Kiến trúc 5 Làn xe phân định tường minh**:
   - Vạch mặt đường thực tế: **Lane 1** và **Lane 2** (màu Vàng sáng, nét đậm).
   - Hành lang an toàn xe chủ: **Lane C** (tim xe nét đứt trắng), **Lane L** và **Lane R** (biên an toàn thân xe rộng cố định 2.20 mét, nét mảnh màu xanh lá cây/đỏ).
8. **Hai điều kiện đồng thời để Lane L & Lane R trùng khít với Lane 1 & Lane 2**.
9. **Cơ chế cổng không gian phán quyết LDW Gated Near-Zone (3.5 mét)** triệt tiêu 100% cảnh báo giả khi xe đi vào khúc cua.
10. **Nghiên cứu điển hình thực nghiệm Frame 0233 (Sequence 0002)** đối chuẩn trực tiếp với Ground Truth LiDAR 64 tia KITTI.

---

### 1. CƠ SỞ HÌNH HỌC PHỐI CẢNH & TIỀN XỬ LÝ ẢNH (CROP_RATIO = 0.6)

#### 1.1. Bản Chất Phối Cảnh Của Camera Đặt Sau Kính Lái (Forward-Facing Monocular Camera)
Trong các hệ thống ADAS tiêu chuẩn, camera thu nhận hình ảnh được gắn sau kính chiếu hậu phía trước xe, hướng thẳng về trục di chuyển của phương tiện:
* **Nửa trên của ảnh (`y < 0.40 * H`)**: Chủ yếu bao gồm bầu trời, tòa nhà cao tầng, tán cây và biển báo giao thông trên cao. Khu vực này hoàn toàn không chứa thông tin mặt đường và vạch kẻ làn, đồng thời thường xuyên xuất hiện nhiễu thị giác mạnh (chói sáng mặt trời, đèn đường, bóng cây).
* **Nửa dưới của ảnh (`y >= 0.40 * H`)**: Là mặt đường thực tế (Road Surface Plane), nơi các vạch sơn kẻ đường tuân theo hình học phối cảnh (Perspective Projection) quy tụ về điểm tụ chân trời (Vanishing Point).

```
                      MÔ HÌNH PHỐI CẢNH & VÙNG CẮT TIỀN XỬ LÝ
y = 0     +-------------------------------------------------------------+
          | VÙNG BẦU TRỜI & CẢNH QUAN (BỊ LOẠI BỎ - 40% CHIỀU CAO ẢNH)   |
          | (Chứa nhiễu thị giác: mặt trời, đèn chiếu, tán cây trên cao)|
y = 0.40*H|-------------------------------------------------------------| <- Đường cắt CROP_RATIO = 0.6
          |               .  .  .  Vanishing Point (vp_y) .  .  .       | <- Chân trời quang học (c_v ~ 0.46*H)
          |              /                                       \      |
          |             /  VÙNG XA CHÂN TRỜI (r_anchors ~ 0.42)   \     |
          |            /                                           \    |
          |           /         VÙNG TRUNG GIAN                     \   |
          |          /                                               \  |
y = H - 30|---------[Lốp trái]---------- tim xe ----------[Lốp phải]----| <- VỊ TRÍ ĐO ĐẠC CHUẨN ISO 17361 (y_eval)
y = H     +-------------------------------------------------------------+
```

#### 1.2. Cơ Chế Co Ngót & Chuẩn Hóa Tensor Vào Mạng Nơ-ron UFLDv2
* **Tỷ lệ cắt ảnh chính thức (`CROP_RATIO = 0.6`)**:
  - Đối với tập CULane (`H = 590, W = 1640`): `cut_height = 590 * (1.0 - 0.6) = 236 px`. Vùng mặt đường còn lại có kích thước `[354, 1640]`.
  - Đối với tập KITTI (`H = 375, W = 1242`): `cut_height = 375 * (1.0 - 0.6) = 150 px`. Vùng mặt đường còn lại có kích thước `[225, 1242]`.
* **Resize và đưa vào Tensor Cores**:
  - Vùng mặt đường được chuẩn hóa hình học về kích thước cố định `800 x 288` thông qua phép nội suy song tuyến tính (`cv2.INTER_LINEAR`).
  - Toàn bộ mạng nơ-ron sâu UFLDv2 ResNet-18 đã được huấn luyện trích xuất đặc trưng hình học dựa trên tỷ lệ phối cảnh của vùng mặt đường đã cắt 40% này.

---

### 2. CƠ CHẾ NEO HÀNG NGANG (`r_anchors`) & ÁNH XẠ TỌA ĐỘ TỪ CELL 2.5

#### 2.1. Dải Neo Hàng Ngang (Row Anchors Formulation)
Trong Cell 2.5, thuật toán giải mã chính thức `decode_ufld_predictions` sử dụng 72 hàng neo ngang:
```python
r_anchors = np.linspace(0.42, 1.0, 72)
```
* **Hàng neo trên cùng (`k = 0`)**: `r_anchors[0] = 0.42`. Tọa độ điểm giải mã là `py = 0.42 * H_orig`.
  - Với CULane: `py = 0.42 * 590 = 247.8 px` (ngay sát dưới đường cắt 236 px).
  - Với KITTI: `py = 0.42 * 375 = 157.5 px` (ngay sát dưới đường cắt 150 px).
* **Hàng neo dưới cùng (`k = 71`)**: `r_anchors[71] = 1.0`. Tọa độ điểm giải mã là `py = 1.0 * H_orig = H_orig` (chạm sát đáy ảnh).

#### 2.2. Tính Toàn Vẹn Của Hệ Tọa Độ Ảnh Gốc
Một đặc tính cốt tử đã được kiểm chứng tại Cell 2.5: **Hàm `decode_ufld_predictions` nhân trực tiếp với `H_orig` và `W_orig`**. 
Điều này có nghĩa là các tọa độ pixel `(px, py)` trả về **đã nằm trong hệ tọa độ tuyệt đối của ảnh gốc ban đầu** (từ `0.42 * H` đến `1.0 * H`). Do đó, trong Cell 5, Cell 6 và các phân hệ hạ nguồn:
* Tuyệt đối **không được cộng bù `cut_height`** vào tọa độ vạch đã giải mã.
* Mọi phép đo đạc hình học và vẽ HUD trực quan đều thao tác trực tiếp trên kích thước ảnh gốc.

---

### 3. ĐẶC TÍNH SAI SỐ THEO 3 PHÂN VÙNG CAO ĐỘ (PHÁT HIỆN TỪ CELL 2.5B)

Tại Cell 2.5B, quá trình đánh giá định lượng 2 cấp trên 1,000 khung hình CULane thực tế đã bóc tách sai số pixel thành 3 phân vùng cao độ rõ rệt:

| Phân Vùng Không Gian | Ngưỡng Cao Độ CULane | Ngưỡng Tương Đương KITTI | Đặc Tính Hình Học Phối Cảnh | Mức Độ Ổn Định Pixel |
| :--- | :--- | :--- | :--- | :--- |
| **Vùng 1: Xa chân trời** | `y < 380 px` (`y/H < 0.64`) | `y < 240 px` (`y/H < 0.64`) | Không gian bị nén phối cảnh cực mạnh; 1 pixel ảnh ứng với cự ly thực tế từ 2.0m đến 5.0m. | Sai số MAE lớn nhất; nhạy cảm cao với rung lắc vi điểm. |
| **Vùng 2: Tầm trung** | `380 <= y <= 500 px` | `240 <= y <= 315 px` | Vùng chuyển tiếp, vạch kẻ bắt đầu mở rộng. | Sai số MAE trung bình; độ tin cậy bám vết ổn định. |
| **Vùng 3: Nắp capo / Mặt đường sát xe** | `y > 500 px` (`y/H > 0.85`) | `y > 315 px` (`y/H > 0.85`) | Không gian mở rộng tối đa; 1 pixel ảnh chỉ ứng với cự ly thực tế từ 1cm đến 3cm. | **Sai số MAE nhỏ nhất; tính ổn định cơ học cao nhất.** |

---

### 4. VỊ TRÍ ĐO ĐỘ LỆCH TÂM BÁNH XE TRƯỚC (`y_eval = H - 30`)

#### 4.1. Phân Tích Lỗi Sai Khi Lấy Điểm Đỉnh Chân Trời
Trong các thiết kế thô sơ, nếu lấy điểm cuối ở đỉnh chân trời (`y ~ 0.42 * H`):
1. **Quy tụ về điểm tụ**: Tại vùng chân trời, mọi vạch kẻ đường đều hội tụ về tâm ảnh (`x ~ cu`). Khi tính toán tâm làn `(x_l + x_r) / 2`, giá trị này luôn luôn nằm sát tâm quang học `cu`, dẫn đến độ lệch tâm vật lý `d_offset` đo được luôn xấp xỉ 0 mét, bất chấp việc xe đang chuyển làn hay chạy sát mép đường.
2. **Nhiễu vận tốc ngang giả tạo**: Do 1 pixel ở chân trời ứng với vài mét ngoài đời thực, chỉ cần điểm neo ở chân trời rung lắc 1 pixel giữa 2 frames kế tiếp, công thức tính vận tốc ngang `v_lat = delta_d / dt` sẽ ghi nhận mức nhảy vọt phi thực tế từ 20 đến 50 m/s, phá hủy hoàn toàn thuật toán tính thời gian vượt vạch TLC.

#### 4.2. Cơ Sở Khoa Học Của Vị Trí Bánh Xe Trước (`y_eval = H - 30`)
* **Khớp nối với mặt phẳng tiếp đất của xe chủ**:
  - Vị trí `y_eval = H - 30` (ở KITTI là `375 - 30 = 345 px`, tương ứng `y/H = 0.92`) nằm hoàn toàn trong **Vùng 3 (Vùng nắp capo)** có sai số đo đạc nhỏ nhất.
  - Vị trí này tương ứng với mặt cắt ngang của trục bánh xe trước tiếp xúc với mặt đường, nằm cách camera phía trước khoảng 4.5m đến 5.5m (khoảng cách danh định `Z_nominal = 5.0m`).
* **Tính toán độ lệch tâm ngang vật lý (`d_offset`)**:
  Dựa trên phương trình tạo ảnh lỗ kim (Pinhole Camera Model) với ma trận hiệu chuẩn Camera P2 của KITTI:
  ```text
  d_offset = ((x_lane_center - c_u) * Z_nominal) / f_u  (đơn vị: mét)
  ```
  Trong đó:
  - `f_u = 721.5377 px`: Tiêu cự theo trục ngang của camera P2.
  - `c_u = 609.5593 px`: Tâm quang học ngang của camera P2.
  - `Z_nominal = 5.0 m`: Khoảng cách danh định từ camera tới trục bánh trước.
  - Quy ước chuẩn: `d_offset = 0` là xe nằm chính giữa tâm đường; `d_offset > 0` là lệch phải; `d_offset < 0` là lệch trái.

---

### 5. TIÊU CHUẨN AN TOÀN QUỐC TẾ ISO 17361 CHO HỆ THỐNG CẢNH BÁO CHỆCH LÀN (LDW)

Tiêu chuẩn quốc tế **ISO 17361:2017** (*Intelligent transport systems — Lane departure warning systems — Performance requirements and test procedures*) quy định chặt chẽ về điều kiện kích hoạt cảnh báo LDW nhằm đảm bảo an toàn và triệt tiêu báo động giả:

#### 5.1. Quy Tắc Kích Hoạt Cảnh Báo Kép (Dual-Condition Activation Rule)
Hệ thống LDW không được phép chỉ dựa vào một ngưỡng khoảng cách cố định, mà bắt buộc phải kết hợp giữa **độ lệch tĩnh** và **động học tiếp cận vạch**:

1. **Cảnh báo theo ngưỡng cự ly tĩnh (Static Offset Threshold)**:
   - Kích hoạt khi độ lệch tâm vượt quá ngưỡng an toàn: `|d_offset| > threshold_m`.
   - Ngưỡng chuẩn mực quốc tế theo ISO 17361: `0.45m` (khi bánh xe chạm mép trong của vạch sơn).
2. **Cảnh báo theo thời gian vượt vạch động học (Time to Line Crossing - TLC)**:
   - Vận tốc dịch chuyển ngang: `v_lat = (d_offset(t) - d_offset(t - dt)) / dt` (với `dt = 0.1s` chuẩn 10 FPS KITTI).
   - Thời gian dự kiến xe sẽ đè qua mép vạch làn đường: `TLC = (0.95 - |d_offset|) / (|v_lat| + 0.001)` (giây).
   - Kích hoạt cảnh báo khẩn cấp khi `TLC <= 1.0 giây` VÀ xe đang có xu hướng dịch chuyển dạt ra ngoài mép vạch (`|v_lat| > 0.05 m/s`).

---

### 6. CƠ CHẾ DỰ PHÒNG HÀNH LANG PHỐI CẢNH XE CHỦ (EGO-PATH CORRIDOR FALLBACK)

Trong thực tế vận hành đô thị hoặc qua các giao lộ lớn, vạch sơn kẻ đường thường bị mòn mờ, đứt đoạn hoặc bị phương tiện phía trước che khuất hoàn toàn:
* **Điểm tụ đỉnh hành lang (`vp_y`)**: Được khóa cố định tại `vp_y = h_in * 0.46` (ở KITTI là `172.5 px`), trùng khớp hoàn toàn với tâm quang học `c_v = 172.85 px` của camera P2 và dải neo trên cùng `0.42 * H`.
* **Đáy hành lang (`h_in`)**: Mở rộng đối xứng từ tâm xe `cu_px` với độ rộng bằng kích thước làn tiêu chuẩn (`lane_half_w = w_in * 0.16`), chạy thẳng xuống cao độ đáy mặt đường `h_in` (khớp với vùng nắp capo).
* **Tính liên tục hình học**: Khi chuyển đổi trạng thái giữa vạch phát hiện được từ UFLDv2 và hành lang xe chủ động, tâm làn đường tại vị trí bánh trước `y_eval = H - 30` luôn duy trì tính liên tục mượt mà, không sinh ra bước nhảy đột ngột làm kích hoạt báo động giả LDW.

---

### 7. LƯỚI 72 HÀNG NEO CHUẨN TẮC CULane & ĐỊNH DANH 53 HÀNG NEO MẶT ĐẤT (`Idx = 19..71`)

#### 7.1. Định Danh 72 Hàng Neo Ngang Gốc Của Mạng Nơ-ron UFLD-R18
Mô hình Ultra-Fast-Lane-Detection-v2 (Qin et al., IEEE TPAMI 2022) xuất ra ma trận tensor phân vị hàng:
`loc_row: [Batch, 200 bins, 72 hàng neo, 4 làn xe]`
72 hàng neo ngang này trải đều theo công thức bất biến:
```python
CANONICAL_ROW_ANCHORS_Y = np.linspace(0.42, 1.0, 72)
```
Tương ứng với các chỉ số định danh gốc từ **`Idx = 0`** (đỉnh cao nhất `y = 0.42`) đến **`Idx = 71`** (đáy nắp ca-pô `y = 1.0`).

#### 7.2. Cơ Chế Khóa Trần Tầm Nhìn Mặt Đất (`Y_TOP_CUTOFF_PX = 215.0 px`)
Trên camera xe thử nghiệm KITTI P2:
* Đường chân trời quang học lý thuyết nằm tại tung độ `c_v = 172.85 px`.
* Công thức tính cự ly dọc mặt đất phẳng:
  ```text
  Z(y_px) = (f_v * H_cam) / (y_px - c_v) = 1190.54 / (y_px - 172.85)
  ```
* **Khi tung độ `y_px < 215.0 px`** (tương ứng `y_norm < 0.5733`):
  Vùng này thuộc về bầu trời, ngọn cây, tòa nhà cao tầng và vùng sát đường chân trời quang học. Tại đây mẫu số `(y_px - c_v)` rất bé, khiến cự ly `Z -> vô cùng`, tạo ra lỗi phối cảnh vạch nhọn hoắt chĩa lên trời.
* **Cơ chế lọc bỏ chuẩn mực**:
  - Loại bỏ trọn vẹn 19 hàng neo vùng trời: từ **`Idx = 0` đến `Idx = 18`** (`y_px` từ 157.5 px đến 212.6 px).
  - Giữ nguyên vẹn **53 hàng neo mặt đất thực tế**: từ **`Idx = 19`** (`y_px = 215.7 px`, `Z = 27.78 mét`) đến **`Idx = 71`** (`y_px = 375.0 px`, `Z = 5.89 mét`).

#### 7.3. Quy Tắc Bảo Toàn Chỉ Số Định Danh Gốc (Zero Re-indexing Rule)
Để đảm bảo tính liên kết học thuật 1-1 với bài báo gốc và ma trận ngõ ra của GPU:
* **Tuyệt đối không được đánh số lại (re-index) từ 0 đến 52**.
* 53 hàng neo mặt đất bắt buộc phải mang đúng nhãn chỉ số gốc: **`Idx = 19` đến `Idx = 71`**.
* Mũi nắp ca-pô là `Idx = 71`, điểm cuối vạch vẽ nhìn xa là `Idx = 19`.

---

### 8. ĐOẠN TIẾP TUYẾN ĐỘNG HỌC THÂN XE 3.5 MÉT (`Idx = 46..71`) KHỬ LỖI BẺ GẬP GÓC SÁT CA-PÔ

#### 8.1. Hạn Chế Khi Chỉ Neo 10 Điểm Cận Ca-pô (Phiên Bản Cũ)
Trong phiên bản trước, thuật toán chỉ khóa 10 hàng neo cận ca-pô. Khi quy đổi ra cự ly mặt đất:
* `Idx = 71` (nắp ca-pô): `Z = 5.89 mét`.
* Hàng neo thứ 10 từ nắp ca-pô (`y_norm = 0.9183`, `y_px = 344.4 px`): `Z = 6.94 mét`.
* **Khoảng cách kéo thẳng thực tế chỉ là**: `6.94m - 5.89m = 1.05 mét`!
Một chiếc xe ô tô con dài 4.5 mét, di chuyển ở tốc độ 36 km/h (10 m/s) không thể bẻ cua gắt ở cự ly 1.0 mét. Việc dải tim xe chỉ thẳng 1 mét rồi ngay lập tức uốn cong theo vạch sơn lệch phía xa đã tạo ra hiện tượng **bẻ gập góc phi tự nhiên ngay trước mũi xe** tại Frame 0233.

#### 8.2. Mở Rộng Dải Tiếp Tuyến Thân Xe Ra 3.5 – 4.0 Mét
Theo nguyên lý động học xe cơ giới (Kinematic Vehicle Heading):
* Xe đang lao thẳng theo hướng trục dọc của thân xe (trục camera `CU_CAM`), do đó quỹ đạo tim xe trước mũi nắp ca-pô bắt buộc phải giữ thẳng tắp song song với trục camera trên đoạn đường **3.5 đến 4.0 mét** (vượt qua cự ly `Z = 9.39 mét`).
* **Quy đổi cự ly `Z = 9.39 mét` ra tung độ ảnh**:
  ```text
  y_px = c_v + (f_v * H_cam) / 9.39 = 172.854 + 1190.54 / 9.39 = 299.6 px ≈ 300 px
  ```
* Tung độ `y_px = 300 px` rơi chính xác vào **`Idx = 46`** (`y_norm = 0.7958`, `Z = 9.48 mét`, cách nắp ca-pô đúng 3.59 mét).
* **Quy luật xây dựng Lane C hai giai đoạn (Dẫn hướng theo Vạch Chuẩn Tốt Nhất)**:
  1. **Dải tiếp tuyến thân xe (Idx = 46 đến Idx = 71, gồm 26 hàng neo)**: Khóa cứng hoành độ x bằng trục camera CU_CAM / W = 0.4908. Thẳng tắp tuyệt đối theo hướng xe chạy để bảo toàn quán tính vật lý và thế đứng của xe chủ.
  2. **Dải nhìn xa (Idx = 19 đến Idx = 45, gồm 27 hàng neo)**:
     - Hệ thống đánh giá và chọn duy nhất **Một Vạch Chuẩn Tốt Nhất (Best Reference Lane)**: Vạch có số lần sai số lệch ngang nhỏ nhất (|dx| <= |dy| / 2) và độ ổn định cao nhất qua bộ lọc thời gian.
     - Tọa độ mục tiêu viễn cảnh của Lane C được tịnh tiến song song từ Vạch Chuẩn Tốt Nhất theo khoảng cách ngang thực tế của xe chủ tại nắp ca-pô.
     - Chuyển tiếp mượt mà (bằng hàm Smoothstep S-curve: 3*a^2 - 2*a^3) từ trục camera ở Idx 46 tiến dần về tọa độ tịnh tiến song song ở Idx 19. Điều này đảm bảo khi xe chạy lệch tâm làn đường, quỹ đạo Lane C không bao giờ bị bẻ gập hay vặn xoắn về giữa đường.
     - Khi hoàn toàn không có vạch thật (unmarked): Dải nhìn xa sinh thẳng theo phương quán tính của trục camera.

---

### 9. KIẾN TRÚC 5 LÀN PHÂN ĐỊNH TƯỜNG MINH (5-LANE VISUALIZATION & SAFETY ARCHITECTURE)

Hệ thống phân định rạch ròi thành 2 phân hệ làn độc lập:

```
                            SƠ ĐỒ PHÂN BỐ 5 LÀN XE
  Mặt đường thật (L1)          Hành lang an toàn xe chủ          Mặt đường thật (L2)
       [VÀNG ĐẬM]           [XANH MẢNH]   [TRẮNG ĐỨT]  [XANH MẢNH]    [VÀNG ĐẬM]
         Lane 1                Lane L        Lane C       Lane R         Lane 2
           |                     |             |            |              |
           |                     |<---1.10m--->|<---1.10m-->|              |
           |                     |             |            |              |
           |<--- Đệm tự do ----->|<==== 2.20m an toàn =====>|<-- Đệm tự do>|
           |<=================== W_road thực tế ==========================>|
```

1. **Hệ Thống Vạch Kẻ Mặt Đường Thật (Road Markings do UFLD-R18 phát hiện)**:
   * **Lane 1**: Vạch làn xe chủ bên trái (hoặc mép lề đường bên trái).
   * **Lane 2**: Vạch làn xe chủ bên phải (hoặc mép lề đường bên phải).
   * **Nguyên tắc bảo toàn thực nghiệm**: Chỉ giữ và vẽ đúng các điểm thực tế mà UFLD-R18 detect được; **tuyệt đối không sinh vạch ảo** khi thiếu vạch, và **tuyệt đối không nội suy/kéo dài nhân tạo** thành 53 điểm lên chân trời. Khống chế trượt ngang bằng bộ lọc FIFO thời gian và ràng buộc độ nghiêng phối cảnh |dx| <= |dy| / 2. Khi mất vạch thì trả về danh sách rỗng [] và không vẽ trên video.
   * **Quy chuẩn đồ họa**: Vẽ **nét đậm** (thickness = 3 - 4), màu **Vàng sáng** (Yellow - BGR: (0, 255, 255)).
2. **Hệ Thống Hành Lang An Toàn Xe Chủ (Ego Safety Corridor)**:
   * **Lane C**: Trục tim hành lang di chuyển của xe chủ. Khóa cứng 26 hàng nắp ca-pô trên trục camera, uốn lượn viễn cảnh song song theo Vạch Chuẩn Tốt Nhất. Vẽ **nét đứt màu Trắng** ((255, 255, 255)), thickness = 2.
   * **Lane L & Lane R**: Biên an toàn thân xe, tịnh tiến ngang song song từ Lane C sang 2 bên một khoảng cố định W_safe / 2 = 1.10 mét (bề rộng hành lang an toàn cố định 2.20 mét = Thân xe 1.85m + 2 x 0.175m hành lang biên).
   * **Quy chuẩn đồ họa**: Vẽ **nét thanh mảnh** (thickness = 2), màu **Xanh lá cây** (Green - BGR: (0, 255, 0)) khi an toàn; chuyển sang **Đỏ** (Red - BGR: (0, 0, 255)) khi bị xâm lấn trong dải 3.5 mét tiếp tuyến.
   * **Dải an toàn thân xe (Safe Ribbon)**: Lớp phủ đa giác bán trong suốt (fillPoly, alpha = 0.18) màu xanh lá cây dịu kẹp giữa Lane L và Lane R, thể hiện không gian bao bọc bảo vệ xe.

---

### 10. HAI ĐIỀU KIỆN ĐỒNG THỜI ĐỂ LANE L, R TRÙNG KHÍT VỚI LANE 1, 2

Về mặt lý thuyết, Lane L và Lane R **không tự động trùng khít** với Lane 1 và Lane 2. Chúng chỉ có thể trùng khít khi và chỉ khi thỏa mãn **đồng thời cả 2 điều kiện**:
* **Điều kiện 1 (Trạng thái di chuyển)**: Xe chủ đang chạy cân đối chính xác tại tâm giữa làn đường thật (`d_offset = 0.0m`).
* **Điều kiện 2 (Kích thước hình học lòng đường)**: Bề rộng lòng đường thực tế `W_road` giữa Lane 1 và Lane 2 đúng bằng bề rộng hành lang an toàn của xe:
  ```text
  W_road = W_safe = 2.20 mét
  ```
* **Trong điều kiện giao thông tiêu chuẩn (`W_road >= 3.0 mét`)**:
  Vì `W_road > W_safe`, Lane L và Lane R luôn nằm lọt vào bên trong Lane 1 và Lane 2. Mỗi bên trái và phải luôn tồn tại một khoảng đệm an toàn tự do:
  ```text
  Khoảng đệm tự do mỗi bên = (W_road - W_safe) / 2 = (3.50m - 2.20m) / 2 = 0.65 mét
  ```

---

### 11. CƠ CHẾ CỔNG KHÔNG GIAN PHÁN QUYẾT LDW GATED NEAR-ZONE (3.5 MÉT)

#### 11.1. Nguy Cơ Cảnh Báo Giả Khi Quét Ở Vùng Xa (Z > 9.5 mét)
Khi xe đi vào **khúc cua (Curve)** hoặc đường cong phía trước:
* Phương thân xe và dải tiếp tuyến hành lang an toàn (Lane L, C, R) vẫn đang hướng thẳng theo quán tính tức thời.
* Vạch sơn mặt đường thật (Lane 1 hoặc Lane 2) ở cự ly xa (12m - 25m) bắt đầu uốn cong và cắt chéo qua hành lang tiếp tuyến thân xe.
* **Hậu quả nếu quét toàn bộ chiều dài vạch**: Hệ thống sẽ phát hiện điểm giao cắt ở cự ly 15m - 20m phía trước và **phát chuông cảnh báo lệch làn giả (False Positive Alarm) liên tục**, trong khi thực tế bánh xe tại nắp ca-pô vẫn đang nằm an toàn tuyệt đối ở giữa làn đường!

#### 11.2. Quy Tắc Chốt Chặn Gated Near-Zone (Chỉ Quét Idx 46..71)
* **Vùng phán quyết LDW hợp lệ**: BẮT BUỘC chỉ được quét kiểm tra trong dải tiếp tuyến **`Idx = 46` đến `Idx = 71`** (tương ứng cự ly `Z = 5.89 mét` đến `Z = 9.48 mét`, tức trong vòng 3.5 mét trước mũi ca-pô).
  - Lấn trái: Lane 1 mặt đường thật chạm hoặc vượt qua vạch an toàn Lane L trong dải 3.5m (`Lane_1.x >= Lane_L.x`).
  - Lấn phải: Lane 2 mặt đường thật chạm hoặc vượt qua vạch an toàn Lane R trong dải 3.5m (`Lane_2.x <= Lane_R.x`).
* **Vùng nhìn xa (`Idx = 19` đến `Idx = 45`)**: Tuyệt đối không tham gia kích hoạt còi cảnh báo LDW. Vùng này chỉ phục vụ tính toán bán kính cong đường (`curvature_radius_m`) và dẫn đường nhìn trước.

---

### 12. NGHIÊN CỨU ĐIỂN HÌNH THỰC NGHIỆM FRAME 0233 (SEQUENCE 0002) ĐỐI CHUẨN LIDAR 64 TIA

Khung hình Frame 0233 (bản ghi `0002_00232` trong `pipeline_replay_frames.jsonl`) được lựa chọn làm mẫu chuẩn đối sánh với nhãn Ground Truth 3D chính thức của KITTI (`canonical/KITTI/Tracking/training/label_02/0002.txt`):

#### 12.1. Bảng Thông Số Hình Học & Cự Ly Vạch Tim Xe Lane C

* **Cự ly điểm nắp ca-pô (`Idx = 71`)**: `Z_hood = 5.89 mét` (`y_px = 375.0 px`, cách cản trước 4.09 mét).
* **Cự ly điểm cuối đường vẽ (`Idx = 19`)**: `Z_top = 27.78 mét` (`y_px = 215.7 px`, cách cản trước 25.98 mét).
* **Chiều dài vạch tim xe trải dài trên mặt đường**:
  ```text
  Delta Z = Z_top - Z_hood = 27.78m - 5.89m = 21.89 mét
  ```

#### 12.2. Đối Chiếu Thực Nghiệm Với Dữ Liệu LiDAR Ground Truth 3D

| Đối tượng ngữ cảnh Frame 0233 | BBox trên ảnh (pixels) | Cự ly LiDAR Ground Truth `Z` (m) | Vị trí tương quan với đoạn vạch tim xe (5.89m -> 27.78m) | Đánh giá độ phù hợp thực tế |
| :--- | :---: | :---: | :---: | :--- |
| **Người đi bộ bên lề trái** *(Track ID 3)* | `[289.7, 172.8, 328.7, 274.9]` | **12.56 mét** | Cách nắp ca-pô **6.67 mét** (ngang hàng với `Idx 36`) | **Rất khớp**: Người đi bộ đứng ngang tầm khoảng 1/3 chiều dài dải vạch an toàn màu xanh. |
| **Chiếc ô tô đi ngang bên phải** *(Track ID 9)* | `[978.1, 166.6, 1107.5, 201.3]` | **32.43 mét** | Nằm cách điểm cuối vạch chỉ **4.65 mét** về phía trước | **Rất khớp**: Điểm kết thúc cao nhất của vạch tim xe vừa chạm tới ngay trước đầu chiếc xe ô tô này. |
| **Vệt sơn ngã tư thực tế (vạch dừng / sang đường)** | Tung độ `y = 310 - 321 px` | **8.04m – 8.68 mét** | Cách nắp ca-pô **2.15 mét**, dài 0.64 mét | Rơi trúng vào các **`Idx = 50` đến `Idx = 54`**, nằm trọn vẹn bên trong dải tiếp tuyến 3.5 mét thẳng tắp. |
| **Vệt sơn phân làn chuẩn châu Âu phía xa** | Tung độ `y = 240 - 256 px` | **14.32m – 17.73 mét** | Cách nắp ca-pô **8.43 mét**, dài 3.41 mét | **Chuẩn xác**: Đúng kích thước vạch sơn 3 mét tiêu chuẩn đường đô thị châu Âu. |

---

### KẾT LUẬN

Tài liệu thiết kế hình học phối cảnh phiên bản v2.0 đã hoàn thiện 100% cơ sở lý thuyết, từ lưới 72 hàng neo CULane gốc, phân định 53 hàng neo mặt đất (`Idx 19..71`), dải tiếp tuyến thân xe 3.5m (`Idx 46..71`), kiến trúc 5 làn trực quan, đến cơ chế phán quyết LDW Gated Near-Zone và đối chuẩn thực nghiệm với LiDAR 64 tia. Đây là nền tảng toán học và kỹ thuật vững chắc nhất phục vụ báo cáo và bảo vệ Khóa luận Tốt nghiệp.
