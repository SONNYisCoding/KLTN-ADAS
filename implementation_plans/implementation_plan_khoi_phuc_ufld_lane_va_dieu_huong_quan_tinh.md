# KẾ HOẠCH THỰC THI: KHÔI PHỤC ĐỘ NHẠY UFLD-R18 & TÍCH HỢP ĐIỀU HƯỚNG QUÁN TÍNH CHO LANE C (QU-12)

## 1. Mục tiêu
Khắc phục triệt để 2 vấn đề lớn trong Cell 6 dẫn đến kết quả rỗng vạch và đông cứng trục Lane C tại CULane_Test_4:
1. Khôi phục tỷ lệ phát hiện vạch thực tế của UFLD-R18 bằng cách gỡ bỏ các tầng lọc cứng nhắc (`len < 10`, `span < 0.20`, `num_violations > 12`). Cho phép vạch thực tế hiển thị trung thực (màu vàng đậm `(0, 255, 255)`).
2. Kích hoạt bộ điều hướng quán tính thời gian (Temporal Kinematic Projection) cho 27 hàng nhìn xa (Idx 19..45) của Lane C khi không phát hiện được vạch mốc nào, triệt tiêu hoàn toàn hiện tượng đông cứng tại `x = 0.4908`.
3. Bảo toàn 26 hàng nắp ca-pô (Idx 46..71) khóa cứng trên trục tâm xe `CU_CAM / W_ORIG`.

## 2. Các tệp cần cập nhật
- [THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md](file:///e:/KLTN-ADAS/reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md) (Cell 6)
- Đồng bộ sang [THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.html](file:///e:/KLTN-ADAS/reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.html)

## 3. Các bước thực hiện
1. Hiệu chỉnh hàm `clean_and_interpolate_physical_lane`:
   - Hạ ngưỡng số điểm tối thiểu: `len(pts_raw) < 4`.
   - Bỏ điều kiện hủy bỏ `num_violations > 12`, thay vào đó giữ nguyên cơ chế kẹp biên độ dốc mượt mà.
2. Hiệu chỉnh hàm `decode_ufld_predictions_dict`:
   - Giảm ngưỡng tối thiểu số điểm neo từ 10 xuống 4 điểm (`len(lane_pts) >= 4`).
3. Hiệu chỉnh hàm `select_best_ego_lanes_from_dict`:
   - Hạ ngưỡng `min_pts_len = 4`, `min_span = 0.08` để kích hoạt đầy đủ các vạch xa và các vạch fallback Làn 0/3.
4. Hiệu chỉnh hàm `build_five_lane_system`:
   - Khi có vạch chuẩn thật: 27 hàng nhìn xa song song theo vạch chuẩn.
   - Khi mất vạch thật: 27 hàng nhìn xa suy biến theo quán tính mượt mà `d_stable` từ hàng đợi FIFO.
   - Tính toán liên tục `lateral_offset_meters` thực tế theo hình học camera và cập nhật FIFO.
5. Kiểm tra cú pháp toàn bộ tài liệu (đảm bảo 0 lỗi cú pháp Python và 0 ký tự dollar).
6. Đồng bộ HTML bằng `scratch/sync_html_docs.py`.
