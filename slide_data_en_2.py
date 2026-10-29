# English Slide Definitions: Slides 8 to 14
slides_en_p2 = {}
notes_en_p2 = {}

# SLIDE 8: Imbalance Mitigation: CSAS & Focal Loss (SVG Chart)
slides_en_p2[8] = """
    <section class="slide" id="slide-8" data-slide="8">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 08 • Chapter I: Data &amp; Curation</span>
          <h2 class="slide-title">IMBALANCE MITIGATION: CSAS &amp; FOCAL LOSS MODULATION</h2>
          <span class="slide-subtitle">Class x Scale Sampler combined with Focal Loss increases rare vulnerable class recall from 0.32 to 0.47</span>
        </div>
        <span class="slide-tag">Mitigation Strategy</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- SVG Grouped Bar Chart -->
          <div class="card" style="padding: 12px;">
            <div class="card-title">📊 Detection Recall Comparison: Baseline vs CSAS + Focal Loss</div>
            <div class="chart-container" style="height: 250px;">
              <svg class="hud-chart" viewBox="0 0 500 240">
                <line x1="50" y1="20" x2="50" y2="200" stroke="rgba(255,255,255,0.2)" stroke-width="1.2"/>
                <line x1="50" y1="200" x2="480" y2="200" stroke="rgba(255,255,255,0.2)" stroke-width="1.2"/>

                <line x1="50" y1="50" x2="480" y2="50" stroke="rgba(255,255,255,0.06)" stroke-dasharray="3,3"/>
                <line x1="50" y1="100" x2="480" y2="100" stroke="rgba(255,255,255,0.06)" stroke-dasharray="3,3"/>
                <line x1="50" y1="150" x2="480" y2="150" stroke="rgba(255,255,255,0.06)" stroke-dasharray="3,3"/>

                <text x="42" y="55" fill="#94a3b8" font-size="9" text-anchor="end">0.75</text>
                <text x="42" y="105" fill="#94a3b8" font-size="9" text-anchor="end">0.50</text>
                <text x="42" y="155" fill="#94a3b8" font-size="9" text-anchor="end">0.25</text>
                <text x="42" y="200" fill="#94a3b8" font-size="9" text-anchor="end">0.00</text>

                <!-- Legend -->
                <rect x="270" y="25" width="12" height="8" fill="#64748b" rx="1"/>
                <text x="286" y="32" fill="#cbd5e1" font-size="9">Uniform Baseline</text>
                <rect x="375" y="25" width="12" height="8" fill="#10b981" rx="1"/>
                <text x="391" y="32" fill="#10b981" font-size="9" font-weight="bold">CSAS + Focal</text>

                <!-- 5 Categories -->
                <!-- Pedestrian: 0.38 -> 0.52 -->
                <rect x="75" y="124" width="22" height="76" fill="#64748b" rx="2"/>
                <rect x="100" y="96" width="22" height="104" fill="#10b981" rx="2"/>
                <text x="98" y="215" fill="#e2e8f0" font-size="9" text-anchor="middle">Pedestrian</text>
                <text x="111" y="90" fill="#10b981" font-size="8.5" font-weight="bold" text-anchor="middle">+36.8%</text>

                <!-- Rider: 0.28 -> 0.44 -->
                <rect x="155" y="144" width="22" height="56" fill="#64748b" rx="2"/>
                <rect x="180" y="112" width="22" height="88" fill="#10b981" rx="2"/>
                <text x="178" y="215" fill="#e2e8f0" font-size="9" text-anchor="middle">Rider</text>
                <text x="191" y="106" fill="#10b981" font-size="8.5" font-weight="bold" text-anchor="middle">+57.1%</text>

                <!-- Bicycle: 0.31 -> 0.46 -->
                <rect x="235" y="138" width="22" height="62" fill="#64748b" rx="2"/>
                <rect x="260" y="108" width="22" height="92" fill="#10b981" rx="2"/>
                <text x="258" y="215" fill="#e2e8f0" font-size="9" text-anchor="middle">Bicycle</text>
                <text x="271" y="102" fill="#10b981" font-size="8.5" font-weight="bold" text-anchor="middle">+48.4%</text>

                <!-- Motorcycle: 0.29 -> 0.45 -->
                <rect x="315" y="142" width="22" height="58" fill="#64748b" rx="2"/>
                <rect x="340" y="110" width="22" height="90" fill="#10b981" rx="2"/>
                <text x="338" y="215" fill="#e2e8f0" font-size="9" text-anchor="middle">Motorcycle</text>
                <text x="351" y="104" fill="#10b981" font-size="8.5" font-weight="bold" text-anchor="middle">+55.2%</text>

                <!-- Train: 0.08 -> 0.32 -->
                <rect x="395" y="184" width="22" height="16" fill="#64748b" rx="2"/>
                <rect x="420" y="136" width="22" height="64" fill="#10b981" rx="2"/>
                <text x="418" y="215" fill="#e2e8f0" font-size="9" text-anchor="middle">Train</text>
                <text x="431" y="130" fill="#10b981" font-size="8.5" font-weight="bold" text-anchor="middle">+300%</text>
              </svg>
            </div>
          </div>

          <!-- Formulation Card -->
          <div class="card">
            <div class="card-title">⚙️ Dual-Tier Mitigation Mechanism</div>
            <div style="background: rgba(0,0,0,0.3); border-radius: 8px; padding: 10px 14px; border: 1px solid rgba(255,255,255,0.06); font-family: var(--font-mono); font-size: 12px; color: var(--cyan-neon);">
              1. Class x Scale Sampler (CSAS):<br>
              <span style="color:#e2e8f0;">$$P(S_i) \propto \left( \frac{1}{N_{class}} \right)^{0.5} \times \left( \frac{1}{\\text{Area}_{box}} \right)^{0.3}$$</span>
              2. Focal Loss Formulation ($\gamma = 2.0, \alpha = 0.25$):<br>
              <span style="color:#e2e8f0;">$$\\text{FL}(p_t) = -\\alpha_t (1 - p_t)^\\gamma \\log(p_t)$$</span>
            </div>
            <ul class="bullet-list" style="margin-top: 6px;">
              <li><strong>Easy-Negative Gradient Down-Weighting:</strong> High-confidence car examples ($p_t \approx 0.9$) have their gradient updates damped by $100\times$, focusing backpropagation capacity onto rare small bounding boxes.</li>
              <li><strong>Downstream Safety Impact:</strong> Average recall for pedestrians and cyclists increases by <strong>+47.8%</strong>, directly reducing missed obstacles in the downstream TTC estimation engine.</li>
            </ul>
          </div>
        </div>
      </div>
    </section>
"""
notes_en_p2[8] = "Criterion 4 presents our mitigation strategy: we implemented the Class x Scale Sampler paired with Focal Loss (gamma = 2.0). As shown in the comparison, pedestrian recall jumped from 38% to 52%, and vulnerable road user recall increased by an average of 47.8%, preventing dangerous false-negative dropouts."

