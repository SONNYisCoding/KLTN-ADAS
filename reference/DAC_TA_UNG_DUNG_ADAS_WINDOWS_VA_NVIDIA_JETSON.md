# Đặc Tả Kỹ Thuật Chi Tiết Ứng Dụng ADAS Thời Gian Thực Đa Nền Tảng Trên Windows & NVIDIA Jetson (`KLTN-ADAS Live Application Specification v1.0`)

> **Mục đích tài liệu**: Cung cấp bản thiết kế kỹ thuật chi tiết, đầy đủ hợp đồng dữ liệu Đầu vào/Đầu ra, cấu trúc thư mục, kiến trúc đa luồng, giao thức cập nhật nóng `.yaml`, bố cục giao diện (Wireframe Layout) và trình tự xây dựng từng mô-đun để bất kỳ tác tử lập trình nào (Gemini, Claude, GPT) cũng có thể triển khai chính xác ứng dụng ADAS trên **Windows 10/11 (`x64`)** và **NVIDIA Jetson (`Linux aarch64`)** mà không phát sinh suy đoán hay lệch chuẩn với lõi nghiên cứu.  
> **Tài liệu nền tảng bắt buộc tham chiếu đồng bộ**:
> - Đặc tả tăng tốc suy luận `ONNX + TensorRT / ORT` (`<= 35 ms`): `/KLTN-ADAS/reference/DAC_TA_KIEN_TRUC_TANG_TOC_ONNX_TENSORRT_DA_NEN_TANG.md`
> - Phân tích kiến trúc `.yaml`, tự cân chỉnh `FOE` & `HUD` 4 chế độ: `/KLTN-ADAS/reference/KIEN_TRUC_TICH_HOP_CLOTHOID_V5_YAML_CALIB_HUD_APP_ADAS.md`
> - Mô-đun cấu hình, cân chỉnh `FOE` & vẽ `HUD` dùng chung: `/KLTN-ADAS/scripts/adas_config_hud.py`
> - Mô-đun động học góc cua `Clothoid Depth 3D VO v5.1`: `/KLTN-ADAS/scripts/clothoid_depth_vo.py`
> - Tệp cấu hình mặc định: `/KLTN-ADAS/configs/adas_default_config.yaml`

---

## 1. Tổng Quan Hệ Thống, Nền Tảng Mục Tiêu & 5 Bất Biến Kiến Trúc

### 1.1. Phạm Vi Vận Hành & Đối Tượng Phần Cứng

Ứng dụng **KLTN-ADAS Live Application** là phần mềm nhận thức và cảnh báo an toàn giao thông thời gian thực chỉ dựa trên một camera đơn mục (**Only-Vision Real-Time ADAS**), vận hành đồng nhất trên 2 nhóm nền tảng phần cứng và 4 loại nguồn hình ảnh:

| Hạng Mục | Nền Tảng 1: Máy Tính Cá Nhân / Laptop (`Windows 10/11 x64`) | Nền Tảng 2: Máy Tính Nhúng Trên Xe (`NVIDIA Jetson aarch64`) |
| :--- | :--- | :--- |
| **Thiết bị tiêu biểu** | PC / Laptop có GPU NVIDIA RTX 20/30/40 series, hoặc Laptop văn phòng chỉ có iGPU Intel Iris Xe / AMD Radeon | Jetson Orin Nano (`8 GB`), Jetson Orin NX (`8/16 GB`), Jetson AGX Orin (`JetPack 5.1+ / 6.x`) |
| **Hậu cần suy luận ưu tiên** | `TensorRT Engine` / `ONNX Runtime CUDA` (máy có RTX) hoặc `ONNX Runtime DirectML` (máy chỉ có iGPU) | `TensorRT Native FP16 Mixed-Precision` (tận dụng TensorRT cài sẵn trong JetPack) |
| **Giao diện thu nhận Camera** | `OpenCV CAP_DSHOW` / `CAP_MSMF` (`USB UVC Webcam / Dashcam Capture Card`) | Chuỗi phần cứng `GStreamer` (`nvarguscamerasrc` cho CSI MIPI hoặc `v4l2src + nvv4l2decoder` cho USB MJPEG) |
| **Chế độ hiển thị hỗ trợ** | Cửa sổ kỹ thuật `Desktop Split-View` (`1280x720+`) & Toàn màn hình `Cockpit Mode` | Toàn màn hình cảm ứng `In-Vehicle Cockpit` (`1024x600` / `1280x720`) & Chế độ ngầm `Headless MJPEG/WebSocket` |
| **Ngân sách độ trễ & RAM** | AI E2E `<= 20 ms` (RTX) / `<= 45 ms` (iGPU); UI Render `<= 2.5 ms`; RAM `< 1.8 GB` | AI E2E `<= 33.3 ms` (`>= 30 FPS`); UI Render `<= 3.0 ms`; Tổng bộ nhớ chung CPU+GPU `< 2.2 GB` |

**Bốn chế độ nguồn đầu vào (`Input Modes`) được hỗ trợ thống nhất trong cùng một giao diện**:
1. **`USB_CAMERA`**: Camera USB / UVC kết nối trực tiếp (ví dụ chỉ số thiết bị `0, 1, 2`).
2. **`CSI_CAMERA`**: Camera MIPI CSI gắn trên bo mạch NVIDIA Jetson (`sensor-id=0`).
3. **`VIDEO_FILE`**: Tệp video hành trình quay sẵn (`.mp4`, `.avi`, `.mkv`, `.mov`) chạy theo nhịp FPS thực hoặc chạy tối đa tốc độ phần cứng.
4. **`IMAGE_SEQUENCE`**: Thư mục chuỗi ảnh đánh số thứ tự (ví dụ `/KLTN-ADAS/datasets/canonical/KITTI/Tracking/0001`) kèm tệp `timestamps.txt` tùy chọn để kiểm chứng đối chiếu trực tiếp với môi trường nghiên cứu.

### 1.2. Năm Bất Biến Kỹ Thuật Bắt Buộc Khi Xây Dựng App

1. **Tái sử dụng đơn nhất lõi toán học (Single Shared Core — Zero Code Duplication)**: Không viết lại bản sao rút gọn của thuật toán Clothoid, lọc vạch 3D, `Virtual_Lane_2`, Kalman `2x2` hay `ConfigurableHUDRenderer` bên trong thư mục giao diện. Toàn bộ logic toán học phải được nạp từ cùng một gói lõi dùng chung cho cả kiểm chuẩn ngoại tuyến và ứng dụng thời gian thực.
2. **Cách ly tuyệt đối luồng Giao diện khỏi luồng Suy luận GPU (`Zero-Queue-Lag Isolation`)**: Luồng GUI (`PySide6` Main Event Loop) không bao giờ gọi trực tiếp mô hình AI hay `cv2.VideoCapture.read()`. Mọi trao đổi khung hình đi qua khe nhớ nguyên tử 1 phần tử (`LatestFrameSlot`, chính sách `Drop-Oldest`) để không tích lũy độ trễ bộ đệm.
3. **Đồng bộ hai chiều nguyên tử với `adas_config.yaml`**: Mọi thay đổi trên bảng điều khiển (thanh trượt chân trời, nắp capo, công tắc lớp HUD, ngưỡng TTC) đều cập nhật trực tiếp vào cấu trúc cấu hình đang chạy và ghi bền vững xuống tệp `.yaml` thông qua tệp tạm `.yaml.tmp` đổi tên nguyên tử (`Path.replace`).
4. **Hợp đồng dữ liệu đầu ra đồng nhất chuẩn `FrameRecord v1.0.0`**: Dữ liệu nhận thức sinh ra ở mỗi khung hình trên App có cùng cấu trúc từ điển với `pipeline_replay_frames.jsonl`, cho phép dùng trực tiếp `/KLTN-ADAS/scripts/offline_replay_benchmark.py` để kiểm toán chất lượng bất kỳ phiên chạy nào của App.
5. **An toàn vận hành liên tục đường dài (`>= 8 giờ`)**: Thu hồi tự động các `track_id` vắng mặt quá `track_ttl_seconds = 3.0 s`; tự động kết nối lại camera khi mất tín hiệu tạm thời mà không làm sập tiến trình; khóa tắt còi cảnh báo khi xe đang dừng tĩnh (`is_ego_stationary == True`).

---

## 2. Cấu Trúc Cây Thư Mục Chuẩn Của Ứng Dụng (`Directory Structure`)

Toàn bộ mã nguồn, cấu hình, mô hình và dữ liệu chạy ứng dụng được đóng gói **tự chủ 100% (self-contained project root)** trong thư mục `/KLTN-ADAS/adas_app/`, hoàn toàn độc lập với phần nghiên cứu và thực nghiệm trên Notebook Kaggle. Khi chuyển sang máy Windows RTX hoặc NVIDIA Jetson Orin Nano, chỉ cần sao chép duy nhất thư mục `/KLTN-ADAS/adas_app/`. Các script nghiên cứu trong `/KLTN-ADAS/scripts/` gọi lại lõi toán học qua 2 cầu nối siêu mỏng (`clothoid_depth_vo.py`, `adas_config_hud.py`) để bảo toàn tuyệt đối **Bất biến 1 (Zero Code Duplication)**:

```text
/KLTN-ADAS/
├── scripts/                                  # Script nghiên cứu & đối chứng học thuật (Notebook / Offline)
│   ├── clothoid_depth_vo.py                  # Cầu nối siêu mỏng (re-export shim) -> adas_app.core.clothoid_depth_vo
│   ├── adas_config_hud.py                    # Cầu nối siêu mỏng (re-export shim) -> adas_app.core.adas_config_hud
│   └── offline_replay_benchmark.py           # Bộ kiểm chuẩn đối chiếu 834 khung KITTI
│
└── adas_app/                                 # THƯ MỤC GỐC DỰ ÁN ỨNG DỤNG TỰ CHỦ 100% (WINDOWS & JETSON)
    ├── .gitignore                            # Bỏ qua *.onnx, *.engine, recordings/*, __pycache__/
    ├── __init__.py                           # APP_ROOT, CONFIGS_DIR, MODELS_DIR, RECORDINGS_DIR (không phụ thuộc ../scripts)
    ├── main.py                               # Điểm vào chính (hỗ trợ cả GUI mode & --headless CLI mode)
    │
    ├── configs/                              # Cấu hình ứng dụng nội bộ (tự chủ hoàn toàn)
    │   ├── adas_default_config.yaml          # Cấu hình mặc định chuẩn 6 khối (KITTI P2)
    │   └── profiles/                         # Hồ sơ cấu hình mẫu cho từng loại xe / camera
    │       ├── kitti_p2_calibrated.yaml      # Chuẩn đối chứng học thuật 1242x375 @ 10Hz
    │       ├── usb_dashcam_1080p_sedan.yaml  # Camera USB 1920x1080 (h_cam=1.28m, hood_y=880)
    │       └── jetson_csi_720p_suv.yaml      # Camera CSI Jetson 1280x720 (h_cam=1.68m, hood_y=590)
    │
    ├── models/                               # Trọng số & bộ nhớ đệm biên dịch theo GPU đích
    │   ├── exported_onnx/                    # Bộ 3 tệp .onnx Mixed-FP16 di động từ v5.4 (gitignored, giữ .gitkeep)
    │   │   ├── yolov10s_custom_640.onnx
    │   │   ├── depth_anything_v2_vits_154x518.onnx
    │   │   └── ufldv2_culane_r18_320x1600.onnx
    │   └── engine_cache/                     # Thư mục tự sinh tệp .engine đặc thù theo GPU máy đích (gitignored)
    │
    ├── recordings/                           # Thư mục lưu phiên hộp đen khi bật nút REC (gitignored)
    │
    ├── core/                                 # Tầng dữ liệu, cấu hình nóng & lõi toán học bản gốc (Single Source of Truth)
    │   ├── __init__.py
    │   ├── clothoid_depth_vo.py              # Động cơ Clothoid 3 tầng v5.1 (bản gốc duy nhất)
    │   ├── adas_config_hud.py                # Quản lý YAML, OnlineCameraCalibrator & ConfigurableHUDRenderer (bản gốc duy nhất)
    │   ├── contracts.py                      # Dataclasses: SourceConfig, RawFramePacket, FramePerceptionResult...
    │   ├── config_manager.py                 # Quản lý đọc/ghi YAML 6 khối, Snapshot nguyên tử & Debounce save
    │   ├── latest_frame_slot.py              # Bộ đệm nguyên tử 1 khe (Drop-Oldest) không nghẽn luồng
    │   └── perception_pipeline.py            # Hợp nhất Det + Depth/TTC + Lane + Clothoid v5.1 + FOE Calib
    │
    ├── inference/                            # Tầng tăng tốc suy luận đa hậu cần (theo Đặc tả ONNX/TRT)
    │   ├── __init__.py
    │   ├── onnx_exporter.py                  # Công cụ xuất PyTorch -> ONNX Opset 17 & kiểm tra Parity
    │   ├── backend_router.py                 # UnifiedInferenceBackend (TRT -> ORT-CUDA -> DirectML -> PyTorch)
    │   ├── trt_engine_builder.py             # Biên dịch .onnx -> .engine Mixed-Precision & quản lý khóa tên SM
    │   └── standalone_bytetrack.py           # ByteTrack Pareto 0.30 thuần NumPy (loại bỏ phụ thuộc ultralytics)
    │
    ├── io/                                   # Tầng vào/ra phần cứng, âm thanh & hộp đen
    │   ├── __init__.py
    │   ├── camera_grabber.py                 # Luồng đọc USB (DSHOW/MSMF), CSI (GStreamer), Video, Image Folder
    │   ├── audio_alert_worker.py             # Bộ phát âm báo ISO 15623 / 17361 không chặn luồng + tự sinh WAV
    │   ├── session_recorder.py               # Luồng ghi bất đồng bộ MP4 + telemetry.jsonl + manifest
    │   └── hardware_monitor.py               # Đọc mức dùng VRAM, xung nhịp & nhiệt độ GPU (NVML / Jetson sysfs)
    │
    ├── ui/                                   # Tầng giao diện người dùng PySide6 (Qt6)
    │   ├── __init__.py
    │   ├── theme.py                          # Bảng màu Dark Automotive QSS chống chói mắt ban đêm
    │   ├── engine_build_dialog.py            # Hộp thoại biên dịch TensorRT & Warmup 10 vòng lúc khởi động
    │   ├── target_stack_tracker.py           # Quản lý cột danh sách mục tiêu 8 dòng (ghim Lead EGO, Biến mất->Gần->Xa, nền màu ISO)
    │   ├── video_canvas_widget.py            # Khung hiển thị video tốc độ cao + kéo thả thanh chuẩn trực quan
    │   ├── main_window.py                    # Cửa sổ chính (Top Bar + Video Canvas + Collapsible Sidebar + Cockpit)
    │   └── panels/                           # 4 Tab điều khiển chuyên biệt trong Sidebar phải
    │       ├── __init__.py
    │       ├── source_hw_panel.py            # Tab 1: Nguồn hình ảnh, Hậu cần GPU & Biểu đồ độ trễ
    │       ├── calibration_panel.py          # Tab 2: Tự cân chỉnh FOE & Thanh trượt Horizon / Hood / Xe
    │       ├── hud_layers_panel.py           # Tab 3: 4 Preset & Công tắc độc lập Trong làn / Ngoài làn / Cột mục tiêu
    │       └── safety_iso_panel.py           # Tab 4: Tinh chỉnh ngưỡng TTC / LDW có giới hạn an toàn
    │
    ├── web_headless/                         # Tùy chọn chạy ngầm trên Jetson không màn hình
    │   ├── __init__.py
    │   └── mjpeg_server.py                   # Máy chủ nhẹ FastAPI/HTTP phát luồng MJPEG + trạng thái JSON
    │
    ├── assets/
    │   └── sounds/                           # Chứa fcw_critical.wav, fcw_caution.wav, ldw_beep.wav (tự tạo nếu thiếu)
    │
    ├── deploy/                               # Kịch bản đóng gói & triển khai thực tế
    │   ├── setup_windows.ps1                 # Tự nhận diện GPU Windows (RTX vs GTX/iGPU) & cài đặt hậu cần tối ưu
    │   ├── requirements_win_nvidia.txt
    │   ├── requirements_win_igpu.txt
    │   ├── requirements_jetson.txt
    │   ├── build_windows_exe.ps1             # Đóng gói PyInstaller --onedir trên Windows
    │   ├── jetson_max_perf.sh                # Thiết lập nvpmodel & jetson_clocks trên Jetson
    │   └── kltn-adas.service                 # Cấu hình systemd tự chạy khi cấp nguồn trên xe (Jetson)
    │
    └── tests/
        ├── test_contracts_and_yaml.py
        ├── test_latest_frame_slot.py
        └── test_app_headless_smoke.py        # Kiểm thử tự động đầu-cuối không cần màn hình
```

---

## 3. Kiến Trúc Đa Luồng Thời Gian Thực & Máy Trạng Thái Vận Hành

### 3.1. Sơ Đồ Luồng Dữ Liệu Bất Đồng Bộ Không Trễ Bộ Đệm (`Zero-Queue-Lag Architecture`)

```mermaid
flowchart LR
    subgraph T1 ["Luồng 1: CameraGrabberThread (I/O Tốc độ cao)"]
        Cam["USB UVC / Jetson CSI /<br/>MP4 File / KITTI Dir"] --> Dec["Giải mã khung BGR +<br/>Đóng dấu t_capture"]
    end

    Slot1[["LatestFrameSlot (maxsize=1)<br/>Chính sách: Drop-Oldest"]]

    subgraph T2 ["Luồng 2: PerceptionWorkerThread (1 CUDA Stream + CPU Overlap)"]
        Snap["Đọc ConfigSnapshot<br/>nguyên tử (<0.01ms)"]
        Up["Tải ảnh lên GPU 1 lần +<br/>Cắt Active Driving ROI"]
        Det["Engine YOLOv10s (GPU)"]
        Par["GPU: Depth ViT-S + UFLDv2<br/>|| CPU: StandaloneByteTrack"]
        Fus["Clothoid 3D VO + Hệ 5 Làn v5.1<br/>+ Strict Gating + FOE Calib"]
        Snap --> Up --> Det --> Par --> Fus
    end

    Slot2[["LatestResultSlot (maxsize=1)<br/>+ Hàng đợi Ghi Hộp đen"]]

    subgraph T3 ["Luồng 3: PySide6 Main GUI Thread (30-60 Hz)"]
        HUD["ConfigurableHUDRenderer<br/>(Vẽ lớp phủ < 2.0ms)"]
        Canvas["VideoCanvasWidget<br/>(Hiển thị QImage)"]
        Panels["4 Bảng Điều Khiển<br/>(Đọc/Ghi YAML Debounce)"]
        HUD --> Canvas
    end

    subgraph T4 ["Luồng 4 & 5: Tác Vụ Phụ Trợ Không Chặn"]
        Aud["AudioAlertWorker<br/>(Còi báo ISO có Cooldown)"]
        Rec["SessionRecorderWorker<br/>(Ghi MP4 + JSONL + CSV)"]
    end

    Dec -- "Ghi đè nguyên tử" --> Slot1
    Slot1 -- "Lấy khung mới nhất" --> Snap
    Fus -- "Xuất FramePerceptionResult" --> Slot2
    Slot2 -- "Qt Signal / Timer" --> HUD
    Slot2 -- "Sự kiện cảnh báo" --> Aud
    Slot2 -- "Khi bật REC" --> Rec
    Panels -- "Cập nhật nóng" --> Snap
```

