# KẾ HOẠCH TRIỂN KHAI: ỔN ĐỊNH TUYẾN TÍNH 10 ĐIỂM NEO NẮP CA-PÔ & CHUẨN HÓA QUY TRÌNH LANE ẢO (PHÂN HỆ 2)

> **Mục tiêu**: Khắc phục hiện tượng vạch kẻ làn bị trôi ngang, biến dạng móc câu 90 độ tại nắp ca-pô trong video replay, chuẩn hóa chuỗi logic 5 bước độc lập theo quy tắc 5.14 của AGENTS.md.

---

## I. BỐI CẢNH & PHÂN TÍCH NGUYÊN NHÂN KỸ THUẬT

### 1. Bằng chứng số liệu thực nghiệm từ pipeline_replay_frames.jsonl
Khi kiểm tra trực tiếp tọa độ 5 điểm neo cuối cùng (sát nắp ca-pô) của vạch trái tại các khung hình 295 - 300:
* **Frame 296**: xl = [0.373, 0.373, 0.373, 0.374, 0.381], số điểm = 46.
* **Frame 297**: xl = [0.164, 0.159, 0.154, 0.149, 0.368], số điểm = 45.
* **Sai lệch cục bộ**:
  * Điểm kế cuối (Index -2): x = 0.149 (khoảng 185 px trên ảnh 1242 px).
  * Điểm cuối cùng (Index -1): x = 0.368 (khoảng 457 px).
  * Bước nhảy đột biến: Delta x = 0.219 (tương đương 272 pixels chỉ trong 1 bước neo sát nắp ca-pô).

### 2. Ba khuyết tật cốt lõi trong code Cell 6 hiện tại
1. **Buffer FIFO chỉ lưu và gán đúng 1 điểm duy nhất (Index -1)**:
   * Code tại dòng 3656-3663 chỉ gọi `self.hood_buffer_l.append(final_left[-1][0])` và gán lại `final_left[-1][0] = float(np.median(self.hood_buffer_l))`.
   * 9 điểm neo liền kề phía trên ([-10] đến [-2]) không được đưa vào buffer FIFO. Khi frame 297 nhận diện vạch mới ở x = 0.15, 9 điểm trên nhảy sang 0.15, trong khi điểm cuối [-1] bị ghim lại giá trị trung vị cũ 0.368 của 5 frame trước, tạo thành vết gấp khúc 90 độ quẹt ngang trước mũi xe.
2. **Hàm `smooth_lane_curve` bỏ rơi tham số `y_targets_norm`**:
   * Biến `target_anchors = GROUND_ROW_ANCHORS_Y` (53 hàng neo mặt đất) được truyền vào nhưng không được sử dụng.
   * Hàm gọi `bspline_smooth_polyline`, tự sinh số lượng điểm biến đổi (lúc 45, lúc 46, lúc 53 điểm).
   * Khi số lượng điểm thay đổi giữa 2 frame liên tiếp, điều kiện làm mượt EMA `len(self.last_left_pts) == len(meas_left)` bị False (Bypass hoàn toàn). Vạch mất khả năng chống rung lắc thời gian.
3. **Quy trình tạo vạch ảo và hành lang xe chủ sai tỷ lệ phối cảnh**:
   * Kịch bản mất vạch sử dụng công thức `x_center = (cu + (self.d_center * fu / 5.0) * alpha) / img_w` có hệ số chia phi lý `/ 5.0`.
   * Vạch ảo đối xứng ở kịch bản 1 vạch không được ghim trên lưới neo chuẩn tắc khiến bề rộng làn bị rung lắc theo góc nghiêng của vạch đơn lẻ.

---

## II. THIẾT KẾ QUY CHUẨN 5 BƯỚC LOGIC ĐỘC LẬP (QUY TẮC 5.14)

Theo quy tắc bắt buộc 5.14 trong AGENTS.md, thứ tự xử lý hình học bám làn được chuẩn hóa thành 5 bước tuần tự:

```
[Khung hình t]
      │
      ▼
[BƯỚC 1: FIFO TÂM XE NẮP CA-PÔ]
  --> Ổn định vạch tim xe (Ego Centerline) vùng cận nắp ca-pô trước tiên qua hàng đợi FIFO 5-frame.
  --> Xe chủ là vật thể có quán tính cơ học 1.5 tấn, tâm nắp ca-pô là mỏ neo chuẩn tắc bất biến.
      │
      ▼
[BƯỚC 2: ĐỐI CHUẨN NHẬN DIỆN UFLD-R18]
  --> Tiếp nhận các điểm phát hiện thật từ mạng UFLDv2.
  --> So khớp tương quan với tâm xe đã neo vững từ Bước 1 để loại bỏ phát hiện nhảy vọt rác.
      │
      ▼
[BƯỚC 3: THÍCH NGHI BỀ RỘNG LÀN THỰC TẾ]
  --> Nếu có 2 vạch thật hợp lệ: w_meas = x_right - x_left. Cập nhật w_lane thích nghi theo ảnh thực.
  --> Nếu đường hẹp có xe đỗ: Giới hạn w_lane <= narrow_street_threshold_m (2.8m).
  --> Nếu mất 1 hoặc 2 vạch: Kế thừa bề rộng làn ổn định trước đó.
      │
      ▼
[BƯỚC 4: SINH ĐIỂM NEO VẠCH ẢO & HÀNH LANG XE CHỦ]
  --> Chiếu song song vạch đối xứng cách tâm xe đúng w_lane / 2 trên ĐÚNG 53 hàng neo mặt đất:
      W_px(y) = (fu / fv) * (w_lane / h_cam) * (y * H - cv).
  --> Mọi điểm neo vạch thật và vạch ảo đều khóa chặt trên lưới GROUND_ROW_ANCHORS_Y (53 điểm).
      │
      ▼
[BƯỚC 5: LÀM MỊN ĐƯỜNG CONG SAU CÙNG]
  --> Sau khi toàn bộ 53 điểm neo của cả 2 vạch đã định vị nhất quán với tâm xe và bề rộng làn:
      Áp dụng hàm khớp đa thức Parabol / Spline mượt mà để xuất ra tọa độ cuối cùng.
```

---

## III. THIẾT KẾ 3 HÀM CHỨC NĂNG ĐỘC LẬP TRONG CELL 6

Cell 6 sẽ được tái cấu trúc thành 3 hàm độc lập hoàn toàn, dễ kiểm thử và không bị phụ thuộc lồng ghép:

### Hàm 1: `stabilize_ego_centerline_fifo` (Chạy ở Bước 1)
```python
def stabilize_ego_centerline_fifo(meas_d_center, history_queue, window_size=5, num_hood_pts=10, ground_anchors_y=GROUND_ROW_ANCHORS_Y, img_w=W_ORIG, img_h=H_ORIG, cu=CU_CAM, cv=CV_CAM, fu=FU_CAM, h_cam=H_CAM):
    """Hàm 1: Ổn định vạch tim xe cận nắp ca-pô qua hàng đợi FIFO trước tiên (Bước 1).
    - Lưu lịch sử độ lệch tâm meas_d_center vào hàng đợi FIFO.
    - Lấy trung vị dọc thời gian: d_center_stable = median(history_queue).
    - Tính toán tọa độ vạch tim xe (x_center_px) trên 53 hàng neo mặt đất theo chuẩn Pinhole:
      x_center_px(y) = cu - (fu / fv) * (d_center_stable / h_cam) * (y * img_h - cv).
    - Áp dụng tiếp tuyến tuyến tính (Linear Heading Constraint) cho 10 hàng neo cận nắp ca-pô.
    - Trả về: (d_center_stable, center_pts_norm)."""
```