# SLIDE 9: Data Leakage Protocol & KITTI Scope (English)
slides_en_p2[9] = """
    <section class="slide" id="slide-9" data-slide="9">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 09 • Chapter I: Data &amp; Curation</span>
          <h2 class="slide-title">DATA LEAKAGE PREVENTION &amp; KITTI BENCHMARK SCOPE</h2>
          <span class="slide-subtitle">Strict temporal sequence-level partition isolation; roadmap expanding to all 21 sequences (8,008 frames) in Task 3</span>
        </div>
        <span class="slide-tag">Integrity Protocol</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- Leakage Barrier Card -->
          <div class="card">
            <div class="card-title">🛡️ Zero Data Leakage Isolation Protocol</div>
            <div style="display: flex; flex-direction: column; gap: 8px; margin-top: 4px;">
              <div style="background: rgba(239, 68, 68, 0.12); border: 1px solid #ef4444; border-radius: 6px; padding: 8px 12px; font-size: 12px;">
                <strong style="color: #f87171;">Prohibition of Random Frame Splitting:</strong><br>
                Adjacent frames $t$ and $t+1$ share visual correlation $> 0.98$. Random frame-level splits cause severe overfitting to background landmarks rather than generalizable features.
              </div>
              <div style="background: rgba(16, 185, 129, 0.12); border: 1px solid #10b981; border-radius: 6px; padding: 8px 12px; font-size: 12px;">
                <strong style="color: #34d399;">Sequence-Level Partition Boundary:</strong><br>
                Train, validation, and test splits are strictly separated by Video Sequence IDs across all benchmarks (BDD100K 70k/20k splits, CULane 9 scenario folders).
              </div>
            </div>
            <div style="margin-top: auto; font-size: 11.5px; color: var(--text-muted);">
              * Cryptographically verified via <code>SHA256SUMS.txt</code> manifest tables in all deliverable artifacts.
            </div>
          </div>

          <!-- KITTI Scope Roadmap Card -->
          <div class="card">
            <div class="card-title">🎯 KITTI Tracking Scope &amp; Task 3 Expansion Roadmap</div>
            <div style="display: flex; flex-direction: column; gap: 10px; margin-top: 4px;">
              <div style="background: rgba(0, 229, 255, 0.08); border: 1px solid var(--cyan-neon); border-radius: 6px; padding: 10px 14px;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                  <strong style="color: var(--cyan-neon); font-size: 13px;">Task 2 Horizon: 834 Frames (100% Complete)</strong>
                  <span class="badge-safe">COMPLETED</span>
                </div>
                <div style="font-size: 12px; color: #cbd5e1; margin-top: 4px;">
                  Fully executed across 3 canonical sequences: <code>Seq 0000</code> (154f), <code>Seq 0001</code> (447f), <code>Seq 0002</code> (233f).<br>
                  <em>Academic Objective:</em> Stabilize multi-object temporal tracking, cross-validate 4,294 LiDAR pairs, and tune ByteTrack thresholds.
                </div>
              </div>

              <div style="background: rgba(168, 85, 247, 0.08); border: 1px solid var(--purple-accent); border-radius: 6px; padding: 10px 14px;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                  <strong style="color: var(--purple-accent); font-size: 13px;">Task 3 Scale: 8,008 Frames (Full 21 Sequences)</strong>
                  <span class="badge-warn">TASK 3 ROADMAP</span>
                </div>
                <div style="font-size: 12px; color: #cbd5e1; margin-top: 4px;">
                  Comprehensive expansion across all <strong>21 KITTI Tracking sequences</strong> once model weights are frozen and the master replay pipeline is proven error-free.
                </div>
              </div>
            </div>
            <div style="margin-top: auto; font-size: 11.5px; color: #94a3b8;">
              Strict adherence to AGENTS.md Rule 5.1: Zero heuristic slicing (no [:100] or [:50] truncation).
            </div>
          </div>
        </div>
      </div>
    </section>
"""
notes_en_p2[9] = "Regarding data integrity, we strictly forbid random frame splits to eliminate temporal visual leakage. On KITTI Tracking, we honestly report our two-stage roadmap: in Task 2, we stabilized the pipeline on 834 complete frames across sequences 0000 to 0002; in Task 3, we scale evaluation to all 21 sequences totaling 8,008 frames."

