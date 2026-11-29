# Báo Cáo Nghiệm Thu (`walkthrough`) — Bước 4 / Chặng M5: Giao Diện `PySide6` (Qt6), Cột Mục Tiêu Động 8 Dòng ISO & Máy Chủ MJPEG (`adas_app/ui/` & `web_headless/`)

> **Tệp kế hoạch liên kết**: `/KLTN-ADAS/implementation_plans/implementation_plan_buoc4_m5_ui_cockpit_mjpeg.md`  
> **Đặc tả tham chiếu**: `/KLTN-ADAS/reference/DAC_TA_UNG_DUNG_ADAS_WINDOWS_VA_NVIDIA_JETSON.md` (Mục 2, 3, 5.1–5.5, 6, 9 — Chặng M5, 10 — Cổng 2, 5, 6, 7).

---

## 1. Các Mô-Đun Đã Hoàn Thiện Trong Chặng M5

1. **`/KLTN-ADAS/adas_app/ui/target_stack_tracker.py` (`TargetStackTracker`) & Nâng cấp `ConfigurableHUDRenderer`**:
   - Giới hạn cứng `<= target_stack_max_rows` (mặc định **`8` dòng** tính cả Dòng 1 `[FCW | LDW]`, tối đa `7` thẻ ở Dòng `2..8`).
   - Đồng bộ chặt chẽ hai công tắc `show_in_lane_objects_dist` (`[EGO]`) và `show_out_of_lane_objects_dist` (`[OUT]`): tự thu gọn sạch dòng `2..8` khi cả hai tắt (`OFF / OFF`).
   - Tô **màu nền toàn thẻ trực tiếp** theo chuẩn ISO 15623 & nhận thức sườn (`#DC2626` Đỏ khẩn cấp, `#D97706` Cam cảnh báo, `#15803D` Xanh lá an toàn trong làn, `#CA8A04` Vàng cảnh giới sườn `<= 8.5 m`, `#1E293B` Xám than dịu `8.5..35 m`, `#0F172A` Thẻ gom tràn đáy cột `> 35 m`).
   - Ghim `Lead [EGO]` nguy hiểm nhất tại Dòng 2, xếp liền mạch `Đang mờ biến mất (fade-out 0.60 s) -> Gần -> Xa -> +N mục tiêu rất xa (>35m)`, chống nhảy đảo dòng `hysteresis = 0.50 m` và chốt nhịp chữ số mỗi `150 ms`.
2. **`/KLTN-ADAS/adas_app/ui/theme.py`, `engine_build_dialog.py`, `video_canvas_widget.py` & 4 Tab `panels/`**:
   - Giao diện **Dark Automotive QSS** chống chói mắt ban đêm.
   - `EngineBuildDialog` (Wireframe 1 `620 x 360 px`) chạy khởi tạo & Warmup 10 vòng trên luồng nền `QThread`.
   - `VideoCanvasWidget` hiển thị `BGR -> QImage` mượt mà và hỗ trợ **kéo thả chuột trực tiếp** vạch `Horizon Y / FOE X` và `Hood Cutoff Y` ngay trên khung hình video.
   - Đầy đủ 4 Tab điều khiển trong `adas_app/ui/panels/`: `source_hw_panel.py` (biểu đồ thanh ngang 6 thành phần độ trễ so với mốc đỏ `35.0 ms`), `calibration_panel.py` (`Auto-FOE` + ngoại tham số), `hud_layers_panel.py` (4 Preset + công tắc độc lập Trong/Ngoài làn), `safety_iso_panel.py` (ngưỡng an toàn ISO 15623 / 17361).
3. **`/KLTN-ADAS/adas_app/ui/main_window.py`, `/KLTN-ADAS/adas_app/web_headless/mjpeg_server.py` & nối `adas_app/main.py`**:
   - `MainWindow` hỗ trợ đồng thời **Desktop Split-View (`1440 x 840 px`)** và **In-Vehicle Fullscreen Cockpit** (`--cockpit` hoặc `F11`, thanh cảm ứng đáy cao `>= 48 px`), điều phối đủ 5 luồng không trễ hàng đợi, vẽ lại ngay trên khung `PAUSED` khi đổi công tắc HUD, phủ cảnh báo cam khi `CAMERA_RECONNECTING`, và hỗ trợ đủ bảng phím tắt (`Space, F11, Esc, Tab, 1..4, E, O, T, C, R, M, S`).
   - `MJPEGStreamServer` phát trực tuyến `/stream.mjpg` và `/status.json` cho NVIDIA Jetson chạy ngầm không màn hình (`--headless --mjpeg-port 8080`).

---

## 2. Kết Quả Kiểm Chứng Chặng M5 (Zero Mock)
- Cài đặt và chạy thực tế trên `PySide6 6.12.0 (Qt6)`:
  - `python -m pytest adas_app/tests/test_ui_m5.py -v`: **3/3 bài kiểm thử tổng hợp PASS 100%**.
  - Toàn bộ bộ kiểm thử M1 + M2 + M3 + M4 + M5 (`python -m pytest adas_app/tests/ -v`): **25/25 bài kiểm thử PASS 100%**.
- Kiểm toán quy tắc tĩnh (`python scripts/audit_adas_rules.py`): **PASS (Thoát mã `0`)**.
