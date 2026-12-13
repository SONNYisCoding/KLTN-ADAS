# KLTN-ADAS (`adas_app v1.0.0`) — Real-Time Monocular Collision & Lane Departure Warning Application

> **Language**: **English (`README.md`)** | [Tiếng Việt (`README_vn.md`)](README_vn.md)  
> **Step-by-Step User Guides**: [English (`docs/user_guide.md`)](docs/user_guide.md) ([PDF](docs/user_guide.pdf)) | [Tiếng Việt (`docs/user_guide_vn.md`)](docs/user_guide_vn.md) ([PDF](docs/user_guide_vn.pdf))

`adas_app/` is a self-contained, cross-platform **Only-Vision Real-Time Advanced Driver Assistance System (ADAS)** desktop and embedded application built for **Windows 10/11 (`x64`)** and **NVIDIA Jetson Orin Nano (`JetPack 5.x / 6.x — Linux aarch64`)**. Using a single forward-facing monocular RGB camera, it orchestrates three specialized perception models and a 3D cubic Clothoid kinodynamic fusion engine to deliver **ISO 15623-inspired Forward Collision Warning (FCW)** and **ISO 17361-inspired Lane Departure Warning (LDW)** within a strict real-time latency (`<= 35.0 ms`, `>= 30 FPS`) and edge memory (`< 2.0 GB VRAM`) budget.

| Desktop Engineering Split-View (`1440 x 840`) | In-Vehicle Fullscreen Cockpit Mode (`F11`) |
| :---: | :---: |
| ![Desktop Split-View HUD](docs/media/02_running_paused_controls.jpg) | ![Fullscreen Cockpit Mode](docs/media/07_cockpit_fullscreen_mode.jpg) |

---

## 1. Key Features & Safety Specifications

- **Decoupled `1 -> 3 -> 2 -> 4` Synergistic Perception**:
  - **Stage 1 (`Det + ByT`)**: NMS-free `YOLOv10s` (10 BDD100K traffic classes, `0.00 ms` NMS overhead) paired with a pure-NumPy **`StandaloneByteTracker`** (exact $O(N^2 M)$ Kuhn–Munkres assignment, zero `scipy` dependency).
  - **Stage 3 (`Dep + TTC`)**: `Depth Anything V2 Metric ViT-S` (`154 x 518` with `Active Driving ROI Band` cropping for `16:9` dashcams), 64-beam Velodyne LiDAR scale calibration (`20%` inner ROI inset), and **`1D Adaptive Kalman` + `Optical Looming`** TTC estimation.
  - **Stage 2 (`Lan`)**: Hybrid-anchor `UFLDv2 ResNet-18` (`{0, 1, 2, 3}` lanes from horizon to hood) stabilized with cubic `B-Spline + EMA` smoothing (`-71.4%` jitter).
  - **Stage 4 (`Fus`)**: `ClothoidDepthVOEngine v5.1` combining object-masked KLT + depth visual odometry, 5-lane cubic Clothoid trajectory $x(s) = \frac{1}{2}k_0 s^2 + \frac{1}{6}\gamma s^3$, Virtual Lane 2 (`VL2`) 3D curb synthesis, and online Huber **`Auto-FOE`** horizon self-calibration.
- **Clamped ISO Safety Thresholds & Alert Discipline**:
  - **FCW (ISO 15623-inspired)**: `fcw_ttc_critical_s = 1.60 s` (clamped `[0.80, 2.20] s`), `fcw_ttc_caution_s = 2.70 s` (clamped `[1.80, 4.00] s`, enforcing `critical <= caution - 0.20 s`).
  - **LDW (ISO 17361-inspired)**: `ldw_offset_thresh_m = 0.70 m` (`[0.35, 1.20] m`), `ldw_persist_time_s = 0.40 s` (`[0.10, 1.50] s`), with automatic `Standby` in unmarked wide intersections (`>= 12.0 m`).
  - **Stationary Mute & VRU Protection**: Locks corridor drift to `0.000 px`, silences audio alerts when `is_ego_stationary == True`, and enforces `vru_draw_over == 0`.
- **Operational Ergonomics**: Dark Automotive PySide6 GUI (`Desktop Split-View` & touch-friendly `F11` `Cockpit`), instant runtime **`EN` / `VI`** language switching, 8-row flush-aligned ISO Target Stack (`[EGO]` vs. `[OUT]`), interactive Horizon/Hood dragging, 5-file forensic Blackbox recording (`REC`), and headless `HTTP MJPEG` streaming (`:8080`).