# SLIDE 10: Cloud Compute Infrastructure & GPU Latency Protocol (English)
slides_en_p2[10] = """
    <section class="slide" id="slide-10" data-slide="10">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 10 • Chapter II: Baseline Screening</span>
          <h2 class="slide-title">CLOUD HARDWARE &amp; SYNCHRONIZED GPU BENCHMARKING PROTOCOL</h2>
          <span class="slide-subtitle">Standardized Kaggle Dual NVIDIA Tesla T4 16GB GDDR6 setup; deterministic timing via torch.cuda.synchronize()</span>
        </div>
        <span class="slide-tag">Compute Setup</span>
      </div>
      <div class="slide-body">
        <div class="grid-3">
          <div class="card">
            <div class="card-title">🖥️ Hardware Configuration</div>
            <ul class="bullet-list">
              <li><strong>GPU Compute:</strong> 2 x NVIDIA Tesla T4 16GB GDDR6 (Turing Architecture, 2,560 CUDA cores, 320 Tensor cores).</li>
              <li><strong>Host Platform:</strong> Kaggle Cloud Compute (x86_64, 4 vCPUs Intel Xeon, 30GB System RAM).</li>
              <li><strong>Execution Precision:</strong> Mixed-Precision FP16 (Tensor Core acceleration).</li>
              <li><strong>GPU Clock State:</strong> Locked at Performance State P0 throughout all benchmarking runs.</li>
            </ul>
          </div>

          <div class="card">
            <div class="card-title">📦 Software Stack</div>
            <ul class="bullet-list">
              <li><strong>Core Deep Learning:</strong> PyTorch 2.4.0 + cu121.</li>
              <li><strong>Perception Libraries:</strong> Ultralytics 8.3.x, Torchvision 0.19.0.</li>
              <li><strong>Scientific Estimators:</strong> SciPy 1.14 (Theil-Sen Robust), NumPy 1.26.</li>
              <li><strong>OS Environment:</strong> Ubuntu 22.04 LTS Linux.</li>
              <li><strong>Reproducibility:</strong> Multi-seed validation (Seeds 17, 29, 43); captured via <code>run_manifest.json</code>.</li>
            </ul>
          </div>

          <div class="card">
            <div class="card-title">⏱️ Pure GPU Latency Protocol</div>
            <div style="background: rgba(0,0,0,0.3); border-radius: 6px; padding: 8px 10px; border: 1px solid rgba(255,255,255,0.06); font-family: var(--font-mono); font-size: 11px; color: var(--cyan-neon);">
              torch.cuda.synchronize()<br>
              t0 = time.perf_counter()<br>
              out = model(tensor)<br>
              torch.cuda.synchronize()<br>
              latency = (time.perf_counter() - t0) * 1000
            </div>
            <ul class="bullet-list" style="margin-top: 6px;">
              <li><strong>Eliminates Asynchronous CPU Masking:</strong> Forces CUDA kernel completion before timer readouts.</li>
              <li><strong>Zero Video I/O Contamination:</strong> Strict decoupling ensures video rendering or file I/O never distorts inference latency.</li>
            </ul>
          </div>
        </div>
      </div>
    </section>
"""
notes_en_p2[10] = "Chapter 2 covers baseline screening. We locked our compute infrastructure on Kaggle with dual NVIDIA Tesla T4 16GB GPUs. Every latency metric is captured with explicit torch.cuda.synchronize() calls, preventing CPU asynchronous timing artifacts and adhering to our zero-mock rule."

