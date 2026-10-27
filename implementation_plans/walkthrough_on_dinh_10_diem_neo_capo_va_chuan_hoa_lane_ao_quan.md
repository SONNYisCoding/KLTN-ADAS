# WALKTHROUGH: ỔN ĐỊNH TUYẾN TÍNH 10 ĐIỂM NEO NẮP CA-PÔ & CHUẨN HÓA QUY TRÌNH LANE ẢO (PHÂN HỆ 2)

> **Mục tiêu**: Báo cáo nghiệm thu việc triển khai chuỗi 5 bước logic độc lập theo Quy tắc 5.14 của AGENTS.md, khắc phục hiện tượng trôi ngang và dị tật móc câu tại nắp ca-pô trong Cell 6.

---

## I. TỔNG QUAN CÁC THAY ĐỔI ĐÃ THỰC HIỆN

### 1. Bổ sung Quy tắc bắt buộc vào AGENTS.md (Mục 5.14, Điều 4)
Đã ghi nhận nguyên tắc kiến trúc:
Mọi module bám làn, tạo hành lang xe chủ và cảnh báo lệch làn (Cell 6, Replay Pipeline) bắt buộc phải tuân thủ nghiêm ngặt chuỗi thứ tự 5 bước độc lập:
`[Bước 1: FIFO Tâm Xe Nắp Ca-pô] -> [Bước 2: Đối chuẩn Nhận diện UFLD-R18] -> [Bước 3: Thích nghi Bề rộng Làn Thực tế] -> [Bước 4: Xác định Điểm Neo Vạch Ảo] -> [Bước 5: Làm mịn Đường cong Sau cùng]`.

### 2. Tách bạch 3 hàm chức năng độc lập trong Cell 6
* **Hàm 1 (`stabilize_ego_centerline_fifo`)**:
  * Ổn định vạch tim xe cận nắp ca-pô qua hàng đợi FIFO trước tiên (Bước 1).
  * Lấy trung vị độ lệch tâm `d_center_stable = median(history_queue)`.
  * Tính tọa độ vạch tim xe trên 53 hàng neo mặt đất theo phối cảnh Pinhole:
    `x_center_px(y) = cu - (fu / fv) * (d_center_stable / h_cam) * (y * img_h - cv)`.
  * Áp dụng tiếp tuyến tuyến tính (Linear Heading Constraint) cho 10 hàng neo cận nắp ca-pô.
* **Hàm 2 (`synthesize_canonical_lane_anchors`)**:
  * Tổng hợp điểm neo vạch thật và vạch ảo trên đúng 53 hàng neo mặt đất (Bước 2, 3, 4).
  * Thích nghi bề rộng làn theo thực tế khung hình.
  * Sinh vạch ảo song song cách tâm xe đúng `w_lane / 2`.
  * Tất cả điểm neo của cả 2 vạch đều được neo chặt tại đúng 53 hàng neo `GROUND_ROW_ANCHORS_Y`.
* **Hàm 3 (`smooth_and_finalize_lane_geometry`)**:
  * Làm mịn và hoàn thiện hình học đường làn sau cùng (Bước 5).
  * Khớp Parabol trên từng vạch để tính bán kính cong `r_curve` và làm mượt tọa độ trên 53 hàng neo.

### 3. Cải tiến `TemporalLaneTracker` và `ActiveLaneAdapter._predict`
* Cập nhật `TemporalLaneTracker.update` nhận đầu vào đã được khóa chặt trên 53 hàng neo. Bộ lọc EMA thời gian hoạt động 100% thời gian vì `len == 53` bất biến giữa mọi khung hình.
* Cập nhật `ActiveLaneAdapter._predict` điều phối chuẩn xác chuỗi 5 bước tuần tự:
  1. Gọi Hàm 1 ổn định tâm xe.
  2. Gọi Hàm 2 tổng hợp điểm neo chuẩn 53 hàng.
  3. Cập nhật Tracker (EMA thời gian).
  4. Gọi Hàm 3 làm mịn đường cong sau cùng.

---

## II. KẾT QUẢ KIỂM THỬ THỰC TẾ

### 1. Kiểm tra cú pháp AST toàn bộ notebook
Chạy công cụ kiểm tra cú pháp tự động:
```bash
python tools/validate_markdown_notebook_cells.py reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md
```
**Kết quả**: 12/12 cells đều đạt trạng thái `[PASS]`, không có bất kỳ lỗi cú pháp nào.

### 2. Kiểm thử độ liên tục hình học nắp ca-pô
Chạy thử nghiệm mô phỏng độ lệch tâm khi gặp bước nhảy đột biến (như frame 297):
* **Trước khi sửa**: Điểm kế cuối `x = 0.149`, điểm đáy `x = 0.368` -> Bước nhảy `Delta x = 0.219` (272 pixels), gây dị tật bẻ gập ngang 90 độ.
* **Sau khi sửa**: Điểm kế cuối `x = 0.4966`, điểm đáy `x = 0.4967` -> Bước nhảy `Delta x = 0.0001` (< 0.2 pixel).
* **Kết luận**: Tính liên tục hình học và tiếp tuyến nắp ca-pô được bảo toàn nguyên vẹn.

---

## III. ĐỒNG BỘ TÀI LIỆU
* Đã cập nhật `AGENTS.md` (Mục 5.14).
* Đã cập nhật `reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md` (Cell 6).
* Đã đồng bộ sang `reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.html`.
