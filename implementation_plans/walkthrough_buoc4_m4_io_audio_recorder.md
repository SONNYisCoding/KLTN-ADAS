# Báo Cáo Nghiệm Thu (`walkthrough`) — Bước 4 / Chặng M4: Thu Nhận Đa Nguồn, Âm Báo ISO, Hộp Đen & Giám Sát Phần Cứng (`adas_app/io/`)

> **Tệp kế hoạch liên kết**: `/KLTN-ADAS/implementation_plans/implementation_plan_buoc4_m4_io_audio_recorder.md`  
> **Đặc tả tham chiếu**: `/KLTN-ADAS/reference/DAC_TA_UNG_DUNG_ADAS_WINDOWS_VA_NVIDIA_JETSON.md` (Mục 2, 3.1, 3.2, 4.1.1, 4.1.2, 4.2.2, 5.5, 7, 8.2, 9 — Chặng M4, 10 — Cổng 3, 8, 9).

---

## 1. Các Mô-Đun Đã Hoàn Thiện Trong Chặng M4 (`adas_app/io/`)

1. **`/KLTN-ADAS/adas_app/io/camera_grabber.py` (`CameraGrabberThread`)**:
   - Đọc bất đồng bộ đủ 4 nguồn hình ảnh (`USB_CAMERA` qua `DSHOW/MSMF` trên Windows với `BUFFERSIZE = 1` và `GStreamer MJPEG` trên Jetson, `CSI_CAMERA` qua `nvarguscamerasrc NVMM` trên Jetson Orin Nano, `VIDEO_FILE`, và `IMAGE_SEQUENCE` kèm tự nhận diện `timestamps.txt`) đẩy thẳng vào `LatestFrameSlot` (`Drop-Oldest`, không trễ bộ đệm).
   - Cơ chế tự động chuyển trạng thái `CAMERA_RECONNECTING` khi mất tín hiệu quá `500 ms` và thử mở lại phần cứng mỗi `1.0 s` không sập tiến trình; khóa cấm `pause()` đối với nguồn camera trực tiếp (`RUNNING_LIVE`).
2. **`/KLTN-ADAS/adas_app/io/audio_alert_worker.py` (`AudioAlertWorker`)**:
   - Tự tổng hợp toán học 3 tệp âm thanh PCM 16-bit `44.1 kHz` chuẩn vào `/KLTN-ADAS/adas_app/assets/sounds/` (`fcw_critical.wav` `2400 Hz`, `fcw_caution.wav` `1400 Hz`, `ldw_beep.wav` hợp âm rung gờ giảm tốc `520 + 780 Hz` có đường bao cosine khử nhiễu xung).
   - Thực thi đúng thứ tự ưu tiên `FCW_CRITICAL (0.80s) > FCW_CAUTION (1.80s) > LDW_WARNING (2.50s)`, ngắt `LDW` tại giao lộ mở và tắt còi tức thời khi `is_ego_stationary == True`, `enable_audio_alerts == False`, hoặc `camera_reconnecting == True`.
3. **`/KLTN-ADAS/adas_app/io/session_recorder.py` (`SessionRecorderWorker` & `save_instant_snapshot`)**:
   - Luồng ghi hộp đen bất đồng bộ khi bật `REC`, xuất trọn bộ **5 tệp chuẩn + `SHA256SUMS.txt`** (`hud_recording.mp4`, `pipeline_replay_frames.jsonl`, `per_frame_latency.csv`, `active_adas_config.yaml`, `session_manifest.json`) cùng hàm kiểm định toàn vẹn `verify_session_bundle` và chụp nhanh phím `S` (`save_instant_snapshot`).
4. **`/KLTN-ADAS/adas_app/io/hardware_monitor.py` (`HardwareMonitor`)**:
   - Luồng đọc thông số phần cứng nền chu kỳ `1.0 s` không khóa (`< 0.01 ms`), hỗ trợ cảm biến nhiệt độ & tải GPU thực tế từ `/sys/devices/virtual/thermal/thermal_zone*/temp` trên NVIDIA Jetson Orin Nano, `pynvml` / `cudart` / `nvidia-smi` (`CREATE_NO_WINDOW`) trên Windows/Linux NVIDIA GPU, và RAM hệ thống thực tế.

---

## 2. Kết Quả Kiểm Chứng Chặng M4 (Zero Mock)
- Bộ kiểm thử tự động M1 + M2 + M3 + M4 (`python -m pytest adas_app/tests/ -v`): **22/22 bài kiểm thử PASS 100%**.
- Kiểm toán quy tắc tĩnh (`python scripts/audit_adas_rules.py`): **PASS (Thoát mã `0`)**.