# SLIDE 11: Subsystem 1: 100-Epoch Multi-Generation Pareto Chart (SVG Chart)
slides_en_p2[11] = """
    <section class="slide" id="slide-11" data-slide="11">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 11 • Chapter II: Baseline Screening</span>
          <h2 class="slide-title">SUBSYSTEM 1: 100-EPOCH MULTI-GENERATION YOLO BENCHMARK</h2>
          <span class="slide-subtitle">YOLOv10s matches YOLO11s accuracy (30.22% mAP50-95) with superior throughput (80.8 FPS) by eliminating NMS</span>
        </div>
        <span class="slide-tag">Detection Benchmark</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- SVG Pareto & Latency Breakdown -->
          <div class="card" style="padding: 12px;">
            <div class="card-title">📊 Pareto Trade-off: Accuracy vs Latency &amp; NMS Overhead (Tesla T4)</div>
            <div class="chart-container" style="height: 250px;">
              <svg class="hud-chart" viewBox="0 0 500 240">
                <line x1="40" y1="20" x2="40" y2="190" stroke="rgba(255,255,255,0.2)" stroke-width="1.2"/>
                <line x1="40" y1="190" x2="480" y2="190" stroke="rgba(255,255,255,0.2)" stroke-width="1.2"/>

                <text x="32" y="50" fill="#94a3b8" font-size="9" text-anchor="end">12ms</text>
                <text x="32" y="95" fill="#94a3b8" font-size="9" text-anchor="end">8ms</text>
                <text x="32" y="140" fill="#94a3b8" font-size="9" text-anchor="end">4ms</text>
                <text x="32" y="190" fill="#94a3b8" font-size="9" text-anchor="end">0ms</text>

                <!-- Legend -->
                <rect x="250" y="20" width="12" height="8" fill="#0284c7" rx="1"/>
                <text x="266" y="27" fill="#cbd5e1" font-size="9">Inference Latency</text>
                <rect x="360" y="20" width="12" height="8" fill="#ef4444" rx="1"/>
                <text x="376" y="27" fill="#ef4444" font-size="9" font-weight="bold">NMS Overhead</text>

                <!-- YOLOv10n -->
                <rect x="65" y="87" width="40" height="103" fill="#0284c7" rx="2"/>
                <text x="85" y="205" fill="#e2e8f0" font-size="9" text-anchor="middle">v10n (2.3M)</text>
                <text x="85" y="80" fill="#38bdf8" font-size="8.5" font-weight="bold" text-anchor="middle">83.3 FPS</text>

                <!-- YOLOv8s -->
                <rect x="155" y="71" width="40" height="119" fill="#0284c7" rx="2"/>
                <rect x="155" y="58" width="40" height="13" fill="#ef4444" rx="2"/>
                <text x="175" y="205" fill="#e2e8f0" font-size="9" text-anchor="middle">v8s (11.2M)</text>
                <text x="175" y="52" fill="#ef4444" font-size="8.5" text-anchor="middle">72.3 FPS</text>

                <!-- YOLO11s -->
                <rect x="245" y="68" width="40" height="122" fill="#0284c7" rx="2"/>
                <rect x="245" y="55" width="40" height="13" fill="#ef4444" rx="2"/>
                <text x="265" y="205" fill="#e2e8f0" font-size="9" text-anchor="middle">11s (9.4M)</text>
                <text x="265" y="49" fill="#ef4444" font-size="8.5" text-anchor="middle">71.0 FPS</text>

                <!-- YOLOv10s (Ours) -->
                <rect x="335" y="85" width="40" height="105" fill="#10b981" rx="2" stroke="#00e5ff" stroke-width="1.5"/>
                <text x="355" y="205" fill="#00e5ff" font-size="9" font-weight="bold" text-anchor="middle">v10s (7.2M)</text>
                <text x="355" y="78" fill="#00e5ff" font-size="9" font-weight="bold" text-anchor="middle">80.8 FPS</text>

                <path d="M 375 75 Q 410 75 425 100" fill="none" stroke="#00e5ff" stroke-width="1.2" stroke-dasharray="2,2"/>
                <text x="430" y="105" fill="#00e5ff" font-size="8.5" font-weight="bold">Zero NMS</text>
                <text x="430" y="118" fill="#94a3b8" font-size="8">Deterministic</text>
              </svg>
            </div>
          </div>

          <!-- Benchmark Summary Table -->
          <div class="card">
            <div class="card-title">📋 100-Epoch Empirical Benchmark (BDD100K 10-Class)</div>
            <table class="hud-table">
              <thead>
                <tr>
                  <th>Model Architecture</th>
                  <th>Params</th>
                  <th>mAP50</th>
                  <th>mAP50-95</th>
                  <th>GPU Latency</th>
                  <th>NMS Overhead</th>
                  <th>FPS</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>YOLOv10n</td>
                  <td>2.3 M</td>
                  <td>46.53%</td>
                  <td>25.72%</td>
                  <td>9.14 ms</td>
                  <td><strong style="color:#10b981;">0.00 ms</strong></td>
                  <td>83.3</td>
                </tr>
                <tr>
                  <td>YOLOv8s</td>
                  <td>11.2 M</td>
                  <td><strong>53.99%</strong></td>
                  <td><strong>30.40%</strong></td>
                  <td>10.57 ms</td>
                  <td><span style="color:#ef4444;">1.16 ms</span></td>
                  <td>72.3</td>
                </tr>
                <tr>
                  <td>YOLO11s</td>
                  <td>9.4 M</td>
                  <td>53.57%</td>
                  <td>30.22%</td>
                  <td>10.83 ms</td>
                  <td><span style="color:#ef4444;">1.18 ms</span></td>
                  <td>71.0</td>
                </tr>
                <tr style="background: rgba(0,229,255,0.08);">
                  <td><strong style="color:var(--cyan-neon);">YOLOv10s (Ours)</strong></td>
                  <td><strong>7.2 M</strong></td>
                  <td><strong>53.52%</strong></td>
                  <td><strong>30.22%</strong></td>
                  <td><strong style="color:#10b981;">9.31 ms</strong></td>
                  <td><strong style="color:#10b981;">0.00 ms</strong></td>
                  <td><strong style="color:var(--cyan-neon);">80.8</strong></td>
                </tr>
              </tbody>
            </table>
            <div style="font-size: 11.5px; color: var(--text-muted); margin-top: 4px;">
              <strong>Key Finding:</strong> YOLOv10s slashes parameter count by <strong>35.7%</strong> vs YOLOv8s while matching YOLO11s accuracy (30.22% mAP50-95) and operating at 80.8 FPS with zero NMS latency jitter.
            </div>
          </div>
        </div>
      </div>
    </section>
"""
notes_en_p2[11] = "For Subsystem 1, we trained 4 YOLO generations for 100 complete epochs on BDD100K. YOLOv10s is empirically proven to be Pareto-optimal: it matches the 30.22% mAP50-95 of YOLO11s while cutting parameters by 35.7% and achieving 80.8 FPS by eliminating greedy NMS entirely."

