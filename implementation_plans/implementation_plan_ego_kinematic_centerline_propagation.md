# KẾ HOẠCH TRIỂN KHAI: TỊNH TIẾN ĐỘNG HỌC TIM XE NẮP CA-PÔ & CỔNG KHÔNG GIAN CHỐNG NHẢY LÀN (PHÂN HỆ 2)

> **Mục tiêu**: Khắc phục dứt điểm hiện tượng nhảy điểm neo vạch tâm xe tại nắp ca-pô trong video replay và dữ liệu JSONL bằng cách kết hợp 3 phương án theo thứ tự ưu tiên 3 -> 1 -> 2:
> 1. Ưu tiên 3: Tách rời hiển thị đường tim xe Lane C trong video HUD, lấy trực tiếp từ tim xe động học độc lập.
> 2. Ưu tiên 1: Cổng không gian quán tính thân xe (Ego-Corridor Spatial Gating) để từ chối các phát hiện nhảy làn lệch trên 0.5 mét.
> 3. Ưu tiên 2: Ràng buộc vạch thật và vạch ảo đối xứng quanh tim xe đã được tịnh tiến động học, nối tiếp mượt mà bằng đường cong có bán kính cơ giới R >= 50m.

---

## I. THIẾT KẾ TOÁN HỌC & ĐỘNG HỌC THÂN XE

### 1. Cơ chế Tịnh Tiến Dọc Theo Thời Gian (Ego-Motion Forward Propagation)
Trong chu kỳ thời gian Delta t = 0.1 giây (tần số 10 Hz), xe di chuyển tiến về phía trước theo trục dọc.
* Trên lưới 53 hàng neo mặt đất (`GROUND_ROW_ANCHORS_Y`, từ y = 0.5733 đến y = 1.0):
  * Điểm neo `Idx = 52` (Index -1) nằm sát nắp ca-pô (y = 1.0).
  * Điểm neo `Idx = 51` (Index -2) nằm cách nắp ca-pô khoảng 0.5 - 1.0 mét phía trước.
  * Điểm neo `Idx = 50` (Index -3) nằm cách nắp ca-pô khoảng 1.5 - 2.0 mét phía trước.
* Khi chuyển từ frame `t` sang frame `t + 1`:
  * Điểm neo đáy mới `Center_new[-1]` kế thừa trực tiếp từ điểm nhìn trước của frame trước: `Center_prev[-2]` (hoặc nội suy theo quãng đường tịnh tiến).
  * 10 điểm neo cận nắp ca-pô (`Center_new[-10:]`) được giữ vững theo hướng tiếp tuyến của thân xe. Tuyệt đối không cho phép bất kỳ nhiễu loạn thị giác nào làm dịch chuyển ngang 10 điểm neo này.

### 2. Cổng Không Gian Quán Tính Thân Xe (Ego-Corridor Spatial Gating)
* Khi UFLD-R18 trả về các vạch nhận diện:
  * Tính toán tâm làn nhận diện tại nắp ca-pô: `c_meas = (x_bot_l + x_bot_r) / 2.0` (hoặc từ vạch đơn lẻ kết hợp bề rộng làn).
  * Đối chiếu với tâm xe động học hiện tại `c_ego = center_pts[-1][0]`.
  * Nếu sai lệch ngang `|c_meas - c_ego| > 0.5 mét` (tương đương khoảng 60 pixels trên ảnh): Xác định UFLD-R18 đang bắt nhầm vạch của làn bên cạnh (Làn 0 hoặc Làn 3). Lập tức từ chối cặp vạch này ở vùng cận cảnh.

### 3. Nối Tiếp Đường Cong Vật Lý & Ràng Buộc Đối Xứng Làn
* 10 điểm cận nắp ca-pô: Khóa chặt theo tim xe động học.
* Các điểm neo từ 11 đến 53 (hướng về chân trời): Chuyển tiếp mượt mà từ hướng thân xe về phía vạch dẫn hướng của UFLD-R18 thông qua đường cong có bán kính cong thỏa mãn tiêu chuẩn xe cơ giới (R >= 50 mét).
* Vạch trái và vạch phải được neo đối xứng song song cách tim xe đúng `w_lane / 2`.

### 4. Tách Rời Hiển Thị Video HUD
* Đường tim xe nét đứt màu trắng (Lane C) trong video HUD được vẽ trực tiếp từ tọa độ của `center_pts` động học, thay vì lấy trung bình cộng `(pts_left + pts_right) // 2`.

---

## II. DANH MỤC CÁC PHẦN CODE CẦN CẬP NHẬT TRONG CELL 6 VÀ CELL 7

Chỉ thay đổi duy nhất các khối mã liên quan trực tiếp đến việc tính toán và hiển thị tim xe:
1. **Hàm 1 (`stabilize_ego_centerline_fifo`) trong Cell 6**:
   * Thêm tham số `prev_center_pts` để thực hiện tịnh tiến động học (kế thừa điểm neo phía trước của frame trước).
   * Khóa cứng 10 điểm neo cận nắp ca-pô theo hướng tiếp tuyến thân xe.
2. **Hàm 2 (`synthesize_canonical_lane_anchors`) trong Cell 6**:
   * Bổ sung Cổng không gian quán tính thân xe: Từ chối phát hiện nhảy làn nếu tâm đo được lệch quá 0.5 mét so với tim xe động học.
   * Ràng buộc tọa độ vạch thật và vạch ảo đối xứng qua tim xe chuẩn.
3. **Lớp `TemporalLaneTracker` trong Cell 6**:
   * Lưu trữ trạng thái `self.last_center_pts` qua từng khung hình để phục vụ tịnh tiến động học.
4. **Hàm hiển thị trong Cell 7**:
   * Cập nhật khối vẽ Lane C nét đứt màu trắng từ `center_pts` động học thay vì `(pts_left + pts_right) // 2`.

---

## III. TIÊU CHÍ NGHIỆM THU (VALIDATION)

1. Cú pháp AST Python toàn bộ notebook đạt 100% PASS qua `validate_markdown_notebook_cells.py`.
2. Kiểm tra độ lệch ngang `dx = c_curr - c_prev` tại nắp ca-pô:
   * Loại bỏ toàn bộ các cú nhảy vọt 260 - 327 pixels tại các khung hình nhạy cảm (Frame 114, 122, 297, 318, 380, 411, 429).
   * Độ dịch chuyển ngang giữa 2 khung hình liên tiếp tại nắp ca-pô đảm bảo `|dx| < 0.005` (< 6 pixels, chuyển động êm thuận).
3. Đồng bộ hóa tệp HTML companion.
