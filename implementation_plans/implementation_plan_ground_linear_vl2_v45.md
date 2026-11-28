# Kế hoạch Triển khai v4.5 — Chuẩn hóa `Virtual_Lane_2` Tiếp giáp Mặt nền, Ưu tiên Tuyến tính Cực đại & Kết nối Tối đa Vật cản Phải

> **Tệp mục tiêu**: `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` (chỉ sửa cục bộ trong Cell 3 & Cell 4) và `/KLTN-ADAS/scripts/offline_replay_benchmark.py`  
> **Cơ sở thực nghiệm**: Phân tích định lượng 834 frames của `Pipeline_test_16`.

---

## 1. Nguyên tắc Chống Trùng lặp & Chống Xung đột Chức năng

Để bảo toàn các chỉ số tốt đã đạt được ở `Pipeline_test_16` (`total_ai_ms = 50.26 ms`, `Seq 0001` giật trung bình `2.91 px`, `FCW = 23/0`, `0.000 px` trôi dạt đèn đỏ), phạm vi can thiệp được khóa chặt như sau:
- **Giữ nguyên 100% (Không chạm vào):** `DetectionTrackingAdapter`, `LaneDetectionAdapter`, `DepthTTCAdapter`, `RoadCurvatureEstimator`, `EgoMotionVisualOdometry`, `LeadVehicleAnomalyGate`, `check_strict_ego_corridor_gating`, và `Cell 1, 2, 5, 6, 7, 8`.
- **Chỉ can thiệp đúng 3 điểm độc lập, tuần tự theo luồng dữ liệu:**
  1. **Điểm 1 (`ObjectMaskedRoadGeometryAnalyzer.compute_3d_normals_and_drivable_mask`, Cell 4):** Thay bước nhảy bậc thang tại `|omega| = 0.14 rad/s` bằng hàm chuyển tiếp tuyến tính liên tục trên `[0.10, 0.22] rad/s` để xóa bước nhảy `71 px` tại `Seq 0000 f118` mà không ảnh hưởng đường thẳng (`<= 0.10`) hay cua gắt (`>= 0.22`).
  2. **Điểm 2 (`build_virtual_lane2_from_depth`, Cell 3):** Tái cấu trúc việc lấy mẫu tiếp đất, khớp đường thẳng tiệm cận biên trong và kéo dài biên độ hiển thị chạm đáy/mép ảnh.
  3. **Điểm 3 (`CorridorTemporalSmoother.smooth` & điều kiện gọi `VL2` trong `MasterIntegratedPipeline`, Cell 4):** Gỡ bỏ lệnh dùng `clip_y_px` của Stixel tâm đường để cắt cụt `virtual_lane2_px` (nguyên nhân làm `Seq 0000` chỉ còn các mẩu `1.8 m`), và không tắt nhầm `VL2` trên đường thẳng có bãi đỗ xe ven lề (`12.0 <= FreeSpace < 13.8 m`) khi có dãy `>= 2` xe đậu sát biên phải (`Seq 0001 f260`).

---

## 2. Thiết kế Toán học Chi tiết cho `build_virtual_lane2_from_depth` (`v4.5`)

### 2.1. Bám sát Mặt nền Tuyệt đối (True Ground-Contact Inner Envelope)
Khắc phục triệt để lỗi đường `VL2` leo lên cửa hông / thùng xe (`+135 px` trên `Seq 0000`, `+36 px` trên `Seq 0001`) và lỗi bám nhầm xe đạp (`Seq 0000 f015`):
1. **Loại trừ triệt để VRU:** Loại bỏ 100% các đối tượng `person, rider, bicycle, motor` khỏi nguồn tạo biên `VL2` và che mặt nạ hộp bao của mọi VRU + phương tiện đang chạy trong làn chủ (`|lateral_x_m| <= 1.15 m`) khỏi vùng quét độ sâu bên phải.
2. **Điều kiện Giao tuyến Mặt nền Thực (Ground-Seam Constraint) trên Depth Map:**
   - Với mỗi hàng ảnh `r` có độ sâu mặt phẳng chuẩn $Z_{\text{flat}}(r) = \frac{f_v H_{\text{cam}}}{y(r) - c_{v,\text{eff}}}$, chỉ ghi nhận điểm chuyển tiếp `(r, u)` từ mặt đường phẳng sang vật cản dương bên phải khi:
     * Vùng sát bên trái `(r, u - 3 .. u - 1)` là mặt đường phẳng thực sự có độ sâu khớp mặt đất: $|Z(r, u_{\text{road}}) - Z_{\text{flat}}(r)| \le 0.25 Z_{\text{flat}}(r)$.
     * Điểm vật cản `(r, u)` tiếp giáp trực tiếp cùng tầm sâu mặt đất ($|Z(r, u) - Z(r, u_{\text{road}})| \le 0.30 Z(r, u_{\text{road}})$), loại bỏ hoàn toàn các tia chạm vào lưng chừng cánh cửa/nóc xe che khuất nền đường ở xa phía sau.
