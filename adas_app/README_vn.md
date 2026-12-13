# KLTN-ADAS (`adas_app v1.0.0`) — Ứng Dụng Cảnh Báo Va Chạm & Chệch Làn Đơn Mục Thời Gian Thực

> **Ngôn ngữ**: [English (`README.md`)](README.md) | **Tiếng Việt (`README_vn.md`)**  
> **Hướng dẫn Sử dụng Từng bước (User Guide)**: [Tiếng Việt (`docs/user_guide_vn.md`)](docs/user_guide_vn.md) ([PDF](docs/user_guide_vn.pdf)) | [English (`docs/user_guide.md`)](docs/user_guide.md) ([PDF](docs/user_guide.pdf))

`adas_app/` là ứng dụng độc lập đa nền tảng của hệ thống **Only-Vision Real-Time ADAS**, hỗ trợ đồng thời **Windows 10/11 (`x64`)** và **NVIDIA Jetson Orin Nano (`JetPack 5.x / 6.x — Linux aarch64`)**. Chỉ sử dụng duy nhất một camera RGB đơn mục hướng về phía trước, hệ thống điều phối ba mạng nơ-ron chuyên biệt kết hợp lõi hợp nhất động học Clothoid 3D để cung cấp **Cảnh báo Va chạm Phía trước (FCW theo chuẩn ISO 15623)** và **Cảnh báo Chệch làn (LDW theo chuẩn ISO 17361)** trong giới hạn thời gian thực nghiêm ngặt (`<= 35.0 ms`, `>= 30 FPS`) và bộ nhớ biên (`< 2.0 GB VRAM`).

| Giao diện Kỹ thuật Desktop (`1440 x 840`) | Chế độ Buồng lái Toàn màn hình (`F11`) |
| :---: | :---: |
| ![Giao diện Desktop Split-View](docs/media/02_running_paused_controls.jpg) | ![Chế độ Buồng lái Toàn màn hình](docs/media/07_cockpit_fullscreen_mode.jpg) |

---

## 1. Tính Năng Cốt Lõi & Chuẩn An Toàn ISO

- **Chuỗi Nhận Thức Tách Rời Hiệp Đồng `1 -> 3 -> 2 -> 4`**:
  - **Giai đoạn 1 (`Det + ByT`)**: Mô hình `YOLOv10s` không dùng NMS (`10` lớp giao thông BDD100K, chi phí NMS `0.00 ms`) kết hợp **`StandaloneByteTracker` thuần NumPy** (thuật toán Kuhn–Munkres chính xác $O(N^2 M)$, loại bỏ hoàn toàn phụ thuộc `scipy`).
  - **Giai đoạn 3 (`Dep + TTC`)**: `Depth Anything V2 Metric ViT-S` (`154 x 518` kèm dải cắt `Active Driving ROI Band` cho dashcam `16:9`), hiệu chuẩn tuyến tính theo LiDAR 64 tia (`20%` ROI inset), tính vận tốc tiếp cận và `TTC` bằng **`1D Adaptive Kalman` + `Optical Looming`**.
  - **Giai đoạn 2 (`Lan`)**: `UFLDv2 ResNet-18` neo lai (`{0, 1, 2, 3}` từ đường chân trời xuống nắp capo), làm mượt theo thời gian bằng `B-Spline + EMA` (giảm `71.4%` độ rung).
  - **Giai đoạn 4 (`Fus`)**: `ClothoidDepthVOEngine v5.1` kết hợp quang lưu KLT che mặt nạ vật thể động + độ sâu ước lượng vận tốc/tốc độ góc xe, dựng hành lang 5 làn Clothoid bậc 3 $x(s) = \frac{1}{2}k_0 s^2 + \frac{1}{6}\gamma s^3$, tổng hợp mép vỉa hè ảo `VL2` và tự cân chỉnh chân trời trực tuyến **`Auto-FOE`**.