### 3.2. Máy Trạng Thái Vòng Đời Ứng Dụng (`Application Lifecycle FSM`)

```mermaid
stateDiagram-v2
    [*] --> BOOT_CHECK
    BOOT_CHECK --> ENGINE_BUILD_WARMUP : Nạp YAML & Kiểm tra 3 tệp .onnx hợp lệ
    ENGINE_BUILD_WARMUP --> IDLE_READY : Có sẵn hoặc biên dịch xong .engine + Parity Đạt + Warmup 10 vòng
    IDLE_READY --> RUNNING_LIVE : Bấm START với Camera USB / CSI
    IDLE_READY --> RUNNING_REPLAY : Bấm START với Tệp Video / Thư mục ảnh
    RUNNING_LIVE --> CALIBRATING_FOE : Bật chế độ Tự cân chỉnh FOE
    CALIBRATING_FOE --> RUNNING_LIVE : Hội tụ 100% & Lưu horizon_y_px vào .yaml
    RUNNING_LIVE --> CAMERA_RECONNECTING : Mất tín hiệu Camera quá 500ms
    CAMERA_RECONNECTING --> RUNNING_LIVE : Kết nối lại thành công (chu kỳ thử 1.0s)
    CAMERA_RECONNECTING --> IDLE_READY : Người dùng bấm STOP
    RUNNING_REPLAY --> PAUSED : Bấm PAUSE (Phím Space)
    PAUSED --> RUNNING_REPLAY : Bấm RESUME (Phím Space)
    RUNNING_REPLAY --> IDLE_READY : Hết tệp Video (khi loop=false) hoặc bấm STOP
    RUNNING_LIVE --> IDLE_READY : Bấm STOP
    IDLE_READY --> ENGINE_BUILD_WARMUP : Đổi Backend suy luận hoặc đổi kích thước ROI gốc
    IDLE_READY --> GRACEFUL_SHUTDOWN : Đóng cửa sổ ứng dụng
    GRACEFUL_SHUTDOWN --> [*]
```

**Quy định xử lý ngoại lệ bắt buộc trong các trạng thái**:
- Ở trạng thái `CAMERA_RECONNECTING`: Giữ nguyên khung hình cuối cùng trên màn hình nhưng phủ dải cảnh báo màu cam `MẤT TÍN HIỆU CAMERA — ĐANG KẾT NỐI LẠI...`, lập tức tắt còi cảnh báo âm thanh và thử mở lại thiết bị mỗi `1.0 giây` mà không làm sập cửa sổ chính.
- Ở trạng thái `PAUSE`: Chỉ áp dụng cho `VIDEO_FILE` và `IMAGE_SEQUENCE`; khi đang tạm dừng mà người dùng bật/tắt công tắc lớp HUD trên Tab 3, `ConfigurableHUDRenderer` vẽ lại ngay trên khung hình đang dừng để người dùng thấy hiệu quả tức thì.

---

## 4. Đặc Tả Chi Tiết Hợp Đồng Dữ Liệu Đầu Vào / Đầu Ra (`Data Input / Output Contracts`)

### 4.1. Hợp Đồng Dữ Liệu Đầu Vào (`Input Data Contracts`)

#### 4.1.1. Cấu hình Nguồn Hình ảnh (`SourceConfig` tại `adas_app/core/contracts.py`)
```python
@dataclass(frozen=True)
class SourceConfig:
    source_type: str = "USB_CAMERA"     # "USB_CAMERA" | "CSI_CAMERA" | "VIDEO_FILE" | "IMAGE_SEQUENCE"
    uri_or_index: str = "0"             # "0", "1" cho camera; đường dẫn tệp .mp4 hoặc thư mục ảnh
    capture_backend: str = "AUTO"       # "AUTO" | "DSHOW" | "MSMF" | "GSTREAMER" | "FFMPEG"
    req_width: int = 1280               # Độ phân giải yêu cầu khi mở camera live (ví dụ 1280 hoặc 1920)
    req_height: int = 720               # Độ phân giải dọc yêu cầu (ví dụ 720 hoặc 1080)
    req_fps: float = 30.0               # Tốc độ khung hình yêu cầu từ phần cứng camera
    realtime_playback: bool = True      # True: phát video theo đúng FPS gốc; False: chạy tốc độ tối đa để benchmark
    loop_playback: bool = False         # Lặp lại khi hết tệp video
    flip_method: int = 0                # Dành cho camera CSI gắn ngược trên Jetson (0: chuẩn, 2: xoay 180 độ)
```

**Chuỗi lệnh `GStreamer` chuẩn bắt buộc cài đặt sẵn trong `camera_grabber.py` cho NVIDIA Jetson**:
- Với **`CSI_CAMERA`** (`IMX219 / IMX477`):
  ```text
  nvarguscamerasrc sensor-id={idx} ! video/x-raw(memory:NVMM), width={w}, height={h}, format=NV12, framerate={fps}/1 ! nvvidconv flip-method={flip} ! video/x-raw, width={w}, height={h}, format=BGRx ! videoconvert ! video/x-raw, format=BGR ! appsink drop=1 max-buffers=1 sync=false
  ```
- Với **`USB_CAMERA`** nén MJPEG trên Jetson:
  ```text
  v4l2src device=/dev/video{idx} ! image/jpeg, width={w}, height={h}, framerate={fps}/1 ! nvv4l2decoder mjpeg=1 ! nvvidconv ! video/x-raw, format=BGRx ! videoconvert ! video/x-raw, format=BGR ! appsink drop=1 max-buffers=1 sync=false
  ```

#### 4.1.2. Gói Khung hình Thô truyền từ Luồng 1 sang Luồng 2 (`RawFramePacket`)
```python
@dataclass
class RawFramePacket:
    frame_id: int                       # Số thứ tự khung tăng đơn điệu trong phiên (0, 1, 2...)
    sequence_name: str                  # "live_cam0", tên tệp video, hoặc mã chuỗi "0000" / "0001"
    timestamp_s: float                  # Mốc thời gian đơn điệu (time.perf_counter() lúc chụp hoặc timestamps.txt)
    frame_bgr: np.ndarray               # Mảng uint8 kích thước (H, W, 3) chuẩn màu BGR kế tiếp bộ nhớ (C-contiguous)
    source_fps_est: float               # FPS thực tế đo được ở đầu thu nhận
    is_eof: bool = False                # Cờ báo kết thúc tệp video / chuỗi ảnh
```

#### 4.1.3. Hợp đồng Tensor Đầu vào / Đầu ra của Bộ 3 Mô hình `.onnx` Di động

| Tệp Mô Hình `.onnx` | Tên & Chiều Tensor Đầu Vào (`input`) | Tiền Xử Lý Chuẩn Hóa Trên GPU | Tên & Chiều Tensor Đầu Ra (`output`) | Ý Nghĩa Đầu Ra |
| :--- | :--- | :--- | :--- | :--- |
| **`yolov10s_bdd10.onnx`** | `images`: `float16/float32 [1, 3, 640, 640]` (Letterbox RGB `[0..1]`) | Chia `255.0`, đệm viền xám `114` giữ tỷ lệ khung hình | `output0`: `float32 [1, 300, 6]` | Đầu ra `one2one` không NMS: `[x1, y1, x2, y2, conf, cls_id]` |
| **`depth_anything_v2_vits.onnx`** | `pixel_values`: `float16/float32 [1, 3, H_d, 518]` (`H_d` bội số 14: `154` cho KITTI, `168–294` cho dải ROI `16:9`) | Cắt dải `[depth_top_crop_y_px : hood_cutoff_y_px]`, đổi sang RGB, `(x/255 - mean) / std` ImageNet | `predicted_depth`: `float32 [1, H_d, 518]` | Bản đồ độ sâu mét thô `d_compact` (`0.5 .. 80.0 m`) |
| **`ufldv2_culane_r18.onnx`** | `input`: `float16/float32 [1, 3, 320, 1600]` | Cắt từ `sky_cutoff_y_px` xuống `hood_cutoff_y_px`, đổi RGB, `(x/255 - mean) / std` ImageNet | `logits`: `float32 [1, 91224]` | Vector phẳng 91,224 logits Hybrid Row/Col Anchor (4 làn `{0,1,2,3}`) |

#### 4.1.4. Ràng Buộc Miền Giá Trị Hợp Lệ Của Cấu Hình 6 Khối (`adas_config.yaml` Schema Validation)

Lớp `config_manager.py` bắt buộc kiểm tra giới hạn an toàn cho mọi giá trị nhập từ tệp `.yaml` hoặc từ thanh trượt giao diện trước khi áp dụng:

| Khối Cấu Hình | Khóa Tham Số Tiêu Biểu | Kiểu | Miền Hợp Lệ Cho Phép | Ghi Chú Vật Lý |
| :--- | :--- | :---: | :---: | :--- |
| `camera_hardware` | `img_w`, `img_h` | `int` | `[320..3840]`, `[240..2160]` | Tự động cập nhật khớp khung thực tế khi mở Camera mới |
| `camera_hardware` | `f_u_px`, `f_v_px` | `float` | `[200.0 .. 4000.0]` | Nếu người dùng chưa biết tiêu cự webcam, ước lượng từ `HFOV_deg`: `f_u = (img_w / 2) / tan(HFOV/2)` |
| `mounting_extrinsics` | `h_cam_m` | `float` | `[0.80 .. 3.20]` | Chiều cao lắp camera tính từ mặt đường nhựa (mét) |
| `mounting_extrinsics` | `x_cam_to_ego_m` | `float` | `[-0.80 .. +0.80]` | Độ lệch ngang từ tâm ống kính tới trục giữa xe (`+` lệch phải) |
| `mounting_extrinsics` | `horizon_y_px` | `float` | `[0.15*H .. 0.72*H]` | Tung độ đường chân trời thực tế (`FOE_y`) |
| `mounting_extrinsics` | `hood_cutoff_y_px` | `int` | `[int(0.60*H) .. H]` | Ranh giới che nắp capo tĩnh của xe chủ ở đáy khung hình |
| `vehicle_kinematics` | `vehicle_width_m` | `float` | `[1.40 .. 2.60]` | Bề rộng phủ bì thân xe chủ (mét) |
| `vehicle_kinematics` | `min_turn_radius_m` | `float` | `[4.50 .. 15.0]` | Bán kính quay vòng tối thiểu vật lý |
| `safety_iso_thresholds` | `fcw_ttc_critical_s` | `float` | `[0.80 .. 2.20]` | Mặc định chuẩn ISO 15623: `1.60 s` (luôn `< fcw_ttc_caution_s`) |
| `safety_iso_thresholds` | `fcw_ttc_caution_s` | `float` | `[1.80 .. 4.00]` | Mặc định chuẩn ISO 15623: `2.70 s` |
| `safety_iso_thresholds` | `ldw_offset_thresh_m` | `float` | `[0.35 .. 1.20]` | Ngưỡng độ lệch tâm kích hoạt cảnh báo chệch làn |
| `hud_display.layers` | `show_in_lane_objects_dist` | `bool` | `true \| false` | Bật/tắt hiển thị hộp, cự ly, TTC & màu ISO cho đối tượng **Trong làn `[EGO]`** |
| `hud_display.layers` | `show_out_of_lane_objects_dist` | `bool` | `true \| false` | Bật/tắt độc lập hiển thị cự ly & màu chỉ thị cho đối tượng **Ngoài làn `[OUT]`** |
| `hud_display.layers` | `show_right_target_stack` | `bool` | `true \| false` | Bật/tắt cột danh sách mục tiêu động bên phải dưới huy hiệu `[FCW \| LDW]` |
| `hud_display.layers` | `target_stack_max_rows` | `int` | `[3 .. 10]` | Mặc định **`8` dòng** (đã tính cả dòng 1 là huy hiệu `[FCW \| LDW]`) |
| `hud_display.layers` | `target_stack_sort_mode` | `str` | `"PIN_LEAD_THEN_NEAR_TO_FAR" \| "NEAR_TO_FAR" \| "FAR_TO_NEAR"` | Mặc định ghim `Lead [EGO]` dòng 2 -> đang biến mất -> `Gần -> Xa -> +N rất xa` |
| `hud_display.layers` | `target_stack_fadeout_s` | `float` | `[0.20 .. 1.50]` | Mặc định `0.60 s`: thời gian làm mờ dần khi đối tượng lướt qua mũi xe |
| `hud_display.layers` | `target_stack_swap_hysteresis_m` | `float` | `[0.20 .. 1.50]` | Mặc định `0.50 m`: ngưỡng trễ chống nhảy đảo thứ tự dòng khi 2 xe ngang nhau |
| `inference_acceleration` | `precision_mode` | `str` | `"fp16_mixed" \| "fp32"` | Giữ `LayerNorm / Softmax` ở `FP32` chống tràn số ViT |

---

### 4.2. Hợp Đồng Dữ Liệu Đầu Ra (`Output Data Contracts`)

#### 4.2.1. Bản Ghi Kết Quả Nhận Thức Mỗi Khung (`FramePerceptionResult` — Tương thích `FrameRecord v1.0.0`)

Mỗi chu kỳ suy luận của `PerceptionWorkerThread` xuất ra đối tượng `FramePerceptionResult` (có phương thức `.to_json_dict()` khớp 100% với bộ đọc của `ConfigurableHUDRenderer` và `offline_replay_benchmark.py`):

```json
{
  "schema_version": "1.0.0",
  "sequence": "live_cam0",
  "frame_idx": 1024,
  "frame_id": "live_cam0_001024",
  "timestamp_s": 14582.341,
  "dt_s": 0.0332,
  "active_backend": "tensorrt_fp16_mixed",
  "objects_3d": [
    {
      "track_id": 12,
      "class_id": 2,
      "class": "car",
      "bbox": [542, 198, 698, 312],
      "confidence": 0.914,
      "distance_m": 14.25,
      "lateral_x_m": 0.08,
      "relative_speed_mps": -6.40,
      "ttc_s": 2.23,
      "looming_ttc_s": 2.4,
      "is_coasting": false,
      "in_ego_lane": true,
      "risk_level": "CAUTION",
      "alert_code": "FCW_L1"
    }
  ],
  "five_lane": {
    "lane1_px": [[420, 220], [295, 374]],
    "lane2_px": [[780, 220], [925, 374]],
    "virtual_lane2_px": [],
    "vl2_encroachment": false,
    "lane_l_px": [[488, 225], [382, 374]],
    "lane_c_px": [[609, 225], [610, 374]],
    "lane_r_px": [[730, 225], [838, 374]],
    "center_bev_m": [[0.0, 4.49], [0.02, 28.5]],
    "kinematic_bev_m": [[0.0, 2.5], [0.04, 28.25]],
    "is_narrow_street": false,
    "is_intersection_open": false,
    "w_road_m": 3.48,
    "lane_span_max": 0.412,
    "corridor_params": {
      "c0_m": 0.0, "c1_rad": 0.0012, "kappa_m_inv": 0.0, "gamma_m_inv": 0.08, "r_min_m": 6.0
    },
    "ldw": {
      "lateral_offset_meters": 0.045, "alert": false, "status": "SAFE"
    }
  },
  "fcw": {
    "alert": true,
    "risk_level": "CAUTION",
    "lead_track_id": 12,
    "lead_distance_m": 14.25,
    "lead_ttc_s": 2.23
  },
  "ldw": {
    "lateral_offset_meters": 0.045,
    "alert": false,
    "status": "SAFE"
  },
  "road_context": {
    "free_space_width_m": 6.85,
    "is_intersection_open": false,
    "is_narrow_street": false,
    "ego_motion_state": "MOVING",
    "is_ego_stationary": false,
    "v_ego_mps": 11.42,
    "omega_rad_s": 0.0041,
    "alpha_yaw_rad_s2": 0.0012,
    "kappa_ego": 0.0,
    "curve_radius_m": 2000.0,
    "curve_turn_dir": "STRAIGHT",
    "steering_phase": "STRAIGHT",
    "s_exit_m": null,
    "horizon_y_px": 172.85,
    "foe_x_px": 609.56,
    "calib_confidence_pct": 100.0
  },
  "timing_ms": {
    "det": 4.92, "byt": 0.45, "dep": 11.38, "ttc": 0.68, "lan": 3.41, "fus": 5.32, "total_ai": 26.16, "ui": 1.65
  },
  "hardware_telemetry": {
    "gpu_vram_mb": 642.0,
    "gpu_temp_c": 54.0,
    "source_fps": 30.0
  }
}
```

#### 4.2.2. Cấu trúc Thư mục Xuất Hộp Đen Khi Bật Ghi Hình (`Session Output Bundle`)
Khi người dùng bật nút **`REC`** trên thanh công cụ, `SessionRecorderWorker` tạo thư mục riêng tại `/KLTN-ADAS/recordings/session_YYYYMMDD_HHMMSS/` chứa đủ 5 tệp chuẩn:
1. `hud_recording.mp4`: Video H.264/mp4v đã phủ lớp giao diện HUD đang chọn.
2. `pipeline_replay_frames.jsonl`: Toàn bộ bản ghi `FramePerceptionResult` từng khung hình.
3. `per_frame_latency.csv`: Bảng phân rã độ trễ 6 thành phần + `ui_ms` + `gpu_temp_c`.
4. `active_adas_config.yaml`: Bản sao cấu hình `.yaml` thực tế tại thời điểm ghi hình.
5. `session_manifest.json` + `SHA256SUMS.txt`: Thông tin phần cứng, phiên bản mô hình và mã băm toàn vẹn.

---

## 5. Thiết Kế Wireframe Giao Diện Người Dùng Chi Tiết (`UI/UX Wireframe Layouts`)

Giao diện sử dụng tông màu tối chuyên dụng cho khoang lái ô tô (**Dark Automotive Theme** — nền chính `#0F141C`, khung thẻ `#18202C`, viền `#2A3648`, chữ chính `#F1F5F9`, xanh an toàn `#10B981`, cam cảnh báo `#F59E0B`, đỏ khẩn cấp `#EF4444`) để không gây lóa mắt người lái khi chạy ban đêm.

### 5.1. Wireframe 1: Hộp Thoại Khởi Động & Biên Dịch Engine Lần Đầu (`Cold-Start Engine Builder Dialog` — `620 x 360 px`)

Chỉ hiển thị khi phát hiện chưa có tệp `.engine` tương ứng với GPU hiện tại (lần mở đầu tiên); các lần mở tiếp theo khi đã có cache sẽ nạp thẳng trong `< 1.5 giây`:

```text
+----------------------------------------------------------------------------------+
|  KLTN-ADAS — KHỞI TẠO ĐỘNG CƠ SUY LUẬN THỜI GIAN THỰC                   [Thu nhỏ] |
+----------------------------------------------------------------------------------+
|  Thiết bị phát hiện : NVIDIA Jetson Orin NX (SM 8.7 | TensorRT 10.1 | FP16-Mix)  |
|  Hồ sơ cấu hình     : jetson_csi_720p_suv.yaml (ROI Depth: 182 x 518 px)         |
|                                                                                  |
|  [1/4] YOLOv10s BDD100K (one2one)    : [OK] Đã nạp từ cache (4.8 ms)             |
|  [2/4] DepthAnythingV2 ViT-S         : [>>] Đang biên dịch Mixed-Precision...    |
|  [3/4] StandaloneUFLDv2 ResNet-18    : [..] Chờ biên dịch                        |
|  [4/4] Kiểm định Parity & Warmup x10 : [..] Chờ kiểm chứng (MAE <= 0.04m)        |
|                                                                                  |
|  Tiến độ tổng thể: [████████████████████░░░░░░░░░░░░░░]  58%  (Đã chạy: 01:42)   |
|  Ghi chú: Quá trình tối ưu phần cứng chỉ thực hiện 1 lần duy nhất cho thiết bị.  |
|                                                                                  |
|                                    [ Chạy tạm bằng ONNX-CUDA ]   [ Hủy thoát ]   |
+----------------------------------------------------------------------------------+
```

