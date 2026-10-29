# English Slide Definitions: Slides 1 to 7
slides_en_p1 = {}
notes_en_p1 = {}

# SLIDE 1: Title Slide (English)
slides_en_p1[1] = """
    <section class="slide active" id="slide-1" data-slide="1">
      <div style="flex: 1; display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center; gap: 16px;">
        <div style="display: flex; gap: 8px; align-items: center;">
          <span class="badge-code" style="font-size: 13px; padding: 4px 12px;">CAPSTONE PROJECT • FA26AI50</span>
          <span class="badge-safe" style="font-size: 13px; padding: 4px 12px;">REVIEW 2 DEFENSE</span>
        </div>
        <h1 style="font-family: var(--font-heading); font-size: clamp(26px, 2.8vw, 38px); font-weight: 800; color: #ffffff; max-width: 1150px; line-height: 1.25;">
          REAL-TIME VISION-BASED ADVANCED DRIVER ASSISTANCE SYSTEM (ADAS):<br>
          <span style="color: var(--cyan-neon); text-shadow: 0 0 20px var(--cyan-glow);">MULTI-TASK OBSTACLE TRACKING, LANE DELINEATION &amp; KINEMATIC COLLISION WARNING</span>
        </h1>
        <p style="color: var(--text-muted); font-size: 15px; max-width: 900px; line-height: 1.5;">
          Review 2 Technical Defense: Multi-Model Empirical Benchmarking, Baseline Screening, Proposed V2 Solutions, and Master Real-Time Integrated Pipeline
        </p>

        <div style="display: flex; gap: 24px; margin-top: 10px; background: rgba(15, 23, 42, 0.6); padding: 14px 28px; border-radius: 12px; border: 1px solid rgba(255,255,255,0.08);">
          <div style="text-align: left;">
            <div style="font-size: 11px; color: var(--text-sub); text-transform: uppercase; font-family: var(--font-mono);">Research Consortium (GFA26AI09)</div>
            <div style="font-size: 14px; font-weight: 700; color: #ffffff; margin-top: 2px;">Nguyen Tran Minh Quan (Lead) • Nguyen Minh Triet • Do Khang</div>
          </div>
          <div style="width: 1px; background: rgba(255,255,255,0.1);"></div>
          <div style="text-align: left;">
            <div style="font-size: 11px; color: var(--text-sub); text-transform: uppercase; font-family: var(--font-mono);">Project Supervisors</div>
            <div style="font-size: 14px; font-weight: 700; color: var(--cyan-neon); margin-top: 2px;">Dr. Quach Dinh Hoang • M.Sc. Huynh Tan Dat</div>
          </div>
        </div>

        <div style="display: flex; gap: 16px; margin-top: 6px;">
          <div class="hud-status-item"><div class="dot-pulse"></div><span style="font-size: 12px;">100% Empirically Benchmarked on Tesla T4 (FP16)</span></div>
          <span style="color: var(--text-sub);">•</span>
          <span style="font-size: 12px; color: var(--text-muted); font-family: var(--font-mono);">Capstone Evaluation Committee — Fall 2026 Academic Term</span>
        </div>
      </div>
    </section>
"""
notes_en_p1[1] = "Distinguished Committee Members and Project Supervisors, welcome to the Review 2 defense for Capstone Project FA26AI50. Today, our research consortium presents the full empirical results, baseline screening, and the decoupled master integrated pipeline. All metrics reported today are 100% measured on dual Tesla T4 GPUs under strict scientific reproducibility standards."

