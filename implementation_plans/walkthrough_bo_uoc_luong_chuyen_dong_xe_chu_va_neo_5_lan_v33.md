# Báo Cáo Nghiệm Thu (Walkthrough): Bộ Ước Lượng Chuyển Động Xe Chủ (Visual Optical Flow + 3D Depth Consistency) & Neo Ổn Định Hệ 5 Làn Khi Dừng Xe (Master Pipeline v3.3)

> **Kế hoạch tương ứng**: [implementation_plan_bo_uoc_luong_chuyen_dong_xe_chu_va_neo_5_lan_v33.md](implementation_plan_bo_uoc_luong_chuyen_dong_xe_chu_va_neo_5_lan_v33.md)  
> **Tệp đã cập nhật**: `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` (Cell 4)  
> **Trạng thái nghiệm thu**: `PASS` (8/8 cell AST hợp lệ, 7/7 kiểm thử chức năng & hiệu năng đạt, `audit_adas_rules.py` thoát mã `0`).

---

## 1. Chi Tiết Kỹ Thuật Đã Triển Khai (`[v3.3]`)

### 1.1. Lớp `EgoMotionStationaryEstimator` (Thuần thị giác Only-Vision — Bất biến phơi sáng)
- **Tín hiệu 1 — Luồng quang học thưa Lucas-Kanade (`cv2.calcOpticalFlowPyrLK`)**:
  - Lấy mẫu nhanh kênh xanh lá `frame_bgr[::4, ::4, 1]` (`310 x 94`, chi phí `~0.02 ms`), loại trừ 20% bầu trời trên cùng và toàn bộ BBox vật thể động (giãn nở 6px để loại bỏ bóng đổ/viền xe cắt ngang).
  - Bám vết tối đa 35 góc đặc trưng Shi-Tomasi trên nền tĩnh bằng Lucas-Kanade (`winSize=(11,11)`, `maxLevel=1`), tính trung vị dịch chuyển hình học `static_flow_px` quy đổi về độ phân giải ảnh gốc.
- **Tín hiệu 2 — Độ nhất quán bản đồ độ sâu 3D trên vùng tĩnh (`static_depth_delta_m`)**:
  - Tính trung vị chênh lệch `|Depth_t - Depth_{t-1}|` trên lưới gọn `::4` thuộc vùng nền tĩnh `~obj_mask` và `Z <= 35m`.
- **Máy trạng thái có trễ (Hysteresis FSM — `MOVING` / `STATIONARY`)**:
  - Vào `STATIONARY` khi đồng thời `static_flow_px < 1.25 px` VÀ `static_depth_delta_m < 0.35 m` duy trì liên tục `>= 3` khung hình.
  - Thoát tức thì sang `MOVING` ngay khi `static_flow_px > 2.20 px` (1 khung hình) hoặc `> 1.60 px` (2 khung hình liên tiếp).
  - Tự động xóa sạch trạng thái qua `ego_motion_estimator.reset()` khi chuyển chuỗi KITTI.

### 1.2. Ghép nối đa tầng khi `is_ego_stationary == True`
- **Vạch làn vật lý (`clean_and_filter_physical_lane`)**: Hạ `alpha_temporal` từ `0.45 -> 0.08` để chống nhấp nháy độ dài `Lane 1 / 2` khi xe buýt/xe con cắt ngang.
- **Hành lang 5 làn (`CorridorTemporalSmoother.smooth`)**: Tự động kích hoạt chế độ **Stationary Anchor** (`alpha = 0.04`, `max_step = 1.0 px/frame`), giữ Hệ 5 Làn neo vững như cố định (chỉ nhích nhẹ `<= 1px` nếu có rung lắc thật).
- **Ước lượng độ cong (`RoadCurvatureEstimator.update`)**: Khóa mềm EMA độ cong (`alpha = 0.02`) khi xe đứng yên, không để xe cắt ngang làm đổi hướng cua giả.
- **Tuân thủ ISO 17361:2019 cho LDW**: Ép `LDW -> STANDBY` (`alert = False`) trong toàn bộ thời gian xe đứng yên.
- **Nhật ký khoa học JSONL (`road_context`)**: Lưu đầy đủ `ego_motion_state`, `is_ego_stationary`, `static_flow_px`, `static_depth_delta_m` (không thêm chữ gây rối HUD).

---

## 2. Bằng Chứng Kiểm Thử & Kiểm Toán (Verification Evidence)

| Kịch bản kiểm thử | Kết quả thực đo | Trạng thái |
| :--- | :--- | :---: |
| **AST Syntax Check (8/8 Python cells)** | 8/8 cell hợp lệ, 0 lỗi cú pháp | `PASS` |
| **Test A..F (Ngã 4, Ngoại suy BEV, Tường 14m, Đường cong R=45m, Đường dốc 3.5°, Tòa nhà chân trời)** | Toàn bộ 6/6 kịch bản trước đó bảo toàn 100% | `PASS` |
| **Test G1 — Xe đang di chuyển (`12 px/frame`)** | `state = MOVING`, `flow = 12.16px`, `pts = 35` | `PASS` |
| **Test G2 — Xe dừng đèn đỏ + Xe buýt cắt ngang + Đổi phơi sáng `+16`** | `state = STATIONARY`, `flow = 0.0px`, `dZ = 0.046m`, `pts = 35` | `PASS` |
| **Test G2 — Kiểm chứng neo Hệ 5 Làn khi bị nhiễu `40px`** | Độ trôi thực tế chỉ `1px` (`<= 1px`) | `PASS` |
| **Test G3 — Xe lăn bánh trở lại (`10 px/frame`)** | Thoát tức thì sang `MOVING` (`flow = 12.18px`) | `PASS` |
| **Hiệu năng CPU cục bộ (`EgoMotionStationaryEstimator`)** | Trung bình `2.33 ms/frame` (giảm 3.7 lần sau tối ưu stride 4) | `PASS` |
| **Kiểm toán luật dự án (`python scripts/audit_adas_rules.py`)** | Thoát mã `0` (`PASS`) | `PASS` |

---

## 3. Bước Tiếp Theo Đề Xuất

Bạn chỉ cần copy lại **Cell 4** từ `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` sang Kaggle (Cell 3 giữ nguyên từ v3.2) để chạy kiểm chứng trọn vẹn `CASE_4` trên 834 khung hình KITTI (đặc biệt quan sát độ vững của Hệ 5 Làn trong suốt pha dừng đèn đỏ `Seq 0002 f125–f232` và độ sạch của `Seq 0000`).
