# Cover Letter — Journal of Real-Time Image Processing (Springer)

**Date:** December 5, 2026

**To:**  
The Editor-in-Chief  
*Journal of Real-Time Image Processing* (Springer Nature)

**Subject:** Manuscript Submission — *MonoClothoid-ADAS: Decoupled Monocular Perception and 3D Clothoid Fusion for Collision and Lane Warning*

---

Dear Editor-in-Chief,

I am pleased to submit my original research manuscript entitled **"MonoClothoid-ADAS: Decoupled Monocular Perception and 3D Clothoid Fusion for Collision and Lane Warning"** for consideration for publication as an Original Research Paper in the *Journal of Real-Time Image Processing*.

Real-time camera-only Advanced Driver Assistance Systems (ADAS) face a persistent architectural trade-off under strict automotive latency (≤ 35.0 ms, ≥ 30 FPS) and edge memory (< 2.0 GB VRAM) budgets. Single-encoder panoptic driving networks achieve high 2D throughput but omit metric depth and vulnerable road user (pedestrian) categories required for Forward Collision Warning (FCW), while flat 2D drivable-area masks frequently trigger false collision alarms on adjacent-lane vehicles along urban curves. Conversely, general-purpose monocular metric depth transformers exceed embedded latency and memory limits.

This manuscript addresses this real-time vision and systems-engineering gap through **MonoClothoid-ADAS**, a decoupled four-stage monocular perception-to-safety architecture (Stage 1 → 3 → 2 → 4) evaluated across all 21 official KITTI Tracking sequences (8,008 continuous frames) on an inference-class NVIDIA Tesla T4 GPU (70 W TDP). This work aligns closely with the scope of *Journal of Real-Time Image Processing* for three primary reasons:

1. **Automated Runtime Optimization via Numerical Parity and Speed Gates:** Rather than relying on unoptimized PyTorch execution or blind graph conversion, I introduce deterministic Mixed-FP16 ONNX/TensorRT Parity and Speed Gates paired with asynchronous CPU–GPU execution overlap. These gates promote TensorRT FP16 for NMS-free YOLOv10s (1.84× speedup) and ORT-CUDA Mixed-FP16 for Depth Anything V2 ViT-S (3.23× speedup) while automatically retaining PyTorch FP16 for lightweight hybrid-anchor UFLDv2-ResNet18 when runtime graph dispatch degrades latency (saving 3.12 ms/frame). End-to-end AI execution achieves **25.98 ms mean latency (38.50 FPS; P95 = 29.52 ms)** within **1.70 GB peak VRAM**.
2. **Real-Time 3D Clothoid Corridor Fusion and Zero-Leakage Metric Calibration:** The fusion engine couples object-masked KLT visual odometry, four-state steering phase smoothing, depth-derived virtual right curb synthesis, and online Huber Focus-of-Expansion pitch calibration in < 5.3 ms/frame without CAN-bus inputs, achieving 0.0186 rad/s yaw-rate MAE (r = 0.960) against KITTI OXTS telemetry, 1.44 m unseen near-field depth MAE across 16 out-of-domain sequences, and **98.73% adjacent-lane false-FCW suppression** (2,905 → 37).
3. **Fair Same-GPU Comparative Evaluation:** Benchmarked on the exact same Tesla T4 GPU across all 8,008 KITTI frames against official panoptic driving baselines (YOLOPv2, HybridNets, and YOLOPX) augmented with identical ByteTrack, metric depth, and Kalman TTC modules, **MonoClothoid-ADAS** improves 3D ground-truth FCW F1 by **3.25×–3.77×** (65.99%), reduces false critical emergency brake triggers by **12.7×–22.3×**, improves single-class Car MOTA by **+8.71%–+22.98%** and 2-class MOTA by **+17.48%–+27.87%**, and recovers **55.08% pedestrian recall** (compared with 0.00% for single-class panoptic baselines), while transparently analyzing VRAM and latency Pareto trade-offs.

I confirm that this manuscript is original, has not been published previously, and is not currently under consideration for publication elsewhere. I have reviewed and approved the final manuscript as sole author, and I declare no competing financial or non-financial interests. All quantitative tables and figures are derived from reproducible empirical benchmark logs; the datasets, evaluation scripts, and raw per-frame results generated during this study are available from the corresponding author upon reasonable request.

Thank you for your time and consideration. I look forward to the opportunity to contribute to the *Journal of Real-Time Image Processing*.

Sincerely,

**Minh-Triet Nguyen** *(Corresponding Author)*  
AiTA Lab, Department of Artificial Intelligence  
FPT University, Ho Chi Minh City, Vietnam  
E-mail: minhtriet.gect@gmail.com