# SLIDE 2: Team Structure & Roles (English)
slides_en_p1[2] = """
    <section class="slide" id="slide-2" data-slide="2">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 02 • Technical Work Allocation</span>
          <h2 class="slide-title">TEAM STRUCTURE &amp; TECHNICAL SUBSYSTEM ALLOCATION</h2>
          <span class="slide-subtitle">Independent academic accountability across three decoupled perception tracks governed by FrameRecord v1.0</span>
        </div>
        <span class="slide-tag">Team &amp; Roles</span>
      </div>
      <div class="slide-body">
        <div class="grid-3">
          <!-- Quan -->
          <div class="card track-lane">
            <div style="display: flex; justify-content: space-between; align-items: center;">
              <span class="badge-safe">SUBSYSTEM 2</span>
              <span style="font-family: var(--font-mono); font-size: 11px; color: var(--text-muted);">Quan (Lead)</span>
            </div>
            <div class="card-title">🛣️ Lane Delineation &amp; LDW</div>
            <ul class="bullet-list">
              <li>Empirical benchmarking on <strong>CULane 9 scenarios</strong> (UFLDv2-ResNet18, CLRNet, RESA, Canny).</li>
              <li>Engineered V2 Solution: <strong>Ego-path Virtual Corridor (2.20m)</strong> for unmarked urban roads.</li>
              <li>Architected <code>FrameRecord v1.0</code> data contract and master pipeline integration.</li>
            </ul>
            <div class="metric-box">
              <div class="metric-item"><div class="metric-val">74.50%</div><div class="metric-lbl">Overall F1 CULane</div></div>
              <div class="metric-item"><div class="metric-val">4.70 ms</div><div class="metric-lbl">Latency (212.8 FPS)</div></div>
            </div>
          </div>

          <!-- Triet -->
          <div class="card track-det">
            <div style="display: flex; justify-content: space-between; align-items: center;">
              <span class="badge-safe">SUBSYSTEM 1</span>
              <span style="font-family: var(--font-mono); font-size: 11px; color: var(--text-muted);">Triet (Member)</span>
            </div>
            <div class="card-title">🚗 Obstacle Detection &amp; Tracking</div>
            <ul class="bullet-list">
              <li>Trained 100 epochs on BDD100K 10 classes: <strong>YOLOv10s, YOLOv8s, YOLO11s, YOLOv10n</strong>.</li>
              <li>Validated <strong>NMS-free Dual Head</strong> eliminating post-processing latency (0.00 ms NMS).</li>
              <li>Multi-object ByteTrack tracking on KITTI (834 frames), 4D Pareto trade-off and ablation study.</li>
            </ul>
            <div class="metric-box">
              <div class="metric-item"><div class="metric-val">53.52%</div><div class="metric-lbl">mAP50 BDD100K</div></div>
              <div class="metric-item"><div class="metric-val">9.31 ms</div><div class="metric-lbl">Det Latency (0ms NMS)</div></div>
            </div>
          </div>

          <!-- Khang -->
          <div class="card track-depth">
            <div style="display: flex; justify-content: space-between; align-items: center;">
              <span class="badge-safe">SUBSYSTEM 3</span>
              <span style="font-family: var(--font-mono); font-size: 11px; color: var(--text-muted);">Khang (Member)</span>
            </div>
            <div class="card-title">📏 Monocular Metric Depth &amp; TTC</div>
            <ul class="bullet-list">
              <li>Benchmarked <strong>Depth Anything V2 ViT-Small</strong> (518px upper-bound) vs UniDepth &amp; Metric3D.</li>
              <li>Cross-validated with <strong>64-beam Velodyne LiDAR</strong> (4,294 point pairs, MAE 0.671m).</li>
              <li>Formulated Kinematic TTC Engine: Theil-Sen Robust (0.21 m/s error) and Adaptive Kalman CV Filter.</li>
            </ul>
            <div class="metric-box">
              <div class="metric-item"><div class="metric-val">0.671 m</div><div class="metric-lbl">LiDAR MAE (2.35%)</div></div>
              <div class="metric-item"><div class="metric-val">0.05 s</div><div class="metric-lbl">TTC Error (Theil-Sen)</div></div>
            </div>
          </div>
        </div>
      </div>
    </section>
"""
notes_en_p1[2] = "Our project divides responsibilities across three decoupled subsystems: Subsystem 1 handles real-time obstacle detection and tracking; Subsystem 2 manages lane boundary delineation and LDW; Subsystem 3 computes metric depth and Time-to-Collision. The subsystems synchronize via the immutable FrameRecord v1.0 data contract."

