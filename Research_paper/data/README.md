# Empirical Reproducibility Dataset (`MonoClothoid-ADAS`)

This directory contains 100% machine-verifiable empirical telemetry, per-frame execution logs, multi-seed statistical evaluations, LiDAR cross-validation pairs, and same-GPU system-level baseline benchmarks backing all tables (`Tables 1–10`) and quantitative figures (`Figures 1–9`) in the manuscript.

All personal environment paths have been anonymized (`<DATASET_ROOT>/...`) for double-blind peer review while preserving exact cryptographic `SHA-256` model weight digests and empirical measurements.

---

## File-to-Manuscript Traceability Matrix

| File Name | Scope / Sample Size | Backed Tables & Figures | Description |
| :--- | :--- | :--- | :--- |
| `confirmation_multi_generation_report.csv` | BDD100K 10-class (`100` epochs, seed `17`) | **Table 1**, **Fig. 2** | Multi-generation detector training & validation metrics (`YOLOv10n`, `YOLOv8s`, `YOLO11s`, `YOLOv10s`). |
| `kitti_tracking_benchmark_report.csv` | KITTI Tracking (`834` frames, `0000–0002`) | **Table 1**, **Table 2**, **Fig. 2** | Standalone detector/NMS latency, VRAM, and 2-class (`Car`+`Pedestrian`) MOT benchmarks on NVIDIA Tesla T4. |
| `multiseed_mot_benchmark_t4.json` | 3 Seeds (`17, 29, 43`), `834` frames | **Table 2** (Sec. 5.1) | Per-seed and `Mean ± SD` multi-seed confirmation runs on NVIDIA Tesla T4. |
| `ablation_study.csv` | ByteTrack `track_low_thresh` (`0.1, 0.2, 0.3`) | **Table 2**, **Fig. 3** | Controlled secondary association threshold sensitivity sweep on KITTI 2-class MOT. |
| `culane_9scenarios_verified.csv` | CULane (`9` scenarios) | **Table 3**, **Fig. 4** | Per-scenario lane `F1` comparison separating `[Ref]` literature baselines from `[Measured T4]` FP16 parity check. |
| `screening_measured_culane.csv` | Tesla T4 FP16 & CPU OpenCV | **Table 3** (Sec. 5.2) | Hardware-benchmarked standalone lane inference throughput and peak VRAM. |
| `screening_literature_references.csv` | Published CULane baselines | **Table 3**, **Fig. 4** | Literature reference metrics (`SCNN`, `RESA`, `LaneATT`, `CLRNet`) with explicit `[Ref]` attribution. |
| `kitti_depth_ttc_quantitative_benchmark.csv` | `4,294` 64-beam Velodyne LiDAR pairs | **Table 4**, **Fig. 5**, **Fig. 6(b)** | Synchronized object-level LiDAR range `Z_GT`, raw/calibrated monocular depth, closing speed, and TTC trajectories. |
| `kitti_depth_ttc_quantitative_benchmark.json` | `4,294` LiDAR pairs summary | **Table 4**, **Fig. 5** | Aggregate full-resolution LiDAR OLS calibration summary (`MAE`, `RMSE`, `AbsRel`, `delta < 1.25`). |
| `ttc_12_matrix_benchmark.csv` | `3` depth configs × `4` range-rate filters | **Fig. 6(a)** (Sec. 5.3) | Near-field closing-velocity MAE (`10.22 m`) across finite difference, OLS, 1D Adaptive Kalman, and 7-frame Theil-Sen. |
| `run_manifest_monoclothoid.json` | `21` KITTI sequences (`8,008` frames) | **Table 5**, **Fig. 1**, **Fig. 7(a)** | Mixed-FP16 ONNX/TensorRT Numerical Parity & Speed Gate telemetry, peak VRAM (`1,738.88 MB`), and `SHA-256` weight provenance. |
| `summary_metrics_case_4.json` | `21` KITTI sequences (`8,008` frames) | **Table 6**, **Fig. 1**, **Fig. 7(b)** | Aggregate 6-stage Mean, P95, and Max execution latency (`25.98 ms` Mean, `38.50 FPS`, `29.52 ms` P95) and safety event counts. |
| `per_frame_latency_case_4.csv` | `8,008` rows (`21/21` KITTI sequences) | **Table 6**, **Fig. 7(b)** | Frame-by-frame 6-stage execution timings (`det`, `byt`, `dep`, `ttc`, `lan`, `fus`, `total_ai_ms`), FCW risk, and LDW state. |
| `q2_scientific_benchmark_report.json` | `21` sequences (`8,008` frames) + `9` GPU ablations | **Tables 2, 4, 7, 8** | Master audit archive: class-filtered MOT, 5-fold Huber CV & zero-leakage `VKITTI -> Strict-OOD` depth transfer, OXTS visual odometry validation, 3D GT FCW, and 9-variant on-GPU ablation. |
| `unified_11gate_verification_report.json` | `834` continuous frames (`0000–0002`) | **Table 9**, **Fig. 8** | Deterministic 11-gate differential temporal, kinodynamic BEV LiDAR ADE, curve-exit lag, and VRU safety verification report. |
| `baseline_comparison_t4_report.json` | `21` sequences (`8,008` frames), Tesla T4 | **Table 10**, **Fig. 9** | Same-GPU system-level benchmark of `YOLOPv2`, `HybridNets`, and `YOLOPX` (*Pattern Recognition* 2024) under Scenario A (Native 2D) and Scenario B (`+ ByteTrack + DA-V2 + 2D Drivable Gating`) vs. `MonoClothoid-ADAS`. |
| `baseline_comparison_per_frame.csv` | `48,048` rows (`6` configs × `8,008` frames) | **Table 10**, **Fig. 9** | Per-frame latency breakdown (`preprocess`, `forward`, `postprocess`, `depth`, `track_ttc`, `total_ms`) across all 6 baseline configurations on Tesla T4. |
| `run_manifest_baselines_t4.json` | Tesla T4 environment & `SHA-256` weights | **Table 10** (Sec. 5.8) | Hardware environment (`Tesla T4`, `PyTorch 2.11`, `ORT 1.32`) and official checkpoint `SHA-256` digests for the panoptic baseline suite. |
| `system_sota_references.csv` | Heavy ViT metric-depth pipelines `[Ref]` | **Table 10**, **Fig. 9** | Published reference latency/VRAM figures for heavy ViT-Large metric depth pipelines (`UniDepth`, `Metric3D v2`). |