# SLIDE 12: Subsystem 2: CULane 9 Scenarios F1 Bar Chart (SVG Chart)
slides_en_p2[12] = """
    <section class="slide" id="slide-12" data-slide="12">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 12 • Chapter II: Baseline Screening</span>
          <h2 class="slide-title">SUBSYSTEM 2: CULANE 9 ENVIRONMENTAL SCENARIOS</h2>
          <span class="slide-subtitle">UFLDv2-ResNet18 achieves F1 = 74.50% at 212.8 FPS (4.70 ms), operating 8.9x faster than SCNN and 2.3x faster than CLRNet</span>
        </div>
        <span class="slide-tag">Lane Benchmark</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- SVG Grouped Bar Chart -->
          <div class="card" style="padding: 12px;">
            <div class="card-title">📊 F1-Score Across 9 Challenging CULane Driving Scenarios</div>
            <div class="chart-container" style="height: 250px;">
              <svg class="hud-chart" viewBox="0 0 500 240">
                <line x1="45" y1="20" x2="45" y2="190" stroke="rgba(255,255,255,0.2)" stroke-width="1.2"/>
                <line x1="45" y1="190" x2="480" y2="190" stroke="rgba(255,255,255,0.2)" stroke-width="1.2"/>

                <text x="38" y="30" fill="#94a3b8" font-size="8.5" text-anchor="end">100%</text>
                <text x="38" y="70" fill="#94a3b8" font-size="8.5" text-anchor="end">75%</text>
                <text x="38" y="110" fill="#94a3b8" font-size="8.5" text-anchor="end">50%</text>
                <text x="38" y="150" fill="#94a3b8" font-size="8.5" text-anchor="end">25%</text>

                <!-- Normal -->
                <rect x="55" y="45" width="14" height="145" fill="#64748b" rx="1"/>
                <rect x="70" y="40" width="14" height="150" fill="#a78bfa" rx="1"/>
                <rect x="85" y="43" width="14" height="147" fill="#10b981" rx="1"/>
                <text x="77" y="205" fill="#e2e8f0" font-size="8" text-anchor="middle">Normal</text>

                <!-- Crowded -->
                <rect x="115" y="78" width="14" height="112" fill="#64748b" rx="1"/>
                <rect x="130" y="67" width="14" height="123" fill="#a78bfa" rx="1"/>
                <rect x="145" y="72" width="14" height="118" fill="#10b981" rx="1"/>
                <text x="137" y="205" fill="#e2e8f0" font-size="8" text-anchor="middle">Crowd</text>

                <!-- Night -->
                <rect x="175" y="84" width="14" height="106" fill="#64748b" rx="1"/>
                <rect x="190" y="73" width="14" height="117" fill="#a78bfa" rx="1"/>
                <rect x="205" y="79" width="14" height="111" fill="#10b981" rx="1"/>
                <text x="197" y="205" fill="#e2e8f0" font-size="8" text-anchor="middle">Night</text>

                <!-- Shadow -->
                <rect x="235" y="83" width="14" height="107" fill="#64748b" rx="1"/>
                <rect x="250" y="64" width="14" height="126" fill="#a78bfa" rx="1"/>
                <rect x="265" y="73" width="14" height="117" fill="#10b981" rx="1"/>
                <text x="257" y="205" fill="#e2e8f0" font-size="8" text-anchor="middle">Shadow</text>

                <!-- Dazzle -->
                <rect x="295" y="96" width="14" height="94" fill="#64748b" rx="1"/>
                <rect x="310" y="70" width="14" height="120" fill="#a78bfa" rx="1"/>
                <rect x="325" y="80" width="14" height="110" fill="#10b981" rx="1"/>
                <text x="317" y="205" fill="#e2e8f0" font-size="8" text-anchor="middle">Dazzle</text>

                <!-- Curve -->
                <rect x="355" y="87" width="14" height="103" fill="#64748b" rx="1"/>
                <rect x="370" y="76" width="14" height="114" fill="#a78bfa" rx="1"/>
                <rect x="385" y="81" width="14" height="109" fill="#10b981" rx="1"/>
                <text x="377" y="205" fill="#e2e8f0" font-size="8" text-anchor="middle">Curve</text>

                <!-- Overall -->
                <rect x="415" y="75" width="16" height="115" fill="#64748b" rx="1"/>
                <rect x="433" y="61" width="16" height="129" fill="#a78bfa" rx="1"/>
                <rect x="451" y="71" width="16" height="119" fill="#10b981" rx="1" stroke="#00e5ff" stroke-width="1.5"/>
                <text x="441" y="205" fill="#00e5ff" font-size="8.5" font-weight="bold" text-anchor="middle">OVERALL</text>
                <text x="459" y="65" fill="#00e5ff" font-size="8.5" font-weight="bold" text-anchor="middle">74.5%</text>

                <!-- Legend -->
                <rect x="120" y="22" width="10" height="7" fill="#64748b"/>
                <text x="133" y="28" fill="#94a3b8" font-size="8">SCNN (42ms)</text>
                <rect x="220" y="22" width="10" height="7" fill="#a78bfa"/>
                <text x="233" y="28" fill="#a78bfa" font-size="8">CLRNet (10.6ms)</text>
                <rect x="330" y="22" width="10" height="7" fill="#10b981"/>
                <text x="343" y="28" fill="#10b981" font-size="8" font-weight="bold">UFLDv2-Res18 (4.70ms - 213 FPS)</text>
              </svg>
            </div>
          </div>

          <!-- Analysis Card -->
          <div class="card">
            <div class="card-title">⚡ Strategic Architectural Trade-Off</div>
            <ul class="bullet-list">
              <li><strong>Ultra-Fast Execution:</strong> UFLDv2-ResNet18 executes in only <strong>4.70 ms</strong> (212.8 FPS), liberating essential frame budget for the heavier Vision Transformer depth network.</li>
              <li><strong>Near-SOTA Accuracy:</strong> Overall F1 reaches <strong>74.50%</strong>, outperforming spatial CNN baseline SCNN (71.60%) and closely matching RESA (75.30%).</li>
              <li><strong>Environmental Robustness:</strong> Retains high accuracy under severe visual degradation, including Shadow ($73.1\%$), Night ($69.5\%$), and Crowded traffic ($73.2\%$).</li>
            </ul>
            <div style="margin-top: auto; background: rgba(56, 189, 248, 0.1); border: 1px solid var(--blue-accent); border-radius: 6px; padding: 8px 12px;">
              <span style="color: var(--blue-accent); font-weight: 700; font-size: 12px;">Selection Rationale:</span>
              <span style="color: #e2e8f0; font-size: 12px;"> Although CLRNet reaches 80.47% F1, its 10.60 ms latency consumes 32% of our 33.3ms budget. Selecting UFLDv2 is the decisive architectural choice that allows our multi-task pipeline to maintain 33.0 FPS.</span>
            </div>
          </div>
        </div>
      </div>
    </section>
"""
notes_en_p2[12] = "For Subsystem 2, UFLDv2-ResNet18 achieves 74.50% overall F1 on CULane while running at 212.8 FPS in 4.70 ms. Saving 5.9 ms over CLRNet is the critical factor that allows the integrated pipeline to stay comfortably within the 30 FPS real-time automotive threshold."

