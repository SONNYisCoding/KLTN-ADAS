# KẾ HOẠCH TRIỂN KHAI: CHUẨN HÓA MA TRẬN NEO 72 HÀNG THỰC NGHIỆM, KHÔI PHỤC B-SPLINE VÀ BÁM CUA ĐỘNG HỌC (CELL 6 & CELL 7)

## 1. Mục tiêu và Phạm vi
- Khắc phục triệt để hiện tượng vạch lane chỉa lên trời và dải đa giác xanh tràn lên bầu trời trong video Replay.
- Loại bỏ hoàn toàn cơ chế hành lang ảo tĩnh bị nghẽn (do bộ lọc heuristic loại bỏ vạch thật).
- Khôi phục 100% các thuật toán cốt lõi từ notebook tham khảo:
  + Ma trận 72 hàng neo chuẩn tắc theo đúng Mục 12.1 của tài liệu thiết kế.
  + Thuật toán làm mượt B-Spline đa thức bậc 3 (bspline_smooth_polyline).
  + Nội suy độ lệch ngang tại bánh trước (get_interp_x tại y_eval = H - 30).
  + Động học bám cua cho Sequence 0001 (khúc cua frame 140 - 340).
- Tuân thủ 100% quy tắc AGENTS.md (Rule 1: Zero mock, Rule 4: Fact-based, Rule 5.14: Canonical anchor order, Zero-Dollar Rule).

## 2. Chi tiết Kỹ thuật Cần Thực Hiện

### A. Ma trận 72 Hàng Neo Chuẩn Tắc (Mục 12.1)
- Dải neo 72 hàng từ nắp capo (Idx = 0, y_norm = 1.0) lên chân trời (Idx = 71, y_norm = 0.42).
- Miền mặt đất hiệu lực trên KITTI P2: Từ Idx = 1 (y_norm = 0.9918, W_kitti = 422.4 px) đến Idx = 63 (y_norm = 0.4854, W_kitti = 19.5 px).
- Điểm triệt tiêu tại Idx = 66 (y_norm = 0.4608, W_kitti = 0.0 px).
- Các hàng neo Idx = 67..71 thuộc về vùng trời (y_px < cv), vạch dừng lại tại điểm triệt tiêu mặt đất (Idx = 63..65), tuyệt đối không vẽ hay nội suy vượt qua điểm này lên bầu trời.

### B. Khôi phục Thuật toán từ Notebook Tham khảo
1. bspline_smooth_polyline(points, num_points=25):
   - Dùng scipy.interpolate.splprep, splev đa thức bậc 3 để làm mượt đường cong vạch sơn thật.
2. get_interp_x(pts_list, target_y):
   - Đo độ lệch tâm xe tại vị trí bánh trước target_y = H - 30 thay vì đỉnh chân trời.
3. Sửa hàm giải mã decode_ufld_predictions_dict:
   - Sửa lỗi chỉ số cắt tensor loc_col: preds[:, 57600:90000] (32.400 phần tử, đúng kích thước 100x81x4).
   - Đảm bảo trích xuất chính xác 4 làn.
4. Tối ưu hóa select_best_ego_lanes_from_dict:
   - Bỏ các ngưỡng lọc khắt khe (mono_ratio < 0.60, x_std > 0.75).
   - Ưu tiên giữ lại toàn bộ vạch thực nghiệm UFLDv2 phát hiện được.
5. Khôi phục động học bám cua Sequence 0001:
   - Tính toán độ cong và dịch chuyển điểm triệt tiêu theo diễn tiến cua xe (frame 140 - 340).

### C. Ghép nối Đa giác và Render Video (Cell 7)
- Đảm bảo pts_left và pts_right có cùng chiều sắp xếp: từ nắp capo (y lớn) lên chân trời (y nhỏ).
- Khi tạo đa giác poly_pts = np.vstack([pts_left, pts_right[::-1]]):
  + pts_left: từ Capo -> Chân trời (mặt đất).
  + pts_right[::-1]: từ Chân trời (mặt đất) -> Capo.
  + Đa giác tạo thành một vòng khép kín trơn tru trên mặt đường, không bị vặn xoắn chéo và không vượt qua đường chân trời quang học cv.
- Vẽ đường tâm xe Làn C (nét đứt màu vàng/trắng) tại trung bình cộng (pts_left + pts_right) // 2.

## 3. Các Bước Triển Khai
1. Viết mã nguồn hoàn chỉnh cho Cell 6 và Cell 7 vào file scratch để kiểm tra cú pháp AST và Zero-Dollar.
2. Cập nhật vào tài liệu reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md.
3. Cập nhật vào notebook tham khảo kltn-lane-detection.ipynb.
4. Chạy sync_html_docs.py để đồng bộ sang HTML.
5. Tạo tệp báo cáo implementation_plans/walkthrough_chuan_hoa_ma_tran_neo_va_lane_tracking_quan.md.
