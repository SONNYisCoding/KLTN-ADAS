# NHẬT KÝ THỰC THI (WALKTHROUGH): KHÔI PHỤC ĐỘ NHẠY UFLD-R18 & TÍCH HỢP ĐIỀU HƯỚNG QUÁN TÍNH CHO LANE C (QU-12)

## 1. Bối cảnh & Vấn đề thực tế từ CULane_Test_4
Khi kiểm tra kết quả chạy Replay từ `CULane_Test_4` trên toàn bộ 834 khung hình KITTI:
- 88.5% khung hình bị rỗng vạch thật (`left: []`, `right: []` chỉ xuất hiện ở 11.5% số frame).
- Trục tim Lane C bị đơ cứng tuyệt đối tại `x = 0.49078848631239935` từ nắp ca-pô lên chân trời ở 100% khung hình không có vạch mốc.
- Hành lang Lane L và Lane R song song đơ cứng quanh trục chết, không phản ánh chuyển động của xe khi ôm cua.

## 2. Các chỉnh sửa kỹ thuật đã hoàn thành
1. **Khôi phục độ nhạy vạch thật UFLD-R18 trong [THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md](file:///e:/KLTN-ADAS/reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md)**:
   - Trong `clean_and_interpolate_physical_lane`: Hạ ngưỡng số điểm tối thiểu từ 10 xuống 4 (`len >= 4`), hạ biên độ cao dọc tối thiểu từ 0.20 xuống 0.05 (`min_span >= 0.05`), loại bỏ lệnh hủy bỏ vạch khi có nhiều vi phạm dốc, thay vào đó kẹp biên mượt mà từng bước (`sign * lim_px`).
   - Trong `decode_ufld_predictions_dict`: Hạ ngưỡng tối thiểu số điểm neo từ 10 xuống 4 điểm (`len >= 4`).
   - Trong `select_best_ego_lanes_from_dict`: Hạ ngưỡng `min_pts_len = 4`, `min_span = 0.05`, mở rộng vùng tìm kiếm để kích hoạt đầy đủ vạch mốc và vạch fallback Làn 0 / Làn 3.
   - Trong `process_frame`: Chỉnh ngưỡng tồn tại `exist_thresh` thành 0.40 (tối ưu hóa cho cross-domain KITTI từ mô hình CULane).

2. **Kích hoạt Bộ Sinh Điểm Neo Quán Tính Thời Gian (Temporal Kinematic Projection) cho Lane C**:
   - Trong `build_five_lane_system`: Tính toán độ lệch tâm ngang và ổn định qua bộ lọc FIFO trước.
   - Khi có vạch chuẩn thật: 27 hàng nhìn xa (Idx 19..45) uốn lượn song song theo vạch chuẩn thật bằng Smoothstep S-curve.
   - Khi mất vạch thật: 27 hàng nhìn xa suy biến theo quán tính động học lịch sử `d_stable` của xe bằng Smoothstep S-curve, nối mượt từ nắp ca-pô ra chân trời.
   - 26 hàng nắp ca-pô (Idx 46..71) luôn khóa cứng 100% trên trục camera `CU_CAM / W_ORIG`.

## 3. Kiểm chứng
- Kiểm tra số lượng ký tự dollar (`$`): Đạt 0 ký tự.
- Kiểm tra biên dịch cú pháp Python độc lập (`py_compile`): 12/12 khối mã Python đều vượt qua 100%.
- Đồng bộ hóa HTML: Đã cập nhật [THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.html](file:///e:/KLTN-ADAS/reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.html).