### Verified Benchmark Summary (21 KITTI Tracking Sequences / `8,008` Frames, NVIDIA Tesla T4)

| Metric | Measured Result (`Tesla T4`) | Target / Gate | Status |
| :--- | :---: | :---: | :---: |
| **End-to-End AI Latency (`Mean` / `P95`)** | `25.98 ms` (`38.50 FPS`) / `29.52 ms` | `<= 35.0 ms` (`>= 30 FPS`) | **PASS** |
| **Peak GPU VRAM Footprint** | `1,738.88 MB` (`~1.70 GB`) | `< 2,048 MB` (`2.0 GB`) | **PASS** |
| **Adjacent-Lane False-FCW Suppression** | `98.73%` (`2,905 -> 37`) | Strict 3D Clothoid gating | **PASS** |
| **11-Gate Kinodynamic Oracle (`834f`)** | `0.000 px` stat. drift, `0` exit lag, `0` VRU draw-over | `UNIFIED MASTER ALL_PASS` | **PASS** |
| **Automated Application Test Suite** | `28/28 pytest PASSED` (`AG-01..AG-12`) | `100%` pass in CI | **PASS** |

---

## 2. System Architecture (5-Thread Zero-Queue-Lag Runtime)

To eliminate cumulative FIFO camera buffering latency, `adas_app` isolates capture, perception, rendering, audio, and disk recording across five decoupled workers connected by a lock-free **`LatestFrameSlot` (`maxsize = 1`, newest-frame-wins overwrite)** and immutable **`FrameRecord v1.0.0`** snapshots:

```text
[USB UVC / MIPI CSI-2 / Video / KITTI Folder]
                     │
                     ▼
        (1) CameraGrabberThread ──► LatestFrameSlot (maxsize=1, Drop-Oldest)
                                             │
                                             ▼
  ADASConfigManager (YAML) ──► (2) PerceptionWorkerThread (1 -> 3 -> 2 -> 4 + Clothoid v5.1)
  [Lock-Free ConfigSnapshot]                 │
                                             ├──► (3) MainWindow (PySide6 Qt6 GUI, 60 Hz)
                                             ├──► (4) AudioAlertWorker (ISO WAV + Cooldown + Mute Lock)
                                             ├──► (5) SessionRecorderWorker (5-File Blackbox + SHA-256)
                                             └──► [Optional] MJPEGStreamServer (Headless HTTP :8080)
```

---

## 3. Tech Stack & Hardware Acceleration Matrix

| Layer | Technologies & Libraries |
| :--- | :--- |
| **AI Perception & Tracking** | `YOLOv10s` (NMS-Free, 10 classes), `Depth Anything V2 Metric ViT-S`, `UFLDv2 ResNet-18`, Pure-NumPy `StandaloneByteTracker`, `ClothoidDepthVOEngine v5.1`, `OpenCV`, `NumPy` |
| **Inference & Acceleration** | Portable Mixed-FP16 `ONNX Opset 17`, `NVIDIA TensorRT` (`.engine` cache), `ONNX Runtime CUDA`, `ONNX Runtime DirectML` (DirectX 12), `PyTorch FP16` / `ORT-CPU` fallback, zero-copy `mmap` validator |
| **GUI, i18n & Telemetry** | `PySide6` (`Qt6`) Dark Automotive UI, runtime JSON i18n (`en.json`, `vi.json`), synthesized ISO WAV alerts, `NVML` / Jetson `sysfs` thermal monitor, `MJPEG` HTTP server |
| **Configuration & Packaging** | `PyYAML` (6-block atomic debounced save), `PyInstaller` (`--onedir`), PowerShell/Bash smart installers, Linux `systemd`, `pytest` (`28` tests) |

### Supported Deployment Targets (`adas_app/deploy/`)

