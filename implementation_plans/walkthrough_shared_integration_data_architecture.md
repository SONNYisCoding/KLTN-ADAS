# Walkthrough: Hoàn Thành Lập Tài Liệu Phân Tích Vai Trò và Kiến Trúc Gói Dữ Liệu 00_SHARED_INTEGRATION

## 1. Kết quả thực hiện
Đã khởi tạo thành công tài liệu quy chuẩn kỹ thuật chuyên khảo tại:
👉 [`reference/CAU_TRUC_VA_MA_NGUON_GOI_00_SHARED_INTEGRATION.md`](file:///e:/KLTN-ADAS/reference/CAU_TRUC_VA_MA_NGUON_GOI_00_SHARED_INTEGRATION.md) (đã tích hợp trọn vẹn toàn bộ ý nghĩa khoa học, Oracle Baseline và mã nguồn).

## 2. Các điểm cốt lõi đã được xác lập chính xác 100%
1. **Thông số kỹ thuật gói `00_SHARED_INTEGRATION`**:
   - 5.32 GiB (5.323.881.713 bytes), 6.607 tệp payload.
   - 18 video sequences liên tục từ KITTI Tracking: `dev` (5.089 frames qua 15 clips), `val` (1.462 frames qua 3 clips).
   - Tích hợp đồng bộ: Ảnh liên tục `image_02`, ma trận hiệu chuẩn camera `calib`, nhãn bám vết 3D `label_02`.
2. **Ý nghĩa thực nghiệm khoa học cho từng thành viên**:
   - Triết: Đo đạc HOTA, MOTA, IDF1, ID switches trực tiếp trên nhãn `label_02`.
   - Khang: Tận dụng `calib` và ground-truth 3D LiDAR để đo sai số vận tốc $v_{rel}$ và so sánh 4 thuật toán TTC trên chuỗi thời gian liên tục.
   - Quân: Kiểm nghiệm thuật toán B-Spline khử rung giật vạch làn và cảnh báo LDW trên video xe chạy thực tế.
3. **Cơ chế chẩn đoán Oracle Baseline**:
   - Dùng ground truth hoàn hảo tại từng stage để cô lập lỗi (Ablation Diagnostics).
4. **Cơ chế ghép nối 45 tổ hợp offline ($5 \times 3 \times 3$)**:
   - Mỗi model chạy inference 1 lần trên 6.551 frames $\rightarrow$ xuất JSONL.
   - Dùng `merge_frame_records()` ghép offline để quét toàn bộ 45 tổ hợp trên đường biên Pareto mà không tốn tài nguyên GPU.
5. **Hướng dẫn Runbook thực tế**:
   - Lệnh `verify_data.py` kiểm tra SHA-256.
   - Lệnh `prepare_member_view.py` mount tự động vào `ADAS_DATA_ROOT`.
