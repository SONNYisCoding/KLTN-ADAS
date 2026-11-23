# Kế Hoạch Triển Khai (Implementation Plan): Nâng Cấp Master Integrated Pipeline v3.2 — Xử Lý Giao Lộ, Cắt Cụt Vật Cản Cứng 3D, Ước Lượng Ôm Cua/Bán Kính Cong & Chống Báo Giả LDW

> **Phạm vi**: Nâng cấp kỹ thuật thực chiến trên tệp tài liệu chuẩn thực thi `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` (Cell 3, Cell 4) nhằm khắc phục triệt để các khiếm khuyết thực địa phát hiện từ `Pipeline_test_2` mà không ảnh hưởng tốc độ suy luận thời gian thực (`< 0.5 ms` phụ trội) và giữ nguyên giao diện HUD sạch gọn.

---

## 1. Bối Cảnh & Mục Tiêu Thực Chiến

Từ rà soát định lượng và trực quan toàn bộ 834 khung hình KITTI (`0000`, `0001`, `0002`) của `Pipeline_test_2`, cần giải quyết triệt để **5 hạng mục kỹ thuật cốt lõi** để hệ thống đạt tiêu chuẩn vận hành thực tế:

1. **Chống sụp `FreeSpace = 0.1m` và nhấp nháy `INTERSECTION` tại ngã 4 dừng đèn đỏ (`Seq 0002`) & ngã 3 (`Seq 0001`)**:
   - Thay ngưỡng cao độ cố định bằng **ngưỡng thích nghi theo cự ly** `tol(Z) = curb_thresh + 0.008 * Z`.
   - Áp dụng **lọc đóng hình thái học ngang 1D (`MORPH_CLOSE`, kernel `7x1`)** trên `drivable_roi` (sau đó giao lại với `~obj_mask`) để nối liền các đốm nhiễu 1–5 pixel đơn lẻ mà không xuyên qua thân xe.
   - Bổ sung **chốt trễ thời gian (Temporal Hysteresis)** cho trạng thái `is_intersection_open` (duy trì trạng thái giao lộ khi `FreeSpace` dao động nhẹ trong lúc dừng chờ đèn đỏ).

2. **Triệt tiêu hành lang uốn cong chữ S tại vạch dừng ngã 4 (`Seq 0002 f130–f210`)**:
   - Loại bỏ phép kẹp phẳng (flat-clamp) mặc định của `np.interp` phía trên điểm kết thúc của vạch làn bị cụt (`Lane 1` / `Lane 2`).
   - Thay bằng hàm ngoại suy trên hệ tọa độ phẳng mặt đất BEV (`_interp_and_extrapolate_lane_x`) sử dụng độ dốc tiếp tuyến đoạn trên và độ cong đường đã làm mượt.

3. **Cắt cụt hành lang động khi gặp tường / rào chắn cứng 3D ở ngã 3 chữ T (`Seq 0001 f200`)**:
   - Quét dải trung tâm hành lang `Lane C` trên ma trận `H_ground` (đã loại trừ xe động qua `~obj_mask`) để phát hiện bề mặt đứng cố định (`H_ground > 0.45m`, cự ly `Z <= 32m`, liên tục tối thiểu 3 hàng).
   - Xác định chân tường `y_wall` (làm mượt EMA + xác nhận 2 khung hình liên tiếp) và **cắt cụt đỉnh của `Lane L / C / R` sau bước `CorridorTemporalSmoother`** (giữ bộ lọc EMA 53 hàng luôn liên tục, không bị giật).
   - **Giữ HUD sạch sẽ**: Không hiển thị thêm bất kỳ nhãn chữ phụ nào (như `BARRIER` hay `DEAD-END`) lên màn hình HUD.

4. **Thuật toán xác định điểm ôm cua (Curve Apex) & bán kính cong (`R_m`) để uốn cong hành lang phù hợp (`RoadCurvatureEstimator`)**:
   - Quy chiếu quỹ đạo vạch làn (khi có vạch) hoặc **tâm không gian mặt đường phẳng 3D (`drivable_roi` centerline)** kết hợp hướng xe dẫn đầu (khi mất vạch ở đường quê, ngã 3, ngã 4) sang hệ tọa độ mét phẳng mặt đất BEV `(Z_m, X_m)`.
   - Khớp mô hình đường cong bậc 2 `X(Z) = c2 * Z^2 + c1 * Z + c0` có trọng số, tính:
     - **Độ cong `kappa`** và **Bán kính cong `R_m`** (mét, giới hạn vật lý `>= 18m`).
     - **Điểm ôm cua / điểm chuyển hướng `(Z_apex, X_apex)`** và hướng cua (`LEFT / RIGHT / STRAIGHT`).
     - Làm mượt EMA hệ số `(c1, c2)` để hành lang 5 làn tự động uốn cong tự nhiên tại đoạn đường cong thiếu vạch, ngã 3 và ngã tư.