### 5.2. Wireframe 2: Cửa Sổ Chính Trên Máy Tính / Kỹ Sư (`Desktop Split-View Main Window` — `1440 x 840 px`)

```text
+----------------------------------------------------------------------------------------------------------------------+
| [Logo] KLTN-ADAS v5.2 | Nguồn:[USB Cam 0 v] | Hồ sơ:[usb_dashcam_1080p v] | [▶ START] [⏸] [■] [● REC 00:00] | [⛶ F11] |
| Chế độ HUD: ( )Tối giản  (•)Tiêu chuẩn  ( )Kỹ thuật đầy đủ  ( )Tùy chỉnh  | 🔊[ON] | AI: 25.4ms (39.3 FPS) | GPU: 52°C |
+---------------------------------------------------------------------------------------+------------------------------+
|                                                                                       | [Nguồn][Calib][HUD][An toàn] |
|  +---------------------------------------------------------------------------------+  |------------------------------|
|  | v: 42 km/h | Lead: 16.4m (TTC: 2.3s) | R: 185m STRAIGHT | Off: +0.08m           |  | == CÂN CHỈNH CAMERA (FOE) == |
|  +---------------------------------------------------------------------------------+  | [x] Hiện đường dẫn hướng     |
|                                                           +------------------------+  |                              |
|                                                           | FCW:CAUTION | LDW:SAFE |  | Tự động cân chỉnh điểm tụ:   |
|                                                           +------------------------+  | [ 🎯 Bắt đầu Auto-FOE ]      |
|                                                                                       | Hội tụ: [████████░░] 82%     |
|                          .............. (Chân trời FOE y=342px) ..............        | (Chạy thẳng >13 km/h để đo)  |
|                                      +                                                |                              |
|                                  +-------+                                            | --- Tinh chỉnh Trực quan --- |
|                                  | ID:12 |  <-- Hộp cam cảnh báo [EGO]                | Chân trời Horizon Y (px):    |
|                                  | 16.4m |      cự ly & TTC = 2.3s                    | [-------●----------]  342 px |
|                                  +-------+                                            | Tâm ngang FOE X (px):        |
|                                 /    :    \                                           | [---------●--------]  960 px |
|                                /     :     \    <-- Thảm hành lang Clothoid           | Cắt nắp capo Hood Y (px):    |
|                               /      :      \       neo cứng tâm mũi xe               | [-------------●----]  880 px |
|                              /       :       \      cắt đồng bộ tại chân xe ID:12     | Chiều cao Camera h_cam (m):  |
|                             /        :        \                                       | [------●-----------]  1.28 m |
|  ==========================/=========:=========\====================================  | Bề rộng xe W_ego (m):        |
|  (Vùng dưới y=880px: Nắp capo xe chủ đã che loại trừ khỏi KLT VO & Depth ROI)         | [--------●---------]  1.82 m |
|                                                                                       | Độ lệch ngang cam (m):       |
|                                                                                       | [---------●--------] +0.04 m |
|                                                                                       |                              |
|                                                                                       | [💾 Lưu vào YAML] [↺ Mặc định]|
+---------------------------------------------------------------------------------------+------------------------------+
| Trạng thái: ĐANG CHẠY LIVE (TensorRT FP16-Mixed) | Det:4.8ms Dep:11.2ms Lan:3.3ms Fus:5.3ms UI:1.6ms | VRAM: 645 MB  |
+----------------------------------------------------------------------------------------------------------------------+
```

**Đặc tả chi tiết 4 Tab trong Ngăn kéo Điều khiển bên phải (`Right Control Sidebar`, rộng `340 px`, đóng/mở bằng nút `>>` hoặc phím `Tab`)**:
1. **Tab `[Nguồn]` (`source_hw_panel.py`)**:
   - Bộ chọn `Loại nguồn` (`USB Camera`, `Jetson CSI`, `Tệp Video`, `Thư mục ảnh KITTI`), ô chọn thiết bị / nút `Duyệt tệp...`, tùy chọn `Lặp lại video`, `Phát đúng tốc độ thực`.
   - Bộ chọn `Hậu cần suy luận` (`Tự động tối ưu`, `TensorRT`, `ONNX CUDA`, `ONNX DirectML`, `PyTorch FP16`), nút `Kiểm tra / Biên dịch lại Engine`.
   - Biểu đồ thanh ngang thời gian thực hiển thị tỷ lệ 6 thành phần (`Det / ByT / Dep / TTC / Lan / Fus`) so với vạch mốc đỏ `35.0 ms`.
2. **Tab `[Calib]` (`calibration_panel.py`)**:
   - Công tắc `Hiện đường dẫn hướng cân chỉnh` (`show_calibration_guides`): vẽ đường ngang Cyan tại `horizon_y_px`, chữ thập vàng tại `(foe_x_px, horizon_y_px)` và đường cam tại `hood_cutoff_y_px` trực tiếp lên khung video; cho phép **kéo thả chuột trực tiếp 2 vạch này ngay trên màn hình video** (`video_canvas_widget.py`) hoặc chỉnh bằng thanh trượt số.
   - Khối `Tự động cân chỉnh FOE` (`OnlineCameraCalibrator`): nút `Bắt đầu Auto-FOE`, thanh tiến trình hội tụ `0% -> 100%` (tự thu thập tia quang lưu khi `v_ego >= 3.5 m/s` và `|omega| <= 0.025 rad/s`), nút `Áp dụng & Lưu vào YAML`.
   - Các thanh trượt kèm ô nhập số `QDoubleSpinBox` cho `h_cam_m`, `vehicle_width_m`, `x_cam_to_ego_m`, `HFOV / Tiêu cự f_u`.
3. **Tab `[HUD]` (`hud_layers_panel.py`)**:
   - 4 nút chọn nhanh chế độ (`DRIVER_MINIMAL`, `ADAS_STANDARD`, `ENGINEERING_FULL`, `CUSTOM`).
   - Hệ thống công tắc bật/tắt độc lập đồng bộ trực tiếp với `hud_display.layers` (gạt bất kỳ công tắc lẻ nào sẽ tự động chuyển sang chế độ `CUSTOM` và lưu vào `.yaml`):
     - **Nhóm Làn & Hành lang**: `Vạch vật lý trái (Lane 1)`, `Vạch vật lý phải (Lane 2)`, `Biên ảo độ sâu (Virtual Lane 2)`, `Tô nền thảm hành lang`, `Đường biên an toàn L/R`, `Đường tâm quỹ đạo Clothoid`.
     - **Nhóm Khoảng cách & Chỉ thị Màu Nền Đối tượng 3D (Tách độc lập Trong làn vs Ngoài làn)**:
       - `[x] Hiển thị & Cảnh báo màu nền ISO Object Trong làn ([EGO])` (`show_in_lane_objects_dist`)
       - `[x] Hiển thị khoảng cách & màu nền Object Ngoài làn ([OUT])` (`show_out_of_lane_objects_dist`)
       - `[x] Cột danh sách mục tiêu động bên phải (tối đa 8 dòng)` (`show_right_target_stack`) + Bộ chọn thứ tự (`Ghim Lead EGO + Gần->Xa` / `Gần->Xa` / `Xa->Gần`).
     - **Nhóm Thông tin & Cảnh báo**: `Banner kỹ thuật 2 tầng`, `Hộp tốc độ & bán kính cua gọn`, `Huy hiệu cảnh báo ISO`, `Âm thanh cảnh báo`.
4. **Tab `[An toàn]` (`safety_iso_panel.py`)**:
   - Thanh trượt giới hạn chặt theo chuẩn ISO cho `Ngưỡng TTC Phanh Khẩn Cấp` (`1.60 s`), `Ngưỡng TTC Cảnh Báo Sớm` (`2.70 s`), `Ngưỡng Lệch Làn LDW` (`0.70 m`), `Thời gian xác nhận lệch làn` (`0.40 s`), `Ngưỡng cao độ bó vỉa 3D` (`0.14 m`) và nút `Khôi phục chuẩn ISO gốc`.

### 5.3. Wireframe 3: Chế Độ Toàn Màn Hình Trên Xe / Jetson Cảm Ứng (`In-Vehicle Fullscreen Cockpit` — `1024 x 600` / `1280 x 720`)

Kích hoạt bằng phím `F11`, nút `[⛶]` hoặc cờ dòng lệnh `--cockpit` khi khởi động tự động trên NVIDIA Jetson gắn màn hình cảm ứng trên táp-lô. Góc trên-phải tích hợp **Cột Danh Sách Mục Tiêu Động (`Live Target Distance Stack`) giới hạn cứng tối đa `8 dòng` (kể cả dòng 1 là huy hiệu `[FCW | LDW]`)**, sử dụng **màu nền toàn thẻ** (không dùng chấm tròn nhỏ) và xếp liền mạch `Ghim Lead EGO -> Đang biến mất -> Gần -> Xa -> +N rất xa`:

```text
+------------------------------------------------------------------------------------------------------------+
|  [ 42 km/h | Lead: 16.4m (TTC: 2.3s) ]                   (1) [ ⚠️ FCW: CAUTION | LDW: SAFE          ] (Cam)|
|                                                          (2) [ 📌 LEAD EGO | Car #12   16.4m   2.3s ] (Cam)|
|                                                          (3) [ OUT | Car #03            4.5m  (mờ)  ] (Vàng)|
|                                  +-------+               (4) [ OUT | Rider #04          7.6m        ] (Vàng)|
|                                  | 16.4m |               (5) [ OUT | Car #08           19.2m        ] (Xám)|
|                                  | 2.3s  |               (6) [ EGO | Car #15           27.5m        ] (Xanh)|
|                                  +-------+               (7) [ OUT | Van #19           31.8m        ] (Xám)|
|                                 /    :    \              (8) [       +3 mục tiêu rất xa (>35m)      ] (Tối)|
|                                /     :     \                                                               |
|                               /      :      \                                                              |
|                              /       :       \                                                             |
|                                                                                                            |
|  +------------------------------------------------------------------------------------------------------+  |
|  | [■ DỪNG]   [HUD: TIÊU CHUẨN ⟳]   [EGO:ON] [OUT:ON]   [🎯 CALIB]   [● REC]   [🔊]  34 FPS | 56°C | [⚙] |  |
|  +------------------------------------------------------------------------------------------------------+  |
+------------------------------------------------------------------------------------------------------------+
```
*(Ghi chú: Ký hiệu `(Cam)`, `(Vàng)`, `(Xanh)`, `(Xám)`, `(Tối)` ở lề phải sơ đồ biểu thị **màu tô nền trực tiếp của toàn bộ thẻ hình chữ nhật đó** — đồng bộ cách tô màu nền với chính huy hiệu `[FCW | LDW]` ở dòng 1. Thanh cảm ứng phía dưới có chiều cao tối thiểu `48 px` kèm 2 nút gạt nhanh `[EGO:ON/OFF]` và `[OUT:ON/OFF]`).*

### 5.4. Đặc Tả Chi Tiết Cơ Chế Công Tắc Độc Lập Trong/Ngoài Làn, Tô Màu Nền Thẻ ISO & Cột Danh Sách Mục Tiêu Động 8 Dòng (`target_stack_tracker.py`)

#### 5.4.1. Ma Trận Đồng Bộ Giữa Công Tắc Lựa Chọn, Hộp 3D Trên Video Và Cột Danh Sách Phải

Hai công tắc `show_in_lane_objects_dist` và `show_out_of_lane_objects_dist` điều khiển đồng bộ cả phần vẽ nhãn trên khung hình video lẫn các thẻ trong cột danh sách bên phải:

| Trạng Thái Công Tắc (`In-Lane` / `Out-of-Lane`) | Hiển Thị Trên Khung Hình Video Chính | Hiển Thị Trên Cột Danh Sách Mục Tiêu Phải (`Dòng 2..8`) | Kịch Bản Sử Dụng Điển Hình |
| :--- | :--- | :--- | :--- |
| **`ON` / `ON`** *(Mặc định `ENGINEERING_FULL`)* | Vẽ đầy đủ hộp + thẻ cự ly nền màu ISO cho cả xe `[EGO]` trong làn và xe `[OUT]` ngoài làn | Dòng 2 ghim `Lead [EGO]`; Dòng 3..8 xếp liền mạch `Đang mờ biến mất -> Gần -> Xa -> +N rất xa` | Giám sát toàn cảnh đô thị đông đúc / kiểm thử thực nghiệm |
| **`ON` / `OFF`** *(Mặc định `DRIVER_MINIMAL` & `ADAS_STANDARD`)* | Chỉ vẽ hộp + thẻ cự ly + `TTC` + màu nền ISO cho đối tượng **Trong làn `[EGO]`** (ẩn toàn bộ hộp ngoài làn) | Chỉ liệt kê các đối tượng **Trong làn `[EGO]`** tăng dần theo cự ly (ẩn sạch các thẻ `[OUT]`) | Lái xe đường trường / tránh phân tâm bởi xe đỗ hai bên đường |
| **`OFF` / `ON`** | Chỉ vẽ hộp + khoảng cách các phương tiện/VRU **Ngoài làn `[OUT]`** | Chỉ liệt kê các thẻ **`[OUT]`** theo chiều `Đang biến mất -> Gần -> Xa -> +N rất xa` | Quan sát chuyên biệt hành lang bên sườn / kiểm tra lọc loại trừ ngoài làn |
| **`OFF` / `OFF`** | Ẩn toàn bộ hộp bao và nhãn khoảng cách đối tượng (chỉ giữ thảm làn đường) | Tự động thu gọn dòng 2..8, chỉ giữ duy nhất dòng 1 `[FCW \| LDW]` | Quan sát thuần túy chất lượng vạch làn & quỹ đạo Clothoid |

*(Lưu ý an toàn: Dù người dùng tắt hiển thị hình ảnh `show_in_lane_objects_dist = False`, luồng tính toán ngầm `FCW` chuẩn ISO 15623 vẫn luôn hoạt động 100% để bật huy hiệu cảnh báo dòng 1 và âm báo khẩn cấp khi nguy hiểm).*

#### 5.4.2. Quy Chuẩn Tô Màu Nền Toàn Thẻ Theo Chuẩn ISO 15623 & Nhận Thức Sườn (Không Dùng Chấm Tròn Màu)

Để người lái nhận biết mức độ rủi ro ngay bằng vùng nhìn ngoại vi mà không phải nheo mắt tìm chấm màu nhỏ, mỗi dòng mục tiêu trên cột phải (cũng như nhãn hộp bao trên video) được vẽ dưới dạng **thẻ chữ nhật đặc tô màu nền trực tiếp** kèm chữ sáng tương phản cao, đồng bộ tuyệt đối với cách hiển thị cảnh báo của huy hiệu `[FCW | LDW]`:

| Phân Nhóm | Trạng Thái / Điều Kiện Vật Lý | Màu Nền Thẻ (`Hex` / `BGR`) | Màu Chữ & Quy Cách Hiển Thị Trên Thẻ Cột Phải / Khung Video |
| :--- | :--- | :---: | :--- |
| **Trong làn `[EGO]` — Cấp 2** | `CRITICAL_BRAKE` (`TTC <= 1.6s` hoặc `Z <= 3.5m`) | **Nền Đỏ khẩn cấp** (`#DC2626` / `(38, 38, 220)`) | Chữ Trắng đậm (`#FFFFFF`); nền thẻ đỏ rực đồng bộ huy hiệu `FCW:CRITICAL_BRAKE`, viền hộp 3D dày `3 px` |
| **Trong làn `[EGO]` — Cấp 1** | `CAUTION` (`1.6s < TTC <= 2.7s` hoặc `Z <= 10.0m`) | **Nền Cam hổ phách** (`#D97706` / `(6, 119, 217)`) | Chữ Trắng đậm (`#FFFFFF`); nền thẻ cam đồng bộ huy hiệu `FCW:CAUTION` / `LDW:WARNING`, kèm chỉ số `TTC` |
| **Trong làn `[EGO]` — An toàn** | `SAFE` trong làn (`TTC > 2.7s` hoặc `v_rel >= -0.5 m/s`) | **Nền Xanh lá ISO** (`#15803D` / `(61, 128, 21)`) | Chữ Trắng (`#FFFFFF`); nền thẻ xanh lá đồng bộ huy hiệu `SAFE`, phân biệt tức thì xe cùng làn ở xa |
| **Ngoài làn `[OUT]` — Gần sườn** | Ngoài làn nhưng cự ly gần `Z <= 8.5 m` (ưu tiên VRU) | **Nền Vàng cảnh giới** (`#CA8A04` / `(4, 138, 202)`) | Chữ Trắng sáng (`#FFFFFF`); báo trực quan có xe máy/xe đạp/ô tô đi sát bên hông xe (không hú còi FCW) |
| **Ngoài làn `[OUT]` — Trung/Xa** | Ngoài làn ở cự ly `8.5 m < Z <= 35.0 m` | **Nền Xám than dịu** (`#1E293B` / `(59, 41, 30)`) | Chữ Xám sáng (`#E2E8F0`); độ đục nền `alpha = 0.78`, dịu mắt, không tranh chấp với các thẻ cảnh báo màu nóng |
| **Thẻ gom tràn ở đáy (Dòng 8)** | Tổng hợp các mục tiêu rất xa `Z > 35.0 m` (hoặc tràn khe) | **Nền Đen xám mờ** (`#0F172A` / `(42, 23, 15)`) | Chữ Xám nhạt (`#94A3B8`) căn giữa: `+N mục tiêu rất xa (>35m)` |

#### 5.4.3. Thuật Toán Sắp Xếp Ghim Đỉnh, Tăng Dần Liền Mạch `Biến Mất -> Gần -> Xa -> +N Rất Xa` (`TargetStackTracker`)

Lớp `TargetStackTracker` tại `adas_app/ui/target_stack_tracker.py` duy trì trạng thái hiển thị của cột phải ở tốc độ `< 0.15 ms/khung` theo đúng 4 quy tắc:
1. **Ngân sách chiều cao cứng `<= 8 dòng`**:
   - **Dòng 1**: Luôn dành cố định cho huy hiệu trạng thái tổng `[ FCW | LDW ]`.
   - **Dòng 2..8**: Chứa tối đa **`7` dòng thẻ bên dưới** (`max_target_slots = target_stack_max_rows - 1 = 7`).
2. **Ghim mục tiêu `Lead [EGO]` nguy hiểm nhất tại Dòng 2 (`Pin Lead Threat`)**:
   - Nếu `show_in_lane_objects_dist == True` và tồn tại ít nhất một đối tượng `in_ego_lane == True`, đối tượng trong làn có mức độ đe dọa cao nhất (ưu tiên `CRITICAL_BRAKE > CAUTION > SAFE`, cùng cấp xét `distance_m` nhỏ nhất) luôn được **ghim cố định ngay tại Dòng 2** (sát dưới hộp `FCW`) với nhãn `📌 LEAD EGO` và màu nền chuẩn ISO.