# SLIDE 3: Overall Architecture (English)
slides_en_p1[3] = """
    <section class="slide" id="slide-3" data-slide="3">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 03 • System Architecture</span>
          <h2 class="slide-title">OVERALL MULTI-TASK DECOUPLED ADAS PIPELINE ARCHITECTURE</h2>
          <span class="slide-subtitle">Decoupled topology completely eliminates negative gradient interference prevalent in monolithic Panoptic All-in-One networks</span>
        </div>
        <span class="slide-tag">Architecture</span>
      </div>
      <div class="slide-body">
        <div style="display: flex; flex-direction: column; gap: 12px; height: 100%; justify-content: center;">
          <!-- Top Input Node -->
          <div style="background: rgba(56, 189, 248, 0.1); border: 1px solid var(--blue-accent); border-radius: 8px; padding: 10px 18px; display: flex; justify-content: space-between; align-items: center;">
            <div style="font-family: var(--font-mono); font-weight: 700; color: var(--cyan-neon);">📷 MONOCULAR CAMERA INPUT STREAM (KITTI / BDD100K / CULane)</div>
            <div style="font-size: 12px; color: var(--text-muted); font-family: var(--font-mono);">Native RGB Frame • Synchronous Broadcast via FrameRecord v1.0</div>
          </div>

          <div style="text-align: center; color: var(--cyan-neon); font-size: 16px;">▼ Broadcast Input Tensor via Immutable Memory Zero-Copy Contract ▼</div>

          <!-- 3 Parallel Subsystems -->
          <div class="grid-3" style="flex: unset; height: auto;">
            <div class="card track-det" style="padding: 12px 14px;">
              <div style="font-family: var(--font-heading); font-size: 14px; color: #10b981; font-weight: 700;">SUBSYSTEM 1: DET &amp; TRACK</div>
              <div style="font-size: 12px; color: #cbd5e1; margin-top: 4px;">• YOLOv10s NMS-Free (9.31 ms)<br>• ByteTrack Multi-Object (1.22 ms)<br>• Optimized low_thresh = 0.30</div>
            </div>
            <div class="card track-lane" style="padding: 12px 14px;">
              <div style="font-family: var(--font-heading); font-size: 14px; color: #38bdf8; font-weight: 700;">SUBSYSTEM 2: LANE &amp; LDW</div>
              <div style="font-size: 12px; color: #cbd5e1; margin-top: 4px;">• UFLDv2 Hybrid Anchor (4.70 ms)<br>• Ego-Path Virtual Corridor (2.20 m)<br>• ISO 17361 Lane Departure Warning</div>
            </div>
            <div class="card track-depth" style="padding: 12px 14px;">
              <div style="font-family: var(--font-heading); font-size: 14px; color: #f59e0b; font-weight: 700;">SUBSYSTEM 3: METRIC DEPTH &amp; TTC</div>
              <div style="font-size: 12px; color: #cbd5e1; margin-top: 4px;">• Depth Anything V2 ViT-S (15.04 ms)<br>• Adaptive 20% ROI Inset Median<br>• Theil-Sen Robust TTC (0.05 ms)</div>
            </div>
          </div>

          <div style="text-align: center; color: var(--emerald-safe); font-size: 16px;">▼ Synchronous Metric Fusion &amp; Multi-Tier Risk Arbitration ▼</div>

          <!-- Bottom Fusion Node -->
          <div style="background: rgba(16, 185, 129, 0.1); border: 1px solid var(--emerald-safe); border-radius: 8px; padding: 10px 18px; display: flex; justify-content: space-between; align-items: center;">
            <div>
              <div style="font-family: var(--font-mono); font-weight: 700; color: var(--emerald-safe);">MASTER SAFETY DECISION ENGINE (Phase 1 AI: 30.27 ms Pure GPU = 33.00 FPS)</div>
              <div style="font-size: 12px; color: var(--text-muted);">Fully decoupled from Phase 2 CPU Async Visual HUD Render (15.2 ms) • Peak VRAM: 1.95 GB / 16.0 GB</div>
            </div>
            <span class="badge-safe">ISO 15623 &amp; ISO 17361 COMPLIANT</span>
          </div>
        </div>
      </div>
    </section>
"""
notes_en_p1[3] = "This architectural schematic outlines our decoupled design philosophy. Panoptic all-in-one networks like YOLOP suffer from severe negative gradient transfer between segmentation and detection objectives. By decoupling into 3 specialized modules, our pure GPU latency sums to 30.27 ms, strictly clearing the 30 FPS automotive constraint."

