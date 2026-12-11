## **Appendix F. Edge-GPU Experimental Investigation and Cross-Platform Deployment (`KLTN-FA26AI50-ADAS` on Kaggle Tesla T4, Windows, and Jetson Orin Nano)**

This appendix documents the parallel Edge-GPU experimental and cross-platform deployment track (**`KLTN-FA26AI50-ADAS`**) of the capstone project *"Real-time Vision-Based Lane Detection, Object Detection, and Collision Warning System for Driver Assistance"*. Whereas Chapters I–VII and Appendices A–E focus on the smartphone NPU (`Snapdragon 778G Hexagon HTP`) and geometric range-estimation pipeline, `KLTN-FA26AI50-ADAS` investigates whether three specialized modern neural architectures—NMS-free object detection (`YOLOv10s`), hybrid-anchor lane detection (`UFLDv2 ResNet-18`), and dense foundation monocular metric depth (`Depth Anything V2 Metric ViT-S`)—can execute concurrently with a 3D cubic Clothoid kinodynamic fusion engine (`ClothoidDepthVOEngine v5.1`) inside a strict automotive real-time envelope ($\le 35.0\text{ ms}$, $\ge 30\text{ FPS}$, $< 2.0\text{ GB}$ VRAM) on an inference-class GPU (**Kaggle NVIDIA Tesla T4, 16 GB**) for deployment onto **Windows 10/11 `x64` (`DirectML` and `CUDA/TensorRT`)** and **NVIDIA Jetson Orin Nano (`JetPack 6 aarch64`)**.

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
   On panoramic `KITTI` frames (`1242 x 375`, aspect `3.31:1`), images resize directly to `[1, 3, 154, 518]` (`max_edge = 518`, divisible by ViT patch size `14`). On `16:9` consumer dashcams (`1920 x 1080`), an **Active Driving ROI Band** `[depth_top_crop_y_px : hood_cutoff_y_px]` crops uninformative sky and the static ego hood prior to `154 x 518` inference, preserving native aspect ratio without re-exporting ONNX weights. For each tracked object bounding box $[x_1, y_1, x_2, y_2]$, background border bleeding is suppressed via asymmetric inner cropping (`inset_x = 0.20`, `inset_top = 0.10`, `inset_bottom = 0.25`), and calibrated metric depth is computed as:
   $$Z_{\text{calib}} = s_f \cdot \left(\alpha \cdot \operatorname{median}\!\left(Z_{\text{pred}}(\mathcal{R}_{\text{ROI}})\right) + \beta\right)$$
   where $s_f = f_u / f_{\text{ref}}$ scales for camera focal length, $(\alpha, \beta) = (0.997823,\; 0.059170)$ for full-resolution (`518 px` short-edge) standalone inference (`4,294` Velodyne LiDAR pairs), and $(\alpha, \beta) = (0.6434,\; -0.0897)$ for compressed `154 x 518` real-time inference fitted strictly on the 5 `VKITTI-Overlap` sequences with zero test leakage onto the 16 `Strict-OOD` sequences (5-fold sequence-disjoint Huber cross-validation confirms $\alpha \in [0.648, 0.665]$).

2. **1D Adaptive Kalman Filter & Optical Looming Auxiliary Estimator**:
   Each active `track_id` maintains a 2-state constant-velocity kinematic filter $\mathbf{x}_k = [Z_k,\; v_{z,k}]^T$ over frame interval $\Delta t$, subject to physical acceleration clamping ($|v_{z,k} - v_{z,k-1}| \le a_{\max}\Delta t$, $a_{\max} = 6.0\text{ m/s}^2$). When a lead target is closing ($v_{\text{closing}} = -v_{z,k} > 0.30\text{ m/s}$):
   $$\text{TTC}_{\text{kalman}} = \max\!\left(0.1,\; \frac{Z_k}{v_{\text{closing}}}\right)$$
   Alongside depth-derived `TTC`, an **Optical Looming** estimator tracks the exponential moving average of bounding-box area $A_k$ and evaluates $\text{TTC}_{\text{loom}} = 2 A_k / (\Delta A / \Delta t)$ from pinhole scale expansion ($A \propto 1/Z^2 \Rightarrow dA/dt = -(2A/Z)(dZ/dt)$). Track states inactive for longer than `TTL = 3.0 s` are evicted automatically.