| Target Profile | OS & Hardware | Primary Backend Routing | Packaging & Native Drivers |
| :--- | :--- | :--- | :--- |
| **`win-dml`** | Windows 10/11 `x64` (Intel Iris Xe / AMD Radeon / GTX 950M) | `ORT-DirectML` (DirectX 12) -> `ORT-CPU` | `setup_windows.ps1` + `package_release.py --target win-dml` (`.exe` + `.zip`, no CUDA Toolkit required) |
| **`win-rtx`** | Windows 10/11 `x64` (NVIDIA RTX, Compute Capability `>= 7.5`) | `TensorRT FP16` -> `ORT-CUDA` -> `ORT-CPU` | `requirements_win_nvidia.txt` + `package_release.py --target win-rtx` (`.engine` cache + NVML) |
| **`jetson-bundle`** | NVIDIA Jetson Orin Nano (`JetPack 5.x / 6.x`, `Linux aarch64`, `8 GB`) | `TensorRT FP16` (UFLDv2 FP32 guard) -> `ORT-CUDA` | `setup_jetson.sh` (`--system-site-packages`) + `jetson_max_perf.sh` + `kltn-adas.service` (MIPI CSI-2 NVMM) |

---

## 4. Detailed Directory Structure

```text
adas_app/
├── main.py                                  # Entry point (PySide6 GUI, --cockpit, --headless, --diagnose-gpu)
├── README.md                                # English documentation (this file)
├── README_vn.md                             # Vietnamese documentation mirror
├── configs/
│   ├── adas_default_config.yaml             # Default 6-block YAML schema (KITTI P2 calibrated)
│   └── profiles/
│       ├── kitti_p2_calibrated.yaml         # KITTI 1242x375 reference profile
│       ├── usb_dashcam_1080p_sedan.yaml     # 16:9 1080p USB dashcam + Active Driving ROI Band
│       └── jetson_csi_720p_suv.yaml         # Jetson MIPI CSI-2 720p SUV profile
├── core/
│   ├── contracts.py                         # Immutable FrameRecord v1.0.0, RawFramePacket, SourceConfig
│   ├── latest_frame_slot.py                 # Lock-free single-slot drop-oldest frame buffer (maxsize=1)
│   ├── config_manager.py                    # 6-block YAML hot-reload, ISO safety clamps & 300 ms atomic save
│   ├── perception_pipeline.py               # Stage 1->3->2->4 orchestrator, DepthTTCExtractor & Kalman/Looming
│   ├── clothoid_depth_vo.py                 # ClothoidDepthVOEngine v5.1 (Object-Masked KLT VO, VL2, Auto-FOE)
│   ├── corridor_geometry.py                 # 5-lane cubic Clothoid projection & strict in-lane gating
│   └── adas_config_hud.py                   # OpenCV HUD renderer (corridor carpet, lanes, 8-row ISO stack)
├── inference/
│   ├── backend_router.py                    # UnifiedInferenceBackend (TRT -> ORT-CUDA -> DirectML -> CPU + Gates)
│   ├── trt_engine_builder.py                # Native TensorRT FP16 builder & per-GPU .engine cache manager
│   ├── onnx_exporter.py                     # Mixed-FP16 ONNX Opset 17 exporter & zero-copy mmap inspector
│   └── standalone_bytetrack.py              # Pure-NumPy ByteTrack (exact O(N^2 M) Kuhn-Munkres, zero scipy)
├── io/
│   ├── camera_grabber.py                    # USB UVC / Jetson CSI GStreamer / Video / Folder + auto-reconnect
│   ├── audio_alert_worker.py                # Non-blocking ISO 15623/17361 WAV alerts + cooldown + stationary mute
│   ├── session_recorder.py                  # 5-file forensic Blackbox recorder (MP4, JSONL, Meta, SHA-256)
│   └── hardware_monitor.py                  # Cross-platform NVML GPU & Jetson thermal sysfs telemetry
├── ui/
│   ├── main_window.py                       # Dark Automotive PySide6 Split-View & F11 Cockpit MainWindow
│   ├── video_canvas_widget.py               # Interactive viewport (draggable Horizon/Hood guides)
│   ├── target_stack_tracker.py              # Stabilized 8-row ISO target stack (hysteresis & fade-out)
│   ├── engine_build_dialog.py               # Non-blocking cold-start TensorRT build & Warmup x10 dialog
│   ├── theme.py                             # Dark Automotive QSS palette (#0B0F19 / #151B2B)
│   ├── i18n.py                              # Runtime bilingual localization manager
│   ├── locales/                             # en.json, vi.json
│   └── panels/                              # source_hw_panel.py, calibration_panel.py, hud_layers_panel.py, safety_iso_panel.py
├── web_headless/
│   └── mjpeg_server.py                      # Lightweight HTTP MJPEG live HUD stream server (:8080)
├── models/
│   ├── exported_onnx/                       # 3 portable Mixed-FP16 .onnx weights + SHA256SUMS.txt
│   └── engine_cache/                        # Auto-generated GPU-specific TensorRT .engine plans
├── assets/sounds/                           # Synthesized ISO WAV audio alerts
├── recordings/                              # Blackbox REC session folders & GPU diagnostic logs
├── docs/
│   ├── user_guide.md / user_guide.pdf       # Comprehensive English User Guide
│   ├── user_guide_vn.md / user_guide_vn.pdf # Comprehensive Vietnamese User Guide
│   ├── HUONG_DAN_KIEM_TRA_GPU_GTX950M.md    # Optimus / GTX 950M DirectML GPU verification guide
│   ├── render_ui_replay_video_guide.md      # Offscreen 834-frame Desktop & Cockpit MP4 rendering guide
│   └── media/                               # 7 UI walkthrough screenshots (01_*.jpg .. 07_*.jpg)
├── deploy/
│   ├── setup_windows.ps1 / setup_jetson.sh  # Smart hardware-detecting environment installers
│   ├── build_windows_exe.ps1                # PyInstaller --onedir Windows executable builder
│   ├── package_release.py / .ps1            # 3-target packager (win-dml, win-rtx, jetson-bundle)
│   ├── jetson_max_perf.sh                   # MAXN power mode & static jetson_clocks lock
│   ├── kltn-adas.service                    # Linux systemd auto-start daemon for vehicle ignition
│   └── requirements_*.txt                   # Split requirements (win_igpu, win_nvidia, jetson)
└── tests/                                   # 7 pytest modules (28 tests) verifying AG-01..AG-12
    ├── test_contracts_and_yaml.py
    ├── test_latest_frame_slot.py
    ├── test_inference_m2.py
    ├── test_perception_pipeline_m3.py
    ├── test_io_m4.py
    ├── test_ui_m5.py
    └── test_app_headless_smoke.py
```