# SLIDE 4: Review 2 Defense Agenda (English)
slides_en_p1[4] = """
    <section class="slide" id="slide-4" data-slide="4">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 04 • Defense Agenda</span>
          <h2 class="slide-title">DEFENSE PRESENTATION AGENDA &amp; REPORT STRUCTURE</h2>
          <span class="slide-subtitle">Structured across four comprehensive chapters aligned with Capstone Task 2 Acceptance Criteria</span>
        </div>
        <span class="slide-tag">Agenda</span>
      </div>
      <div class="slide-body">
        <div class="grid-4">
          <div class="card" style="border-top: 3px solid var(--cyan-neon);">
            <div style="font-family: var(--font-mono); font-size: 12px; color: var(--cyan-neon); font-weight: 700;">CHAPTER I</div>
            <div class="card-title">Data &amp; Preprocessing</div>
            <ul class="bullet-list" style="margin-top: 6px;">
              <li>5 Independent Canonical Datasets.</li>
              <li>755,927 BDD100K Labels Recovered.</li>
              <li>Extreme Class Imbalance (4,571:1).</li>
              <li>CSAS Sampler &amp; Focal Loss.</li>
              <li>KITTI Scope &amp; Leakage Protocol.</li>
            </ul>
            <div style="margin-top: auto; font-family: var(--font-mono); font-size: 11px; color: var(--text-sub);">Slides 05 – 09</div>
          </div>

          <div class="card" style="border-top: 3px solid #38bdf8;">
            <div style="font-family: var(--font-mono); font-size: 12px; color: #38bdf8; font-weight: 700;">CHAPTER II</div>
            <div class="card-title">Baselines Screening</div>
            <ul class="bullet-list" style="margin-top: 6px;">
              <li>Kaggle Dual Tesla T4 Setup.</li>
              <li>100-Epoch Multi-Gen YOLO Pareto.</li>
              <li>9-Scenario CULane Evaluation.</li>
              <li>Monocular Metric Depth vs VRAM.</li>
              <li>Gap Analysis (Paper vs Measured).</li>
            </ul>
            <div style="margin-top: auto; font-family: var(--font-mono); font-size: 11px; color: var(--text-sub);">Slides 10 – 14</div>
          </div>

          <div class="card" style="border-top: 3px solid #10b981;">
            <div style="font-family: var(--font-mono); font-size: 12px; color: #10b981; font-weight: 700;">CHAPTER III</div>
            <div class="card-title">Proposed V2 &amp; Failures</div>
            <ul class="bullet-list" style="margin-top: 6px;">
              <li>Master Integrated Architecture.</li>
              <li>Head-to-Head System Matrix.</li>
              <li>Real-World Failure Analysis.</li>
              <li>V2 Ego-Corridor &amp; Adaptive Inset.</li>
              <li>Ablation Studies: ByteTrack &amp; TTC.</li>
            </ul>
            <div style="margin-top: auto; font-family: var(--font-mono); font-size: 11px; color: var(--text-sub);">Slides 15 – 22</div>
          </div>

          <div class="card" style="border-top: 3px solid #f59e0b;">
            <div style="font-family: var(--font-mono); font-size: 12px; color: #f59e0b; font-weight: 700;">CHAPTER IV</div>
            <div class="card-title">Integration &amp; Roadmap</div>
            <ul class="bullet-list" style="margin-top: 6px;">
              <li>Decoupled 2-Phase Replay Engine.</li>
              <li>Visual Validation on KITTI (834f).</li>
              <li>End-to-End Error Propagation.</li>
              <li>Real-Time Latency &amp; VRAM Proof.</li>
              <li>Springer Paper &amp; Task 3 Roadmap.</li>
            </ul>
            <div style="margin-top: auto; font-family: var(--font-mono); font-size: 11px; color: var(--text-sub);">Slides 23 – 28</div>
          </div>
        </div>
      </div>
    </section>
"""
notes_en_p1[4] = "The agenda is organized into four technical chapters: Chapter 1 covers dataset curation and label recovery; Chapter 2 reviews multi-model baseline screening; Chapter 3 introduces the master pipeline, failure diagnoses, and V2 solutions; Chapter 4 presents integrated replay, error modeling, and the Springer Nature paper."