3. **Object-Masked KLT Visual Odometry, Cubic Clothoid Corridor, `VL2`, and `Auto-FOE`**:
   Sparse KLT features are sampled strictly outside dynamic vehicle/VRU bounding boxes and above `hood_cutoff_y_px`. Pairing 2D optical flow with calibrated metric depth yields ego velocity $v_{\text{ego}}$ and yaw rate $\omega$ without CAN-bus sensors. In Bird's-Eye View (BEV), the ego centerline over longitudinal arc length $s$ follows a cubic Clothoid:
   $$x(s) = \frac{1}{2} k_0 s^2 + \frac{1}{6} \gamma s^3, \qquad k_0 = \frac{\omega}{\max(v_{\text{ego}}, v_{\min})}$$
   A four-state steering phase machine (`STRAIGHT -> ENTERING -> APEX -> EXITING`) eliminates curve-exit unwind lag (`0 frames`) and locks stationary drift to `0.000 px`. Non-object 3D road pixels synthesize a virtual right curb (**`VL2`**, `curb_elevation_thresh_m = 0.14 m`) when physical right-lane paint (`Lane 2`) vanishes, while straight-driving optical flow rays solve a Huber-weighted Focus-of-Expansion system (`Auto-FOE`, $< 0.02\text{ ms/frame}$) to self-calibrate camera pitch (`horizon_y_px`). Table F.2.1 defines the clamped ISO safety thresholds.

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

**Domain Motivation and Preprocessing**: Off-the-shelf COCO-pretrained detectors suffer from domain and taxonomy mismatch in automotive scenes—under-representing small distant vehicles, daytime shadow contrast, and rider/cyclist Vulnerable Road Users (VRUs). To establish a dedicated urban driving representation, four modern YOLO architectures spanning three generational designs—`YOLOv10n`, `YOLOv8s`, `YOLO11s`, and `YOLOv10s`—were trained under identical experimental controls (`100` epochs, `imgsz = 640`, random `seed = 17`, NVIDIA Tesla T4 GPU) across all **10 `BDD100K` traffic categories**: `pedestrian`, `rider`, `car`, `truck`, `bus`, `train`, `motorcycle`, `bicycle`, `traffic light`, and `traffic sign`. Input `1280 x 720` frames undergo aspect-preserving letterbox resizing to `640 x 640` with neutral gray padding `(114, 114, 114)`, `[0, 1]` normalization, and exact inverse-letterbox coordinate unpadding with padding-band artifact rejection.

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
- **Pareto Efficiency Over `YOLOv8s` and `YOLO11s`**: While `YOLOv10n` (`2.3M` parameters) drops `-6.99` percentage points in `mAP50` (`46.53%` vs. `53.52%`), reducing small-object and VRU recall (`42.81%`), **`YOLOv10s`** matches `YOLO11s` exactly in `mAP50-95` (`30.22%`) and Precision (`74.02%`) and comes within `0.18` percentage points of `YOLOv8s` (`30.22%` vs. `30.40%` `mAP50-95`), while requiring **`35.7%` fewer parameters** (`7.2M` vs. `11.2M`), **`24.5%` fewer GFLOPs** (`21.6` vs. `28.6`), and a `15.76 MB` checkpoint.
- **Deterministic NMS-Free Latency**: Through Consistent Dual Assignments (combining one-to-many supervision during `BDD100K` training with a duplicate-free one-to-one head at inference), `YOLOv10s` eliminates greedy Non-Maximum Suppression completely (`0.00 ms` vs. `0.91–0.93 ms` in `YOLOv8s`/`YOLO11s`). This cuts standalone PyTorch detection latency by **`8.6%` relative to `YOLOv8s`** (`8.82 ms` vs. `9.65 ms`) and **`15.4%` relative to `YOLO11s`** (`8.82 ms` vs. `10.42 ms`), preventing NMS latency spikes in dense urban traffic.