3. **Danh sách bên dưới (Dòng 3..8) tăng dần liền mạch từ Gần đến Rất xa (`Đang biến mất -> Gần -> Xa -> +N rất xa`)**:
   - Ngay dưới `Lead [EGO]` là các mục tiêu vừa lướt qua mũi xe đang ở pha mờ dần biến mất (`EXPIRING`), nối tiếp liền mạch bằng các đối tượng đang hoạt động sắp xếp theo **khoảng cách tăng dần từ trên xuống dưới (`Z_gần` ở trên -> `Z_trung` ở giữa -> `Z_xa` ở dưới)**.
   - Khi một phương tiện tiến lại gần xe chủ, khoảng cách giảm xuống giúp thẻ của nó **đôn dần lên phía trên** (tiến vào vùng tầm mắt chính của người lái), và khi đi lướt qua đầu xe thì mờ dần biến mất ngay ở đỉnh danh sách phụ, nhường chỗ cho xe kế tiếp đôn lên.
   - **Gom dòng tràn liền mạch ở đáy cột (`Row 8 Overflow`)**: Các mục tiêu nằm ngoài `35.0 m` hoặc vượt quá số khe hiển thị sẽ được gom vào **Dòng 8 ở dưới cùng** với nội dung `+N mục tiêu rất xa (>35m)`, tạo thành chuỗi khoảng cách đơn điệu liền mạch từ dòng 3 tới dòng 8 (`4.5m -> 7.6m -> 19.2m -> 27.5m -> 31.8m -> >35m`) mà không bị gãy khúc thị giác.
   - **Chống nhảy đảo dòng (`Swap Hysteresis = 0.50 m`)**: Hai mục tiêu liền kề có khoảng cách sát nhau chỉ đổi chỗ khi `Z_dòng_trên - Z_dòng_dưới > 0.50 m`, triệt tiêu hiện tượng rung đảo dòng ở `30 FPS`.
4. **Cơ chế làm mờ toàn thẻ khi biến mất (`Full-Card Alpha Fade-Out 0.60 s`)**:
   - Khi một đối tượng vừa vượt qua mũi xe hoặc rời vùng nhìn camera, thẻ của nó chuyển sang trạng thái `EXPIRING` trong `target_stack_fadeout_s = 0.60 giây`: hệ số hòa trộn `alpha` của **cả màu nền thẻ lẫn chữ** giảm tuyến tính về `0.0` (trộn mượt với khung hình nền bằng `cv2.addWeighted` / độ trong suốt `QColor`) trước khi rút dòng.
   - Giá trị chữ số mét trên thẻ lấy từ `distance_m` đã lọc Kalman `2x2` và chốt nhịp làm tươi chữ số mỗi `150 ms` (`~6.7 Hz`) để mắt người đọc rõ từng con số, trong khi màu nền cảnh báo khẩn cấp vẫn đổi tức thời ở `30–60 Hz`.

### 5.5. Bảng Phím Tắt Chuẩn (`Keyboard Shortcuts`)

| Phím Tắt | Chức Năng Tương Ứng |
| :---: | :--- |
| `Space` | Tạm dừng / Tiếp tục (`Pause / Resume` khi phát tệp Video hoặc Chuỗi ảnh) |
| `F11` / `Esc` | Bật / Thoát chế độ Toàn màn hình trên xe (`Cockpit Fullscreen`) |
| `Tab` | Đóng / Mở ngăn kéo điều khiển bên phải (`Right Control Sidebar`) |
| `1`, `2`, `3`, `4` | Chuyển tức thời 4 chế độ HUD (`1: Minimal`, `2: Standard`, `3: Engineering Full`, `4: Custom`) |
| `E` / `O` / `T` | Bật / Tắt nhanh: `E` (Object Trong làn `[EGO]`), `O` (Object Ngoài làn `[OUT]`), `T` (Cột mục tiêu phải 8 dòng) |
| `C` | Bật / Tắt nhanh lưới đường chân trời `FOE` & vạch cắt nắp capo |
| `R` | Bật / Tắt ghi hộp đen (`Session Recording`) |
| `M` | Tắt / Bật âm thanh cảnh báo khẩn cấp (`Mute / Unmute`) |
| `S` | Chụp nhanh khung hình hiện tại (`.png` + `.json`) lưu vào `/KLTN-ADAS/recordings/snapshots/` |

---

## 6. Giao Thức Cập Nhật Nóng Cấu Hình `.yaml` (`Live Hot-Reload Protocol`)

Để đảm bảo việc kéo thanh trượt trên giao diện mượt mà ở `60 Hz` mà không gây xung đột luồng (`Race Condition`) hay làm gián đoạn GPU, `config_manager.py` phân tách nghiêm ngặt hai cơ chế cập nhật:

1. **Nhóm Tham số Cập nhật Nóng Không Dừng Luồng (`Zero-Restart Hot-Reload`)**:
   - Gồm: toàn bộ nhánh `hud_display`, `safety_iso_thresholds`, `vehicle_kinematics` và các tham số chiếu hình học của `mounting_extrinsics` (`horizon_y_px`, `calibrated_foe_x_px`, `h_cam_m`, `x_cam_to_ego_m`, `hood_cutoff_y_px` khi không đổi kích thước tensor tĩnh của Engine).
   - Cơ chế: Khi người dùng kéo thanh trượt hoặc gạt công tắc, luồng GUI tạo một bản sao từ điển bất biến (`ConfigSnapshot`) và gán nguyên tử vào biến tham chiếu `self._active_snapshot`. Ở đầu mỗi khung hình tiếp theo, `PerceptionWorkerThread` đọc tham chiếu này trong `< 0.01 ms` và cập nhật trực tiếp đối tượng `CameraIntrinsics` / ngưỡng lọc mà không cần khóa `Lock` chặn GPU.
   - Ghi đĩa chống dội (`Debounced Atomic Write`): Khởi động bộ đếm `QTimer` đơn phát `300 ms`; chỉ khi người dùng ngừng kéo thanh trượt quá `300 ms`, `save_adas_yaml()` mới ghi xuống tệp `.yaml.tmp` rồi `replace()` đè lên tệp `.yaml` chính (tránh ghi đĩa hàng trăm lần mỗi giây làm mòn thẻ nhớ SD/NVMe trên Jetson).
2. **Nhóm Tham số Tái Khởi Tạo Có Kiểm Soát (`Controlled Pipeline Reload`)**:
   - Gồm: đổi nguồn video/camera, đổi độ phân giải thu nhận (`img_w, img_h`), đổi kích thước dải cắt đầu vào của Engine tĩnh, hoặc đổi loại hậu cần suy luận (`TensorRT <-> DirectML`).
   - Cơ chế: Luồng điều phối dừng `CameraGrabberThread` và chờ khung GPU hiện tại hoàn tất (`<= 35 ms`), nạp/kiểm tra lại `.engine` qua `EngineBuilderWorker`, gọi `reset_all_states()` trên toàn bộ bộ lọc Kalman / ByteTrack / Clothoid VO rồi khởi chạy lại luồng thu nhận.

---

## 7. Đặc Tả Hệ Thống Âm Thanh Cảnh Báo Chuẩn ISO 15623 & ISO 17361

Mô-đun `audio_alert_worker.py` chạy trên luồng riêng, tự động tổng hợp sẵn 3 tệp âm thanh PCM `.wav` chuẩn bằng toán học NumPy vào `adas_app/assets/sounds/` ở lần khởi chạy đầu tiên (không phụ thuộc tệp ngoài) và tuân thủ bảng quy tắc chống phiền nhiễu sau:

| Cấp Độ Cảnh Báo | Điều Kiện Kích Hoạt | Đặc Tính Âm Báo | Chu Kỳ Lặp Tối Thiểu (`Cooldown`) | Điều Kiện Khóa Tắt Tự Động (Chống Báo Giả) |
| :--- | :--- | :--- | :---: | :--- |
| **Ưu tiên 1: `FCW_CRITICAL`** (`ISO 15623 L2`) | `fcw.risk_level == "CRITICAL_BRAKE"` | Chuỗi 3 tiếng bíp kép tần số cao `2400 Hz` (`90 ms` bật / `50 ms` nghỉ) | `0.80 giây` | Tắt ngay khi `is_ego_stationary == True` hoặc `enable_audio_alerts == False` |
| **Ưu tiên 2: `FCW_CAUTION`** (`ISO 15623 L1`) | `fcw.risk_level == "CAUTION"` | Chuỗi 2 tiếng bíp trung `1400 Hz` (`120 ms` bật / `80 ms` nghỉ) | `1.80 giây` | Tắt khi `is_ego_stationary == True` hoặc khi đang phát `FCW_CRITICAL` |
| **Ưu tiên 3: `LDW_WARNING`** (`ISO 17361`) | `ldw.alert == True` (`WARNING_LEFT` / `WARNING_RIGHT`) | Âm rung gờ giảm tốc mô phỏng `520 Hz + 780 Hz` (`180 ms`) | `2.50 giây` | Tắt khi `is_ego_stationary == True`, tại giao lộ mở hoặc đang phát `FCW` |

---

## 8. Đóng Gói & Tối Ưu Hóa Đặc Thù Trên Windows x64 Và NVIDIA Jetson

### 8.1. Đóng Gói Trên Windows 10/11 (`x64`)
- Cung cấp 2 tệp phụ thuộc tách biệt:
  - `requirements_win_nvidia.txt`: `PySide6`, `numpy`, `opencv-python`, `PyYAML`, `lapx`, `onnx`, `onnxruntime-gpu` (kèm tùy chọn `tensorrt` nếu máy có CUDA Toolkit).
  - `requirements_win_igpu.txt`: Thay `onnxruntime-gpu` bằng `onnxruntime-directml` để chạy tăng tốc GPU DirectX 12 trên mọi laptop Windows không có card rời NVIDIA.
- Kịch bản `build_windows_exe.ps1` đóng gói bằng `PyInstaller --onedir --noconsole`, giữ nguyên 3 thư mục `configs/`, `models/exported_onnx/` và `models/engine_cache/` nằm cạnh tệp `KLTN_ADAS.exe` để người dùng có thể cập nhật `.yaml` hoặc chép thêm hồ sơ xe mà không phải đóng gói lại `.exe`.

