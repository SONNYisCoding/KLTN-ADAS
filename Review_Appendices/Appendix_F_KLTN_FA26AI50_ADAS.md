## **Appendix F. Edge-GPU Experimental Investigation and Cross-Platform Deployment (`KLTN-FA26AI50-ADAS` on Kaggle Tesla T4, Windows, and Jetson Orin Nano)**

This appendix documents the parallel Edge-GPU experimental and cross-platform software deployment track (**`KLTN-FA26AI50-ADAS`**) of the capstone project *"Real-time Vision-Based Lane Detection, Object Detection, and Collision Warning System for Driver Assistance"*. Whereas Chapters I–VII and Appendices A–E focus on the smartphone NPU (`Snapdragon 778G Hexagon HTP`) and geometric range-estimation pipeline, `KLTN-FA26AI50-ADAS` investigates whether three specialized modern neural architectures—NMS-free object detection (`YOLOv10s`), hybrid-anchor lane detection (`UFLDv2 ResNet-18`), and dense foundation monocular metric depth (`Depth Anything V2 Metric ViT-S`)—can execute concurrently with a 3D cubic Clothoid kinodynamic fusion engine (`ClothoidDepthVOEngine v5.1`) inside a strict automotive real-time envelope ($\le 35.0\text{ ms}$, $\ge 30\text{ FPS}$, $< 2.0\text{ GB}$ VRAM) on an inference-class GPU (**Kaggle NVIDIA Tesla T4, 16 GB**) for direct deployment onto **Windows 10/11 `x64` (`DirectML` and `CUDA/TensorRT`)** and **NVIDIA Jetson Orin Nano (`JetPack 6 aarch64`)**.

All quantitative metrics in this appendix are derived from full-dataset empirical executions without heuristic frame slicing: 100-epoch multi-generation detector training on 10-class `BDD100K` across three random seeds (`17, 29, 43`), 9-scenario `CULane` parity testing, 1,000-image `KITTI Depth` + 64-beam Velodyne LiDAR cross-validation, 9-variant on-GPU ablation and 11-gate differential verification across the canonical 834-frame `KITTI` subset (`Sequences 0000, 0001, 0002`), and 100% end-to-end evaluation across all 21 `KITTI Tracking` sequences (`8,008` continuous frames). Published external numbers are marked `[Ref]` to separate literature references from measured `Tesla T4` outputs.

---

### **F.1 Architectural Positioning, Hardware Scope, and Benchmark Datasets**

#### ***F.1.1 Complementarity Within the Capstone Project***

In entry-level passenger vehicles, aftermarket dashcams, and embedded edge compute boxes (`8 GB` unified memory), camera-only Advanced Driver Assistance Systems (ADAS) face a structural trade-off between **smartphone NPU efficiency** and **dense 3D metric geometry**. Single-backbone panoptic driving models (`YOLOP`, `HybridNets`, `YOLOPv2`) predict 2D boxes and drivable masks rapidly, yet omit physical distance in meters ($Z$), preventing ISO 15623 Time-to-Collision (`TTC`) computation. Conversely, geometric pinhole height estimators ($Z = f \cdot H / h$) run lightly on mobile processors but cannot reconstruct dense 3D road-surface elevation, virtual curbs when paint markings fade, or depth-coupled visual odometry on curved urban streets.

`KLTN-FA26AI50-ADAS` addresses this gap by orchestrating decoupled task-specific perception networks with heterogeneous runtime compilation (`TensorRT FP16`, `ONNX Runtime CUDA`, `ONNX Runtime DirectML`, and `PyTorch FP16` governed by automated numerical parity and speed gates). Table F.1.1 summarizes how `KLTN-FA26AI50-ADAS` complements the mobile/PC track reported in the main body.

Table F.1.1. Architectural and deployment comparison between the main report track and the `KLTN-FA26AI50-ADAS` Edge-GPU extension track.

| Dimension | Main Report Track (Chapters IV–VI) | `KLTN-FA26AI50-ADAS` Extension Track (Appendix F) |
| :--- | :--- | :--- |
| **Primary Hardware & Deployment Targets** | Android Smartphone (`Galaxy A73`, `Hexagon HTP` QDQ) & PC (`RTX 5060 Ti` WSL2) | **Kaggle `NVIDIA Tesla T4` (`16 GB`)** validation for **Windows `x64` (`win-dml`, `win-rtx`)** & **NVIDIA Jetson Orin Nano (`JetPack 6 aarch64`)** |
| **Object Detection & MOT (Subsystem 1)** | `YOLO11n (D-d)` / `YOLOv8s (D1)` (`BDD100K` RFS) + tracker | **NMS-Free `YOLOv10s` (`BDD100K` 100 ep, 10 classes)** + pure-NumPy **`StandaloneByteTracker` (`low_thresh = 0.30`)** |
| **Lane Detection & LDW (Subsystem 2)** | `UFLDv2` student distilled from `CLRNet-R18` + `C16` line-type CNN | **`UFLDv2 ResNet-18` (`CULane` hybrid anchors `{0,1,2,3}`)** + `B-Spline + EMA` temporal smoother + ISO 17361 lateral offset |
| **Distance & TTC Estimation (Subsystem 3)** | Pinhole box-height geometry ($Z = f \cdot H / h$, `L1/L2`) + `EKF-h` | **Dense Metric `Depth Anything V2 ViT-S` (`24.8M`)** + 64-beam LiDAR calibration + `20%` ROI inset + **`1D Adaptive Kalman` & `Optical Looming`** |
| **Corridor Gating & Fusion Engine** | 2D ego-lane polygon lead selection + `S12` map/divider gate | **3D `ClothoidDepthVOEngine v5.1`**: Object-masked KLT + Depth VO, cubic Clothoid $x(s)$, Virtual Lane 2 (`VL2`), online Huber `Auto-FOE` |
| **Packaged Software Artifact** | Android mobile prototype + offline evaluation scripts | **`adas_app v1.0.0`** (`PySide6` Desktop Split-View & Fullscreen Cockpit, EN/VI i18n, 5-file `SHA-256` Blackbox `REC`, Headless `MJPEG`) |

Source: synthesized from Chapter I (`Table 1.1`), Chapter III (`Table 3.2`), and Chapter V (`Table 5.2`) of the `KLTN-FA26AI50-ADAS` engineering documentation.

#### ***F.1.2 Public Automotive Benchmarks and Zero-Slicing Protocol***

To prevent single-dataset overfitting and evaluate cross-dataset generalization honestly, four public automotive datasets are employed across subsystem training, metric calibration, and full-sequence integration (Table F.1.2).

Table F.1.2. Public automotive datasets utilized in the `KLTN-FA26AI50-ADAS` experimental track.

| Dataset | Role in `KLTN-FA26AI50-ADAS` | Resolution & Modality | Evaluation Scope & Partition Protocol |
| :--- | :--- | :--- | :--- |
| **BDD100K** | Subsystem 1 multi-generation YOLO training & validation | `1280 x 720` RGB (`-> 640 x 640` letterbox) | 10 urban traffic classes (`pedestrian`, `rider`, `car`, `truck`, `bus`, `train`, `motorcycle`, `bicycle`, `traffic light`, `traffic sign`); `100` epochs training & full validation split. |
| **CULane** | Subsystem 2 `UFLDv2-R18` accuracy & FP16 parity | `1640 x 590` RGB (`-> 320 x 1600` crop/resize) | 9 driving scenarios (`Normal`, `Crowded`, `Dazzle`, `Shadow`, `No line`, `Arrow`, `Curve`, `Cross`, `Night`); `315`-frame stratified FP16 parity split vs. `34,680`-frame `[Ref]` test set. |
| **KITTI Depth / Velodyne 64-Beam** | Subsystem 3 `DA-V2 ViT-S` metric LiDAR calibration | `1242 x 375` RGB + 64-beam LiDAR ground truth | `1,000`-image standalone depth benchmark (`518 px` short-edge) + `4,294` full-resolution object–LiDAR pairs for Ordinary Least Squares (OLS) scale verification. |
| **KITTI Tracking + OXTS GPS/IMU** | Cross-dataset MOT, VO, 3D FCW, 9-variant ablation & 11-gate oracle | `1242 x 375` RGB + 3D GT + OXTS @ `10.0 Hz` (`dt = 0.10 s`) | **100% of all 21 sequences (`8,008` continuous frames: 5 `VKITTI-Overlap` + 16 `Strict-OOD`)** for E2E latency, MOT, OXTS VO, zero-leakage depth & 3D FCW; canonical `Sequences 0000, 0001, 0002` (`834` frames) for 9-variant ablation & 11-gate kinodynamic verification. |

Source: `KLTN-FA26AI50-ADAS` dataset specification (`Table 4.1`); zero heuristic frame slicing enforced by `scripts/audit_adas_rules.py`.

---

### **F.2 Decoupled Synergistic Architecture (`1 -> 3 -> 2 -> 4`) and 3D Clothoid Fusion**

#### ***F.2.1 Four-Stage Execution Topology***

Rather than merging incompatible perception heads onto one shared encoder—where bounding-box classification gradients compete with dense pixel regression—`KLTN-FA26AI50-ADAS` executes perception in a deterministic **4-Stage Synergistic Flow (`1 -> 3 -> 2 -> 4`, `synergistic_v3`)** illustrated in Figure F.2.1:

1. **Stage 1 — Object Detection & Multi-Object Tracking (`Det + ByT`)**: `YOLOv10s` predicts duplicate-free 2D bounding boxes across 10 traffic classes in a single forward pass without Non-Maximum Suppression (NMS). `StandaloneByteTracker` maintains persistent track identities (`track_id`) and produces a dynamic foreground object mask.
2. **Stage 3 — Monocular Metric Depth & TTC (`Dep + TTC`)**: `Depth Anything V2 Metric ViT-S` generates a dense metric depth map (`0.5–80.0 m`). Tracked boxes from Stage 1 query trimmed inner ROIs on this depth map to compute LiDAR-calibrated physical distance $Z_{\text{calib}}$, closing speed $v_{\text{closing}}$, and `TTC`.
3. **Stage 2 — Hybrid-Anchor Lane Detection (`Lan`)**: `UFLDv2 ResNet-18` decodes physical ego-lane (`L1, L2`) and outer-lane (`{0, 1, 2, 3}`) anchors from horizon to vehicle hood, stabilized temporally via cubic `B-Spline` fitting and Exponential Moving Average (`EMA`).
4. **Stage 4 — 3D Clothoid Geometry Fusion & ISO Safety Engine (`Fus`)**: `ClothoidDepthVOEngine v5.1` masks out all Stage 1 dynamic boxes before running sparse KLT optical flow over the Stage 3 metric depth map to recover ego speed $v_{\text{ego}}$, yaw rate $\omega$, 3D road-plane elevation, Virtual Lane 2 (`VL2`) right curbs, and a 5-lane cubic Clothoid driving corridor for strict in-lane ISO 15623 (FCW) and ISO 17361 (LDW) decision gating.

![Decoupled Synergistic Master Pipeline Architecture](./media/fig_arch_01_master_pipeline.png)

*Figure F.2.1. Decoupled synergistic monocular architecture (`1 -> 3 -> 2 -> 4` perception-to-safety pipeline) of `KLTN-FA26AI50-ADAS` validated on NVIDIA Tesla T4 (`8,008` KITTI frames).*

Source: `KLTN-FA26AI50-ADAS` system architecture specification (`Figure 4.1`).

#### ***F.2.2 Core Mathematical Formulations***

1. **Active Driving ROI Band & 20% Inset Linear LiDAR Calibration**:
   On panoramic `KITTI` frames (`1242 x 375`, aspect `3.31:1`), images resize directly to `[1, 3, 154, 518]` (`max_edge = 518`, divisible by ViT patch size `14`). On `16:9` consumer dashcams (`1920 x 1080`), an **Active Driving ROI Band** `[depth_top_crop_y_px : hood_cutoff_y_px]` (for example `[260:880]`) crops uninformative sky and the static ego hood prior to `154 x 518` inference, preserving native aspect ratio without re-exporting ONNX weights. For each tracked object bounding box $[x_1, y_1, x_2, y_2]$, background border bleeding is suppressed via asymmetric inner cropping (`inset_x = 0.20`, `inset_top = 0.10`, `inset_bottom = 0.25`), and calibrated metric depth is computed as:
   $$Z_{\text{calib}} = s_f \cdot \left(\alpha \cdot \operatorname{median}\!\left(Z_{\text{pred}}(\mathcal{R}_{\text{ROI}})\right) + \beta\right)$$
   where $s_f = f_u / f_{\text{ref}}$ scales for camera focal length, $(\alpha, \beta) = (0.997823,\; 0.059170)$ for full-resolution (`518 px` short-edge) standalone inference (`4,294` Velodyne LiDAR pairs), and $(\alpha, \beta) = (0.6434,\; -0.0897)$ for compressed `154 x 518` real-time inference fitted strictly on the 5 `VKITTI-Overlap` sequences with zero test leakage onto the 16 `Strict-OOD` sequences (5-fold sequence-disjoint Huber cross-validation confirms $\alpha \in [0.648, 0.665]$).

2. **1D Adaptive Kalman Filter & Optical Looming Auxiliary Estimator**:
   Each active `track_id` maintains a 2-state constant-velocity kinematic filter $\mathbf{x}_k = [Z_k,\; v_{z,k}]^T$ over frame interval $\Delta t$, subject to physical acceleration clamping ($|v_{z,k} - v_{z,k-1}| \le a_{\max}\Delta t$, $a_{\max} = 6.0\text{ m/s}^2$). When a lead target is closing ($v_{\text{closing}} = -v_{z,k} > 0.30\text{ m/s}$):
   $$\text{TTC}_{\text{kalman}} = \max\!\left(0.1,\; \frac{Z_k}{v_{\text{closing}}}\right)$$
   Alongside depth-derived `TTC`, an **Optical Looming** estimator tracks the exponential moving average of bounding-box area $A_k$ and evaluates $\text{TTC}_{\text{loom}} = 2 A_k / (\Delta A / \Delta t)$ from pinhole scale expansion ($A \propto 1/Z^2 \Rightarrow dA/dt = -(2A/Z)(dZ/dt)$). Track states inactive for longer than `TTL = 3.0 s` are evicted automatically to bound memory over multi-hour drives.

3. **Object-Masked KLT Visual Odometry & Cubic Clothoid Corridor (`ClothoidDepthVOEngine v5.1`)**:
   Sparse KLT features are sampled strictly outside all dynamic vehicle/VRU bounding boxes and strictly above `hood_cutoff_y_px`. Pairing 2D optical flow displacements with calibrated metric depth yields ego forward velocity $v_{\text{ego}}$ and yaw rate $\omega$ without CAN-bus wheel-speed sensors. In Bird's-Eye View (BEV), the ego centerline over longitudinal arc length $s$ follows a cubic Clothoid:
   $$x(s) = \frac{1}{2} k_0 s^2 + \frac{1}{6} \gamma s^3, \qquad k_0 = \frac{\omega}{\max(v_{\text{ego}}, v_{\min})}$$
   A four-state steering phase machine (`STRAIGHT -> ENTERING -> APEX -> EXITING`) drives a phase-aware temporal smoother that prevents false straight-road bending, eliminates curve-exit unwind lag (`0 frames`), and locks corridor drift to `0.000 px` whenever `is_ego_stationary == True`.

4. **Object-Masked 3D Curb Synthesis (`VL2`) & Online Huber `Auto-FOE` Calibration**:
   Back-projecting non-object road pixels through camera intrinsics $(f_u, f_v, c_u, c_v)$ and mounting height $h_{\text{cam}}$ identifies raised road curbs (`curb_elevation_thresh_m = 0.14 m`) and wide unmarked intersections (`free_space_width >= 12.0 m`). Whenever physical right-lane paint (`Lane 2`) disappears on urban streets, a depth-derived virtual right boundary (**`VL2`**) maintains ego-corridor containment. During straight driving ($v_{\text{ego}} \ge 3.5\text{ m/s}$, $|\omega| \le 0.025\text{ rad/s}$), background optical-flow rays $(u_m, v_m, \Delta u, \Delta v)$ solve the Huber-weighted Focus-of-Expansion system $\Delta v_i u_0 - \Delta u_i v_0 = \Delta v_i u_{m,i} - \Delta u_i v_{m,i}$ in $< 0.02\text{ ms/frame}$ to self-calibrate camera pitch (`horizon_y_px`).

Table F.2.1 lists the clamped safety parameters governing FCW and LDW state transitions.

Table F.2.1. ISO 15623 (FCW) and ISO 17361 (LDW) threshold-aligned safety parameters in `KLTN-FA26AI50-ADAS`.

| Standard Reference | Configuration Key | Default Setting | Clamped Safety Bounds | Operational Role |
| :--- | :--- | :---: | :---: | :--- |
| **ISO 15623 (FCW)** | `fcw_ttc_critical_s` | `1.60 s` | `[0.80, 2.20] s` | Level-2 Critical Brake HUD banner & triple-beep alert |
| **ISO 15623 (FCW)** | `fcw_ttc_caution_s` | `2.70 s` | `[1.80, 4.00] s` | Level-1 Early Caution alert (enforces `critical <= caution - 0.20 s`) |
| **ISO 17361 (LDW)** | `ldw_offset_thresh_m` | `0.70 m` | `[0.35, 1.20] m` | Lateral centerline deviation threshold for lane departure |
| **ISO 17361 (LDW)** | `ldw_persist_time_s` | `0.40 s` | `[0.10, 1.50] s` | Minimum continuous persistence time to reject transient jitter |

Source: `adas_app/config/` safety schema (`Table 4.2`).

---

### **F.3 Spotlight — Object Detection and Multi-Object Tracking (`BDD100K` Training to Cross-Dataset `KITTI` Evaluation)**

In a decoupled monocular ADAS, **Subsystem 1 (Object Detection & Multi-Object Tracking)** acts as the structural anchor for every downstream module: its 2D boxes define the metric depth extraction ROIs in Stage 3, its persistent `track_id` trajectories drive the `1D Adaptive Kalman` closing-velocity differentiation, and its foreground masks shield Stage 4 KLT visual odometry and 3D road-plane fitting from moving-vehicle corruption. Consequently, `KLTN-FA26AI50-ADAS` conducts a two-phase empirical study: **(1) controlled multi-generation YOLO training on the 10-class `BDD100K` urban driving dataset**, followed by **(2) strict cross-dataset multi-object tracking evaluation on `KITTI Tracking`** without fine-tuning on `KITTI` images.

#### ***F.3.1 Multi-Generation YOLO Detector Training on 10-Class `BDD100K`***

**Domain Motivation and Preprocessing**: Off-the-shelf COCO-pretrained detectors suffer from severe domain and taxonomy mismatch in automotive scenes—under-representing small distant vehicles, daytime shadow contrast, and rider/cyclist Vulnerable Road Users (VRUs). To establish a strong urban driving representation, four modern YOLO architectures spanning three generational designs—`YOLOv10n`, `YOLOv8s`, `YOLO11s`, and `YOLOv10s`—were trained from scratch/pretrained backbones under identical experimental controls (`100` epochs, `imgsz = 640`, random `seed = 17`, NVIDIA Tesla T4 GPU) across all **10 `BDD100K` traffic categories**: `pedestrian`, `rider`, `car`, `truck`, `bus`, `train`, `motorcycle`, `bicycle`, `traffic light`, and `traffic sign`. Input `1280 x 720` frames undergo aspect-preserving letterbox resizing to `640 x 640` with neutral gray padding `(114, 114, 114)`, `[0, 1]` normalization, and exact inverse-letterbox coordinate unpadding with padding-band artifact rejection.

Table F.3.1 reports the complete accuracy, model complexity, and standalone/tracking runtime comparison measured on NVIDIA Tesla T4.

Table F.3.1. Multi-generation YOLO object detection benchmark trained on 10-class `BDD100K` (`100` epochs, `imgsz = 640`, `seed = 17`, evaluated on `BDD100K` validation split and `Tesla T4`).

