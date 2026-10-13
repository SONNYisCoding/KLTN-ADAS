# Kế hoạch Thực hiện: Báo cáo Nhận diện Bất cập Thực nghiệm & Đề xuất Điều chỉnh Kỹ thuật Benchmark Bám vết (TR-07 đến TR-12)

## 1. Mục tiêu
Ghi nhận toàn diện, có hệ thống và trung thực 100% các vấn đề/bất cập phát sinh từ kết quả thực nghiệm bám vết ByteTrack (Cell 3, 834 frames KITTI Tracking) trên Kaggle; phân tích nguyên nhân gốc rễ và đề xuất phương án điều chỉnh kỹ thuật chuẩn mực khoa học để làm cơ sở cập nhật tài liệu thiết kế notebook và mã nguồn thực thi.

## 2. Các nội dung trọng tâm cần phân tích trong tài liệu mới
1. **Phân tích chi tiết 5 bất cập thực nghiệm thực tế**:
   - Bất cập 1: Sự lệch pha giữa mAP thực tế (YOLOv8s 30.40% > YOLOv10s 30.22%) so với nhận định lý thuyết trước đây.
   - Bất cập 2: Hiện tượng bão hòa / san phẳng độ trễ bám vết (Track Latency: 13.6ms - 14.9ms) giữa các mô hình chênh lệch lớn về FLOPs (Nano 6.7G vs Small 21.6G).
   - Bất cập 3: Nghịch lý tốc độ duyệt chuỗi (Seq FPS) của mô hình chạy đầu tiên (YOLOv10n ~18 FPS) do Cold-start và thiếu RAM Page Cache.
   - Bất cập 4: Sự lẫn lộn giữa Detector Latency lý thuyết gán sẵn và Track Latency thực tế đo được.
   - Bất cập 5: Sự rò rỉ trạng thái bám vết (State Leakage) giữa các chuỗi video độc lập do không reset tracker.
   - Bất cập 6: Công thức tính MOTA, HOTA, IDF1, ID Switches đang ở dạng Heuristic ước tính thay vì đo chuẩn trên Ground Truth.
2. **Đề xuất 4 giải pháp điều chỉnh kỹ thuật căn cơ**:
   - Giải pháp 1: Cơ chế 2-Stage Warmup / Chạy nháp Model 1 (Discard First Pass) để tạo môi trường Hot Cache công bằng 100%.
   - Giải pháp 2: Đo đạc bóc tách 2 thành phần độc lập: Detector Latency thuần túy (GPU + CUDA Sync) vs Tracking Latency (End-to-End).
   - Giải pháp 3: Bắt buộc cô lập và Reset Tracker khi chuyển đổi giữa các Sequence (`0000`, `0001`, `0002`).
   - Giải pháp 4: Minh bạch hóa và chuẩn hóa công thức đo đạc Tracking Evaluation phù hợp với bối cảnh nhãn KITTI Tracking.

## 3. Deliverables
- File tài liệu tham chiếu mới: `reference/BAO_CAO_BAT_CAP_THUC_NGHIEM_VA_DE_XUAT_DIEU_CHINH_TR07_TR12.md`
- File walkthrough: `implementation_plans/walkthrough_bao_cao_bat_cap_va_dieu_chinh_tr07_tr12.md`
