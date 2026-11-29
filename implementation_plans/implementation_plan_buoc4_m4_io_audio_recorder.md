# Kế Hoạch Triển Khai (`implementation_plan`) — Bước 4 / Chặng M4: Thu Nhận Đa Nguồn, Âm Báo ISO, Hộp Đen & Giám Sát Phần Cứng (`adas_app/io/`)

> **Đặc tả tham chiếu**: `/KLTN-ADAS/reference/DAC_TA_UNG_DUNG_ADAS_WINDOWS_VA_NVIDIA_JETSON.md` (Mục 2, 3.1, 3.2, 4.1.1, 4.1.2, 4.2.2, 5.5, 7, 8.2, 9 — Chặng M4, 10 — Cổng 3, 8, 9).

---

## 1. Mục Tiêu Kỹ Thuật Chặng M4

Xây dựng trọn bộ 4 mô-đun vào/ra phần cứng bất đồng bộ bên trong `/KLTN-ADAS/adas_app/io/` đảm bảo không bao giờ làm nghẽn luồng suy luận GPU hay giao diện hiển thị:

1. **`/KLTN-ADAS/adas_app/io/camera_grabber.py` (`CameraGrabberThread`)**:
   - Hỗ trợ đủ 4 loại nguồn trong `SourceConfig`: `USB_CAMERA` (`DSHOW / MSMF` trên Windows với `BUFFERSIZE = 1`, `GStreamer MJPEG / V4L2` trên Jetson), `CSI_CAMERA` (`nvarguscamerasrc NVMM` trên Jetson Orin Nano), `VIDEO_FILE` và `IMAGE_SEQUENCE` (thư mục ảnh phẳng hoặc đa chuỗi KITTI, tự nhận `timestamps.txt`).
   - Ghi đè nguyên tử vào `LatestFrameSlot` (`Drop-Oldest`, không tích tụ trễ hàng đợi — Cổng 3).
   - Cơ chế tự phục hồi `CAMERA_RECONNECTING` khi mất tín hiệu camera quá `500 ms` (thử mở lại mỗi `1.0 s` không sập ứng dụng) và chế độ `pause() / resume()` chỉ cho phép trên `VIDEO_FILE / IMAGE_SEQUENCE`.
2. **`/KLTN-ADAS/adas_app/io/audio_alert_worker.py` (`AudioAlertWorker`)**:
   - Tự tổng hợp toán học 3 tệp âm thanh PCM 16-bit `44.1 kHz` chuẩn vào `/KLTN-ADAS/adas_app/assets/sounds/` ở lần chạy đầu tiên (`fcw_critical.wav` 3 bíp kép `2400 Hz`, `fcw_caution.wav` 2 bíp `1400 Hz`, `ldw_beep.wav` hợp âm rung `520 + 780 Hz` có đường bao cosine khử tiếng bụp loa).
   - Tuân thủ nghiêm ngặt bảng ưu tiên Mục 7 & Cổng 8: `FCW_CRITICAL (cooldown 0.80s) > FCW_CAUTION (cooldown 1.80s) > LDW_WARNING (cooldown 2.50s)`; khóa tắt còi tức thời khi `is_ego_stationary == True`, `enable_audio_alerts == False`, hoặc `camera_reconnecting == True`.
   - Phát âm thanh bất đồng bộ không chặn luồng (`winsound` trên Windows, `aplay / paplay` trên Linux / Jetson).
3. **`/KLTN-ADAS/adas_app/io/session_recorder.py` (`SessionRecorderWorker` & `save_instant_snapshot`)**:
   - Luồng ghi hộp đen bất đồng bộ khi bật `REC`, tạo thư mục `/KLTN-ADAS/adas_app/recordings/session_YYYYMMDD_HHMMSS/` chứa đủ **5 tệp chuẩn + `SHA256SUMS.txt`** (Mục 4.2.2 & Cổng 9):
     1) `hud_recording.mp4`
     2) `pipeline_replay_frames.jsonl`
     3) `per_frame_latency.csv`
     4) `active_adas_config.yaml`
     5) `session_manifest.json` + `SHA256SUMS.txt`
   - Hàm `save_instant_snapshot` phục vụ phím tắt `S` lưu cặp `.png` + `.json` vào `recordings/snapshots/`.
4. **`/KLTN-ADAS/adas_app/io/hardware_monitor.py` (`HardwareMonitor`)**:
   - Luồng lấy mẫu nền chu kỳ `1.0 s` đọc không khóa (`< 0.01 ms`), hỗ trợ nhiệt độ & tải GPU thực tế từ `/sys/devices/virtual/thermal/thermal_zone*/temp` trên NVIDIA Jetson Orin Nano, `pynvml` / `cudart` / `nvidia-smi` (`CREATE_NO_WINDOW`) trên Windows/Linux NVIDIA GPU, và RAM hệ thống thực tế.

---

## 2. Kế Hoạch Kiểm Chứng (Zero Mock)

1. Viết bộ kiểm thử `/KLTN-ADAS/adas_app/tests/test_io_m4.py` kiểm tra toàn diện:
   - `CameraGrabberThread`: đọc chuỗi ảnh thật & tệp video `.mp4`, kiểm tra `pause() / resume()`, cấm `pause()` trên `USB_CAMERA`, và mô phỏng mất tín hiệu camera chuyển sang `CAMERA_RECONNECTING` rồi phục hồi về `RUNNING_LIVE`.
   - `AudioAlertWorker`: tự sinh đủ 3 tệp `.wav` PCM hợp lệ (đọc lại bằng module `wave` chuẩn kiểm tra tần số mẫu `44100 Hz` và biên độ khác 0), kiểm chứng thứ tự ưu tiên `CRITICAL > CAUTION > LDW`, chu kỳ `cooldown`, và im lặng tuyệt đối khi `is_ego_stationary == True` hoặc khi `camera_reconnecting == True`.
   - `SessionRecorderWorker` & `save_instant_snapshot`: ghi phiên hộp đen thật và kiểm tra sự tồn tại + mã băm `SHA256SUMS.txt` của đủ 5 tệp chuẩn.
   - `HardwareMonitor`: lấy mẫu thông tin phần cứng thực tế và kiểm tra hỗ trợ đọc cấu trúc `sysfs` nhiệt độ Jetson.
2. Chạy toàn bộ `pytest adas_app/tests/ -v` và kiểm toán tĩnh `python scripts/audit_adas_rules.py` thoát mã `0`.