- **Ngưỡng An Toàn ISO Kẹp Cứng & Kỷ Luật Cảnh Báo**:
  - **FCW (tham chiếu ISO 15623)**: `fcw_ttc_critical_s = 1.60 s` (kẹp biên `[0.80, 2.20] s`), `fcw_ttc_caution_s = 2.70 s` (kẹp biên `[1.80, 4.00] s`, cưỡng chế `critical <= caution - 0.20 s`).
  - **LDW (tham chiếu ISO 17361)**: `ldw_offset_thresh_m = 0.70 m` (`[0.35, 1.20] m`), `ldw_persist_time_s = 0.40 s` (`[0.10, 1.50] s`), tự chuyển `Standby` tại ngã tư thoáng mất vạch (`>= 12.0 m`).
  - **Khóa Đứng Yên & Bảo Vệ VRU**: Khóa độ trôi hành lang `0.000 px`, tự động ngắt âm báo khi `is_ego_stationary == True` và đảm bảo bất biến `vru_draw_over == 0`.
- **Trải Nghiệm Vận Hành**: Giao diện Dark Automotive PySide6 (`Desktop Split-View` & `Cockpit F11` cảm ứng), chuyển ngôn ngữ trực tiếp **`EN` / `VI`**, cột danh sách mục tiêu chuẩn ISO `8` dòng (`[EGO]` tách biệt `[OUT]`), kéo thả đường chân trời/nắp capo trực tiếp, ghi hộp đen pháp lý `5` tệp (`REC`) và phát trực tuyến `HTTP MJPEG` (`:8080`) khi chạy ngầm.

### Tóm Tắt Hiệu Năng Thực Nghiệm (21 Chuỗi KITTI Tracking / `8,008` Khung Hình, NVIDIA Tesla T4)

| Chỉ tiêu | Kết quả đo thực tế (`Tesla T4`) | Mục tiêu / Cổng nghiệm thu | Trạng thái |
| :--- | :---: | :---: | :---: |
| **Độ trễ AI Toàn trình (`Mean` / `P95`)** | `25.98 ms` (`38.50 FPS`) / `29.52 ms` | `<= 35.0 ms` (`>= 30 FPS`) | **ĐẠT** |
| **Bộ nhớ GPU Đỉnh (`Peak VRAM`)** | `1,738.88 MB` (`~1.70 GB`) | `< 2,048 MB` (`2.0 GB`) | **ĐẠT** |
| **Triệt tiêu Báo động giả Làn kế cận** | `98.73%` (`2,905 -> 37`) | Lọc hành lang Clothoid 3D | **ĐẠT** |
| **Kiểm định Động học 11 Cổng (`834f`)** | Trôi dừng `0.000 px`, trễ thoát cua `0`, VRU đè `0` | `UNIFIED MASTER ALL_PASS` | **ĐẠT** |
| **Bộ Kiểm thử Tự động Ứng dụng** | `28/28 pytest PASSED` (`AG-01..AG-12`) | `100%` đạt trên CI | **ĐẠT** |

---

## 2. Kiến Trúc Hệ Thống (5 Luồng Không Trễ Hàng Đợi)

Để loại bỏ hiện tượng tồn đọng hàng đợi FIFO làm trễ cảnh báo va chạm, `adas_app` tách biệt 5 luồng thực thi độc lập giao tiếp qua bộ đệm nguyên tử **`LatestFrameSlot` (`maxsize = 1`, khung mới nhất ghi đè khung cũ)** và bản ghi bất biến **`FrameRecord v1.0.0`**:

```text
[Camera USB UVC / MIPI CSI-2 / Video / Thư mục ảnh KITTI]
                        │
                        ▼
        (1) CameraGrabberThread ──► LatestFrameSlot (maxsize=1, Drop-Oldest)
                                                │
                                                ▼
  ADASConfigManager (YAML) ──► (2) PerceptionWorkerThread (1 -> 3 -> 2 -> 4 + Clothoid v5.1)
  [ConfigSnapshot không khóa]                   │
                                                ├──► (3) MainWindow (PySide6 Qt6 GUI, 60 Hz)
                                                ├──► (4) AudioAlertWorker (Âm báo ISO + Cooldown + Khóa dừng)
                                                ├──► (5) SessionRecorderWorker (Hộp đen 5 tệp + SHA-256)
                                                └──► [Tùy chọn] MJPEGStreamServer (Luồng HTTP :8080)
```

