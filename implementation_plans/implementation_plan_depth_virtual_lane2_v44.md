# Kế hoạch Triển khai v4.4 — Xây dựng `Virtual_Lane_2` Tiệm cận từ Bản đồ Độ sâu, Co ngót Hành lang An toàn & Cảnh báo Lệch phải

> **Tệp mục tiêu**: `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` (Cell 1, Cell 3, Cell 4, Cell 5) và `/KLTN-ADAS/scripts/offline_replay_benchmark.py`  
> **Cơ sở thực nghiệm**: Đối chiếu 834 khung hình KITTI Tracking giữa `Pipeline_test_14` và `Pipeline_test_15`.

---

## 1. Phân loại Khôi phục (`Pipeline_test_14`) và Bảo toàn Cải tiến (`Pipeline_test_15`)

1. **Khôi phục về trạng thái ổn định của `Pipeline_test_14` (xóa hồi quy của `Test 15`):**
   - Gỡ bỏ hoàn toàn hàm `build_virtual_lane2_from_objects()` (dựa trên BBox xe đậu) và gỡ bỏ việc đưa `Virtual_Lane_2` vào `RoadCurvatureEstimator.update()` — triệt tiêu lỗi bẻ cong giả `R = 30.1..38.0 m` trên đường thẳng (`Seq 0001 f132–f135`), lỗi giật đỉnh `+84 px` (`f136`) và các lần đảo nhãn `in_ego_lane` giả (`f006`, `f104`).
   - Khôi phục điều kiện độ cao đối xứng `|h_ground_roi| <= tol_roi` khi xe đang ôm cua (`|omega_rad_s| >= 0.14 rad/s`), chấm dứt hiện tượng phóng đại `FreeSpace` ảo và đâm xuyên hành lang sang làn đối diện trên `Seq 0001 f218–f234` cũng như dao động `y_top` trên `Seq 0000 f111–f118`.
   - Gỡ bỏ điều kiện ép `LDW = STANDBY` quá rộng (`w_road_m < 3.10 m` hoặc `|omega| >= 0.12 rad/s`), khôi phục độ sẵn sàng hoạt động (`SAFE` / cảnh báo thực) cho phân hệ LDW.

2. **Giữ lại các điểm thực sự cải thiện của `Pipeline_test_15`:**
   - Khi xe đi thẳng hoặc dừng chờ (`|omega_rad_s| < 0.14 rad/s`), giữ ràng buộc bất đối xứng `(h_ground_roi <= tol_roi) & (h_ground_roi >= -0.85)` trên vùng phẳng `|n_y| >= 0.85` để không cắt cụt sớm mặt đường nhựa có bóng cây (`Seq 0001 f005–f012`, `f060`, `Seq 0002 f001–f011`) và nhận diện đúng giao lộ rộng khi dừng chờ (`Seq 0001 f390–f435`, không bị uốn chữ S).

---

## 2. Thiết kế `Virtual_Lane_2` từ Bản đồ Độ sâu & Co ngót Hành lang An toàn

### 2.1. Điều kiện kích hoạt & Ngắt tại Giao lộ
- **Kích hoạt** khi và chỉ khi:
  1. `is_intersection_open == False` (không phải ngã ba / ngã tư mở).
  2. Vạch `Lane 2` từ UFLDv2 không đạt chuẩn hoàn chỉnh (`< 2/3` dải điểm neo mặt đất, tức `< 35/53` neo).
- **Tại ngã ba / ngã tư mở (`is_intersection_open == True`):** Tắt hoàn toàn `Virtual_Lane_2`; hành lang sử dụng phương chuyển động / bán kính vòng cua từ `RoadCurvatureEstimator` (Visual Odometry `omega_rad_s`, `kappa_ego` và vạch `Lane 1` nếu có).

### 2.2. Trích xuất Ranh giới Mặt đường Phẳng — Vật cản Bên phải từ Metric Depth Map
- Trên vùng ROI mặt đất của bản đồ độ sâu (`z_roi`, `h_ground_roi`, `ny_abs_roi` đã tính sẵn trong `ObjectMaskedRoadGeometryAnalyzer`):
  - Loại trừ vùng vật thể động nằm ngay trong tim làn chủ (`|lateral_x_m| <= 1.20 m` hoặc VRU đang di chuyển trước mũi xe như `Seq 0000 f031`), nhưng **giữ nguyên** toàn bộ xe đậu lề phải (`lateral_x_m > 1.20 m`), bó vỉa, tường rào, cọc tiêu và hàng cây.
  - Điểm vật cản nhô cao bên phải được xác định thuần theo độ cao **dương** (không bị nhiễu bởi bóng cây có `h_ground_roi < 0`):
    $$H_{\text{ground}}(u, v) > H_{\text{curb}}(Z) \quad \text{hoặc} \quad \left(|n_y(u, v)| < 0.72 \;\wedge\; H_{\text{ground}}(u, v) > 0.10\text{ m}\right)$$
  - Quét ngang từ tâm quỹ đạo sang phải trong dải $X \in [X_C(Z) + 0.60\text{ m},\; X_C(Z) + 4.50\text{ m}]$ với điều kiện chuỗi liên tục tối thiểu 3 cột ảnh thu gọn để lọc nhiễu hạt đơn lẻ.
  - Ngắt tự động nếu số hàng hợp lệ `< 10`, độ trải sâu $\Delta Z < 4.5\text{ m}$, hoặc tỷ lệ mở trống bên phải quá lớn (dấu hiệu cửa ngõ giao lộ).