### Hàm 2: `synthesize_canonical_lane_anchors` (Chạy ở Bước 2, 3, 4)
```python
def synthesize_canonical_lane_anchors(decoded_dict, center_pts_norm, w_lane_current, ground_anchors_y=GROUND_ROW_ANCHORS_Y, img_w=W_ORIG, img_h=H_ORIG, cu=CU_CAM, cv=CV_CAM, fu=FU_CAM, h_cam=H_CAM, parked_detections=None, config=ADAS_CONFIG):
    """Hàm 2: Tổng hợp điểm neo vạch thật và vạch ảo trên ĐÚNG 53 hàng neo mặt đất (Bước 2, 3, 4).
    - Đối chuẩn Làn 1 (trái) và Làn 2 (phải) từ UFLDv2.
    - Thích nghi bề rộng làn w_lane theo thực tế khung hình (hoặc theo xe đỗ tĩnh lề đường).
    - Sinh điểm neo vạch ảo (nếu chỉ có 1 vạch) hoặc hành lang xe chủ đối xứng quanh tim xe (nếu mất cả 2 vạch).
    - Tất cả điểm neo của cả 2 vạch đều được neo chặt tại ĐÚNG 53 hàng neo GROUND_ROW_ANCHORS_Y.
    - Trả về: (raw_left_53, raw_right_53, is_valid, mode, meas_d, w_lane_updated, is_narrow)."""
```

### Hàm 3: `smooth_and_finalize_lane_geometry` (Chạy ở Bước 5 sau cùng)
```python
def smooth_and_finalize_lane_geometry(raw_left_53, raw_right_53, ground_anchors_y=GROUND_ROW_ANCHORS_Y, img_w=W_ORIG, img_h=H_ORIG):
    """Hàm 3: Làm mịn và hoàn thiện hình học đường làn sau cùng (Bước 5).
    - Tiếp nhận tập điểm neo đã định vị đầy đủ và nhất quán từ Hàm 2.
    - Khớp Parabol x(y) = a*y^2 + b*y + c trên từng vạch để tính bán kính cong r_curve và làm mượt tọa độ.
    - Đảm bảo đầu ra luôn có ĐÚNG 53 điểm, cao độ y bất biến, không bao giờ bị gãy gập góc hay móc câu.
    - Trả về: (smooth_left_53, smooth_right_53, r_curve)."""
```

---

## IV. QUY TRÌNH TÍCH HỢP VÀO `TemporalLaneTracker` TRONG CELL 6

Lớp `TemporalLaneTracker` trong Cell 6 sẽ đóng vai trò điều phối chuẩn mực 5 bước:
1. Nhận độ lệch đo đạc `meas_d`, gọi **Hàm 1** để ổn định tâm xe `d_center` qua FIFO 5 khung hình và tính tọa độ tim xe.
2. Gọi **Hàm 2** để tổng hợp điểm neo 53 hàng cho cả 2 vạch (vạch thật hoặc vạch ảo đối xứng).
3. Cập nhật bộ lọc làm mượt thời gian EMA cho tọa độ các điểm neo (luôn hoạt động 100% thời gian vì mọi vạch đều có đúng 53 điểm, `len == 53` bất biến).
4. Gọi **Hàm 3** để làm mịn hình học sau cùng trước khi xuất dữ liệu.

---

## V. TIÊU CHÍ KIỂM TRA & NGHIỆM THU (VALIDATION)

1. **Cú pháp AST Python**:
   * Kiểm tra tự động bằng `python tools/validate_markdown_notebook_cells.py reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md` đạt 100% PASS trên cả 12 cell.
2. **Kiểm tra độ liên tục hình học nắp ca-pô**:
   * Tọa độ hoành độ x giữa điểm Index -2 và Index -1 trên mọi khung hình nhạy cảm 295 - 304 bắt buộc thỏa mãn Delta x <= 0.02 (< 25 pixels), triệt tiêu hoàn toàn bước nhảy 272 pixels.
3. **Đồng bộ hóa tài liệu**:
   * Tái sinh tệp HTML hiển thị bằng `python scratch/sync_html_docs.py`.