Figures F.3.1 through F.3.4 present the 100-epoch training convergence, per-class Precision-Recall (`BoxPR`) curves, normalized 10-class confusion matrix, and empirical accuracy–latency Pareto frontier on `BDD100K`.

![YOLOv10s 100-Epoch Training Convergence on BDD100K](./media/fig_sub1_01_yolov10s_training.png)

*Figure F.3.1. `YOLOv10s` 100-epoch training and validation convergence curves (`box_loss`, `cls_loss`, `dfl_loss`, Precision, Recall, `mAP50`, and `mAP50-95`) on 10-class `BDD100K`.*

Source: Subsystem 1 `BDD100K` training run (`Figure 6.1`).

![YOLOv10s 10-Class Precision-Recall Curve on BDD100K](./media/fig_sub1_02_yolov10s_pr_curve.png)

*Figure F.3.2. `YOLOv10s` per-class Precision-Recall (`BoxPR`) curves across all 10 `BDD100K` validation categories (`all-classes mAP50 = 53.52%`).*

Source: Subsystem 1 `BDD100K` validation evaluation (`Figure 6.2`).

![YOLOv10s Normalized 10-Class Confusion Matrix on BDD100K](./media/fig_sub1_03_confusion_matrix.png)

*Figure F.3.3. `YOLOv10s` normalized 10-class confusion matrix on `BDD100K` validation split showing diagonal separation across vehicles, VRUs, and traffic control objects.*

Source: Subsystem 1 `BDD100K` validation evaluation (`Figure 6.3`).

![Multi-Generation YOLO Pareto Frontier on BDD100K](./media/fig_sub1_04_detection_pareto.png)

*Figure F.3.4. Multi-generation YOLO evaluation on `BDD100K`: (a) backbone/head execution vs. greedy NMS overhead, and (b) empirical `mAP50-95` vs. standalone detection latency Pareto frontier.*

Source: Subsystem 1 multi-generation benchmark (`Figure 6.4`).

#### ***F.3.2 Pure-NumPy `StandaloneByteTracker` and Cross-Dataset Generalization on `KITTI Tracking`***

**Cross-Dataset Evaluation Protocol (`BDD100K -> KITTI Tracking`)**: Rather than training and testing on subsets of the same camera rig, the `BDD100K`-trained detectors (`1280 x 720` US urban dashcams) were evaluated directly on **`KITTI Tracking`** (`1242 x 375` European vehicle camera @ `10.0 Hz`) with zero `KITTI` fine-tuning. Scoring follows the official **class-filtered 2-class `KITTI TrackEval` protocol** at `IoU >= 0.50`: `BDD100K` `car` predictions map to `KITTI` `Car` (`Car + Van -> Car` ground truth), `pedestrian` maps to `Pedestrian`, and annotated `DontCare` regions are excluded from false-positive penalties.

**Pure-NumPy `StandaloneByteTracker`**: To eliminate `scipy`/`lap` C-extension conflicts across Windows PyInstaller bundles and `aarch64` JetPack environments, `adas_app/inference/standalone_bytetrack.py` implements two-stage `BYTE` association via an exact pure-NumPy $O(N^2 M)$ **Kuhn–Munkres (Hungarian)** solver paired with a constant-velocity Kalman box predictor (`track_high_thresh = 0.50`, `track_buffer = 30` frames). High-confidence boxes match active tracks in Stage I, while low-confidence boxes (`track_low_thresh`) recover partially occluded vehicles and pedestrians in Stage II without heavy ReID networks (`BoT-SORT`).