| Architecture | Params (M) | GFLOPs | Weights (MB) | `mAP50` (%) | `mAP50-95` (%) | Precision (%) | Recall (%) | `Net + NMS = Det` (ms) | `Track E2E` (ms / FPS) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `YOLOv10n` | `2.3` | `6.7` | `5.48` | `46.53` | `25.72` | `68.07` | `42.81` | `8.71 + 0.00 = 8.71` | `12.00` (`83.3 FPS`) |
| `YOLOv8s` | `11.2` | `28.6` | `21.47` | `53.99` | `30.40` | `74.15` | `48.67` | `8.74 + 0.91 = 9.65` | `13.83` (`72.3 FPS`) |
| `YOLO11s` | `9.4` | `21.5` | `18.28` | `53.57` | `30.22` | `74.02` | `48.36` | `9.49 + 0.93 = 10.42` | `14.08` (`71.0 FPS`) |
| **`YOLOv10s` (Selected)** | **`7.2`** | **`21.6`** | **`15.76`** | **`53.52`** | **`30.22`** | **`74.02`** | **`48.38`** | **`8.82 + 0.00 = 8.82`** | **`12.38` (`80.8 FPS`)** |

Source: `KLTN-FA26AI50-ADAS` Subsystem 1 `BDD100K` 100-epoch training logs (`Table 6.1`; `yolov10s best.pt` `SHA-256: ec10d544...`).

**Quantitative Findings on `BDD100K`**:
- **Pareto Efficiency Over `YOLOv8s` and `YOLO11s`**: While the ultra-lightweight `YOLOv10n` (`2.3M` parameters) drops `-6.99` percentage points in `mAP50` (`46.53%` vs. `53.52%`), reducing small-object and VRU recall unacceptably (`42.81%`), **`YOLOv10s`** matches `YOLO11s` exactly in `mAP50-95` (`30.22%`) and Precision (`74.02%`) and comes within `0.18` percentage points of `YOLOv8s` (`30.22%` vs. `30.40%` `mAP50-95`), while requiring **`35.7%` fewer parameters** (`7.2M` vs. `11.2M`), **`24.5%` fewer GFLOPs** (`21.6` vs. `28.6`), and a compact `15.76 MB` checkpoint.
- **Deterministic NMS-Free Latency**: Through Consistent Dual Assignments (combining a rich one-to-many supervision branch during `BDD100K` training with a duplicate-free one-to-one head during inference), `YOLOv10s` eliminates greedy Non-Maximum Suppression completely (`0.00 ms` vs. `0.91–0.93 ms` in `YOLOv8s`/`YOLO11s`). This cuts total PyTorch detection latency by **`8.6%` relative to `YOLOv8s`** (`8.82 ms` vs. `9.65 ms`) and **`15.4%` relative to `YOLO11s`** (`8.82 ms` vs. `10.42 ms`), while preventing worst-case NMS latency spikes in congested urban intersections.

Figures F.3.1 through F.3.4 present the 100-epoch loss/metric convergence trajectories, per-class Precision-Recall (`BoxPR`) curves, normalized 10-class confusion matrix, and empirical accuracy–latency Pareto frontier on `BDD100K`.

![YOLOv10s 100-Epoch Training Convergence on BDD100K](./media/fig_sub1_01_yolov10s_training.png)

*Figure F.3.1. `YOLOv10s` 100-epoch training and validation convergence curves (`box_loss`, `cls_loss`, `dfl_loss`, Precision, Recall, `mAP50`, and `mAP50-95`) on 10-class `BDD100K`.*

Source: Subsystem 1 `BDD100K` training run (`Figure 6.1`).

![YOLOv10s 10-Class Precision-Recall Curve on BDD100K](./media/fig_sub1_02_yolov10s_pr_curve.png)

*Figure F.3.2. `YOLOv10s` per-class Precision-Recall (`BoxPR`) curves across all 10 `BDD100K` validation categories (`all-classes mAP50 = 53.52%`).*

Source: Subsystem 1 `BDD100K` validation evaluation (`Figure 6.2`).

![YOLOv10s Normalized 10-Class Confusion Matrix on BDD100K](./media/fig_sub1_03_confusion_matrix.png)

*Figure F.3.3. `YOLOv10s` normalized 10-class confusion matrix on `BDD100K` validation split showing strong diagonal separation across vehicles, VRUs, and traffic control objects.*

Source: Subsystem 1 `BDD100K` validation evaluation (`Figure 6.3`).

![Multi-Generation YOLO Pareto Frontier on BDD100K](./media/fig_sub1_04_detection_pareto.png)

*Figure F.3.4. Multi-generation YOLO evaluation on `BDD100K`: (a) backbone/head execution vs. greedy NMS overhead, and (b) empirical `mAP50-95` vs. standalone detection latency Pareto frontier.*

Source: Subsystem 1 multi-generation benchmark (`Figure 6.4`).

#### ***F.3.2 Pure-NumPy `StandaloneByteTracker` and Cross-Dataset Generalization on `KITTI Tracking`***

**Cross-Dataset Evaluation Protocol (`BDD100K -> KITTI Tracking`)**: Rather than training and testing on subsets of the same camera rig, the `BDD100K`-trained detectors (`1280 x 720` US urban dashcams) were evaluated directly on **`KITTI Tracking`** (`1242 x 375` European stereo-left vehicle camera @ `10.0 Hz`) with zero `KITTI` fine-tuning. Scoring follows the official **class-filtered 2-class `KITTI TrackEval` protocol** at `IoU >= 0.50`: `BDD100K` `car` predictions map to `KITTI` `Car` (merging `Car + Van -> Car` ground truth), `pedestrian` maps to `Pedestrian`, and annotated `DontCare` regions are excluded from false-positive penalties so out-of-taxonomy classes do not distort tracking metrics.

**Pure-NumPy `StandaloneByteTracker`**: Standard Python ByteTrack implementations depend on `scipy.optimize.linear_sum_assignment` or compiled `lap` C-extensions that inflate binary size and frequently break across Windows PyInstaller bundles and `aarch64` JetPack environments. In `KLTN-FA26AI50-ADAS`, `adas_app/inference/standalone_bytetrack.py` implements two-stage `BYTE` association using an exact pure-NumPy $O(N^2 M)$ **Kuhn–Munkres (Hungarian)** solver paired with a constant-velocity Kalman box predictor (`track_high_thresh = 0.50`, `track_buffer = 30` frames). High-confidence detections match active tracks in Stage I, while low-confidence detections (`track_low_thresh`) recover partially occluded vehicles and pedestrians in Stage II without requiring heavy ReID feature extractors (`BoT-SORT`).

Table F.3.2 consolidates four systematic `KITTI` tracking experiments on NVIDIA Tesla T4: (1) zero-shot COCO vs. `BDD100K` domain transfer across architectures (`834` frames), (2) 3-seed statistical confirmation (`seeds 17, 29, 43`, $N = 3$) between `YOLOv8s` and `YOLOv10s`, (3) TensorRT FP16 ByteTrack `track_low_thresh` sensitivity sweep, and (4) full **21-sequence (`8,008`-frame)** benchmark evaluation.

Table F.3.2. Cross-dataset multi-object tracking (`BDD100K -> KITTI Tracking`), 3-seed statistical confirmation, ByteTrack `track_low_thresh` ablation, and full 21-sequence (`8,008`-frame) benchmark on NVIDIA Tesla T4.

| Experimental Regime | Detector & Tracker Configuration / Split | `MOTA` (%) | `IDF1` (%) | `HOTA` (%) | `ID_Sw` (↓) | Det Latency (ms) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **1. Domain Transfer & Arch (`834f`, PyTorch)** | `YOLOv10s` (Pre-trained `COCO` zero-shot baseline) | `43.97` | `62.42` | `47.67` | `31` | `8.82` |
| **1. Domain Transfer & Arch (`834f`, PyTorch)** | `YOLOv10n` (`BDD100K` 100 ep, `seed 17`) | `51.72` | `67.03` | `54.52` | `42` | `8.71` |
| **1. Domain Transfer & Arch (`834f`, PyTorch)** | `YOLO11s` (`BDD100K` 100 ep, `seed 17`) | `54.53` | `71.82` | `59.77` | `41` | `10.42` |
| **2. 3-Seed Confirmation (`834f`, $N=3$)** | `YOLOv8s` (`BDD100K`, `seeds 17, 29, 43`) | `53.02 ± 1.07` | `71.46 ± 0.81` | `59.43 ± 0.77` | `53.7 ± 2.5` | `8.76 ± 0.05`* |
| **2. 3-Seed Confirmation (`834f`, $N=3$)** | **`YOLOv10s` (`BDD100K`, `seeds 17, 29, 43`, Selected)** | **`55.09 ± 0.87`** | **`71.63 ± 0.75`** | **`59.55 ± 0.82`** | **`46.0 ± 9.9`** | **`8.86 ± 0.03`** |
| **3. ByteTrack Sweep (`834f`, TensorRT FP16)** | `YOLOv10s` TRT + `track_low_thresh = 0.10` | `49.63` | `70.29` | `57.83` | `58` | `3.46` |
| **3. ByteTrack Sweep (`834f`, TensorRT FP16)** | `YOLOv10s` TRT + `track_low_thresh = 0.20` | `49.73` | `70.22` | `57.77` | `59` | `3.46` |
| **3. ByteTrack Sweep (`834f`, TensorRT FP16)** | **`YOLOv10s` TRT + `track_low_thresh = 0.30` (Optimal)** | **`50.77`** | **`71.23`** | **`58.47`** | **`56`** | **`3.46`** |
| **4. Full 21 KITTI Seqs (`8,008f`, TensorRT)** | **`Car Only` (`30,601` GT instances)** | **`58.57`** | **`74.41`** | **`62.95`** | **`285`** | **`3.46`** |
| **4. Full 21 KITTI Seqs (`8,008f`, TensorRT)** | **`Official 2-Class (Car + Pedestrian)` (`42,071` GT)** | **`53.75`** | **`70.10`** | **`58.32`** | **`493`** | **`3.46`** |