# SLIDE 5: Multi-Dataset Benchmark Layout (English)
slides_en_p1[5] = """
    <section class="slide" id="slide-5" data-slide="5">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 05 • Chapter I: Data &amp; Curation</span>
          <h2 class="slide-title">BENCHMARK DATA SOURCES &amp; CANONICAL MULTI-DATASET LAYOUT</h2>
          <span class="slide-subtitle">Structured into five self-contained datasets sealed via cryptographic SHA-256 integrity hashes</span>
        </div>
        <span class="slide-tag">Datasets Layout</span>
      </div>
      <div class="slide-body">
        <table class="hud-table">
          <thead>
            <tr>
              <th>Dataset &amp; Kaggle Identifier</th>
              <th>Volume</th>
              <th>Sample Scale</th>
              <th>Target Subsystem</th>
              <th>Academic Objective &amp; Function</th>
              <th>Integrity Status</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td><strong>BDD100K 10-Class</strong><br><span style="font-family:var(--font-mono);font-size:11px;color:var(--text-sub);">kltn-adas-merged-data</span></td>
              <td>4.69 GB</td>
              <td>160,000 files (100k images)</td>
              <td>Subsystem 1 (Det)</td>
              <td>100-epoch training &amp; screening across 4 YOLO generations on 10 traffic classes</td>
              <td><span class="badge-safe">SEALED (SHA-256)</span></td>
            </tr>
            <tr>
              <td><strong>CULane Validation</strong><br><span style="font-family:var(--font-mono);font-size:11px;color:var(--text-sub);">kltn-adas-culane-eval</span></td>
              <td>3.39 GB</td>
              <td>34,680 frames (9 scenarios)</td>
              <td>Subsystem 2 (Lane)</td>
              <td>F1-score evaluation across challenging scenarios (Night, Shadow, Dazzle, Curve...)</td>
              <td><span class="badge-safe">SEALED (SHA-256)</span></td>
            </tr>
            <tr>
              <td><strong>KITTI Tracking &amp; Depth</strong><br><span style="font-family:var(--font-mono);font-size:11px;color:var(--text-sub);">kltn-adas-integration-data</span></td>
              <td>5.33 GB</td>
              <td>834 frames (Seq 0000-0002)</td>
              <td>Subsystem 1, 3 &amp; Master</td>
              <td>ByteTrack tracking validation, 64-beam LiDAR cross-check, and integrated replay</td>
              <td><span class="badge-safe">SEALED (SHA-256)</span></td>
            </tr>
            <tr>
              <td><strong>CARLA Autonomous Val</strong><br><span style="font-family:var(--font-mono);font-size:11px;color:var(--text-sub);">00_SHARED_INTEGRATION</span></td>
              <td>1.85 GB</td>
              <td>1,250 temporal frames</td>
              <td>Subsystem 3 &amp; Master</td>
              <td>Ground-truth Oracle distance cross-check and emergency deceleration verification</td>
              <td><span class="badge-safe">SEALED (SHA-256)</span></td>
            </tr>
            <tr>
              <td><strong>CCD Crash Dataset</strong><br><span style="font-family:var(--font-mono);font-size:11px;color:var(--text-sub);">00_SHARED_INTEGRATION</span></td>
              <td>2.10 GB</td>
              <td>500 vehicle crash clips</td>
              <td>Subsystem 3 (TTC)</td>
              <td>Stress-testing FCW warning triggers under real-world pre-crash trajectories</td>
              <td><span class="badge-safe">SEALED (SHA-256)</span></td>
            </tr>
          </tbody>
        </table>

        <div style="background: rgba(0, 229, 255, 0.05); border: 1px solid rgba(0, 229, 255, 0.25); border-radius: 8px; padding: 10px 16px; display: flex; justify-content: space-between; align-items: center;">
          <div style="font-size: 12.5px; color: var(--text-muted);">
            <strong style="color: var(--cyan-neon);">Immutable Storage Rule:</strong> Staging directories (symlinks, converted txt labels) are isolated within <code>/kaggle/working/KLTN_Detection</code>, preventing artifact inflation beyond Kaggle quota limits.
          </div>
          <span class="badge-safe">DoD Criteria #01: PASSED</span>
        </div>
      </div>
    </section>
"""
notes_en_p1[5] = "In Acceptance Criterion 1, we established and sealed 5 canonical datasets on Kaggle: BDD100K 10-Class (4.69 GB), CULane (3.39 GB), KITTI Tracking (5.33 GB), CARLA, and CCD. This modular layout prevents redundant staging uploads and guarantees full reproducibility."

