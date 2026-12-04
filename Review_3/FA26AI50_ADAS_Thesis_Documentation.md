<table>
<colgroup>
<col style="width: 36%" />
<col style="width: 63%" />
</colgroup>
<thead>
<tr>
<th style="text-align: center;"><img src="./media/image1.png" style="width:1.53846in;height:0.6in" /></th>
<th style="text-align: center;"><blockquote>
<p><strong>MINISTRY OF EDUCATION AND TRAINING</strong></p>
</blockquote></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

| **FPT UNIVERSITY** |
|:---:|
| **CAPSTONE PROJECT DOCUMENT** |
| **Real-time Vision-Based Lane Detection, Object Detection, and Collision Warning System for Driver Assistance** |

<table style="width:97%;">
<colgroup>
<col style="width: 36%" />
<col style="width: 60%" />
</colgroup>
<tbody>
<tr>
<td colspan="2" style="text-align: center;"><strong>FA26AI50 — Only-Vision Real-Time ADAS Team</strong></td>
</tr>
<tr>
<td style="text-align: right;"><strong>Group Members</strong></td>
<td style="text-align: left;"><p>Nguyễn Trần Minh Quân — SE194342 (Team Leader)</p>
<p>Nguyễn Minh Triết — SE194257 (Member)</p>
<p>Đỗ Khang — SE196305 (Member)</p></td>
</tr>
<tr>
<td style="text-align: right;"><strong>Supervisor 1</strong></td>
<td style="text-align: left;">Mr. Nguyễn Xuân Huy (Huynx23@fe.edu.vn)</td>
</tr>
<tr>
<td style="text-align: right;"><strong>Supervisor 2</strong></td>
<td style="text-align: left;">Mr. Nguyễn Quốc Trung (trungnq46@fe.edu.vn)</td>
</tr>
<tr>
<td style="text-align: right;"><strong>Capstone Project Code</strong></td>
<td style="text-align: left;">FA26AI50</td>
</tr>
</tbody>
</table>

> \- HoChiMinh, 12/2026 -

<!-- pagebreak -->

# **Table of Contents**

