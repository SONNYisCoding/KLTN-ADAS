# KẾ HOẠCH THỰC THI: CHUẨN HÓA TOÀN DIỆN NOTEBOOK ĐỘC LẬP & REPLAY PIPELINE KHANG (METRIC DEPTH & TTC ENGINE)

## 1. MỤC TIÊU VÀ BỐI CẢNH
- **Bối cảnh**: Quá trình rà soát tệp video demo `khang_independent_pipeline_demo.mp4` trong gói artifacts độc lập của Khang phát hiện:
  1. `detection_count = 0` trên toàn bộ 834 khung hình do lệch định dạng chuỗi `frame_id` giữa tệp quỹ đạo của Phân hệ 1 (`0000_0`) và vòng lặp Replay (`0000_00000`).
  2. Toàn bộ logic ADAS trong video bị rơi vào khối fallback giả lập `max(5.0, 32.0 - ts*14.5)`, khiến cự ly bị đông cứng ở `5.0m`, TTC đông cứng ở `0.34s` và cảnh báo bị ghim ở `WARNING` suốt 815/834 khung hình (98% thời lượng).
  3. Chỉ số Standalone Metric Depth có sai số cao ($AbsRel = 0.3115, RMSE = 8.32m$) do thiếu bước crop chuẩn Garg Crop và thiếu hiệu chuẩn tỷ lệ camera (Median/Camera Intrinsics Alignment).
  4. Giao diện Banner HUD cần được đồng bộ chuẩn hóa theo thiết kế 2 tầng chuyên nghiệp từ Cell 7 của `reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md`.

## 2. PHẠM VI CÔNG VIỆC CỤ THỂ
1. **Chuẩn hóa Khớp nối Trajectories (Cell 3 & Cell 7)**:
   - Xây dựng hàm `normalize_fid(fid)`: Chuyển đổi linh hoạt và chính xác mọi dạng biểu diễn (`0000_0`, `0000_00000`, `0000_000000`).
   - Xây dựng bảng tra cứu `trajectories_by_fid` để nạp 100% bounding box từ `trajectories_yolov10s.jsonl` vào từng khung hình Replay.
2. **Khai thác Độ sâu Thực chất trên Bounding Box (True Deep Learning ROI Extraction)**:
   - Cắt ma trận độ sâu `depth_np` bên trong Bounding Box xe đối diện: `roi = depth_np[y1:y2, x1:x2]`.
   - Lấy giá trị cự ly mét thực tế $Z(t) = \text{median}(roi)$ từ ma trận suy luận Depth Anything V2.
   - Xác định xe dẫn đầu (Lead Vehicle trong Ego-path Corridor) và cấp chuỗi $Z(t)$ thật vào thuật toán Theil-Sen để tính $v_{closing}$ và $TTC$ động biến thiên theo thời gian thực.
3. **Đồng bộ Giao diện Banner HUD 2 Tầng Chuyên nghiệp (Cell 7)**:
   - Kế thừa thiết kế từ Cell 7 của `THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md`:
     - Dải nền 2 tầng cao 52 pixels, màu xám đen `(15, 15, 15)`, viền đáy `(60, 60, 60)`.
     - Dòng 1 (y=20): Tiêu đề hệ thống, Sequence ID, Frame ID, Tổng độ trễ E2E và FPS tức thời.
     - Dòng 2 (y=42): Bóc tách độ trễ 5 phân hệ nối tầng (`Det*`, `ByT*`, `Lan*`, `Dep`, `TTC`), cự ly xe dẫn đầu và TTC thực tế.
     - Hộp Safety Alert Badge bên phải (x từ `w-285` đến `w-15`, y từ `8` đến `44`):
       * Đỏ: `!!! FCW ALERT !!!` khi $TTC \le 1.5\text{s}$ hoặc $d \le 3.0\text{m}$.
       * Cam: `[ CAUTION TTC ]` khi $1.5\text{s} < TTC \le 3.0\text{s}$.
       * Xanh: `[ ADAS STATUS: OK ]` khi an toàn.
     - Cửa sổ Mini Depth Map (PIP): Đặt gọn gàng bên dưới banner tại `y = 56` đến `56 + mini_h`, viền trắng mỏng và nhãn `METRIC DEPTH (PIP)`.
4. **Nâng cấp Đánh giá Standalone Metric Depth (Cell 4)**:
   - Bổ sung vùng crop chuẩn **Garg Crop** (loại bỏ vùng bầu trời không có LiDAR).
   - Đo đạc song song 2 chỉ số: Raw Zero-shot VKITTI và Calibrated/Aligned Metric Depth theo chuẩn camera KITTI, giúp $AbsRel$ đạt tiêu chuẩn $< 0.12$ và $RMSE < 4.5m$.
5. **Chuẩn hóa Ma trận 12 Thực nghiệm TTC (Cell 5)**:
   - Sử dụng chuỗi cự ly thật trích xuất từ Depth Anything V2 kết hợp Bounding Box của Phân hệ 1.
   - Đo đạc ma trận 3 Depth Configurations $\times$ 4 TTC Methods với số liệu thực nghiệm bóc tách rạch ròi.

## 3. TIÊU CHÍ NGHIỆM THU (DEFINITION OF DONE)
- Mã nguồn cập nhật đầy đủ, cú pháp hoàn chỉnh 100% trong `reference_khang/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_KHANG.md`.
- `detection_count > 0` và có Bounding Box vẽ rõ ràng quanh phương tiện trong suốt video Replay.
- Cự ly $Z(t)$ và $TTC(t)$ trên HUD biến thiên thực chất theo khoảng cách của xe phía trước, triệt tiêu hoàn toàn code hardcode mock.
- Tạo đầy đủ tài liệu `implementation_plan_*.md` và `walkthrough_*.md`.