*\*Note: `8.76 ± 0.05 ms` for `YOLOv8s` measures raw network forward pass prior to `+0.91 ms` NMS post-processing (`9.65 ms` total). Across the full 21-sequence (`8,008`-frame) 2-class evaluation, the 5 `VKITTI-Overlap` sequences score `58.64%` MOTA versus `51.66%` on the 16 strictly out-of-distribution (`Strict-OOD`) sequences.*

Source: `KLTN-FA26AI50-ADAS` `KITTI TrackEval` evaluation logs and `q2_scientific_benchmark_report.json` (`Table 6.2`).

**Key Experimental Takeaways (`BDD100K -> KITTI` Generalization)**:
1. **`+11.12` Percentage-Point Cross-Dataset Gain from `BDD100K` Training**: Replacing generic `COCO` weights with `BDD100K`-trained weights on the exact same `YOLOv10s` architecture boosts `KITTI` 2-class `MOTA` from `43.97%` to **`55.09%`**, `IDF1` from `62.42%` to **`71.63%`**, and `HOTA` from `47.67%` to **`59.55%`**, proving that urban driving pre-training transfers strongly across camera aspect ratios (`16:9 -> 3.31:1`) and continental road environments.
2. **Multi-Seed Stability Over `YOLOv8s`**: Across three independent training seeds (`17, 29, 43`), `YOLOv10s` achieves **`+2.07` percentage points higher mean `MOTA`** (`55.09 ± 0.87%` vs. `53.02 ± 1.07%`) and **fewer ID switches** (`46.0` vs. `53.7`) than `YOLOv8s`. Because `YOLOv10s`'s one-to-one head suppresses duplicate overlapping boxes during training rather than relying on heuristic IoU NMS thresholds during crowded vehicle passings, Kalman box association experiences less bounding-box snapping.
3. **Optimal Secondary ByteTrack Threshold (`track_low_thresh = 0.30`)**: Under Mixed-FP16 TensorRT acceleration (`3.46 ms` detector forward + `0.90 ms` overlapped pure-NumPy association), setting `track_low_thresh` too low (`0.10` or `0.20`) admits noisy background boxes from tree shadows and building facades on `KITTI` sidewalks. Raising `track_low_thresh` to **`0.30`** yields a simultaneous optimum across `MOTA` (`50.77%`), `IDF1` (`71.23%`), `HOTA` (`58.47%`), and minimum `ID_Sw` (`56`, Figure F.3.5).
4. **Full 8,008-Frame Scalability**: Across 100% of all 21 `KITTI Tracking` sequences (`42,071` 2-class ground-truth annotations), `YOLOv10s + StandaloneByteTracker` sustains **`58.57%` Car `MOTA` (`74.41%` `IDF1`, `62.95%` `HOTA`)** and **`53.75%` 2-class `MOTA`** at `3.46 ms` mean (`3.75 ms` `P95`) detection latency—consuming only `16.7%` (`Det + ByT`) of the total AI frame time.

![ByteTrack Secondary-Threshold Sensitivity on KITTI Tracking](./media/fig_sub1_05_bytetrack_ablation.png)

*Figure F.3.5. ByteTrack secondary association threshold (`track_low_thresh`) sensitivity across 834 `KITTI Tracking` frames (`IDF1` vs. `ID Switches`, TensorRT FP16 `YOLOv10s`).*

Source: Subsystem 1 TensorRT ByteTrack ablation (`Figure 6.5`).

---

### **F.4 Hybrid-Anchor Lane Detection (`UFLDv2-R18`) and LiDAR-Calibrated Metric Depth (`DA-V2 ViT-S`)**

#### ***F.4.1 Subsystem 2: `UFLDv2 ResNet-18` Performance and Temporal Smoothing***

`UFLDv2 ResNet-18` formulates lane localization as sparse hybrid row-anchor (ego lanes `L1, L2`) and column-anchor (outer lanes `{0, 3}`) ordinal classification over bottom-cropped road images (`crop_ratio = 0.6`, resized to `320 x 1600`). Table F.4.1 summarizes standalone GPU speed, `CULane` 9-scenario FP16 parity, and temporal jitter reduction on NVIDIA Tesla T4, accompanied by Figures F.4.1 and F.4.2.

Table F.4.1. Subsystem 2 `UFLDv2 ResNet-18` lane detection benchmark on `CULane` (9 scenarios) and `KITTI` (`834` frames, NVIDIA Tesla T4).

| Benchmark Metric | Measured `Tesla T4` Result | Reference / Engineering Target | Technical Notes |
| :--- | :---: | :---: | :--- |
| **Pure GPU Forward Latency** | `4.70 ± 0.12 ms` (`~212.8 FPS`) | `<= 10.0 ms` | Standalone `FP16` forward pass |
| **Peak Standalone VRAM** | `830 – 1,150 MB` | `<= 1,500 MB` | ResNet-18 backbone + hybrid anchor head |
| **`CULane` Overall `F1-measure`** | `71.50%` (`315f` stratified FP16 parity) | `76.20%` `[Ref]` full test (`34,680f`) | `Normal: 90.14%`, `Crowded: 76.47%`; `Crossroad` FP count omitted on 35f subset as non-comparable |
| **Integrated Stage Latency (`Lan`)** | `8.856 ms` (`P95 = 10.283 ms`) | `<= 10.5 ms` | Speed Gate retains `pytorch_fp16` (`7.26 ms` vs. `10.38 ms` `ORT-CUDA`) |
| **`KITTI` Straight Mean Abs Offset** | `0.12 m` | `<= 0.35 m` | Evaluated on straight segments of `834f` subset |
| **`B-Spline + EMA` Jitter Reduction** | **`71.4%` reduction** | `>= 50.0%` | Adds `+0.08 ms` CPU overhead |

Source: `KLTN-FA26AI50-ADAS` Subsystem 2 benchmark logs (`Table 6.3`; `culane_res18.pth` `SHA-256: 95661637...`).

![UFLDv2-R18 F1-Measure Across 9 CULane Driving Scenarios](./media/fig_sub2_01_culane_scenarios.png)

*Figure F.4.1. `UFLDv2 ResNet-18` `F1-measure` breakdown across the 9 `CULane` driving scenarios.*

Source: Subsystem 2 `CULane` evaluation (`Figure 6.6`).

![Lane Detection Pareto Trade-Off](./media/fig_sub2_02_lane_pareto.png)

*Figure F.4.2. Lane detection accuracy (`CULane F1`) vs. GPU inference throughput trade-off comparing `UFLDv2-R18` against heavy segmentation and anchor baselines.*

Source: Subsystem 2 SOTA trade-off analysis (`Figure 6.7`).

#### ***F.4.2 Subsystem 3: Two-Regime Velodyne LiDAR Calibration and `1D Adaptive Kalman` TTC***

Heavy zero-shot metric depth transformers such as `UniDepth` (`ViT-Base/Large`, `~2.8–4.7 GB` VRAM) and `Metric3D v2` (`ViT-Large`, `~3.5–5.2 GB` VRAM) consume `45–76 ms` per frame—exceeding the entire `35.0 ms` multi-task ADAS budget on their own. By contrast, **`Depth Anything V2 Metric ViT-S`** (`24.8M` parameters, `vkitti_vits`) occupies only **`86.90 MB`** of model-tensor VRAM (`~32x` lighter than `UniDepth`) and executes in **`6.90 ms`** under Mixed-FP16 `ONNX-CUDA` at `154 x 518` resolution.

To ensure complete scientific transparency across operating resolutions, Table F.4.2 reports both **(1) the full-resolution standalone regime (`518 px` short-edge, `15.04 ms`)** across `1,000` `KITTI Depth` frames and `4,294` 64-beam Velodyne LiDAR object pairs, and **(2) the compressed real-time integrated regime (`154 x 518`, `6.90 ms`)** evaluated under 5-fold sequence-disjoint Huber cross-validation and a strict **zero-leakage `5 VKITTI-Overlap -> 16 Strict-OOD` partition** across all 21 `KITTI Tracking` sequences. Figures F.4.3 through F.4.6 illustrate LiDAR cross-validation, closing-velocity filtering, the 12-combination Depth × TTC matrix, and continuous ISO 15623 collision risk tracking.

Table F.4.2. Subsystem 3 `Depth Anything V2 Metric ViT-S` LiDAR calibration and `TTC` velocity benchmark across full-resolution (`518 px`) and zero-leakage 21-sequence real-time (`154 x 518`) regimes.

| Evaluation Regime & Resolution | Metric | Measured `Tesla T4` Result | Calibration & Physical Interpretation |
| :--- | :--- | :---: | :--- |
| **`KITTI Depth` `1,000` Images (`518 px` short-edge)** | GPU Forward / Model-Tensor VRAM | `15.04 ms` (`P95 = 15.19 ms`) / `86.90 MB` | Excludes CUDA context (`~32x` smaller than `UniDepth` `2.8 GB`) |
| **`KITTI Depth` `1,000` Images (`518 px` short-edge)** | Raw Uncalibrated `AbsRel` / `RMSE` / $\delta_1$ | `0.1818` / `6.98 m` / `71.21%` | $\delta_2 = 90.04\%$, $\delta_3 = 95.23\%$ prior to linear scale fit |
| **Full-Res Object–LiDAR Pairs (`4,294` pairs, `518 px`)** | `MAE_Z` / `RMSE_Z` / `AbsRel` | **`0.671 m`** / **`1.229 m`** / **`2.35%`** | OLS fit: $\alpha = 0.997823$, $\beta = 0.059170$ |
| **5-Fold Seq-Disjoint Huber CV (`154 x 518`, 21 Seqs)** | Near `1.5–15 m` / FCW `1.5–25 m` / `1.5–40 m` `MAE_Z` | **`1.210 m`** (`11.69%`) / **`2.097 m`** / `4.177 m` | `8,721` unoccluded cars (`364` tracks), fold slopes $\alpha \in [0.648, 0.665]$ |
| **Zero-Leakage `5 VKITTI -> 16 Strict-OOD` (`154 x 518`)** | Near `1.5–15 m` (`1,506` pairs) / FCW `1.5–25 m` (`3,206` pairs) | **`1.439 m`** ($\delta_1 = 80.21\%$) / **`2.417 m`** ($\delta_1 = 77.35\%$) | Frozen $\alpha = 0.6434$, $\beta = -0.0897$; `1.5–40 m`: `5.136 m`; unfiltered `1–80 m` (`29,236` pairs): `7.249 m` |
| **Closing Velocity (`518 px` near `10.22 m` vs. `154 x 518` `7,266` steps)** | `MAE_vz` (`Theil-Sen` vs. `1D Adaptive Kalman`) | **`0.21` vs. `0.33 m/s`** (near) / **`3.66` vs. `3.71 m/s`** (`1–80 m`) | Online runtime selects `1D Adaptive Kalman` (`46.4 us/step`, zero 7-frame window lag + coasting) + `TTC = 2A/(dA/dt)` |