- [Abstract](#abstract)
- [Acknowledgement](#acknowledgement)
- [Definition and Acronyms](#definition-and-acronyms)
- [List of Tables](#list-of-tables)
- [List of Figures](#list-of-figures)
- [I. Project Introduction](#i-project-introduction)
  - [1. Overview](#1-overview)
  - [2. Project Background](#2-project-background)
  - [3. Project Objective](#3-project-objective)
  - [4. Problem Statement](#4-problem-statement)
  - [5. Significance of the Project](#5-significance-of-the-project)
  - [6. Project Scope & Limitations](#6-project-scope--limitations)
- [II. Project Management Plan](#ii-project-management-plan)
  - [1. Team Work](#1-team-work)
  - [2. Project Management Approach](#2-project-management-approach)
- [III. Existing Systems / State of the Art](#iii-existing-systems--state-of-the-art)
  - [1. Overview of the Field](#1-overview-of-the-field)
  - [2. Historical Context](#2-historical-context)
  - [3. Key Studies and Theories](#3-key-studies-and-theories)
  - [4. Technological Advancements](#4-technological-advancements)
  - [5. Comparison of Existing Systems](#5-comparison-of-existing-systems)
  - [6. Gaps in the Literature / Technology](#6-gaps-in-the-literature--technology)
  - [7. Justification for the Project](#7-justification-for-the-project)
- [IV. Methodology](#iv-methodology)
  - [1. Research Questions and Objectives](#1-research-questions-and-objectives)
  - [2. Data Collection and Preprocessing](#2-data-collection-and-preprocessing)
  - [3. Feature Selection and Engineering](#3-feature-selection-and-engineering)
  - [4. Model Training and Validation](#4-model-training-and-validation)
  - [5. Evaluation Metrics](#5-evaluation-metrics)
  - [6. Implementation Plan](#6-implementation-plan)
  - [7. Ethical Considerations](#7-ethical-considerations)
- [V. System Design and Implementation](#v-system-design-and-implementation)
  - [1. AI Model Integration](#1-ai-model-integration)
  - [2. Data Flow and Processing](#2-data-flow-and-processing)
  - [3. Deployment Strategy](#3-deployment-strategy)
  - [4. Scalability and Maintenance](#4-scalability-and-maintenance)
- [VI. Results and Discussion](#vi-results-and-discussion)
  - [1. Results and Analysis](#1-results-and-analysis)
  - [2. Discussion](#2-discussion)
  - [3. Recommendations](#3-recommendations)
  - [4. Personal Reflection](#4-personal-reflection)
- [VII. Conclusion](#vii-conclusion)
  - [1. Summary of Findings](#1-summary-of-findings)
  - [2. Contributions and Reflections on the Project](#2-contributions-and-reflections-on-the-project)
  - [3. Limitations and Future Work](#3-limitations-and-future-work)
- [VIII. References](#viii-references)
- [IX. Appendices](#ix-appendices)

<!-- pagebreak -->

# Abstract

Advanced Driver Assistance Systems (ADAS) play a critical role in reducing traffic collisions by providing timely Forward Collision Warning (FCW) and Lane Departure Warning (LDW). While commercial automotive ADAS suites commonly rely on expensive multi-sensor arrays combining LiDAR, millimeter-wave radar, and stereo cameras, deploying comparable safety capabilities using a single low-cost monocular RGB camera remains challenging due to scale ambiguity, gradient conflicts in multi-task neural networks, and strict real-time latency constraints ($\le 35.0\text{ ms}$ per frame, $\ge 30\text{ FPS}$).

This capstone project (`FA26AI50`) designs, validates, and deploys a complete **Only-Vision Real-Time ADAS** framework based on a **Decoupled Synergistic Modular Architecture (`1 -> 3 -> 2 -> 4`, `synergistic_v3`)**. The system integrates three specialized perception subsystems—(1) NMS-free `YOLOv10s` trained on 10-class BDD100K paired with a pure-NumPy `StandaloneByteTracker` (`track_low_thresh = 0.30`), (2) `UFLDv2 ResNet-18` hybrid-anchor lane detection, and (3) `Depth Anything V2 Metric ViT-S` (`max_edge = 518 px`) calibrated against 64-beam Velodyne LiDAR with a `1D Adaptive Kalman` and `Optical Looming` Time-to-Collision (TTC) engine—into a unified 3D fusion core (`ClothoidDepthVOEngine v5.1`) featuring object-masked 3D road geometry, virtual curb lane synthesis (`VL2`), strict ego-corridor gating, and online Focus-of-Expansion (`Auto-FOE`) horizon calibration.

To meet production latency requirements without sacrificing numerical accuracy, the perception models are accelerated through a cross-platform ONNX/TensorRT inference router governed by automated Parity and Speed Gates (`Det Recall@IoU50 = 94.64%`, `Depth MAE = 0.0217 m`, `0 NaN`). Evaluated end-to-end across **100% of all 21 KITTI Tracking sequences (`8,008` continuous frames)** on an NVIDIA Tesla T4 GPU (`Master Pipeline v6.0`), the integrated pipeline achieves a mean end-to-end AI latency of **`25.98 ms`** (**`38.50 FPS`**), a `P95` latency of **`29.52 ms`**, a peak VRAM footprint of **`1738.88 MB`** (`< 2.0 GB`), strong OXTS GPS/IMU visual odometry agreement ($r_{\omega} = 0.960$, `97.41%` stationary lock), **`98.73%` suppression of adjacent-lane false FCW alarms** (`2,905 -> 37`), and passes all 11 differential safety and kinodynamic verification gates across the canonical 834-frame benchmark (`UNIFIED MASTER ALL_PASS = True`, `0002_stat_drift = 0.000 px`, `vru_draw_over = 0`, `G1_sign_flips = 0`, `G4_c2_exit_lag_frames = 0`, `G5_free_space_pct = 97.1%`). Finally, the complete system is packaged into a self-contained cross-platform PySide6 application (`adas_app v1.0.0`) supporting Windows x64 (`DirectML` and `CUDA/TensorRT`) and NVIDIA Jetson Orin Nano (`JetPack 6 aarch64`), verified by `28/28` automated unit/integration tests and continuous integration (`CI`).

# Acknowledgement

We would like to express our sincere gratitude to our supervisors, **Mr. Nguyễn Xuân Huy** and **Mr. Nguyễn Quốc Trung**, at the Artificial Intelligence Department of FPT University, for their continuous technical guidance, rigorous methodological reviews, and constructive critiques throughout the FA26AI50 capstone project. Their insistence on reproducible experimentation, quantitative verification, and disciplined engineering practices shaped every stage of this work.

We also acknowledge the open-source research communities behind BDD100K, CULane, KITTI, Ultralytics/YOLOv10, ByteTrack, UFLDv2, Depth Anything V2, ONNX Runtime, and NVIDIA TensorRT, whose publicly available datasets and frameworks enabled objective benchmarking and reproducible evaluation. Finally, we thank our families and peers for their steady encouragement throughout the semester.

# Definition and Acronyms

| **Acronym** | **Definition** |
|:---:|---|
| ADAS | Advanced Driver Assistance System |
| ADE | Average Displacement Error (meters, in Bird's-Eye View) |
| AEB | Autonomous Emergency Braking |
| BEV | Bird's-Eye View (top-down road plane coordinate system) |
| BBox | 2D Bounding Box (`[x1, y1, x2, y2]` in image pixels) |
| CI/CD | Continuous Integration / Continuous Delivery |
| CSI | Camera Serial Interface (MIPI CSI-2 on NVIDIA Jetson) |
| DA-V2 | Depth Anything V2 (Metric Monocular Depth Foundation Model) |
| E2E | End-to-End (full perception-to-decision execution path) |
| FCW | Forward Collision Warning (threshold guidelines inspired by ISO 15623) |
| FOE | Focus of Expansion (optical vanishing point during straight driving) |
| FPS | Frames Per Second |
| HUD | Head-Up Display (visual safety overlay rendered over camera video) |
| IoU | Intersection over Union |
| ISO | International Organization for Standardization |
| KLT | Kanade–Lucas–Tomasi Sparse Optical Flow Tracker |
| LDW | Lane Departure Warning (threshold guidelines inspired by ISO 17361) |
| MAE | Mean Absolute Error |
| mAP | Mean Average Precision (`mAP50`, `mAP50-95`) |
| MOT | Multi-Object Tracking (`MOTA`, `IDF1`, `HOTA`) |
| NMS | Non-Maximum Suppression |
| NVMM | NVIDIA Memory Management (zero-copy hardware buffer on Jetson) |
| ONNX | Open Neural Network Exchange |
| ORT | ONNX Runtime (`CUDAExecutionProvider`, `DmlExecutionProvider`, `CPUExecutionProvider`) |
| PMP | Project Management Plan |
| RMSE | Root Mean Squared Error |
| ROI | Region of Interest |
| SOTA | State of the Art |
| TRT | NVIDIA TensorRT |
| TTC | Time-to-Collision (seconds) |
| UFLDv2 | Ultra Fast Lane Detection v2 |
| VL2 | Virtual Lane 2 (3D depth-derived right road/curb boundary) |
| VO | Visual Odometry |
| VRAM | Video Random Access Memory (GPU memory) |
| VRU | Vulnerable Road User (pedestrians, cyclists, riders) |
| WBS | Work Breakdown Structure |

<!-- pagebreak -->

# List of Tables

- **Table 1.1**: Project Registration Metadata (`FA26AI50`)
- **Table 2.1**: Team Structure, Subsystem Ownership, and Responsibilities
- **Table 2.2**: Work Breakdown Structure (WBS) Across Project Milestones
- **Table 2.3**: Technical Risk Register and Mitigation Strategies
- **Table 3.1**: System-Level SOTA Comparison of Integrated Vision ADAS Architectures
- **Table 3.2**: Subsystem-Level Baseline and SOTA Model Selection Summary
- **Table 4.1**: Benchmark Datasets Used for Training, Calibration, and End-to-End Evaluation
- **Table 4.2**: ISO 15623 (FCW) and ISO 17361 (LDW) Safety Decision Parameters
- **Table 5.1**: Five-Thread Zero-Queue-Lag Runtime Architecture of `adas_app v1.0.0`
- **Table 5.2**: Cross-Platform Hardware Routing and Release Packaging Matrix
- **Table 5.3**: Verification of the 12 Application Acceptance Gates
- **Table 6.1**: Subsystem 1 Multi-Generation Detection Benchmark on BDD100K (100 Epochs, 10 Classes)
- **Table 6.2**: Subsystem 1 Class-Filtered Multi-Object Tracking, Multi-Seed & ByteTrack `track_low_thresh` Ablation (KITTI 21 Seqs / 8,008f & 834f)
- **Table 6.3**: Subsystem 2 Lane Detection Benchmark on CULane & KITTI Replay
- **Table 6.4**: Subsystem 3 Monocular Depth & LiDAR-Calibrated TTC Benchmark (Full-Resolution & Zero-Leakage 21-Sequence Regimes)
- **Table 6.5**: Master Pipeline `v6.0` Before vs. After ONNX/TensorRT Optimization (Parity & Speed Gates on Tesla T4)
- **Table 6.6**: Master Pipeline `v6.0` Per-Stage Real-Time Latency Breakdown (21 KITTI Sequences / 8,008 Frames, Tesla T4)
- **Table 6.7**: Unified 11-Gate Differential & Clothoid Kinodynamic Verification (`offline_replay_benchmark.py`, 834 Frames)
- **Table 6.8**: End-to-End 9-Variant On-GPU Ablation Study (834 KITTI Frames, NVIDIA Tesla T4)
- **Table A.1**: Register of Executed Benchmark Runs and Cryptographic Provenance (`SHA-256`)

# List of Figures

- **Figure 3.1**: System-Level SOTA Comparison of Integrated Vision ADAS Architectures
- **Figure 4.1**: Decoupled Synergistic Master Pipeline Architecture (`1 -> 3 -> 2 -> 4`, `v6.0`)
- **Figure 5.1**: Cold-Start Engine Initialization & Warmup x10 Dialog (`adas_app v1.0.0`)
- **Figure 5.2**: Desktop Split-View — Input Source, GPU Backend & 6-Stage Latency Budget (`Source` Tab)
- **Figure 5.3**: Live Perception Running/Paused Controls & Unified 8-Row ISO Target Stack HUD
- **Figure 5.4**: Interactive Camera Extrinsics & Online Auto-FOE Horizon Calibration (`Calib` Tab)
- **Figure 5.5**: Multi-Preset HUD Controls & Independent `[EGO]` / `[OUT]` Switches (`HUD` Tab)
- **Figure 5.6**: Clamped ISO 15623 / ISO 17361 Safety Threshold Configuration (`Safety` Tab)
- **Figure 5.7**: In-Vehicle Fullscreen Cockpit Mode (`F11`) with Touch-Friendly Bottom Bar
- **Figure 6.1**: `YOLOv10s` 100-Epoch Training Convergence Curves on BDD100K (10 Classes)
- **Figure 6.2**: `YOLOv10s` 10-Class Precision-Recall (`BoxPR`) Curve on BDD100K Validation Split
- **Figure 6.3**: `YOLOv10s` Normalized 10-Class Confusion Matrix on BDD100K
- **Figure 6.4**: Multi-Generation YOLO Detection Pareto Frontier (`mAP` vs. Inference Latency)
- **Figure 6.5**: ByteTrack `track_low_thresh` Ablation Across 834 KITTI Frames
- **Figure 6.6**: `UFLDv2 ResNet-18` F1-Measure Across 9 CULane Driving Scenarios
- **Figure 6.7**: Lane Detection Pareto Trade-Off (`F1` Accuracy vs. GPU Speed)
- **Figure 6.8**: 64-Beam Velodyne LiDAR Cross-Validation of `Depth Anything V2 Metric ViT-S`
- **Figure 6.9**: Closing Velocity and `1D Adaptive Kalman` TTC Accuracy Analysis
- **Figure 6.10**: 12-Combination Depth × TTC Estimator Trade-Off Matrix
- **Figure 6.11**: Continuous ISO 15623 Collision Risk & TTC Timeline on KITTI Tracking
- **Figure 6.12**: Real-Time Per-Stage Latency Breakdown & Optimization Gates Across 21 KITTI Sequences (8,008 Frames, Tesla T4)
- **Figure 6.13**: Visual Verification of `ClothoidDepthVOEngine v5.1` Curve-Exit Unwind (`Seq 0001`, Frame `0242`)
- **Figure 6.14**: Qualitative Failure Cases Gallery (Occlusion, Nighttime Glare, Distant Small Objects)

<!-- pagebreak -->

# I. Project Introduction

## 1. Overview

### 1.1 Project Information

**Table 1.1**: Project Registration Metadata (`FA26AI50`).

| Attribute | Details |
| :--- | :--- |
| **Project Code** | `FA26AI50` (Course: `AIP491` — Artificial Intelligence Capstone Project) |
| **English Title** | Real-time Vision-Based Lane Detection, Object Detection, and Collision Warning System for Driver Assistance |
| **Vietnamese Title** | Hệ thống hỗ trợ lái xe thời gian thực dựa trên thị giác máy tính: nhận diện làn đường, vật cản và cảnh báo va chạm |
| **Duration** | September 2026 – December 2026 |
| **Supervisors** | Mr. Nguyễn Xuân Huy (`Huynx23@fe.edu.vn`), Mr. Nguyễn Quốc Trung (`trungnq46@fe.edu.vn`) |
| **Team Members** | Nguyễn Trần Minh Quân (`SE194342`, Leader), Nguyễn Minh Triết (`SE194257`), Đỗ Khang (`SE196305`) |
| **Target Platforms** | NVIDIA Tesla T4 (Cloud Validation), Windows 10/11 `x64` (`RTX CUDA/TRT` & `DirectML`), NVIDIA Jetson Orin Nano (`JetPack 6 aarch64`) |

### 1.2 Project Overview

This capstone project investigates, implements, and deploys an end-to-end **Only-Vision Real-Time Advanced Driver Assistance System (ADAS)** operating solely from a single forward-facing monocular RGB camera. Rather than evaluating isolated deep learning models in static scripts, the project unifies three independently validated perception subsystems—Object Detection & Multi-Object Tracking, Lane Detection & LDW, and Monocular Metric Depth & TTC Estimation—into a deterministic 3D kinodynamic fusion engine (`ClothoidDepthVOEngine v5.1`) and a standalone cross-platform desktop/embedded application (`adas_app v1.0.0`).

The remainder of this report is structured as follows:
- **Chapter I** defines the driving safety context, measurable objectives, problem statement, significance, and operational boundaries.
- **Chapter II** details the team organization, Work Breakdown Structure (WBS), risk register, and quality assurance governance.
- **Chapter III** reviews state-of-the-art literature across individual ADAS perception tasks and integrated multi-task driving networks.
- **Chapter IV** presents the datasets, mathematical formulations, decoupled synergistic architecture, and training/evaluation protocols.
- **Chapter V** describes the `adas_app v1.0.0` software architecture, ONNX/TensorRT optimization router, UI/UX design, deployment packaging, and automated testing.
- **Chapter VI** reports all empirical metrics measured on real GPU hardware, ablation studies, failure case analyses, and engineering trade-offs.
- **Chapter VII** summarizes findings, technical contributions, honest limitations, and future work, followed by IEEE **References (Chapter VIII)** and **Appendices (Chapter IX)**.

## 2. Project Background

Road traffic accidents remain a major global public health concern, with human factors such as momentary distraction, delayed braking response, and unintended lane drift accounting for a substantial proportion of preventable collisions. Modern Advanced Driver Assistance Systems—particularly **Forward Collision Warning (FCW)** and **Lane Departure Warning (LDW)**—mitigate these hazards by continuously monitoring the forward driving corridor and alerting the driver before a collision or lane departure becomes irreversible.

In production passenger vehicles, commercial ADAS suites typically rely on fused LiDAR, millimeter-wave radar, and calibrated stereo camera rigs. While effective, these multi-sensor hardware packages add significant bill-of-materials cost, wiring complexity, and calibration overhead, limiting adoption in entry-level vehicles, aftermarket dashcams, and emerging markets such as Vietnam. Advances in lightweight object detectors (`YOLOv10`), anchor-based lane detectors (`UFLDv2`), and foundation monocular metric depth networks (`Depth Anything V2`) now make it feasible to recover 2D traffic semantics, road geometry, and metric object distance from a **single standard RGB camera**—provided the models are carefully calibrated, fused in 3D space, and accelerated to meet real-time automotive latency budgets.

## 3. Project Objective

The project establishes six concrete, measurable engineering objectives:

1. **Real-Time Traffic Object Detection & Multi-Object Tracking (Subsystem 1)**: Fine-tune an NMS-free object detector (`YOLOv10s`) on the 10-class BDD100K driving dataset and pair it with a lightweight two-stage tracker (`StandaloneByteTracker`) to achieve deterministic detection latency (`<= 10 ms` PyTorch / `<= 5 ms` TensorRT) with minimized ID switches.
2. **Real-Time Lane Detection & LDW (Subsystem 2)**: Integrate `UFLDv2 ResNet-18` with temporal smoothing and road-context awareness (intersections and narrow streets) to extract physical lane boundaries and compute lateral lane offset with thresholds inspired by **ISO 17361**.
3. **Monocular Metric Depth & TTC Estimation (Subsystem 3)**: Integrate `Depth Anything V2 Metric ViT-S` (`max_edge = 518 px`), calibrate metric scale against 64-beam Velodyne LiDAR ground truth (`MAE_Z <= 1.0 m` standalone full-res; zero-leakage Huber calibration on compressed real-time input), and compute closing velocity and Time-to-Collision (`TTC`) via a `1D Adaptive Kalman` filter with `Optical Looming` fallback using timing guidelines inspired by **ISO 15623**.
4. **Synergistic 3D Kinodynamic Fusion (`ClothoidDepthVOEngine v5.1`)**: Fuse all three subsystems into a unified ego-corridor engine that estimates ego velocity/yaw rate from monocular optical flow + depth, prevents stationary corridor drift (`0.000 px`), avoids drawing over Vulnerable Road Users (`vru_draw_over = 0`), and enforces strict in-lane gating to eliminate false FCW alarms.
5. **Cross-Platform Real-Time Acceleration (`<= 35.0 ms` / `>= 30 FPS`)**: Export portable Mixed-FP16 ONNX models and build an automated ONNX/TensorRT inference router protected by numerical Parity Gates (`Depth MAE <= 0.04 m`, `0 NaN`) and Speed Gates, keeping peak GPU memory below `2.0 GB VRAM`.
6. **Production-Ready Cross-Platform Application (`adas_app v1.0.0`)**: Deliver a self-contained, multi-language (`EN`/`VI`) PySide6 application supporting Windows x64 (`DirectML` and `CUDA/TensorRT`) and NVIDIA Jetson Orin Nano (`JetPack 6 aarch64`), complete with live YAML hot-reload, interactive calibration, ISO audio alerts, 5-file blackbox recording (`REC`), headless MJPEG streaming, and automated regression testing.

## 4. Problem Statement

Building a reliable Only-Vision ADAS from a single monocular camera introduces four intertwined technical challenges that existing open-source research prototypes fail to resolve simultaneously:

1. **Absence of Metric Depth in Multi-Task Driving Networks**: Popular all-in-one panoptic driving models (`YOLOP`, `HybridNets`, `YOLOPv2`) output 2D drivable area masks and lane segmentation, but produce **no metric depth map**. Without physical distance in meters ($Z$) and closing speed ($v_z$), ISO 15623 FCW warnings cannot be computed.
2. **False Collision Alarms Without Ego-Corridor Gating**: Conversely, monocular distance estimators (`Dist-YOLO`, `DECADE`) predict per-box distance without modeling the curved ego driving corridor. On curved roads, intersections, or urban streets with parked vehicles, naive 2D box proximity triggers frequent false-positive FCW alarms on out-of-lane vehicles.
3. **Temporal Instability & Scale Ambiguity in Monocular Vision**: Frame-independent neural predictions exhibit bounding-box jitter, lane flicker, depth outliers on box edges, and corridor tail-wagging during curve entry/exit transitions. Static single-frame metrics (`mAP`, `F1`) hide these temporal failures unless explicit inter-frame stability gates are enforced.
4. **Strict Real-Time Latency & Edge Memory Constraints**: Running three independent deep neural networks plus 3D visual odometry sequentially in Python/PyTorch can easily exceed `50–80 ms` per frame (`< 20 FPS`) and exhaust edge memory. Achieving `<= 35.0 ms` (`>= 30 FPS`) and `< 2.0 GB VRAM` on a single GPU requires disciplined runtime optimization (TensorRT/ONNX-CUDA, CPU–GPU overlap, zero-copy frame slots, and pure-NumPy tracking).

## 5. Significance of the Project

- **Academic Significance**: Demonstrates quantitatively that a **Decoupled Synergistic Modular Architecture** combining specialized 2022–2024 models (`YOLOv10s`, `UFLDv2`, `Depth Anything V2`) with physics-grounded 3D Clothoid kinematics resolves both the gradient conflict of all-in-one networks and the missing metric-depth limitation, while maintaining real-time throughput (**`38.50 FPS` / `25.98 ms`** across all 21 KITTI sequences on Tesla T4). The project also contributes an 11-gate differential temporal benchmark (`H1–H5`, `G1–G6`, `SAFETY`) and a 9-variant on-GPU ablation suite that evaluate inter-frame physical consistency rather than isolated frame averages.
- **Practical & Industrial Significance**: Provides a low-cost, camera-only ADAS software stack that runs without LiDAR/radar on standard Windows laptops (`DirectML`), RTX workstations (`CUDA/TensorRT`), and affordable edge computers (`NVIDIA Jetson Orin Nano 8 GB`). The modular YAML profile system (`16:9` Active Driving ROI Band + online Auto-FOE calibration) allows rapid adaptation across different vehicle geometries (sedan, SUV, dashcam) without retraining neural weights.

## 6. Project Scope & Limitations

### Scope (Included)
- Monocular RGB forward-facing perception covering 10 BDD100K traffic classes (vehicles and Vulnerable Road Users), physical/virtual lane boundaries, dense metric depth (`0.5–80.0 m`), and 3D Clothoid corridor tracking.
- Visual HUD and non-blocking ISO 15623 (FCW) / ISO 17361 (LDW) threshold-inspired audio warning generation, interactive calibration, 5-file forensic blackbox recording (`REC`), and headless MJPEG telemetry streaming.
- Quantitative validation on **100% of all 21 KITTI Tracking sequences (`8,008` continuous frames)** alongside 9-variant ablation and 11-gate verification on the canonical 834-frame subset (`0000`, `0001`, `0002`), BDD100K validation split, CULane 9-scenario parity split, and 28 automated software tests (`pytest`).

### Explicit Limitations (Excluded from Current Scope)
- **Advisory Only (Level 0 Warning)**: The system generates visual and audio warnings only; it does **not** interface with CAN-bus steering or braking actuators (no Autonomous Emergency Braking or Lane Keeping actuation).
- **Adverse Weather & Nighttime Domain Shift**: Primary end-to-end validation is conducted on daytime KITTI Tracking sequences and BDD100K/CULane benchmarks; heavy rain, dense fog, snow, and extreme nighttime headlight glare remain challenging edge conditions for camera-only vision.
- **Target Hardware Benchmarks**: Full 21-sequence (`8,008`-frame) GPU end-to-end latency (**`25.98 ms / 38.50 FPS`**, `P95 = 29.52 ms`) is measured on an **NVIDIA Tesla T4**; while the `jetson-bundle` (`aarch64` JetPack 6) deployment package, VRAM ceiling (`1.70 GB < 8 GB`), and GStreamer CSI pipeline are engineered and verified structurally, physical on-road latency logging on an NVIDIA Jetson Orin Nano board is scheduled as post-Review-3 field validation.
- **Formal User Survey (UAT)**: Validation focuses on 12 technical acceptance gates and deterministic benchmark verification; a large-scale human driver SUS/CSAT field study is outside the current semester timeline and documented as future work.

<!-- pagebreak -->

# II. Project Management Plan

## 1. Team Work

### 1.1 Team Structure and Roles

The FA26AI50 team consists of three senior AI engineering students organized around clear subsystem ownership while sharing a unified data contract (`FrameRecord v1.0.0`) and single-source-of-truth repository (`/KLTN-ADAS`).

**Table 2.1**: Team Structure, Subsystem Ownership, and Responsibilities.

| Member | Student Code | Role | Primary Technical Ownership |
| :--- | :---: | :--- | :--- |
| **Nguyễn Trần Minh Quân** | `SE194342` | Team Leader & Subsystem 2 Lead | Lane Detection (`UFLDv2 ResNet-18`), CULane 9-scenario evaluation, temporal lane smoothing, LDW logic (ISO 17361), milestone coordination. |
| **Nguyễn Minh Triết** | `SE194257` | Subsystem 1 & Master Integration Lead | Object Detection (`YOLOv10s` BDD100K training & multi-gen benchmark), `StandaloneByteTracker`, `ClothoidDepthVOEngine v5.1`, ONNX/TRT optimization, `adas_app v1.0.0` engineering & packaging. |
| **Đỗ Khang** | `SE196305` | Subsystem 3 Lead | Monocular Metric Depth (`Depth Anything V2 ViT-S`), 64-beam LiDAR OLS calibration, ROI 20% extraction, `1D Adaptive Kalman` & `Optical Looming` TTC engine (ISO 15623). |

### 1.2 Communication Plan

- **Weekly Supervisor Checkpoints**: Structured progress reviews with Mr. Nguyễn Xuân Huy and Mr. Nguyễn Quốc Trung covering benchmark logs, architecture changes, and formal Review 1 / Review 2 / Review 3 milestones.
- **Technical Synchronization**: Git-based workflow on the shared repository (`/KLTN-ADAS`) governed by root engineering invariants (`AGENTS.md`, `.agents/rules/00..04`), cross-subsystem data contracts, and automated static auditing (`scripts/audit_adas_rules.py`).
- **Handoff Artifacts**: Every development stage records an implementation plan and verification walkthrough in `implementation_plans/` alongside cryptographic checksums (`SHA256SUMS.txt`) for all experimental outputs.

## 2. Project Management Approach

### 2.1 WBS

The project followed an iterative four-phase engineering lifecycle—from independent subsystem validation to unified 3D fusion, inference acceleration, and cross-platform application delivery.

**Table 2.2**: Work Breakdown Structure (WBS) Across Project Milestones.

| Phase | Milestone / Task ID | Key Deliverables | Verification Gate |
| :--- | :--- | :--- | :--- |
| **Phase 1: Research & Subsystems** | Review 1 & Subsystem Benchmarks (`TR`, `QU`, `KH`) | Multi-gen YOLO training (BDD100K), ByteTrack ablation, UFLDv2 CULane evaluation, DA-V2 LiDAR calibration & 12-combo TTC matrix. | Independent 834-frame KITTI replays & SOTA comparison docs. |
| **Phase 2: Master 3D Fusion** | Master Pipeline `v3.0 -> v5.1` (`synergistic_v3`) | `ClothoidDepthVOEngine v5.1`, Object-Masked 3D Road Geometry, `VL2`, 5-Lane Corridor, Strict Ego-Corridor Gating, `Auto-FOE` Calibrator. | `offline_replay_benchmark.py`: `UNIFIED MASTER ALL_PASS (H1–H5 + G1–G6 + SAFETY)`. |
| **Phase 3: Inference Acceleration & Full-Benchmark Audit** | Master Pipeline `v5.4 -> v6.0` (ONNX / TensorRT) | Portable Mixed-FP16 `.onnx` export (`YOLOv10s`, `DA-V2`, `UFLDv2`), `UnifiedInferenceBackend`, Parity/Speed Gates, 21-sequence (`8,008f`) benchmark & 9-variant ablation on Tesla T4. | `mean_ai_latency_ms = 25.98 ms` (`38.50 FPS`), `P95 = 29.52 ms`, `Depth MAE = 0.0217 m`, `Peak VRAM = 1.70 GB`. |
| **Phase 4: Live Application & Packaging** | `adas_app v1.0.0` (Stages `M1 -> M6`) | Self-contained PySide6 app (Desktop Split-View & Cockpit), EN/VI i18n, ISO Audio, 5-file Blackbox `REC`, MJPEG server, 3-target `package_release.py`, CI workflow & bilingual User Guides. | `28/28 pytest PASSED`, `12/12` Acceptance Gates, `audit_adas_rules.py` Exit `0`. |

### 2.2 Risk Management

**Table 2.3**: Technical Risk Register and Mitigation Strategies.

| Risk ID | Risk Description | Severity | Implemented Mitigation |
| :---: | :--- | :---: | :--- |
| **R1** | Real-time latency exceeding `35.0 ms` when running 3 neural networks sequentially. | High | Exported Mixed-FP16 ONNX/TensorRT engines, replaced `ultralytics`/`scipy` tracker with pure-NumPy `StandaloneByteTracker`, and enabled CPU–GPU overlap (`25.98 ms` achieved across 8,008 frames). |
| **R2** | TensorRT FP16 numerical overflow in `UFLDv2` `RefineNet` or `DepthAnythingV2` accuracy drift. | High | Automated `Depth Numerical Parity Gate` (`MAE <= 0.04 m`, `0 NaN`) and `Speed Gate` with per-model fallback + FP32 upcast protection for `UFLDv2` on Jetson TRT. |
| **R3** | Live camera lag accumulation or sudden USB/CSI disconnection crashing the app. | Medium | Lock-free `LatestFrameSlot (maxsize = 1, Drop-Oldest)` eliminates queue lag; `CAMERA_RECONNECTING` state silences audio and retries without crashing. |
| **R4** | `onnxruntime-gpu` vs. `onnxruntime-directml` namespace collision on Windows, or PyPI `opencv-python` overwriting JetPack GStreamer on Jetson. | High | Isolated multi-target release packager (`win-dml`, `win-rtx`, `jetson-bundle`) and `--system-site-packages` guard in `setup_jetson.sh`. |
| **R5** | False FCW/LDW alarms during stationary stops, intersections, or curved roads. | High | Stationary drift lock (`0.000 px`), intersection/narrow-road LDW standby, strict Clothoid ego-corridor gating, and automatic audio silence when `is_ego_stationary == True`. |

### 2.3 Quality Management

Quality assurance is enforced through four automated, deterministic verification layers:
1. **Scientific Integrity Rules (`AGENTS.md` + `scripts/audit_adas_rules.py`)**: Zero hardcoded/mocked metrics, zero heuristic frame slicing (`100%` of all 21 KITTI sequences / `8,008` frames and 834-frame differential oracle evaluated), Fail-Fast exceptions on invalid outputs, and portable paths.
2. **Differential Kinodynamic Oracle (`scripts/offline_replay_benchmark.py`)**: Every modification to the fusion core must pass all 11 regression gates (`H1–H5`, `G1–G6`, `SAFETY`) with zero regressions.
3. **Automated Software Test Suite (`adas_app/tests/`)**: `28` unit, integration, offscreen Qt6 UI, live ONNX end-to-end, and release-packager tests executed via `pytest`.
4. **Continuous Integration (`.github/workflows/ci.yml`)**: Automatically runs `scripts/audit_adas_rules.py` and `pytest adas_app/tests/ -v` on every push and pull request to `main`.

### 2.4 Budget and Funding (Optional)

The project was executed using zero external monetary funding by leveraging free cloud GPU tiers (Kaggle NVIDIA Tesla T4 16 GB) for model training and 834-frame benchmarking, personal Windows laptops for local development/testing (`DirectML`/CPU), and open-source software stacks (`Python`, `PySide6`, `OpenCV`, `ONNX Runtime`, `TensorRT`). Deployment onto an NVIDIA Jetson Orin Nano Developer Kit (`~249–499 USD` educational hardware) is supported directly via the `jetson-bundle` package.

### 2.5 Change Management Process

All architectural or baseline changes (such as adopting `Depth Anything V2 Metric` over `Dist-YOLO`, transitioning from `Theil-Sen` to `1D Adaptive Kalman + Optical Looming`, and upgrading from polynomial lane gating to `ClothoidDepthVOEngine v5.1`) required documented technical justification, supervisor alignment, and re-verification against the 834-frame KITTI oracle before merging into `main`.

### 2.6 Closure and Evaluation

Upon completing Milestone `M6` (`adas_app v1.0.0`), project closure comprises: (1) freezing the verified codebase and cryptographic `SHA256SUMS.txt` manifests, (2) generating standalone release packages (`win-dml`, `win-rtx`, `jetson-bundle`) and bilingual User Guides, (3) rendering full 834-frame Desktop and Cockpit demo videos from `Pipeline_test_v5.4`, and (4) finalizing this Capstone Project Documentation and Review 3 defense presentation.

<!-- pagebreak -->

# III. Existing Systems / State of the Art

## 1. Overview of the Field

Vision-based Advanced Driver Assistance Systems (ADAS) represent a core subfield of intelligent transportation and computer vision focused on real-time road scene understanding from vehicle-mounted cameras. At SAE Level 0 (Driver Assistance / Warning), the two highest-impact safety functions standardized internationally are **Forward Collision Warning (FCW — ISO 15623)** [1] and **Lane Departure Warning (LDW — ISO 17361)** [2].

Delivering both FCW and LDW reliably from a single forward-facing monocular camera requires coordinating four distinct perception and reasoning tasks within a strict real-time latency envelope ($\le 35.0\text{ ms}$ per frame):
1. **Traffic Object Detection & Multi-Object Tracking (MOT)**: Localizing vehicles and Vulnerable Road Users (VRUs) and maintaining consistent object identities across consecutive frames.
2. **Lane Boundary Detection**: Recovering left and right ego-lane geometry under occlusion, shadows, worn markings, and road curvature.
3. **Monocular Metric Depth Estimation**: Inferring physical distance in meters ($Z$) to every visible obstacle and road surface point without LiDAR or stereo disparity.
4. **Spatio-Temporal Fusion & Risk Assessment**: Projecting detected objects into the ego driving corridor, estimating closing velocity ($v_z$) and Time-to-Collision ($TTC$), and suppressing false alarms at intersections, stationary stops, and adjacent lanes.

## 2. Historical Context

Early commercial and academic vision-based ADAS pipelines (2000–2015) relied on hand-crafted computer vision primitives: Canny edge detection and Hough transforms for lane lines, Haar/HOG+SVM classifiers for vehicle detection, and flat-ground inverse perspective mapping (IPM) or stereo matching (`StereoSGBM` [3]) for distance estimation. While computationally light, these hand-crafted pipelines degraded sharply under shadows, wet road reflections, pitch variations, and complex urban traffic.

Between 2016 and 2021, deep convolutional neural networks transformed each individual perception pillar: single-stage detectors (`YOLOv3–v5`) accelerated 2D object detection; spatial/anchor lane networks (`SCNN` [4], `UFLD` [5], `LaneATT` [6]) replaced Hough lines; and self-supervised monocular depth networks (`Monodepth2`) enabled relative depth prediction. In parallel, panoptic multi-task networks (`YOLOP` [7], `HybridNets` [8], `YOLOPv2` [9]) demonstrated that a single shared CNN backbone could output 2D bounding boxes, drivable area masks, and lane masks simultaneously.

From 2022 to 2025, three major breakthroughs reshaped real-time monocular ADAS design:
- **NMS-Free End-to-End Object Detection (`YOLOv10` [10])**: Eliminated non-maximum suppression post-processing jitter via consistent dual label assignments.
- **Hybrid-Anchor Row/Column Lane Detection (`UFLDv2` [11])**: Achieved $> 200\text{ FPS}$ on GPU by formulating lane localization as sparse hybrid-anchor ordinal classification.
- **Foundation Monocular Metric Depth (`Depth Anything V2` [12], `UniDepth` [13], `Metric3D v2` [14])**: Leveraged Vision Transformers trained on large-scale synthetic and pseudo-labeled datasets to predict dense metric depth maps with strong zero-shot generalization across camera rigs.

## 3. Key Studies and Theories

### 3.1 Object Detection and Multi-Object Tracking
- **YOLOv10 (Wang et al., NeurIPS 2024)** [10]: Introduces Consistent Dual Assignments (one-to-many training branch for rich supervision + one-to-one inference head for duplicate-free predictions) alongside efficiency-driven architectural refinements (spatial-channel decoupled downsampling and rank-guided blocks). Removing NMS makes inference latency deterministic even in dense traffic.
- **ByteTrack (Zhang et al., ECCV 2022)** [15]: Establishes two-stage tracking-by-detection (`BYTE`) using a constant-velocity Kalman filter and linear assignment (`Hungarian` / Jonker–Volgenant). First, high-confidence detections are matched to active tracks; second, low-confidence detections (`track_low_thresh`) are matched to remaining tracks to recover partially occluded vehicles without requiring heavy appearance ReID networks (`BoT-SORT` [16]).

### 3.2 Lane Detection and Lane Departure Warning
- **SCNN (Pan et al., AAAI 2018)** [4] and **RESA (Zheng et al., AAAI 2021)** [17]: Model long-range spatial continuity via slice-by-slice message passing, achieving high accuracy on CULane at the cost of heavy pixel-wise segmentation decoders (`< 40 FPS`).
- **LaneATT (Tabelini et al., CVPR 2021)** [6] and **CLRNet (Zheng et al., CVPR 2022)** [18]: Use anchor-based attention pooling and cross-layer refinement (`79.7%` F1 on CULane for CLRNet-DLA34), trading higher backbone latency for precision.
- **UFLDv2 (Qin et al., IEEE TPAMI 2022)** [11]: Introduces a hybrid row-anchor (ego lanes) and column-anchor (outer lanes) representation over a lightweight ResNet-18 backbone, reaching `76.2%` CULane F1 at `> 200 FPS` on Tesla T4—leaving ample GPU budget for concurrent depth and object detection.

### 3.3 Monocular Metric Depth and Collision Warning
- **Dist-YOLO (Vajgl et al., MDPI Applied Sciences 2022)** [19] and **DECADE (Shahzad et al., IEEE/RSJ IROS 2024)** [20]: Attach distance-regression heads directly to object detectors (`11.0%` Car MRE for Dist-YOLO; `1.38 m` Car MAE for DECADE). While fast, these methods only estimate distance for labeled classes and produce no dense road geometry.
- **UniDepth (Piccinelli et al., CVPR 2024)** [13] and **Metric3D v2 (Hu, Yin et al., IEEE TPAMI 2024)** [14]: Deliver high-accuracy zero-shot metric depth (`AbsRel ~0.039–0.065` on KITTI) using `ViT-Base` (`110M` params) and `ViT-Large` (`300M+` params), but require `2.8–3.5+ GB` VRAM and `45–55 ms` per frame—exceeding the entire `35.0 ms` real-time multi-task ADAS budget on their own.
- **Depth Anything V2 Metric Small (Yang et al., NeurIPS 2024)** [12]: Distills knowledge from a `ViT-Giant` teacher trained on synthetic ground truth into a compact `ViT-Small` (`24.8M` params) metric model fine-tuned on Virtual KITTI (`vkitti_vits`), operating at `86.9 MB` model-tensor VRAM and `6.90 ms` on ONNX-CUDA (`154 x 518` real-time input).

### 3.4 Integrated Multi-Task ADAS Systems
- **YOLOP (Wu et al., MIR 2022)** [7], **HybridNets (Vu et al., 2022)** [8], and **YOLOPv2 (Han et al., 2022)** [9]: Represent the **All-in-One Panoptic Driving** paradigm. By sharing a single backbone across detection, drivable-area segmentation, and lane segmentation, YOLOPv2 achieves `~91 FPS` and `76.5%` BDD100K `mAP50`. However, none of these architectures output metric depth, making physical TTC-based FCW impossible without adding an external depth branch.

## 4. Technological Advancements

Four practical engineering advances directly enable our real-time system:
1. **Cross-Platform Runtime Compilation (`ONNX Opset 17` + `NVIDIA TensorRT` + `DirectML`)**: Separating training (PyTorch) from deployment (portable Mixed-FP16 `.onnx` graphs compiled to GPU-specific `.engine` plans) cuts inference latency by `1.84x–3.23x` on promoted backbones while preserving numerical parity.
2. **Physics-Coupled Monocular Visual Odometry & Clothoid Kinematics**: Pairing sparse KLT optical flow with dense monocular depth recovers metric ego velocity ($v_{\text{ego}}$) and yaw rate ($\omega$) without requiring vehicle CAN-bus sensors, enabling smooth Clothoid trajectory projection $x(s) = \frac{1}{2}k_0 s^2 + \frac{1}{6}\gamma s^3$.
3. **Active Driving ROI Band Cropping**: Cropping non-informative sky and static ego-hood regions on `16:9` dashcams preserves the native aspect ratio of compact `154 x 518` metric depth engines without retraining or distorting perspective geometry.
4. **Lock-Free Zero-Queue-Lag Concurrency**: Single-slot atomic frame buffers (`LatestFrameSlot`, `maxsize = 1`, drop-oldest) eliminate cumulative camera buffer latency on live USB/CSI video streams.

## 5. Comparison of Existing Systems

**Table 3.1**: System-Level SOTA Comparison of Integrated Vision ADAS Architectures (*published literature metrics vs. our measured Tesla T4 results*).

| System / Study | Year | Architecture Paradigm | Supported Tasks | Dense Metric Depth | Latency Determinism | Reported / Measured Performance | Primary Limitation for Safe ADAS |
| :--- | :---: | :--- | :--- | :---: | :---: | :--- | :--- |
| **YOLOP** [7] | 2021 | All-in-One (CSPDarknet + 3 Heads) | Det + Drivable + Lane | No | NMS-dependent | *Published*: BDD100K `mAP50 = 76.5%`, `~41 FPS` | No metric depth; cannot compute TTC / ISO 15623 FCW; gradient conflict. |
| **HybridNets** [8] | 2022 | All-in-One (EfficientNet + BiFPN) | Det + Drivable + Lane | No | NMS-dependent | *Published*: BDD100K `mAP50 = 77.3%`, `~30 FPS` | No metric depth; high BiFPN memory access overhead on edge GPUs. |
| **YOLOPv2** [9] | 2022 | All-in-One (E-ELAN + 3 Decoders) | Det + Drivable + Lane | No | NMS-dependent | *Published*: BDD100K `mAP50 = 76.5%`, `~91 FPS` | No metric depth; 2D drivable mask lacks physical meter distance. |
| **Dist-YOLO** [19] | 2022 | Modular (YOLO + BBox Distance) | Det + Scalar BBox Dist | No (BBox only) | NMS-dependent | *Published*: KITTI Car `MRE = 11.0%`, `>50 FPS` | No dense road geometry; no lane detection for in-lane gating. |
| **DECADE** [20] | 2024 | Detector-Coupled (Pose + Dist DNN) | Det + Car Distance | No (BBox only) | NMS-dependent | *Published*: KITTI Car `MAE = 1.38 m` | No lane detection; high false FCW risk on curves and adjacent lanes. |
| **FA26AI50 Master `v6.0` (Proposed)** | **2026** | **Decoupled Synergistic (`YOLOv10s + ByteTrack + DA-V2 + UFLDv2 + Clothoid v5.1`)** | **Lane + Det + MOT + Dense Metric Depth + Clothoid + FCW/LDW** | **Yes (`0.5–80 m`)** | **NMS-Free (`Det P95 = 3.75 ms`)** | ***Measured (T4, 21 seqs / 8,008f)*: `25.98 ms` (`38.50 FPS`), `P95 = 29.52 ms`, `1.70 GB VRAM`** | Requires one-time per-GPU engine build & camera extrinsics calibration (mitigated by Auto-FOE). |

![System-Level SOTA Comparison of Integrated Vision ADAS Architectures](./media/fig_sota_01_system_comparison.png)

*Figure 3.1: System-Level SOTA Comparison of Integrated Vision ADAS Architectures.*

**Table 3.2**: Subsystem-Level Baseline and SOTA Model Selection Summary.

| Subsystem | Evaluated Candidates | Selected Core Model | Key Quantitative Justification |
| :--- | :--- | :--- | :--- |
| **1. Detection & MOT** | YOLOv10n, YOLOv8s, YOLO11s, YOLOv10s; ByteTrack vs. BoT-SORT | **YOLOv10s + StandaloneByteTracker (`low_thresh=0.30`)** | Matches YOLO11s `mAP50-95 = 30.22%` with `35.7%` fewer params than YOLOv8s (`7.2M` vs `11.2M`), NMS-free (`8.82 ms` PyTorch / `3.46 ms` TRT), leading 3-seed MOTA (`55.09 ± 0.87%`) & `58.57%` Car MOTA across 21 KITTI sequences. |
| **2. Lane & LDW** | Canny+Hough, SCNN, RESA, LaneATT, CLRNet, UFLDv2 | **UFLDv2 ResNet-18** | `76.2%` CULane F1 (`[Ref]` full-test) / `71.5%` local T4 315f FP16 parity at `4.70 ms` pure GPU latency (`212.8 FPS`; `8.86 ms` integrated). |
| **3. Depth & TTC** | StereoSGBM, Dist-YOLO, UniDepth, Metric3D v2, DA-V2 ViT-S | **Depth Anything V2 Metric ViT-S + 1D Adaptive Kalman** | `86.9 MB` model-tensor VRAM (`32x` lighter than UniDepth), `6.90 ms` ONNX-CUDA, full-res `MAE_Z = 0.671 m` & zero-leakage OOD near-field `1.44 m`. |

## 6. Gaps in the Literature / Technology

Synthesizing Tables 3.1 and 3.2 reveals four concrete gaps in existing open-source ADAS research:
1. **No Unified Real-Time Open-Source Pipeline Combining Lane + Detection + Dense Metric Depth**: All-in-one models omit metric depth; monocular distance models omit lane/corridor geometry.
2. **Neglect of Inter-Frame Kinodynamic Stability**: Standard benchmarks report static per-frame metrics (`mAP`, `F1`, `AbsRel`), overlooking corridor tail-wagging, stationary drift, VRU occlusion draw-over, and curve-exit lag that directly degrade real driving safety.
3. **Lack of Runtime Numerical Parity Verification**: Converting PyTorch models to FP16 TensorRT/ONNX without automated Parity and Speed Gates risks silent accuracy degradation (e.g., `NaN` in `UFLDv2` `RefineNet` or depth scale shift).
4. **Research-to-Deployment Gap**: Most academic repositories remain unoptimized notebooks without zero-queue-lag camera threads, live YAML calibration, ISO audio cooldown discipline, or reproducible cross-platform packaging for Windows and NVIDIA Jetson.

## 7. Justification for the Project

Our **Decoupled Synergistic Modular Architecture (`1 -> 3 -> 2 -> 4`)** directly addresses every gap above:
- **Zero Gradient Conflict**: Each perception network optimizes its own task-specific loss on its optimal benchmark dataset (`BDD100K`, `CULane`, `VKITTI/KITTI`).
- **Cross-Subsystem Synergy**: Detection masks prevent moving vehicles from corrupting KLT visual odometry and 3D road-plane fitting; calibrated dense depth supplies both metric object TTC and 3D curb boundaries (`VL2`) when physical right lane markings disappear; Clothoid kinematics stabilizes the ego corridor across curve transitions for strict in-lane FCW gating.
- **Verified Real-Time Deployability**: Combining TensorRT/ONNX-CUDA acceleration with pure-NumPy tracking achieves **`25.98 ms`** mean AI latency (**`38.50 FPS`**) and `1.70 GB` peak VRAM across all 21 KITTI sequences (`8,008` frames) on Tesla T4, bridging academic research and practical Windows/Jetson deployment.

<!-- pagebreak -->

# IV. Methodology

## 1. Research Questions and Objectives

This study is structured around four focused research questions (RQs) that directly govern our experimental design and architectural choices:

- **RQ1 (Decoupled Synergy vs. Real-Time Budget)**: Can three specialized perception models (`YOLOv10s`, `UFLDv2-R18`, `Depth Anything V2 Metric ViT-S`) plus a 3D Clothoid fusion engine execute jointly within the automotive real-time budget ($\le 35.0\text{ ms}$, $\ge 30\text{ FPS}$) and under `2.0 GB` VRAM on a single GPU?
- **RQ2 (Monocular Scale Calibration & TTC Precision)**: How accurately can a foundation monocular depth model (`DA-V2 ViT-S`) recover metric vehicle distance and Time-to-Collision when calibrated via 64-beam LiDAR Ordinary Least Squares (OLS) and filtered by a `1D Adaptive Kalman` + `Optical Looming` engine?
- **RQ3 (Inter-Frame Kinodynamic Stability)**: How can monocular visual odometry, Clothoid curve parameterization, and phase-aware smoothing eliminate stationary drift, curve tail-wagging, curve-exit lag, and false out-of-lane FCW triggers without vehicle CAN-bus sensors?
- **RQ4 (Cross-Platform Deployment Parity)**: Can portable Mixed-FP16 ONNX models be compiled and routed across `TensorRT`, `ONNX-CUDA`, `DirectML`, and `Jetson Orin Nano` without introducing numerical drift (`Depth MAE <= 0.04 m`, `0 NaN`) or breaking 834-frame mathematical equivalence?

## 2. Data Collection and Preprocessing

To avoid single-dataset overfitting and guarantee independent validation of every subsystem before end-to-end integration, four established public automotive benchmarks are utilized without heuristic slicing in evaluation phases.

**Table 4.1**: Benchmark Datasets Used for Training, Calibration, and End-to-End Evaluation.

| Dataset | Role in Pipeline | Resolution / Modality | Scope & Split Used |
| :--- | :--- | :--- | :--- |
| **BDD100K** [21] | Subsystem 1 (`YOLOv10s` training & multi-gen benchmark) | `1280 x 720` RGB (`-> 640 x 640` letterbox) | 10 traffic classes (`pedestrian`, `rider`, `car`, `truck`, `bus`, `train`, `motorcycle`, `bicycle`, `traffic light`, `traffic sign`); `100` epochs training & full validation split. |
| **CULane** [4] | Subsystem 2 (`UFLDv2-R18` lane benchmark) | `1640 x 590` RGB (`-> 320 x 1600` crop/resize) | 9 driving scenarios (`Normal`, `Crowded`, `Dazzle`, `Shadow`, `No line`, `Arrow`, `Curve`, `Cross`, `Night`). |
| **KITTI Depth / Velodyne 64-Beam** [22] | Subsystem 3 (`DA-V2 ViT-S` metric calibration & validation) | `1242 x 375` RGB + 64-beam LiDAR ground truth | `1,000`-image standalone depth benchmark + multi-sequence LiDAR GT for OLS calibration ($\alpha, \beta$). |
| **KITTI Tracking + OXTS** [22] | End-to-End Master Integration, VO, 3D FCW & Differential Replay | `1242 x 375` RGB + 3D GT + GPS/IMU @ `10.0 Hz` (`dt = 0.10 s`) | **100% of all 21 sequences (`8,008` continuous frames: 5 VKITTI-Overlap + 16 Strict-OOD)** for E2E latency, OXTS VO, MOT, depth & 3D FCW; canonical Sequences `0000`, `0001`, `0002` (`834` frames) for 9-variant ablation & 11-gate verification. |

### Preprocessing Pipelines
1. **Detection (`YOLOv10s`)**: Aspect-preserving letterbox resize to `640 x 640` with gray padding `(114, 114, 114)`, RGB normalization to `[0, 1]`, and exact inverse-letterbox coordinate unpadding with padding-band rejection.
2. **Depth (`Depth Anything V2 ViT-S`) & Active Driving ROI Band**: On KITTI (`1242 x 375`, aspect `3.31:1`), frames resize cleanly to `[1, 3, 154, 518]` (`max_edge = 518`, divisible by ViT patch size `14`). On `16:9` dashcams (`1920 x 1080`), an **Active Driving ROI Band** `[depth_top_crop_y_px : hood_cutoff_y_px]` (e.g., `[260:880]` for `usb_dashcam_1080p_sedan.yaml`) removes uninformative sky and the static ego hood prior to `154 x 518` inference, then remaps predicted depth back onto full-frame pixel geometry without re-exporting ONNX weights.
3. **Lane (`UFLDv2-R18`)**: Bottom road crop (`crop_ratio = 0.6`), resize to `320 x 1600`, ImageNet mean/std normalization, and horizon-to-hood anchor decoding returning a unified dictionary `{0, 1, 2, 3}` (outer-left, ego-left `Lane 1`, ego-right `Lane 2`, outer-right).

## 3. Feature Selection and Engineering

Rather than concatenating raw neural outputs naively, the Master Pipeline applies physics-informed 3D feature engineering in a strict **4-Stage Synergistic Flow (`1 -> 3 -> 2 -> 4`, `synergistic_v3`)**, illustrated in Figure 4.1:

![Decoupled Synergistic Master Pipeline Architecture](./media/fig_arch_01_master_pipeline.png)

*Figure 4.1: Decoupled Synergistic Master Pipeline Architecture (`1 -> 3 -> 2 -> 4`, `v6.0`).*

### 3.1 Core Mathematical Formulations

1. **ROI 20% Depth Extraction & Resolution-Specific Linear Calibration**:
   For each tracked object bounding box $[x_1, y_1, x_2, y_2]$, border pixels (background sky/asphalt) are trimmed by `inset_x = 0.20`, `inset_top = 0.10`, and `inset_bottom = 0.25`. The calibrated physical distance is computed via median depth and linear LiDAR calibration scaled by focal ratio $s_f = f_u / f_{\text{ref}}$:
   $$Z_{\text{calib}} = s_f \cdot \left(\alpha \cdot \operatorname{median}\!\left(Z_{\text{pred}}(\mathcal{R}_{\text{ROI}})\right) + \beta\right)$$
   where $(\alpha, \beta)$ are fitted against 64-beam Velodyne LiDAR ground truth according to operating resolution: $\alpha = 0.997823, \beta = 0.059170$ for full-resolution (`518 px` short-edge) standalone evaluation (`4,294` pairs OLS), and $\alpha = 0.6434, \beta = -0.0897$ for compressed `154 x 518` real-time inference fitted strictly on the 5 VKITTI-overlap sequences without test-sequence leakage (5-fold sequence-disjoint Huber CV yields $\alpha \in [0.648, 0.665]$).

2. **1D Adaptive Kalman Filter & Optical Looming Fallback for TTC**:
   Each `track_id` maintains a constant-velocity state vector $\mathbf{x}_k = [Z_k,\; v_{z,k}]^T$ updated over $\Delta t$ with physical acceleration clamping ($|v_{z,k} - v_{z,k-1}| \le a_{\max}\Delta t$, $a_{\max} = 6.0\text{ m/s}^2$). When approaching ($v_{\text{closing}} = -v_z > 0.30\text{ m/s}$):
   $$\text{TTC}_{\text{kalman}} = \max\!\left(0.1,\; \frac{Z_k}{v_{\text{closing}}}\right)$$
   If depth fluctuates transiently, an auxiliary **Optical Looming** estimator computes $\text{TTC}_{\text{loom}} = 2 A_k / (\Delta A / \Delta t)$ (since area scales inversely with squared distance $A \propto 1/Z^2 \Rightarrow dA/dt = -(2A/Z)(dZ/dt)$) from the exponential moving average of bounding-box area $A_k$. Stale track states older than `TTL = 3.0 s` are evicted to guarantee flat long-horizon memory usage.

3. **Object-Masked KLT Visual Odometry & Clothoid Trajectory (`ClothoidDepthVOEngine v5.1`)**:
   Background KLT features are tracked strictly outside all dynamic vehicle/VRU bounding boxes and strictly above `hood_cutoff_y_px`. Pairing 2D optical flow with calibrated depth recovers ego forward speed $v_{\text{ego}}$ and yaw rate $\omega$. The ego centerline in Bird's-Eye View (BEV) is parameterized as a cubic Clothoid over longitudinal arc length $s$:
   $$x(s) = \frac{1}{2} k_0 s^2 + \frac{1}{6} \gamma s^3, \qquad k_0 = \frac{\omega}{\max(v_{\text{ego}}, v_{\min})}$$
   A four-state steering phase machine (`STRAIGHT -> ENTERING -> APEX -> EXITING`) coupled with a phase-aware temporal smoother suppresses straight-road false bending (`G3`), eliminates curve-exit lag (`G4 = 0`), and locks trajectory drift to exactly `0.000 px` when `is_ego_stationary == True`.

4. **Object-Masked 3D Road Geometry & Virtual Lane 2 (`VL2`)**:
   Back-projecting non-object road pixels through calibrated camera intrinsics $(f_u, f_v, c_u, c_v)$ and mounting height $h_{\text{cam}}$ detects road curbs (`curb_elevation_thresh_m = 0.14 m`) and open intersections (`free_space_width >= 12.0 m`). When physical right lane markings (`Lane 2`) are absent, a persistent depth-derived virtual right edge (`VL2`) constrains the ego corridor cleanly.

5. **Online Focus-of-Expansion (`Auto-FOE`) Horizon Calibration**:
   During straight driving ($v_{\text{ego}} \ge 3.5\text{ m/s}$, $|\omega| \le 0.025\text{ rad/s}$), static optical flow rays $(u_m, v_m, \Delta u, \Delta v)$ solve the Huber-weighted radial expansion system $\Delta v_i u_0 - \Delta u_i v_0 = \Delta v_i u_{m,i} - \Delta u_i v_{m,i}$ in $< 0.02\text{ ms/frame}$, converging to `100%` confidence and persisting `(calibrated_foe_x_px, horizon_y_px)` into YAML.

## 4. Model Training and Validation

- **Subsystem 1 (`YOLOv10s` Multi-Generation & Multi-Seed Training)**: Trained `YOLOv10n`, `YOLOv8s`, `YOLO11s`, and `YOLOv10s` under identical hyperparameters on 10-class BDD100K (`100` epochs, `imgsz = 640`, `seed = 17`), confirmed `YOLOv8s` vs. `YOLOv10s` across 3 independent random seeds (`17, 29, 43`), and evaluated class-filtered 2-class KITTI TrackEval MOT (`Car+Van -> Car`, `Pedestrian`, `DontCare` ignored) across both the ByteTrack `track_low_thresh` sweep (`834f`) and all 21 KITTI sequences (`8,008f`).
- **Subsystem 2 (`UFLDv2-R18`)**: Verified FP16 numerical parity and same-GPU speed of the official CULane ResNet-18 checkpoint (`culane_res18.pth`) across a 315-frame stratified 9-scenario CULane subset and 834 KITTI frames with B-Spline + EMA temporal smoothing.
- **Subsystem 3 (`Depth Anything V2 Metric ViT-S`)**: Evaluated `depth_anything_v2_metric_vkitti_vits.pth` across 1,000 KITTI Depth images (`518 px` short-edge), 4,294 full-res LiDAR pairs, 5-fold sequence-disjoint Huber CV + zero-leakage `5 VKITTI -> 16 Strict-OOD` testing on compressed `154 x 518` frames across all 21 sequences, and a 12-combination Depth × TTC matrix (`3` depth configs × `4` TTC estimators).
- **Master Pipeline `v6.0` Optimization & Full-Benchmark Validation**: Exported all three models to portable Mixed-FP16 ONNX (`Opset 17`), validated each accelerated backend through automated **Numerical Parity Gates** (`Det Recall@IoU50 >= 90%`, `Depth MAE <= 0.04 m`, `P99 <= 0.15 m`, `0 NaN`) and **Speed Gates**, and executed both the full 21-sequence (`8,008`-frame) benchmark (OXTS VO + 3D GT FCW) and the 9-variant on-GPU ablation + 11-gate differential verification (`834` frames).

## 5. Evaluation Metrics

- **Detection & Tracking**: $mAP_{50}$, $mAP_{50-95}$, Precision, Recall, `MOTA`, `IDF1`, `HOTA`, and `ID Switches`.
- **Lane Detection**: Per-scenario and overall CULane `F1-measure`, mean absolute lateral offset $\overline{|d_{\text{offset}}|}$, and inter-frame jitter reduction (`%`).
- **Metric Depth & TTC**: $AbsRel$, $RMSE_Z$, $MAE_Z$, threshold accuracies ($\delta_1 < 1.25$, $\delta_2 < 1.25^2$, $\delta_3 < 1.25^3$), closing velocity $MAE_{v_z}$, and $MAE_{TTC}$.
- **Temporal Kinodynamic & Safety Gates (`offline_replay_benchmark.py`)**: 11 quantitative gates (`H1–H5`, `G1–G6`, `SAFETY`) measuring hood drift (`px`), inter-frame jump (`|ΔX|`), bbox/lane penetrations, VRU draw-over, stationary drift (`px`), BEV ADE (`m`), sign-flips (`G1`), false straight-road bending (`G3`), curve-exit lag (`G4`), and free-space coverage (`G5`).
- **Real-Time Runtime & Resource Efficiency**: Per-stage mean and `P95` latency (`ms`), end-to-end `FPS`, and `Peak VRAM (MB)`.

## 6. Implementation Plan

The engineering implementation progressed sequentially across six verified milestones (`M1` through `M6`) inside the self-contained `/KLTN-ADAS/adas_app/` package:
1. **M1 (`adas_app/core/`)**: Immutable data contracts (`FrameRecord v1.0.0`), lock-free `LatestFrameSlot`, and 6-block YAML `ADASConfigManager` with `300 ms` debounced atomic save.
2. **M2 (`adas_app/inference/`)**: Pure-NumPy `StandaloneByteTracker` (exact $O(N^2 M)$ Kuhn–Munkres solver, removing `scipy`), zero-copy `mmap` ONNX inspector, `TensorRTNativeRunner`, and `UnifiedInferenceBackend`.
3. **M3 (`adas_app/core/perception_pipeline.py`)**: End-to-end integration of AI inference with `ClothoidDepthVOEngine v5.1`, `Active Driving ROI Band`, and bit-exact 834-frame KITTI verification.
4. **M4 (`adas_app/io/`)**: Multi-source `CameraGrabberThread` (USB/CSI/Video/Folder + reconnect), `AudioAlertWorker` (synthesized ISO WAVs + cooldown + stationary lock), `SessionRecorderWorker` (5-file blackbox + `SHA256SUMS.txt`), and `HardwareMonitor` (NVML + Jetson thermal sysfs).
5. **M5 (`adas_app/ui/` & `web_headless/`)**: Dark Automotive PySide6 GUI (Desktop Split-View, Fullscreen Cockpit, interactive Horizon/Hood dragging, 8-row flush ISO target stack, EN/VI i18n) and headless `MJPEGStreamServer`.
6. **M6 (`adas_app/deploy/` & Acceptance)**: Smart Windows/Jetson installers, 3-target `package_release.py`, bilingual User Guides, CI workflow (`.github/workflows/ci.yml`), and `28/28` automated `pytest` verification.

## 7. Ethical Considerations

**Table 4.2**: ISO 15623 (FCW) and ISO 17361 (LDW) Safety Decision Parameters.

| Standard | Parameter | Default Value | Clamped Safety Range | Purpose |
| :--- | :--- | :---: | :---: | :--- |
| **ISO 15623 (FCW)** | `fcw_ttc_critical_s` | `1.60 s` | `[0.80, 2.20] s` | Level-2 Critical Brake visual & triple-beep alert |
| **ISO 15623 (FCW)** | `fcw_ttc_caution_s` | `2.70 s` | `[1.80, 4.00] s` | Level-1 Early Caution alert (enforces `critical <= caution - 0.20 s`) |
| **ISO 17361 (LDW)** | `ldw_offset_thresh_m` | `0.70 m` | `[0.35, 1.20] m` | Lateral deviation trigger threshold |
| **ISO 17361 (LDW)** | `ldw_persist_time_s` | `0.40 s` | `[0.10, 1.50] s` | Minimum continuous persistence to suppress transient noise |

- **Human-in-the-Loop Safety Disclaimer**: The system operates strictly as an advisory Level-0 driver aid; the human driver retains full legal and operational responsibility for vehicle control. Clamped configuration bounds prevent users from accidentally entering unsafe thresholds (e.g., `critical_ttc > caution_ttc`).
- **Vulnerable Road User (VRU) Priority**: Pedestrians and cyclists are explicitly protected by `vru_draw_over == 0` invariants and included in `is_collision_target` FCW evaluation.
- **Privacy & Data Governance**: All training and evaluation rely strictly on anonymized public research benchmarks (`BDD100K`, `CULane`, `KITTI`); blackbox recordings (`REC`) are stored strictly locally on the user's machine with zero cloud telemetry upload.

<!-- pagebreak -->


# V. System Design and Implementation

This chapter details the production software architecture of the deployed **Only-Vision Real-Time ADAS** application (`adas_app v1.0.0`), bridging the research models validated in Chapter IV to a deterministic, cross-platform edge desktop and embedded system.

## 1. AI Model Integration

Integrating three distinct neural networks (`YOLOv10s`, `UFLDv2-R18`, and `Depth Anything V2 Metric ViT-S`) into a single real-time consumer application requires eliminating framework bloat (`PyTorch` runtime overhead on Windows end-user machines, `scipy` dependencies) while guaranteeing strict numerical parity across heterogeneous GPUs.

### 1.1 Mixed-FP16 ONNX Export and Zero-Copy `mmap` Validation

All three perception backbones are exported to portable **ONNX Opset 17** graphs. Because naive full-FP16 casting causes numerical overflow (`NaN` / `Inf`) in Vision Transformer `LayerNorm` and reduction layers inside `Depth Anything V2`, the export pipeline applies **Mixed-FP16 precision**: convolutional and matrix-multiplication kernels execute in `FP16`, while normalization, softmax, and metric-head output layers remain in `FP32`.

Before loading any `.onnx` artifact, `adas_app/inference/onnx_inspector.py` validates the binary via zero-copy `mmap` inspection to verify file integrity, input/output tensor signatures, and shapes without allocating redundant RAM buffers—crucial on 8 GB shared-memory embedded boards.

### 1.2 `UnifiedInferenceBackend` and Automated Parity / Speed Gates

Hardware abstraction is centralized in `adas_app/inference/unified_backend.py`, which automatically probes and binds the fastest available execution provider at startup in strict priority order:

1. **`TensorRTNativeRunner` (`tensorrt_fp16_mixed`)**: Compiles and caches GPU-specific `.engine` plans (`CUDA` + `TensorRT FP16`) on NVIDIA RTX and Jetson Orin GPUs, eliminating graph recompilation on subsequent launches.
2. **`ORT-CUDA` (`CUDAExecutionProvider`)**: High-throughput fallback for NVIDIA GPUs when TensorRT is unavailable or when a specific topology (e.g., ViT attention blocks in `Depth Anything V2`) exhibits better operator scheduling in ONNX Runtime.
3. **`ORT-DirectML` (`DmlExecutionProvider`)**: Enables zero-CUDA hardware acceleration on consumer Windows laptops with Intel Iris Xe / Arc or AMD Radeon integrated GPUs.
4. **`ORT-CPU` (`CPUExecutionProvider`)**: Deterministic diagnostic fallback for CI environments and headless testing.

During deployment validation, every accelerated backend must pass two automated gates before activation:
- **Numerical Parity Gate**: `Det Recall@IoU50 >= 90%`, `Depth MAE <= 0.04 m`, `Depth P99 <= 0.15 m`, `0 NaN`, and `Lane mean_dx <= 1.5 px` against the PyTorch FP32/FP16 reference.
- **Speed Gate**: An accelerated backend is promoted only if its measured median inference latency strictly beats the baseline. Notably, on NVIDIA Tesla T4 (`Master Pipeline v6.0`), the Speed Gate automatically retained `pytorch_fp16` (`7.257 ms`) for `UFLDv2-R18` over `onnx_cuda` (`10.377 ms`, saving `3.12 ms/frame`) while promoting `tensorrt_fp16_mixed` for `YOLOv10s` (`8.842 -> 4.805 ms`, `1.84x` speedup) and `onnx_cuda` for `Depth Anything V2` (`23.609 -> 7.310 ms`, `3.23x` speedup).

### 1.3 Pure-NumPy `StandaloneByteTracker`

To minimize packaged binary size and avoid `scipy`/`lap` C-extension conflicts across Windows and `aarch64` Linux, ByteTrack is re-implemented in `adas_app/inference/standalone_bytetrack.py` using a pure-NumPy exact $O(N^2 M)$ **Kuhn–Munkres (Hungarian)** linear assignment solver. It preserves identical two-stage matching semantics (`track_high_thresh = 0.50`, `track_low_thresh = 0.30`, `track_buffer = 30`) and passes bit-exact track continuity tests against the reference tracker.

## 2. Data Flow and Processing

### 2.1 Five-Thread Zero-Queue-Lag Architecture

A common failure mode in naive ADAS prototypes is FIFO frame buffering: if camera capture briefly outpaces inference, stale frames accumulate in queues, causing collision warnings to fire seconds too late. `adas_app v1.0.0` eliminates queue lag structurally via a **5-thread decoupled architecture** centered on a lock-free `LatestFrameSlot` (`maxsize = 1`, newest-frame-wins overwrite policy).

**Table 5.1**: Five-Thread Zero-Queue-Lag Runtime Architecture of `adas_app v1.0.0`.

| Thread / Worker | Module Path | Execution Cadence | Primary Responsibility & Isolation Contract |
| :--- | :--- | :---: | :--- |
| **1. `CameraGrabberThread`** | `adas_app/io/camera_grabber.py` | Source native (`30–60 Hz`) | Captures frames from USB UVC (`DirectShow`/`V4L2`), Jetson MIPI CSI-2 (`nvarguscamerasrc` GStreamer), MP4/AVI video, or KITTI image folders; writes directly into `LatestFrameSlot` with auto-reconnect and graceful EOF handling. |
| **2. `PerceptionWorkerThread`** | `adas_app/core/perception_pipeline.py` | Real-time (`~38.5 Hz` on T4) | Consumes the latest frame, executes `1 -> 3 -> 2 -> 4` perception + `ClothoidDepthVOEngine v5.1`, and publishes an immutable `FrameRecord v1.0.0` snapshot to the UI and recorder. |
| **3. `MainWindow` (Qt GUI)** | `adas_app/ui/main_window.py` | `60 Hz` event loop | Renders the HUD overlay (`OpenCV` + `Qt QPainter`), updates telemetry gauges and the 8-row ISO target stack, and handles user interactions without ever blocking on AI inference. |
| **4. `AudioAlertWorker`** | `adas_app/io/audio_worker.py` | Event-driven | Plays synthesized ISO 15623 / 17361 WAV alerts (Critical triple-beep, Caution double-beep, LDW rumble) with per-level cooldown timers and a stationary-vehicle mute lock. |
| **5. `SessionRecorderWorker`** | `adas_app/io/session_recorder.py` | Asynchronous I/O | Writes the 5-file blackbox session bundle (`video.mp4`, `frames.jsonl`, `events.jsonl`, `session_meta.json`, `SHA256SUMS.txt`) on background disk threads. |

### 2.2 Lock-Free Configuration, Active ROI, and Headless MJPEG Streaming

- **Atomic Configuration (`ADASConfigManager`)**: All runtime parameters (camera extrinsics, HUD toggles, ISO thresholds) are grouped into a 6-block YAML schema (`adas_config.yaml`). UI edits atomically swap an immutable `ConfigSnapshot` pointer read lock-free by `PerceptionWorkerThread`, while disk writes are debounced (`300 ms`) via write-then-rename atomic saves to prevent file corruption on sudden power loss.
- **Active Driving ROI Band**: Users can drag the Horizon (`horizon_y`) and Vehicle Hood (`hood_y`) guides directly on the viewport to crop out static sky and dashboard reflections prior to perception, stabilizing both `UFLDv2` anchors and `ClothoidDepthVOEngine` road-plane fitting.
- **Headless MJPEG Streaming (`MJPEGStreamServer`)**: When deployed on a headless NVIDIA Jetson Orin Nano without an HDMI monitor, `adas_app/web_headless/mjpeg_server.py` streams the rendered HUD at `http://0.0.0.0:8080` over local Wi-Fi/Ethernet for remote inspection from any browser or mobile device.

## 3. Deployment Strategy

### 3.1 Cross-Platform Edge Native Packaging (Justification vs. Containerized Cloud)

Unlike web or SaaS AI applications that scale horizontally behind Docker/Kubernetes load balancers and are benchmarked by HTTP Requests-Per-Second (Locust RPS), an in-vehicle ADAS is a **hard real-time edge safety system** operating under strict physical constraints:
1. **Zero-Copy Hardware Access**: On NVIDIA Jetson Orin Nano (`8 GB` unified LPDDR5), direct access to MIPI CSI-2 cameras (`nvarguscamerasrc` -> `NVMM` DMA buffers) and native TensorRT libraries avoids container runtime overhead and duplicate memory copies.
2. **Deterministic Cold-Start & Power Recovery**: A native `systemd` daemon (`kltn-adas.service`) paired with `jetson_max_perf.sh` (`nvpmodel -m 0` + `jetson_clocks`) boots directly into perception upon vehicle ignition without Docker daemon startup latency.
3. **Consumer Windows Portability**: On Windows 10/11 laptops, `PyInstaller --onedir` bundles the Python runtime, PySide6, and ONNX Runtime into a self-contained directory with a desktop shortcut (`.lnk`), requiring zero developer toolchain setup from the end user.

**Table 5.2**: Cross-Platform Hardware Routing and Release Packaging Matrix (`adas_app/deploy/`).

| Target Profile | Platform & Arch | Accelerated Backend | Packaging & Installer Scripts | Hardware Integration |
| :--- | :--- | :--- | :--- | :--- |
| **`win-dml`** | Windows 10/11 `x64` (Intel/AMD iGPU) | `ORT-DirectML` (`FP16/FP32`) | `setup_windows.ps1` + `build_windows_exe.ps1` + `package_release.py --target win-dml` | DirectShow USB webcam, auto `.lnk` Desktop shortcut |
| **`win-rtx`** | Windows 10/11 `x64` (NVIDIA RTX) | `TensorRT FP16` + `ORT-CUDA` | `requirements_win_nvidia.txt` + `package_release.py --target win-rtx` | NVML GPU telemetry, `.engine` cache, `.lnk` shortcut |
| **`jetson-bundle`** | Jetson Orin Nano (`JetPack 6 aarch64`) | `TensorRT FP16` + `ORT-CUDA` | `setup_jetson.sh` (`venv --system-site-packages`) + `jetson_max_perf.sh` + `kltn-adas.service` | MIPI CSI-2 GStreamer NVMM, thermal sysfs, `.desktop` shortcut + `systemd` |

### 3.2 User Interface and Operational Walkthrough

The `adas_app v1.0.0` interface is designed around a **Dark Automotive** palette (`#0B0F19` canvas, `#151B2B` panels, high-contrast semantic alerts) to minimize nighttime cabin glare, supporting instant runtime bilingual switching (`English` default / `Vietnamese`, `adas_app/ui/locales/{en,vi}.json`).

Upon launch, the application displays a non-blocking **Cold-Start Engine Initialization Dialog** (Figure 5.1) while compiling/loading the three neural engines and executing `Warmup x10` dummy passes to eliminate first-frame CUDA kernel JIT latency.

![Cold-Start Engine Initialization Dialog](./media/fig_ui_01_engine_init.jpg)

*Figure 5.1: Cold-Start Engine Initialization & Warmup x10 Dialog (`adas_app v1.0.0`).*

In standard Desktop Split-View, the left 72% viewport renders the live ADAS HUD while the right 28% control dock organizes configuration into four focused tabs. The **`Source`** tab (Figure 5.2) selects the video/camera input, displays active GPU hardware routing, and renders a live 6-stage latency budget bar (`Det`, `ByT`, `Dep`, `TTC`, `Lan`, `Fus`).

![Desktop Split-View Source Tab](./media/fig_ui_03_source_tab.jpg)

*Figure 5.2: Desktop Split-View — Input Source, GPU Backend & 6-Stage Latency Budget (`Source` Tab).*

During live perception (Figure 5.3), the HUD renders the semantic ego-corridor carpet (`Green` safe, `Amber` caution, `Red` critical), lane boundaries (`L1/L2` and `VL2`), top-left `FCW | LDW` status badges, and a flush-aligned right-side **8-row Unified ISO Target Stack** (`28 px` row height, `font_scale = 0.45`) sorted by urgency, clearly separating in-lane `[EGO]` targets from adjacent-lane `[OUT]` targets (high-contrast bright green `#4ADE80` text on borderless translucent pills).

![Live Perception Running HUD](./media/fig_ui_02_running_hud.jpg)

*Figure 5.3: Live Perception Running/Paused Controls & Unified 8-Row ISO Target Stack HUD.*

The **`Calib`** tab (Figure 5.4) allows interactive adjustment of camera height, pitch, focal length, and live **Auto-FOE** horizon estimation, enabling rapid adaptation to any windshield mounting position without re-running offline checkerboard calibration.

![Interactive Camera Extrinsics Calibration Tab](./media/fig_ui_04_calib_tab.jpg)

*Figure 5.4: Interactive Camera Extrinsics & Online Auto-FOE Horizon Calibration (`Calib` Tab).*

The **`HUD`** tab (Figure 5.5) provides one-click visual presets (`Minimal`, `Standard`, `Debug`) alongside independent visibility toggles for lane lines, virtual right curb (`VL2`), target labels, `[EGO]` boxes, and `[OUT]` side-lane vehicles.

![Multi-Preset HUD Controls Tab](./media/fig_ui_05_hud_tab.jpg)

*Figure 5.5: Multi-Preset HUD Controls & Independent `[EGO]` / `[OUT]` Switches (`HUD` Tab).*

The **`Safety`** tab (Figure 5.6) exposes ISO 15623 FCW and ISO 17361 LDW thresholds with hard-clamped numerical bounds and audio alert controls, ensuring drivers cannot inadvertently disable critical safety margins.

![Clamped ISO Safety Thresholds Tab](./media/fig_ui_06_safety_tab.jpg)

*Figure 5.6: Clamped ISO 15623 / ISO 17361 Safety Threshold Configuration (`Safety` Tab).*

Pressing `F11` transitions seamlessly into **In-Vehicle Fullscreen Cockpit Mode** (Figure 5.7), hiding engineering tabs to maximize road visibility while exposing a touch-friendly bottom control bar (`REC`, `HUD Preset`, `Mute`, `Exit`).

![In-Vehicle Fullscreen Cockpit Mode](./media/fig_ui_07_cockpit_mode.jpg)

*Figure 5.7: In-Vehicle Fullscreen Cockpit Mode (`F11`) with Touch-Friendly Bottom Bar.*

### 3.3 Continuous Integration (CI) and Scientific Integrity Auditing

To enforce code quality and prevent silent regressions, the repository integrates an automated GitHub Actions CI workflow (`.github/workflows/ci.yml`) triggered on every push and pull request. The CI pipeline runs two mandatory jobs:
1. **Static Scientific Integrity Audit (`python scripts/audit_adas_rules.py`)**: Scans the entire codebase to enforce zero hardcoded/mocked metrics, zero heuristic frame slicing (`[:100]`), zero hardcoded personal drive-letter paths, and full contract compliance (must exit `0` — `PASS`).
2. **Automated Unit & Integration Test Suite (`python -m pytest adas_app/tests/ -v`)**: Executes `28` deterministic tests covering data contracts, lock-free slots, YAML debouncing, pure-NumPy ByteTrack, `ClothoidDepthVOEngine`, safety clamps, audio cooldowns, blackbox SHA-256 recording, and UI/i18n rendering.

## 4. Scalability and Maintenance

- **Plug-and-Play Model Upgrades**: Because `PerceptionWorkerThread` communicates exclusively through `FrameRecord v1.0.0`, upgrading `YOLOv10s` to a future detector or swapping `UFLDv2-R18` for a newer lane backbone requires only replacing the `.onnx` weight file and adapter wrapper without altering `ClothoidDepthVOEngine v5.1`, ISO state machines, or UI modules.
- **Extensible Internationalization (`i18n`)**: Adding new languages requires only dropping a new JSON locale file into `adas_app/ui/locales/` with zero Python UI refactoring.
- **Bounded Long-Horizon Memory**: Track histories in `StandaloneByteTracker` and `1D Adaptive Kalman` filters enforce a strict `TTL = 3.0 s` eviction policy, while `LatestFrameSlot` holds at most one frame in memory, preventing RAM/VRAM drift during multi-hour driving sessions.

**Table 5.3**: Verification of the 12 Application Acceptance Gates (`adas_app v1.0.0`).

| Gate ID | Acceptance Criterion | Verification Method | Status |
| :---: | :--- | :--- | :---: |
| **AG-01** | Cold-start warmup (`x10`) eliminates first-frame jitter | `WarmupDialog` & runtime profiler | **PASS** |
| **AG-02** | Zero-queue-lag `LatestFrameSlot` (`maxsize = 1`) | `tests/test_core_contracts.py` | **PASS** |
| **AG-03** | Lock-free `ConfigSnapshot` + `300 ms` atomic YAML save | `tests/test_config_manager.py` | **PASS** |
| **AG-04** | Clamped ISO 15623 / 17361 safety bounds (`crit <= caut - 0.2 s`) | `tests/test_config_manager.py` | **PASS** |
| **AG-05** | Pure-NumPy `StandaloneByteTracker` (zero `scipy` dependency) | `tests/test_bytetrack.py` | **PASS** |
| **AG-06** | Zero-copy `mmap` ONNX validator & multi-backend router | `tests/test_inference_backend.py` | **PASS** |
| **AG-07** | Audio alert cooldown + stationary vehicle mute lock | `tests/test_io_workers.py` | **PASS** |
| **AG-08** | 5-file Blackbox recorder with `SHA256SUMS.txt` integrity | `tests/test_io_workers.py` | **PASS** |
| **AG-09** | Headless `MJPEGStreamServer` HTTP streaming | `tests/test_web_headless.py` | **PASS** |
| **AG-10** | Bilingual EN/VI runtime switching (`en.json`, `vi.json`) | `tests/test_ui_i18n.py` | **PASS** |
| **AG-11** | Full 834-frame Desktop & Cockpit offscreen video rendering | `scripts/render_ui_replay_video.py` | **PASS** |
| **AG-12** | `28/28 pytest` + `audit_adas_rules.py` exit `0` in CI | `.github/workflows/ci.yml` | **PASS** |

<!-- pagebreak -->

# VI. Results and Discussion

All quantitative figures reported in this chapter are strictly derived from real experimental executions without heuristic frame slicing (**`100%` of all 21 KITTI Tracking sequences — `8,008` continuous frames**, canonical `834`-frame ablation and differential verification, `1,000` KITTI Depth frames, and `100`-epoch BDD100K training runs across 3 random seeds). Published reference baselines from original papers are explicitly labeled as `[Ref]` to maintain complete scientific transparency.

## 1. Results and Analysis

### 1.1 Subsystem 1: Multi-Generation Object Detection and Multi-Object Tracking

Four modern YOLO architectures were trained under identical hyperparameters (`100` epochs, `imgsz = 640`, `seed = 17`) on the 10-class BDD100K urban driving dataset to identify the optimal Pareto frontier between small-object recall and NMS-free latency.

**Table 6.1**: Subsystem 1 Multi-Generation Detection Benchmark on BDD100K (100 Epochs, 10 Classes, NVIDIA Tesla T4).

| Model | Params (M) | GFLOPs | Weights (MB) | `mAP50` (%) | `mAP50-95` (%) | Precision (%) | Recall (%) | Net + NMS = Det (ms) | Track E2E (ms / FPS) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `YOLOv10n` | `2.3` | `6.7` | `5.48` | `46.53` | `25.72` | `68.07` | `42.81` | `8.71 + 0.00 = 8.71` | `12.00` (`83.3 FPS`) |
| `YOLOv8s` | `11.2` | `28.6` | `21.47` | `53.99` | `30.40` | `74.15` | `48.67` | `8.74 + 0.91 = 9.65` | `13.83` (`72.3 FPS`) |
| `YOLO11s` | `9.4` | `21.5` | `18.28` | `53.57` | `30.22` | `74.02` | `48.36` | `9.49 + 0.93 = 10.42` | `14.08` (`71.0 FPS`) |
| **`YOLOv10s` (Selected)** | **`7.2`** | **`21.6`** | **`15.76`** | **`53.52`** | **`30.22`** | **`74.02`** | **`48.38`** | **`8.82 + 0.00 = 8.82`** | **`12.38` (`80.8 FPS`)** |

**Analysis**: `YOLOv10s` delivers nearly identical detection accuracy to `YOLOv8s` (`53.52%` vs. `53.99%` `mAP50`, `30.22%` vs. `30.40%` `mAP50-95`) and matches `YOLO11s` (`30.22%` `mAP50-95`) while reducing parameter count by **`35.7%`** (`7.2M` vs. `11.2M`), computational cost by **`24.5%`** (`21.6` vs. `28.6` GFLOPs), and total PyTorch detection latency by **`8.6%` vs. `YOLOv8s`** (`8.82 ms` vs. `9.65 ms`) and **`15.4%` vs. `YOLO11s`** (`8.82 ms` vs. `10.42 ms`) by eliminating NMS post-processing overhead (`0.00 ms`). Figures 6.1–6.4 visualize the 100-epoch training convergence, per-class Precision-Recall curves, normalized confusion matrix, and multi-generation Pareto frontier.

![YOLOv10s 100-Epoch Training Convergence](./media/fig_sub1_01_yolov10s_training.png)

*Figure 6.1: `YOLOv10s` 100-Epoch Training Convergence Curves on BDD100K (10 Classes).*

![YOLOv10s 10-Class Precision-Recall Curve](./media/fig_sub1_02_yolov10s_pr_curve.png)

*Figure 6.2: `YOLOv10s` 10-Class Precision-Recall (`BoxPR`) Curve on BDD100K Validation Split.*

![YOLOv10s Normalized Confusion Matrix](./media/fig_sub1_03_confusion_matrix.png)

*Figure 6.3: `YOLOv10s` Normalized 10-Class Confusion Matrix on BDD100K.*

![Multi-Generation YOLO Pareto Frontier](./media/fig_sub1_04_detection_pareto.png)

*Figure 6.4: Multi-Generation YOLO Detection Pareto Frontier (`mAP` vs. Inference Latency).*

Next, multi-object tracking performance was evaluated under the official **class-filtered 2-class KITTI TrackEval protocol** (`Car + Van -> Car`, `Pedestrian`, ignoring `DontCare` regions at `IoU >= 0.50`) across multi-architecture screening (`834f`), 3-seed confirmation (`seeds 17, 29, 43`), ByteTrack `track_low_thresh` sweep (`834f` TensorRT), and all **21 KITTI sequences (`8,008` frames)**.

**Table 6.2**: Subsystem 1 Class-Filtered Multi-Object Tracking, Multi-Seed & ByteTrack `track_low_thresh` Ablation (KITTI 21 Seqs / 8,008f & 834f, NVIDIA Tesla T4).

| Evaluation Regime | Configuration / Split | `MOTA` (%) | `IDF1` (%) | `HOTA` (%) | `ID_Sw` (↓) | Det Latency (ms) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Multi-Arch (`834f`, PyTorch)** | `YOLOv10s` (Pre-trained COCO zero-shot) | `43.97` | `62.42` | `47.67` | `31` | `8.82` |
| **Multi-Arch (`834f`, PyTorch)** | `YOLOv10n` (BDD100K, `seed 17`) | `51.72` | `67.03` | `54.52` | `42` | `8.71` |
| **Multi-Arch (`834f`, PyTorch)** | `YOLO11s` (BDD100K, `seed 17`) | `54.53` | `71.82` | `59.77` | `41` | `10.42` |
| **3-Seed Confirm (`834f`, $N=3$)** | `YOLOv8s` (`seeds 17, 29, 43`) | `53.02 ± 1.07` | `71.46 ± 0.81` | `59.43 ± 0.77` | `53.7 ± 2.5` | `8.76 ± 0.05`* |
| **3-Seed Confirm (`834f`, $N=3$)** | **`YOLOv10s` (`seeds 17, 29, 43`, Selected)** | **`55.09 ± 0.87`** | **`71.63 ± 0.75`** | **`59.55 ± 0.82`** | **`46.0 ± 9.9`** | **`8.86 ± 0.03`** |
| **ByteTrack Sweep (`834f`, TRT)** | `track_low_thresh = 0.10` | `49.63` | `70.29` | `57.83` | `58` | `3.46` |
| **ByteTrack Sweep (`834f`, TRT)** | `track_low_thresh = 0.20` | `49.73` | `70.22` | `57.77` | `59` | `3.46` |
| **ByteTrack Sweep (`834f`, TRT)** | **`track_low_thresh = 0.30` (Optimal)** | **`50.77`** | **`71.23`** | **`58.47`** | **`56`** | **`3.46`** |
| **Full 21 Seqs (`8,008f`, TRT)** | **`Car Only` (`30,601` GT)** | **`58.57`** | **`74.41`** | **`62.95`** | **`285`** | **`3.46`** |
| **Full 21 Seqs (`8,008f`, TRT)** | **`Official 2-Class (Car + Ped)` (`42,071` GT)** | **`53.75`** | **`70.10`** | **`58.32`** | **`493`** | **`3.46`** |

*\*Note: `8.76 ± 0.05 ms` for `YOLOv8s` reflects pure network forward prior to `+0.91 ms` NMS overhead (`9.65 ms` total). Across the 21-sequence 2-class split, the 5 VKITTI-overlap sequences achieve `58.64%` MOTA compared to `51.66%` on the 16 strictly out-of-distribution (`Strict-OOD`) sequences.*

*Analysis*: Fine-tuning on 10-class BDD100K boosts `YOLOv10s` MOTA by **`+11.12` percentage points** over COCO zero-shot (`55.09%` vs. `43.97%`), and `YOLOv10s` outperforms `YOLOv8s` across 3 independent random seeds (`+2.07%` MOTA, fewer ID switches) without NMS latency jitter. In the TensorRT ByteTrack threshold sweep (Figure 6.5), `track_low_thresh = 0.30` peaks simultaneously across `MOTA` (`50.77%`), `IDF1` (`71.23%`), `HOTA` (`58.47%`), and lowest `ID Switches` (`56`), scaling to **`58.57%` Car MOTA (`62.95%` HOTA)** across all 8,008 KITTI frames.

![ByteTrack track_low_thresh Ablation](./media/fig_sub1_05_bytetrack_ablation.png)

*Figure 6.5: ByteTrack `track_low_thresh` Ablation Across 834 KITTI Frames.*

### 1.2 Subsystem 2: Hybrid-Anchor Lane Detection and LDW

**Table 6.3**: Subsystem 2 Lane Detection Benchmark (`UFLDv2 ResNet-18` FP16 on CULane & KITTI 834 Frames).

| Benchmark / Metric | Measured Result | Reference / Target | Notes |
| :--- | :---: | :---: | :--- |
| **Pure GPU Inference Latency** | `4.70 ± 0.12 ms` (`~212.8 FPS`) | `<= 10.0 ms` | Tesla T4 FP16 standalone |
| **Peak VRAM Footprint** | `830 – 1,150 MB` | `<= 1,500 MB` | Includes ResNet-18 anchor head |
| **CULane Overall `F1-measure`** | `71.50%` (315f stratified FP16 parity) | `76.20%` `[Ref]` full-test (`34,680f`) [11] | `Normal: 90.14%`, `Crowded: 76.47%`; `Crossroad` FP count omitted on 35f subset as non-comparable |
| **Integrated Stage Latency (`v6.0`)** | `8.856 ms` (`P95 = 10.283 ms`) | `<= 10.5 ms` | Speed Gate keeps `pytorch_fp16` (`7.26 ms` vs `10.38 ms` ORT-CUDA) |
| **KITTI Straight Mean Abs Offset** | `0.12 m` | `<= 0.35 m` | Standalone 834f straight segments |
| **B-Spline + EMA Jitter Reduction** | **`71.4%`** reduction | `>= 50%` | Added CPU overhead: `+0.08 ms` |

![UFLDv2-R18 F1-Measure Across 9 CULane Scenarios](./media/fig_sub2_01_culane_scenarios.png)

*Figure 6.6: `UFLDv2 ResNet-18` F1-Measure Across 9 CULane Driving Scenarios.*

![Lane Detection Pareto Trade-Off](./media/fig_sub2_02_lane_pareto.png)

*Figure 6.7: Lane Detection Pareto Trade-Off (`F1` Accuracy vs. GPU Speed).*

### 1.3 Subsystem 3: Monocular Metric Depth and LiDAR-Calibrated TTC

**Table 6.4**: Subsystem 3 Monocular Depth & LiDAR-Calibrated TTC Benchmark (`Depth Anything V2 Metric ViT-S`, `24.8M`, Full-Resolution & Zero-Leakage 21-Sequence Regimes).

| Evaluation Scope & Resolution | Metric | Measured Result | Comparison / Significance |
| :--- | :--- | :---: | :--- |
| **KITTI Depth 1,000-Image (`518 px` short-edge)** | GPU Forward / Model-Tensor VRAM | `15.04 ms` (`P95 = 15.19 ms`) / `86.90 MB` | Excl. CUDA context (`~32x` lighter than UniDepth `2.8 GB`) |
| **KITTI Depth 1,000-Image (`518 px` short-edge)** | Uncalibrated `AbsRel` / `RMSE` / $\delta_1$ | `0.1818` / `6.98 m` / `71.21%` | $\delta_2 = 90.04\%$, $\delta_3 = 95.23\%$ |
| **Full-Res Object Pairs (`4,294` pairs, `518 px`)** | `MAE_Z` / `RMSE_Z` / `AbsRel` | **`0.671 m`** / **`1.229 m`** / **`2.35%`** | OLS $\alpha = 0.997823$, $\beta = 0.059170$ |
| **5-Fold Seq-Disjoint Huber CV (`154 x 518`, 21 Seqs)** | Near `1.5–15 m` / FCW `1.5–25 m` / Full `1.5–40 m` `MAE_Z` | **`1.210 m`** (`11.69%`) / **`2.097 m`** / `4.177 m` | `8,721` unoccluded cars (`364` tracks), $\alpha \in [0.648, 0.665]$ |
| **Zero-Leakage `5 VKITTI -> 16 Strict-OOD` (`154 x 518`)** | Near `1.5–15 m` (`1,506` pairs) / FCW `1.5–25 m` (`3,206` pairs) | **`1.439 m`** ($\delta_1 = 80.21\%$) / **`2.417 m`** ($\delta_1 = 77.35\%$) | $\alpha = 0.6434$, $\beta = -0.0897$; `1.5–40 m`: `5.136 m`; unfiltered `1–80 m` (`29,236` pairs): `7.249 m` |
| **Near-Field Closing (`518 px`, `10.22 m`) vs. Unfiltered 21-Seq (`154 x 518`, `7,266` steps)** | `MAE_vz` (Theil-Sen vs. 1D Kalman) | **`0.21` vs. `0.33 m/s`** (near) / **`3.66` vs. `3.71 m/s`** (unfiltered `1–80 m`) | Online pipeline selects `1D Adaptive Kalman` (`46.4 us/step`, zero 7-frame lag + coasting) + `TTC = 2A/(dA/dt)` |

![64-Beam LiDAR Cross-Validation of DA-V2 ViT-S](./media/fig_sub3_01_lidar_crossval.png)

*Figure 6.8: 64-Beam Velodyne LiDAR Cross-Validation of `Depth Anything V2 Metric ViT-S`.*

![Closing Velocity and 1D Adaptive Kalman TTC Accuracy](./media/fig_sub3_02_ttc_velocity.png)

*Figure 6.9: Closing Velocity and `1D Adaptive Kalman` TTC Accuracy Analysis.*

![12-Combination Depth x TTC Estimator Trade-Off Matrix](./media/fig_sub3_03_ttc_matrix.png)

*Figure 6.10: 12-Combination Depth × TTC Estimator Trade-Off Matrix.*

![Continuous ISO 15623 Collision Risk Timeline](./media/fig_sub3_04_risk_timeline.png)

*Figure 6.11: Continuous ISO 15623 Collision Risk & TTC Timeline on KITTI Tracking.*

### 1.4 Master Integrated Pipeline `v6.0`: Optimization Gates, 21-Sequence Real-Time Performance, VO, and 3D FCW

Before executing the full 21-sequence (`8,008`-frame) integrated benchmark on NVIDIA Tesla T4, each perception model was evaluated through the automated **Numerical Parity & Speed Gates**.

**Table 6.5**: Master Pipeline `v6.0` Before vs. After ONNX/TensorRT Optimization (Parity & Speed Gates on Tesla T4).

| Subsystem Model | Baseline (`PyTorch FP16`) | Accelerated Candidate | Speedup | Numerical Parity Verification | Gate Decision (`active_backends`) |
| :--- | :---: | :---: | :---: | :--- | :--- |
| **`YOLOv10s`** | `8.842 ms` | `tensorrt_fp16_mixed`: **`4.805 ms`** | **`1.84x`** | `Recall@IoU50 = 94.64%` (`>= 90%`) | **PROMOTED (`tensorrt_fp16_mixed`)** |
| **`Depth Anything V2 ViT-S`** | `23.609 ms` | `onnx_cuda`: **`7.310 ms`** | **`3.23x`** | `MAE = 0.0217 m`, `P99 = 0.1406 m`, `0 NaN` | **PROMOTED (`onnx_cuda`)** |
| **`UFLDv2 ResNet-18`** | **`7.257 ms`** | `onnx_cuda`: `10.377 ms` | `0.70x` | `mean_dx = 0.5035 px` (`<= 1.5 px`) | **KEPT `pytorch_fp16` (Speed Gate)** |

*Key Insight*: The automated Speed Gate prevented a blind "ONNX-everything" regression—because `UFLDv2-R18` uses lightweight ResNet-18 convolutions with a custom anchor grid head whose ONNX Runtime dispatch overhead exceeded PyTorch FP16 on Tesla T4, keeping `pytorch_fp16` saved **`3.12 ms/frame`**.

Running the promoted heterogeneous configuration across **100% of all 21 KITTI Tracking sequences (`8,008` continuous frames)** yielded the end-to-end latency breakdown shown in Table 6.6 and Figure 6.12.

**Table 6.6**: Master Pipeline `v6.0` Per-Stage Real-Time Latency Breakdown (21 KITTI Sequences / 8,008 Frames, NVIDIA Tesla T4).

| Pipeline Stage | Active Execution Backend | Mean Latency (ms) | `P95` Latency (ms) | Share of Sequential Sum (%) |
| :--- | :--- | :---: | :---: | :---: |
| **1. Object Detection (`Det`)** | `tensorrt_fp16_mixed` | `3.459` | `3.748` | `13.2%` |
| **2. Multi-Object Tracking (`ByT`)** | Pure-NumPy CPU (overlapped) | `0.903` | `1.484` | `3.5%` |
| **3. Monocular Metric Depth (`Dep`)** | `onnx_cuda` (`Mixed-FP16`, `154 x 518`) | `6.897` | `7.520` | `26.4%` |
| **4. 1D Kalman + Looming TTC (`TTC`)** | Pure-NumPy CPU | `0.764` | `1.561` | `2.9%` |
| **5. Lane Detection (`Lan`)** | `pytorch_fp16` | `8.856` | `10.283` | `33.9%` |
| **6. 3D Clothoid Fusion & ISO (`Fus`)** | `ClothoidDepthVOEngine v5.1` | `5.270` | `7.691` | `20.2%` |
| **End-to-End Total AI (`mean / P95`)** | **Heterogeneous Synergistic** | **`25.98 ms` (`38.50 FPS`)** | **`29.52 ms` (`<= 35.0 ms`)** | **Seq. sum `26.15 ms` (PASS)** |
| **Peak GPU VRAM Footprint** | Unified Context | **`1738.88 MB`** (`~1.70 GB`) | Target `< 2,048 MB` | **PASS** |

![Per-Stage Latency Breakdown Pipeline v6.0](./media/fig_exp_01_latency_v54.png)

*Figure 6.12: Real-Time Per-Stage Latency Breakdown & Optimization Gates Across 21 KITTI Sequences (8,008 Frames, Tesla T4).*

**21-Sequence Visual Odometry & 3D Ground-Truth FCW Verification (`8,008` Frames)**:
- **KITTI OXTS GPS/IMU Visual Odometry**: Across all `8,008` frames, object-masked KLT + depth visual odometry achieves $MAE_v = \mathbf{1.650\text{ m/s}}$ (Pearson $r = 0.862$) and yaw-rate $MAE_{\omega} = \mathbf{0.0186\text{ rad/s}}$ ($r = 0.960$), with **`97.41%` stationary lock accuracy** across `1,234` stopped frames ($MAE_v = 0.046\text{ m/s}$, $MAE_{\omega} = 0.0005\text{ rad/s}$) and minimal domain shift between the 5 VKITTI-overlap sequences (`1.628 m/s`) and 16 `Strict-OOD` sequences (`1.657 m/s`, `+0.029 m/s`).
- **3D Ground-Truth FCW & Adjacent-Lane Suppression**: Evaluated against 3D KITTI ground-truth trajectories, the Balanced (VKITTI-Calibrated) FCW Caution mode achieves **`Precision = 76.27%`**, **`Recall = 58.15%`**, **`F1 = 65.99%`**, and **`Specificity = 98.35%`** (High-Precision Live mode: `Precision = 86.94%`, `Specificity = 99.52%`; Critical mode: `Specificity = 99.94%`, `5 / 7,989` FP). Crucially, across `7,590` adjacent-lane targets ($|X| \in [1.4, 4.0]\text{ m}$, $Z \le 25\text{ m}$), `Strict Ego-Corridor Gating` suppresses **`98.73%` of adjacent-lane false FCW alarms (`2,905 -> 37`)**.
- **Canonical 834-Frame Replay Events (`0000`, `0001`, `0002`)**: Logged **`0` FCW Critical** alerts, **`24` FCW Caution** frames, **`22` LDW Warning** frames, **`441` LDW Standby** frames, **`353` Intersection Open** frames, and **`114` Narrow Corridor** frames.

### 1.5 Unified 11-Gate Temporal, Kinodynamic, and Safety Verification

To prove that high frame rates did not come at the expense of temporal instability, curve-exit lag, or geometric hallucinations, the full 834-frame output was verified by the 11-gate differential oracle (`offline_replay_benchmark.py`).

**Table 6.7**: Unified 11-Gate Differential & Clothoid Kinodynamic Verification (`offline_replay_benchmark.py`, 834 Frames).

| Gate Group | Verification Metric | Measured Value | Pass Criterion | Status |
| :--- | :--- | :---: | :---: | :---: |
| **SAFETY** | Stationary Drift (`Seq 0002`, `0002_stat_drift`) | **`0.000 px`** | `== 0.000 px` | **PASS** |
| **SAFETY** | HUD-to-State Desynchronization (`desync`) | **`0`** | `== 0` | **PASS** |
| **SAFETY** | Vulnerable Road User Draw-Over (`vru_draw_over`) | **`0`** | `== 0` | **PASS** |
| **H1** | Max Hood Anchor Drift (`H1_max_hood_drift_px`) | **`0.44 px`** | `<= 2.0 px` | **PASS** |
| **H3** | Vehicle BBox Penetrations / Physical Lane Crossings | **`0` / `0`** | `== 0 / == 0` | **PASS** |
| **H4** | False Far-Field Ego Assignments (`> 40 m`) | **`0`** | `== 0` | **PASS** |
| **H5** | Curve-Unwind Endpoint Error (`Seq 0001 f242`) | **`4.4 px`** | `<= 15.0 px` | **PASS** |
| **G1** | Max Inter-Frame Jump (`|ΔX|@18 m`) / Sign Flips | **`1.179 m` / `0`** | `<= 1.5 m / == 0` | **PASS** |
| **G2** | BEV Trajectory ADE (`Seq 0001` active / `Seq 0000`) | **`0.513 m` / `0.698 m`** | `<= 0.80 m` | **PASS** |
| **G3** | False Bending on Straight Roads (`Seq 0000/0002`) | **`3.18%` (`16/503`)** | `<= 5.0%` | **PASS** |
| **G4** | Curve-Exit Lag (`G4_c2_exit_lag_frames`) | **`0 frames`** | `== 0` | **PASS** |
| **G5 / G6** | Free-Space Coverage / Clothoid VO Mean Time | **`97.1%` / `5.571 ms`** | `>= 95% / <= 10 ms` | **PASS** |
| **MASTER** | **`UNIFIED MASTER ALL_PASS (H1–H5 + G1–G6 + SAFETY)`** | **`True`** | **`True`** | **ALL PASS** |

![Visual Verification of Clothoid Curve-Exit Unwind](./media/fig_exp_02_clothoid_curve_exit.jpg)

*Figure 6.13: Visual Verification of `ClothoidDepthVOEngine v5.1` Curve-Exit Unwind (`Seq 0001`, Frame `0242`, `G4 = 0`, `H5 = 4.4 px`).*

To quantify the individual contribution of each architectural component on identical hardware, **9 end-to-end pipeline variants** were executed back-to-back within the same NVIDIA Tesla T4 GPU session across all 834 canonical KITTI frames (Table 6.8).

**Table 6.8**: End-to-End 9-Variant On-GPU Ablation Study (834 KITTI Frames, NVIDIA Tesla T4).

| Pipeline Configuration | AI Mean (FPS) | `Fus` (ms) | `MOTA` (2-Class) | Adj. False FCW (↓) | Corridor Jitter (Mean / `P95` px) | `VL2` / Standby (frames) | Horizon Error (px) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Baseline-1` (`YOLOv10s` COCO + 2D Gating) | `20.34 ms` (`49.2`) | `0.72` | `44.26%` | `14` | `16.55` (`83.7`) | — | — |
| `Baseline-2` (`YOLOv10s` BDD100K + 2D Gating) | `20.10 ms` (`49.8`) | `0.73` | `50.77%` | `21` | `16.55` (`83.7`) | — | — |
| `Partial-3` (3D Fusion, Raw Uncalibrated Depth) | `25.38 ms` (`39.4`) | `5.33` | `50.77%` | `0` | `1.02` | `145 / 470` | — |
| **`Proposed Full` (In-Session Reference)*** | **`27.34 ms` (`36.6`)** | **`5.45`** | **`50.77%`** | **`0`** | **`1.03` (`4.0`, `-93.8%`)** | **`210 / 440`** | `0.00` |
| `w/o Clothoid Curvature` (Linear Only) | `25.04 ms` (`39.9`) | — | `50.77%` | `0` | `0.86` (Linear) | `208 / 441` | — |
| `w/o Corridor Smoother` (No Phase Filter) | `26.60 ms` (`37.6`) | — | `50.77%` | `0` | `3.03` (`11.0`, `3x` worse) | — | — |
| `w/o Virtual Lane 2 (VL2)` | `24.87 ms` (`40.2`) | — | `50.77%` | `0` | — | `0 / 560` (`+120` blind) | — |
| `Pitch +8 px` (Fixed Uncalibrated FOE) | `27.12 ms` (`36.9`) | — | `50.77%` | `0` | — | — | `8.00` |
| **`Proposed + Online Auto-FOE (+8 px)`** | **`25.36 ms` (`39.4`)** | **`5.36`** | **`50.77%`** | **`0`** | — | — | **`2.44` (`-69.5%`)** |

*\*Measured within the shared 9-variant ablation session (`25.98 ms / 38.50 FPS` in the standalone 21-sequence `8,008`-frame benchmark, Table 6.6).*

### 1.6 Failure Cases and Edge-Scenario Analysis

Honest qualitative inspection of sequential transitions across the 834 KITTI frames identified four residual edge cases:
1. **Severe Near-Field Occlusion**: When a large adjacent vehicle completely occludes a lane marking or a pedestrian stepping out from behind a parked van, monocular vision cannot observe hidden geometry until re-emergence (mitigated partially by `StandaloneByteTracker`'s 30-frame `track_buffer` and `VL2` curb fallback).
2. **Distant Small Objects (`< 32 x 32 px`)**: Beyond `55–60 m`, pedestrians and distant sedans occupy very few pixels at `640 x 640` input resolution, increasing bounding-box jitter and metric depth noise (mitigated by `H4` far-field gating `> 40 m` and `20%` ROI inset).
3. **Unstructured Wide Intersections (`353` frames)**: In wide multi-way intersections with zero painted markings and sparse side curbs, `LDW` must deliberately drop into `Standby` (`441` frames total) rather than hallucinating fake lane boundaries.
4. **High-Contrast Solar Glare / Deep Tree Shadows**: Sudden exposure shifts in urban tree-lined avenues (`Seq 0000`) momentarily degrade `UFLDv2` confidence, which the `B-Spline + EMA` temporal smoother absorbs unless occlusion exceeds `0.5 s`.

![Qualitative Failure Cases Gallery](./media/fig_exp_03_failure_gallery.jpg)

*Figure 6.14: Qualitative Edge-Case Gallery from Tesla T4 Replay: (a) Near-Field Occlusion & Narrow Corridor, (b) High-Contrast Shadows & Dappled Lighting, and (c) Unmarked Intersection & Distant Small Objects (`< 32 x 32 px`).*

## 2. Discussion

### 2.1 Answering the Research Questions (RQ1–RQ4)

- **RQ1 (Real-Time Budget & VRAM)**: **Achieved.** Across all 21 KITTI Tracking sequences (`8,008` frames), the decoupled `1 -> 3 -> 2 -> 4` architecture with automated Parity/Speed-gated ONNX/TensorRT routing achieved **`25.98 ms`** mean (**`38.50 FPS`**), **`29.52 ms`** `P95` (`<= 35.0 ms`), and **`1738.88 MB`** Peak VRAM (`< 2.0 GB`) on Tesla T4—disproving the assumption that three independent SOTA models cannot co-exist within a single `35 ms` / `2 GB` edge budget.
- **RQ2 (Monocular Scale & TTC Precision)**: **Achieved.** At native `518 px` short-edge resolution (`4,294` LiDAR pairs), OLS calibration achieved **`MAE_Z = 0.671 m`** (`AbsRel = 2.35%`) and near-field velocity error of `0.21–0.33 m/s`. Under compressed `154 x 518` real-time inference (`6.90 ms`), zero-leakage `5 VKITTI -> 16 Strict-OOD` Huber calibration achieved **`MAE_Z = 1.439 m`** (`1.5–15 m`) and **`2.417 m`** (`1.5–25 m`), enabling `76.27%`–`86.94%` FCW Precision and **`98.73%` adjacent-lane false-alarm suppression**.
- **RQ3 (Single-Lane / Curve Temporal Stability)**: **Achieved.** `ClothoidDepthVOEngine v5.1` achieved strong OXTS GPS/IMU correlation ($r_{\omega} = 0.960$, `97.41%` stationary lock), reduced corridor jitter by **`93.8%`** (`16.55 -> 1.03 px`), eliminated stationary drift (`0.000 px`), curve-exit lag (`0 frames`), sign-flips (`0`), and VRU draw-over (`0`), and reduced `+8 px` pitch-induced horizon error by **`69.5%`** via `Online Auto-FOE`.
- **RQ4 (Cross-Platform Edge Portability)**: **Achieved.** `adas_app v1.0.0` removes `PyTorch` and `scipy` runtime requirements on Windows consumer targets via ONNX Runtime (`DirectML`/`CUDA`/`TensorRT`) and pure-NumPy ByteTrack, verified by `28/28` automated tests and CI.

### 2.2 Trade-Offs and Scope Transparency

- **Resolution vs. Far-Field Depth Accuracy (`518 px` vs. `154 x 518`)**: Compressing panoramic KITTI frames to `154 x 518` cuts `Depth Anything V2` latency to `6.90 ms` (`3.23x` speedup) while maintaining `1.44 m` near-field OOD accuracy where emergency FCW operates (`Z <= 15 m`), at the expected trade-off of higher metric variance beyond `25–40 m` (`5.14 m` on `1.5–40 m`; `7.25 m` unfiltered `1–80 m` including heavy occlusions).
- **Cloud Tesla T4 vs. Physical Jetson Orin Nano Field Telemetry**: While `adas_app/deploy/` (`setup_jetson.sh`, `jetson_max_perf.sh`, `kltn-adas.service`, `nvarguscamerasrc` GStreamer pipeline, and `jetson-bundle` tarball) is fully implemented and verified within the `< 2.0 GB` VRAM envelope, physical on-road Jetson Orin Nano FPS logs have not yet been captured on a live test vehicle and are explicitly scoped as the immediate next validation step.
- **Technical Acceptance vs. Human Driver UAT**: All `12` technical Application Acceptance Gates (`Table 5.3`) and `28/28 pytest` checks pass; formal human-subject User Acceptance Testing (SUS / CSAT driver surveys) remains future work requiring institutional driving-simulator or closed-track approval.

## 3. Recommendations

1. **Adopt Automated Parity & Speed Gates in Multi-Model Edge Pipelines**: Never assume a single compiler (`ONNX` or `TensorRT`) is universally faster for every backbone; per-model gating saved `3.12 ms/frame` on `UFLDv2-R18` without sacrificing numerical accuracy.
2. **Enforce Temporal & Kinodynamic Oracles Beyond Frame-Wise Averages**: Frame-averaged metrics (`ADE`, `mAP`) mask catastrophic safety bugs such as curve-exit lag, stationary drift, and sign-flips. Incorporating automated multi-gate temporal checks (`G1–G6`, `H1–H5`) early in development prevents regressions.
3. **Prioritize Zero-Queue-Lag (`maxsize = 1`) Threading for Real-Time Safety UIs**: Decoupling capture, inference, rendering, and disk I/O ensures that transient disk or GUI stalls never introduce stale collision warnings.

## 4. Personal Reflection

Executing `FA26AI50` taught our team that transitioning deep learning models from academic notebooks into a deterministic safety-critical application requires as much systems engineering discipline as model accuracy tuning. Early iterations suffered from hidden temporal bugs—such as clothoid corridor tail-wagging during curve exits and `FP16` `NaN` overflows in Vision Transformer normalization layers—that only surfaced when we built strict sequential visual inspection and the 11-gate differential oracle. Standardizing on immutable data contracts (`FrameRecord v1.0.0`), automated CI verification, and strict zero-mock scientific integrity transformed three independent research modules into a cohesive, maintainable ADAS platform.

<!-- pagebreak -->

# VII. Conclusion

## 1. Summary of Findings

This capstone project (`FA26AI50`) successfully designed, validated, and packaged an **Only-Vision Real-Time ADAS** capable of simultaneous 10-class obstacle detection and tracking, hybrid-anchor lane detection, calibrated monocular metric depth estimation, and ISO 15623 / 17361 threshold-aligned FCW/LDW alerting from a single monocular RGB camera. Through the **Decoupled Synergistic Modular Architecture (`1 -> 3 -> 2 -> 4`, `synergistic_v3`)**, automated ONNX/TensorRT Parity and Speed Gates, and the `ClothoidDepthVOEngine v5.1` 3D fusion core, the complete system achieved **`25.98 ms`** mean AI latency (**`38.50 FPS`**), **`29.52 ms`** `P95` latency (`<= 35.0 ms`), **`1738.88 MB`** Peak VRAM (`< 2.0 GB`), **`58.57%`** Car MOTA (`62.95%` HOTA), **`0.671 m`** full-resolution / **`1.44 m`** zero-leakage OOD near-field depth `MAE`, **`98.73%`** adjacent-lane false FCW suppression across **100% of all 21 KITTI Tracking sequences (`8,008` frames)**, and **`11/11` `UNIFIED MASTER ALL_PASS`** across the canonical 834-frame differential oracle.

## 2. Contributions and Reflections on the Project

1. **Decoupled Synergistic ADAS Architecture**: Demonstrated quantitatively that orchestrating specialized single-task models (`YOLOv10s`, `UFLDv2-R18`, `Depth Anything V2 Metric ViT-S`) eliminates multi-task gradient conflicts while meeting strict `< 35 ms` and `< 2.0 GB` VRAM budgets.
2. **3D Kinodynamic Fusion (`ClothoidDepthVOEngine v5.1`)**: Introduced object-masked 3D depth road geometry, Virtual Lane 2 (`VL2`) curb synthesis, online `Auto-FOE` horizon calibration, and 11-gate temporal verification eliminating stationary drift (`0.000 px`) and curve-exit lag (`0 frames`).
3. **Production Cross-Platform Edge Software (`adas_app v1.0.0`)**: Delivered a self-contained PySide6 desktop and embedded application with 5-thread zero-queue-lag execution, pure-NumPy ByteTrack, Dark Automotive Desktop/Cockpit UI (EN/VI), blackbox `SHA-256` recording, 3-target release packaging (`win-dml`, `win-rtx`, `jetson-bundle`), and automated CI (`28/28 pytest` + `audit_adas_rules.py`).

## 3. Limitations and Future Work

1. **Physical On-Road NVIDIA Jetson Orin Nano Benchmark**: Deploy the packaged `jetson-bundle` onto a physical Jetson Orin Nano (`JetPack 6`) mounted in a test vehicle to log real-world MIPI CSI-2 end-to-end FPS, thermal throttling behavior, and vibration resilience.
2. **Adverse Weather and Nighttime Domain Adaptation**: Extend training and calibration beyond daytime KITTI/BDD100K conditions to heavy rain, nighttime headlight glare, and tropical Southeast Asian mixed-traffic (high-density motorcycles) using domain-adapted datasets.
3. **INT8 Quantization (PTQ / QAT)**: Apply TensorRT `INT8` calibration to `YOLOv10s` and `Depth Anything V2` to push Jetson Orin Nano throughput beyond `45 FPS` while preserving strict numerical parity (`Depth MAE <= 0.04 m`).
4. **Formal Human-Driver UAT**: Conduct structured closed-track or driving-simulator User Acceptance Testing (SUS / CSAT) with licensed drivers to refine audio-visual alert ergonomics and minimize driver alert fatigue.

<!-- pagebreak -->

# VIII. References

[1] International Organization for Standardization, *Intelligent transport systems — Forward vehicle collision warning systems — Performance requirements and test procedures*, ISO Standard 15623:2013, Geneva, Switzerland, 2013.

[2] International Organization for Standardization, *Intelligent transport systems — Lane departure warning systems — Performance requirements and test procedures*, ISO Standard 17361:2017, Geneva, Switzerland, 2017.

[3] H. Hirschmüller, "Stereo Processing by Semiglobal Matching and Mutual Information," *IEEE Transactions on Pattern Analysis and Machine Intelligence (TPAMI)*, vol. 30, no. 2, pp. 328–341, Feb. 2008.

[4] X. Pan, J. Shi, P. Luo, X. Wang, and X. Tang, "Spatial As Deep: Spatial CNN for Traffic Scene Understanding," in *Proc. AAAI Conference on Artificial Intelligence (AAAI)*, New Orleans, LA, USA, 2018, pp. 7276–7283.

[5] Z. Qin, H. Wang, and X. Li, "Ultra Fast Structure-Aware Deep Lane Detection," in *Proc. European Conference on Computer Vision (ECCV)*, Glasgow, UK, 2020, pp. 276–291.

[6] L. Tabelini, R. Berriel, T. M. Paixão, C. Badue, A. F. De Souza, and T. Oliveira-Santos, "Keep Your Eyes on the Lane: Real-Time Attention-Guided Lane Detection," in *Proc. IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)*, Nashville, TN, USA, 2021, pp. 294–302.

[7] D. Wu, M.-W. Liao, W.-T. Zhang, X.-G. Wang, X. Bai, W.-Q. Cheng, and W.-Y. Liu, "YOLOP: You Only Look Once for Panoptic Driving Perception," *Machine Intelligence Research*, vol. 19, no. 6, pp. 550–562, Dec. 2022.

[8] D. Vu, B. Ngo, and H. Phan, "HybridNets: End-to-End Perception Network," *arXiv preprint arXiv:2203.09035*, Mar. 2022.

[9] C. Han, Q. Zhao, S. Zhang, Y. Chen, Z. Zhang, and J. Yuan, "YOLOPv2: Better, Faster, Stronger for Panoptic Driving Perception," *arXiv preprint arXiv:2208.11434*, Aug. 2022.

[10] A. Wang, H. Chen, L. Liu, K. Chen, Z. Lin, J. Han, and G. Ding, "YOLOv10: Real-Time End-to-End Object Detection," in *Advances in Neural Information Processing Systems (NeurIPS)*, Vancouver, Canada, 2024.

[11] Z. Qin, P. Zhang, and X. Li, "Ultra Fast Deep Lane Detection with Hybrid Anchor Driven Ordinal Classification," *IEEE Transactions on Pattern Analysis and Machine Intelligence (TPAMI)*, vol. 46, no. 5, pp. 2555–2567, May 2024 (Early Access 2022).

[12] L. Yang, B. Kang, Z. Huang, Z. Zhao, X. Xu, J. Feng, and H. Zhao, "Depth Anything V2," in *Advances in Neural Information Processing Systems (NeurIPS)*, Vancouver, Canada, 2024.

[13] L. Piccinelli, Y.-H. Yang, C. Sakaridis, M. Segu, S. Li, L. Van Gool, and F. Yu, "UniDepth: Universal Monocular Metric Depth Estimation," in *Proc. IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)*, Seattle, WA, USA, 2024, pp. 10106–10116.

[14] M. Hu, W. Yin, C. Zhang, Z. Cai, X. Long, H. Chen, K. Wang, G. Yu, C. Shen, and S. Shen, "Metric3D v2: A Versatile Monocular Geometric Foundation Model for Zero-Shot Metric Depth and Surface Normal Estimation," *IEEE Transactions on Pattern Analysis and Machine Intelligence (TPAMI)*, vol. 46, no. 12, pp. 10579–10596, Dec. 2024.

[15] Y. Zhang et al., "ByteTrack: Multi-Object Tracking by Associating Every Detection Box," in *Proc. European Conference on Computer Vision (ECCV)*, Tel Aviv, Israel, 2022, pp. 1–21.

[16] N. Aharon, R. Orfaig, and B.-Z. Bobrovsky, "BoT-SORT: Robust Associations Multi-Pedestrian Tracking," *arXiv preprint arXiv:2206.14651*, Jun. 2022.

[17] T. Zheng, H. Fang, Y. Zhang, W. Tang, Z. Yang, H. Liu, and D. Cai, "RESA: Recurrent Feature-Shift Aggregator for Lane Detection," in *Proc. AAAI Conference on Artificial Intelligence (AAAI)*, Virtual, 2021, pp. 3547–3554.

[18] T. Zheng et al., "CLRNet: Cross Layer Refinement Network for Lane Detection," in *Proc. IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)*, New Orleans, LA, USA, 2022, pp. 856–865.

[19] M. Vajgl, P. Hurtik, and T. Nejezchleba, "Dist-YOLO: Fast Object Detection with Distance Estimation," *Applied Sciences*, vol. 12, no. 3, p. 1354, Jan. 2022.

[20] M. Z. Shahzad, M. A. Hanif, and M. Shafique, "DECADE: Towards Designing Efficient-yet-Accurate Distance Estimation Modules for Collision Avoidance in Mobile Advanced Driver Assistance Systems," in *Proc. IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS)*, Piscataway, NJ, USA: IEEE, 2024, pp. 334–340.

[21] F. Yu et al., "BDD100K: A Diverse Driving Dataset for Heterogeneous Multitask Learning," in *Proc. IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)*, Seattle, WA, USA, 2020, pp. 2636–2645.

[22] A. Geiger, P. Lenz, and R. Urtasun, "Are We Ready for Autonomous Driving? The KITTI Vision Benchmark Suite," in *Proc. IEEE Conference on Computer Vision and Pattern Recognition (CVPR)*, Providence, RI, USA, 2012, pp. 3354–3361.

<!-- pagebreak -->

# IX. Appendices

## Appendix A: Register of Executed Experiments and Cryptographic Provenance

To enforce strict reproducibility and zero-mock scientific integrity across all milestones, every primary model checkpoint and benchmark run is logged with its exact artifact identifier and `SHA-256` fingerprint.

**Table A.1**: Register of Executed Benchmark Runs and Cryptographic Provenance (`SHA-256`).

| Artifact / Benchmark Run | Identifier / Filename | Size / Scope | Cryptographic Hash (`SHA-256` Prefix) / Outcome |
| :--- | :--- | :---: | :--- |
| **Subsystem 1 Detector** | `yolov10s best.pt` (BDD100K 100 ep, 3 seeds) | `15.76 MB` | `ec10d544...` (`mAP50 = 53.52%`, `3-seed MOTA = 55.09 ± 0.87%`) |
| **Subsystem 2 Lane Model** | `culane_res18.pth` (`UFLDv2-R18`) | `787.03 MB` | `95661637...` (`4.70 ms` pure GPU, `71.50%` stratified / `76.20%` `[Ref]`) |
| **Subsystem 3 Metric Depth** | `depth_anything_v2_metric_vkitti_vits.pth` | `94.63 MB` | `9203e538...` (`0.671 m` full-res / `1.439 m` zero-leakage OOD near) |
| **Master Pipeline `v6.0` (Full 21-Seq)** | `q2_scientific_benchmark_report.json` | `8,008` KITTI frames (`21` seqs) | `mean = 25.98 ms` (`38.50 FPS`), `P95 = 29.52 ms`, `VRAM = 1738.88 MB`, `98.73%` Adj. Supp. |
| **9-Variant Ablation & `v5.4` Replay** | `master_case_4_20261129T073527Z` | `834` KITTI frames (`9` variants) | `Proposed Full = 27.34 ms` in-session, `-93.8%` jitter, `-69.5%` Auto-FOE error |
| **11-Gate Kinodynamic Oracle** | `offline_replay_benchmark.py` | `834` KITTI frames | `UNIFIED MASTER ALL_PASS = True` (`H1–H5`, `G1–G6`, `SAFETY`) |
| **UI Replay Videos (Level 2)** | `render_ui_replay_video.py` | `834` frames (`Desktop` & `Cockpit`) | Verified offscreen PySide6 MP4 renders (`EN`, `--no-vl2`) |
| **CI & Automated Test Suite** | `.github/workflows/ci.yml` | `28` `pytest` cases + `audit_adas_rules.py` | `28/28 PASSED`, audit exit code `0` (`PASS`) |

## Appendix B: `FrameRecord Contract v1.0.0` Schema & 6-Block YAML Configuration

Every frame produced by `PerceptionWorkerThread` conforms to the immutable `FrameRecord v1.0.0` JSON contract stored inside blackbox recordings (`frames.jsonl`) and consumed by `offline_replay_benchmark.py`:

```json
{
  "schema_version": "1.0.0",
  "run_id": "master_v60_21seq_benchmark",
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

The runtime configuration file (`adas_config.yaml`) is organized into **6 atomic blocks**:

1. `input_source`: Camera/video/folder path, target FPS, reconnect interval, and GStreamer CSI toggle.
2. `inference`: Backend routing priority (`auto`, `tensorrt`, `cuda`, `directml`, `cpu`), model paths, and `Warmup x10` toggle.
3. `calibration`: Camera focal length ($f_x, f_y$), mounting height, pitch, `horizon_y`, `hood_y`, and `auto_foe_enabled`.
4. `safety`: Clamped ISO 15623 (`fcw_ttc_critical_s`, `fcw_ttc_caution_s`) and ISO 17361 (`ldw_offset_thresh_m`, `ldw_persist_time_s`) bounds.
5. `hud`: Active preset (`Minimal`, `Standard`, `Debug`), language (`en` / `vi`), and independent `[EGO]`, `[OUT]`, `L1/L2`, `VL2`, and label toggles.
6. `recording_audio`: Audio mute/volume, cooldowns, blackbox output directory, and headless MJPEG port (`8080`).

## Appendix C: Known Scope Boundaries and Discrepancy Notes

In strict adherence to academic honesty:
1. **Two-Regime Resolution & Calibration (`518 px` Standalone vs. `154 x 518` Real-Time Pipeline)**: Standalone full-resolution (`518 px` short-edge) evaluation yields `MAE_Z = 0.671 m` (`15.04 ms`), whereas the real-time integrated pipeline resizes panoramic KITTI inputs to `154 x 518` (`6.90 ms` ORT-CUDA) with zero-leakage Huber calibration (`Fit 5 VKITTI -> Test 16 Strict-OOD`), yielding `1.439 m` near-field (`1.5–15 m`) and `2.417 m` FCW-zone (`1.5–25 m`) `MAE`. Both regimes are reported transparently in Table 6.4.
2. **Jetson Orin Nano Physical Board Logs**: While the Jetson deployment toolchain (`setup_jetson.sh`, `jetson_max_perf.sh`, `kltn-adas.service`, GStreamer `nvarguscamerasrc`, and `jetson-bundle`) is fully implemented and the peak VRAM footprint (`1738.88 MB`) fits comfortably within the 8 GB unified memory budget, live on-vehicle Jetson FPS benchmarks remain pending hardware mounting.
3. **Human-Driver UAT Scope**: System readiness is verified via 12 technical Application Acceptance Gates (`Table 5.3`), 11 kinodynamic/safety gates (`Table 6.7`), and `28/28` automated `pytest` cases; formal human-subject SUS/CSAT driver usability surveys are deferred to post-capstone evaluation.

## Appendix D: Reproducibility and Build Instructions

All verification, testing, and packaging steps can be reproduced directly from the repository root `/KLTN-ADAS/`:

```powershell
# 1. Install lightweight dev/test dependencies
pip install -r requirements.txt

# 2. Run static scientific integrity audit (must exit 0 — PASS)
python scripts/audit_adas_rules.py

# 3. Run full automated unit & integration test suite (28/28 tests)
python -m pytest adas_app/tests/ -v

# 4. Run 11-gate differential & kinodynamic oracle on Pipeline_test_v5.4 replay
python scripts/offline_replay_benchmark.py

# 5. Build cross-platform release bundles (Windows DirectML, Windows RTX, Jetson)
python adas_app/deploy/package_release.py --target win-dml
python adas_app/deploy/package_release.py --target win-rtx
python adas_app/deploy/package_release.py --target jetson-bundle
```