---

## 3. Công Nghệ Sử Dụng (Tech Stack) & Ma Trận Phần Cứng

| Tầng Kiến Trúc | Công nghệ & Thư viện Cốt lõi |
| :--- | :--- |
| **AI Nhận thức & Bám vết** | `YOLOv10s` (NMS-Free, 10 lớp), `Depth Anything V2 Metric ViT-S`, `UFLDv2 ResNet-18`, `StandaloneByteTracker` thuần NumPy, `ClothoidDepthVOEngine v5.1`, `OpenCV`, `NumPy` |
| **Tầng Tăng tốc Suy luận** | `ONNX Opset 17 (Mixed-FP16)`, `NVIDIA TensorRT` (bộ đệm `.engine`), `ONNX Runtime CUDA`, `ONNX Runtime DirectML` (DirectX 12), dự phòng `PyTorch FP16` / `ORT-CPU`, kiểm tra `mmap` zero-copy |
| **Giao diện, i18n & Giám sát** | `PySide6` (`Qt6`) Dark Automotive, đa ngôn ngữ JSON (`en.json`, `vi.json`), âm báo WAV chuẩn ISO, giám sát GPU/nhiệt độ `NVML` & `sysfs`, máy chủ `HTTP MJPEG` |
| **Cấu hình & Đóng gói** | `PyYAML` (cấu hình 6 khối ghi nguyên tử chống hỏng file), `PyInstaller` (`--onedir`), bộ cài PowerShell/Bash thông minh, dịch vụ Linux `systemd`, `pytest` (`28` ca kiểm thử) |

### Ma Trận Gói Triển Khai (`adas_app/deploy/`)

| Hồ sơ Đóng gói | Hệ điều hành & Phần cứng | Thứ tự Định tuyến Backend | Bộ cài & Tích hợp Hệ thống |
| :--- | :--- | :--- | :--- |
| **`win-dml`** | Windows 10/11 `x64` (Intel Iris Xe / AMD Radeon / GTX 950M) | `ORT-DirectML` (DirectX 12) -> `ORT-CPU` | `setup_windows.ps1` + `package_release.py --target win-dml` (`.exe` + `.zip`, không cần CUDA Toolkit) |
| **`win-rtx`** | Windows 10/11 `x64` (NVIDIA RTX, Compute Capability `>= 7.5`) | `TensorRT FP16` -> `ORT-CUDA` -> `ORT-CPU` | `requirements_win_nvidia.txt` + `package_release.py --target win-rtx` (bộ đệm `.engine` + NVML) |
| **`jetson-bundle`** | NVIDIA Jetson Orin Nano (`JetPack 5.x / 6.x`, `Linux aarch64`, `8 GB`) | `TensorRT FP16` (bảo vệ FP32 cho UFLDv2) -> `ORT-CUDA` | `setup_jetson.sh` (`--system-site-packages`) + `jetson_max_perf.sh` + `kltn-adas.service` (MIPI CSI-2 NVMM) |

---

## 4. Cấu Trúc Thư Mục Chi Tiết Tới Cấp Module