---

## 5. Prerequisites & Portable ONNX Models

### System Requirements
- **Python**: `3.10` or `3.11` (`x64` on Windows, `aarch64` on Jetson).
- **Memory**: `>= 8 GB` system RAM (`>= 2.0 GB` free GPU VRAM / unified memory for live inference).
- **OS / Drivers**: Windows 10/11 (DirectX 12 for `win-dml`; NVIDIA Driver + CUDA 12.x for `win-rtx`) or NVIDIA JetPack `5.x / 6.x` on Jetson Orin Nano.

### Required Mixed-FP16 ONNX Artifacts (`adas_app/models/exported_onnx/`)
Place the three portable `.onnx` files (plus `SHA256SUMS.txt`) into `adas_app/models/exported_onnx/` before running live inference:
1. `yolov10s_custom_640.onnx` — One-to-One NMS-Free `[1, 300, 6]` (10 BDD100K traffic classes).
2. `depth_anything_v2_vits_154x518.onnx` — Metric Outdoor ViT-S `[1, 3, 154, 518]` (compatible with `Active Driving ROI Band`).
3. `ufldv2_culane_r18_320x1600.onnx` — Hybrid-Anchor ResNet-18 `[1, 3, 320, 1600]` (automatic FP32 upcast protection for `RefineNet` on Jetson TRT).

---

## 6. Installation, Launch & CLI Reference

### 6.1. Windows 10/11 (`x64`)
Run the smart installer from the repository root (`/KLTN-ADAS/`):

```powershell
powershell -ExecutionPolicy Bypass -File .\adas_app\deploy\setup_windows.ps1
```
- **NVIDIA RTX (`Compute Capability >= 7.5`)**: Automatically installs `requirements_win_nvidia.txt` (`onnxruntime-gpu` CUDA/TensorRT).
- **Legacy NVIDIA (`GTX 950M`) / Intel Iris Xe / AMD Radeon**: Automatically installs `requirements_win_igpu.txt` (`onnxruntime-directml` via DirectX 12 + CPU fallback, zero CUDA Toolkit required).

Launch commands:
```powershell
# 1. Desktop Engineering Split-View (1440 x 840)
.\adas_app\.venv\Scripts\python.exe -m adas_app.main

# 2. In-Vehicle Fullscreen Cockpit Mode
.\adas_app\.venv\Scripts\python.exe -m adas_app.main --cockpit

# 3. Headless CLI replay exporting HUD MP4 & FrameRecord v1.0.0 JSONL
.\adas_app\.venv\Scripts\python.exe -m adas_app.main --headless --source <image_dir_or_video> --hud-preset ADAS_STANDARD --out-mp4 .\adas_app\recordings\demo_hud.mp4

# 4. GPU & 3-Model Startup Diagnostics (DirectML / CUDA / Optimus check)
.\adas_app\.venv\Scripts\python.exe -m adas_app.main --diagnose-gpu
```

