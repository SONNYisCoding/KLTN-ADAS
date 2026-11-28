# Kế Hoạch Tái Kiến Trúc Master Pipeline `v5.1` — Áp Dụng 5 Chốt Chặn Kỹ Thuật Vượt Mốc Tham Chiếu `Pipeline_test_18`

> **Tệp mục tiêu cập nhật**:
> - `/KLTN-ADAS/scripts/clothoid_depth_vo.py`
> - `/KLTN-ADAS/scripts/adas_config_hud.py`
> - `/KLTN-ADAS/configs/adas_default_config.yaml`
> - `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md`
> - `/KLTN-ADAS/scripts/offline_replay_benchmark.py`

---

## 1. Chẩn Đoán Nguyên Nhân Gốc Rễ Từ Thực Nghiệm GPU (`Pipeline_test_v5.0` vs `Pipeline_test_18`)

1. **Bật gốc hành lang tại đáy ảnh (`max |x_bot - c_u| = 316.6 px` so với `0.44 px` của `Test_18`)**:
   - Do chiếu trực tiếp quỹ đạo tâm ống kính `s = 0` lên ảnh `2D` trong khi mép dưới ảnh (`y = 374 px`) nằm tại `Z_hood = 5.92 m`. Đoạn khuất dưới nắp capo `0 -> 5.92 m` làm gốc hành lang trượt khỏi mũi xe khi đánh lái.
2. **Rung giật ngang liên khung tăng `4.5x – 10.4x` trên `Seq 0000` và `Seq 0001`**:
   - Do bỏ lưới 53 hàng neo cố định cùng bộ lọc làm mượt không gian–thời gian, đồng thời công thức `kappa_0 = omega / v_ego` khuếch đại nhiễu ở vận tốc thấp (`v_ego < 2.2 m/s`, như `Seq 0002 f0153`).
3. **Hành lang đâm xuyên `71` hộp bao vật cản gần và vát chéo đa giác (`30` frames lệch cắt `L/R`)**:
   - Do xóa cơ chế cắt chắn ngang đồng bộ và đặt `hood_guard_y = 315 px` kèm tắt kiểm tra vật thể động khi `|omega| < 0.24 rad/s`.
4. **Sinh quỹ đạo tách rời vạch sơn UFLDv2 & phát sinh `143` lượt gắn nhầm nhãn `[EGO]`**:
   - Do không hợp nhất độ cong với vạch vật lý (`Lane 1, Lane 2`) và không chặn trần khoảng cách `Z <= 40 m` hoặc ranh giới ngoài vạch sơn trong cổng `check_strict_ego_corridor_gating`.
5. **Mất khóa đứng yên cuối chuỗi `0001` (`4/37` frames) & Độ trễ GPU Tesla T4 đạt `50.17 ms` (`> 35.0 ms`)**:
   - Nhiễu quang lưu ở lưới giảm mẫu `stride = 5` khi quy đổi về full-res đạt `0.36 – 0.50 px` vượt ngưỡng `0.35 px`.
   - Trên GPU Tesla T4: `DetectionTrackingAdapter` chưa bật `half=True` cho `YOLO.track()`, `DepthTTCAdapter` còn tiền xử lý `cv2.resize` trên CPU và chưa bọc `amp_autocast`, đồng thời `DepthAnythingV2` và `StandaloneUFLDv2` chạy tuần tự kèm 3 lệnh `torch.cuda.synchronize()` chặn cứng giữa khung hình.

---

## 2. Kiến Trúc 5 Chốt Chặn Kỹ Thuật Trong Phiên Bản `v5.1`

### Chốt chặn 1: Tích Phân Clothoid Fresnel Neo Cứng Mũi Xe Trên 53 Hàng Neo Chuẩn (`Anchored Hood Fresnel`)
- Giữ nguyên quỹ đạo động học `kinematic_bev_m` từ `s = 0` trong `ClothoidDepthVOEngine` để phục vụ kiểm chứng LiDAR Odometry `G1–G5`.
- Đối với hành lang dẫn đường hiển thị và lọc va chạm (`Lane L, Lane C, Lane R`): tích phân hàm cong Clothoid suy giảm mũ `kappa(u) = kappa_eff * exp(-gamma_eff * u)` bắt đầu từ mặt cắt mũi xe `u = Z - Z_hood >= 0` trên đúng **53 hàng neo chuẩn `GROUND_ROW_ANCHORS_Y`**.
- Đảm bảo hằng đẳng thức hình học `X_C(Z_hood) = 0.0 m` (`|x_bot - c_u| <= 1.0 px` trên 100% khung hình) và khôi phục mật độ 53 điểm mịn cho nét đứt tim đường.

### Chốt chặn 2: Hợp Nhất Độ Cong Đa Nguồn Có Trọng Số Tin Cậy & Cưỡng Chế Không Cắt Vạch Sơn
- Kết hợp liên tục giữa độ cong hình học vạch làn `(c1_lanes, kappa_lanes)` (trọng số `w_lane` tăng theo độ phủ `l1_span, l2_span`) và độ cong động học `(c1_vo, kappa_0, gamma)` từ `ClothoidDepthVOEngine`:
  - Khi có vạch sơn rõ (`Seq 0000`, đoạn thẳng `Seq 0001`, `Seq 0002`): vạch làn giữ tâm ổn định; tín hiệu pha `EXITING` và `alpha_yaw` của VO giúp nhả độ cong nhanh khi thoát cua (`Seq 0001 f0238–f0245`, khắc phục lỗi trễ trả lái của `Test_18`).
  - Khi mất cả hai vạch tại giao lộ / khúc cua gắt (`Seq 0001 f0185–f0235`): chuyển mượt sang Clothoid Fresnel với bán kính tối thiểu `R >= 6.0 m`.
