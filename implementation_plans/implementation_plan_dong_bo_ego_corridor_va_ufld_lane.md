# IMPLEMENTATION PLAN: ĐỒNG BỘ HÀNH LANG XE CHỦ (EGO CORRIDOR) VỚI ĐIỂM NEO UFLD-R18 & PHỐI HỢP LIÊN PHÂN HỆ 1-3

> **Trọng tâm Nghiên cứu & Cam kết Học thuật**:
> - Khẳng định quyền **Ưu tiên số 1 của mô hình Deep Learning UFLDv2 (ResNet-18)**: Tuyệt đối không dùng BBox của xe đỗ để bẻ cong hoặc làm biến dạng vạch kẻ đường thật của UFLDv2.
> - Phân định rõ ràng: **4 Vạch Sơn Đường Bộ** (`lane 0, 1, 2, 3`) từ UFLDv2 vs **2 Vạch Hành Lang Xe Chủ** (`lane L, lane R`) đối xứng quanh tim xe (`lane C`).
> - Khóa hệ thống neo **72 Hàng Neo Ngang (Row Anchors)** của UFLDv2 làm chuẩn quy chiếu đồng phẳng tuyệt đối về cao độ ảnh `y` và cự ly độ sâu thực tế `Z`.
> - Tích hợp tham số hóa loại xe (`vehicle_type`: Sedan 1.85m, SUV 2.0m, Truck 2.5m) để xác định kích thước hành lang và khoảng cách cảnh báo chệch làn (LDW).
> - Tính toán cảnh báo chệch làn (LDW) bằng trung bình khoảng cách qua cửa sổ trượt (12 điểm neo gần nắp capo) để chống nhiễu vi mô.
> - Kết hợp chặt chẽ Phân hệ 1 (YOLOv10s + ByteTrack) và Phân hệ 3 (Depth Anything V2 + Metric TTC) để đánh giá vật thể lấn làn, cắt ngắn hành lang ngã ba, và cảnh báo va chạm theo TTC.

---

## 1. MỤC TIÊU CỐT LÕI & TIÊU CHUẨN ĐẠT ĐƯỢC (DoD)

1. **Bảo Toàn Hình Học UFLD-R18**:
   - Khi có vạch sơn hợp lệ, giữ nguyên vẹn 100% tọa độ vạch Parabol của UFLD-R18.
   - Bãi bỏ hoàn toàn hàm kẹp biên thô bạo (`clamp_corridor_with_parked_obstacles`) đã gây ra hiện tượng gãy mỏ chim và đường xiên chéo dị dạng cắt qua thân xe tại Seq 0000 F141.
2. **Hành Lang Xe Chủ Ảo Chuẩn Hóa Trên 72 Rows**:
   - Đường tim xe `lane C` chạy thẳng dọc trục quang học `cu = 609.56 px` từ nắp capo lên chân trời `cv = 172.8 px`.
   - Khi mất vạch (đường ngõ hẻm F140–F154 Seq 0000, ngã tư Seq 0001 / 0002): Hệ thống kích hoạt cặp vạch ảo `lane L` và `lane R` song song cách `lane C` một khoảng `W_vehicle / 2 + d_margin` (với xe con KITTI là `1.85m / 2 + 0.35m = 1.275m`).
   - Mọi điểm neo vạch ảo được nội suy trên đúng 72 tung độ neo `y` của UFLDv2, đảm bảo 100% đồng phẳng mặt đường, triệt tiêu cảm giác vạch bị "bay" hay lệch cao độ.
3. **Cảnh Báo Lệch Làn (LDW) Bằng Cửa Sổ Trượt Trung Bình (Window Averaged LDW)**:
   - Khi có vạch thật: Tính khoảng cách từ tim xe `lane C` đến vạch trái `lane 1` hoặc vạch phải `lane 2` trên 12 hàng neo gần xe nhất (`y in [0.75, 1.0]`).
   - Lấy trung bình khoảng cách để triệt tiêu nhiễu pixel.
   - So sánh với ngưỡng an toàn: Nếu `dist_avg <= (W_vehicle / 2 + 0.15m)`, phát cảnh báo chệch làn theo ISO 17361.
4. **Phối Hợp Liên Phân Hệ 1 & 3 Chính Xác**:
   - Phân hệ 1: BBox xe đỗ được xem là vật cản biên đường (`ROADSIDE_SAFE`), nếu lấn vào hành lang thì dán nhãn `[STRADDLE]` / `[IN-LANE]`, không làm méo vạch.
   - Phân hệ 3: Dùng cự ly Metric Depth Z để cắt ngắn hành lang trước tường chắn ngã ba (TH-02B), tính TTC cảnh báo nguy cơ va chạm cho các vật thể lọt vào giữa `lane L` và `lane R`.
