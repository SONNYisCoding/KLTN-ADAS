# WALKTHROUGH: THEO DÕI TIẾN ĐỘ TRIỂN KHAI 5 GIẢI PHÁP TỐI ƯU BÁM LÀN ADAS

Tài liệu này ghi nhận chi tiết quá trình thực hiện tuần tự từng giải pháp tối ưu cho Cell 6 và Cell 7 trong Master Notebook.

---

## TIẾN ĐỘ THỰC HIỆN

| Bước | Giải pháp | Trạng thái | Ghi chú kỹ thuật |
| :--- | :--- | :--- | :--- |
| **Bước 1** | Adaptive EMA Filter khử trễ pha khi vào cua | **Hoàn thành** | `effective_alpha = 0.65 + 0.30 * dyn_factor` trong `[0.65, 0.95]` bám tức thời khi đánh lái |
| **Bước 2** | Perspective-Weighted Parabola & Kalman R | **Hoàn thành** | Khớp Parabol có trọng số dồn về nắp capo, lọc Kalman 1D cho độ cong `c = 1 / R` |
| **Bước 3** | Smooth Transition Blend Window khi mất vạch | **Hoàn thành** | Cosine blend 3 frames đầu khi chuyển sang Coasting, triệt tiêu bước nhảy vi mô |
| **Bước 4** | Metric Lateral Distance Gating cho BBox | **Hoàn thành** | Gating theo khoảng cách mét, 3 trạng thái: `[IN-LANE]`, `[STRADDLE]`, Out-of-lane |
| **Bước 5** | Dynamic Horizon Pitch Compensation | **Hoàn thành** | Hàm `estimate_dynamic_horizon` bù trừ góc dốc nhún `cv_dyn` trong `[160.8px, 184.8px]` |
| **TH-01** | Obstacle-Aware Clamping (Đường hẹp xe đỗ) | **Hoàn thành** | Kẹp biên cứng theo sườn xe đỗ, khóa `R=500m`, xóa 100% cảnh báo giả F140–F154 |
| **TH-02** | T-Junction Approach Truncation | **Hoàn thành** | Cắt ngắn hành lang dọc theo xe cắt ngang (TH-02A) và tường chắn Metric Depth (TH-02B) |
| **TH-03** | Open Intersection Traversal | **Hoàn thành** | Virtual Lead Pilot (TH-03A), Opposing Queue Barrier (TH-03B), Straight Inertial (TH-03C) |
| **TH-04** | Sharp Blind Curve Stabilization | **Hoàn thành** | Curvature rate limiting (max 35%/frame), triệt tiêu nhấp nháy cảnh báo CSW |
| **TH-05** | Direct Metric Boundary Gating | **Hoàn thành** | Phân định mét trực tiếp: `[IN-LANE]`, `[STRADDLE]`, `[ROADSIDE_SAFE]` (xe đỗ xanh lá) |
| **TH-06** | Dynamic Pitch Horizon Integration | **Hoàn thành** | Đồng bộ `cv_dyn` liên hoàn giữa hình học làn, IPM ground projection và metric gating |
| **Nghiệm thu** | Test AST Parser & Code Syntax | **Hoàn thành** | 10/10 Cells đạt cú pháp OK 100%, đồng bộ HTML thành công |

---

## TỔNG HỢP KIỂM CHỨNG KỸ THUẬT
1. Toàn bộ mã nguồn 5 giải pháp tối ưu và Bộ 6 tình huống phối hợp liên phân hệ (TH-01 đến TH-06) được tích hợp đồng bộ vào Cell 6 và Cell 7 trong [THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md](file:///e:/KLTN-ADAS/reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md).
2. Chạy thử nghiệm độc lập trên mô phỏng động học qua script [test_cross_subsystem_fusion.py](file:///e:/KLTN-ADAS/scratch/test_cross_subsystem_fusion.py): Đạt kết quả xác thực 100% cho toàn bộ 6 tình huống.
3. Trình biên dịch Python AST Parser xác thực 10/10 cell (100%) cú pháp hợp lệ trên toàn bộ notebook.
4. Đã đồng bộ tài liệu chuyên sâu sang định dạng web HTML tại [THIET_KE_THUAT_TOAN_BAM_LAN_ROBUST_VA_DAP_UNG_ISO17361.html](file:///e:/KLTN-ADAS/reference_quan/THIET_KE_THUAT_TOAN_BAM_LAN_ROBUST_VA_DAP_UNG_ISO17361.html).