Table F.3.2 consolidates four `KITTI` tracking experiments on NVIDIA Tesla T4: (1) zero-shot `COCO` vs. `BDD100K` domain transfer (`834` frames), (2) 3-seed confirmation (`seeds 17, 29, 43`, $N = 3$) between `YOLOv8s` and `YOLOv10s`, (3) TensorRT FP16 ByteTrack `track_low_thresh` sweep, and (4) full **21-sequence (`8,008`-frame)** evaluation.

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
1. **`+11.12` Percentage-Point Cross-Dataset Gain from `BDD100K` Training**: Replacing generic `COCO` weights with `BDD100K`-trained weights on `YOLOv10s` boosts `KITTI` 2-class `MOTA` from `43.97%` to **`55.09%`**, `IDF1` from `62.42%` to **`71.63%`**, and `HOTA` from `47.67%` to **`59.55%`**, confirming strong transfer across camera aspect ratios (`16:9 -> 3.31:1`) and road environments.
2. **Multi-Seed Stability Over `YOLOv8s`**: Across three independent seeds (`17, 29, 43`), `YOLOv10s` achieves **`+2.07` percentage points higher mean `MOTA`** (`55.09 ± 0.87%` vs. `53.02 ± 1.07%`) and **fewer ID switches** (`46.0` vs. `53.7`) than `YOLOv8s`, as NMS-free one-to-one training avoids heuristic box suppression snapping during close vehicle passings.
3. **Optimal Secondary ByteTrack Threshold (`track_low_thresh = 0.30`) & Full 8,008-Frame Scalability**: Under TensorRT FP16 (`3.46 ms` detector forward + `0.90 ms` overlapped NumPy association), `track_low_thresh = 0.30` rejects shadow false positives present at `0.10–0.20` to maximize `MOTA` (`50.77%`), `IDF1` (`71.23%`), and `HOTA` (`58.47%`) with minimum `ID_Sw` (`56`, Figure F.3.5), scaling to **`58.57%` Car `MOTA` (`62.95%` `HOTA`)** and **`53.75%` 2-class `MOTA`** across all `8,008` `KITTI` frames.

![ByteTrack Secondary-Threshold Sensitivity on KITTI Tracking](./media/fig_sub1_05_bytetrack_ablation.png)

*Figure F.3.5. ByteTrack secondary association threshold (`track_low_thresh`) sensitivity across 834 `KITTI Tracking` frames (`IDF1` vs. `ID Switches`, TensorRT FP16 `YOLOv10s`).*

Source: Subsystem 1 TensorRT ByteTrack ablation (`Figure 6.5`).

---

### **F.4 Hybrid-Anchor Lane Detection (`UFLDv2-R18`) and LiDAR-Calibrated Metric Depth (`DA-V2 ViT-S`)**

#### ***F.4.1 Subsystem 2: `UFLDv2 ResNet-18` Performance and Temporal Smoothing***

`UFLDv2 ResNet-18` formulates lane localization as sparse hybrid row-anchor (ego lanes `L1, L2`) and column-anchor (outer lanes `{0, 3}`) ordinal classification over bottom-cropped road images (`crop_ratio = 0.6`, resized to `320 x 1600`). Table F.4.1 and Figure F.4.1 summarize standalone GPU throughput, `CULane` 9-scenario FP16 parity, and `B-Spline + EMA` jitter reduction on NVIDIA Tesla T4.

Table F.4.1. Subsystem 2 `UFLDv2 ResNet-18` lane detection benchmark on `CULane` (9 scenarios) and `KITTI` (`834` frames, NVIDIA Tesla T4).

| Benchmark Metric | Measured `Tesla T4` Result | Reference / Engineering Target | Technical Notes |
| :--- | :---: | :---: | :--- |
| **Pure GPU Forward Latency** | `4.70 ± 0.12 ms` (`~212.8 FPS`) | `<= 10.0 ms` | Standalone `FP16` forward pass (`830–1,150 MB` VRAM) |
| **`CULane` Overall `F1-measure`** | `71.50%` (`315f` stratified FP16 parity) | `76.20%` `[Ref]` full test (`34,680f`) | `Normal: 90.14%`, `Crowded: 76.47%`; `Crossroad` FP omitted on 35f subset |
| **Integrated Stage Latency (`Lan`)** | `8.856 ms` (`P95 = 10.283 ms`) | `<= 10.5 ms` | Speed Gate retains `pytorch_fp16` (`7.26 ms` vs. `10.38 ms` `ORT-CUDA`) |
| **`KITTI` Offset & Temporal Smoothing** | `0.12 m` offset / **`-71.4%` jitter** | `<= 0.35 m` / `>= 50%` reduction | `B-Spline + EMA` adds `+0.08 ms` CPU overhead |