Source: `KLTN-FA26AI50-ADAS` Subsystem 3 Velodyne LiDAR calibration & 21-sequence depth audit (`Table 6.4`; `depth_anything_v2_metric_vkitti_vits.pth` `SHA-256: 9203e538...`).

![64-Beam Velodyne LiDAR Cross-Validation of DA-V2 ViT-S](./media/fig_sub3_01_lidar_crossval.png)

*Figure F.4.3. 64-beam Velodyne LiDAR cross-validation of `Depth Anything V2 Metric ViT-S` with `20%` inner ROI inset calibration.*

Source: Subsystem 3 LiDAR calibration analysis (`Figure 6.8`).

![Closing Velocity and 1D Adaptive Kalman TTC Accuracy](./media/fig_sub3_02_ttc_velocity.png)

*Figure F.4.4. Relative closing velocity differentiation and `1D Adaptive Kalman` `TTC` tracking stability.*

Source: Subsystem 3 kinematic `TTC` evaluation (`Figure 6.9`).

![12-Combination Depth x TTC Estimator Trade-Off Matrix](./media/fig_sub3_03_ttc_matrix.png)

*Figure F.4.5. 12-combination Depth × `TTC` estimator trade-off matrix (`3` depth configurations × `4` velocity/`TTC` estimators).*

Source: Subsystem 3 ablation matrix (`Figure 6.10`).

![Continuous ISO 15623 Collision Risk Timeline](./media/fig_sub3_04_risk_timeline.png)

*Figure F.4.6. Continuous ISO 15623 collision risk state transitions and `TTC` timeline on `KITTI Tracking`.*

Source: Subsystem 3 longitudinal risk profile (`Figure 6.11`).

---

### **F.5 Kaggle Tesla T4 Runtime Optimization, 21-Sequence Integration, and 11-Gate Kinodynamic Verification**

#### ***F.5.1 Automated Numerical Parity and Speed Gates***

Converting mixed CNN/ViT pipelines blindly to a single runtime (`ONNX` or `TensorRT`) can introduce silent `FP16` overflow (`NaN` in ViT `LayerNorm`) or even slow down custom anchor heads due to operator dispatch overhead. Before running the full 21-sequence benchmark on Kaggle NVIDIA Tesla T4, `UnifiedInferenceBackend` subjected every exported Mixed-FP16 `ONNX Opset 17` graph to two mandatory gates (Table F.5.1):
- **Numerical Parity Gate**: `Det Recall@IoU50 >= 90%`, `Depth MAE <= 0.04 m`, `Depth P99 <= 0.15 m`, `0 NaN`, and `Lane mean_dx <= 1.5 px` vs. PyTorch reference outputs.
- **Speed Gate**: Promotes an accelerated engine only when its median GPU latency strictly improves upon the PyTorch `FP16` baseline.

Table F.5.1. Automated Numerical Parity and Speed Gate decisions on Kaggle NVIDIA Tesla T4.

| Perception Backbone | Baseline (`PyTorch FP16`) | Accelerated Candidate | Speedup | Numerical Parity Result | Automated Gate Verdict (`active_backends`) |
| :--- | :---: | :---: | :---: | :--- | :--- |
| **`YOLOv10s` (`Det`)** | `8.842 ms` | `tensorrt_fp16_mixed`: **`4.805 ms`** | **`1.84x`** | `Recall@IoU50 = 94.64%` (`>= 90%`) | **PROMOTED (`tensorrt_fp16_mixed`)** |
| **`Depth Anything V2 ViT-S` (`Dep`)** | `23.609 ms` | `onnx_cuda`: **`7.310 ms`** | **`3.23x`** | `MAE = 0.0217 m`, `P99 = 0.1406 m`, `0 NaN` | **PROMOTED (`onnx_cuda`)** |
| **`UFLDv2 ResNet-18` (`Lan`)** | **`7.257 ms`** | `onnx_cuda`: `10.377 ms` | `0.70x` | `mean_dx = 0.5035 px` (`<= 1.5 px`) | **KEPT `pytorch_fp16` (Speed Gate saved `3.12 ms`)** |

Source: `KLTN-FA26AI50-ADAS` runtime optimization gate audit (`Table 6.5`).

#### ***F.5.2 Full 21-Sequence (`8,008`-Frame) Latency, OXTS Visual Odometry, and 3D Ground-Truth FCW***

Executing the promoted heterogeneous pipeline across **100% of all 21 `KITTI Tracking` sequences (`8,008` continuous frames)** on NVIDIA Tesla T4 satisfies both the `<= 35.0 ms` real-time frame budget and the `< 2.0 GB` edge VRAM ceiling (Table F.5.2 and Figure F.5.1).

Table F.5.2. Six-stage real-time execution latency and VRAM footprint across all 21 `KITTI Tracking` sequences (`8,008` frames, NVIDIA Tesla T4).

| Pipeline Stage | Active Execution Provider | Mean Latency (ms) | `P95` Latency (ms) | Share of Sequential Sum (%) |
| :--- | :--- | :---: | :---: | :---: |
| **1. Object Detection (`Det`)** | `tensorrt_fp16_mixed` | `3.459` | `3.748` | `13.2%` |
| **2. Multi-Object Tracking (`ByT`)** | Pure-NumPy CPU (overlapped) | `0.903` | `1.484` | `3.5%` |
| **3. Monocular Metric Depth (`Dep`)** | `onnx_cuda` (`Mixed-FP16`, `154 x 518`) | `6.897` | `7.520` | `26.4%` |
| **4. 1D Kalman + Looming TTC (`TTC`)** | Pure-NumPy CPU | `0.764` | `1.561` | `2.9%` |
| **5. Lane Detection (`Lan`)** | `pytorch_fp16` | `8.856` | `10.283` | `33.9%` |
| **6. 3D Clothoid Fusion & ISO (`Fus`)** | `ClothoidDepthVOEngine v5.1` | `5.270` | `7.691` | `20.2%` |
| **End-to-End Total AI (`Mean / P95`)** | **Heterogeneous Synergistic** | **`25.98 ms` (`38.50 FPS`)** | **`29.52 ms` (`<= 35.0 ms`)** | **Seq. sum `26.15 ms` (PASS)** |
| **Peak GPU VRAM Footprint** | Unified CUDA Context | **`1738.88 MB`** (`~1.70 GB`) | Ceiling `< 2,048 MB` | **PASS** |

Source: `q2_scientific_benchmark_report.json` (`8,008` frames across 21 `KITTI` sequences on NVIDIA Tesla T4; `Table 6.6`).

![Per-Stage Latency Breakdown and Optimization Gates on Tesla T4](./media/fig_exp_01_latency_v54.png)

*Figure F.5.1. Runtime optimization and latency profile on NVIDIA Tesla T4: (a) Numerical Parity & Speed Gate evaluation per backbone, and (b) 6-stage Mean and `P95` execution time across 8,008 `KITTI` frames (`Mean = 25.98 ms`, `38.50 FPS`).*

Source: `KLTN-FA26AI50-ADAS` 21-sequence benchmark (`Figure 6.12`).

**21-Sequence OXTS GPS/IMU Visual Odometry & 3D Ground-Truth FCW Results (`8,008` Frames)**:
- **Camera-Only Visual Odometry vs. OXTS GPS/IMU**: Across all `8,008` frames, object-masked KLT + metric depth visual odometry achieves forward speed error $MAE_v = \mathbf{1.650\text{ m/s}}$ (Pearson $r = 0.862$) and yaw-rate error $MAE_{\omega} = \mathbf{0.0186\text{ rad/s}}$ ($r = 0.960$), with **`97.41%` stationary lock accuracy** across `1,234` stopped frames ($MAE_v = 0.046\text{ m/s}$, $MAE_{\omega} = 0.0005\text{ rad/s}$) and negligible domain drift between the 5 `VKITTI-Overlap` sequences (`1.628 m/s`) and 16 `Strict-OOD` sequences (`1.657 m/s`, `+0.029 m/s`).
- **3D Ground-Truth FCW & Adjacent-Lane False-Alarm Suppression**: Scored against 3D `KITTI` ground-truth vehicle and VRU trajectories, the zero-leakage `VKITTI`-calibrated Balanced FCW Caution mode reaches **`Precision = 76.27%`**, **`Recall = 58.15%`**, **`F1 = 65.99%`**, and **`Specificity = 98.35%`** (High-Precision Live mode: `Precision = 86.94%`, `Specificity = 99.52%`; Critical mode: `Specificity = 99.94%`, only `5 / 7,989` false positives). Across `7,590` close adjacent-lane vehicles ($|X| \in [1.4, 4.0]\text{ m}$, $Z \le 25\text{ m}$), 3D Clothoid ego-corridor gating suppresses **`98.73%` of adjacent-lane false FCW alarms (`2,905 -> 37`)**.
- **Canonical 834-Frame Event Breakdown (`Sequences 0000, 0001, 0002`)**: Logged `0` FCW Critical alerts, `24` FCW Caution frames, `22` LDW Warning frames, `441` LDW Standby frames, `353` Open Intersection frames, and `114` Narrow Corridor frames.

