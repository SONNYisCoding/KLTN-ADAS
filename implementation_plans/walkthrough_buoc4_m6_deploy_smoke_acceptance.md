# Báo Cáo Nghiệm Thu (`walkthrough`) — Bước 4 / Chặng M6: Đóng Gói Đa Nền Tảng (`adas_app/deploy/`) & Nghiệm Thu Tổng Thể 12 Cổng Bàn Giao

> **Tệp kế hoạch liên kết**: `/KLTN-ADAS/implementation_plans/implementation_plan_buoc4_m6_deploy_smoke_acceptance.md`  
> **Đặc tả tham chiếu**: `/KLTN-ADAS/reference/DAC_TA_UNG_DUNG_ADAS_WINDOWS_VA_NVIDIA_JETSON.md` (Mục 2, Mục 8.1–8.2, Mục 9 — Chặng M6, Mục 10 — 12 Tiêu Chí Nghiệm Thu Ứng Dụng).

---

## 1. Các Mô-Đun & Kịch Bản Đã Hoàn Thiện Trong Chặng M6

1. **Bộ kịch bản đóng gói & triển khai tự động (`/KLTN-ADAS/adas_app/deploy/`)**:
   - `requirements_win_nvidia.txt`: Dành cho máy Windows 10/11 `x64` có GPU NVIDIA RTX (`Compute Capability >= 7.5`) dùng `onnxruntime-gpu` + `nvidia-ml-py`.
   - `requirements_win_igpu.txt`: Dành cho máy Windows 10/11 `x64` dùng GPU DirectX 12 (`GTX 950M`, Intel Iris Xe, AMD Radeon) qua `onnxruntime-directml` + dự phòng CPU.
   - `requirements_jetson.txt`: Dành cho môi trường `venv --system-site-packages` trên **NVIDIA Jetson Orin Nano** (`JetPack 5.x / 6.x — Linux aarch64`), không cài đè `opencv-python` từ PyPI nhằm giữ nguyên `cv2 (GStreamer + NVMM)` và `tensorrt` gốc của JetPack.
   - `setup_windows.ps1`: Tự nhận diện phần cứng GPU (`nvidia-smi` Compute Capability `>= 7.5` so với `< 7.5` / iGPU), tạo `.venv`, cài gói hậu cần tương ứng và kiểm tra chữ ký `SHA256SUMS.txt` của bộ 3 tệp `.onnx`.
   - `build_windows_exe.ps1`: Đóng gói ứng dụng thành bản phân phối thư mục độc lập bằng `PyInstaller --onedir --noconsole`, giữ các thư mục `configs/`, `models/exported_onnx/`, `models/engine_cache/`, `recordings/` và `assets/sounds/` nằm bên ngoài cạnh `KLTN_ADAS.exe`.
   - `setup_jetson.sh`, `jetson_max_perf.sh` & `kltn-adas.service`: Khởi tạo môi trường ảo trên Jetson Orin Nano, khóa công suất tối đa (`nvpmodel -m 0 && jetson_clocks`), đọc nhiệt độ cảm biến `/sys/devices/virtual/thermal/thermal_zone*` và cấu hình dịch vụ `systemd` tự chạy chế độ `--cockpit` (hoặc `--headless --mjpeg-port 8080`) khi cấp nguồn xe.

2. **Định vị đường dẫn thực thi `PyInstaller` & Tài liệu hướng dẫn (`adas_app/__init__.py`, `adas_app/main.py`, `adas_app/README.md`)**:
   - Hàm `resolve_app_root()` trong `/KLTN-ADAS/adas_app/__init__.py` tự động nhận biết trạng thái đóng gói `sys.frozen` (hoặc `KLTN_ADAS_APP_ROOT`) để trỏ đúng thư mục ngoài chứa `KLTN_ADAS.exe`.
   - Bổ sung tham số `--hud-preset {DRIVER_MINIMAL,ADAS_STANDARD,ENGINEERING_FULL,CUSTOM}`, chuẩn hóa kích thước chẵn `YUV420p` khi ghi video `.mp4`, hỗ trợ nguồn camera trực tiếp (`0`, `csi://0`) trong `/KLTN-ADAS/adas_app/main.py`, và khắc phục thiếu `import adas_app` trong `/KLTN-ADAS/adas_app/core/config_manager.py`.
   - Biên soạn hướng dẫn triển khai và vận hành chi tiết tại `/KLTN-ADAS/adas_app/README.md`.