Source: `KLTN-FA26AI50-ADAS` Subsystem 2 benchmark logs (`Table 6.3`; `culane_res18.pth` `SHA-256: 95661637...`).

![UFLDv2-R18 F1-Measure Across 9 CULane Driving Scenarios](./media/fig_sub2_01_culane_scenarios.png)

*Figure F.4.1. `UFLDv2 ResNet-18` `F1-measure` breakdown across the 9 `CULane` driving scenarios.*

Source: Subsystem 2 `CULane` evaluation (`Figure 6.6`).

#### ***F.4.2 Subsystem 3: Two-Regime Velodyne LiDAR Calibration and `1D Adaptive Kalman` TTC***

Whereas heavy ViT-Base/Large metric depth networks (`UniDepth`, `Metric3D v2`) require `2.8–5.2 GB` VRAM and `45–76 ms/frame`, **`Depth Anything V2 Metric ViT-S`** (`24.8M` parameters) occupies **`86.90 MB`** of model-tensor VRAM (`~32x` lighter) and executes in **`6.90 ms`** under Mixed-FP16 `ONNX-CUDA` (`154 x 518`). Table F.4.2 and Figure F.4.2 report both the full-resolution standalone regime (`518 px` short-edge, `4,294` Velodyne LiDAR pairs) and the zero-leakage `5 VKITTI-Overlap -> 16 Strict-OOD` real-time regime (`154 x 518`) across all 21 `KITTI` sequences.

Table F.4.2. Subsystem 3 `Depth Anything V2 Metric ViT-S` LiDAR calibration and `TTC` velocity benchmark across full-resolution (`518 px`) and zero-leakage 21-sequence real-time (`154 x 518`) regimes.

| Evaluation Regime & Resolution | Metric | Measured `Tesla T4` Result | Calibration & Physical Interpretation |
| :--- | :--- | :---: | :--- |
| **`KITTI Depth` `1,000` Images (`518 px` short-edge)** | Forward / VRAM / Raw `AbsRel` ($\delta_1$) | `15.04 ms` / `86.90 MB` / `0.1818` (`71.21%`) | Uncalibrated `RMSE = 6.98 m`, $\delta_2 = 90.04\%$, $\delta_3 = 95.23\%$ |
| **Full-Res Object–LiDAR Pairs (`4,294` pairs, `518 px`)** | `MAE_Z` / `RMSE_Z` / `AbsRel` | **`0.671 m`** / **`1.229 m`** / **`2.35%`** | OLS fit: $\alpha = 0.997823$, $\beta = 0.059170$ |
| **5-Fold Seq-Disjoint Huber CV (`154 x 518`, 21 Seqs)** | Near `1.5–15 m` / FCW `1.5–25 m` / `1.5–40 m` | **`1.210 m`** (`11.69%`) / **`2.097 m`** / `4.177 m` | `8,721` unoccluded cars (`364` tracks), $\alpha \in [0.648, 0.665]$ |
| **Zero-Leakage `5 VKITTI -> 16 Strict-OOD` (`154 x 518`)** | Near `1.5–15 m` (`1,506` pairs) / FCW `1.5–25 m` (`3,206` pairs) | **`1.439 m`** ($\delta_1 = 80.21\%$) / **`2.417 m`** ($\delta_1 = 77.35\%$) | Frozen $\alpha = 0.6434$, $\beta = -0.0897$; `1.5–40 m`: `5.136 m`; unfiltered `1–80 m`: `7.249 m` |
| **Closing Velocity (`518 px` near vs. `154 x 518` `7,266` steps)** | `MAE_vz` (`Theil-Sen` vs. `1D Adaptive Kalman`) | **`0.21` vs. `0.33 m/s`** / **`3.66` vs. `3.71 m/s`** | Selects `1D Adaptive Kalman` (`46.4 us/step`, zero 7-frame lag) + `TTC = 2A/(dA/dt)` |