### 8.2. Triển Khai Trên NVIDIA Jetson (`JetPack 5.x / 6.x — Linux aarch64`)
- **Quy tắc bảo toàn tăng tốc phần cứng Jetson**: Tuyệt đối **không cài đè `opencv-python` từ PyPI** lên môi trường hệ thống của JetPack (vì bản PyPI trên ARM64 không biên dịch kèm `GStreamer` và `NVMM`!). Tạo môi trường ảo với cờ `python3 -m venv venv --system-site-packages` để kế thừa trực tiếp `tensorrt`, `cv2 (GStreamer)` và `cuda` bản địa của NVIDIA JetPack, chỉ cài bổ sung `PySide6 / PyQt5`, `PyYAML` và `lapx`.
- Kịch bản `jetson_max_perf.sh`: Chạy `sudo nvpmodel -m 0 && sudo jetson_clocks` trước khi mở App ở chế độ gắn xe để khóa xung GPU/CPU ổn định, đồng thời `hardware_monitor.py` đọc nhiệt độ thực tế từ `/sys/devices/virtual/thermal/thermal_zone*/temp` hiển thị lên thanh trạng thái.

---

## 9. Trình Tự Xây Dựng Tuần Tự 6 Mô-Đun Dành Cho Agent (`Step-by-Step Build Blueprint`)

Khi bắt đầu giai đoạn lập trình ứng dụng (sau khi hoàn tất kiểm chứng tăng tốc ONNX/TensorRT trên Kaggle), Agent phải triển khai tuần tự từ dưới lên qua **6 chặng độc lập** sau đây:

1. **Chặng M1 — Hợp đồng Dữ liệu, Quản lý `.yaml` 6 Khối & Bộ đệm Nguyên tử (`adas_app/core/`)**:
   - Xây dựng `contracts.py`, `latest_frame_slot.py` và `config_manager.py` (kế thừa trực tiếp `load_adas_yaml`, `save_adas_yaml` từ `/KLTN-ADAS/scripts/adas_config_hud.py`, bổ sung kiểm tra miền hợp lệ Mục 4.1.4 và cơ chế `ConfigSnapshot` + `Debounce 300 ms`).
   - *Kiểm thử*: Chạy `pytest adas_app/tests/test_contracts_and_yaml.py` & `test_latest_frame_slot.py` đạt 100%.
2. **Chặng M2 — Tầng Suy luận Đa hậu cần & `StandaloneByteTracker` (`adas_app/inference/`)**:
   - Triển khai `standalone_bytetrack.py`, `onnx_exporter.py`, `trt_engine_builder.py` và `backend_router.py` theo đúng đặc tả tại `/KLTN-ADAS/reference/DAC_TA_KIEN_TRUC_TANG_TOC_ONNX_TENSORRT_DA_NEN_TANG.md`.
   - *Kiểm thử*: Xác nhận cổng `Depth Numerical Parity Gate` (`MAE <= 0.04 m`, `0 NaN`) và tốc độ suy luận từng mô hình.
3. **Chặng M3 — Đường ống Nhận thức & Động học Thời gian thực (`adas_app/core/perception_pipeline.py`)**:
   - Kết nối `UnifiedInferenceBackend` (1 CUDA Stream + CPU–GPU Overlap + Cắt dải `Active Driving ROI Band`) với `ClothoidDepthVOEngine`, `ObjectMaskedRoadGeometryAnalyzer`, `build_virtual_lane2_from_depth`, `build_clothoid_five_lane_system`, `PhaseAwareCorridorSmoother`, `check_strict_ego_corridor_gating` và `OnlineCameraCalibrator`.
   - *Kiểm thử*: Chạy `adas_app/main.py --headless --source <kitti_834>` và đưa tệp `pipeline_replay_frames.jsonl` sinh ra vào `/KLTN-ADAS/scripts/offline_replay_benchmark.py` -> bắt buộc đạt `UNIFIED MASTER ALL_PASS: True`.
4. **Chặng M4 — Thu nhận Đa nguồn, Âm thanh ISO & Ghi hộp đen (`adas_app/io/`)**:
   - Xây dựng `camera_grabber.py` (USB/CSI/Video/Folder + tự kết nối lại `CAMERA_RECONNECTING`), `audio_alert_worker.py` (tự sinh `.wav` + `cooldown` + khóa tĩnh) và `session_recorder.py` + `hardware_monitor.py`.
5. **Chặng M5 — Giao diện `PySide6` Đầy đủ 4 Wireframe & Cột Mục Tiêu Động 8 Dòng (`adas_app/ui/` & `web_headless/`)**:
   - Xây dựng `theme.py`, `engine_build_dialog.py`, `target_stack_tracker.py` (ghim `Lead [EGO]` dòng 2, xếp `Đang biến mất -> Gần -> Xa -> +N rất xa`, tô màu nền toàn thẻ theo ISO, `hysteresis 0.50 m`, `fade-out 0.60 s`, trần cứng `<= 8` dòng), `video_canvas_widget.py` (kéo thả vạch `Horizon / Hood`), 4 Tab điều khiển trong `panels/` (với công tắc độc lập Trong làn / Ngoài làn), chế độ `Cockpit Mode`, bảng phím tắt và tùy chọn `mjpeg_server.py`.
6. **Chặng M6 — Kiểm thử Tích hợp Đầu-Cuối, Đóng gói & Kiểm toán Quy tắc**:
   - Chạy `test_app_headless_smoke.py` trên cả 4 chế độ HUD và kiểm tra cập nhật nóng `.yaml`, hoàn thiện kịch bản đóng gói `deploy/` và chạy `python scripts/audit_adas_rules.py` đạt mã thoát `0` (`PASS`).

---

## 10. Danh Sách 12 Tiêu Chí Nghiệm Thu Ứng Dụng (`Application Acceptance Gates`)

Ứng dụng chỉ được công nhận hoàn thành khi vượt qua đầy đủ 12 tiêu chí kiểm định thực tế sau:
1. **Bảo toàn toán học 100%**: Chạy chế độ `--headless` trên 834 khung KITTI đạt `UNIFIED MASTER ALL_PASS == True` (`H1–H5`, `G1–G6`, `0002_stat_drift == 0.000 px`, `vru_draw_over == 0`, `true_S == 0`).
2. **Độ trễ thời gian thực**: Tổng thời gian AI E2E trung bình `<= 35.0 ms` (`>= 30 FPS`) trên GPU mục tiêu (Tesla T4 / RTX / Jetson Orin) và thời gian vẽ giao diện `UI <= 3.0 ms`.
3. **Không trễ bộ đệm Camera Live**: Độ trễ từ chuyển động thực trước ống kính tới hiển thị màn hình `< 80 ms` nhờ `LatestFrameSlot (maxsize = 1)`, không bị dồn ứ khung hình cũ khi thử làm tải nặng tạm thời.
4. **Hiệu lực cắt dải `Active Driving ROI Band` trên khung `16:9`**: Chạy video/camera `1920x1080` với `hood_cutoff_y_px < 1080` không bị dính điểm KLT vào nắp capo và giữ kích thước tensor Depth gọn nhẹ.
5. **Cập nhật nóng `.yaml` không giật hình**: Kéo thanh trượt `Horizon Y`, `Hood Y` và bật/tắt 11 công tắc lớp HUD phản hồi ngay ở khung kế tiếp, tệp `.yaml` lưu xuống đĩa an toàn không hỏng cú pháp.
6. **Hội tụ Tự cân chỉnh `Auto-FOE`**: Trên đoạn đường thẳng `v_ego >= 3.5 m/s`, thanh tiến độ `OnlineCameraCalibrator` tăng mượt lên `100%` và lưu đúng `horizon_y_px` vào `.yaml`.
7. **Đầy đủ 4 Chế độ HUD, Cột Mục Tiêu Động 8 Dòng Nền Màu ISO & Công tắc Trong/Ngoài Làn**: Hai công tắc `show_in_lane_objects_dist` và `show_out_of_lane_objects_dist` bật/tắt độc lập cả hộp 3D lẫn dòng thẻ tương ứng; toàn bộ thẻ tô màu nền trực tiếp theo cấp độ rủi ro ISO (không dùng chấm tròn màu); cột phải ghim đúng `Lead [EGO]` ở dòng 2, xếp liền mạch `Đang mờ biến mất -> Gần -> Xa -> +N rất xa (>35m)` không vượt quá `8` dòng kể cả dòng `FCW`; đầy đủ các phím tắt (`1..4, E, O, T, Space, Tab, C, R, M, S, F11`).
8. **Kỷ luật Âm thanh Cảnh báo ISO**: Phát đúng thứ tự ưu tiên `CRITICAL > CAUTION > LDW`, đúng chu kỳ `cooldown`, và im lặng hoàn toàn khi `is_ego_stationary == True`.
9. **Toàn vẹn Hộp đen (`REC`)**: Khi bấm `REC` rồi dừng, thư mục phiên xuất đủ 5 tệp (`hud_recording.mp4`, `pipeline_replay_frames.jsonl`, `per_frame_latency.csv`, `active_adas_config.yaml`, `session_manifest.json` + `SHA256SUMS.txt`).
10. **Khả năng chịu lỗi mất kết nối Camera**: Khi ngắt nguồn video/camera đột ngột, App chuyển sang trạng thái `CAMERA_RECONNECTING` không văng lỗi và tự chạy tiếp khi có tín hiệu lại.
11. **Ổn định bộ nhớ đường dài**: Mức RAM và VRAM đi ngang phẳng nhờ cơ chế dọn `TTL = 3.0 s` cho `track_id`, không tăng tịnh tiến theo thời gian.
12. **Tuân thủ Kiểm toán Dự án**: Toàn bộ mã nguồn và tài liệu vượt qua `python scripts/audit_adas_rules.py` với mã thoát `0` (`PASS`).