5. **Kế Thừa Toàn Bộ Các Giải Pháp Nâng Cao Đã Đạt Chuẩn**:
   - Giữ nguyên `filter_spatial_lateral_drift` (lọc độ dốc không gian).
   - Giữ nguyên `smooth_lane_curve` (làm mượt Parabol có trọng số).
   - Giữ nguyên `TemporalLaneTracker` với Adaptive EMA (`alpha = 0.65 - 0.95`), Kalman 1D trên độ cong `c = 1 / R`, và Cosine blend window khi chuyển tiếp.
   - Giữ nguyên `estimate_dynamic_horizon` (`cv_dyn`).

---

## 2. LỘ TRÌNH THỰC HIỆN TUẦN TỰ (4 GIAI ĐOẠN)

### Giai Đoạn 1: Cập Nhật Tài Liệu Kỹ Thuật Chuyên Sâu
- Cập nhật [THIET_KE_THUAT_TOAN_BAM_LAN_ROBUST_VA_DAP_UNG_ISO17361.md](file:///e:/KLTN-ADAS/reference_quan/THIET_KE_THUAT_TOAN_BAM_LAN_ROBUST_VA_DAP_UNG_ISO17361.md):
  - Bổ sung Mục 10: Phân định 4 vạch đường bộ vs 2 vạch hành lang xe chủ (lane L, lane R).
  - Làm rõ nguyên tắc phân cấp ưu tiên số 1 cho UFLD-R18.
  - Định nghĩa công thức toán học hệ neo chuẩn 72 rows và phép đo LDW trung bình qua cửa sổ trượt.
  - Phân tích cơ chế tích hợp liên phân hệ 1 và 3.
- Chạy đồng bộ tự động sang [THIET_KE_THUAT_TOAN_BAM_LAN_ROBUST_VA_DAP_UNG_ISO17361.html](file:///e:/KLTN-ADAS/reference_quan/THIET_KE_THUAT_TOAN_BAM_LAN_ROBUST_VA_DAP_UNG_ISO17361.html).

### Giai Đoạn 2: Kiểm Chứng Toán Học & Động Học Qua Script Độc Lập
- Tạo script kiểm thử [test_ego_corridor_and_ufld_alignment.py](file:///e:/KLTN-ADAS/scratch/test_ego_corridor_and_ufld_alignment.py):
  - Kiểm tra tính đồng phẳng của vạch ảo trên 72 hàng neo UFLDv2.
  - Kiểm tra phép tính LDW trung bình qua cửa sổ trượt 12 điểm neo.
  - Kiểm tra phân loại vật thể BBox lọt vào hành lang xe chủ.
  - Đảm bảo 100% test case vượt qua không có lỗi.

### Giai Đoạn 3: Tái Cấu Trúc & Tinh Chỉnh Mã Nguồn Cell 6 & Cell 7 Trong Master Notebook
- Rà soát toàn diện Cell 6 trong [THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md](file:///e:/KLTN-ADAS/reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md):
  - Loại bỏ hàm kẹp biên thô bạo `clamp_corridor_with_parked_obstacles`.
  - Bổ sung hằng số xe chủ `VEHICLE_WIDTH = 1.85` (chuẩn xe con KITTI).
  - Chuẩn hóa hàm sinh hành lang ảo `generate_ego_corridor_72rows(cu, cv, fu, h_cam, vehicle_width)` dựa trên đúng danh sách 72 row anchors của UFLDv2.
  - Tích hợp hàm tính LDW trung bình qua cửa sổ trượt `compute_windowed_lateral_offset`.
  - Điều chỉnh `ActiveLaneAdapter._predict`:
    * Nếu UFLDv2 có vạch thật: Ưu tiên số 1, giữ nguyên vạch thật.
    * Nếu mất vạch (đường bê tông không vạch / ngã tư): Dựng hành lang `lane L, lane R` từ `lane C`.
    * Truyền đúng trạng thái vạch vào `TemporalLaneTracker` để không bị đè bởi bộ đệm Coasting cũ.
- Rà soát Cell 7:
  - Cập nhật logic vẽ HUD và phân loại BBox trong làn dựa trên hành lang đồng bộ mới.

### Giai Đoạn 4: Nghiệm Thu Cú Pháp & Sẵn Sàng Chạy Replay
- Chạy [check_notebook_syntax.py](file:///e:/KLTN-ADAS/scratch/check_notebook_syntax.py) để đảm bảo 10/10 Cells đạt cú pháp Python hợp lệ 100%.
- Cập nhật tệp theo dõi tiến độ [walkthrough_dong_bo_ego_corridor_va_ufld_lane.md](file:///e:/KLTN-ADAS/implementation_plans/walkthrough_dong_bo_ego_corridor_va_ufld_lane.md).