Source: `KLTN-FA26AI50-ADAS` Subsystem 3 Velodyne LiDAR calibration & 21-sequence depth audit (`Table 6.4`; `depth_anything_v2_metric_vkitti_vits.pth` `SHA-256: 9203e538...`).

![64-Beam Velodyne LiDAR Cross-Validation of DA-V2 ViT-S](./media/fig_sub3_01_lidar_crossval.png)

*Figure F.4.2. 64-beam Velodyne LiDAR cross-validation of `Depth Anything V2 Metric ViT-S` with `20%` inner ROI inset calibration.*

Source: Subsystem 3 LiDAR calibration analysis (`Figure 6.8`).

---

### **F.5 Summary of End-to-End `Tesla T4` Integration, Kinodynamic Verification, and SOTA Comparison**

To integrate all three perception backbones without silent `FP16` numerical drift or runtime regressions, `UnifiedInferenceBackend` evaluates each Mixed-FP16 `ONNX Opset 17` candidate against automated **Numerical Parity** and **Speed Gates** prior to full-benchmark execution on Kaggle NVIDIA Tesla T4 (Figure F.5.1 and Table F.5.1):

- **Heterogeneous Runtime Routing & 6-Stage Real-Time Budget (`8,008` Frames)**: `YOLOv10s` promotes to `tensorrt_fp16_mixed` (`8.84 -> 4.81 ms` standalone, `3.46 ms` integrated; `Recall@IoU50 = 94.64%`), and `Depth Anything V2 ViT-S` promotes to `onnx_cuda` (`23.61 -> 7.31 ms` standalone, `6.90 ms` integrated; parity `MAE = 0.0217 m`, `0 NaN`). Conversely, the Speed Gate retains `pytorch_fp16` (`7.26 ms` standalone, `8.86 ms` integrated; `mean_dx = 0.50 px`) over `onnx_cuda` (`10.38 ms`) for `UFLDv2-R18`, saving **`3.12 ms/frame`**. Combined with pure-NumPy `ByT` (`0.90 ms`), `TTC` (`0.76 ms`), and `ClothoidDepthVOEngine v5.1` (`5.27 ms`), end-to-end execution across all 21 `KITTI` sequences (`8,008` frames) achieves **`25.98 ms` mean latency (`38.50 FPS`)**, **`29.52 ms` `P95`** ($\le 35.0\text{ ms}$), and **`1738.88 MB` Peak VRAM** ($< 2.0\text{ GB}$).
- **21-Sequence OXTS Visual Odometry & 3D Ground-Truth FCW**: Object-masked KLT + depth visual odometry achieves speed $MAE_v = \mathbf{1.650\text{ m/s}}$ ($r = 0.862$), yaw-rate $MAE_{\omega} = \mathbf{0.0186\text{ rad/s}}$ ($r = 0.960$), and **`97.41%` stationary lock** across `1,234` stopped frames. Against 3D `KITTI` ground-truth trajectories, Balanced FCW Caution achieves **`F1 = 65.99%`** (`Precision = 76.27%`, `Specificity = 98.35%`; Live mode `Precision = 86.94%`; Critical `Specificity = 99.94%`), while 3D Clothoid corridor gating suppresses **`98.73%` of adjacent-lane false FCW alarms (`2,905 -> 37`)** across `7,590` side-lane vehicles.
- **11-Gate Kinodynamic Oracle, 9-Variant Ablation & SOTA Positioning**: On the canonical 834-frame replay (`offline_replay_benchmark.py`), `KLTN-FA26AI50-ADAS` passes all **11 temporal/safety gates (`UNIFIED MASTER ALL_PASS = True`)**, recording `0.000 px` stationary drift, `0` VRU draw-over, `0` sign flips, `0 frames` curve-exit lag (`G4`), and `0.513 m` curve BEV `ADE` (`G2`). In the 9-variant on-GPU ablation, 3D Clothoid fusion cuts corridor pixel jitter by **`-93.8%`** (`16.55 -> 1.03 px`) and adjacent false alarms to `0` (`21 -> 0`), `VL2` recovers `+120` unmarked urban right-edge frames, and `Online Auto-FOE` reduces `+8.00 px` pitch horizon error by **`-69.5%`** (`8.00 -> 2.44 px`). Unlike published 2D panoptic models (`YOLOP` `~41 FPS`, `HybridNets` `~30 FPS`, `YOLOPv2` `~91 FPS` `[Ref]`) that omit metric depth, or box-only distance models (`Dist-YOLO`, `DECADE` `[Ref]`) that lack curved lane gating, `KLTN-FA26AI50-ADAS` delivers unified 3D metric FCW + LDW within `< 35 ms` and `< 2.0 GB` VRAM.