# SLIDE 6: Data Cleaning & Label Recovery Pipeline (English)
slides_en_p1[6] = """
    <section class="slide" id="slide-6" data-slide="6">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 06 • Chapter I: Data &amp; Curation</span>
          <h2 class="slide-title">DATA CLEANING &amp; BDD100K 10-CLASS LABEL RECOVERY PIPELINE</h2>
          <span class="slide-subtitle">Identified and resolved a critical legacy category aliasing omission that dropped 755,927 valid annotations</span>
        </div>
        <span class="slide-tag">Data Cleaning</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- Flowchart Card -->
          <div class="card">
            <div class="card-title">🔄 Automated Label Recovery Pipeline Workflow</div>
            <div style="display: flex; flex-direction: column; gap: 8px; margin-top: 4px;">
              <div style="background: rgba(239, 68, 68, 0.15); border: 1px solid #ef4444; border-radius: 6px; padding: 8px 12px; font-size: 12px;">
                <strong style="color: #f87171;">1. Legacy Vulnerability Discovered:</strong><br>
                Previous converter scripts lacked the <code>BDD100K_CATEGORY_ALIASES</code> mapping table, dropping vulnerable classes (<em>pedestrian, rider, bicycle</em>) to 0 instances in train/val splits.
              </div>
              <div style="text-align: center; color: var(--cyan-neon); font-size: 13px;">▼ Re-extracted directly from official Berkeley DeepDrive JSON source ▼</div>
              <div style="background: rgba(56, 189, 248, 0.15); border: 1px solid #38bdf8; border-radius: 6px; padding: 8px 12px; font-size: 12px;">
                <strong style="color: #38bdf8;">2. Canonical Aliasing Injection:</strong><br>
                Explicitly mapped <code>bike -&gt; bicycle</code>, <code>motor -&gt; motorcycle</code>, <code>person / rider -&gt; pedestrian</code>, locking class IDs 0 to 9.
              </div>
              <div style="text-align: center; color: var(--emerald-safe); font-size: 13px;">▼ Spatial YOLO Bounding Box Normalization ▼</div>
              <div style="background: rgba(16, 185, 129, 0.15); border: 1px solid #10b981; border-radius: 6px; padding: 8px 12px; font-size: 12px;">
                <strong style="color: #34d399;">3. Geometric Spatial Verification:</strong><br>
                Clamped coordinates $x, y, w, h \in [0.0, 1.0]$, filtered degenerate boxes ($&lt; 4\text{ px}^2$), generating 100k verified YOLO labels.
              </div>
            </div>
          </div>

          <!-- Proof Card -->
          <div class="card">
            <div class="card-title">📊 Empirical Recovery Verification (100% Resolved)</div>
            <table class="hud-table">
              <thead>
                <tr>
                  <th>Object Class</th>
                  <th>Legacy Labels (Corrupted)</th>
                  <th>Recovered Labels (Canonical)</th>
                  <th>Net Instance Gain</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td><strong>pedestrian</strong></td>
                  <td><span class="badge-alert">0 instances</span></td>
                  <td><strong style="color:#10b981;">91,405</strong></td>
                  <td>+91,405</td>
                </tr>
                <tr>
                  <td><strong>bicycle</strong></td>
                  <td><span class="badge-alert">0 instances</span></td>
                  <td><strong style="color:#10b981;">7,225</strong></td>
                  <td>+7,225</td>
                </tr>
                <tr>
                  <td><strong>motorcycle</strong></td>
                  <td><span class="badge-alert">0 instances</span></td>
                  <td><strong style="color:#10b981;">3,002</strong></td>
                  <td>+3,002</td>
                </tr>
                <tr>
                  <td><strong>car</strong></td>
                  <td>713,205</td>
                  <td>713,205</td>
                  <td>Preserved</td>
                </tr>
                <tr style="background: rgba(0,229,255,0.08);">
                  <td><strong>TOTAL INSTANCES</strong></td>
                  <td>539,112 instances</td>
                  <td><strong>1,295,039 instances</strong></td>
                  <td><strong style="color:var(--cyan-neon);">+755,927 instances</strong></td>
                </tr>
              </tbody>
            </table>
            <div style="font-size: 11.5px; color: var(--text-muted); margin-top: 6px;">
              * Canonical labels sealed in <code>kltn-adas-merged-data</code> (160k files), ensuring complete 10-class multi-task training without missing classes.
            </div>
          </div>
        </div>
      </div>
    </section>
"""
notes_en_p1[6] = "Criterion 2 addresses label curation: we identified that legacy conversion scripts dropped 755,927 annotations due to unhandled alias strings like 'bike' or 'person'. We re-extracted all raw Berkeley JSON labels, recovering 91,405 pedestrians and 7,225 bicycles to ensure full 10-class coverage."