### 6.2. NVIDIA Jetson Orin Nano (`JetPack 5.x / 6.x — aarch64`)

> **Mandatory Jetson Rule**: Never run `pip install opencv-python` on ARM64 — PyPI wheels overwrite JetPack's hardware-accelerated `OpenCV + GStreamer + NVMM` bindings. Always use `setup_jetson.sh` (`--system-site-packages`).

```bash
# 1. Create venv inheriting system TensorRT and GStreamer-enabled cv2
bash ./adas_app/deploy/setup_jetson.sh

# 2. Lock MAXN power mode and static clocks before road operation
sudo ./adas_app/deploy/jetson_max_perf.sh

# 3. Launch 7-inch touch Cockpit mode with MIPI CSI-2 720p SUV profile
./adas_app/.venv/bin/python3 -m adas_app.main --cockpit --config ./adas_app/configs/profiles/jetson_csi_720p_suv.yaml

# 4. Or run headless and monitor live HUD over Wi-Fi at http://<jetson-ip>:8080/
./adas_app/.venv/bin/python3 -m adas_app.main --headless --config ./adas_app/configs/profiles/jetson_csi_720p_suv.yaml --source csi://0 --mjpeg-host 0.0.0.0 --mjpeg-port 8080
```
To auto-start on vehicle ignition, copy `./adas_app/deploy/kltn-adas.service` to `/etc/systemd/system/` and run `sudo systemctl enable --now kltn-adas.service`.

### 6.3. Complete CLI Arguments Reference (`adas_app.main`)

| Flag | Default | Description |
| :--- | :---: | :--- |
| `--config <path>` | `configs/adas_default_config.yaml` | Path to a 6-block ADAS YAML profile |
| `--cockpit` | `False` | Launch PySide6 GUI directly in Fullscreen Cockpit mode (`F11`) |
| `--hud-preset <mode>` | `""` | Override startup HUD preset (`DRIVER_MINIMAL`, `ADAS_STANDARD`, `ENGINEERING_FULL`, `CUSTOM`) |
| `--headless` | `False` | Run without Qt GUI (requires `--source` or `--verify-kitti-replay`) |
| `--source <input>` | `""` | Image directory, video file, USB index (`0`), or Jetson CSI (`csi://0`) |
| `--out-jsonl <path>` | `recordings/pipeline_replay_frames.jsonl` | Output path for `FrameRecord v1.0.0` telemetry JSONL |
| `--out-mp4 <path>` | `""` | Optional output path for rendered HUD MP4 video |
| `--mjpeg-host` / `--mjpeg-port` | `127.0.0.1` / `0` | Bind host (`0.0.0.0` on LAN) and port (`8080`) for headless MJPEG streaming |
| `--warmup <N>` | `-1` (YAML) | Override cold-start warmup iterations (`10` default in YAML) |
| `--diagnose-gpu` / `--diag-out` | `False` | Probe DXGI/CUDA/DirectML GPUs, run 1-frame smoke pass, and save `gpu_init_diagnostic.log` |
| `--verify-kitti-replay` | `False` | Run deterministic 834-frame Stage-M3 KITTI fusion verification (`--ref-jsonl`, `--depth-npz`, `--kitti-root`) |

---

## 7. Multi-Target Release Packaging (`adas_app/deploy/package_release.py`)

```powershell
# Interactive target selector menu (1: win-dml, 2: win-rtx, 3: jetson-bundle)
python .\adas_app\deploy\package_release.py

# Or specify target directly:
python .\adas_app\deploy\package_release.py --target win-dml        # Windows x64 DirectML (.exe + .zip)
python .\adas_app\deploy\package_release.py --target win-rtx        # Windows x64 CUDA/TensorRT (.exe + .zip)
python .\adas_app\deploy\package_release.py --target jetson-bundle  # Linux aarch64 Jetson (.tar.gz)
```
Artifacts are written to `adas_app/releases/`, keeping `configs/`, `docs/`, `models/exported_onnx/`, `models/engine_cache/`, and `recordings/` external beside `KLTN_ADAS.exe` (with `Create_Desktop_Shortcuts.ps1`).

---

## 8. Configuration Schema, Blackbox Format & Keyboard Shortcuts

