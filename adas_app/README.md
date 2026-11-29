# KLTN-ADAS — Ứng Dụng Cảnh Báo Va Chạm & Chệch Làn Thời Gian Thực (`adas_app`)

Thư mục `adas_app/` là dự án ứng dụng độc lập 100% (self-contained project root) của hệ thống **Only-Vision Real-Time ADAS** hỗ trợ đồng thời **Windows 10/11 (`x64`)** và **NVIDIA Jetson Orin Nano (`JetPack 5.x / 6.x — Linux aarch64`)**.

> **Tài liệu Hướng dẫn Sử dụng Từng bước (User Guide)**: [English (`docs/user_guide.md`)](docs/user_guide.md) | [Tiếng Việt (`docs/user_guide_vn.md`)](docs/user_guide_vn.md)

---

## 1. Cấu Trúc Thư Mục Chính

```text
adas_app/
├── main.py                           # Điểm vào chính (PySide6 GUI, Cockpit & --headless CLI)
├── configs/
│   ├── adas_default_config.yaml      # Cấu hình mặc định 6 khối (chuẩn KITTI P2)
│   └── profiles/                     # Hồ sơ xe mẫu (KITTI, Dashcam 1080p Sedan, Jetson CSI 720p SUV)
├── models/
│   ├── exported_onnx/                # Chứa 3 tệp .onnx Mixed-FP16 di động + SHA256SUMS.txt
│   └── engine_cache/                 # Bộ nhớ đệm biên dịch TensorRT .engine theo từng GPU đích
├── recordings/                       # Thư mục xuất phiên ghi hộp đen 5 tệp khi bấm REC
├── assets/sounds/                    # Âm báo chuẩn ISO 15623 / ISO 17361 (tự tổng hợp nếu chưa có)
├── core/                             # Hợp đồng dữ liệu, cấu hình nóng YAML & lõi Clothoid v5.1
├── inference/                        # Tầng tăng tốc đa hậu cần (TensorRT -> ORT-CUDA -> DirectML -> CPU)
├── io/                               # Thu nhận camera không trễ, âm thanh ISO, ghi hộp đen & giám sát nhiệt
├── ui/                               # Giao diện Dark Automotive PySide6 (Split-View & Cockpit cảm ứng)
├── web_headless/                     # Máy chủ luồng MJPEG trực tuyến cho Jetson chạy ngầm
├── deploy/                           # Kịch bản cài đặt, đóng gói .exe và dịch vụ systemd Jetson
└── tests/                            # Bộ kiểm thử đơn vị, tích hợp và nghiệm thu 12 cổng bàn giao
```

---

## 2. Bộ 3 Trọng Số ONNX Di Động (`models/exported_onnx/`)

Trước khi khởi chạy chế độ suy luận trực tiếp, đặt đủ 3 tệp `.onnx` xuất từ mốc chuẩn v5.4 vào `adas_app/models/exported_onnx/`:
1. `yolov10s_custom_640.onnx` (`One-to-One NMS-Free [1, 300, 6]`, 10 lớp giao thông BDD100K)
2. `depth_anything_v2_vits_154x518.onnx` (`Metric Outdoor ViT-S [1, 3, 154, 518]`, đã tích hợp dải cắt `Active Driving ROI Band`)
3. `ufldv2_culane_r18_320x1600.onnx` (`Hybrid Anchor ResNet-18 [1, 3, 320, 1600]`, tự động nâng FP32 trên Jetson để bảo vệ lớp `RefineNet`)

---

## 3. Triển Khai & Chạy Trên Windows 10/11 (`x64`)

### 3.1. Cài đặt tự động nhận diện GPU (NVIDIA RTX vs GTX 950M / DirectX 12)
Mở PowerShell tại thư mục gốc chứa `adas_app/` và chạy:

```powershell
powershell -ExecutionPolicy Bypass -File .\adas_app\deploy\setup_windows.ps1
```
- Máy có GPU **NVIDIA RTX (`Compute Capability >= 7.5`)**: Tự động cài `requirements_win_nvidia.txt` (`onnxruntime-gpu` CUDA/TensorRT).
- Máy có GPU đời cũ (**GTX 950M**) hoặc **Intel Iris Xe / AMD Radeon**: Tự động cài `requirements_win_igpu.txt` (`onnxruntime-directml` qua DirectX 12 + dự phòng CPU) không cần cài đặt CUDA Toolkit.