```text
adas_app/
├── main.py                                  # Điểm vào chính (PySide6 GUI, --cockpit, --headless, --diagnose-gpu)
├── README.md                                # Tài liệu chuẩn tiếng Anh
├── README_vn.md                             # Tài liệu tiếng Việt tương ứng (tệp hiện tại)
├── configs/
│   ├── adas_default_config.yaml             # Cấu hình mặc định 6 khối YAML (chuẩn KITTI P2)
│   └── profiles/
│       ├── kitti_p2_calibrated.yaml         # Hồ sơ chuẩn KITTI 1242x375
│       ├── usb_dashcam_1080p_sedan.yaml     # Hồ sơ Dashcam USB 16:9 1080p kèm Active Driving ROI Band
│       └── jetson_csi_720p_suv.yaml         # Hồ sơ Camera MIPI CSI-2 720p cho Jetson trên xe SUV
├── core/
│   ├── contracts.py                         # Hợp đồng bất biến FrameRecord v1.0.0, RawFramePacket, SourceConfig
│   ├── latest_frame_slot.py                 # Bộ đệm 1 khe không khóa chống trễ hàng đợi (maxsize=1)
│   ├── config_manager.py                    # Nạp nóng YAML 6 khối, kẹp biên an toàn ISO & lưu nguyên tử 300 ms
│   ├── perception_pipeline.py               # Bộ điều phối 1->3->2->4, DepthTTCExtractor & Kalman/Looming
│   ├── clothoid_depth_vo.py                 # Lõi ClothoidDepthVOEngine v5.1 (KLT VO che mặt nạ, VL2, Auto-FOE)
│   ├── corridor_geometry.py                 # Chiếu hành lang Clothoid 5 làn & lọc mục tiêu trong làn
│   └── adas_config_hud.py                   # Bộ vẽ HUD OpenCV (thảm hành lang, làn đường, cột mục tiêu 8 dòng)
├── inference/
│   ├── backend_router.py                    # UnifiedInferenceBackend (TRT -> ORT-CUDA -> DirectML -> CPU + Gates)
│   ├── trt_engine_builder.py                # Trình biên dịch TensorRT FP16 & quản lý cache .engine theo GPU
│   ├── onnx_exporter.py                     # Trình xuất ONNX Mixed-FP16 Opset 17 & kiểm tra mmap zero-copy
│   └── standalone_bytetrack.py              # ByteTrack thuần NumPy (Kuhn-Munkres O(N^2 M), không dùng scipy)
├── io/
│   ├── camera_grabber.py                    # Thu nhận USB UVC / Jetson CSI GStreamer / Video / Thư mục + tự kết nối lại
│   ├── audio_alert_worker.py                # Âm báo WAV ISO 15623/17361 bất đồng bộ + cooldown + khóa im lặng khi dừng
│   ├── session_recorder.py                  # Trình ghi hộp đen 5 tệp (MP4, JSONL, Meta, SHA-256)
│   └── hardware_monitor.py                  # Giám sát phần cứng NVML (Windows/RTX) & sysfs nhiệt độ (Jetson)
├── ui/
│   ├── main_window.py                       # Cửa sổ chính PySide6 Dark Automotive (Split-View & Cockpit F11)
│   ├── video_canvas_widget.py               # Khung hiển thị tương tác (kéo thả trực tiếp đường chân trời/capo)
│   ├── target_stack_tracker.py              # Bộ ổn định cột 8 mục tiêu ISO (chống nhảy hàng hysteresis & fade-out)
│   ├── engine_build_dialog.py               # Hộp thoại biên dịch TensorRT & chạy nóng Warmup x10
│   ├── theme.py                             # Bảng màu Dark Automotive QSS (#0B0F19 / #151B2B)
│   ├── i18n.py                              # Quản lý đa ngôn ngữ trực tuyến không cần khởi động lại
│   ├── locales/                             # en.json, vi.json
│   └── panels/                              # source_hw_panel.py, calibration_panel.py, hud_layers_panel.py, safety_iso_panel.py
├── web_headless/
│   └── mjpeg_server.py                      # Máy chủ HTTP MJPEG xem luồng HUD từ xa qua trình duyệt (:8080)
├── models/
│   ├── exported_onnx/                       # Chứa 3 tệp trọng số .onnx Mixed-FP16 + SHA256SUMS.txt
│   └── engine_cache/                        # Bộ nhớ đệm kế hoạch TensorRT .engine biên dịch riêng từng GPU
├── assets/sounds/                           # Tệp âm thanh cảnh báo chuẩn ISO (tự tổng hợp nếu chưa có)
├── recordings/                              # Thư mục lưu phiên hộp đen REC & nhật ký chẩn đoán GPU
├── docs/
│   ├── user_guide.md / user_guide.pdf       # Tài liệu Hướng dẫn Sử dụng đầy đủ (Tiếng Anh)
│   ├── user_guide_vn.md / user_guide_vn.pdf # Tài liệu Hướng dẫn Sử dụng đầy đủ (Tiếng Việt)
│   ├── HUONG_DAN_KIEM_TRA_GPU_GTX950M.md    # Hướng dẫn kiểm tra GPU DirectML trên laptop Optimus / GTX 950M
│   ├── render_ui_replay_video_guide.md      # Hướng dẫn xuất video demo 834 khung hình Desktop & Cockpit
│   └── media/                               # 7 ảnh chụp màn hình hướng dẫn (01_*.jpg .. 07_*.jpg)
├── deploy/
│   ├── setup_windows.ps1 / setup_jetson.sh  # Kịch bản cài đặt tự động nhận diện phần cứng
│   ├── build_windows_exe.ps1                # Kịch bản đóng gói .exe Windows bằng PyInstaller --onedir
│   ├── package_release.py / .ps1            # Trình đóng gói đa nền tảng (win-dml, win-rtx, jetson-bundle)
│   ├── jetson_max_perf.sh                   # Khóa chế độ công suất tối đa MAXN & xung nhịp tĩnh Jetson
│   ├── kltn-adas.service                    # Dịch vụ systemd tự khởi động cùng nguồn điện xe trên Jetson
│   └── requirements_*.txt                   # Danh sách thư viện tách biệt (win_igpu, win_nvidia, jetson)
└── tests/                                   # 7 tệp pytest (28 ca kiểm thử) xác thực AG-01..AG-12
    ├── test_contracts_and_yaml.py
    ├── test_latest_frame_slot.py
    ├── test_inference_m2.py
    ├── test_perception_pipeline_m3.py
    ├── test_io_m4.py
    ├── test_ui_m5.py
    └── test_app_headless_smoke.py
```

