# Walkthrough: Căn chỉnh ngang hàng LDW Engine với Lane Slicing & Chuẩn hóa Bus Dataflow

## 1. Bản chất vấn đề & Nhận định người dùng
- **Hiện tượng**: Đường bus dataflow từ `Lane Slicing` đến `LDW Engine` bị dốc xuống và cắt xuyên qua phần header/badge của khối `In-Path Vehicle Filter` (Cột 3).
- **Nguyên nhân cốt lõi**:
  - Cột 2 có 3 khối (`Lane Slicing`, `Object Detect`, `Metric Depth`). Do đó `Lane Slicing` nằm ở vị trí cao nhất (Row 1).
  - Cột 4 chỉ có 2 khối (`LDW Engine`, `FCW Engine`). Thuộc tính `justify-content: center` khiến toàn bộ Cột 4 bị co vào giữa trục dọc, đẩy `LDW Engine` tụt thấp xuống ngang tầm với Row 1.5 - Row 2.
  - Cột 3 cũng bị co vào giữa trục dọc, khiến `In-Path Vehicle Filter` nằm ngay trên đường chéo nối từ `Lane Slicing` xuống `LDW Engine`.
- **Giải pháp chính xác theo chỉ đạo người dùng**: Đưa khối `LDW Engine` lên cao ngang hàng (cùng cao độ Y) với khối `Lane Slicing`. Khi đó, đường tín hiệu nối giữa 2 khối là một **đường thẳng tắp 100% nằm ngang**, băng qua hành lang thông thoáng ở Row 1 của Cột 3, hoàn toàn không chạm vào bất kỳ khối nào.

---

## 2. Các thay đổi đã thực hiện

### 2.1. Cấu trúc CSS & Layout
- **Class `.card-spacer`**: Thêm vào CSS để làm khối placeholder ẩn ở Row 1 Cột 3 (`visibility: hidden !important; pointer-events: none !important; border-color: transparent !important; background: transparent !important; box-shadow: none !important; backdrop-filter: none !important;`).
- **Class `.col-engines`**: Thiết lập `justify-content: flex-start !important;` cho Cột 4 để `cardLDW` neo ở đỉnh cột.

### 2.2. Đồng bộ Cấu trúc HTML
- **Cột 3 (Spatial-Temporal Association)**:
  - Thêm thẻ placeholder `#col3Spacer` vào vị trí Row 1, đẩy `In-Path Vehicle Filter` xuống Row 2 (ngang hàng chuẩn xác với `Object Detect`) và `ByteTrack + ROI` xuống Row 3 (ngang hàng chuẩn xác với `Metric Depth`).
  - Đổi class từ `stage-col col-2cards` sang `stage-col` để đồng bộ gap khoảng cách giữa các hàng với Cột 2.
- **Cột 4 (Risk Engines)**:
  - Áp dụng class `col-engines`.

### 2.3. Căn chỉnh Tọa độ Y & Định tuyến Bus SVG
- Trong hàm `drawConnectors()`:
  - Tự động đồng bộ chiều cao `#col3Spacer` theo `cardLane.offsetHeight`.
  - Khóa đồng bộ tuyệt đối tọa độ Y của `cardLDW` theo `cardLane`:
    ```javascript
    ldw.style.marginTop = '0px';
    const laneRect = lane.getBoundingClientRect();
    const ldwRect = ldw.getBoundingClientRect();
    const diffY = laneRect.top - ldwRect.top;
    if (Math.abs(diffY) > 0.5) {
      ldw.style.marginTop = `${diffY.toFixed(1)}px`;
    }
    ```
  - Định tuyến kết nối `Lane Slicing -> LDW Engine`:
    ```javascript
    { 
      d: createStraightD(getAnchor(lane, 'right', 0.5), getAnchor(ldw, 'left', 0.5)), 
      marker: 'arrowLane', 
      color: '#38bdf8' 
    }
    ```
    Vì $Y_{start} = Y_{end}$, đường bus này là một đường thẳng nằm ngang hoàn hảo, bay qua không gian thông thoáng của Cột 3 ở độ cao an toàn (cách mép trên của `In-Path Vehicle Filter` từ 76px - 89px), chấm dứt hoàn toàn hiện tượng xuyên khối.

---

## 3. Hướng dẫn Người dùng Kiểm tra
1. Mở file [adas_pipeline_architecture.html](file:///e:/KLTN-ADAS/reference/adas_pipeline_architecture.html) trên trình duyệt.
2. Nhấn `Ctrl + F5` để làm mới hoàn toàn cache.
3. Kiểm tra ở cả 2 trạng thái:
   - **Chế độ đầy đủ (Detailed Mode)**: Khối `LDW Engine` nằm ngang hàng với `Lane Slicing`, đường bus màu xanh dương chạy thẳng tắp.
   - **Chế độ thu gọn (Toggle Specs -> Specs: Compact)**: Cả 2 khối vẫn giữ nguyên cao độ ngang bằng nhau, đường tín hiệu vẫn thẳng tắp và cách xa khối `In-Path Vehicle Filter`.