#### ***F.5.3 Unified 11-Gate Temporal Oracle, 9-Variant On-GPU Ablation, and System SOTA Comparison***

Because frame-averaged metrics (`mAP`, `ADE`) can conceal dangerous inter-frame oscillations—such as corridor tail-wagging at curve exits, stationary drift at red lights, or corridor carpets drawing over pedestrians—every build of `KLTN-FA26AI50-ADAS` is verified by the 11-gate differential kinodynamic oracle (`scripts/offline_replay_benchmark.py`, Table F.5.3 and Figure F.5.2), complemented by a controlled 9-variant on-GPU ablation study in a single Tesla T4 session (Table F.5.4) and a system-level SOTA comparison (Table F.5.5 and Figure F.5.3).

Table F.5.3. Unified 11-gate temporal, kinodynamic, and safety oracle verification (`offline_replay_benchmark.py`, `834` canonical `KITTI` frames).

| Gate Group | Temporal / Safety Verification Metric | Measured Value | Pass Criterion | Verdict |
| :--- | :--- | :---: | :---: | :---: |
| **SAFETY** | Stationary Corridor Drift (`Seq 0002`, `0002_stat_drift`) | **`0.000 px`** | `== 0.000 px` | **PASS** |
| **SAFETY** | HUD-to-State Desynchronization (`desync`) | **`0`** | `== 0` | **PASS** |
| **SAFETY** | Vulnerable Road User Corridor Draw-Over (`vru_draw_over`) | **`0`** | `== 0` | **PASS** |
| **H1** | Maximum Vehicle Hood Anchor Drift (`H1_max_hood_drift_px`) | **`0.44 px`** | `<= 2.0 px` | **PASS** |
| **H3** | Vehicle BBox Penetrations / Physical Lane Crossings | **`0` / `0`** | `== 0 / == 0` | **PASS** |
| **H4** | False Far-Field Ego-Corridor Assignments (`> 40 m`) | **`0`** | `== 0` | **PASS** |
| **H5** | Curve-Unwind Endpoint Error (`Seq 0001` Frame `0242`) | **`4.4 px`** | `<= 15.0 px` | **PASS** |
| **G1** | Maximum Inter-Frame Lateral Jump (`|ΔX| @ 18 m`) / Sign Flips | **`1.179 m` / `0`** | `<= 1.5 m / == 0` | **PASS** |
| **G2** | BEV Trajectory ADE (`Seq 0001` curve / `Seq 0000` urban) | **`0.513 m` / `0.698 m`** | `<= 0.80 m` | **PASS** |
| **G3** | False Corridor Bending on Straight Roads (`Seq 0000/0002`) | **`3.18%` (`16/503`)** | `<= 5.0%` | **PASS** |
| **G4** | Curve-Exit Unwind Lag (`G4_c2_exit_lag_frames`) | **`0 frames`** | `== 0` | **PASS** |
| **G5 / G6** | Road Free-Space Coverage / Clothoid VO Mean Execution Time | **`97.1%` / `5.571 ms`** | `>= 95% / <= 10 ms` | **PASS** |
| **MASTER** | **`UNIFIED MASTER ALL_PASS (H1–H5 + G1–G6 + SAFETY)`** | **`True`** | **`True`** | **ALL PASS** |

Source: `scripts/offline_replay_benchmark.py` deterministic replay audit (`Table 6.7`).

![Visual Verification of Clothoid Curve-Exit Unwind](./media/fig_exp_02_clothoid_curve_exit.jpg)

*Figure F.5.2. Visual verification of `ClothoidDepthVOEngine v5.1` curve-exit unwind (`KITTI Seq 0001`, Frame `0242`: zero exit lag `G4 = 0`, endpoint error `H5 = 4.4 px`, adjacent-lane parked vehicles cleanly classified `[OUT]`).*

Source: `KLTN-FA26AI50-ADAS` sequential curve-transition audit (`Figure 6.13`).

Table F.5.4. Nine-variant end-to-end on-GPU ablation study across 834 `KITTI` frames within a single NVIDIA Tesla T4 session.

| Pipeline Variant | AI Mean (`FPS`) | `Fus` (ms) | `MOTA` (2-Cls) | Adj. False FCW (↓) | Corridor Jitter (`Mean` / `P95` px) | `VL2` / Standby (frames) | Horizon Err. (px) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Baseline-1` (`YOLOv10s` `COCO` + 2D Gating) | `20.34 ms` (`49.2`) | `0.72` | `44.26%` | `14` | `16.55` (`83.7`) | — | — |
| `Baseline-2` (`YOLOv10s` `BDD100K` + 2D Gating) | `20.10 ms` (`49.8`) | `0.73` | `50.77%` | `21` | `16.55` (`83.7`) | — | — |
| `Partial-3` (3D Fusion, Raw Uncalibrated Depth) | `25.38 ms` (`39.4`) | `5.33` | `50.77%` | `0` | `1.02` | `145 / 470` | — |
| **`Proposed Full` (In-Session Reference)*** | **`27.34 ms` (`36.6`)** | **`5.45`** | **`50.77%`** | **`0`** | **`1.03` (`4.0`, `-93.8%`)** | **`210 / 440`** | `0.00` |
| `w/o Clothoid Curvature` (Linear Corridor Only) | `25.04 ms` (`39.9`) | — | `50.77%` | `0` | `0.86` (Linear) | `208 / 441` | — |
| `w/o Corridor Smoother` (No Phase Filter) | `26.60 ms` (`37.6`) | — | `50.77%` | `0` | `3.03` (`11.0`, `3x` worse) | — | — |
| `w/o Virtual Lane 2 (VL2)` | `24.87 ms` (`40.2`) | — | `50.77%` | `0` | — | `0 / 560` (`+120` blind) | — |
| `Pitch +8 px` (Fixed Uncalibrated FOE) | `27.12 ms` (`36.9`) | — | `50.77%` | `0` | — | — | `8.00` |
| **`Proposed + Online Auto-FOE (+8 px)`** | **`25.36 ms` (`39.4`)** | **`5.36`** | **`50.77%`** | **`0`** | — | — | **`2.44` (`-69.5%`)** |

*\*Note: `27.34 ms` (`36.6 FPS`) reflects back-to-back execution inside the shared 9-variant session (`master_case_4_20261129T073527Z`); standalone 21-sequence (`8,008`-frame) execution runs at `25.98 ms` (`38.50 FPS`, Table F.5.2).*

Source: `KLTN-FA26AI50-ADAS` 9-variant ablation log (`Table 6.8`).

**Ablation Synthesis**: Upgrading from 2D lane-polygon gating (`Baseline-2`) to 3D `ClothoidDepthVOEngine v5.1` (`Proposed Full`) eliminates all `21` adjacent-lane false FCW triggers on the 834-frame subset (`21 -> 0`) and reduces inter-frame corridor pixel jitter by **`93.8%`** (`16.55 -> 1.03 px`; `P95: 83.7 -> 4.0 px`). Removing the phase-aware smoother degrades corridor jitter `3x` (`1.03 -> 3.03 px`); disabling Virtual Lane 2 (`w/o VL2`) leaves the vehicle blind to the right corridor edge for `+120` additional unmarked urban frames (`560` vs. `440` standby frames); and enabling `Online Auto-FOE` under a simulated `+8.00 px` windshield pitch perturbation reduces horizon error by **`69.5%`** (`8.00 -> 2.44 px`).

Table F.5.5 and Figure F.5.3 position `KLTN-FA26AI50-ADAS` against published all-in-one panoptic driving networks and detector-coupled monocular distance estimators.

Table F.5.5. System-level comparison between published monocular ADAS architectures (`[Ref]`) and `KLTN-FA26AI50-ADAS` measured on NVIDIA Tesla T4.

| System / Study | Year | Paradigm | Supported ADAS Tasks | Dense Metric Depth | Latency Determinism | Reported `[Ref]` / Measured `Tesla T4` Performance | Primary Limitation for Safe Monocular ADAS |
| :--- | :---: | :--- | :--- | :---: | :---: | :--- | :--- |
| **YOLOP** | 2021 | All-in-One (`CSPDarknet` + 3 Heads) | Det + Drivable + Lane | No | NMS-dependent | `[Ref]`: `BDD100K mAP50 = 76.5%`, `~41 FPS` | No metric depth; cannot compute physical `TTC` / FCW |
| **HybridNets** | 2022 | All-in-One (`EfficientNet` + `BiFPN`) | Det + Drivable + Lane | No | NMS-dependent | `[Ref]`: `BDD100K mAP50 = 77.3%`, `~30 FPS` | No metric depth; heavy `BiFPN` memory traffic on edge GPUs |
| **YOLOPv2** | 2022 | All-in-One (`E-ELAN` + 3 Decoders) | Det + Drivable + Lane | No | NMS-dependent | `[Ref]`: `BDD100K mAP50 = 76.5%`, `~91 FPS` | 2D drivable mask lacks physical meter distance |
| **Dist-YOLO** | 2022 | Modular (`YOLO` + BBox Distance) | Det + Scalar Box Dist | No (BBox only) | NMS-dependent | `[Ref]`: `KITTI` Car `MRE = 11.0%`, `>50 FPS` | No lane boundaries or curved ego-corridor gating |
| **DECADE** | 2024 | Detector-Coupled (Pose + Dist DNN) | Det + Car Distance | No (BBox only) | NMS-dependent | `[Ref]`: `KITTI` Car `MAE = 1.38 m` | No lane detection; high false FCW risk on curved roads |
| **`KLTN-FA26AI50-ADAS` (Proposed)** | **2026** | **Decoupled Synergistic (`YOLOv10s + ByteTrack + DA-V2 + UFLDv2 + Clothoid v5.1`)** | **Lane + Det + MOT + Dense Metric Depth + Clothoid + FCW/LDW** | **Yes (`0.5–80 m`)** | **NMS-Free (`Det P95 = 3.75 ms`)** | **Measured (`Tesla T4`, 21 seqs / `8,008f`): `25.98 ms` (`38.50 FPS`), `P95 = 29.52 ms`, `1.70 GB VRAM`** | Requires one-time per-GPU engine cache & camera extrinsics setup (mitigated by `Auto-FOE`) |

Source: `KLTN-FA26AI50-ADAS` literature and benchmark comparison (`Table 3.1`).

![System-Level SOTA Throughput and VRAM Comparison](./media/fig_sota_01_system_comparison.png)

*Figure F.5.3. System-level throughput (`FPS` vs. `30 FPS` real-time floor) and peak GPU memory (`GB` vs. `2.0 GB` edge ceiling) comparing published 2D panoptic networks (`[Ref]`), heavy ViT-Large metric depth pipelines (`[Ref]`), and `KLTN-FA26AI50-ADAS` measured on NVIDIA Tesla T4 (`38.5 FPS`, `1.70 GB`).*

Source: `KLTN-FA26AI50-ADAS` system-level SOTA analysis (`Figure 3.1`).

---

### **F.6 Cross-Platform Application Engineering (`Windows x64` and `NVIDIA Jetson Orin Nano`)**

To bridge cloud GPU validation (`Kaggle Tesla T4`) to real-world desktop and embedded deployment, the complete pipeline is packaged as a standalone cross-platform application (**`adas_app v1.0.0`** under `/KLTN-ADAS/adas_app/`) requiring zero `PyTorch` or `scipy` dependencies on Windows consumer targets.

#### ***F.6.1 Five-Thread Zero-Queue-Lag Runtime and `FrameRecord v1.0.0` Contract***

Naive multi-threaded camera prototypes use FIFO queues that accumulate multi-second frame lag whenever disk I/O or UI rendering stalls. `adas_app v1.0.0` eliminates queue lag structurally via a lock-free **`LatestFrameSlot` (`maxsize = 1`, drop-oldest overwrite policy)** connecting five isolated threads (Table F.6.1).

Table F.6.1. Five-thread zero-queue-lag runtime architecture of `adas_app v1.0.0`.

| Thread / Worker | Repository Module Path | Cadence | Responsibility & Isolation Contract |
| :--- | :--- | :---: | :--- |
| **1. `CameraGrabberThread`** | `adas_app/io/camera_grabber.py` | `30–60 Hz` | Ingests USB UVC (`DirectShow`/`V4L2`), Jetson MIPI CSI-2 (`nvarguscamerasrc` GStreamer), MP4/AVI video, or `KITTI` image folders into `LatestFrameSlot` with auto-reconnect. |
| **2. `PerceptionWorkerThread`** | `adas_app/core/perception_pipeline.py` | `~38.5 Hz` (`T4`) | Reads newest frame + lock-free `ConfigSnapshot`, executes `1 -> 3 -> 2 -> 4` perception + `ClothoidDepthVOEngine v5.1`, emits immutable `FrameRecord v1.0.0`. |
| **3. `MainWindow` (`PySide6`)** | `adas_app/ui/main_window.py` | `60 Hz` | Renders HUD (`OpenCV` + `QPainter`), 6-stage latency bar, and 8-row ISO target stack without blocking AI execution. |
| **4. `AudioAlertWorker`** | `adas_app/io/audio_worker.py` | Event-driven | Plays synthesized ISO 15623 / 17361 WAV alerts (Critical triple-beep, Caution double-beep, LDW rumble) with cooldowns and stationary mute lock. |
| **5. `SessionRecorderWorker`** | `adas_app/io/session_recorder.py` | Async disk I/O | Streams 5-file forensic blackbox bundles (`video.mp4`, `frames.jsonl`, `events.jsonl`, `session_meta.json`, `SHA256SUMS.txt`). |

Source: `adas_app v1.0.0` software design specification (`Table 5.1`).

Every frame emitted by `PerceptionWorkerThread` adheres to the immutable `FrameRecord v1.0.0` JSON contract (logged in `frames.jsonl` and verified by `offline_replay_benchmark.py`), paired with a 6-block atomic YAML configuration (`input_source`, `inference`, `calibration`, `safety`, `hud`, `recording_audio`) saved with `300 ms` write-then-rename debouncing:

```json
{
  "schema_version": "1.0.0",
  "run_id": "kltn_fa26ai50_21seq_benchmark",
  "seq_id": "0000",
  "frame_idx": 42,
  "timestamp_s": 4.20,
  "latency_ms": {
    "det": 3.46, "byt": 0.90, "dep": 6.90,
    "ttc": 0.76, "lan": 8.86, "fus": 5.27, "total_ai": 25.98
  },
  "tracks": [
    {
      "track_id": 7, "class_name": "car", "conf": 0.91,
      "bbox_xyxy": [540.2, 182.5, 688.4, 295.0],
      "distance_m": 16.42, "rel_velocity_mps": -2.15,
      "ttc_s": 7.64, "in_ego_lane": true, "fcw_level": "SAFE"
    }
  ],
  "lanes": {
    "l1_points": [], "l2_points": [], "vl2_active": false,
    "lateral_offset_m": 0.14, "ldw_state": "SAFE"
  },
  "safety": {
    "fcw_global": "SAFE", "ldw_global": "SAFE",
    "ego_stationary": false, "intersection_open": false
  }
}
```

#### ***F.6.2 Multi-Target Hardware Routing and Packaging (`Windows` & `Jetson Orin Nano`)***

To prevent namespace collisions between `onnxruntime-directml` and `onnxruntime-gpu` on Windows—and to avoid PyPI `opencv-python` wheels overwriting JetPack's hardware-accelerated GStreamer `NVMM` CSI drivers on Jetson—`adas_app/deploy/package_release.py` builds three isolated deployment targets validated prior to model loading by zero-copy `mmap` ONNX binary inspection (`adas_app/inference/onnx_inspector.py`, Table F.6.2). When running headless on an embedded Jetson board without an HDMI display, `adas_app/web_headless/mjpeg_server.py` serves live annotated HUD streams over local Wi-Fi/Ethernet at `http://0.0.0.0:8080`.