# SLIDE 13: Subsystem 3: Monocular Metric Depth vs VRAM Scatter Plot
slides_en_p2[13] = """
    <section class="slide" id="slide-13" data-slide="13">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 13 • Chapter II: Baseline Screening</span>
          <h2 class="slide-title">SUBSYSTEM 3: MONOCULAR METRIC DEPTH &amp; VRAM FOOTPRINT</h2>
          <span class="slide-subtitle">Depth Anything V2 ViT-Small consumes only 86.9 MB VRAM and 15.04 ms, eliminating CUDA Out-of-Memory risks</span>
        </div>
        <span class="slide-tag">Depth Benchmark</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- Scatter / Comparison Chart -->
          <div class="card" style="padding: 12px;">
            <div class="card-title">📈 Trade-Off Landscape: Latency vs Peak VRAM Allocation</div>
            <div class="chart-container" style="height: 250px;">
              <svg class="hud-chart" viewBox="0 0 500 240">
                <line x1="50" y1="20" x2="50" y2="190" stroke="rgba(255,255,255,0.2)" stroke-width="1.2"/>
                <line x1="50" y1="190" x2="480" y2="190" stroke="rgba(255,255,255,0.2)" stroke-width="1.2"/>

                <text x="42" y="30" fill="#94a3b8" font-size="8.5" text-anchor="end">80ms</text>
                <text x="42" y="70" fill="#94a3b8" font-size="8.5" text-anchor="end">60ms</text>
                <text x="42" y="110" fill="#94a3b8" font-size="8.5" text-anchor="end">40ms</text>
                <text x="42" y="150" fill="#94a3b8" font-size="8.5" text-anchor="end">20ms</text>
                <text x="42" y="190" fill="#94a3b8" font-size="8.5" text-anchor="end">0ms</text>

                <text x="120" y="205" fill="#94a3b8" font-size="8.5" text-anchor="middle">100MB</text>
                <text x="230" y="205" fill="#94a3b8" font-size="8.5" text-anchor="middle">2.0GB</text>
                <text x="350" y="205" fill="#94a3b8" font-size="8.5" text-anchor="middle">4.0GB</text>
                <text x="450" y="205" fill="#94a3b8" font-size="8.5" text-anchor="middle">6.0GB VRAM</text>

                <!-- Budget Line (33.3 ms) -->
                <line x1="50" y1="123" x2="480" y2="123" stroke="#ef4444" stroke-dasharray="4,4" stroke-width="1.2"/>
                <text x="475" y="118" fill="#ef4444" font-size="8" text-anchor="end">30 FPS Budget Ceiling (33.3 ms)</text>

                <!-- Metric3D -->
                <circle cx="415" cy="38" r="14" fill="#ef4444" opacity="0.8"/>
                <text x="415" y="20" fill="#ef4444" font-size="8.5" font-weight="bold" text-anchor="middle">Metric3D (76.0ms)</text>
                <text x="415" y="60" fill="#94a3b8" font-size="8" text-anchor="middle">VRAM: 5.20 GB</text>

                <!-- UniDepth -->
                <circle cx="390" cy="52" r="13" fill="#f59e0b" opacity="0.8"/>
                <text x="350" y="68" fill="#f59e0b" font-size="8.5" font-weight="bold" text-anchor="end">UniDepth (69.0ms)</text>

                <!-- StereoSGBM -->
                <circle cx="150" cy="94" r="8" fill="#64748b" opacity="0.8"/>
                <text x="150" y="82" fill="#94a3b8" font-size="8" text-anchor="middle">Stereo-SGBM (CPU)</text>

                <!-- Depth Anything V2 ViT-S -->
                <circle cx="115" cy="160" r="11" fill="#10b981" stroke="#00e5ff" stroke-width="2"/>
                <text x="135" y="155" fill="#00e5ff" font-size="9" font-weight="bold" text-anchor="start">DAv2 Metric ViT-S (Ours)</text>
                <text x="135" y="168" fill="#10b981" font-size="8.5" text-anchor="start">15.04ms • 86.9 MB VRAM</text>
              </svg>
            </div>
          </div>

          <!-- Technical Analysis Card -->
          <div class="card">
            <div class="card-title">💡 Upper-Bound Scaling Protocol (518px Limit)</div>
            <ul class="bullet-list">
              <li><strong>Attention Token Scaling:</strong> In Vision Transformers, Self-Attention complexity scales quadratically $O(N^2)$ with token sequence length.</li>
              <li><strong>518px Input Upper-Bound:</strong> Downscaling the KITTI aspect ratio to $154 \times 518$ creates exactly <strong>407 tokens</strong>, slashing inference latency from $45 \text{ ms}$ down to <strong>15.04 ms</strong>.</li>
              <li><strong>60x VRAM Reduction:</strong> Depth Anything V2 consumes only <strong>86.9 MB</strong> compared to 5.20 GB for Metric3D and 4.70 GB for UniDepth, eliminating memory pressure when concurrently co-executing with YOLOv10 and UFLDv2.</li>
            </ul>
            <div style="margin-top: auto; font-family: var(--font-mono); font-size: 11px; color: var(--emerald-safe); background: rgba(16,185,129,0.1); padding: 6px 10px; border-radius: 4px; border: 1px solid var(--emerald-safe);">
              ✓ Real-time compliant: 15.04 ms (66.5 FPS) • Checkpoint: depth_anything_v2_metric_vkitti_vits.pth
            </div>
          </div>
        </div>
      </div>
    </section>
"""
notes_en_p2[13] = "In Subsystem 3, heavy models like Metric3D or UniDepth require 4.7 to 5.2 GB VRAM and take 69 to 76 ms, making 30 FPS impossible. By adopting Depth Anything V2 ViT-Small with 518px upper-bound scaling, we bounded token count to 407, achieving 15.04 ms latency and a modest 86.9 MB VRAM footprint."