5. **Giảm báo giả `LDW_WARN` do bó vỉa hè đô thị (`Seq 0000`)**:
   - Mở rộng kiểm tra lân cận ngang 5 pixel trong `filter_raw_lanes_with_3d()` để loại bỏ điểm vạch bám sát mép bó vỉa hè.
   - Bổ sung bộ đếm bền vững thời gian (**LDW Persistence Debounce >= 4 frame liên tiếp** & độ dài vạch tin cậy `span >= 0.14`) trong `MasterIntegratedPipeline` trước khi kích hoạt cảnh báo `WARNING_LEFT / WARNING_RIGHT`.

---

## 2. Chi Tiết Các Vị Trí Can Thiệp (Minimal Invasive Editing)

| Tệp | Cell / Thành phần | Nội dung nâng cấp `[v3.2]` |
| :--- | :--- | :--- |
| `reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` | **Cell 3**: `_interp_and_extrapolate_lane_x()` & `build_five_lane_system()` | Thay thế `np.interp` flat-clamp bằng ngoại suy hình học BEV theo độ cong; tích hợp dẫn hướng độ cong khi thiếu vạch; trả về thêm `lane_span_max` để kiểm tra độ tin cậy LDW. |
| `reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` | **Cell 4**: `ObjectMaskedRoadGeometryAnalyzer` | Thêm `__init__()`/`reset()`, ngưỡng thích nghi `tol(Z)`, đóng hình thái học 1D `MORPH_CLOSE`, hysteresis cho `is_intersection_open`, quét tâm đường 3D `drivable_center_pts_norm`, phát hiện chân tường 3D `barrier_top_y_norm` (EMA + debounce), và lọc mép bó vỉa 5px trong `filter_raw_lanes_with_3d()`. |
| `reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` | **Cell 4**: `RoadCurvatureEstimator` (mới) | Ước lượng bán kính cong `R_m`, độ cong `kappa`, hướng cua và tọa độ điểm ôm cua `(Z_apex, X_apex)` trong hệ mét BEV từ vạch làn / tâm mặt đường 3D / xe dẫn đầu, làm mượt EMA. |
| `reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` | **Cell 4**: `CorridorTemporalSmoother.smooth()` | Nhận tham số tùy chọn `top_clip_y_norm`: luôn làm mượt EMA đầy đủ trên 53 hàng neo trước, rồi mới cắt cụt đỉnh `Lane L / C / R` tại `y >= top_clip_y_norm` để bảo toàn tính liên tục EMA. |
| `reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` | **Cell 4**: `MasterIntegratedPipeline` | Khởi tạo & reset `road_analyzer`, `curvature_estimator`, `_ldw_persist_count`; nối luồng `road_geom -> curvature_info -> build_five_lane_system -> smoother(top_clip_y_norm)`; áp dụng LDW debounce 4 frame; lưu `curve_geometry` (bán kính cong, điểm ôm cua, hướng cua) vào `road_context` JSONL (không vẽ chữ thừa lên HUD). |

---

## 3. Kế Hoạch Kiểm Thử & Nghiệm Thu (Verification Plan)

1. **Kiểm tra cú pháp & tham chiếu tĩnh**: Trích xuất toàn bộ 8 cell Python trong `THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md`, kiểm tra `ast.parse` 8/8 cell và 0 biến chưa định nghĩa.
2. **Kiểm thử đơn vị chức năng (Functional Unit Test)**: Chạy kịch bản kiểm thử tổng hợp (synthetic depth map cho ngã 3 có tường chắn 14m, ngã 4 rộng 16m có nhiễu xa, vạch cụt ở vạch dừng, và đường cong R=45m) để kiểm chứng:
   - `barrier_top_y_norm` cắt cụt đúng mép tường (không đâm xuyên).
   - `FreeSpace` ổn định > 12m và `is_intersection_open` giữ ổn định qua nhiễu.
   - Không có khúc gãy chữ S khi vạch `Lane 1` cụt giữa ảnh.
   - `RoadCurvatureEstimator` trả về đúng hướng cua, bán kính cong `R_m` hợp lý và điểm ôm cua `(Z_apex, X_apex)`.
   - LDW debounce không báo giả ở frame đơn lẻ.
3. **Kiểm toán luật dự án (Definition of Done)**: Chạy `python scripts/audit_adas_rules.py` đảm bảo mã thoát `0` (`PASS`).
4. **Lập báo cáo nghiệm thu**: Ghi nhận đầy đủ tại `implementation_plans/walkthrough_xu_ly_giao_lo_vat_can_va_om_cua_master_v32.md`.