---

## 5. Yêu Cầu Môi Trường & Bộ 3 Trọng Số ONNX Di Động

### Yêu Cầu Hệ Thống
- **Python**: `3.10` hoặc `3.11` (`x64` trên Windows, `aarch64` trên Jetson).
- **Bộ nhớ**: `>= 8 GB` RAM hệ thống (`>= 2.0 GB` VRAM / bộ nhớ dùng chung trống khi chạy trực tiếp).
- **Hệ điều hành / Driver**: Windows 10/11 (DirectX 12 cho `win-dml`; Driver NVIDIA + CUDA 12.x cho `win-rtx`) hoặc NVIDIA JetPack `5.x / 6.x` trên Jetson Orin Nano.

### Bộ 3 Tệp `.onnx` Bắt Buộc (`adas_app/models/exported_onnx/`)
Đặt đủ 3 tệp trọng số `.onnx` Mixed-FP16 (cùng `SHA256SUMS.txt`) vào `adas_app/models/exported_onnx/` trước khi khởi chạy suy luận trực tiếp:
1. `yolov10s_custom_640.onnx` — One-to-One NMS-Free `[1, 300, 6]` (10 lớp giao thông BDD100K).
2. `depth_anything_v2_vits_154x518.onnx` — Metric Outdoor ViT-S `[1, 3, 154, 518]` (tương thích `Active Driving ROI Band`).
3. `ufldv2_culane_r18_320x1600.onnx` — Hybrid-Anchor ResNet-18 `[1, 3, 320, 1600]` (tự động bảo vệ FP32 cho `RefineNet` trên Jetson TRT).

---

## 6. Hướng Dẫn Cài Đặt, Khởi Chạy & Tham Số CLI

### 6.1. Windows 10/11 (`x64`)
Mở PowerShell tại thư mục gốc dự án (`/KLTN-ADAS/`) và chạy bộ cài tự nhận diện phần cứng:

