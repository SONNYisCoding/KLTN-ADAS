# KIẾN TRÚC HỆ THỐNG LÀN ĐA TẦNG (0, 1, 2, 3, C, L, R) & CƠ CHẾ PHÁN QUYẾT LDW GATED NEAR-ZONE V2.0

> **Tài liệu Kỹ thuật Chuyên sâu Phân hệ 2 (Lane Detection & Integration Architecture)**  
> **Tác giả & Đơn vị thực hiện**: Nhóm Đề tài Khóa luận Tốt nghiệp KLTN-ADAS (FA26AI50 - GFA26AI09)  
> **Mã module tham chiếu**: `QU-12` (ActiveLaneAdapter & Integrated Pipeline Replay)  
> **Tệp mã nguồn tương ứng**: [reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md](file:///e:/KLTN-ADAS/reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md) (Cell 6 & Cell 7)  
> **Quy chuẩn tuân thủ**:
> - Tiêu chuẩn Quốc tế: **ISO 17361:2017 / 2019** (Hệ thống Cảnh báo Chệch làn đường - LDW).
> - Tiêu chuẩn Mô hình Deep Learning: **UFLDv2 Hybrid Anchor TPAMI 2022** (Qin et al.).
> - Quy định Đề tài: **Rule 1 (Zero Mock), Rule 4.9 & 4.10 (Pure PyTorch & Zero Facade), Rule 5.14 (Canonical Anchor Order)** trong `AGENTS.md`.

---

## 1. TỔNG QUAN BÀI TOÁN & SỰ CẦN THIẾT CỦA KIẾN TRÚC PHÂN TÁCH 2 TẦNG

Trong các hệ thống ADAS công nghiệp thực tế (như Mobileye EyeQ, Tesla Autopilot, comma.ai openpilot), việc gộp chung "Vạch kẻ đường trên mặt đất" và "Hành lang chuyển động của xe" thành một khái niệm duy nhất là nguyên nhân trực tiếp dẫn đến thất bại trong vận hành đô thị:
1. **Khi vạch kẻ đường bị mòn, mờ hoặc đứt quãng**: Nếu hệ thống chỉ bám vạch, xe sẽ mất phương hướng, làm sụp đổ các phân hệ sau (như FCW và ACC).
2. **Khi tự ý sinh vạch ảo song song trong thuật toán vạch**: Nếu hệ thống cố tình vẽ thêm một vạch kẻ đường giả lập để "bù" vào bên bị mất, hệ thống đã làm méo mó hiện trạng hạ tầng giao thông thực tế, vi phạm Điều khoản 5.2 của ISO 17361 (Chỉ phát cảnh báo chệch làn khi có vạch kẻ đường nhìn thấy được).
3. **Khi xe đi vào khúc cua hoặc chuyển làn**: Vùng nhìn xa của vạch kẻ đường tự nhiên cắt qua hướng di chuyển của xe chủ, gây ra báo động giả (False Alarms) inh ỏi.

Để giải quyết triệt để bài toán này, Phân hệ 2 thiết lập **Kiến trúc Hệ thống Làn Đa Tầng v2.0**, bóc tách độc lập và minh bạch 2 tầng dữ liệu:

```
+----------------------------------------------------------------------------------------------------+
|                       KIẾN TRÚC HỆ THỐNG LÀN ĐA TẦNG KLTN-ADAS V2.0                                 |
+----------------------------------------------------------------------------------------------------+
|                                                                                                    |
|  [TẦNG 1: THỰC THỂ HẠ TẦNG (INFRASTRUCTURE MARKINGS)] - Trích xuất từ Deep Learning UFLDv2        |
|  ------------------------------------------------------------------------------------------------  |
|      Làn 0 (Left-Outer)   |   Làn 1 (Left-Ego)   |   Làn 2 (Right-Ego)   |   Làn 3 (Right-Outer)       |
|      [81 Cột neo dọc]     |   [72 Hàng neo ngang]|   [72 Hàng neo ngang] |   [81 Cột neo dọc]          |
|      (Vạch biên trái ngoài)|   (Vạch biên trái xe)|   (Vạch biên phải xe) |   (Vạch biên phải ngoài)   |
|                                                                                                    |
|                                         ▲                 ▲                                        |
|                                         │                 │                                        |
|                   ┌─────────────────────┴─────────────────┴─────────────────────┐                  |
|                   │  Chọn 01 Vạch Chuẩn Tốt Nhất (Best Reference Lane Selection)│                  |
|                   └─────────────────────────────┬───────────────────────────────┘                  |
|                                                 │                                                  |
|                                                 ▼                                                  |
|  [TẦNG 2: HÀNH LANG ĐỘNG HỌC XE CHỦ (KINEMATIC EGO CORRIDOR)] - Sinh tự động theo Pinhole Camera   |
|  ------------------------------------------------------------------------------------------------  |
|                Lane L (Left Bound)  ◄───  Lane C (Centerline)  ───►  Lane R (Right Bound)          |
|                Khổ an toàn trái           Tim hành lang xe chủ       Khổ an toàn phải              |
|                (-1.10 mét từ C)           (Smoothstep S-curve)       (+1.10 mét từ C)              |
|                                                                                                    |
|                                                 ▼                                                  |
|  [CƠ CHẾ PHÁN QUYẾT LDW GATED NEAR-ZONE] - Độc quyền trong cự ly 3.5m tiếp xúc mặt đường          |
|  Chỉ quét kiểm tra sự giao cắt giữa (Làn 1 vs Lane L) và (Làn 2 vs Lane R) tại Idx 46..71         |
|  Triệt tiêu 100% cảnh báo giả vùng nhìn xa (Idx 19..45) theo chuẩn ISO 17361                       |
+----------------------------------------------------------------------------------------------------+
```

---

## 2. TẦNG 1: THỰC THỂ HẠ TẦNG VẬT LÝ (`0`, `1`, `2`, `3`)

### 2.1. Bản Chất Tensor Trích Xuất Từ Mạng Nơ-ron UFLDv2
Mô hình Ultra-Fast-Lane-Detection-v2 (Qin et al., IEEE TPAMI 2022) chạy suy luận thuần PyTorch trên GPU Turing T4, nạp tệp trọng số chính thức `culane_res18.pth` (53.4 MB, 128 keys).
- **Tính Duy Nhất Của Chuẩn 91.224 Phần Tử**:
  - Tầng Linear cuối cùng `cls.3.weight` có kích thước cố định vật lý là `[91224, 2048]`. Ngõ ra của mạng luôn luôn trả về chính xác **duy nhất 91.224 phần tử**, tuyệt đối không có sự biến thiên hay xuất hiện ngẫu nhiên các số chiều khác.
  - Các số chiều cũ từng xuất hiện trong code phòng thủ lịch sử như `29.088` (thuộc về UFLDv1 ECCV 2020: `(100 + 1) * 72 * 4`) hoặc `58.176` (UFLDv2 chỉ bật hàng neo: `57.600 + 576`) **hoàn toàn không tồn tại trong checkpoint `culane_res18.pth` thực tế** và đã bị loại bỏ 100% khỏi toàn bộ mã nguồn của đề tài để tránh gây hiểu nhầm.
- **Cấu trúc 4 Nhánh Của 91.224 Logits**:
  - $\text{loc\_row} \in \mathbb{R}^{1 \times 200 \times 72 \times 4}$: 200 ô rời rạc theo chiều ngang, 72 hàng neo ngang, 4 làn xe ($57.600$ phần tử).
  - $\text{loc\_col} \in \mathbb{R}^{1 \times 100 \times 81 \times 4}$: 100 ô rời rạc theo chiều dọc, 81 cột neo dọc, 4 làn xe ($32.400$ phần tử).
  - $\text{exist\_row} \in \mathbb{R}^{1 \times 2 \times 72 \times 4}$: Xác suất nhị phân tồn tại vạch trên 72 hàng neo ($576$ phần tử).
  - $\text{exist\_col} \in \mathbb{R}^{1 \times 2 \times 81 \times 4}$: Xác suất nhị phân tồn tại vạch trên 81 cột neo ($648$ phần tử).
  - Tổng cộng: $57.600 + 32.400 + 576 + 648 = 91.224$ logits.

### 2.2. Phân Vai & Cơ Chế Neo Cho Từng Làn
1. **Làn 1 (Trái xe chủ - Left-Ego)** & **Làn 2 (Phải xe chủ - Right-Ego)**:
   - **Vai trò**: Xác định trực tiếp làn đường xe đang lăn bánh. Là cơ sở tính toán độ lệch tâm $d_{\text{offset}}$ và thời gian vượt vạch $TLC$.
   - **Cơ chế neo**: Giải mã bằng **Hàng neo ngang (`loc_row`)**. Hàng neo ngang tối ưu để đón bắt các vạch có hướng gần như thẳng đứng xuất phát từ nắp ca-pô chạy lên chân trời.
   - **Thuật toán giải mã dưới-pixel (Local Soft-Argmax)**:
     Thay vì lấy $\text{argmax}$ thô (gây răng cưa giật bậc thang), hệ thống trích xuất cực đại $k_{\text{max}} = \arg\max(\text{logits})$, mở cửa sổ lân cận $[k_{\text{max}} - 1, k_{\text{max}} + 1]$ và tính kỳ vọng toán học:
     $$x_{\text{sub}} = \sum_{j \in \text{window}} \text{softmax}(\text{logits}_j) \cdot j + 0.5$$
     $$x_{\text{pixel}} = \frac{x_{\text{sub}}}{199.0} \cdot W_{\text{orig}}, \quad y_{\text{pixel}} = y_{\text{anchor}} \cdot H_{\text{orig}}$$

2. **Làn 0 (Biên ngoài bên trái - Left-Outer)** & **Làn 3 (Biên ngoài bên phải - Right-Outer)**:
   - **Vai trò**: Nhận diện vạch biên mép đường hoặc vạch phân chia của làn liền kề. Dự phòng làm mốc thay thế khi Làn 1 hoặc Làn 2 bị xe phía trước che khuất hoàn toàn.
   - **Cơ chế neo**: Giải mã bằng **Cột neo dọc (`loc_col`)**. Cột neo dọc giải quyết điểm mù chí mạng của hàng neo: bắt trọn các vạch nghiêng góc lớn hoặc vạch nằm ngang ở mép rìa ảnh.

### 2.3. Quy Chuẩn Lọc Trần Chân Trời Vật Lý (Ground Horizon Cutoff)
- **Cơ sở quang học**: Trên camera xe thử nghiệm KITTI P2 ($f_v = 721.5\text{ px}$, $c_v = 172.85\text{ px}$, $H_{\text{cam}} = 1.65\text{ m}$), cự ly dọc mặt đất được tính theo công thức:
  $$Z(y_{\text{px}}) = \frac{f_v \cdot H_{\text{cam}}}{y_{\text{px}} - c_v} = \frac{1190.54}{y_{\text{px}} - 172.85} \quad (\text{mét})$$
- Khi tung độ pixel $y_{\text{px}} < 215.0\text{ px}$ ($y_{\text{norm}} < 0.5733$), cự ly mặt đất vượt quá $28\text{ mét}$ tiến sát điểm tụ. Tại đây mẫu số $(y_{\text{px}} - c_v)$ rất bé, chỉ cần sai số 1 pixel sẽ khuếch đại thành sai số ngang vài mét, khiến vạch bị nhọn hoắt chĩa lên trời.
- **Cơ chế lọc 53 Hàng Neo Mặt Đất**:
  - Lưới 72 hàng neo gốc CULane: $y_{\text{anchor}} = \text{linspace}(0.42, 1.0, 72)$ (từ `Idx 0` đến `Idx 71`).
  - Loại bỏ hoàn toàn 19 hàng neo vùng trời (`Idx 0..18`, $y_{\text{px}} \in [157.5, 212.6]\text{ px}$).
  - Khóa chặt **53 Hàng neo mặt đất thực tế** (`Idx 19..71`, tương ứng `GROUND_ROW_INDICES`), cự ly từ $Z = 5.89\text{m}$ (sát ca-pô) đến $Z = 27.8\text{m}$ (vùng mặt đường tin cậy).

### 2.4. Quy Chuẩn Thứ Tự Điểm Neo Thống Nhất (Canonical Anchor Order Rule)
- Theo đúng quy định **Rule 5.14 trong AGENTS.md** và chuẩn của CULane / UFLDv2:
  - Mọi vạch làn đường (`lane_pts`) và dải ma trận neo trong toàn bộ hệ thống bắt buộc phải sắp xếp theo đúng chiều: **TĂNG DẦN TỪ CHÂN TRỜI XUỐNG NẮP CA-PÔ**:
    ```python
    lane_pts.sort(key=lambda p: p[1], reverse=False)
    ```
  - **Điểm đầu tiên `pts[0]`**: Luôn có tung độ `y` nhỏ nhất (sát đường chân trời, cự ly quan sát xa nhất, tương ứng với chỉ số hàng neo nhỏ: `Idx = 19`).
  - **Điểm cuối cùng `pts[-1]`**: Luôn có tung độ `y` lớn nhất (sát mép nắp ca-pô xe chủ, cự ly gần nhất `y = 1.0` hoặc `y = 375 px`, tương ứng với chỉ số hàng neo lớn: `Idx = 71`).
  - Tuyệt đối giữ đồng nhất quy chuẩn này trên toàn bộ các hàm giải mã, lọc vạch, hồi quy và phán quyết LDW, ngăn ngừa triệt để mọi lỗi đảo ngược chỉ số đầu - cuối.

### 2.5. Nguyên Tắc Bảo Toàn Thực Nghiệm (Zero Virtual Markings Rule)
- Khác với phiên bản cũ cố gắng "vẽ vạch ảo song song", ở phiên bản v2.0:
  - **Làn 1 và Làn 2 chỉ lưu giữ đúng số điểm thực nghiệm đo đạc được** (`len >= 4`, `dy_span >= 0.05`).
  - **Tuyệt đối KHÔNG sinh vạch ảo** khi thiếu vạch một bên. Nếu mất vạch trái, Làn 1 sẽ là danh sách rỗng (`None` hoặc `[]`). Hệ thống giữ nguyên tính trung thực của hạ tầng giao thông.

---

## 3. TẦNG 2: BỘ BA HÀNH LANG AN TOÀN ĐỘNG HỌC (`C`, `L`, `R`)

Khi vạch sơn mặt đường bị mất hoặc đứt quãng, xe chủ vẫn cần một hành lang định hướng an toàn để duy trì quỹ đạo và cảnh báo va chạm. Bộ ba `Lane C`, `Lane L`, `Lane R` được xây dựng dựa trên nguyên lý chiếu hình học Pinhole Camera.

### 3.1. Làn C (`Lane C` - Tim Hành Lang Xe Chủ)

`Lane C` trải dài trên trọn vẹn **53 hàng neo mặt đất (`Idx 19..71`)**, đóng vai trò là trục tim hành lang chuyển động của xe chủ. Hệ thống hỗ trợ 2 phương án kiến trúc nhằm mục đích nghiên cứu và đối chiếu thực nghiệm:

---

#### 📌 PHƯƠNG ÁN A (v2.0): Kiến trúc Đa vùng (Multi-Zone Hybrid S-curve - Cơ sở Đối chiếu)

Trong phương án cơ sở, `Lane C` được chia cắt cơ học thành 2 phân vùng:
```
[Chân trời: Idx 19, Z = 27.8m]
      │
      │   VÙNG NHÌN XA (FAR-ZONE: Idx 19..45, 27 hàng neo)
      │   Uốn lượn mềm mại theo độ cong của Vạch Chuẩn Tốt Nhất
      │   Chuyển tiếp bằng hàm Smoothstep S-curve: w(a) = 3*a^2 - 2*a^3
      │
[Ranh giới chuyển tiếp: Idx 46, Z = 9.48m]
      │
      │   VÙNG NẮP CA-PÔ TIẾP XÚC MẶT ĐƯỜNG (HOOD-ZONE: Idx 46..71, 26 hàng neo)
      │   Khóa cứng 100% trên trục quang học camera: x = c_u / W_orig
      │   Cự ly thực tế: 3.5 mét ngay trước đầu xe (Z: 5.89m -> 9.48m)
      │
[Nắp ca-pô: Idx 71, Z = 5.89m]
```

1. **Khóa Cứng 26 Hàng Neo Nắp Ca-pô (`Idx 46..71`)**:
   $$x_C(y) = \frac{c_u}{W_{\text{orig}}} \quad \forall y \in \text{TANGENT\_ROW\_INDICES} \ (\text{Idx } 46..71)$$
2. **Tuyển chọn Vạch Chuẩn Tốt Nhất (`select_best_reference_lane`)**:
   Chọn vạch có điểm phạt $Q = (\text{violations} \times 5.0 + \sigma_{\text{dx}}^2)$ nhỏ nhất giữa Làn 1 và Làn 2.
3. **Uốn Lượn Viễn Cảnh Bằng Smoothstep S-curve (`Idx 19..45`)**:
   $$\Delta x_{\text{hood}} = \frac{c_u}{W_{\text{orig}}} - x_{\text{ref}}(y_{\text{hood}})$$
   $$x_{\text{target}}(y_f) = x_{\text{ref}}(y_f) + \Delta x_{\text{hood}}$$
   $$w(\alpha) = 3\alpha^2 - 2\alpha^3, \quad \alpha = \frac{45 - \text{idx}}{26}$$
   $$x_C(y_f) = (1.0 - w(\alpha)) \cdot \frac{c_u}{W_{\text{orig}}} + w(\alpha) \cdot x_{\text{target}}(y_f)$$

---

#### 🌟 PHƯƠNG ÁN B (v2.1): Ngoại suy Phối cảnh Pinhole Liên tục (Pinhole Perspective Coupling - Đề xuất Mới Tối ưu)

**Bản chất kỹ thuật & Khắc phục hạn chế**:
Phương án A gặp hiện tượng gãy khúc tại Hàng 46 và không thích ứng theo khúc cua ở vùng nắp ca-pô. Phương án B giải quyết triệt để bằng cách xem `Lane C` là đường cong uốn lượn liên tục trên **trọn vẹn 53 hàng neo** dựa trên hình học phối cảnh Pinhole và tâm mặt đường thực tế:

1. **Xác định Tim Đường Vật Lý Thực Tế ($x_{\text{road}}(y)$)**:
   - Khi có đầy đủ cả Làn 1 và Làn 2:
     $$x_{\text{road}}(y) = \frac{x_{\text{Lane 1}}(y) + x_{\text{Lane 2}}(y)}{2}$$
   - Khi chỉ có 1 Vạch Chuẩn (ví dụ Làn 1 bên trái):
     $$x_{\text{road}}(y) = x_{\text{Lane 1}}(y) + \frac{W_{\text{lane\_px}}(y) / 2.0}{W_{\text{orig}}}$$
   - Khi mất cả 2 vạch: Uốn theo quán tính hướng lái $d_{\text{stable}}$ từ bộ lọc FIFO.

2. **Khóa Khoảng dời Chuẩn tại Nắp Ca-pô ($d_{\text{ref\_hood}}$) bằng Bộ Lọc 5 Điểm Neo**:
   - Để triệt tiêu rung giật do mấp mô hoặc nhiễu cục bộ tại mép ảnh dưới cùng, hệ thống đo khoảng dời giữa tâm xe ($c_u$) và tim đường tại **5 hàng neo tiếp giáp nắp ca-pô nhất (`Idx 67..71`)**:
     $$\Delta x(k) = \frac{c_u}{W_{\text{orig}}} - x_{\text{road}}(y_k) \quad \forall k \in [67..71]$$
   - Lấy giá trị trung vị (Median / Mode) của 5 điểm này để làm hằng số khoảng dời chuẩn:
     $$d_{\text{ref\_hood}} = \text{median}\left(\{\Delta x(k)\}_{k=67}^{71}\right)$$

3. **Ngoại suy Tỷ lệ Phối cảnh Pinhole Đồng dạng Tuyệt đối Theo Tỷ lệ Vạch Thật**:
   - **Hiện tượng thực nghiệm tại SEQ 0002 Frame 84 và SEQ 0020 Frame 112**: Khi chỉ tính tỷ lệ theo Pinhole lý thuyết phẳng $\frac{\Delta y}{\Delta y_{\text{hood}}}$, do camera có góc chúi (pitch angle) và điểm tụ thực tế khác với tâm quang học, khoảng cách ở các hàng neo xa của `Lane C` và `Lane L, R` chưa thu hẹp đủ mạnh, gây cảm giác hành lang an toàn bị xòe rộng ở chân trời so với 2 vạch thật.
   - **Công thức hiệu chỉnh đồng dạng (Adaptive Perspective Coupling)**:
     + Khi có đầy đủ 2 vạch thật, hệ số co $S(y_i)$ được tính trực tiếp từ tỷ lệ bề rộng vạch thật đo đạc tại cùng tung độ:
       $$S(y_i) = \frac{|x_{\text{Lane 2}}(y_i) - x_{\text{Lane 1}}(y_i)|}{|x_{\text{Lane 2}}(y_{\text{hood}}) - x_{\text{Lane 1}}(y_{\text{hood}})|}$$
     + Khi chỉ có 1 vạch hoặc mất vạch: Dùng tỷ lệ hình học Pinhole hiệu chỉnh góc chúi:
       $$S(y_i) = \left( \frac{\max(5.0, \ y_i \cdot H_{\text{orig}} - c_{v\_\text{eff}})}{\max(5.0, \ y_{\text{hood}} \cdot H_{\text{orig}} - c_{v\_\text{eff}})} \right)^{\gamma} \quad (\gamma \approx 1.15)$$
   - Tọa độ hoành độ của `Lane C` tại từng hàng neo $y_i \in \text{Idx } [19..71]$:
     $$x_C(y_i) = \text{clip}\left(x_{\text{road}}(y_i) + d_{\text{ref\_hood}} \cdot S(y_i), \ 0.0, \ 1.0\right)$$

*Ưu điểm khoa học*:
- Loại bỏ hoàn toàn điểm gãy góc tại Hàng 46.
- Hành lang `Lane C` uốn lượn trung thực và thu hẹp đồng dạng 100% với phối cảnh 2 vạch đường thật.
- Bảo toàn nguyên vẹn trạng thái xe chạy lệch tâm trong làn mà không làm méo mó dải an toàn.

---

### 3.2. Làn L & Làn R (`Lane L` & `Lane R` - Vệt Bánh Xe Ngoài Chuẩn Xác)

#### Khắc Phục Lỗi Cảnh Báo Giả Do Hành Lang Quá Lớn (Thực Nghiệm SEQ 0018 Frame 91)
- **Hạn chế cũ**: Phiên bản trước cộng thêm biên an toàn mỗi bên $0.175\text{m}$ ($W_{\text{safe}} = 2.20\text{m}$). Trên đường cao tốc Autobahn (`Seq 0018`), dải $2.20\text{m}$ chiếm tới 76% lòng đường, khiến xe dù chỉ chạy lệch tâm $9\text{cm}$ thì mép hành lang đã liếm qua vạch, kích hoạt cảnh báo sai `LDW: WARNING_LEFT` dù bánh xe thực tế chưa hề đè vạch.
- **Quy chuẩn mới (Outer Wheel Track)**:
  - Khóa chính xác theo vệt ngoài bánh xe của xe thử nghiệm (VW Passat B6):
    $$W_{\text{wheel\_outer}} = 1.82\text{ mét}$$
  - **Không cộng thêm hành lang an toàn mở rộng vào bài toán cán vạch**.
  - `Lane L` và `Lane R` trở thành đường vệt lăn của 2 bánh xe ngoài:
    $$W_{\text{wheel\_px}}(y) = \frac{W_{\text{wheel\_outer}}}{H_{\text{cam}}} \cdot \max(5.0, y \cdot H_{\text{orig}} - c_{v\_\text{eff}}) \cdot \frac{f_u}{f_v}$$
    $$\Delta x_{\text{norm}}(y) = \frac{W_{\text{wheel\_px}}(y) / 2.0}{W_{\text{orig}}}$$
    $$x_L(y) = \text{clip}(x_C(y) - \Delta x_{\text{norm}}(y), \ 0.0, \ 1.0)$$
    $$x_R(y) = \text{clip}(x_C(y) + \Delta x_{\text{norm}}(y), \ 0.0, \ 1.0)$$

---

### 3.3. Thuật Toán Thích Nghi Xác Định Kích Thước Bề Rộng Làn Thật & Bộ Đệm Kháng Nhiễu Queue 30 Ngăn (Thực Nghiệm SEQ 0020 Frame 784)

Khi xe lưu thông trên cao tốc, vạch kẻ đường có thể bị che khuất hoặc mạng nơ-ron bắt nhầm sang làn bên cạnh (như tại `Seq 0020 Frame 784`, khoảng cách đo nhảy vọt lên $4.74\text{m}$). Để loại bỏ triệt để hiện tượng này, hệ thống áp dụng cơ chế **Lọc Thích Nghi Kẹp Chặt Biên Vật Lý Cứng (Clamping Bounds) & Bộ Đệm Queue 30 Ngăn**:

#### 0. Ràng Buộc Biên Vật Lý Cứng (Clamping Bounds)
Mọi bề rộng làn đường hợp lệ BẮT BUỘC phải nằm trong giới hạn thiết kế hạ tầng giao thông:
$$W_{\text{road}} \in [W_{\text{min}}, \ W_{\text{max}}] = [2.20\text{ mét}, \ 3.75\text{ mét}]$$
- Mọi giá trị đo tức thời $< 2.20\text{m}$ (bắt nhầm vạch rẽ/mũi tên) hoặc $> 3.75\text{m}$ (bắt nhầm làn bên cạnh hoặc vỉa hè) đều bị **tự động kẹp chặt (clamp)** về biên hoặc bác bỏ ngay lập tức, tuyệt đối không cho phép mô hình chấp nhận các kích thước phi lý.

#### Giai Đoạn 1: Khởi Tạo & Khóa Kích Thước Làn Chuẩn ($W_{\text{road\_active}}$)
1. Đo bề rộng thực tế của 5 hàng neo cận nắp ca-pô nhất (`Idx 67..71`):
   $$w_{\text{sample}}(t) = \text{mean}_{k \in [67..71]} \left( |x_{\text{Lane 2}}(y_k) - x_{\text{Lane 1}}(y_k)| \cdot \frac{W_{\text{orig}} \cdot H_{\text{cam}}}{\Delta y_k} \right)$$
2. Thu thập liên tục trong $N = 30$ khung hình liên tiếp (tương đương 3.0 giây).
3. Nếu không có bất kỳ mẫu nào chênh lệch $> 10\%$ so với trung bình:
   $$\max_{t} |w_{\text{sample}}(t) - \bar{w}| \le 0.10 \times \bar{w}$$
   $\implies$ Khóa kích thước làn chuẩn $W_{\text{road\_active}} = \text{clip}(\text{round}(\bar{w}, 2), \ 2.20, \ 3.75)$ (ví dụ $3.50\text{m}$ hoặc $3.75\text{m}$).

#### Giai Đoạn 2: Giám Sát Sai Lệch & Bộ Đệm Hàng Đợi 30 Ngăn (`Queue 30 Frames`)
1. **Phát hiện bất thường**:
   Tại mỗi khung hình tiếp theo, nếu khoảng cách giữa 2 vạch tại nắp ca-pô sai lệch $> 15\%$ so với $W_{\text{road\_active}}$:
   $$\frac{|w_{\text{sample}}(t) - W_{\text{road\_active}}|}{W_{\text{road\_active}}} > 0.15$$
   - **Xác định điểm neo lỗi**: So sánh độ lệch ngang $|dx|$ của từng làn so với vị trí hợp lý ở khung hình trước. Điểm neo có $|dx|$ sai lệch nhiều hơn sẽ bị phán quyết là điểm neo bắt nhầm.
   - **Cơ chế lưu trữ và thế chỗ**:
     + Đẩy điểm neo lỗi vào **Bộ đệm Queue (dung lượng tối đa 30 ngăn, tương đương 3 giây bảo vệ)**.
     + Tạm thời **dùng lại điểm neo hợp lý của khung hình liền trước (Hold Last Valid Anchor)** để tính toán `Lane C`, ngăn chặn hoàn toàn cú giật cục của hành lang xe.
2. **Cơ chế Reset và Chuyển Trạng Thái (State Transition)**:
   - **Tự động hủy bỏ nhiễu ngắn hạn**: Nếu trong chu kỳ lưu Queue xuất hiện **2 khung hình liên tiếp** có kích thước vạch thỏa mãn sai số $\le 15\%$ so với $W_{\text{road\_active}}$ $\implies$ Xác định các mẫu trước đó chỉ là nhiễu đột biến cục bộ $\implies$ **Reset toàn bộ Queue về rỗng**.
   - **Xác nhận đổi làn / hạ tầng mới**: Nếu Queue tích lũy **đủ 30 khung hình liên tiếp** đều duy trì kích thước mới trong biên $[2.20\text{m}, \ 3.75\text{m}]$ $\implies$ Xác nhận xe đã chuyển sang cung đường có quy chuẩn làn mới $\implies$ Cập nhật $W_{\text{road\_active}} = \text{clip}(\text{mean}(\text{Queue}), \ 2.20, \ 3.75)$ và reset Queue để bắt đầu chu kỳ giám sát mới.

---

### 3.4. Cơ Chế Co Ngót Hành Lang Khi Có Chướng Ngại Vật Đỗ Lề Đường (`clamp_safety_corridor_with_parked_obstacles`)

Khi xe lưu thông trong các tuyến phố hẹp có ô tô đỗ tĩnh ở lề đường:
- **Nguyên lý phân tách**:
  - Vạch sơn mặt đường (`Làn 1, 2`) là tĩnh vật hạ tầng, **tuyệt đối không bị can thiệp hay bẻ méo**.
  - Hành lang an toàn (`Lane L, R`) thể hiện khoảng không gian xe có thể lọt qua, do đó **được phép co ngót linh hoạt**.
- **Quy tắc co ngót**:
  - Nhận diện các xe đỗ tĩnh từ Bounding Box của Phân hệ 1 có vận tốc $\approx 0\text{ m/s}$.
  - Nếu xe đỗ bên lề trái lấn vào lòng đường: $x_L(y) = \max(x_L(y), \ x_{\text{max\_box\_left}} + \text{margin})$.
  - Nếu xe đỗ bên lề phải lấn vào lòng đường: $x_R(y) = \min(x_R(y), \ x_{\text{min\_box\_right}} - \text{margin})$.
- Giúp Phân hệ 3 (Depth & TTC) đánh giá chính xác nguy cơ va chạm và kích hoạt cảnh báo đường hẹp `is_narrow_street = True`.

---

## 4. CƠ CHẾ PHÁN QUYẾT CẢNH BÁO CHỆCH LÀN LDW GATED NEAR-ZONE

### 4.1. Lỗ Hổng Của Các Thuật Toán LDW Cũ (Nguyên Nhân Gây Báo Động Giả Khi Vào Cua)
Trong các phương pháp truyền thống, hệ thống kiểm tra sự giao cắt giữa vạch sơn và thân xe trên toàn bộ chiều dài vạch (từ nắp ca-pô lên đến chân trời). 
Khi xe đi vào khúc cua:
- Thân xe vẫn đang nằm gọn gàng chính giữa làn đường ở phạm vi tiếp xúc mặt đất.
- Nhưng do góc đánh lái và phối cảnh camera, phần vạch sơn ở xa ($Z > 15\text{m}$) tự nhiên uốn cong và cắt ngang qua trục nhìn của xe.
- Hệ thống hiểu nhầm là xe sắp đè vạch và rú còi cảnh báo giả liên tục.

```
       GÓC NHÌN PHỐI CẢNH KHI XE ĐI VÀO KHÚC CUA:
       
       Chân trời
          │          /  <- Vạch sơn ở xa (Idx 19..45) bị uốn cong
          │         /      cắt ngang qua hướng nhìn của xe!
          │        /       (GÂY BÁO ĐỘNG GIẢ NẾU KIỂM TRA TẠI ĐÂY)
          │       /
          │      /
       Cự ly 3.5m ─── ─── ─── ─── ─── ─── ─── ─── ───
          │    |     |
          │    |  🚗 | <- BÁNH XE THỰC SỰ NẰM CHÍNH GIỮA LÀN!
          │    |     |    (Idx 46..71: Hoàn toàn an toàn)
       Nắp ca-pô
```

### 4.2. Nguyên Lý Chốt Chặn Gated Near-Zone v2.0
Theo Điều khoản 5.2 của tiêu chuẩn quốc tế **ISO 17361:2019**, điểm đánh giá cảnh báo chệch làn bắt buộc phải tính toán tại **mặt phẳng tiếp xúc bánh xe trước** (Front Axle Contact Plane), không được phép dùng điểm nhìn xa.

Hệ thống v2.0 thiết lập cơ chế **Gated Near-Zone** khắt khe:
1. **Khóa vùng kiểm tra (Evaluation Zone)**:
   - **Chỉ quét duy nhất trong 26 hàng neo cận nắp ca-pô (`Idx 46..71`, cự ly $Z \in [5.89\text{m}, 9.48\text{m}]$)**.
   - **Bỏ qua 100% các điểm neo ở vùng nhìn xa (`Idx 19..45`)**.
2. **Quy tắc xâm lấn hình học (Invasion Rule)**:
   - Cảnh báo lệch trái (`WARNING_LEFT`): Khi có tối thiểu 2 điểm của **Làn 1 thực tế** lấn sang bên phải của **Lane L** trong dải cận ca-pô ($x_{\text{lane1}} > x_{\text{lane\_l}}$).
   - Cảnh báo lệch phải (`WARNING_RIGHT`): Khi có tối thiểu 2 điểm của **Làn 2 thực tế** lấn sang bên trái của **Lane R** trong dải cận ca-pô ($x_{\text{lane2}} < x_{\text{lane\_r}}$).
   - An toàn (`SAFE`): Khi vạch Làn 1 nằm trọn bên ngoài Lane L và Làn 2 nằm trọn bên ngoài Lane R.
3. **Chế độ chờ (STANDBY / Warning Suppression)**:
   - Theo Clause 5.4 của ISO 17361, khi không phát hiện được cả Làn 1 và Làn 2 (đường không vạch hoặc ngã tư), hệ thống tự động ép trạng thái về `STANDBY`, nghiêm cấm phát còi báo động.

---

## 5. BẢNG SO SÁNH TỔNG HỢP & MA TRẬN PHÂN VAI CÁC LÀN

| Tên Làn | Ký hiệu | Thuộc Tầng | Nguồn gốc tạo thành | Số lượng điểm | Vai trò chức năng chính |
| :---: | :---: | :--- | :--- | :---: | :--- |
| **Left-Outer** | `0` | Hạ tầng | `loc_col` (Cột neo dọc) | Biến thiên | Nhận diện mép đường trái; dự phòng khi mất Làn 1. |
| **Left-Ego** | `1` | Hạ tầng | `loc_row` (53 Hàng neo mặt đất) | Biến thiên ($\ge 4$) | Vạch phân làn bên trái xe chủ; đối tượng đo độ lệch tâm. |
| **Right-Ego** | `2` | Hạ tầng | `loc_row` (53 Hàng neo mặt đất) | Biến thiên ($\ge 4$) | Vạch phân làn bên phải xe chủ; đối tượng đo độ lệch tâm. |
| **Right-Outer**| `3` | Hạ tầng | `loc_col` (Cột neo dọc) | Biến thiên | Nhận diện mép đường phải; dự phòng khi mất Làn 2. |
| **Centerline** | `C` | Động học | 26 hàng $c_u$ + 27 hàng S-curve | **Cố định 53** | Tim dẫn đường cho xe chủ; trục đối xứng tạo Lane L/R. |
| **Left Bound** | `L` | Động học | Tịnh tiến $-1.10\text{m}$ từ Lane C | **Cố định 53** | Mép chiếm dụng an toàn trái thân xe; chốt chặn phán quyết LDW. |
| **Right Bound**| `R` | Động học | Tịnh tiến $+1.10\text{m}$ từ Lane C | **Cố định 53** | Mép chiếm dụng an toàn phải thân xe; chốt chặn phán quyết LDW. |

---

## 6. ĐẶC TẢ HỢP ĐỒNG DỮ LIỆU BẤT BIẾN (CONTRACT V1.0 EXTENDED SCHEMA)

Trong tệp kết quả đầu ra từng khung hình (`pipeline_replay_frames.jsonl`), hệ thống đóng gói đối tượng `ExtendedLaneEstimate` tuân thủ đầy đủ cấu trúc:

```json
{
  "frame_id": "0000_000045",
  "timestamp_s": 4.5,
  "lanes": {
    "confidence": 0.942,
    "left": [
      {"x": 0.4125, "y": 0.5733},
      {"x": 0.3820, "y": 0.9200}
    ],
    "right": [
      {"x": 0.6210, "y": 0.5733},
      {"x": 0.7150, "y": 0.9200}
    ],
    "lane_c": [
      {"x": 0.4908, "y": 0.5733},
      {"x": 0.4908, "y": 1.0000}
    ],
    "lane_l": [
      {"x": 0.4050, "y": 0.5733},
      {"x": 0.3520, "y": 1.0000}
    ],
    "lane_r": [
      {"x": 0.5766, "y": 0.5733},
      {"x": 0.6296, "y": 1.0000}
    ],
    "lateral_offset_meters": -0.045,
    "curvature_radius_m": 420.5,
    "time_to_lane_crossing_s": 8.52,
    "ldw_status": "safe",
    "lane_latency_ms": 4.25,
    "is_narrow_street": false
  }
}
```

---

## 7. KẾT LUẬN

Kiến trúc Hệ thống Làn Đa Tầng v2.0 (`0, 1, 2, 3, C, L, R`) là một bước đột phá quan trọng về mặt thuật toán trong nhánh nghiên cứu của Quân:
1. **Bảo tồn tính trung thực khoa học**: Làn 1 và Làn 2 phản ánh khách quan 100% vạch sơn hạ tầng từ Deep Learning UFLDv2, không sinh vạch ảo che mắt số liệu.
2. **Khắc phục triệt để điểm mù hiện trường**: `Lane C`, `Lane L`, `Lane R` bảo đảm xe luôn có hành lang an toàn $2.20\text{m}$ để vận hành mượt mà ngay cả khi đường mất vạch, ngã tư hoặc bị vật cản đỗ lấn đường.
3. **Triệt tiêu hoàn toàn báo động giả**: Cơ chế **Gated Near-Zone** bám sát Điều khoản 5.2 của tiêu chuẩn quốc tế ISO 17361, chỉ phán quyết trong dải tiếp xúc mặt đất 3.5m cận nắp ca-pô, loại bỏ toàn bộ lỗi còi ré giả khi xe đi vào khúc cua.