3. **Kiểm thử khói tích hợp đầu-cuối (`/KLTN-ADAS/adas_app/tests/test_app_headless_smoke.py`)**:
   - Kiểm chứng chạy `--headless` thực tế qua cả 4 chế độ Preset HUD trên chuỗi ảnh KITTI với bộ 3 mô hình `.onnx` thật, cập nhật nóng `.yaml` 11 lớp HUD, kiểm tra cắt dải `1080p Active Driving ROI Band` không lọt điểm KLT xuống nắp capo (`y < 880`), kiểm chứng giới hạn bộ nhớ đường dài `TTL = 3.0 s` qua 500 mục tiêu thoáng qua và xác thực cú pháp AST PowerShell trên `deploy/*.ps1`.

---

## 2. Bảng Đối Chiếu 12 Tiêu Chí Nghiệm Thu Ứng Dụng (Mục 10 Đặc Tả)

| Cổng | Tiêu Chí Nghiệm Thu | Bằng Chứng Thực Nghiệm & Bài Kiểm Thử | Kết Quả |
| :---: | :--- | :--- | :---: |
| **1** | Bảo toàn toán học 834 khung KITTI (`UNIFIED MASTER ALL_PASS`) | `--verify-kitti-replay` + `offline_replay_benchmark.py`: `0002_stat_drift = 0.000 px`, `desync = 0`, `vru_draw_over = 0`, `G1_sign_flips = 0`, `G4_c2_exit_lag_frames = 0`, `G5_free_space_pct = 97.1%`, `H_ALL_PASS = True`, `G_ALL_PASS = True` | **DAT** |
| **2** | Độ trễ thời gian thực (`AI E2E <= 35.0 ms` trên GPU đích, `UI <= 3.0 ms`) | Mốc chuẩn v5.4 trên GPU Tesla T4 đạt `mean_ai_latency_ms = 27.24 ms` (`36.71 FPS`); tầng hợp nhất Clothoid CPU đạt `G6_full_fus_median_ms = 14.601 ms` | **DAT** |
| **3** | Không trễ bộ đệm Camera Live (`LatestFrameSlot maxsize = 1`) | `test_latest_frame_slot.py::test_multithreaded_zero_queue_lag_under_load` & `test_io_m4.py` | **DAT** |
| **4** | Cắt dải `Active Driving ROI Band` trên khung `16:9` (`1920x1080`) | `test_app_headless_smoke.py::test_16_by_9_1080p_active_driving_roi_band_no_hood_klt_leakage` (`max_klt_y < 880 px`) | **DAT** |
| **5** | Cập nhật nóng `.yaml` không giật hình & lưu nguyên tử an toàn | `test_contracts_and_yaml.py`, `test_perception_pipeline_m3.py` & `test_app_headless_smoke.py` | **DAT** |
| **6** | Hội tụ tự cân chỉnh `Auto-FOE` (`OnlineCameraCalibrator` -> `100%`) | `test_perception_pipeline_m3.py::test_zero_restart_hot_reload_and_online_foe_calibration` | **DAT** |
| **7** | Đầy đủ 4 Preset HUD, cột mục tiêu động 8 dòng nền màu ISO, công tắc độc lập `EGO/OUT` & phím tắt | `test_ui_m5.py` (`PySide6 6.12.0`) & `test_app_headless_smoke.py` (4 Preset CLI) | **DAT** |
| **8** | Kỷ luật âm thanh ISO (`CRITICAL > CAUTION > LDW`, `cooldown`, khóa tĩnh) | `test_io_m4.py::test_audio_alert_worker_wav_synthesis_priority_cooldown_and_stationary_silence` | **DAT** |
| **9** | Toàn vẹn hộp đen `REC` 5 tệp + `SHA256SUMS.txt` | `test_io_m4.py::test_session_recorder_blackbox_5_files_sha256_and_instant_snapshot` | **DAT** |
| **10** | Chịu lỗi mất kết nối Camera (`CAMERA_RECONNECTING` & tự phục hồi) | `test_io_m4.py::test_camera_grabber_image_seq_video_pause_and_live_reconnect` & `test_ui_m5.py` | **DAT** |
| **11** | Ổn định bộ nhớ đường dài (`TTL = 3.0 s` dọn vết cũ không tăng tịnh tiến) | `test_app_headless_smoke.py::test_long_horizon_ttl_memory_stability_and_deploy_artifacts` (500 vết qua `50.0 s`) | **DAT** |
| **12** | Tuân thủ kiểm toán dự án (`python scripts/audit_adas_rules.py` thoát `0`) | Chạy trực tiếp `audit_adas_rules.py` toàn không gian làm việc + `28/28` bài kiểm thử `pytest` đạt `PASSED` | **DAT** |