```powershell
powershell -ExecutionPolicy Bypass -File .\adas_app\deploy\setup_windows.ps1
```
- **Máy có GPU NVIDIA RTX (`Compute Capability >= 7.5`)**: Tự động cài `requirements_win_nvidia.txt` (`onnxruntime-gpu` CUDA/TensorRT).
- **Máy có GPU đời cũ (`GTX 950M`) hoặc Intel Iris Xe / AMD Radeon**: Tự động cài `requirements_win_igpu.txt` (`onnxruntime-directml` qua DirectX 12 + dự phòng CPU, không cần cài CUDA Toolkit).

Các lệnh khởi chạy chính:
```powershell
# 1. Giao diện kỹ thuật Desktop Split-View (1440 x 840)
.\adas_app\.venv\Scripts\python.exe -m adas_app.main

# 2. Chế độ buồng lái toàn màn hình (In-Vehicle Cockpit)
.\adas_app\.venv\Scripts\python.exe -m adas_app.main --cockpit

# 3. Chạy dòng lệnh không giao diện (--headless) xuất video HUD & JSONL
.\adas_app\.venv\Scripts\python.exe -m adas_app.main --headless --source <thu_muc_anh_hoac_video> --hud-preset ADAS_STANDARD --out-mp4 .\adas_app\recordings\demo_hud.mp4

# 4. Chẩn đoán GPU DirectML / CUDA & kiểm tra khởi tạo 3 mô hình
.\adas_app\.venv\Scripts\python.exe -m adas_app.main --diagnose-gpu
```

### 6.2. NVIDIA Jetson Orin Nano (`JetPack 5.x / 6.x — aarch64`)

> **Nguyên tắc bắt buộc trên Jetson**: Tuyệt đối không chạy `pip install opencv-python` trên ARM64 vì gói PyPI sẽ ghi đè bản OpenCV biên dịch sẵn `GStreamer + NVMM` của NVIDIA JetPack. Luôn dùng kịch bản `setup_jetson.sh` (`--system-site-packages`).

```bash
# 1. Tạo môi trường ảo kế thừa tensorrt và cv2 (GStreamer) của hệ thống
bash ./adas_app/deploy/setup_jetson.sh

# 2. Khóa công suất tối đa (MAXN) & xung nhịp tĩnh trước khi chạy trên xe
sudo ./adas_app/deploy/jetson_max_perf.sh

# 3. Chạy chế độ buồng lái cảm ứng 7 inch với hồ sơ Camera MIPI CSI-2 720p
./adas_app/.venv/bin/python3 -m adas_app.main --cockpit --config ./adas_app/configs/profiles/jetson_csi_720p_suv.yaml

# 4. Hoặc chạy ngầm không màn hình, xem HUD trực tiếp qua Wi-Fi tại http://<ip-jetson>:8080/
./adas_app/.venv/bin/python3 -m adas_app.main --headless --config ./adas_app/configs/profiles/jetson_csi_720p_suv.yaml --source csi://0 --mjpeg-host 0.0.0.0 --mjpeg-port 8080
```
Để tự động khởi chạy cùng nguồn điện xe, sao chép `./adas_app/deploy/kltn-adas.service` vào `/etc/systemd/system/` và chạy `sudo systemctl enable --now kltn-adas.service`.

### 6.3. Bảng Tham Chiếu Đầy Đủ Tham Số CLI (`adas_app.main`)