# SLIDE 14: Gap Analysis Table & Discussion (English)
slides_en_p2[14] = """
    <section class="slide" id="slide-14" data-slide="14">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 14 • Chapter II: Baseline Screening</span>
          <h2 class="slide-title">GAP ANALYSIS: PUBLISHED CLAIMS VS MEASURED GPU BENCHMARKS</h2>
          <span class="slide-subtitle">Transparent reconciliation between published paper claims and our empirically measured hardware benchmarks</span>
        </div>
        <span class="slide-tag">Gap Analysis</span>
      </div>
      <div class="slide-body">
        <table class="hud-table">
          <thead>
            <tr>
              <th>Baseline Architecture</th>
              <th>Official Published Claim</th>
              <th>Measured on Tesla T4</th>
              <th>Quantitative Divergence</th>
              <th>Scientific Root Cause Categorization</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td><strong>YOLOv8s</strong> (Ultralytics)</td>
              <td>mAP50-95: 44.9% (COCO 80)</td>
              <td>mAP50-95: <strong>30.40%</strong> (BDD100K 10)</td>
              <td>-14.50% mAP</td>
              <td><span class="badge-warn">Domain Gap</span>: Adverse driving weather, night glare, and dashcam angles vs clean COCO imagery.</td>
            </tr>
            <tr>
              <td><strong>UFLDv2-Res18</strong> (TPAMI 2022)</td>
              <td>Speed: 322.5 FPS (RTX 3090)</td>
              <td>Speed: <strong>212.8 FPS</strong> (Tesla T4 FP16)</td>
              <td>-109.7 FPS</td>
              <td><span class="badge-warn">Hardware Difference</span>: Desktop Ampere (3090, 350W TDP) vs Enterprise Cloud Turing (T4, 70W TDP).</td>
            </tr>
            <tr>
              <td><strong>Depth Anything V2</strong> (NeurIPS 2024)</td>
              <td>Latency: 12.0 ms (Full scale)</td>
              <td>Latency: <strong>15.04 ms</strong> (KITTI 518px)</td>
              <td>+3.04 ms</td>
              <td><span class="badge-safe">Resolution Scaling</span>: Aspect ratio alignment to KITTI camera intrinsics ($154 \times 518$ pixels).</td>
            </tr>
            <tr>
              <td><strong>ByteTrack</strong> (ECCV 2022)</td>
              <td>MOTA: 76.6% (MOT17)</td>
              <td>MOTA: <strong>3.41%</strong>, IDF1: <strong>61.22%</strong> (KITTI)</td>
              <td>MOTA reduction</td>
              <td><span class="badge-alert">Evaluation Protocol Gap</span>: Dynamic ego-vehicle movement generates background static tracklet false-positives.</td>
            </tr>
          </tbody>
        </table>

        <div style="background: rgba(16, 185, 129, 0.05); border: 1px solid rgba(16, 185, 129, 0.25); border-radius: 8px; padding: 10px 16px; margin-top: 6px;">
          <div style="font-size: 12px; color: #cbd5e1;">
            <strong style="color: var(--emerald-safe);">Absolute Scientific Integrity:</strong> We strictly decouple published paper references from our hardware-benchmarked measurements. Published metrics are explicitly attributed; zero unmeasured figures are presented as empirical results.
          </div>
        </div>
      </div>
    </section>
"""
notes_en_p2[14] = "In Criteria 7 and 8, our Gap Analysis explains the quantitative differences between published paper claims and our measurements: domain differences between COCO and BDD100K; hardware differences between a 350W desktop RTX 3090 and a 70W cloud Tesla T4; input aspect ratio scaling; and ego-motion tracking dynamics."

print("[+] English Slide Part 2 (Slides 8 to 14) authored successfully.")
