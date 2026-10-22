# IMPLEMENTATION PLAN: THIẾT KẾ THUẬT TOÁN BÁM LÀN MẠNH MẼ (ROBUST LANE TRACKING) & ĐỐI CHUẨN ISO 17361 CHO CELL 6 & CELL 7

- **Phân hệ**: Phân hệ 2 (Lane Detection & Integration Lead - Quân).
- **Mục tiêu**: Khắc phục triệt để các lỗi thị giác trong video `replay_master_pipeline_demo.mp4` (lệch sang vỉa hè do bóng cây ở Seq 0000, gập mỏ chim ở ngã tư Seq 0002, gán nhầm vật thể trên vỉa hè thành `[IN-LANE]`).
- **Tài liệu phân tích**: [THIET_KE_THUAT_TOAN_BAM_LAN_ROBUST_VA_DAP_UNG_ISO17361.md](file:///e:/KLTN-ADAS/reference_quan/THIET_KE_THUAT_TOAN_BAM_LAN_ROBUST_VA_DAP_UNG_ISO17361.md).

---

### CÁC BƯỚC THỰC HIỆN

1. **Bước 1**: Viết tài liệu phân tích kỹ thuật và đối chuẩn khoa học ISO 17361 chuyên sâu tại `reference_quan/THIET_KE_THUAT_TOAN_BAM_LAN_ROBUST_VA_DAP_UNG_ISO17361.md`. (Đã hoàn thành)
2. **Bước 2**: Nâng cấp mã nguồn **Cell 6** trong [THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md](file:///e:/KLTN-ADAS/reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md):
   - Xây dựng lớp `GeometricPlausibilityGate`: Kiểm định góc dốc `|dx/dy| <= 0.85`, tính đơn điệu của vạch dọc, và kiểm định bề rộng làn vật lý `2.7m <= W <= 4.2m`.
   - Xây dựng lớp `ParabolicLaneFitter`: Thay thế B-Spline tự do bằng mô hình Parabol bậc 2 `x(y) = a*y^2 + b*y + c` đơn điệu, triệt tiêu 100% hiện tượng mỏ chim.
   - Xây dựng lớp `LaneStateKalmanFilter`: Bộ lọc trạng thái Kalman 4D theo dõi `[d_center, v_d, W_lane, curvature]`, có cửa sổ loại bỏ ngoại lai (Residual Gate) và cơ chế duy trì quán tính (Coasting) khi qua ngã tư.
   - Cập nhật `ActiveLaneAdapter`: Tích hợp đầy đủ các module trên và chính sách trạng thái ISO 17361 (`NORMAL_LANE`, `STANDBY`).
   - Sửa logic `filter_ego_lane_objects`: Chỉ gán `[IN-LANE]` cho vật thể nằm trên mặt đường thực tế, loại bỏ người đi bộ/xe đạp trên vỉa hè.
3. **Bước 3**: Cập nhật **Cell 7** trong [THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md](file:///e:/KLTN-ADAS/reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md):
   - Bổ sung hiển thị trạng thái `LDW: STANDBY (INTERSECTION)` hoặc `LDW: STANDBY (UNMARKED)` khi xe đi qua giao lộ hoặc đường không vạch.
   - Đảm bảo giữ nguyên kiến trúc Prefetch RAM Buffer và Decoupled 2-Phase Benchmarking.
4. **Bước 4**: Kiểm tra cú pháp toàn bộ notebook bằng Python AST Parser và nghiệm thu tài liệu walkthrough.