- Bổ sung vùng giảm chấn vận tốc thấp (`flow_med_px < 1.8 px` & `|omega| < 0.16 rad/s`) và nâng `flow_stat_enter_px = 0.52 px` để khôi phục khóa đứng yên cuối chuỗi `0001` (`f0410–f0446`) và triệt tiêu giật phanh `Seq 0002 f0153`.
- Ràng buộc biên cứng theo `Lane 1` và `Lane 2` (khi không ở giao lộ mở) kết hợp bộ làm mượt thích nghi pha trên 53 hàng neo (`PhaseAwareCorridorSmoother`).

### Chốt chặn 3: Cắt Chắn Ngang Đồng Bộ Trước Vật Cản & Bó Vỉa 3D (`Synchronized Horizon Clip`)
- Xác định một tung độ cắt chung `y_clip_px` cho cả 3 đường `Lane L, Lane C, Lane R` dựa trên:
  1. Chân hộp bao phương tiện / VRU tiền cảnh (`Z <= 28 m`) nằm chồng lấn trong lòng hành lang `[x_l(y2), x_r(y2)]`.
  2. Bờ tường / đảo bó vỉa 3D chắn ngang (`>= 45%` bề rộng lòng hành lang có `h_ground` vượt ngưỡng bó vỉa trên 2 hàng liên tiếp).
- Làm mượt bất đối xứng `y_clip_px` (hạ nhanh khi gặp xe gần, vươn lên êm khi đường thoáng) -> đảm bảo `Asym L/R == 0` trên 834/834 khung hình và `0` đâm xuyên hộp bao phương tiện gần, đồng thời vươn xa `22–28 m` khi lòng làn thông thoáng (vượt qua giới hạn cắt ngắn `y = 316 px` của `Test_18` trên `Seq 0000`).

### Chốt chặn 4: Siết Cổng Cách Ly `[EGO]` Đa Tầng (`Zero False Off-Lane/Far EGO`)
- Chặn cứng đối tượng có `distance_m > 40.0 m`.
- Loại trừ đối tượng có tâm đáy nằm ngoài vạch vật lý `Lane 1` hoặc `Lane 2 / Virtual_Lane_2` tại tung độ tiếp đất `y2`.
- Loại trừ đối tượng nằm phía trên mặt cắt vật cản `y_clip_px` (trừ chính phương tiện dẫn đầu đang chặn ngay mũi hành lang).

### Chốt chặn 5: Giám Khảo Đối Chứng 834 Frames, Video Ghép Đôi Cục Bộ & Tối Ưu Luồng GPU Tesla T4
- Nâng cấp `/KLTN-ADAS/scripts/offline_replay_benchmark.py` tích hợp trực tiếp **Differential Regression Oracle** đối chiếu từng khung hình với `Pipeline_test_18`, tự động xuất video MP4 2 tầng toàn trình 834 frames và trích xuất Top khung hình giật/khác biệt lớn nhất để kiểm tra trực quan.
- Trong `Cell 3` và `Cell 4` của `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md`:
  - Bật `half=use_fp16` cho `YOLO.track()`.
  - Chuyển tiền xử lý `DepthAnythingV2` (`BGR->RGB` + nội suy `154x518` + chuẩn hóa) sang thuần GPU Tensor kết hợp `amp_autocast(enabled=use_fp16)`.
  - Chạy song song `DepthAnythingV2` và `StandaloneUFLDv2` trên 2 luồng `torch.cuda.Stream` với đo đạc `torch.cuda.Event(enable_timing=True)` không chặn giữa khung hình.

---

## 3. Tiêu Chí Nghiệm Thu Định Lượng Bắt Buộc (834 Frames)

1. `H1_max_hood_drift_px <= 2.0 px` trên 834/834 frames (`Test_18 = 0.44 px`, `v5.0 cũ = 316.6 px`).
2. `H2_jitter_pass`: Độ giật ngang `mean` và `p95` tại `y = 280, 340 px` trên `Seq 0000, 0001, 0002` tương đương hoặc thấp hơn `Pipeline_test_18`; `0002_stat_drift == 0.000 px`; `Seq 0001 STAT >= 34 frames`.
3. `H3_asym_lr_frames == 0` (`0/834` frames lệch tung độ đầu/cuối `L/R`); `H3_veh_bbox_penetration == 0`; `H3_phys_lane_crossings == 0`.
4. `H4_false_ego_count == 0` (không bắt nhầm xe đỗ ngoài `Lane 2/VL2`, xe ngược chiều ngoài `Lane 1`, xe `> 40 m`); `HUD desync == 0`; `VRU draw-over == 0`.
5. `G1–G6` trên động cơ `ClothoidDepthVOEngine` tiếp tục đạt chuẩn (`G1_sign_flips == 0`, `0001_Act ADE <= 0.60 m`, `C2_exit_lag <= 1 frame`, `CPU fus mean <= 6.5 ms`).
6. Kiểm tra trực quan video ghép đôi 834 frames + ảnh chuỗi chuyển tiếp đạt chuẩn; `python scripts/audit_adas_rules.py` thoát mã `0` (`PASS`).