### 6-Block Atomic YAML Schema (`adas_default_config.yaml`)
1. `camera_hardware`: Resolution (`img_w`, `img_h`), `fps_nominal`, camera intrinsics (`f_u_px`, `f_v_px`, `c_u_px`, `c_v_px`, `dist_coeffs`).
2. `mounting_extrinsics`: `h_cam_m`, `horizon_y_px`, `sky_cutoff_y_px`, `hood_cutoff_y_px`, `auto_calibrate_horizon`, and LiDAR calibration (`lidar_alpha`, `lidar_beta`).
3. `vehicle_kinematics`: `vehicle_width_m`, lane width limits (`2.2–3.75 m`), `min_turn_radius_m`, `max_accel_mps2` (`6.0 m/s²`).
4. `safety_iso_thresholds`: Clamped FCW (`fcw_ttc_caution_s`, `fcw_ttc_critical_s`) and LDW (`ldw_offset_thresh_m`, `ldw_persist_time_s`) bounds, `track_ttl_seconds`, `curb_elevation_thresh_m`, `intersection_width_thresh_m`.
5. `hud_display`: `language` (`en`/`vi`), `preset_mode`, independent `[EGO]`/`[OUT]`/`L1`/`L2`/`VL2` toggles, 8-row target stack sorting/hysteresis, and audio switch.
6. `inference_acceleration`: `backend_priority`, `precision_mode` (`fp16_mixed`), `trt_workspace_mb`, `warmup_iterations` (`10`), `depth_top_crop_y_px`, `strict_depth_parity_check` (`MAE <= 0.04 m`), and `enable_speed_gate`.

### 5-File Forensic Blackbox Session (`REC` -> `recordings/session_<timestamp>/`)
Pressing `R` (or clicking `REC`) records five synchronized files asynchronously:
- `video.mp4` (annotated HUD video), `frames.jsonl` (`FrameRecord v1.0.0` per-frame telemetry), `events.jsonl` (FCW/LDW state transition log), `session_meta.json` (active config & hardware metadata), and `SHA256SUMS.txt` (cryptographic integrity manifest).

### Quick Keyboard Shortcuts

| Key | Action |
| :---: | :--- |
| `Space` | Pause / Resume live stream (`PAUSED` lets you toggle HUD layers on a frozen frame) |
| `F11` / `Esc` | Enter / Exit Fullscreen `In-Vehicle Cockpit` mode |
| `Tab` | Collapse / Expand the right-hand control dock (`Sidebar`) |
| `1`, `2`, `3`, `4` | Switch HUD Presets (`Driver Minimal`, `ADAS Standard`, `Engineering Full`, `Custom`) |
| `E` / `O` / `T` | Independently toggle `[EGO]` in-lane targets, `[OUT]` adjacent-lane targets, and the 8-row Target Stack |
| `C` | Trigger online `Auto-FOE` horizon self-calibration |
| `R` | Start / Stop 5-file Blackbox recording (`REC`) |
| `M` | Mute / Unmute ISO audio alerts |
| `S` | Save an annotated HUD snapshot to `recordings/` |

---

## 9. Automated Testing & Scientific Integrity Verification

From the repository root (`/KLTN-ADAS/`), run the full 28-case `pytest` suite (`AG-01..AG-12`) and static rule auditor:

```powershell
# 1. Run all 28 automated unit, integration, UI, and headless smoke tests
python -m pytest adas_app/tests/ -v

# 2. Run deterministic static scientific integrity audit (must exit 0 — PASS)
python scripts/audit_adas_rules.py
```

---

## 10. Troubleshooting & Safety Disclaimer

- **Missing `.onnx` weights on startup**: Ensure all three files in Section 5 exist inside `adas_app/models/exported_onnx/`.
- **NVIDIA Optimus laptops defaulting to iGPU**: Run `python -m adas_app.main --diagnose-gpu` and follow [`docs/HUONG_DAN_KIEM_TRA_GPU_GTX950M.md`](docs/HUONG_DAN_KIEM_TRA_GPU_GTX950M.md).
- **USB/CSI camera disconnection**: `CameraGrabberThread` transitions cleanly to `CAMERA_RECONNECTING`, mutes false audio alerts, and retries automatically without crashing.
- **Advisory Only (SAE Level-0 Disclaimer)**: `adas_app` provides visual and acoustic driver warnings only and **does not** interface with vehicle CAN-bus braking or steering actuators. The human driver retains full legal and operational responsibility for vehicle control at all times.