### 2.3. Khớp Parabol Tiệm cận Biên trong (Asymmetric Inner-Envelope Parabola) trên BEV
- Gom nhóm theo lát cắt chiều sâu $\Delta Z = 1.5\text{ m}$ trong dải $[4.2\text{ m}, 32.0\text{ m}]$, lấy phân vị trong $P_{20}(X)$ tại mỗi lát cắt và khớp parabol BEV:
  $$X_{\text{VL2}}(\Delta Z) = c_0 + c_1 \Delta Z + \frac{1}{2}\kappa_{\text{VL2}} \Delta Z^2, \quad \Delta Z = Z - Z_{\text{hood}}$$
- Sử dụng hồi quy trọng số bất đối xứng lặp (Asymmetric IRLS, 4 vòng lặp): các điểm vật cản nhô vào trong đường cong ($X_i < X_{\text{VL2}}$) nhận trọng số lớn gấp $6\times$, trong khi các điểm hụt sâu vào khe trống giữa 2 xe đậu ($X_i > X_{\text{VL2}} + 0.25\text{ m}$) giảm trọng số còn $0.12\times$ để đường parabol **tiệm cận mượt sát mép trong vật cản** mà không phình vào khe trống.
- Khống chế độ cong $|\kappa_{\text{VL2}}| \le \min(1/12.0,\; |\kappa_{\text{corridor}}| + 0.012)$ và làm mượt EMA theo thời gian trên $(c_0, c_1, \kappa_{\text{VL2}})$.

### 2.4. Co ngót Hành lang An toàn & Cảnh báo Lệch phải / Va chạm Vật cản Phải
- Gọi $W_{\text{ego}} = 1.82\text{ m}$ là chiều rộng xe chủ, $m_{\text{safe}} = 0.19\text{ m}$ là hành lang an toàn tối thiểu mỗi bên $\Rightarrow$ bề rộng tối thiểu $W_{\min} = W_{\text{ego}} + 2 m_{\text{safe}} = 2.20\text{ m}$ (ứng với biên phải an toàn của thân xe $X_{\text{safe,R}} = W_{\text{ego}}/2 + m_{\text{safe}} = 1.10\text{ m}$) và khoảng đệm cách mặt vật cản $d_{\text{obs}} = 0.20\text{ m}$:
  - Biên phải giới hạn bởi `Virtual_Lane_2`: $X_{R,\text{limit}}(Z) = X_{\text{VL2}}(Z) - d_{\text{obs}}$.
  - Co ngót biên phải: $X_R(Z) = \min\big(X_{R,\text{nominal}}(Z),\; X_{R,\text{limit}}(Z)\big)$, **không tự ý dịch biên trái $X_L(Z)$ sang trái** để tránh che giấu nguy cơ va chạm trên hệ thống ADAS cảnh báo.
  - **Phán quyết cảnh báo biên phải:** Xét vùng cận cảnh trước mũi xe $Z \in [4.5\text{ m}, 13.5\text{ m}]$, nếu $X_{R,\text{limit}}(Z) - X_L(Z) < W_{\min}$ và vật cản phải xâm phạm trực tiếp vùng an toàn thân xe ($X_{R,\text{limit}}(Z_{\text{near}}) < X_{\text{safe,R}}$, tức $X_{\text{VL2}}(Z_{\text{near}}) < 1.30\text{ m}$), hệ thống giữ nguyên biên co ngót thực tế, bật cờ xâm phạm biên phải và phát cảnh báo **`LDW: WARNING_RIGHT`** (sau xác nhận bền bỉ liên khung hình chống nhiễu hạt).

### 2.5. Hiển thị Trực quan trên Video HUD (`Cell 5` & `offline_replay_benchmark.py`)
- Vẽ rõ đường `Virtual_Lane_2` lên khung hình video `demo_master_case_4.mp4`:
  - Màu tím sáng (Magenta `(255, 0, 255)`) khi bình thường, tự động chuyển sang Đỏ-Cam cảnh báo `(0, 80, 255)` khi đang xảy ra xâm phạm biên phải (`vl2_encroachment == True`), kèm nhãn trạng thái `[VL2]` trên HUD badge để dễ quan sát và phân tích từng frame.

---

## 3. Tiêu chí Nghiệm thu Vòng kín trên 834 Frames
1. Cú pháp `ast.parse()` hợp lệ trên toàn bộ `8/8` Python cells.
2. Kiểm chứng vòng kín 834 frames bằng `scripts/offline_replay_benchmark.py`:
   - `Seq 0001 f132–f136`: Xóa bỏ uốn cong giả (`R >= 50 m`), triệt tiêu bước nhảy `+84 px` tại `f136`.
   - `Seq 0001 f218–f234`: Khôi phục cắt biên cua gọn như `Test 14`, không đâm xuyên qua `Lane 1` sang làn đối diện.
   - `Seq 0001 f005–f012, f060, f415` & `Seq 0002 f002`: Giữ nguyên cải tiến hết cắt sớm bóng cây và thẳng hàng tại ngã tư dừng chờ.
   - `Virtual_Lane_2` bằng `0` tại toàn bộ các khung hình giao lộ mở (`is_intersection_open == True`).
   - Bảo toàn 100% cảnh báo `FCW` (`23 CAUTION / 0 CRITICAL` trên `Seq 0000`) và trôi dạt tĩnh `0.000 px` trên `Seq 0002 f160–f232`.
3. Kiểm toán quy tắc `python scripts/audit_adas_rules.py` thoát mã `0` (`PASS`).