Table F.5.1. Consolidated end-to-end performance summary of `KLTN-FA26AI50-ADAS` on Kaggle NVIDIA Tesla T4 (`21` `KITTI` sequences / `8,008` frames and `834`-frame differential oracle).

| Evaluation Dimension | Key Quantitative Indicators (`NVIDIA Tesla T4`) | Target / Gate Criterion | Status |
| :--- | :--- | :---: | :---: |
| **6-Stage Real-Time Latency (`8,008f`)** | `Mean = 25.98 ms` (`38.50 FPS`), `P95 = 29.52 ms` (`Det 3.46`, `ByT 0.90`, `Dep 6.90`, `TTC 0.76`, `Lan 8.86`, `Fus 5.27 ms`) | `Mean / P95 <= 35.0 ms` (`>= 30 FPS`) | **PASS** |
| **Unified GPU Memory Footprint** | `Peak VRAM = 1738.88 MB` (`~1.70 GB`) | `< 2,048 MB` (`2.0 GB`) | **PASS** |
| **OXTS GPS/IMU Visual Odometry (`8,008f`)** | $MAE_v = 1.650\text{ m/s}$ ($r = 0.862$), $MAE_{\omega} = 0.0186\text{ rad/s}$ ($r = 0.960$), `97.41%` stationary lock | Zero CAN-bus dependency | **PASS** |
| **3D GT FCW & Adjacent-Lane Gating (`8,008f`)** | Balanced `F1 = 65.99%` (`Live Prec = 86.94%`, `Crit Spec = 99.94%`), **`98.73%` adj.-lane suppression (`2,905 -> 37`)** | High specificity on curved/urban roads | **PASS** |
| **11-Gate Kinodynamic & 9-Variant Ablation (`834f`)** | `11/11 ALL_PASS`: `0.000 px` stat. drift, `0` exit lag, `0` VRU draw-over, `-93.8%` jitter, `-69.5%` `Auto-FOE` error | `UNIFIED MASTER ALL_PASS == True` | **PASS** |

Source: `q2_scientific_benchmark_report.json` (`8,008f`) and `scripts/offline_replay_benchmark.py` (`834f`; `Tables 6.5–6.8`).

![Per-Stage Latency Breakdown and Optimization Gates on Tesla T4](./media/fig_exp_01_latency_v54.png)

*Figure F.5.1. Runtime optimization and latency profile on NVIDIA Tesla T4: (a) Numerical Parity & Speed Gate evaluation per backbone, and (b) 6-stage Mean and `P95` execution time across 8,008 `KITTI` frames (`Mean = 25.98 ms`, `38.50 FPS`).*

Source: `KLTN-FA26AI50-ADAS` 21-sequence benchmark (`Figure 6.12`).

---

### **F.6 Overview of Cross-Platform Deployment (`Windows x64` and `NVIDIA Jetson Orin Nano`)**

To transition the `Tesla T4`-validated pipeline into a deployable desktop and embedded system without `PyTorch` or `scipy` runtime dependencies on consumer machines, `KLTN-FA26AI50-ADAS` is packaged as the standalone **`adas_app v1.0.0`** software suite (`/KLTN-ADAS/adas_app/`):

