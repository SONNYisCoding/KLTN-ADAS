# Kế Hoạch Triển Khai (`implementation_plan`) — Bước 4 / Chặng M6: Đóng Gói Đa Nền Tảng (`adas_app/deploy/`), Kiểm Thử Khói 4 Chế Độ HUD & Nghiệm Thu 12 Cổng Bàn Giao

> **Tham chiếu đặc tả gốc**:
> - `/KLTN-ADAS/reference/DAC_TA_UNG_DUNG_ADAS_WINDOWS_VA_NVIDIA_JETSON.md` (Mục 2, Mục 8.1–8.2, Mục 9 — Chặng M6, Mục 10 — 12 Tiêu Chí Nghiệm Thu Ứng Dụng)
> - `/KLTN-ADAS/reference/DAC_TA_KIEN_TRUC_TANG_TOC_ONNX_TENSORRT_DA_NEN_TANG.md`
> - `/KLTN-ADAS/AGENTS.md` (6 Nguyên tắc Tối thượng & Kiểm toán `audit_adas_rules.py`)

---

## 1. Mục Tiêu Chặng M6

Hoàn thiện mảnh ghép cuối cùng của dự án ứng dụng độc lập `/KLTN-ADAS/adas_app/` để sẵn sàng sao chép nguyên khối và vận hành ngay trên **Windows 10/11 `x64`** (cả laptop GPU đời cũ GTX 950M qua DirectML DirectX 12 lẫn máy trạm NVIDIA RTX qua TensorRT / ORT-CUDA) và **NVIDIA Jetson Orin Nano** (`JetPack 5.x / 6.x — Linux aarch64`):

1. **Bộ kịch bản đóng gói & triển khai tự động (`adas_app/deploy/`)**:
   - `requirements_win_nvidia.txt`: Phụ thuộc chuẩn cho máy Windows có GPU NVIDIA kiến trúc Turing trở lên (`SM >= 7.5`, dòng RTX) với `onnxruntime-gpu`.
   - `requirements_win_igpu.txt`: Phụ thuộc chuẩn cho máy Windows dùng GPU DirectX 12 (`GTX 950M`, Intel Iris Xe, AMD Radeon) với `onnxruntime-directml`.
   - `requirements_jetson.txt`: Phụ thuộc tối giản cho môi trường `venv --system-site-packages` trên NVIDIA Jetson Orin Nano, **tuyệt đối không cài đè `opencv-python` từ PyPI** nhằm bảo toàn `cv2 (GStreamer + NVMM)` và `tensorrt` gốc của JetPack.
   - `setup_windows.ps1`: Tự động dò phần cứng GPU trên Windows (`compute_cap >= 7.5` so với `GTX 950M / iGPU`), khởi tạo `.venv`, cài đặt đúng gói hậu cần tối ưu và xác thực chữ ký `SHA256SUMS.txt` của bộ 3 tệp `.onnx`.
   - `build_windows_exe.ps1`: Đóng gói ứng dụng thành thư mục thực thi độc lập bằng `PyInstaller --onedir --noconsole`, giữ nguyên `configs/`, `models/exported_onnx/`, `models/engine_cache/`, `recordings/` và `assets/sounds/` nằm bên ngoài cạnh tệp `KLTN_ADAS.exe`.
   - `setup_jetson.sh` & `jetson_max_perf.sh`: Thiết lập môi trường ảo kế thừa gói hệ thống JetPack, kiểm tra `GStreamer + TensorRT`, khóa xung nhịp tối đa (`sudo nvpmodel -m 0 && sudo jetson_clocks`) và in nhiệt độ các vùng cảm biến `thermal_zone*`.
   - `kltn-adas.service`: Đơn vị dịch vụ `systemd` giúp Jetson Orin Nano tự động kích hoạt chế độ gắn xe (`--cockpit` hoặc `--headless --mjpeg-port 8080`) ngay khi cấp nguồn điện 12V trên xe.

2. **Tương thích `PyInstaller --onedir` & Tham số `--hud-preset` (`adas_app/__init__.py`, `adas_app/main.py`, `adas_app/README.md`)**:
   - Cập nhật `resolve_app_root()` trong `adas_app/__init__.py` để tự nhận diện trạng thái đóng gói `getattr(sys, "frozen", False)` (hoặc biến môi trường `KLTN_ADAS_APP_ROOT`), trỏ đúng về thư mục chứa `KLTN_ADAS.exe`.
   - Bổ sung cờ `--hud-preset {DRIVER_MINIMAL,ADAS_STANDARD,ENGINEERING_FULL,CUSTOM}` và đồng bộ cập nhật nóng `ConfigurableHUDRenderer` ngay cả trong luồng `--headless`.
   - Biên soạn `adas_app/README.md` hướng dẫn cài đặt, chạy thử, đóng gói `.exe` và triển khai lên Jetson Orin Nano bằng đường dẫn khả chuyển 100%.

3. **Kiểm thử Khói Đầu-Cuối & Đối chiếu 12 Cổng Nghiệm Thu (`adas_app/tests/test_app_headless_smoke.py`)**:
   - Kiểm chứng chạy thật `--headless` qua cả **4 chế độ Preset HUD** (`DRIVER_MINIMAL`, `ADAS_STANDARD`, `ENGINEERING_FULL`, `CUSTOM`) với bộ 3 mô hình `.onnx` thật trên chuỗi ảnh KITTI.
   - Kiểm chứng cắt dải `Active Driving ROI Band` trên khung hình `16:9` (`1920x1080`, `usb_dashcam_1080p_sedan.yaml`, `hood_cutoff_y_px = 880 < 1080`) không lọt điểm KLT xuống vùng nắp capo.
   - Kiểm chứng dọn bộ nhớ `TTL = 3.0 s` không rò rỉ theo thời gian, cập nhật nóng `.yaml`, hội tụ `Auto-FOE`, toàn vẹn 5 tệp hộp đen `REC`, kỷ luật âm báo ISO và kiểm tra tính hợp lệ tĩnh của toàn bộ thư mục `adas_app/deploy/`.

---

## 2. Quy Trình Kiểm Định Bắt Buộc (Zero Mock & Anti-Regression)

1. `python -m pytest adas_app/tests/ -v` — Toàn bộ các bài kiểm thử từ Chặng M1 đến Chặng M6 đều đạt `PASSED`.
2. Chạy kiểm chứng vi sai 834 khung hình KITTI độc lập (`--verify-kitti-replay` + `offline_replay_benchmark.py --eval-emitted-jsonl`) — Đạt `UNIFIED MASTER ALL_PASS: True`.
3. `python scripts/audit_adas_rules.py` — Thoát với mã `0` (`PASS`).