# SLIDE 7: Extreme Class Imbalance Analysis (English SVG Chart)
slides_en_p1[7] = """
    <section class="slide" id="slide-7" data-slide="7">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 07 • Chapter I: Data &amp; Curation</span>
          <h2 class="slide-title">QUANTITATIVE CLASS IMBALANCE IN BDD100K 10-CLASS</h2>
          <span class="slide-subtitle">Extreme long-tail distribution reaching an adversarial frequency ratio of 4,571.83 : 1 between Car and Train</span>
        </div>
        <span class="slide-tag">Class Imbalance</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- SVG Bar Chart -->
          <div class="card" style="padding: 12px;">
            <div class="card-title">📈 10-Class Instance Frequency Distribution (Logarithmic Scale)</div>
            <div class="chart-container" style="height: 250px;">
              <svg class="hud-chart" viewBox="0 0 500 240">
                <line x1="50" y1="20" x2="50" y2="200" stroke="rgba(255,255,255,0.2)" stroke-width="1.2"/>
                <line x1="50" y1="200" x2="480" y2="200" stroke="rgba(255,255,255,0.2)" stroke-width="1.2"/>

                <line x1="50" y1="50" x2="480" y2="50" stroke="rgba(255,255,255,0.06)" stroke-dasharray="3,3"/>
                <line x1="50" y1="100" x2="480" y2="100" stroke="rgba(255,255,255,0.06)" stroke-dasharray="3,3"/>
                <line x1="50" y1="150" x2="480" y2="150" stroke="rgba(255,255,255,0.06)" stroke-dasharray="3,3"/>

                <text x="42" y="55" fill="#94a3b8" font-size="9" text-anchor="end">10^6</text>
                <text x="42" y="105" fill="#94a3b8" font-size="9" text-anchor="end">10^4</text>
                <text x="42" y="155" fill="#94a3b8" font-size="9" text-anchor="end">10^2</text>
                <text x="42" y="200" fill="#94a3b8" font-size="9" text-anchor="end">10^0</text>

                <!-- Bars -->
                <rect x="65" y="52" width="28" height="148" fill="#38bdf8" rx="2"/>
                <text x="79" y="215" fill="#e2e8f0" font-size="8.5" text-anchor="middle">Car</text>
                <text x="79" y="47" fill="#38bdf8" font-size="8" font-weight="bold" text-anchor="middle">713k</text>

                <rect x="105" y="68" width="28" height="132" fill="#0284c7" rx="2"/>
                <text x="119" y="215" fill="#e2e8f0" font-size="8.5" text-anchor="middle">Sign</text>
                <text x="119" y="63" fill="#0284c7" font-size="8" text-anchor="middle">240k</text>

                <rect x="145" y="74" width="28" height="126" fill="#0284c7" rx="2"/>
                <text x="159" y="215" fill="#e2e8f0" font-size="8.5" text-anchor="middle">Light</text>
                <text x="159" y="69" fill="#0284c7" font-size="8" text-anchor="middle">188k</text>

                <rect x="185" y="87" width="28" height="113" fill="#10b981" rx="2"/>
                <text x="199" y="215" fill="#e2e8f0" font-size="8.5" text-anchor="middle">Ped</text>
                <text x="199" y="82" fill="#10b981" font-size="8" font-weight="bold" text-anchor="middle">91.4k</text>

                <rect x="225" y="104" width="28" height="96" fill="#64748b" rx="2"/>
                <text x="239" y="215" fill="#e2e8f0" font-size="8.5" text-anchor="middle">Truck</text>
                <text x="239" y="99" fill="#94a3b8" font-size="8" text-anchor="middle">39k</text>

                <rect x="265" y="125" width="28" height="75" fill="#64748b" rx="2"/>
                <text x="279" y="215" fill="#e2e8f0" font-size="8.5" text-anchor="middle">Bus</text>
                <text x="279" y="120" fill="#94a3b8" font-size="8" text-anchor="middle">12k</text>

                <rect x="305" y="142" width="28" height="58" fill="#f59e0b" rx="2"/>
                <text x="319" y="215" fill="#e2e8f0" font-size="8.5" text-anchor="middle">Rider</text>
                <text x="319" y="137" fill="#f59e0b" font-size="8" text-anchor="middle">4.5k</text>

                <rect x="345" y="135" width="28" height="65" fill="#f59e0b" rx="2"/>
                <text x="359" y="215" fill="#e2e8f0" font-size="8.5" text-anchor="middle">Bike</text>
                <text x="359" y="130" fill="#f59e0b" font-size="8" text-anchor="middle">7.2k</text>

                <rect x="385" y="148" width="28" height="52" fill="#f59e0b" rx="2"/>
                <text x="399" y="215" fill="#e2e8f0" font-size="8.5" text-anchor="middle">Moto</text>
                <text x="399" y="143" fill="#f59e0b" font-size="8" text-anchor="middle">3.0k</text>

                <rect x="425" y="186" width="28" height="14" fill="#ef4444" rx="2"/>
                <text x="439" y="215" fill="#e2e8f0" font-size="8.5" text-anchor="middle">Train</text>
                <text x="439" y="181" fill="#ef4444" font-size="8" font-weight="bold" text-anchor="middle">156</text>
              </svg>
            </div>
          </div>

          <!-- Analytical Findings Card -->
          <div class="card">
            <div class="card-title">⚠️ Engineering Challenges &amp; Imbalance Dynamics</div>
            <ul class="bullet-list">
              <li><strong>Severe Long-Tail Dominance:</strong> The <em>Car</em> category comprises <strong>55.07%</strong> of all annotations (713,205 instances), while <em>Train</em> represents only 156 instances (0.012%).</li>
              <li><strong>Adversarial Skew Ratio:</strong> $\text{Ratio} = 713,205 / 156 = \mathbf{4,571.83 : 1}$. Under uniform random sampling, gradient updates are completely dominated by car bounding boxes.</li>
              <li><strong>Critical Automotive Hazard:</strong> Vulnerable Road Users (<em>pedestrian, bicycle, motorcycle</em>) possess small pixel footprints, leading to catastrophic recall drops if unweighted.</li>
            </ul>
            <div style="margin-top: auto; background: rgba(245, 158, 11, 0.1); border: 1px solid var(--amber-warn); border-radius: 6px; padding: 8px 12px;">
              <span style="color: var(--amber-warn); font-weight: 700; font-size: 12px;">Engineering Conclusion:</span>
              <span style="color: #e2e8f0; font-size: 12px;"> Mandates class-balanced sampling (CSAS) and Focal Loss hard-mining to preserve detection recall on rare vulnerable obstacles.</span>
            </div>
          </div>
        </div>
      </div>
    </section>
"""
notes_en_p1[7] = "Criterion 3 quantifies class imbalance: BDD100K exhibits an extreme long-tail distribution where cars outnumber trains by over 4,571 to 1. This imbalance severely degrades recall for Vulnerable Road Users such as pedestrians and cyclists under uniform sampling."

print("[+] English Slide Part 1 (Slides 1 to 7) authored successfully.")
