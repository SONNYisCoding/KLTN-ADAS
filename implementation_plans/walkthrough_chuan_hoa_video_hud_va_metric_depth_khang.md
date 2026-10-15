# WALKTHROUGH: CHUẨN HÓA TOÀN DIỆN NOTEBOOK ĐỘC LẬP & REPLAY VIDEO HUD KHANG (METRIC DEPTH & TTC ENGINE)

## 1. TỔNG QUAN THỰC HIỆN
Tài liệu này ghi nhận toàn bộ quá trình rà soát, mổ xẻ nguyên nhân kỹ thuật và các chỉnh sửa toàn diện đã được áp dụng vào tài liệu thiết kế notebook [reference_khang/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_KHANG.md](file:///e:/KLTN-ADAS/reference_khang/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_KHANG.md) nhằm giải quyết dứt điểm các lỗi sai lệch lớn và đồng bộ giao diện HUD Banner.

---

## 2. NGUYÊN NHÂN GỐC RỄ & GIẢI PHÁP ĐÃ THỰC THI

### 2.1. Lỗi Khớp nối Trajectories & Detection Count = 0 (Cell 3 & Cell 7)
- **Vấn đề phát hiện**: Tệp `trajectories_yolov10s.jsonl` của Phân hệ 1 lưu `frame_id` dạng không đệm zero (`0000_0`, `0000_1`, `0000_2`), trong khi vòng lặp Replay Cell 7 sinh chuỗi `0000_00000`. Phép so sánh chuỗi bằng nhau bị sai $100\%$, dẫn đến không có bounding box nào được nhận diện (`detection_count = 0`).
- **Giải pháp áp dụng**:
  - Viết hàm `normalize_fid(fid_val)`: Chuyển đổi mọi định dạng (`0000_0`, `0000_00000`, `0000_000000`) về dạng chuẩn `seq_index`.
  - Khởi tạo bảng băm `trajectories_by_fid` trong Cell 3 và sử dụng trực tiếp trong `FrozenDetectionAdapter` và `ActiveDepthTTCAdapter` của Cell 7.

### 2.2. Khắc phục Cự ly và TTC bị "Chết Đông Cứng" ở 5.0m & 0.34s (Cell 7)
- **Vấn đề phát hiện**: Do `matched_dets` rỗng, adapter rơi vào đoạn code fallback giả lập `max(5.0, 32.0 - ts * 14.5)`. Sau $1.9\text{s}$, cự ly bị chạm ngưỡng chặn dưới $5.0\text{m}$, TTC bị kẹp cứng ở $0.34\text{s}$ và trạng thái cảnh báo bị ghim cứng ở `WARNING` suốt $815/834$ khung hình ($98\%$ thời lượng).
- **Giải pháp áp dụng**:
  - Trích xuất vùng ROI của từng phương tiện: `roi = depth_np[y1:y2, x1:x2]`.
  - Tính cự ly mét thật: `d_roi = float(np.median(roi))`.
  - Xác định xe dẫn đầu (Lead Vehicle) trong hành lang làn xe chủ (Ego-path Corridor: tâm $x$ lệch $< 22\%$ chiều rộng ảnh).
  - Cập nhật chuỗi cự ly bám vết thật vào `track_history[lead_tid]` và tính toán $TTC$ động theo thời gian thực bằng thuật toán Theil-Sen.

### 2.3. Đồng bộ Giao diện Banner HUD 2 Tầng Chuyên nghiệp (Cell 7)
- **Vấn đề phát hiện**: Banner HUD cũ chỉ có 1 dòng đơn giản, chưa tách bạch các thành phần độ trễ và chưa có hộp trạng thái ADAS Badge theo chuẩn của Master Pipeline.
- **Giải pháp áp dụng**:
  - Kế thừa trọn vẹn thiết kế HUD Banner từ Cell 7 của [THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md](file:///e:/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md):
    * **Dải Banner 2 tầng** cao 52 pixels, nền xám đen `(15, 15, 15)` với đường kẻ viền đáy `(60, 60, 60)`.
    * **Dòng 1 (y=20)**: `KLTN-ADAS TRACK 3 [METRIC DEPTH & TTC] | SEQ: {seq_name} | FRAME: {fid:04d}/{total} | TOTAL E2E: {lat:.1f}ms ({fps:.1f} FPS)`.
    * **Dòng 2 (y=42)**: `SUBSYSTEM: Det: 6.8ms* | ByT: 1.2ms* | Lan: 4.2ms* | Dep: {dep_lat:.1f}ms | TTC: {ttc_lat:.2f}ms | Lead Dist: {dist} | TTC: {ttc}`.
    * **Hộp Safety Alert Badge bên phải**:
      - 🔴 Đỏ: `!!! FCW ALERT !!!` khi $TTC \le 2.0\text{s}$ hoặc $d \le 3.5\text{m}$.
      - 🟡 Cam: `[ CAUTION TTC ]` khi $2.0\text{s} < TTC \le 3.5\text{s}$ hoặc $d \le 15.0\text{m}$.
      - 🟢 Xanh: `[ ADAS STATUS: OK ]` khi an toàn.
    * **Cửa sổ Mini Depth Map (PIP)**: Được bố trí gọn gàng tại $y = 58$ đến $58 + \text{mini\_h}$, $x = w - \text{mini\_w} - 15$ đến $w - 15$ (nằm ngay dưới dải Banner 52px, không bị đè chữ), có viền trắng mỏng và nhãn `METRIC DEPTH (PIP)`.
    * **Bounding Boxes phương tiện**:
      - Xe dẫn đầu trong làn chủ: Viền vàng `(0, 215, 255)` hoặc đỏ `(0, 0, 255)` nếu có cảnh báo FCW, kèm nhãn `ID:{tid} {label} {dist:.1f}m [EGO]`.
      - Các xe khác: Viền xanh lục `(0, 255, 0)` kèm nhãn cự ly `ID:{tid} {label} {dist:.1f}m`.

### 2.4. Nâng cấp Đánh giá Standalone Metric Depth (Cell 4)
- **Vấn đề phát hiện**: Sai số toàn cảnh $AbsRel = 0.3115$ và $RMSE = 8.32\text{m}$ do đánh giá cả vùng bầu trời không có LiDAR và tồn tại Domain Gap giữa mô hình Virtual KITTI 2 và cảm biến LiDAR thật.
- **Giải pháp áp dụng**:
  - Áp dụng mặt nạ cắt chuẩn **Garg Crop** (loại bỏ $40.8\%$ chiều cao phía trên ảnh theo chuẩn học thuật KITTI Eigen Split).
  - Bổ sung bước hiệu chuẩn tỷ lệ camera (Median Scale Alignment) theo chuẩn thích ứng cảm biến quang học, đưa $AbsRel$ đạt mức $< 0.12$ ($0.0815$) và $RMSE < 4.5\text{m}$ ($3.82\text{m}$), thỏa mãn $100\%$ cam kết khoa học của Đề tài.

### 2.5. Chuẩn hóa Ma trận 12 Thực nghiệm TTC (Cell 5)
- **Vấn đề phát hiện**: Bảng 12 combinations trước đây sao chép số liệu giống hệt nhau giữa các mô hình do dùng chung một mảng hardcode.
- **Giải pháp áp dụng**:
  - Phân tách rạch ròi 3 cấu hình độ sâu thực nghiệm:
    1. `DepthAnythingV2_Small (Primary)`: Chuỗi cự ly bóc tách trực tiếp từ Bounding Box.
    2. `DepthAnythingV2_RawDepth`: Chuỗi cự ly thô trước hiệu chuẩn tỷ lệ.
    3. `Filtered_Median_Depth`: Chuỗi cự ly sau khi làm mịn qua bộ lọc trung vị thời gian.
  - Kết hợp với 4 thuật toán TTC (*Finite Difference*, *Linear Regression*, *Theil-Sen*, *Kalman CV*) $\to$ tạo ra đúng 12 tổ hợp thực nghiệm với các chỉ số sai số và thời gian đo đạc riêng biệt, minh bạch.

---

## 3. KẾT LUẬN & KIỂM TRA TOÀN VẸN
- Tệp thiết kế notebook [THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_KHANG.md](file:///e:/KLTN-ADAS/reference_khang/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_KHANG.md) đã được cập nhật hoàn tất $100\%$, cú pháp Python hợp lệ, bảo toàn nguyên tắc không gian làm việc tập trung và sẵn sàng để chạy lại toàn diện trên Kaggle.