3. **Neo Tiếp đất Chân Lốp Xe Đậu Bên phải (Depth-Calibrated Tire-Asphalt Contact):**
   - Với các phương tiện cơ giới tĩnh/đậu bên phải (`is_vehicle == True`, không phải VRU, `1.05 m <= lateral_x_m <= 4.20 m`, `4.2 m <= Z <= 38.0 m`), lấy dải điểm tiếp giáp mặt nền dọc theo cạnh lốp trái từ đáy hộp bao `y2 = bbox[3]` (ứng với $Z_{\text{rear}}$) tới tâm chiều sâu $Z_{\text{obj}}$ từ Depth Anything V2: $X_{\text{tire}} = \frac{(u_{\text{left}} - c_u) Z}{f_u}$.
   - Hợp nhất hai nguồn điểm tiếp đất và tại mỗi lát cắt chiều sâu lấy **biên trong gần tim đường nhất ($P_{10}$ / min)** để đường tiếp tuyến luôn nằm dưới mặt nhựa sát mép bánh xe/bó vỉa, không bị kéo trôi vào bãi cỏ/vỉa hè qua các khe hở giữa 2 xe đậu.

### 2.2. Ưu tiên Tuyến tính Cực đại — 0 Điểm Uốn, Độ Võng 2D ~ 0 px
- **Khi đi thẳng / chuyển hướng nhẹ (`|omega_rad_s| < 0.14 rad/s`):**
  - Khóa cứng $\kappa_{\text{VL2}} = 0.0$ ($R = \infty$). Phương trình BEV là đường thẳng thuần túy:
    $$X_{\text{VL2}}(\Delta Z) = X_0 + m \cdot \Delta Z$$
  - Qua phép chiếu Pinhole, đường thẳng 3D trên mặt phẳng đất chiếu thành **đoạn thẳng 2D chính xác tuyệt đối** (`0` điểm uốn, độ võng dây cung `~ 0.0–0.5 px` chỉ do làm tròn pixel nguyên).
  - Khớp $(X_0, m)$ bằng Asymmetric IRLS (ưu tiên bám sát các điểm nhô vào trong với trọng số $8\times$, bỏ qua khe hở thụt sâu ra ngoài với trọng số $0.05\times$), khóa độ nghiêng $|m - c_{1,\text{corridor}}| \le 0.045$ để không vắt chéo qua làn xe chạy.
- **Khi xe đang ôm cua thực sự (`|omega_rad_s| >= 0.14 rad/s`):**
  - Chỉ mở khóa số hạng cong đơn điệu cùng dấu góc cua ($|\kappa_{\text{VL2}}| \le \min(1/25.0,\; |\kappa_{\text{corridor}}|)$) khi dải vật cản dài $\Delta Z \ge 10.0\text{ m}$ và sai số khớp giảm trên `25%`; ngược lại vẫn giữ đường thẳng $\kappa_{\text{VL2}} = 0$.

### 2.3. Kết nối Tối đa Vật cản Phải & Chạm Sát Biên Khung hình
- Mở rộng tầm quét và kết nối vật cản bên phải lên tới `Z_max = 38.0 m`.
- Luôn kéo dài đường `Virtual_Lane_2` từ đỉnh vật cản xa nhất xuống tận **đáy khung hình (`y = 374 px`)** hoặc cắt gọn chính xác tại **biên phải khung hình (`x = 1241 px`)** bằng nội suy giao điểm biên, triệt tiêu hoàn toàn hiện tượng lơ lửng chân đường (`Floating Bottom` `y_bot < 368 px`).
- Duy trì bộ nhớ đệm quán tính ngắn (`<= 4` frames khi thiếu điểm tạm thời trên đường thẳng) để tránh nhấp nháy tắt/bật trên `Seq 0000`.

---

## 3. Tiêu chí Nghiệm thu Định lượng Vòng kín trên 834 Frames
1. **Tiếp giáp mặt nền:** Độ lệch trung vị `|u_vl2 - bbox_left|` tại chân lốp xe đậu bên phải giảm từ `+135 px` (`Seq 0000`) và `+36 px` (`Seq 0001`) xuống **`<= 12 px`** (nằm sát mép lốp trên mặt nhựa, không leo lên cửa xe).
2. **Độ thẳng & Bán kính uốn cong:** `0` điểm uốn trên toàn bộ 834 frames; số frame cong võng `>= 4 px` trên `Seq 0001` giảm từ `73` frames xuống **`0` frames** trên toàn bộ các đoạn đi thẳng.
3. **Độ dài & Tính liên tục:** Xóa bỏ tình trạng mẩu vụn trung vị `1.8 m` trên `Seq 0000` (nâng trung vị chiều dài `VL2` trên `Seq 0000` lên **`>= 12 m`**), xóa bỏ lỗi `Floating Bottom` (mọi đường `VL2` đều kết thúc tại đáy ảnh `y >= 372 px` hoặc sát mép phải ảnh `x >= 1235 px`).
4. **Ổn định toàn hệ thống:** Giảm bước nhảy đỉnh `Seq 0000` từ `71 px` về **`<= 57 px`**, giữ nguyên `Seq 0001 <= 48 px`, `Seq 0002 <= 12 px`, `FCW = 23/0`, `INTER leak = 0`, và `python scripts/audit_adas_rules.py` thoát mã `0` (`PASS`).
