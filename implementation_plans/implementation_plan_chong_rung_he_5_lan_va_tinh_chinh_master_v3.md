# KẾ HOẠCH TRIỂN KHAI: CHỐNG RUNG HỆ 5 LÀN & TINH CHỈNH MASTER PIPELINE V3.1
## Khắc Phục 4 Hạn Chế Thực Nghiệm Từ Bản Chạy `Pipeline_test_1` (`CASE_4`, 834 Frames)

> **Tài liệu mục tiêu**: `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md`  
> **Cơ sở chẩn đoán**: Phân tích định lượng tệp `pipeline_replay_frames.jsonl` (834 frames) & kiểm tra trực quan video `demo_master_case_4.mp4`.

---

## 1. Các Vấn Đề Thực Đo Cần Khắc Phục

1. **Rung giật mạnh ("nhảy múa") của Hệ 5 Làn liên khung hình (Trọng tâm lớn nhất)**:
   - Thực đo từ `pipeline_replay_frames.jsonl`:
     * `Seq 0000`: 40 lần `ModeFlip` (26.0% frames) -> đỉnh `Lane C` nhảy tối đa **`445 px/frame`** (`P95 = 201.2 px`).
     * `Seq 0001`: 69 lần `ModeFlip` (15.4% frames) -> đỉnh `Lane C` nhảy tối đa **`358 px/frame`**.
     * `Seq 0002`: 13 lần `ModeFlip` (5.6% frames) -> đỉnh `Lane C` nhảy tối đa **`183 px/frame`**.
   - Nguyên nhân: Thiếu bộ lọc thời gian + khóa tốc độ dịch chuyển ngang cho `Lane C / L / R`, thiếu làm mượt không gian 1D sau bước co ngót `clamp_safety_corridor`, và `alpha_temporal = 0.75` ở vạch vật lý quá nhạy.
2. **Lỗi `FreeSpace` đứng cứng `3.5 m` ở 100% frames `Seq 0002`**:
   - Do điều kiện kiểm tra 1 pixel đơn lẻ `if not row_mask[mid_u]: continue` không bù góc chúi (pitch) camera theo từng đoạn đường.
3. **Cờ `NARROW` quá nhạy (`519/834 frames = 62%`), bật nhầm giữa ngã tư rộng (`Seq 0002 f150`)**:
   - Do `clamp_safety_corridor_with_parked_obstacles()` chưa lọc theo khoảng cách ngang 3D (`|lateral_x_m| <= 3.8 m`).
4. **Nhãn chữ BBox trên Video HUD bị chồng đè & khó đọc trên nền sáng**:
   - Chữ vẽ trực tiếp không có hộp nền tối và hiển thị quá dài cho xe ngoài làn.

---

## 2. Các Bước Thực Hiện Chi Tiết

- [x] **Bước 1 (Cell 1)**: Hạ `curb_elevation_thresh_m` từ `0.18 m` xuống `0.14 m` để chặn bó vỉa thấp kiểu đô thị châu Âu (`Seq 0000`).
- [x] **Bước 2 (Cell 3 — `clean_and_filter_physical_lane` & `clamp_safety_corridor_with_parked_obstacles`)**:
  * Hạ `alpha_temporal` từ `0.75` xuống `0.45` + bổ sung làm mượt không gian 1D (cửa sổ 5 điểm bảo toàn 2 đầu mút) trên `Lane 1 / Lane 2`.
  * Bổ sung điều kiện lọc khoảng cách ngang 3D `abs(lateral_x_m) <= 3.8 m` trong `clamp_safety_corridor_with_parked_obstacles()`.
- [x] **Bước 3 (Cell 4 — `ObjectMaskedRoadGeometryAnalyzer` & `CorridorTemporalSmoother`)**:
  * Tự hiệu chuẩn cao độ tham chiếu mặt đường ngay trước mũi xe (`h_ref`) và quét cửa sổ `±15 px` quanh `mid_u` để `FreeSpace` đo chính xác trên `Seq 0002`.
  * Xây dựng lớp **`CorridorTemporalSmoother`** (EMA `alpha = 0.28` + khóa tốc độ dịch chuyển ngang tối đa `max_step_px = 15.0 px/frame` + làm mượt không gian 7 điểm trên 53 hàng neo) và tích hợp vào `MasterIntegratedPipeline` (khởi tạo, `reset_sequence_state`, `process_frame`).
- [x] **Bước 4 (Cell 5 — Pha 2 Render Video HUD)**:
  * Thêm hộp nền tối gọn sau nhãn BBox, hiển thị đầy đủ `ID class Zm TTC [EGO]` cho xe trong làn chủ và rút gọn `ID:xx Zm` cho xe ngoài làn.
- [x] **Bước 5 (Kiểm toán & Nghiệm thu)**:
  * Xác thực Python AST + 0 Undefined Names trên 8/8 Cells.
  * Chạy `python scripts/audit_adas_rules.py` (`PASS - code 0`).
  * Xuất biên bản nghiệm thu `walkthrough_chong_rung_he_5_lan_va_tinh_chinh_master_v3.md`.
