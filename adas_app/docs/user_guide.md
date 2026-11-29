# KLTN-ADAS User Guide — Step-by-Step Operation Manual

> **Language**: **English** | [Tiếng Việt](user_guide_vn.md)  
> **Application**: `adas_app` v1.0.0 — Only-Vision Real-Time Collision & Lane Warning System (Windows x64 & NVIDIA Jetson Orin Nano)

---

## Table of Contents
1. [Prerequisites & Launching the Application](#1-prerequisites--launching-the-application)
2. [Step 1 — Select Profile, Language & Input Video Source](#2-step-1--select-profile-language--input-video-source)
3. [Step 2 — Start & Initialize the Inference Engine](#3-step-2--start--initialize-the-inference-engine)
4. [Step 3 — Monitor Live Perception, Pause/Resume & Understand the HUD](#4-step-3--monitor-live-perception-pauseresume--understand-the-hud)
5. [Step 4 — Camera & Vehicle Calibration (`Calib` Tab)](#5-step-4--camera--vehicle-calibration-calib-tab)
6. [Step 5 — Customize HUD Presets & 3D Target Stack (`HUD` Tab)](#6-step-5--customize-hud-presets--3d-target-stack-hud-tab)
7. [Step 6 — Adjust ISO Safety Thresholds (`Safety` Tab)](#7-step-6--adjust-iso-safety-thresholds-safety-tab)
8. [Step 7 — In-Vehicle Fullscreen Cockpit Mode (`F11`)](#8-step-7--in-vehicle-fullscreen-cockpit-mode-f11)
9. [Step 8 — Blackbox Recording (`REC`), Snapshots & Headless CLI](#9-step-8--blackbox-recording-rec-snapshots--headless-cli)
10. [Keyboard Shortcuts Quick Reference](#10-keyboard-shortcuts-quick-reference)

---

## 1. Prerequisites & Launching the Application

Before launching the desktop interface, make sure:
1. Your environment is installed using the platform bootstrapper:
   - **Windows 10/11 (`x64`)**: Run `.\adas_app\deploy\setup_windows.ps1` (auto-selects `onnxruntime-gpu` on NVIDIA RTX or `onnxruntime-directml` on DirectX 12 laptops).
   - **NVIDIA Jetson Orin Nano (`JetPack 5.x / 6.x`)**: Run `bash ./adas_app/deploy/setup_jetson.sh` and `sudo ./adas_app/deploy/jetson_max_perf.sh`.
2. The three portable `.onnx` model files (`yolov10s_custom_640.onnx`, `depth_anything_v2_vits_154x518.onnx`, `ufldv2_culane_r18_320x1600.onnx`) are staged inside `adas_app/models/exported_onnx/`.

Launch the Desktop Engineering Split-View window:
```bash
python -m adas_app.main
```
Or launch directly into In-Vehicle Fullscreen Cockpit mode:
```bash
python -m adas_app.main --cockpit
```

---

## 2. Step 1 — Select Profile, Language & Input Video Source

When `KLTN-ADAS` opens in the ready (`STOPPED`) state, only the green **`▶ START`** button is active while **`⏸ PAUSE`** and **`■ STOP`** remain dimmed to prevent accidental clicks.

![Source and Hardware Tab](media/03_tab_source_hardware.jpg)

1. **Choose a Vehicle / Camera Profile** (Top Bar — `Profile`):
   - `kitti_p2_calibrated`: Academic benchmark profile (`1242 x 375`, `10 Hz`, KITTI calibrated P2 intrinsics).
   - `usb_dashcam_1080p_sedan`: Standard `16:9` `1920 x 1080` USB dashcam on a sedan (`h_cam = 1.28 m`, `hood_cutoff_y_px = 880`).
   - `jetson_csi_720p_suv`: Jetson MIPI CSI-2 `1280 x 720` camera on an SUV (`h_cam = 1.68 m`, `hood_cutoff_y_px = 590`).
2. **Choose Interface Language** (Top Bar — `Lang`):
   - Default is **`EN — English`**. Switch to **`VI — Tiếng Việt`** at any time without restarting the application; your choice is saved automatically in the active `.yaml` configuration and preserved when switching vehicle profiles.
3. **Configure Input Source** (Right Sidebar -> **`Source`** tab -> `INPUT VIDEO SOURCE`):
   - **Source type**: Choose between `USB Camera (UVC)`, `Jetson CSI Camera (NVMM)`, `Video File (.mp4 / .avi)`, or `Image Folder / KITTI Seq`.
   - **Device / Path**: Enter a camera index (e.g., `0`) or click **`Browse...`** to pick a video file or image folder.
   - **Resolution**: Set requested capture width × height (applies to live USB/CSI cameras).
   - **Native FPS pacing**: Keep checked for realistic playback speed on recorded videos/image folders; uncheck to benchmark maximum throughput.
   - **Loop video playback**: Automatically restart playback when the video or image sequence reaches the end.
4. **Select GPU Acceleration Backend** (`GPU ACCELERATION BACKEND`):
   - Keep **`Auto Optimal (TRT -> CUDA -> DirectML)`** for automatic hardware routing, or pin a specific backend (`TensorRT`, `ONNX CUDA`, or `ONNX DirectML`).
   - Use **`Verify / Rebuild Engine`** whenever you upgrade GPU drivers or replace `.onnx` weights.
5. **Monitor Latency Budget** (`REAL-TIME LATENCY BUDGET`):
   - The stacked horizontal bar breaks down per-stage AI latency (`Det`, `ByT`, `Dep`, `TTC`, `Lan`, `Fus`) against the vertical red **`35.0 ms`** real-time budget line (`>= 30 FPS` target on GPU).

---

## 3. Step 2 — Start & Initialize the Inference Engine

Click the green **`▶ START`** button on the Top Bar. On the first run for a given GPU/profile, the **Real-Time Inference Engine Initialization** dialog opens while models load and warm up on a background thread (keeping the UI responsive):

![Inference Engine Initialization and Warmup](media/01_engine_init_warmup.jpg)

1. **`[1/4] YOLOv10s BDD100K (one2one)`**: Loads the NMS-free object detector (`[1, 300, 6]`).
2. **`[2/4] DepthAnythingV2 ViT-S`**: Loads the metric monocular depth estimator (`[1, 3, 154, 518]`).
3. **`[3/4] StandaloneUFLDv2 ResNet-18`**: Loads the hybrid-anchor lane detector (`[1, 3, 320, 1600]`).
4. **`[4/4] Running Full-Pipeline Warmup x10...`**: Executes 10 warmup passes to eliminate first-frame allocation spikes.
   - On TensorRT GPUs (RTX / Jetson Orin Nano), `.engine` compilation runs **once** and is cached in `adas_app/models/engine_cache/`.
   - Click **`Fallback to ONNX Runtime`** if you prefer to skip TensorRT compilation temporarily, or **`Cancel`** to abort startup.

---

## 4. Step 3 — Monitor Live Perception, Pause/Resume & Understand the HUD

Once initialization completes, live perception starts immediately:

![Live Running and Paused Controls with ISO HUD](media/02_running_paused_controls.jpg)

### 4.1. Transport Controls & Status Indicators
- **`● RUNNING`** (dimmed emerald pill): Indicates the perception pipeline is active.
- **`⏸ PAUSE`** / **`▶ RESUME`** (turns bright amber when paused; shortcut `Space`): Pauses recorded video or image sequences. While paused, toggling any HUD layer or dragging calibration guides **re-renders the frozen frame immediately**.
- **`■ STOP`** (vivid red when active): Stops capture and inference cleanly, silences audio alerts, and re-enables **`▶ START`**.
- **`🔊 ON` / `🔇 MUTE`** (shortcut `M`): Toggles ISO 15623 / 17361 audio alerts (`FCW_CRITICAL > FCW_CAUTION > LDW_WARNING`). Alerts auto-silence when the ego vehicle is stationary.
- **Latency Pill Badge** (top-right): Color-coded by end-to-end AI latency — Green (`<= 35 ms`), Amber (`35–80 ms`), or Red (`> 80 ms`, e.g., when running on CPU fallback without GPU acceleration).

### 4.2. Reading the HUD Overlay
- **Top 2-Row Engineering Banner**: Displays sequence/frame ID, end-to-end AI latency & FPS, estimated ego speed (`v`), clothoid curve radius (`R`), free-space width (`FS`), per-stage timing breakdown, lead vehicle distance/TTC, and lateral lane offset.
- **Ego Safety Corridor & Lanes**:
  - Semi-transparent green carpet with cyan borders: Kinodynamic Clothoid safe ego corridor (turns orange on virtual-edge encroachment).
  - Dashed white centerline: Clothoid trajectory center.
  - Green / Yellow / Magenta curves: Physical Left (`Lane 1`), Physical Right (`Lane 2`), and Depth-based Virtual Right Edge (`VL2`).
- **Unified Right-Side Target Stack (Flush-Aligned `<= 8` Rows)**:
  - **Row 1 (`FCW | LDW` Badge)**: Overall collision & lane-departure risk (`SAFE` green, `CAUTION / WARNING_LEFT / WARNING_RIGHT` amber, `CRITICAL_BRAKE` red).
  - **Rows 2–8 (Dynamic Target Cards)**: Identical width (`rx0..rx1`), height (`28 px`), and font size as Row 1:
    - **In-lane `[EGO]` cards**: Color-coded by ISO 15623 risk (Red = Critical Brake, Amber = Caution, Green = Safe) with crisp white text; highest-risk Lead `[EGO]` is pinned at Row 2.
    - **Close side `[OUT]` cards (`<= 8.5 m`)**: Side-awareness yellow background (e.g., `OUT | Car #16  7.2m`) alerting nearby cut-in or passing vehicles.
    - **Mid/Far `[OUT]` cards (`8.5–35 m`) & Overflow Summary (`+N far targets (>35m)`)**: High-opacity dark background (`alpha = 0.90`, borderless) with bright green **`#4ADE80`** text for clear daylight contrast.

---

## 5. Step 4 — Camera & Vehicle Calibration (`Calib` Tab)

Open the **`Calib`** tab whenever mounting the camera on a new vehicle or dashcam position:

![Calibration Tab](media/04_tab_calibration.jpg)

1. **Auto-FOE Horizon Calibrator**:
   - Check **`Show Horizon / Hood guides (Key C)`** to overlay the yellow Horizon/FOE crosshair and orange Hood Mask line directly on the video.
   - You can **drag the Horizon/FOE line or Hood line directly with your mouse** on the video canvas!
   - Click **`🎯 Start Auto-FOE`** and drive straight at `>= 13 km/h` (`>= 3.5 m/s`); the progress bar converges to `100%` automatically from static road optical flow rays.
2. **Extrinsics & Vehicle Parameters (`EXTRINSICS · VEHICLE`)**:
   - **`Horizon Y (px)`** & **`Center FOE X`**: Fine-tune vanishing point via slider or spinbox (updates live with zero restart).
   - **`Hood cutoff Y`**: Set above the visible vehicle hood on `16:9` dashcams so KLT visual odometry and depth cropping never sample the static hood.
   - **`Cam height (m)`**, **`Ego width (m)`**, **`Cam lateral (m)`**: Enter physical camera height above asphalt, vehicle width, and lateral offset from vehicle centerline.
   - **`HFOV (deg)` + `Est. f_u`**: Enter your camera's horizontal field of view and click **`Est. f_u`** to automatically compute the pinhole focal length `f_u_px`.
3. **Save or Reset**:
   - Click **`💾 Save YAML`** to flush changes immediately (auto-save also runs after 300 ms debounce), or **`↺ Defaults`** to restore factory KITTI defaults.

---

## 6. Step 5 — Customize HUD Presets & 3D Target Stack (`HUD` Tab)

Switch to the **`HUD`** tab (or use the Top Bar radio buttons / keys `1`–`4`) to tailor visual clutter for driving vs. engineering analysis:

![HUD Layers Tab](media/05_tab_hud_layers.jpg)

1. **4 Quick HUD Presets (`KEYS 1..4`)**:
   - **`1. Minimal`**: Clean driver-focused view — ego safety corridor, in-lane targets only, and warning badges only when an alert triggers.
   - **`2. Standard`**: Balanced ADAS view — physical/virtual lanes, ego corridor, compact speed/curve pill, and in-lane targets.
   - **`3. Full Tech`**: Complete engineering telemetry — 2-row timing banner, all lane overlays, and both `[EGO]` + `[OUT]` 3D objects.
   - **`4. Custom`**: Automatically activated whenever you toggle any individual layer below.
2. **3D Objects & Target Stack (`E / O / T`)**:
   - **`In-lane [EGO] + ISO TTC (E)`**: Independently show/hide in-lane 3D boxes, distance/TTC pills, and `[EGO]` stack rows.
   - **`Out-of-lane [OUT] side alert (O)`**: Independently show/hide out-of-lane boxes, bright green distance pills, and `[OUT]` stack rows.
   - **`Target stack <= 8 rows (T)`**: Show/hide the right-side target list column.
   - **`Stack order`**: Choose `Pin Lead EGO + Near -> Far` (recommended), `Near -> Far`, or `Far -> Near`.
3. **Lanes & Corridor / Telemetry & ISO Alerts**:
   - Individually toggle `Lane 1`, `Lane 2`, `VL2`, corridor fill, corridor borders, Clothoid centerline, top banner, compact kinematics pill, `[FCW | LDW]` badge, and emergency audio alerts (`Key M`).

---

## 7. Step 6 — Adjust ISO Safety Thresholds (`Safety` Tab)

Open the **`Safety`** tab to tune warning sensitivity within safe clamped engineering bounds:

![Safety ISO Tab](media/06_tab_safety_iso.jpg)

1. **Collision Warning (`ISO 15623`)**:
   - **`Critical brake TTC (s)`** (default `1.60 s`, range `0.80–2.20 s`): Time-to-Collision threshold triggering Level-2 `CRITICAL_BRAKE` red alert and rapid triple-beep audio.
   - **`Early caution TTC (s)`** (default `2.70 s`, range `1.80–4.00 s`): Time-to-Collision threshold triggering Level-1 `CAUTION` amber alert. The validator automatically enforces `Critical TTC <= Caution TTC - 0.20 s`.
2. **Lane Departure & Curb (`ISO 17361`)**:
   - **`LDW offset thresh (m)`** (default `0.70 m`): Lateral centerline deviation threshold for lane-departure warnings.
   - **`Confirm persist (s)`** (default `0.40 s`): Minimum continuous persistence duration to suppress transient false alarms.
   - **`3D curb height (m)`** (default `0.14 m`): Minimum vertical elevation jump in 3D depth geometry to detect road curbs (`VL2`).
3. Click **`↺ Restore ISO Defaults`** at any time to revert all safety thresholds to standard ISO values.

---

## 8. Step 7 — In-Vehicle Fullscreen Cockpit Mode (`F11`)

For in-vehicle testing on a laptop or a 7-inch touch display connected to NVIDIA Jetson Orin Nano, click **`⛶ Cockpit (F11)`** (or press **`F11`**):

![In-Vehicle Fullscreen Cockpit Mode](media/07_cockpit_fullscreen_mode.jpg)

- Hides the desktop Top Bar and Right Sidebar so the road view fills the screen.
- Displays a high-contrast **`>= 48 px`** touch-friendly bottom bar with one-tap controls:
  - **`▶ START` / `■ STOP`**: Start or stop perception directly from Cockpit mode.
  - **`HUD:FULL ⟳`**: Cycle through all 4 HUD presets (`MIN -> STD -> FULL -> CUST`).
  - **`EGO:ON`** / **`OUT:ON`**: Instant toggle of in-lane and out-of-lane object displays.
  - **`🎯 FOE`**: Start Auto-FOE horizon calibration.
  - **`● REC`** & **`🔊`**: Start/stop blackbox recording and mute/unmute audio.
  - **`FPS | GPU Temp`** & **`⚙ Exit`**: Live performance readout and one-tap return to Desktop Split-View (or press **`Esc`** / **`F11`**).

---

## 9. Step 8 — Blackbox Recording (`REC`), Snapshots & Headless CLI

### 9.1. Blackbox Recording (`● REC` or Key `R`)
Click **`● REC`** while running to record an asynchronous 5-file forensic session bundle under `adas_app/recordings/session_YYYYMMDD_HHMMSS/`:
- `hud_recording.mp4`: Rendered HUD video stream.
- `pipeline_replay_frames.jsonl`: Full `FrameRecord v1.0.0` per-frame telemetry.
- `per_frame_latency.csv`: Per-stage timing log (`det, byt, dep, ttc, lan, fus, ui`).
- `active_adas_config.yaml`: Exact snapshot of the active configuration.
- `session_manifest.json` + `SHA256SUMS.txt`: Session metadata and cryptographic integrity checksums.

### 9.2. Instant Snapshot (Key `S`)
Press **`S`** at any time to save the current rendered HUD frame (`.png`) alongside its JSON telemetry into `adas_app/recordings/`.

### 9.3. Headless CLI & Jetson MJPEG Web Streaming
For unattended logging or headless NVIDIA Jetson operation (viewable in any browser over Wi-Fi at `http://<jetson-ip>:8080/`):
```bash
# Headless batch processing with HUD video export
python -m adas_app.main --headless --source <video_or_image_dir> --hud-preset ADAS_STANDARD --out-mp4 adas_app/recordings/demo.mp4

# Headless Jetson CSI live stream over HTTP MJPEG
python3 -m adas_app.main --headless --config adas_app/configs/profiles/jetson_csi_720p_suv.yaml --source csi://0 --mjpeg-host 0.0.0.0 --mjpeg-port 8080
```

---

## 10. Keyboard Shortcuts Quick Reference

| Key | Action |
| :---: | :--- |
| `Space` | Pause / Resume video or image-sequence playback |
| `F11` | Toggle In-Vehicle Fullscreen Cockpit Mode |
| `Esc` | Exit Cockpit Mode back to Desktop Split-View |
| `Tab` | Collapse / Expand the Right Control Sidebar |
| `1` / `2` / `3` / `4` | Switch HUD Preset (`Minimal` / `Standard` / `Full Tech` / `Custom`) |
| `E` | Toggle In-Lane `[EGO]` 3D objects & ISO TTC display |
| `O` | Toggle Out-of-Lane `[OUT]` side-awareness objects & labels |
| `T` | Toggle Right-Side Dynamic Target Stack (`<= 8` rows) |
| `C` | Toggle draggable Horizon / Hood Calibration Guides |
| `R` | Start / Stop 5-file Blackbox Recording (`REC`) |
| `M` | Mute / Unmute ISO Emergency Audio Alerts |
| `S` | Save Instant HUD Snapshot (`.png` + `.json`) |