### 3.2. Khởi chạy ứng dụng
```powershell
# Chế độ bàn làm việc kỹ thuật (Desktop Split-View 1440x840)
.\adas_app\.venv\Scripts\python.exe -m adas_app.main

# Chế độ màn hình buồng lái toàn màn hình (In-Vehicle Cockpit)
.\adas_app\.venv\Scripts\python.exe -m adas_app.main --cockpit

# Chế độ dòng lệnh không giao diện (--headless) xuất video HUD & JSONL
.\adas_app\.venv\Scripts\python.exe -m adas_app.main --headless --source <thu_muc_anh_hoac_video> --hud-preset ADAS_STANDARD --out-mp4 .\adas_app\recordings\demo_hud.mp4
```

### 3.3. Đóng gói tệp thực thi độc lập `KLTN_ADAS.exe`
```powershell
powershell -ExecutionPolicy Bypass -File .\adas_app\deploy\build_windows_exe.ps1
```
Bản phân phối xuất ra tại `adas_app/dist/KLTN_ADAS/KLTN_ADAS.exe` giữ nguyên các thư mục `configs/`, `models/exported_onnx/`, `models/engine_cache/` và `recordings/` nằm bên ngoài cạnh tệp `.exe` để chỉnh sửa `.yaml` trực tiếp không cần đóng gói lại.

---

## 4. Triển Khai Trên NVIDIA Jetson Orin Nano (`JetPack 5.x / 6.x`)

> **Nguyên tắc bắt buộc trên Jetson**: Không bao giờ chạy `pip install opencv-python` trên ARM64 vì bánh xe PyPI sẽ ghi đè bản OpenCV biên dịch kèm `GStreamer + NVMM` của NVIDIA JetPack. Luôn dùng kịch bản `setup_jetson.sh` dưới đây.

```bash
# 1. Tạo venv kế thừa tensorrt + cv2 (GStreamer) hệ thống
bash ./adas_app/deploy/setup_jetson.sh

# 2. Khóa công suất tối đa (MAXN) & xung nhịp tĩnh trước khi chạy trên xe
sudo ./adas_app/deploy/jetson_max_perf.sh

# 3. Chạy chế độ màn hình cảm ứng gắn taplo 7 inch với hồ sơ Camera CSI 720p
./adas_app/.venv/bin/python3 -m adas_app.main --cockpit --config ./adas_app/configs/profiles/jetson_csi_720p_suv.yaml

# 4. Hoặc chạy ngầm không màn hình, xem luồng HUD trực tiếp qua Wi-Fi tại http://<ip-jetson>:8080/
./adas_app/.venv/bin/python3 -m adas_app.main --headless --config ./adas_app/configs/profiles/jetson_csi_720p_suv.yaml --source csi://0 --mjpeg-host 0.0.0.0 --mjpeg-port 8080
```

Để tự khởi động cùng nguồn điện xe, sao chép `./adas_app/deploy/kltn-adas.service` vào `/etc/systemd/system/` và chạy `sudo systemctl enable --now kltn-adas.service`.

---

## 5. Bảng Phím Tắt Vận Hành Nhanh

| Phím | Chức năng |
| :---: | :--- |
| `Space` | Tạm dừng / Tiếp tục (`PAUSED` cho phép bật/tắt thử các lớp HUD ngay trên khung hình tĩnh) |
| `F11` / `Esc` | Bật / Thoát chế độ toàn màn hình `In-Vehicle Cockpit` |
| `Tab` | Thu gọn / Mở rộng thanh điều khiển bên phải (`Sidebar`) |
| `1`, `2`, `3`, `4` | Chuyển nhanh 4 Preset HUD (`Tối giản`, `Tiêu chuẩn`, `Kỹ thuật`, `Tùy biến`) |
| `E` / `O` / `T` | Bật/tắt độc lập mục tiêu `Trong làn [EGO]`, `Ngoài làn [OUT]` và `Cột danh sách mục tiêu` |
| `C` | Kích hoạt tự cân chỉnh đường chân trời động học `Auto-FOE` |
| `R` | Bắt đầu / Dừng ghi hộp đen 5 tệp (`REC`) |
| `M` | Tắt / Bật âm báo nguy hiểm ISO (`Mute`) |
| `S` | Chụp nhanh khung hình HUD hiện tại kèm thông số vào `recordings/` |