- **5-Thread Zero-Queue-Lag Runtime & Contracts**: `CameraGrabberThread` (USB UVC, MIPI CSI-2 GStreamer, video, or `KITTI` folders) writes into a lock-free `LatestFrameSlot` (`maxsize = 1`, drop-oldest overwrite) consumed by `PerceptionWorkerThread`, decoupling AI inference completely from the `60 Hz` `PySide6` GUI (`MainWindow`), event-driven ISO WAV `AudioAlertWorker` (with stationary mute lock), and asynchronous 5-file `SHA-256` Blackbox `SessionRecorderWorker`. Inter-thread state uses the immutable `FrameRecord v1.0.0` schema and a 6-block atomic YAML configuration (`300 ms` debounced save), plus an optional headless `MJPEGStreamServer` (`:8080`).
- **Three Isolated Hardware Release Targets**: Validated at startup via zero-copy `mmap` ONNX inspection and `Warmup x10` passes, `adas_app/deploy/package_release.py` produces **`win-dml`** (Windows `x64` Intel/AMD iGPU via `ORT-DirectML` PyInstaller bundle), **`win-rtx`** (Windows `x64` NVIDIA RTX via `TensorRT FP16` + `ORT-CUDA`), and **`jetson-bundle`** (NVIDIA Jetson Orin Nano `JetPack 6 aarch64` preserving system GStreamer `nvarguscamerasrc` `NVMM` DMA with `jetson_max_perf.sh` and `kltn-adas.service` auto-boot). Figure F.6.1 illustrates the deployed bilingual (`EN`/`VI`) Dark Automotive Split-View HUD (complemented by `F11` Fullscreen Cockpit mode), passing all **`12/12` Application Acceptance Gates (`AG-01..AG-12`)** and **`28/28` automated `pytest` tests** in CI.

![Live Perception Running HUD and 8-Row ISO Target Stack](./media/fig_ui_02_running_hud.jpg)

*Figure F.6.1. Deployed `adas_app v1.0.0` Dark Automotive Desktop Split-View displaying the 3D Clothoid corridor HUD, 8-row Unified ISO Target Stack (`[EGO]` vs. `[OUT]`), GPU backend router, and live 6-stage `35.0 ms` latency budget bar.*

Source: `adas_app v1.0.0` cross-platform UI verification (`Figure 5.3`).

---

### **F.7 Scope Boundaries, Provenance, and Reproducibility Summary**

- **Residual Monocular Edge Cases & Scope Boundaries**: Sequential visual auditing identifies four expected camera-only boundary conditions—severe near-field occlusion behind large vans (mitigated by `30`-frame `track_buffer` and `VL2`), distant small objects `< 32 x 32 px` beyond `55 m` (`H4` gated at `40 m`), wide unmarked junctions (`LDW` deliberately enters `Standby` across `441 / 834` frames rather than hallucinating lanes), and high-contrast tree shadows (`B-Spline + EMA` smoothed). Operationally, `KLTN-FA26AI50-ADAS` is strictly an **advisory SAE Level-0 warning aid** (no CAN-bus actuation), transparently reports **two-regime depth accuracy** (`0.671 m` full-res `518 px` vs. `1.439 m` near-field `154 x 518` zero-leakage `Strict-OOD`), and schedules physical in-vehicle `Jetson Orin Nano` thermal/power logging and formal human-driver SUS/CSAT surveys for post-capstone field trials.
- **Cryptographic Provenance & One-Command Verification**: Primary checkpoints and benchmark outputs are locked by `SHA-256` fingerprints (`yolov10s best.pt`: `ec10d544...`; `culane_res18.pth`: `95661637...`; `depth_anything_v2_metric_vkitti_vits.pth`: `9203e538...`; 21-sequence report `q2_scientific_benchmark_report.json` and 9-variant run `master_case_4_20261129T073527Z`). Full verification is reproducible from `/KLTN-ADAS/` via `python scripts/audit_adas_rules.py` (exit `0`), `python -m pytest adas_app/tests/ -v` (`28/28 PASSED`), `python scripts/offline_replay_benchmark.py` (`11/11 ALL_PASS`), and `python adas_app/deploy/package_release.py --target {win-dml,win-rtx,jetson-bundle}`.
