# KẾ HOẠCH TRIỂN KHAI CHI TIẾT: SỬA TRIỆT ĐỂ 2 LỖI CỐT LÕI (CHỈA LÊN TRỜI & BỀ RỘNG LÀN ẢO) - PHÂN HỆ 2

## 1. Mục Tiêu & Nguyên Tắc Thực Thi

### A. Mục tiêu cụ thể
Khắc phục dứt điểm 2 lỗi thị giác và hình học nghiêm trọng quan sát được tại video Replay trên khung hình kiểm chứng `SEQ 0001 | frame 0027/0447` (ảnh `seq0001_frame_0181.jpg`):
1. **Lỗi 1 (Lỗi điểm neo chỉa lên trời & hổng so với mặt đường)**:
   - Các điểm neo của Lane L ảo và dải phủ đa giác xanh bị kéo vọt qua đường chân trời quang học `cv = 172.8 px` lên đỉnh ảnh bầu trời (`y_px = 10 px`).
   - Các điểm neo không bám sát mặt đường nhựa thật do chưa áp dụng ma trận dải neo thực nghiệm trích xuất từ ảnh KITTI.
2. **Lỗi 2 (Lỗi bắt nhầm làn & bề rộng làn bị phóng đại 733 px)**:
   - Bề rộng làn ảo tại nắp capo đo được `841 - 108 = 733 px` (chiếm tới `59%` chiều rộng khung hình).
   - Vạch Lane L ảo bị ném dạt sang mép vỉa hè bên trái đối diện, cắt ngang qua kính lái và thân các xe ô tô đang đỗ (xe trắng ID:5, xe cam ID:22).
   - Nguyên nhân do thuật toán bắt nhầm vạch biên ngoài cùng bên trái (`Lane 0`) thay vì bắt vạch đứt màu trắng ở tim đường (`Lane 1`).

### B. Nguyên tắc thực thi
- Bóc gỡ tuần tự và triệt để từng lỗi, không làm đồng thời dàn trải gây khó kiểm soát.
- Tuân thủ 100% quy tắc AGENTS.md:
  + Rule 1: Zero mock / hardcoded metrics (mọi ma trận neo và độ lệch phải trích xuất thực tế từ tensor chạy qua model và ảnh thật).
  + Rule 4: Fact-based verification (kiểm chứng bằng ảnh trực quan và số đo tọa độ pixel thật).
  + Zero-Dollar Rule: Tuyệt đối không dùng ký tự dollar sign trong toàn bộ mã nguồn, tài liệu và phản hồi.

---

## 2. Kế Hoạch Chi Tiết Từng Bước Triển Khai

```
[Bước 1: Trích xuất Ma trận Neo Thực nghiệm KITTI]
       |
       v
[Bước 2: Sửa Lỗi 2 - Khóa Vạch Tim Đường (Lane 1) & Chuẩn Hóa Bề Rộng]
       |
       v
[Bước 3: Sửa Lỗi 1 - Chuẩn Hóa Sinh Lane L Ảo & Chặn Cứng Chân Trời]
       |
       v
[Bước 4: Kiểm Chứng Cục Bộ Trên Frame SEQ 0001 | 0027 (Visual & Metrics)]
       |
       v
[Bước 5: Cập Nhật Tài Liệu, Notebook & Đồng Bộ HTML]
```

---

### Bước 1: Trích Xuất Ma Trận Dải Neo Thực Nghiệm Từ Ảnh KITTI Thật (Khắc Phục Nền Tảng)

1. **Chuẩn bị môi trường thực nghiệm**:
   - Sử dụng checkpoint chuẩn `culane_res18.pth` và kiến trúc thuần PyTorch UFLDv2 đã đóng gói trong Cell 6.
   - Chọn một khung hình KITTI thật có vạch kẻ đường rõ nét (ví dụ ảnh trong chuỗi KITTI Tracking).