| Cờ tham số | Mặc định | Mô tả chức năng |
| :--- | :---: | :--- |
| `--config <path>` | `configs/adas_default_config.yaml` | Đường dẫn tới tệp cấu hình YAML 6 khối |
| `--cockpit` | `False` | Mở trực tiếp giao diện ở chế độ toàn màn hình `Cockpit` (`F11`) |
| `--hud-preset <mode>` | `""` | Ghi đè cấu hình lớp HUD khi khởi động (`DRIVER_MINIMAL`, `ADAS_STANDARD`, `ENGINEERING_FULL`, `CUSTOM`) |
| `--headless` | `False` | Chạy không mở giao diện Qt (bắt buộc kèm `--source` hoặc `--verify-kitti-replay`) |
| `--source <input>` | `""` | Thư mục ảnh, tệp video, chỉ số USB (`0`), hoặc camera CSI (`csi://0`) |
| `--out-jsonl <path>` | `recordings/pipeline_replay_frames.jsonl` | Tệp xuất dữ liệu đo chuẩn `FrameRecord v1.0.0` JSONL |
| `--out-mp4 <path>` | `""` | Tùy chọn đường dẫn xuất video MP4 đã vẽ HUD |
| `--mjpeg-host` / `--mjpeg-port` | `127.0.0.1` / `0` | Địa chỉ lắng nghe (`0.0.0.0` cho mạng LAN) và cổng (`8080`) cho luồng MJPEG |
| `--warmup <N>` | `-1` (theo YAML) | Ghi đè số vòng chạy nóng khởi động (`10` mặc định trong YAML) |
| `--diagnose-gpu` / `--diag-out` | `False` | Kiểm tra DXGI/CUDA/DirectML, chạy thử 1 khung hình và ghi `gpu_init_diagnostic.log` |
| `--verify-kitti-replay` | `False` | Chạy kiểm định lõi hợp nhất trên đủ 834 khung hình KITTI (`--ref-jsonl`, `--depth-npz`, `--kitti-root`) |

---

## 7. Đóng Gói Bản Phát Hành Đa Nền Tảng (`adas_app/deploy/package_release.py`)

```powershell
# Mở menu tương tác chọn phiên bản (1: win-dml, 2: win-rtx, 3: jetson-bundle)
python .\adas_app\deploy\package_release.py

# Hoặc truyền cờ mục tiêu trực tiếp:
python .\adas_app\deploy\package_release.py --target win-dml        # Windows x64 DirectML (.exe + .zip)
python .\adas_app\deploy\package_release.py --target win-rtx        # Windows x64 CUDA/TensorRT (.exe + .zip)
python .\adas_app\deploy\package_release.py --target jetson-bundle  # Linux aarch64 Jetson (.tar.gz)
```
Bản đóng gói xuất vào `adas_app/releases/`, giữ nguyên các thư mục `configs/`, `docs/`, `models/exported_onnx/`, `models/engine_cache/` và `recordings/` bên ngoài cạnh tệp `KLTN_ADAS.exe` (kèm kịch bản `Create_Desktop_Shortcuts.ps1`).

---

## 8. Cấu Hình YAML 6 Khối, Hộp Đen 5 Tệp & Phím Tắt Vận Hành

### Cấu Trúc 6 Khối YAML (`adas_default_config.yaml`)
1. `camera_hardware`: Độ phân giải (`img_w`, `img_h`), `fps_nominal`, nội tham số camera (`f_u_px`, `f_v_px`, `c_u_px`, `c_v_px`, `dist_coeffs`).
2. `mounting_extrinsics`: Độ cao lắp đặt `h_cam_m`, đường chân trời `horizon_y_px`, `sky_cutoff_y_px`, `hood_cutoff_y_px`, `auto_calibrate_horizon` và hệ số hiệu chuẩn LiDAR (`lidar_alpha`, `lidar_beta`).
3. `vehicle_kinematics`: Bề rộng xe `vehicle_width_m`, dải bề rộng làn hợp lệ (`2.2–3.75 m`), `min_turn_radius_m`, `max_accel_mps2` (`6.0 m/s²`).
4. `safety_iso_thresholds`: Ngưỡng kẹp cứng FCW (`fcw_ttc_caution_s`, `fcw_ttc_critical_s`), LDW (`ldw_offset_thresh_m`, `ldw_persist_time_s`), `track_ttl_seconds`, `curb_elevation_thresh_m`, `intersection_width_thresh_m`.
5. `hud_display`: Ngôn ngữ (`en`/`vi`), `preset_mode`, công tắc độc lập `[EGO]`/`[OUT]`/`L1`/`L2`/`VL2`, chế độ sắp xếp/hysteresis cột 8 mục tiêu và công tắc âm báo.
6. `inference_acceleration`: Thứ tự `backend_priority`, `precision_mode` (`fp16_mixed`), `trt_workspace_mb`, `warmup_iterations` (`10`), `depth_top_crop_y_px`, `strict_depth_parity_check` (`MAE <= 0.04 m`) và `enable_speed_gate`.