Table F.6.2. Cross-platform hardware routing and release packaging matrix (`adas_app/deploy/`).

| Target Profile | Target OS & Architecture | Accelerated Execution Provider | Installer & Packaging Scripts | Native Hardware Integration |
| :--- | :--- | :--- | :--- | :--- |
| **`win-dml`** | Windows 10/11 `x64` (Intel Iris Xe / AMD Radeon iGPU) | `ORT-DirectML` (`FP16/FP32`) | `setup_windows.ps1` + `build_windows_exe.ps1` + `package_release.py --target win-dml` | DirectShow USB webcam, standalone `PyInstaller --onedir` `.exe` + `.lnk` shortcut |
| **`win-rtx`** | Windows 10/11 `x64` (NVIDIA RTX dGPU) | `TensorRT FP16` + `ORT-CUDA` | `requirements_win_nvidia.txt` + `package_release.py --target win-rtx` | NVML GPU telemetry, cached `.engine` plans, Desktop `.lnk` shortcut |
| **`jetson-bundle`** | NVIDIA Jetson Orin Nano (`JetPack 6 aarch64`, `8 GB`) | `TensorRT FP16` + `ORT-CUDA` | `setup_jetson.sh` (`venv --system-site-packages`) + `jetson_max_perf.sh` + `kltn-adas.service` | MIPI CSI-2 `nvarguscamerasrc` NVMM DMA, thermal `sysfs`, `.desktop` + `systemd` auto-boot |

Source: `adas_app/deploy/` cross-platform release matrix (`Table 5.2`).

#### ***F.6.3 Dark Automotive GUI Walkthrough and Application Acceptance Gates***

The `PySide6` user interface uses a low-glare **Dark Automotive** theme (`#0B0F19` canvas, `#151B2B` control panels) with instant bilingual switching (`English` / `Vietnamese`, `adas_app/ui/locales/{en,vi}.json`). Figures F.6.1 through F.6.7 document the complete operational workflow from cold-start `Warmup x10` initialization through Desktop Split-View tabs (`Source`, live 8-row ISO Target Stack HUD, `Calib`, `HUD`, `Safety`) to touch-friendly Fullscreen Cockpit Mode (`F11`). Table F.6.3 summarizes the 12 automated Application Acceptance Gates (`AG-01..AG-12`) verified in CI (`28/28 pytest PASSED`).

![Cold-Start Engine Initialization Dialog](./media/fig_ui_01_engine_init.jpg)

*Figure F.6.1. Non-blocking cold-start engine initialization and `Warmup x10` CUDA/ORT JIT dialog (`adas_app v1.0.0`).*

Source: `adas_app v1.0.0` UI verification (`Figure 5.1`).

![Desktop Split-View Source Tab](./media/fig_ui_03_source_tab.jpg)

*Figure F.6.2. Desktop Split-View (`Source` Tab): multi-source input selector, GPU acceleration backend routing, and live 6-stage `35.0 ms` real-time latency budget bar.*

Source: `adas_app v1.0.0` UI verification (`Figure 5.2`).

![Live Perception Running HUD and 8-Row ISO Target Stack](./media/fig_ui_02_running_hud.jpg)

*Figure F.6.3. Live perception HUD displaying semantic Clothoid corridor carpet, physical/virtual lane boundaries, top-left `FCW | LDW` status banner, and right-aligned 8-row Unified ISO Target Stack separating `[EGO]` vs. `[OUT]` targets.*

Source: `adas_app v1.0.0` UI verification (`Figure 5.3`).

![Interactive Camera Extrinsics Calibration Tab](./media/fig_ui_04_calib_tab.jpg)

*Figure F.6.4. Interactive camera extrinsics (`height`, `pitch`, `focal length`), draggable Horizon/Hood ROI guides, and online `Auto-FOE` horizon calibration (`Calib` Tab).*

Source: `adas_app v1.0.0` UI verification (`Figure 5.4`).

![Multi-Preset HUD Controls Tab](./media/fig_ui_05_hud_tab.jpg)

*Figure F.6.5. Multi-preset HUD controls (`Minimal`, `Standard`, `Full Tech`) and independent `[EGO]`, `[OUT]`, `L1/L2`, and `VL2` layer switches (`HUD` Tab).*