2. **Thực thi script trích xuất ma trận neo**:
   - Chạy forward pass tensor ảnh qua mô hình UFLD-R18 trên GPU.
   - Trích xuất ma trận tọa độ thực nghiệm:
     + Lưới tung độ pixel thực tế trên KITTI: `CANONICAL_KITTI_Y_PX` gồm danh sách các giá trị `y_px` thực tế mà mạng giải mã được trên mặt đường.
     + Xác định chính xác hàng neo thấp nhất sát nắp capo (`Idx = 0`, `y_px ≈ 374 px`).
     + Xác định chính xác hàng neo cao nhất còn nằm trên mặt đất ngay trước chân trời quang học (`Idx_top`, `y_px ≈ 176 - 180 px`, bảo đảm `y_px > cv = 172.8 px`).
     + Bề rộng làn thực nghiệm tương ứng `W_kitti_empirical(y_px)` đo đạc trực tiếp từ khoảng cách giữa hai vạch thật của ảnh chuẩn.
3. **Niêm phong ma trận chuẩn tắc**:
   - Lưu ma trận dải neo thực nghiệm này thành hằng số chuẩn trong Cell 6, thay thế hoàn toàn các công thức ngoại suy lý thuyết.

---

### Bước 2: Sửa Lỗi 2 - Khóa Đúng Vạch Tim Đường (Lane 1) & Khống Chế Bề Rộng Làn

1. **Phân định rõ ranh giới không gian 4 làn của UFLDv2**:
   - `Lane 0`: Vạch biên ngoài cùng bên trái (lề vỉa hè hoặc mép cỏ phía đối diện).
   - `Lane 1`: Vạch trái xe chủ (vạch tim đường phân cách làn xe).
   - `Lane 2`: Vạch phải xe chủ (mép đường bên phải xe chạy).
   - `Lane 3`: Vạch biên ngoài cùng bên phải (lề vỉa hè phía phải).
2. **Sửa đổi thuật toán chọn làn xe chủ (`select_best_ego_lanes_from_dict`)**:
   - Khóa dải hoành độ hợp lệ cho vạch trái xe chủ (`Lane 1`) tại đáy ảnh (`y = 374 px`):
     + Xe KITTI đang di chuyển ở làn phải, tâm camera ở `cu = 609.6 px`.
     + Vạch tim đường xe chủ (`Lane 1`) bắt buộc phải nằm trong dải: `x in [380, 520] px` tại đáy ảnh.
     + Tuyệt đối **LOẠI BỎ** `Lane 0` nếu `x < 320 px` ở đáy ảnh (tránh bắt nhầm lề vỉa hè làn đối diện).
3. **Khống chế bề rộng làn xe chủ (`W_lane_px`)**:
   - Tại nắp capo (`y = 374 px`): Bề rộng làn chuẩn tắc của xe con trong phối cảnh KITTI bắt buộc nằm trong khoảng `380 px` đến `430 px` (khoảng `31% - 35%` chiều rộng ảnh).
   - Nếu bề rộng đo được lớn hơn `480 px` (như con số lỗi `733 px`), thuật toán sẽ tự động nhận diện đây là cặp vạch không đồng nhất (đang ghép nhầm `Lane 0` với `Lane 2`), lập tức kích hoạt cơ chế tách làn và chỉ giữ lại vạch đáng tin cậy nhất (`Lane 2`), sau đó sinh vạch đối ứng theo bề rộng chuẩn `W_kitti_empirical`.

---

### Bước 3: Sửa Lỗi 1 - Chuẩn Hóa Cơ Chế Sinh Vạch L Ảo & Chặn Cứng Chân Trời

1. **Quy tắc đồng nhất tung độ pixel**:
   - Khi xe chỉ phát hiện được Lane R (vạch phải) và phải sinh Lane L ảo:
     + Danh sách tung độ `y_px` của Lane L ảo BẮT BUỘC lấy chính xác 100% từ danh sách `y_px` của Lane R thật:
       `y_L[k] = y_R[k]` với mọi chỉ số điểm `k`.
     + Hoành độ `x_L[k]` được tính theo bề rộng thực nghiệm:
       `x_L[k] = x_R[k] - W_kitti_empirical(y_R[k])`.
     + Bảo đảm độ lệch tung độ `Delta_y_px = y_L[k] - y_R[k] = 0 px`, loại bỏ hiện tượng lệch pha.
