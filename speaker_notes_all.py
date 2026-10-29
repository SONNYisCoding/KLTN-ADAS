# speaker_notes_all.py
# Speaker Notes dictionary for all 28 slides of Review 2 (English)

SPEAKER_NOTES_JS = """
    // Speaker Notes Data Dictionary for all 28 slides
    const speakerNotes = {
      1: `
        <h4>Slide 01: Capstone Defense Review 2 — Title Cover</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ PRESENTATION SCRIPT:</div>
          <p>Distinguished Evaluation Council, welcome to our Review 2 Capstone Defense for Project FA26AI50: "Real-Time Vision-Based Lane Detection, Object Detection, and Collision Warning System for Driver Assistance" under the supervision of Lecturer Nguyen Xuan Huy and Lecturer Nguyen Quoc Trung.</p>
          <p>In this second review milestone, we report our end-to-end multi-task perception pipeline running concurrently on a single monocular camera, validating pure GPU inference latency and physical collision warnings across 834 real driving frames.</p>
        </div>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--amber-warn);">🔬 TECHNICAL HIGHLIGHTS:</div>
          <ul>
            <li><strong>Project Identity</strong>: Project FA26AI50, Group GFA26AI09. 3 technical sub-tracks: Lane (Quan), Detection & Tracking (Triet), Depth & TTC (Khang).</li>
            <li><strong>Economic Objective</strong>: Replace prohibitive $5,000-$10,000 multi-sensor LiDAR/Radar setups with an edge AI monocular system targeting total hardware BOM < $800.</li>
          </ul>
        </div>
      `,

      2: `
        <h4>Slide 02: Team Structure & Technical Work Allocation</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ PRESENTATION SCRIPT:</div>
          <p>To ensure academic depth and complete reproducibility, our workload is partitioned into three independent yet harmonized perception tracks:</p>
          <ul>
            <li><strong>Nguyen Tran Minh Quan (Leader)</strong>: Lane Perception Track — UFLDv2 ResNet-18, CULane benchmark, and master pipeline coordination via FrameRecord v1.0.</li>
            <li><strong>Nguyen Minh Triet</strong>: Object Detection & Tracking Track — NMS-free YOLOv10s, 10-class BDD100K data engineering, and multi-object ByteTrack.</li>
            <li><strong>Do Khang</strong>: Monocular Metric Depth & Collision Track — Depth Anything V2 ViT-S, LiDAR 64-beam calibration, and Theil-Sen Time-to-Collision (TTC) derivation.</li>
          </ul>
        </div>
      `,

      3: `
        <h4>Slide 03: Problem Statement & AI Pipeline Flow</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ PRESENTATION SCRIPT:</div>
          <p>Automotive mmWave radars suffer from phantom braking triggered by metal manhole covers and bridge expansion joints due to poor vertical angular resolution. Our vision-centric pipeline leverages rich visual semantics from a single RGB camera to discriminate drivable road surfaces from real collision threats while sustaining strict real-time throughput ≥ 30 FPS.</p>
        </div>
      `,

      4: `
        <h4>Slide 04: Research Questions & Academic Gaps</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ PRESENTATION SCRIPT:</div>
          <p>We address one central research question: How to concurrently integrate lane detection, multi-object tracking, and metric depth on a single RGB camera stream, sustaining high accuracy and real-time throughput ≥ 30 FPS (tail latency p95 < 33.3 ms)?</p>
          <p>We bridge three critical academic gaps: Task Isolation Gap, Latency Bottleneck Gap in monocular depth, and Multi-Task Gradient Conflict in shared-backbone networks.</p>
        </div>
      `,

      5: `
        <h4>Slide 05: Canonical Multi-Dataset Benchmark Suite</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ PRESENTATION SCRIPT:</div>
          <p>Distinguished Council, in Chapter I we establish our empirical foundation on five decoupled benchmark datasets. BDD100K 10-Class serves 2D detection, CULane covers 9 challenging environmental conditions, KITTI provides 834 continuous temporal frames with 64-beam LiDAR ground truth, CCD stress-tests critical collision moments, and CARLA establishes oracle metric boundaries.</p>
        </div>
      `,

      6: `
        <h4>Slide 06: BDD100K 10-Class Label Recovery & Data Cleaning</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ PRESENTATION SCRIPT:</div>
          <p>We resolved a severe data issue where legacy converters omitted category aliases, dropping over 755,000 labels and leaving 0 pedestrians, motorcycles, and bicycles. By re-parsing the original Berkeley DeepDrive JSON source, we restored all 91,405 pedestrians, 7,225 bicycles, and 3,002 motorcycles, sealing the clean dataset into a 4.69 GB canonical package with SHA-256 integrity.</p>
        </div>
      `,

      7: `
        <h4>Slide 07: Quantitative Class Imbalance Analysis</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ PRESENTATION SCRIPT:</div>
          <p>Quantitative audit reveals an extreme frequency disparity of 4,571.8 to 1 between passenger cars (713,206 instances) and trains (156 instances). Under standard cross-entropy, vehicle gradients completely overpower minority vulnerable road users, leading to dangerous detection dropouts for pedestrians and cyclists.</p>
        </div>
      `,

      8: `
        <h4>Slide 08: Imbalance Mitigation: CSAS & Focal Loss</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ PRESENTATION SCRIPT:</div>
          <p>We counteracted gradient starvation using our Class x Scale Sampler (CSAS) combined with Task-Aligned Focal Loss (gamma = 2.0). This strategy boosted pedestrian recall from 0.321 to 0.474 — a 47.7% relative improvement — without degrading passenger car precision.</p>
        </div>
      `,

      9: `
        <h4>Slide 09: Data Leakage Prevention Protocol & KITTI Scope</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ PRESENTATION SCRIPT:</div>
          <p>To eliminate temporal data leakage, our splits are partitioned strictly by driving sequence ID, guaranteeing 0% environmental overlap between training and testing. For tracking evaluation, we process all 834 continuous frames across KITTI Sequences 0000, 0001, and 0002 without heuristic slicing.</p>
        </div>
      `,

      10: `
        <h4>Slide 10: Experimental Cloud Environment & Timing Protocol</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ PRESENTATION SCRIPT:</div>
          <p>All experiments were conducted on dual NVIDIA Tesla T4 16GB GPUs under locked P0 clock states. We enforce explicit CUDA stream synchronization (torch.cuda.synchronize) before and after neural forward passes, isolating pure GPU execution from CPU I/O and display rendering.</p>
        </div>
      `,

      11: `
        <h4>Slide 11: Subsystem 1: 100-Epoch YOLO Pareto Benchmark</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ PRESENTATION SCRIPT:</div>
          <p>After 100 epochs on BDD100K 10-Class, YOLOv10s emerged as our optimal detector, achieving 30.22% mAP50-95 at 80.8 FPS. Critically, its Dual Label Assignment head eliminates 100% of Non-Maximum Suppression latency, providing deterministic ASIL-D timing.</p>
        </div>
      `,

      12: `
        <h4>Slide 12: Subsystem 2: CULane 9-Scenario Quantitative Benchmark</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ PRESENTATION SCRIPT:</div>
          <p>For lane perception, UFLDv2 ResNet-18 achieves 74.50% overall F1 on CULane at 212.8 FPS (4.70 ms) and only 99.6 MB VRAM. Its row-based anchor classification consumes only 15% of our 33.3 ms real-time frame budget, leaving ample headroom for metric depth estimation.</p>
        </div>
      `,

      13: `
        <h4>Slide 13: Subsystem 3: Metric Depth Accuracy vs VRAM Analysis</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ PRESENTATION SCRIPT:</div>
          <p>Benchmarking metric depth models revealed that while Metric3D and UniDepth achieve high accuracy, they require over 2.8 GB VRAM and 64 ms per frame. In contrast, Depth Anything V2 Metric ViT-S with 518px token scaling delivers AbsRel 0.089 at 15.04 ms within an ultra-low 86.9 MB VRAM footprint.</p>
        </div>
      `,

      14: `
        <h4>Slide 14: Quantitative Gap Analysis: Paper Claims vs GPU Measured</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ PRESENTATION SCRIPT:</div>
          <p>We transparently account for performance deltas between published paper claims and our in-house GPU measurements across four root causes: Domain gap in dashcam sensors, 518px resolution scaling for token control, hardware bus limitations, and strict sequence-level evaluation protocols.</p>
        </div>
      `,

      15: `
        <h4>Slide 15: Proposed Master Integrated Pipeline Architecture</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ PRESENTATION SCRIPT:</div>
          <p>Chapter III presents our proposed Master Integrated Pipeline. By decoupling perception into three independent parallel workers bound together via the immutable FrameRecord v1.0 contract, we eliminate multi-task gradient conflict entirely while capping peak VRAM below 2.0 GB.</p>
        </div>
      `,

      16: `
        <h4>Slide 16: Head-to-Head System Comparative Matrix</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ PRESENTATION SCRIPT:</div>
          <p>Compared to all-in-one architectures like YOLOPv2 (which only detects cars and lacks metric depth) and heavy ViT pipelines (which drop below 9 FPS), our Master Pipeline delivers full 10-class detection, true metric depth, and physical TTC calculation at 33.0 FPS.</p>
        </div>
      `,

      17: `
        <h4>Slide 17: Subsystem 2 Real-World Failure Diagnosis</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ PRESENTATION SCRIPT:</div>
          <p>In our failure analysis on KITTI Sequences 0000 and 0001, we observed that unmarked cobblestone streets caused UFLDv2 to latch onto high-contrast curb seams and newsstands, hooking lane vectors 60° into sidewalks. This honest diagnosis motivated our V2 solution.</p>
        </div>
      `,

      18: `
        <h4>Slide 18: Subsystems 1 & 3 Real-World Failure Diagnosis</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ PRESENTATION SCRIPT:</div>
          <p>In Subsystems 1 and 3, oncoming headlight glare caused 73 tracking ID switches across 834 frames, while vehicles accelerating away caused derivative divergence. We resolve this by enforcing standardized TTC = null states with the reason code NON_CLOSING_OBJECT.</p>
        </div>
      `,

      19: `
        <h4>Slide 19: V2 Technical Solution for Lane Perception</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ PRESENTATION SCRIPT:</div>
          <p>Our V2 lane solution introduces ISO 17361 Standby Mode to suppress predictions when lane confidence is low, coupled with an Unmarked Urban Corridor Mode that locks a 2.20m virtual driving corridor along the camera optical axis, eliminating 100% of sidewalk hooking errors.</p>
        </div>
      `,

      20: `
        <h4>Slide 20: V2 Technical Solution for Metric Depth & TTC</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ PRESENTATION SCRIPT:</div>
          <p>For depth and collision warning, V2 implements a 20% Adaptive ROI Inset to sample only the upper metallic vehicle body, combined with empirical LiDAR calibration and a clamped 1D Kalman CV filter, reducing TTC error from 2.12s down to 0.05s.</p>
        </div>
      `,

      21: `
        <h4>Slide 21: Ablation Study 1: ByteTrack Threshold (TR-10)</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ PRESENTATION SCRIPT:</div>
          <p>Our TR-10 ablation study on ByteTrack matching thresholds demonstrated that setting track_low_thresh to 0.30 yielded the lowest ID switches (73) and highest IDF1 (61.22%) by effectively filtering noisy low-confidence background detections.</p>
        </div>
      `,

      22: `
        <h4>Slide 22: Ablation Study 3: 12 TTC Combinations Matrix</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ PRESENTATION SCRIPT:</div>
          <p>Evaluating 12 combinations of depth models and velocity estimators confirmed that Theil-Sen Robust Regression achieved the lowest velocity MAE of 0.21 m/s — a 19x reduction compared to naive finite difference — with a calculation time of just 0.049 ms.</p>
        </div>
      `,

      23: `
        <h4>Slide 23: Decoupled Two-Phase Replay Architecture</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ PRESENTATION SCRIPT:</div>
          <p>Chapter IV details our decoupled replay architecture. Phase 1 runs pure GPU deep learning in a locked P0 state measuring true AI latency at 30.27 ms (33.0 FPS), while Phase 2 renders cockpit HUD videos asynchronously on CPU, ensuring zero benchmark distortion.</p>
        </div>
      `,

      24: `
        <h4>Slide 24: Visual Replay on Continuous KITTI Sequences</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ PRESENTATION SCRIPT:</div>
          <p>We demonstrated unbroken visual replay across all 834 frames of KITTI Sequences 0000, 0001, and 0002. The cockpit HUD transparently displays the dual-banner latency breakdown, 3D distance tags, approach velocities, and multi-tier forward collision warning statuses.</p>
        </div>
      `,

      25: `
        <h4>Slide 25: Full-System Error Propagation Modeling</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ PRESENTATION SCRIPT:</div>
          <p>We mathematically modeled the cascaded error chain: 2D detector bounding box jitter of ±2.1 px propagates into ±0.35m depth drift, which is dampened by Theil-Sen regression into ±0.21 m/s velocity error, ultimately bounding final TTC decision error within 0.05 seconds.</p>
        </div>
      `,

      26: `
        <h4>Slide 26: Real-Time GPU Latency & VRAM Feasibility</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ PRESENTATION SCRIPT:</div>
          <p>Our end-to-end multi-task execution consumes 30.27 ms on Tesla T4, achieving 33.0 FPS and clearing the 30 FPS safety deadline. Total peak VRAM is only 1.95 GB (12.2% of GPU capacity), confirming direct deployment feasibility for 8GB Jetson Orin Nano modules.</p>
        </div>
      `,

      27: `
        <h4>Slide 27: Springer Nature Paper & Task 3 Roadmap</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ PRESENTATION SCRIPT:</div>
          <p>Our academic paper is drafted in Springer Nature format (sn-article.tex) with 6 high-resolution figures. For Task 3, our roadmap targets TensorRT FP16 quantization, in-vehicle testbed deployment on NVIDIA Jetson Orin Nano (< $800 BOM), and closed-course track validation.</p>
        </div>
      `,

      28: `
        <h4>Slide 28: Closing Acknowledgments & Q&A</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ PRESENTATION SCRIPT:</div>
          <p>The Capstone Project Team FA26AI50 sincerely thanks Lecturer Nguyen Trong Tai, Lecturer Le Phu Nguyen, and the Evaluation Council for your valuable time and attention. We welcome your feedback, critiques, and questions.</p>
        </div>
      `
    };
"""