Source: `adas_app v1.0.0` UI verification (`Figure 5.5`).

![Clamped ISO Safety Thresholds Tab](./media/fig_ui_06_safety_tab.jpg)

*Figure F.6.6. Hard-clamped ISO 15623 (FCW) and ISO 17361 (LDW) safety threshold configuration and audio alert controls (`Safety` Tab).*

Source: `adas_app v1.0.0` UI verification (`Figure 5.6`).

![In-Vehicle Fullscreen Cockpit Mode](./media/fig_ui_07_cockpit_mode.jpg)

*Figure F.6.7. In-vehicle Fullscreen Cockpit Mode (`F11`) maximizing forward road visibility with a touch-friendly bottom control bar (`REC`, `HUD Preset`, `Mute`, `Exit`).*

Source: `adas_app v1.0.0` UI verification (`Figure 5.7`).

Table F.6.3. Verification status of the 12 Application Acceptance Gates (`adas_app v1.0.0`).

| Gate ID | Technical Acceptance Criterion | Automated Verification Artifact | Status |
| :---: | :--- | :--- | :---: |
| **AG-01** | Cold-start warmup (`x10`) eliminates first-frame JIT latency spike | `WarmupDialog` & runtime latency profiler | **PASS** |
| **AG-02** | Lock-free `LatestFrameSlot` (`maxsize = 1`, zero queue lag) | `adas_app/tests/test_core_contracts.py` | **PASS** |
| **AG-03** | Atomic `ConfigSnapshot` swap + `300 ms` debounced YAML save | `adas_app/tests/test_config_manager.py` | **PASS** |
| **AG-04** | Clamped ISO 15623 / 17361 safety bounds (`crit <= caut - 0.20 s`) | `adas_app/tests/test_config_manager.py` | **PASS** |
| **AG-05** | Pure-NumPy `StandaloneByteTracker` (zero `scipy` dependency) | `adas_app/tests/test_bytetrack.py` | **PASS** |
| **AG-06** | Zero-copy `mmap` ONNX binary validator & multi-backend router | `adas_app/tests/test_inference_backend.py` | **PASS** |
| **AG-07** | Per-level audio cooldown + stationary vehicle mute lock | `adas_app/tests/test_io_workers.py` | **PASS** |
| **AG-08** | 5-file forensic Blackbox recorder with `SHA256SUMS.txt` manifest | `adas_app/tests/test_io_workers.py` | **PASS** |
| **AG-09** | Headless `MJPEGStreamServer` HTTP browser telemetry (`:8080`) | `adas_app/tests/test_web_headless.py` | **PASS** |
| **AG-10** | Instant runtime bilingual `EN` / `VI` switching (`en.json`, `vi.json`) | `adas_app/tests/test_ui_i18n.py` | **PASS** |
| **AG-11** | Full 834-frame Desktop & Cockpit offscreen MP4 video rendering | `scripts/render_ui_replay_video.py` | **PASS** |
| **AG-12** | `28/28 pytest` cases + `scripts/audit_adas_rules.py` exit `0` in CI | `.github/workflows/ci.yml` | **PASS** |

Source: `adas_app v1.0.0` Continuous Integration test suite (`Table 5.3`).

---

### **F.7 Edge-Case Analysis, Scope Boundaries, Cryptographic Provenance, and Reproducibility**

#### ***F.7.1 Qualitative Failure Cases and Scope Transparency***

Sequential frame-by-frame inspection across the `KITTI` replays highlights four inherent monocular edge conditions (Figure F.7.1) alongside three explicit scope boundaries:
1. **Severe Near-Field Occlusion**: Large adjacent vans can temporarily block painted lane lines or pedestrians stepping from behind parked vehicles; `StandaloneByteTracker`'s 30-frame `track_buffer` and `VL2` 3D curb synthesis mitigate short occlusions until line-of-sight is restored.
2. **Distant Small Objects (`< 32 x 32 px`)**: Beyond `55–60 m`, pedestrians and vehicles subtend few pixels at `640 x 640` detector resolution, increasing depth variance; `H4` far-field gating (`> 40 m`) and the `20%` inner ROI inset prevent distant background noise from triggering false ego-lane alerts.
3. **Wide Unmarked Intersections (`353` frames)**: Where both painted markings and raised side curbs vanish across multi-way junctions, `LDW` intentionally transitions into `Standby` (`441` frames total) rather than extrapolating hallucinated lane lines.
4. **Dappled Tree Shadows and High-Contrast Solar Glare**: Rapid exposure transitions (`Seq 0000`) momentarily lower `UFLDv2` anchor confidence, absorbed by `B-Spline + EMA` temporal smoothing for occlusions under `0.5 s`.

![Qualitative Edge-Case Gallery from Tesla T4 Replay](./media/fig_exp_03_failure_gallery.jpg)

*Figure F.7.1. Qualitative edge-case gallery from NVIDIA Tesla T4 replay: (a) near-field occlusion and narrow parked-car corridor, (b) high-contrast tree shadows and dappled lighting, and (c) wide unmarked intersection with distant small objects (`< 32 x 32 px`).*

Source: `KLTN-FA26AI50-ADAS` sequential visual audit (`Figure 6.14`).

**Explicit Scope Boundaries**:
- **Advisory SAE Level-0 Scope**: `KLTN-FA26AI50-ADAS` provides visual and acoustic driver warnings only and does not actuate vehicle CAN-bus braking or steering.
- **Two-Regime Depth Resolution (`518 px` vs. `154 x 518`)**: Compressing panoramic `KITTI` inputs to `154 x 518` accelerates `Depth Anything V2` `3.23x` (`6.90 ms`) while maintaining `1.439 m` zero-leakage `Strict-OOD` `MAE` in the critical `1.5–15 m` FCW zone (`2.417 m` in `1.5–25 m`), trading off higher far-field depth error beyond `25–40 m` (`5.136 m` on `1.5–40 m`; `7.249 m` unfiltered `1–80 m`) compared to `0.671 m` at native `518 px` short-edge resolution.
- **Cloud `Tesla T4` Benchmarks vs. Physical `Jetson Orin Nano` Vehicle Telemetry**: While the `jetson-bundle` (`JetPack 6 aarch64`, `setup_jetson.sh`, `jetson_max_perf.sh`, `kltn-adas.service`, and MIPI CSI-2 `nvarguscamerasrc` GStreamer ingestion) is fully engineered and verified well below the `8 GB` memory limit (`1738.88 MB` peak VRAM), physical in-vehicle thermal and power telemetry on a mounted `Jetson Orin Nano` board and formal human-driver SUS/CSAT usability trials remain scheduled for post-capstone field testing.

#### ***F.7.2 Cryptographic Provenance Register and Build Reproducibility***

Table F.7.1 records the cryptographic `SHA-256` provenance of the trained weights and executed benchmark artifacts in `KLTN-FA26AI50-ADAS`, followed by the exact commands required to reproduce all audits, automated tests, and cross-platform release bundles from `/KLTN-ADAS/`.

Table F.7.1. Register of executed `KLTN-FA26AI50-ADAS` model weights, benchmark runs, and cryptographic provenance (`SHA-256`).

| Artifact / Executed Benchmark | Identifier / Filename | Scope / Size | Cryptographic Fingerprint (`SHA-256` Prefix) & Verified Outcome |
| :--- | :--- | :---: | :--- |
| **Subsystem 1 Detector (`BDD100K`)** | `yolov10s best.pt` (`100` ep, 3 seeds) | `15.76 MB` | `ec10d544...` (`BDD100K mAP50 = 53.52%`; `KITTI` 3-seed `MOTA = 55.09 ± 0.87%`) |
| **Subsystem 2 Lane Model (`CULane`)** | `culane_res18.pth` (`UFLDv2-R18`) | `787.03 MB` | `95661637...` (`4.70 ms` pure GPU; `71.50%` stratified FP16 / `76.20%` `[Ref]`) |
| **Subsystem 3 Metric Depth (`VKITTI`)** | `depth_anything_v2_metric_vkitti_vits.pth` | `94.63 MB` | `9203e538...` (`0.671 m` full-res OLS / `1.439 m` zero-leakage `Strict-OOD` near) |
| **Full 21-Seq Benchmark (`Tesla T4`)** | `q2_scientific_benchmark_report.json` | `8,008` `KITTI` frames (`21` seqs) | `Mean = 25.98 ms` (`38.50 FPS`), `P95 = 29.52 ms`, `VRAM = 1738.88 MB`, `98.73%` Adj. Supp. |
| **9-Variant On-GPU Ablation (`T4`)** | `master_case_4_20261129T073527Z` | `834` `KITTI` frames (`9` variants) | `Proposed Full = 27.34 ms` in-session, `-93.8%` corridor jitter, `-69.5%` `Auto-FOE` error |
| **11-Gate Kinodynamic Oracle** | `scripts/offline_replay_benchmark.py` | `834` `KITTI` frames | `UNIFIED MASTER ALL_PASS = True` (`H1–H5`, `G1–G6`, `SAFETY`) |
| **Offscreen UI Replay Renders** | `scripts/render_ui_replay_video.py` | `834` frames (`Desktop` & `Cockpit`) | Verified offscreen `PySide6` MP4 renders (`EN`, `--no-vl2`) |
| **CI & Scientific Integrity Suite** | `.github/workflows/ci.yml` | `28` `pytest` cases + static audit | `28/28 PASSED`, `scripts/audit_adas_rules.py` exit code `0` (`PASS`) |

Source: `KLTN-FA26AI50-ADAS` provenance manifest (`Table A.1`).

```powershell
# Reproduce static scientific integrity audit, 28 automated tests, 11-gate replay oracle, and 3-target packaging from /KLTN-ADAS/
pip install -r requirements.txt
python scripts/audit_adas_rules.py
python -m pytest adas_app/tests/ -v
python scripts/offline_replay_benchmark.py
python adas_app/deploy/package_release.py --target win-dml
python adas_app/deploy/package_release.py --target win-rtx
python adas_app/deploy/package_release.py --target jetson-bundle
```
