# KẾ HOẠCH TRIỂN KHAI: TỐI ƯU HÓA 5 GIẢI PHÁP BÁM LÀN ROBUST & ĐỐI CHUẨN ISO 17361

## 1. MỤC TIÊU & BỐI CẢNH
Từ kết quả thực nghiệm video demo `replay_master_pipeline_demo.mp4` trên 834 khung hình KITTI, toàn bộ khung kiến trúc kết hợp mạng UFLDv2 giữ nguyên điểm neo và mô hình ghép cặp biên làn ảo đã chứng minh tính đúng đắn.
Kế hoạch này triển khai tuần tự 5 giải pháp tối ưu sâu ở tầng hình học và bộ lọc điều khiển (Post-processing & State Estimation) để loại bỏ 5 hạn chế còn tồn đọng:
1. Độ trễ pha khi vào cua gắt (Dynamic Phase Lag).
2. Dao động cục bộ của bán kính cong R ở các điểm neo xa (Curvature Oscillation).
3. Bước nhảy vi mô khi chuyển tiếp vào ngã tư mất vạch (Transition Discontinuity).
4. Phân định lấn làn của vật thể chưa dựa trên cự ly mét thực tế (Metric Gating).
5. Chưa bù trừ góc dốc nhún dọc thân xe (Pitch Angle Variation).

---

## 2. LỘ TRÌNH THỰC HIỆN 5 BƯỚC

### Bước 1: Adaptive EMA Filter Khử Trễ Pha Khi Vào Cua
- **Tập tin**: `reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md` (Cell 6: `TemporalLaneTracker.update`)
- **Nguyên lý**: Tự động điều chỉnh hệ số `alpha_ema` dựa trên `residual_d` và `v_lat`.
  + Trạng thái ổn định (|v_lat| < 0.15 m/s và |residual_d| < 0.10m): `alpha = 0.65` (khử rung tối đa).
  + Trạng thái đánh lái / vào cua (|v_lat| > 0.30 m/s hoặc |residual_d| > 0.20m): `alpha = min(0.95, 0.65 + 1.2 * abs(residual_d))` (bám phản xạ lái tức thời, triệt tiêu trễ pha).

### Bước 2: Perspective-Weighted Parabola & Kalman 1D Cho Bán Kính Cong R
- **Tập tin**: `smooth_lane_curve` & `TemporalLaneTracker`
- **Nguyên lý**:
  + Trong `smooth_lane_curve`: Gán trọng số hồi quy giảm dần theo khoảng cách xa `w_i = max(0.1, (y_i - cv) / (img_h - cv))`, điểm gần nắp capo có trọng số cao hơn để triệt tiêu nhiễu khuếch đại ở gần chân trời.
  + Trong `TemporalLaneTracker`: Áp dụng bộ lọc Kalman 1D cho độ cong `c = 1 / R` để bán kính cong R hội tụ đầm chắc, loại trừ hiện tượng nhảy số đột biến.

### Bước 3: Smooth Transition Blend Window Khi Chuyển Sang Coasting
- **Tập tin**: `TemporalLaneTracker` (nhánh `else` khi mất vạch)
- **Nguyên lý**: Trong 3 khung hình đầu tiên kể từ khi mất vạch (`coasting_frames <= 3`), áp dụng hàm nội suy làm mượt (Cosine Blending) giữa tọa độ vạch đo đạc thực tế cuối cùng và vạch quán tính dự đoán, đảm bảo tính liên tục C1 không có bước nhảy vi mô.

### Bước 4: Metric Lateral Distance Gating Cho BBox Vật Thể
- **Tập tin**: `ActiveLaneAdapter.filter_ego_lane_objects` & Cell 7 render loop
- **Nguyên lý**:
  + Chuyển khoảng cách từ tâm đáy BBox tới biên làn sang mét thực tế `dist_l_m` và `dist_r_m`.
  + Bóc tách 3 trạng thái rõ ràng:
    * `In-Lane`: Thân xe nằm trọn trong hai vạch (cách biên > 0.20m).
    * `Lane Straddling`: Chớm mép vạch / lấn một phần thân xe (trong phạm vi vi sai [-0.20m, +0.20m] quanh vạch, hiển thị màu vàng cảnh báo).
    * `Out-of-Lane`: Xe hoàn toàn ở làn bên cạnh.

### Bước 5: Dynamic Horizon Pitch Compensation (Bù Trừ Góc Dốc Thân Xe)
- **Tập tin**: Tham số phối cảnh quang học `cv_dynamic` trong `ActiveLaneAdapter._predict`
- **Nguyên lý**: Sử dụng điểm hội tụ thực tế suy ra từ giao điểm kéo dài của hai vạch Parabol để hiệu chỉnh nhẹ đường chân trời `cv_dynamic` quanh mốc danh định (172.8px +- 12px), bù trừ góc dốc nhún khi phanh hoặc tăng tốc.

---

## 3. TIÊU CHUẨN NGHIỆM THU TỔNG THỂ
1. Cả 5 giải pháp được tích hợp hoàn chỉnh vào Cell 6 và Cell 7 của notebook.
2. Kiểm tra cú pháp toàn bộ 10 Cell bằng Python AST Parser đạt 100% OK.
3. Cập nhật tài liệu chuyên đề kỹ thuật và đồng bộ HTML.
4. Chạy kiểm thử toàn diện trên notebook / test script để nghiệm thu một thể.
