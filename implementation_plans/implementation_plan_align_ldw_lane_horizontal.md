# Kế hoạch thực hiện: Căn chỉnh ngang hàng LDW Engine với Lane Slicing & Thẳng hàng Bus Dataflow

## 1. Mục tiêu & Bối cảnh
- **Vấn đề thực tế phát hiện**: Đường tín hiệu từ `Lane Slicing` đến `LDW Engine` hiện tại đi chéo xuống và cắt xuyên qua phần đầu của khối `In-Path Vehicle Filter` (Cột 3) do `LDW Engine` ở Cột 4 chỉ có 2 khối nên bị flex centering kéo xuống thấp.
- **Giải pháp dứt điểm theo chỉ đạo người dùng**:
  1. Đưa khối `LDW Engine` (Cột 4) lên cao ngang hàng với khối `Lane Slicing` (Cột 2).
  2. Bố trí khoảng trống ở Row 1 Cột 3 bằng một invisible spacer (`#col3Spacer`), đẩy `In-Path Vehicle Filter` xuống Row 2 (ngang hàng với `Object Detect`).
  3. Đường tín hiệu từ `Lane Slicing` sang `LDW Engine` trở thành đường thẳng tắp 100% nằm ngang (`createStraightD`), chạy qua khoảng trống phía trên của Cột 3, hoàn toàn không chạm hay xuyên qua bất kỳ khối nào.

## 2. Các bước sửa đổi chi tiết
1. **CSS (`adas_pipeline_architecture.html`)**:
   - Thêm class `.card-spacer` vô hình (`visibility: hidden !important; pointer-events: none !important; border-color: transparent !important; background: transparent !important; box-shadow: none !important; backdrop-filter: none !important;`).
   - Cập nhật flex layout cho Cột 4 (`.col-engines`) để `cardLDW` neo vững chắc ở Row 1.
2. **HTML Layout**:
   - Trong Cột 3: Bổ sung `#col3Spacer` ở vị trí con đầu tiên (Row 1), chuyển class cột thành `stage-col` để đồng bộ gap với Cột 2.
   - Trong Cột 4: Thêm class `.col-engines`.
3. **JavaScript Layout & Routing**:
   - Trong hàm `drawConnectors()`:
     - Đồng bộ chiều cao `#col3Spacer` bằng `lane.offsetHeight`.
     - Căn chỉnh chính xác tọa độ Y của `cardLDW` sao cho `ldw.getBoundingClientRect().top === lane.getBoundingClientRect().top` ở cả Chế độ Chi tiết và Chế độ Thu gọn (Compact Mode).
     - Định tuyến kết nối `Lane Slicing -> LDW Engine` thành `createStraightD(getAnchor(lane, 'right', 0.5), getAnchor(ldw, 'left', 0.5))` hoàn toàn nằm ngang, thẳng tắp.
4. **Kiểm tra và Bàn giao**:
   - Không chạy browser test tự động (tuân thủ chỉ đạo người dùng).
   - Cập nhật `walkthrough_align_ldw_lane_horizontal.md`.