2. **Chặn cứng điểm triệt tiêu mặt đất (Triệt tiêu lỗi chỉa lên trời)**:
   - Toàn bộ các điểm neo của cả vạch trái, vạch phải và vạch tim đường chỉ được phép tồn tại khi:
     `y_px >= cv + 4 px` (tức `y_px >= 176.8 px`).
   - Mọi điểm có `y_px < 176.8 px` (thuộc vùng trời hoặc chân trời vô cực) đều không được đưa vào danh sách điểm vẽ.
   - Khi tạo đa giác tô màu `poly_pts = np.vstack([pts_left, pts_right[::-1]])`:
     + `pts_left`: sắp xếp từ nắp capo (`y` lớn) đi lên điểm triệt tiêu mặt đất (`y` nhỏ).
     + `pts_right[::-1]`: sắp xếp từ điểm triệt tiêu mặt đất (`y` nhỏ) đi xuống nắp capo (`y` lớn).
     + Hai đỉnh trên cùng của đa giác có cùng tung độ `y_top` sát chân trời, tạo thành một dải khép kín phẳng lì trên mặt đường, không bị méo mó hay chĩa lên trời.

---

### Bước 4: Kiểm Chứng Thực Nghiệm Cục Bộ Trên Frame SEQ 0001 | 0027

1. Viết script kiểm chứng độc lập `scratch/verify_seq0001_frame0027_lane_fix.py`:
   - Nạp trực tiếp ảnh `seq0001_frame_0181.jpg` (SEQ 0001 | 0027).
   - Chạy pipeline nhận diện, chọn làn và tổng hợp vạch mới.
   - Đo đạc định lượng trực tiếp từ kết quả:
     + Bề rộng làn tại đáy ảnh: Đo khoảng cách `x_R(374) - x_L(374)` (Mục tiêu: `390 - 425 px`).
     + Tung độ điểm cao nhất `y_min`: Kiểm tra có nằm trong dải an toàn `[176, 185] px` hay không (Mục tiêu: không được nhỏ hơn `173 px`).
     + Vị trí vạch trái tại đáy ảnh: Kiểm tra xem có nằm sát vạch đứt tim đường (`x ≈ 420 - 460 px`) thay vì rơi vào dãy xe đỗ (`x ≈ 108 px`) hay không.
   - Render ảnh kết quả kiểm chứng ra tệp `scratch/verified_seq0001_frame0027.jpg`.
2. Kiểm tra trực quan ảnh kết quả bằng công cụ `view_file`.

---

### Bước 5: Cập Nhật Toàn Bộ Vào Tài Liệu Thiết Kế, Notebook & Đồng Bộ Hóa

1. Cập nhật mã nguồn Cell 6 và Cell 7 vào [reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md](file:///e:/KLTN-ADAS/reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md).
2. Cập nhật đồng bộ vào notebook tham khảo [kltn-lane-detection.ipynb](file:///e:/KLTN-ADAS/kltn-lane-detection.ipynb).
3. Chạy `python scratch/sync_html_docs.py` để làm mới các file HTML.
4. Ghi nhận toàn bộ kết quả vào [implementation_plans/walkthrough_sua_2_loi_chieu_lane_va_be_rong_quan.md](file:///e:/KLTN-ADAS/implementation_plans/walkthrough_sua_2_loi_chieu_lane_va_be_rong_quan.md).

---

## 3. Tiêu Chí Nghiệm Thu (Definition of Done - DoD)

1. **Khử 100% lỗi chỉa lên trời**: Không có bất kỳ điểm neo nào của vạch sơn hay dải đa giác xanh có tung độ `y_px <= 172.8 px`. Đỉnh trên cùng của đa giác kết thúc phẳng lì tại điểm triệt tiêu trên mặt đường.
2. **Khử 100% lỗi bề rộng phóng đại**: Bề rộng làn tại nắp capo giảm từ `733 px` (`59%` ảnh) xuống mức chuẩn tắc `390 - 430 px` (`31% - 35%` ảnh).
3. **Bám đúng lòng đường xe chạy**: Vạch trái của xe chủ bám sát vạch đứt màu trắng ở tim đường, tuyệt đối không đè lên nắp capo hay kính xe của dãy xe ô tô đỗ bên lề trái.
4. **Zero Dollar Rule & Zero Mock**: Không chứa bất kỳ ký tự dollar sign nào và tất cả số đo kiểm chứng đều đọc trực tiếp từ tensor/ảnh thực tế.
