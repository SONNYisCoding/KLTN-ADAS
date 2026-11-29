# Kế Hoạch Triển Khai (`implementation_plan`) — Bước 4 / Chặng M5: Giao Diện `PySide6` (Qt6), Cột Mục Tiêu Động 8 Dòng ISO & Máy Chủ MJPEG (`adas_app/ui/` & `web_headless/`)

> **Đặc tả tham chiếu**: `/KLTN-ADAS/reference/DAC_TA_UNG_DUNG_ADAS_WINDOWS_VA_NVIDIA_JETSON.md` (Mục 2, 3, 5.1–5.5, 6, 9 — Chặng M5, 10 — Cổng 2, 5, 6, 7).

---

## 1. Mục Tiêu Kỹ Thuật Chặng M5

Xây dựng hoàn chỉnh tầng giao diện người dùng `PySide6 (Qt6)` chuẩn **Dark Automotive Theme** cùng tùy chọn phát luồng mạng `MJPEG` không màn hình cho NVIDIA Jetson Orin Nano:

1. **`/KLTN-ADAS/adas_app/ui/target_stack_tracker.py` (`TargetStackTracker`) & Đồng Bộ `ConfigurableHUDRenderer`**:
   - Quản lý cột danh sách mục tiêu động giới hạn cứng `<= target_stack_max_rows` (mặc định **`8` dòng** tính cả Dòng 1 `[FCW | LDW]`, tức tối đa `7` thẻ mục tiêu bên dưới).
   - Thực thi chính xác 4 quy tắc Mục 5.4.1–5.4.3:
     - Hai công tắc độc lập `show_in_lane_objects_dist` (`[EGO]`) và `show_out_of_lane_objects_dist` (`[OUT]`); tự thu gọn sạch dòng `2..8` khi tắt cả hai công tắc.
     - Tô **màu nền toàn thẻ trực tiếp** theo cấp độ rủi ro ISO 15623 & nhận thức sườn (`#DC2626` Đỏ khẩn cấp, `#D97706` Cam cảnh báo, `#15803D` Xanh lá an toàn trong làn, `#CA8A04` Vàng cảnh giới ngoài làn `<= 8.5 m`, `#1E293B` Xám than dịu `8.5..35 m`, `#0F172A` Thẻ gom tràn đáy cột `> 35 m`).
     - Ghim `Lead [EGO]` nguy hiểm nhất ở Dòng 2, xếp liền mạch `Đang mờ biến mất (fade-out 0.60 s) -> Gần -> Xa -> +N mục tiêu rất xa (>35m)`, chống nhảy đảo dòng `hysteresis = 0.50 m` và chốt nhịp làm tươi chữ số cự ly mỗi `150 ms`.
   - Tích hợp trực tiếp vào `ConfigurableHUDRenderer` trong `adas_app/core/adas_config_hud.py` để đồng bộ hiển thị 100% giữa màn hình Qt6, video hộp đen `.mp4` và luồng `MJPEG`.
2. **`/KLTN-ADAS/adas_app/ui/theme.py` & `engine_build_dialog.py`**:
   - Bảng màu QSS tối chống lóa mắt ban đêm (`#0F141C`, `#18202C`, `#2A3648`, `#F1F5F9`, `#10B981`, `#F59E0B`, `#EF4444`).
   - `EngineBuildDialog` (Wireframe 1 — `620 x 360 px`): hiển thị tiến trình 4 bước kiểm tra / biên dịch Engine & Warmup 10 vòng trên luồng nền `QThread` không treo giao diện.
3. **`/KLTN-ADAS/adas_app/ui/video_canvas_widget.py` & 4 Bảng Điều Khiển `adas_app/ui/panels/`**:
   - `VideoCanvasWidget`: chuyển đổi `BGR -> QImage` tốc độ cao và hỗ trợ **kéo thả chuột trực tiếp** thanh `Horizon Y / FOE X` và `Hood Cutoff Y` ngay trên khung hình video, đồng bộ tức thời với `ADASConfigManager`.
   - `source_hw_panel.py` (Tab 1: Nguồn hình ảnh, Hậu cần GPU & Biểu đồ thanh ngang 6 thành phần độ trễ so với mốc `35.0 ms`).
   - `calibration_panel.py` (Tab 2: `Auto-FOE` tiến trình `0..100%` + thanh trượt & ô số `Horizon Y`, `FOE X`, `Hood Y`, `h_cam_m`, `vehicle_width_m`, `x_cam_to_ego_m`, `HFOV`).
   - `hud_layers_panel.py` (Tab 3: 4 nút Preset + công tắc độc lập Trong làn `[EGO]` / Ngoài làn `[OUT]` / Cột mục tiêu phải 8 dòng + các lớp vạch làn).
   - `safety_iso_panel.py` (Tab 4: Ngưỡng `TTC Critical`, `TTC Caution`, `LDW Offset`, `Persist Time`, `Curb Elevation` + nút khôi phục chuẩn ISO).
4. **`/KLTN-ADAS/adas_app/ui/main_window.py`, `/KLTN-ADAS/adas_app/web_headless/mjpeg_server.py` & nối `adas_app/main.py`**:
   - `MainWindow` (Wireframe 2 `1440 x 840 px` + Wireframe 3 `Cockpit Fullscreen` với thanh cảm ứng đáy cao `>= 48 px`), điều phối đủ 5 luồng (`CameraGrabberThread`, `PerceptionWorkerThread`, `GUI QTimer`, `AudioAlertWorker`, `SessionRecorderWorker`, `HardwareMonitor`), vẽ lại ngay khung đang dừng ở chế độ `PAUSED` khi gạt công tắc HUD, phủ dải cam cảnh báo khi `CAMERA_RECONNECTING`, và hỗ trợ trọn bộ bảng phím tắt Mục 5.5 (`Space, F11, Esc, Tab, 1..4, E, O, T, C, R, M, S`).
   - `MJPEGStreamServer` thuần thư viện chuẩn `http.server.ThreadingHTTPServer` (0 phụ thuộc nặng ngoài) phát luồng `/stream.mjpg` và `/status.json` cho Jetson chạy ngầm không màn hình (`--headless --mjpeg-port 8080`).

---

## 2. Kế Hoạch Kiểm Chứng (Zero Mock)

1. Viết bộ kiểm thử `/KLTN-ADAS/adas_app/tests/test_ui_m5.py`:
   - Kiểm tra chi tiết `TargetStackTracker` (trần cứng `<= 8` dòng, ghim `Lead [EGO]` dòng 2, `hysteresis = 0.50 m` không đảo dòng, `fade-out = 0.60 s` giảm mượt `alpha`, chốt chữ số `150 ms`, và đủ 4 tổ hợp công tắc `ON/ON`, `ON/OFF`, `OFF/ON`, `OFF/OFF`).
   - Khởi chạy thực tế `MainWindow` và 4 Panel của `PySide6` (chế độ `QT_QPA_PLATFORM=offscreen`), kiểm tra chuyển đổi Preset `1..4`, phím tắt `E / O / T / C / M`, kéo thả vạch `Horizon / Hood` trên `VideoCanvasWidget`, chuyển chế độ `Cockpit Mode`, và vẽ lại khung `PAUSED` trong `< 3.0 ms`.
   - Khởi chạy thật `MJPEGStreamServer` trên cổng nội bộ ngẫu nhiên, đọc thực tế gói HTTP `/status.json` và khung JPEG từ `/stream.mjpg`.
2. Chạy toàn bộ `pytest adas_app/tests/ -v` và kiểm toán tĩnh `python scripts/audit_adas_rules.py` thoát mã `0`.
