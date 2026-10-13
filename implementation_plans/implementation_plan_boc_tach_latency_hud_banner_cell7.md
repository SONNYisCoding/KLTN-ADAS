# Implementation Plan: Bóc Tách Độ Trễ Từng Phân Hệ Trên HUD Banner Video Replay (Cell 7)

## 1. Bối cảnh & Mục tiêu
Trong video Replay demo Cell 7 (`detection_tracking_pipeline_demo.mp4`), banner HUD cũ hiển thị `Lat: 22.5ms (Det: 17.7ms)`, trong đó `Det: 17.7ms` là tổng cộng dồn `inference_ms` của cả 3 phân hệ khiến người xem hiểu lầm rằng bộ phát hiện YOLOv10s bị chậm đi (so với thực tế đo ở TR-07 là ~9.35 ms). Đồng thời, người xem không thấy được cơ cấu độ trễ của từng phân hệ nối tầng.

**Mục tiêu**:
1. Bóc tách chi tiết độ trễ của từng thành phần trong chuỗi nối tầng ADAS:
   - `Det`: Detector Latency (YOLOv10s trên GPU, đo thực tế).
   - `ByT`: ByteTrack Association Latency (Kalman + Hungarian matching trên CPU, đo thực tế).
   - `Lan`: Lane Detection Latency (UFLDv2 reference mock: 4.7 ms).
   - `Dep`: Monocular Depth Latency (Depth Anything V2 reference mock: 6.5 ms).
   - `TTC`: Time-to-Collision Latency (Kinematics / Collision Engine reference mock: 1.5 ms).
   - `Total Lat`: Tổng thời gian xử lý toàn hệ thống (= Det + ByT + Lan + Dep + TTC).
   - `FPS`: Tốc độ khung hình tương ứng toàn Pipeline.
2. Định dạng chuỗi hiển thị HUD Banner:
   `FULL ADAS PIPELINE | Seq: <seq> | F: <f>/<total> | Lat: <total>ms (<fps>FPS) | [Det: <d>ms ByT: <b>ms Lan: <l>ms* Dep: <dp>ms* TTC: <t>ms*] | Risk: <risk>`
   - Đánh dấu `*` cho các giá trị Mock Reference trong giai đoạn kiểm thử độc lập của Phân hệ 1.
   - Sẵn sàng chuyển đổi 100% sang tham số thực đo khi tích hợp Master Pipeline chung cả 3 phân hệ mà không phải thay đổi giao diện HUD.
3. Cải thiện thẩm mỹ đồ họa HUD:
   - Thêm thanh nền bán trong suốt (semi-transparent dark banner bar) ở đỉnh khung hình.
   - Sử dụng `cv2.LINE_AA` khử răng cưa chữ để text sắc nét và nổi bật trên mọi bối cảnh video.

## 2. Các bước triển khai chi tiết

1. **Cập nhật `LiveTimingByteTrackAdapter` trong Cell 7**:
   - Khởi tạo và lưu trữ `self.last_det_ms` (thời gian mạng YOLOv10s) và `self.last_byt_ms` (thời gian thuật toán ByteTrack).
   - Trích xuất chính xác `det_ms = p_ms + i_ms + o_ms` và `byt_ms = max(0.0, t_ms - det_ms)`.

2. **Cập nhật `FrozenLaneReferenceAdapter` và `FrozenDepthTTCReferenceAdapter`**:
   - Định nghĩa rõ các thông số cấu thành:
     + `lan_ms = 4.7`
     + `dep_ms = 6.5`
     + `ttc_ms = 1.5`
   - Đảm bảo tính toán tổng độ trễ `total_lat_ms = det_ms + byt_ms + lan_ms + dep_ms + ttc_ms`.

3. **Cập nhật phần render khung hình video trong Cell 7**:
   - Vẽ dải băng HUD nền tối bán trong suốt:
     ```python
     hud_overlay = annotated.copy()
     cv2.rectangle(hud_overlay, (0, 0), (frame_w, 36), (15, 15, 15), -1)
     cv2.addWeighted(hud_overlay, 0.70, annotated, 0.30, 0, annotated)
     ```
   - Vẽ banner text bằng `cv2.LINE_AA` với màu vàng dạ quang `(0, 255, 255)` hoặc Cyan `(255, 255, 0)`.

4. **Đồng bộ tài liệu thiết kế**:
   - Cập nhật mã nguồn Cell 7 trong [reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md](file:///e:/KLTN-ADAS/reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md).
   - Xuất tài liệu walkthrough [walkthrough_boc_tach_latency_hud_banner_cell7.md](file:///e:/KLTN-ADAS/implementation_plans/walkthrough_boc_tach_latency_hud_banner_cell7.md).

## 3. Tiêu chuẩn Nghiệm thu (DoD)
- Banner hiển thị đầy đủ 5 thành phần: `Det`, `ByT`, `Lan`, `Dep`, `TTC` cùng tổng `Lat` và `FPS`.
- Chữ không bị che khuất hay chói lóa nhờ dải băng nền tối HUD.
- Dữ liệu `pipeline_replay_frames.csv` và `pipeline_replay_summary.json` khớp hoàn toàn với độ trễ đo đạc.
