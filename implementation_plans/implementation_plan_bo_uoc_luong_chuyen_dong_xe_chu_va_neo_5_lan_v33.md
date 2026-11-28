# Kế Hoạch Triển Khai (Implementation Plan): Bộ Ước Lượng Chuyển Động Xe Chủ (Visual Optical Flow + 3D Depth Consistency) & Neo Ổn Định Hệ 5 Làn Khi Dừng Xe (Master Pipeline v3.3)

> **Phạm vi**: Bổ sung cơ chế ước lượng trạng thái chuyển động/đứng yên của xe chủ thuần thị giác (`EgoMotionStationaryEstimator`) và ghép nối đa tầng vào **Cell 4** của `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md`.

---

## 1. Cơ Sở Khoa Học & Động Lực Kỹ Thuật

Trong hệ thống ADAS thực tế (đặc biệt tuân thủ tiêu chuẩn **ISO 17361:2019** cho LDW), khi xe chủ đang dừng chờ đèn đỏ (như đoạn `Seq 0002 f125–f232`) hoặc dừng trước giao lộ:
- Hình học mặt đường phía trước xe là **tĩnh 100%**.
- Tuy nhiên, phương tiện cắt ngang (xe buýt, xe tải, người đi bộ) gây thay đổi bóng đổ, che khuất cục bộ và làm camera thay đổi phơi sáng tự động (auto-exposure), khiến mạng UFLDv2 và Depth Anything V2 dao động nhẹ từng khung hình.
- Nếu bộ lọc thời gian vẫn giữ hệ số phản ứng cao như khi xe đang chạy (`alpha = 0.28`, `max_step = 15px/frame`), hành lang 5 làn sẽ liên tục rung/trôi phi thực tế dù bánh xe không lăn.

---

## 2. Thiết Kế Thuật Toán Khoa Học (`EgoMotionStationaryEstimator`)

Thay vì dùng sai khác cường độ ảnh đơn giản (rất dễ sai lệch khi thay đổi ánh sáng/auto-exposure), hệ thống sử dụng **hợp nhất 2 tín hiệu vật lý độc lập trên vùng nền tĩnh (`~obj_mask`)**:

1. **Tín hiệu 1 — Luồng quang học thưa Lucas-Kanade (`cv2.calcOpticalFlowPyrLK`) trên góc đặc trưng Shi-Tomasi vùng nền tĩnh**:
   - Thu gọn ảnh xám về tỉ lệ 1/4 (`310 x 94`) để bảo toàn thời gian thực (`< 0.35 ms/frame`).
   - Tạo mặt nạ nền tĩnh loại trừ toàn bộ BBox vật thể động (`~obj_mask` giãn nở 6px để loại cả vùng bóng/viền xe đang di chuyển) và loại bỏ 20% vùng trời phía trên.
   - Bám vết tối đa 60 góc đặc trưng Shi-Tomasi (`cv2.goodFeaturesToTrack`) từ khung `t-1` sang `t`, tính **trung vị độ dịch chuyển pixel quy đổi về ảnh gốc (`static_flow_px`)** — bất biến với thay đổi độ sáng toàn cục và loại bỏ hoàn toàn nhiễu ngoại lai.
2. **Tín hiệu 2 — Độ ổn định bản đồ độ sâu 3D trên vùng tĩnh (`static_depth_delta_m`)**:
   - Tính trung vị chênh lệch độ sâu `median(|Depth_t - Depth_{t-1}|)` trên tập điểm nền tĩnh (`~obj_mask` và `Z <= 35m`, lấy mẫu bước 2).
   - Khi xe đứng yên, các vật thể tĩnh (bó vỉa, cột đèn, tòa nhà, mặt đường) giữ nguyên khoảng cách `static_depth_delta_m < 0.35m`.
3. **Máy trạng thái có trễ (Hysteresis Finite State Machine — `MOVING` / `STATIONARY`)**:
   - **Vào trạng thái `STATIONARY`**: Khi đồng thời `static_flow_px < 1.25 px/frame` VÀ `static_depth_delta_m < 0.35 m` duy trì liên tục **>= 3 khung hình**.
   - **Thoát tức thì sang `MOVING`**: Ngay khi `static_flow_px > 2.20 px/frame` (1 khung hình lăn bánh rõ rệt) hoặc `> 1.60 px/frame` trong 2 khung hình liên tiếp.
   - Tự động xóa sạch bộ đệm khi chuyển chuỗi KITTI (`reset()`).

---

## 3. Ghép Nối Đa Tầng Khi `is_ego_stationary == True`

| Phân hệ / Khối xử lý | Chế độ `MOVING` (Động) | Chế độ `STATIONARY` (Xe dừng) | Tác dụng thực tế |
| :--- | :---: | :---: | :--- |
| **`clean_and_filter_physical_lane`** | `alpha_temporal = 0.45` | `alpha_temporal = 0.08` | Chống nhấp nháy độ dài vạch `Lane 1 / 2` khi có xe cắt ngang |
| **`CorridorTemporalSmoother`** | `alpha = 0.28`, `max_step = 15.0px` | `alpha = 0.04`, `max_step = 1.0px` | Neo chặt Hệ 5 Làn (chỉ nhích nhẹ `<= 1px` theo rung lắc thật) |
| **`RoadCurvatureEstimator`** | `alpha_ema = 0.25` | `alpha_ema = 0.02` | Khóa mềm bán kính cong & điểm ôm cua, không bị xe cắt ngang làm lệch |
| **Phán quyết LDW (ISO 17361)** | `SAFE / WARNING / STANDBY` | Ép `STANDBY` (`alert = False`) | Đúng chuẩn ISO 17361:2019 (không báo chệch làn khi xe đang dừng) |
| **Hợp đồng JSONL (`road_context`)** | Ghi đủ `ego_stationary`, `static_flow_px`, `static_depth_delta_m` | Ghi đủ `ego_stationary = True` + chỉ số | Minh bạch hóa dữ liệu thực nghiệm, không gây rối HUD |

---

## 4. Kế Hoạch Kiểm Thử & Nghiệm Thu

1. **AST Syntax Check**: 8/8 cell Python trong `THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` hợp lệ.
2. **Kiểm thử chức năng mở rộng (7 kịch bản thực địa)**:
   - Bổ sung **Test G1 (Xe đang chạy)** -> giữ `MOVING`, **Test G2 (Xe dừng đèn đỏ + có xe buýt chạy ngang + thay đổi độ sáng +15 auto-exposure)** -> nhận đúng `STATIONARY`, neo `Lane C` biến thiên `<= 1px`, và **Test G3 (Xe lăn bánh lại)** -> lập tức thoát về `MOVING`.
   - Kiểm tra chi phí CPU của `EgoMotionStationaryEstimator.update()` (`< 1.5 ms/frame`).
3. **Kiểm toán luật dự án**: Chạy `python scripts/audit_adas_rules.py` thoát mã `0` (`PASS`).
4. **Báo cáo nghiệm thu**: Ghi nhận tại `implementation_plans/walkthrough_bo_uoc_luong_chuyen_dong_xe_chu_va_neo_5_lan_v33.md`.