### Định Dạng Hộp Đen 5 Tệp (`REC` -> `recordings/session_<timestamp>/`)
Khi nhấn `R` (hoặc nút `REC`), hệ thống ghi đồng bộ bất đồng bộ 5 tệp:
- `video.mp4` (video đã gắn HUD), `frames.jsonl` (dữ liệu từng khung chuẩn `FrameRecord v1.0.0`), `events.jsonl` (nhật ký chuyển trạng thái FCW/LDW), `session_meta.json` (cấu hình & thông tin phần cứng phiên chạy) và `SHA256SUMS.txt` (mã băm kiểm toàn vẹn dữ liệu).

### Bảng Phím Tắt Vận Hành Nhanh

| Phím | Chức năng |
| :---: | :--- |
| `Space` | Tạm dừng / Tiếp tục (`PAUSED` cho phép bật/tắt thử các lớp HUD ngay trên khung hình tĩnh) |
| `F11` / `Esc` | Bật / Thoát chế độ toàn màn hình `In-Vehicle Cockpit` |
| `Tab` | Thu gọn / Mở rộng thanh điều khiển bên phải (`Sidebar`) |
| `1`, `2`, `3`, `4` | Chuyển nhanh 4 Preset HUD (`Tối giản`, `Tiêu chuẩn`, `Kỹ thuật`, `Tùy biến`) |
| `E` / `O` / `T` | Bật/tắt độc lập mục tiêu `Trong làn [EGO]`, `Ngoài làn [OUT]` và `Cột 8 mục tiêu ISO` |
| `C` | Kích hoạt tự cân chỉnh đường chân trời trực tuyến `Auto-FOE` |
| `R` | Bắt đầu / Dừng ghi hộp đen 5 tệp (`REC`) |
| `M` | Tắt / Bật âm báo nguy hiểm ISO (`Mute`) |
| `S` | Chụp nhanh khung hình HUD hiện tại kèm thông số vào `recordings/` |

---

## 9. Kiểm Thử Tự Động & Kiểm Toán Chất Lượng

Từ thư mục gốc dự án (`/KLTN-ADAS/`), chạy đủ 28 ca kiểm thử `pytest` (`AG-01..AG-12`) và trình kiểm toán tĩnh:

```powershell
# 1. Chạy trọn bộ 28 bài kiểm thử đơn vị, tích hợp, UI và headless
python -m pytest adas_app/tests/ -v

# 2. Chạy kiểm toán quy tắc liêm chính khoa học (bắt buộc thoát mã 0 — PASS)
python scripts/audit_adas_rules.py
```

---

## 10. Xử Lý Sự Cố Thường Gặp & Tuyên Bố Giới Hạn An Toàn

- **Thiếu trọng số `.onnx` khi khởi chạy**: Kiểm tra đủ 3 tệp ở Mục 5 trong `adas_app/models/exported_onnx/`.
- **Laptop NVIDIA Optimus tự chọn nhầm card tích hợp iGPU**: Chạy `python -m adas_app.main --diagnose-gpu` và làm theo hướng dẫn tại [`docs/HUONG_DAN_KIEM_TRA_GPU_GTX950M.md`](docs/HUONG_DAN_KIEM_TRA_GPU_GTX950M.md).
- **Mất kết nối camera USB/CSI đột ngột**: `CameraGrabberThread` tự động chuyển sang trạng thái `CAMERA_RECONNECTING`, ngắt âm báo giả và thử kết nối lại liên tục mà không làm treo ứng dụng.
- **Tuyên bố Giới hạn An toàn (SAE Level-0 — Advisory Only)**: `adas_app` chỉ đóng vai trò hệ thống hỗ trợ cảnh báo bằng hình ảnh và âm thanh, **không** can thiệp điều khiển phanh hay vô-lăng qua CAN-bus. Người lái chịu toàn bộ trách nhiệm pháp lý và vận hành an toàn phương tiện trong mọi tình huống.
