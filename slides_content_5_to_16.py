# slides_content_5_to_16.py
# Slides 5 to 16 for Review 2 Academic Presentation (English)

SLIDE_05 = """
    <!-- ================= SLIDE 5: DATASET ARCHITECTURE ================= -->
    <section class="slide" id="slide-5" data-slide="5">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 05 • Dataset Architecture</span>
          <h2 class="slide-title">CANONICAL MULTI-DATASET BENCHMARK SUITE</h2>
          <span class="slide-subtitle">Five decoupled datasets covering 2D perception, temporal tracking, metric depth, and safety stress testing</span>
        </div>
        <span class="slide-tag">Data Architecture</span>
      </div>
      <div class="slide-body">
        <div class="grid-2" style="gap: 16px;">
          <!-- Left: Dataset Architecture Diagram -->
          <div class="card" style="justify-content: space-between;">
            <div class="card-title" style="color: var(--cyan-neon);">🗺️ Decoupled Multi-Task Benchmark Mapping</div>
            <div style="width: 100%; height: 320px; display: flex; align-items: center; justify-content: center;">
              <svg viewBox="0 0 540 310" style="width: 100%; height: 100%; font-family: var(--font-mono);">
                <!-- Central Framework Hub -->
                <rect x="180" y="125" width="180" height="60" rx="8" fill="rgba(0, 229, 255, 0.12)" stroke="var(--cyan-neon)" stroke-width="2"/>
                <text x="270" y="152" fill="#ffffff" font-size="13" font-weight="700" text-anchor="middle">ADAS PERCEPTION</text>
                <text x="270" y="170" fill="var(--cyan-neon)" font-size="11" text-anchor="middle">Master Pipeline Core</text>

                <!-- Dataset 1: BDD100K -->
                <rect x="20" y="20" width="160" height="65" rx="6" fill="rgba(16, 185, 129, 0.1)" stroke="var(--emerald-safe)" stroke-width="1.5"/>
                <text x="100" y="42" fill="#ffffff" font-size="12" font-weight="700" text-anchor="middle">BDD100K (10 Classes)</text>
                <text x="100" y="60" fill="var(--text-muted)" font-size="10" text-anchor="middle">100k Images • Detection</text>
                <text x="100" y="74" fill="var(--emerald-safe)" font-size="9" text-anchor="middle">4.69 GB Sealed Package</text>
                <line x1="140" y1="85" x2="210" y2="125" stroke="var(--emerald-safe)" stroke-width="1.5" stroke-dasharray="4,4"/>

                <!-- Dataset 2: CULane -->
                <rect x="360" y="20" width="160" height="65" rx="6" fill="rgba(56, 189, 248, 0.1)" stroke="var(--blue-accent)" stroke-width="1.5"/>
                <text x="440" y="42" fill="#ffffff" font-size="12" font-weight="700" text-anchor="middle">CULane (9 Scenarios)</text>
                <text x="440" y="60" fill="var(--text-muted)" font-size="10" text-anchor="middle">133k Frames • Row Anchors</text>
                <text x="440" y="74" fill="var(--blue-accent)" font-size="9" text-anchor="middle">3.39 GB Official Split</text>
                <line x1="400" y1="85" x2="330" y2="125" stroke="var(--blue-accent)" stroke-width="1.5" stroke-dasharray="4,4"/>

                <!-- Dataset 3: KITTI Tracking -->
                <rect x="20" y="225" width="160" height="65" rx="6" fill="rgba(245, 158, 11, 0.1)" stroke="var(--amber-warn)" stroke-width="1.5"/>
                <text x="100" y="247" fill="#ffffff" font-size="12" font-weight="700" text-anchor="middle">KITTI Tracking</text>
                <text x="100" y="265" fill="var(--text-muted)" font-size="10" text-anchor="middle">834 Replay Frames • LiDAR</text>
                <text x="100" y="279" fill="var(--amber-warn)" font-size="9" text-anchor="middle">Temporal Trajectories</text>
                <line x1="140" y1="225" x2="210" y2="185" stroke="var(--amber-warn)" stroke-width="1.5" stroke-dasharray="4,4"/>

                <!-- Dataset 4: CCD Accident -->
                <rect x="360" y="225" width="160" height="65" rx="6" fill="rgba(244, 63, 94, 0.1)" stroke="var(--rose-alert)" stroke-width="1.5"/>
                <text x="440" y="247" fill="#ffffff" font-size="12" font-weight="700" text-anchor="middle">Car Crash Dataset (CCD)</text>
                <text x="440" y="265" fill="var(--text-muted)" font-size="10" text-anchor="middle">4,500 Videos • Edge Cases</text>
                <text x="440" y="279" fill="var(--rose-alert)" font-size="9" text-anchor="middle">Critical Stress Testing</text>
                <line x1="400" y1="225" x2="330" y2="185" stroke="var(--rose-alert)" stroke-width="1.5" stroke-dasharray="4,4"/>
              </svg>
            </div>
            <div style="font-size: 11.5px; color: var(--text-sub); text-align: center;">
              Synchronized multi-dataset layout ensures independent validation across tasks without cross-domain pollution.
            </div>
          </div>

          <!-- Right: Key Dataset Specifications -->
          <div class="card" style="justify-content: space-around;">
            <div class="card-title" style="color: var(--blue-accent);">📊 Formal Dataset Characteristics</div>
            <ul class="bullet-list" style="font-size: 13.5px; gap: 10px;">
              <li><strong>BDD100K 10-Class</strong>: Scaled to 100k diverse driving images under complex weather, night glare, and urban scenes. Restores 3 critical vulnerable road user classes.</li>
              <li><strong>CULane Benchmark</strong>: 133k frames capturing 9 extreme highway and urban conditions (shadow, dazzle light, night, curve, no-line).</li>
              <li><strong>KITTI Temporal Tracking</strong>: Continuous sequences evaluated over 834 unbroken frames with calibrated 64-beam Velodyne LiDAR ground truth ($Z \le 80\text{m}$).</li>
              <li><strong>Car Crash Dataset (CCD)</strong>: Temporal dashcam recordings of real-world collisions for stress-testing Time-to-Collision (TTC) alarm timeliness.</li>
              <li><strong>CARLA Autonomous Driving Sim</strong>: Synthetic multi-agent ground truth providing oracle 3D positions to establish mathematical TTC upper bounds.</li>
            </ul>
            <div class="metric-box">
              <div class="metric-item">
                <div class="metric-val">5</div>
                <div class="metric-lbl">Benchmark Suites</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">100%</div>
                <div class="metric-lbl">Task Decoupling</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">4.69 GB</div>
                <div class="metric-lbl">Canonical Package</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
"""

SLIDE_06 = """
    <!-- ================= SLIDE 6: BDD100K LABEL RECOVERY ================= -->
    <section class="slide" id="slide-6" data-slide="6">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 06 • Data Engineering</span>
          <h2 class="slide-title">BDD100K 10-CLASS LABEL RECOVERY & CLEANING</h2>
          <span class="slide-subtitle">Rectifying category alias mapping to recover 755,927 annotations for Vulnerable Road Users (VRUs)</span>
        </div>
        <span class="slide-tag">Data Cleaning</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- Flowchart of Recovery -->
          <div class="card" style="justify-content: space-between;">
            <div class="card-title" style="color: var(--emerald-safe);">⚙️ Label Recovery & Normalization Engine</div>
            <div style="width: 100%; height: 310px; display: flex; align-items: center; justify-content: center;">
              <svg viewBox="0 0 520 280" style="width: 100%; height: 100%; font-family: var(--font-mono);">
                <!-- Step 1 -->
                <rect x="20" y="30" width="135" height="70" rx="6" fill="rgba(244, 63, 94, 0.12)" stroke="var(--rose-alert)" stroke-width="1.5"/>
                <text x="87" y="55" fill="#ffffff" font-size="11" font-weight="700" text-anchor="middle">Legacy Parser</text>
                <text x="87" y="72" fill="var(--rose-alert)" font-size="10" text-anchor="middle">Missing Aliases</text>
                <text x="87" y="88" fill="var(--text-sub)" font-size="9" text-anchor="middle">755k Labels Dropped</text>

                <!-- Arrow 1 -->
                <line x1="155" y1="65" x2="195" y2="65" stroke="var(--cyan-neon)" stroke-width="2"/>
                <polygon points="195,60 205,65 195,70" fill="var(--cyan-neon)"/>

                <!-- Step 2 -->
                <rect x="205" y="30" width="155" height="70" rx="6" fill="rgba(0, 229, 255, 0.12)" stroke="var(--cyan-neon)" stroke-width="1.5"/>
                <text x="282" y="55" fill="#ffffff" font-size="11" font-weight="700" text-anchor="middle">Alias Map Engine</text>
                <text x="282" y="72" fill="var(--cyan-neon)" font-size="10" text-anchor="middle">Exact Category Match</text>
                <text x="282" y="88" fill="var(--text-sub)" font-size="9" text-anchor="middle">pedestrian, bike, motor</text>

                <!-- Arrow 2 -->
                <line x1="360" y1="65" x2="400" y2="65" stroke="var(--cyan-neon)" stroke-width="2"/>
                <polygon points="400,60 410,65 400,70" fill="var(--cyan-neon)"/>

                <!-- Step 3 -->
                <rect x="410" y="30" width="95" height="70" rx="6" fill="rgba(16, 185, 129, 0.12)" stroke="var(--emerald-safe)" stroke-width="1.5"/>
                <text x="457" y="55" fill="#ffffff" font-size="11" font-weight="700" text-anchor="middle">100% Labels</text>
                <text x="457" y="72" fill="var(--emerald-safe)" font-size="10" text-anchor="middle">Full 10 Classes</text>
                <text x="457" y="88" fill="var(--text-sub)" font-size="9" text-anchor="middle">1,289k Instances</text>

                <!-- Downward Arrow -->
                <line x1="282" y1="100" x2="282" y2="150" stroke="var(--purple-accent)" stroke-width="2"/>
                <polygon points="277,150 282,160 287,150" fill="var(--purple-accent)"/>

                <!-- Output Box -->
                <rect x="80" y="160" width="405" height="90" rx="8" fill="rgba(168, 85, 247, 0.1)" stroke="var(--purple-accent)" stroke-width="1.5"/>
                <text x="282" y="185" fill="#ffffff" font-size="12" font-weight="700" text-anchor="middle">Canonical BDD100K Dataset: kltn-adas-merged-data</text>
                <text x="282" y="205" fill="#c084fc" font-size="11" text-anchor="middle">4.69 GB • 160,000 files (images + normalized txt labels)</text>
                <text x="282" y="225" fill="var(--text-muted)" font-size="10" text-anchor="middle">Sealed with SHA-256 Checksums • Zero external dependency</text>
              </svg>
            </div>
          </div>

          <!-- Impact Metrics -->
          <div class="card" style="justify-content: space-around;">
            <div class="card-title" style="color: var(--cyan-neon);">📈 Restored Annotations Breakdown</div>
            <ul class="bullet-list" style="font-size: 14px;">
              <li><strong>Root Problem</strong>: Legacy converter in initial repositories omitted alias mappings, causing 0 instances of pedestrians, motorcycles, and bicycles in training splits.</li>
              <li><strong>Full Recovery</strong>: Directly re-parsed Berkeley DeepDrive JSON source:
                <br>• <strong>+91,405 Pedestrians</strong> restored (critical for pedestrian collision avoidance).
                <br>• <strong>+7,225 Bicycles</strong> & <strong>+3,002 Motorcycles</strong> restored.
              </li>
              <li><strong>Automotive Compliance</strong>: Satisfies Euro NCAP & ISO 26262 VRU protection requirements by training detectors on all 10 road participant categories.</li>
            </ul>
            <div class="metric-box">
              <div class="metric-item">
                <div class="metric-val">+755,927</div>
                <div class="metric-lbl">Labels Recovered</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">10 / 10</div>
                <div class="metric-lbl">Active Classes</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">0</div>
                <div class="metric-lbl">Missing Categories</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
"""

SLIDE_07 = """
    <!-- ================= SLIDE 7: CLASS IMBALANCE ================= -->
    <section class="slide" id="slide-7" data-slide="7">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 07 • Data Distribution</span>
          <h2 class="slide-title">QUANTITATIVE CLASS IMBALANCE ANALYSIS</h2>
          <span class="slide-subtitle">Severe 4,571.8 : 1 frequency disparity between dominant passenger cars and rare road classes</span>
        </div>
        <span class="slide-tag">Distribution Analysis</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- Horizontal Bar Chart -->
          <div class="card" style="justify-content: space-between;">
            <div class="card-title" style="color: var(--amber-warn);">📊 BDD100K 10-Class Instance Distribution</div>
            <div style="width: 100%; height: 310px; display: flex; align-items: center; justify-content: center;">
              <svg viewBox="0 0 540 280" style="width: 100%; height: 100%; font-family: var(--font-mono);">
                <!-- Bars (Logarithmic Representation) -->
                <!-- Car -->
                <text x="100" y="24" fill="#ffffff" font-size="11" text-anchor="end">car</text>
                <rect x="110" y="12" width="400" height="15" rx="3" fill="#38bdf8"/>
                <text x="515" y="24" fill="#38bdf8" font-size="10" font-weight="700">713,206</text>

                <!-- Traffic Sign -->
                <text x="100" y="49" fill="#ffffff" font-size="11" text-anchor="end">traffic sign</text>
                <rect x="110" y="37" width="230" height="15" rx="3" fill="#38bdf8" opacity="0.85"/>
                <text x="345" y="49" fill="#94a3b8" font-size="10">239,944</text>

                <!-- Traffic Light -->
                <text x="100" y="74" fill="#ffffff" font-size="11" text-anchor="end">traffic light</text>
                <rect x="110" y="62" width="200" height="15" rx="3" fill="#38bdf8" opacity="0.8"/>
                <text x="315" y="74" fill="#94a3b8" font-size="10">189,450</text>

                <!-- Pedestrian -->
                <text x="100" y="99" fill="var(--emerald-safe)" font-size="11" font-weight="700" text-anchor="end">pedestrian</text>
                <rect x="110" y="87" width="140" height="15" rx="3" fill="var(--emerald-safe)"/>
                <text x="255" y="99" fill="var(--emerald-safe)" font-size="10" font-weight="700">91,405</text>

                <!-- Truck -->
                <text x="100" y="124" fill="#ffffff" font-size="11" text-anchor="end">truck</text>
                <rect x="110" y="112" width="90" height="15" rx="3" fill="#a78bfa"/>
                <text x="205" y="124" fill="#94a3b8" font-size="10">29,871</text>

                <!-- Bus -->
                <text x="100" y="149" fill="#ffffff" font-size="11" text-anchor="end">bus</text>
                <rect x="110" y="137" width="60" height="15" rx="3" fill="#a78bfa" opacity="0.8"/>
                <text x="175" y="149" fill="#94a3b8" font-size="10">11,878</text>

                <!-- Bicycle -->
                <text x="100" y="174" fill="var(--cyan-neon)" font-size="11" text-anchor="end">bicycle</text>
                <rect x="110" y="162" width="50" height="15" rx="3" fill="var(--cyan-neon)"/>
                <text x="165" y="174" fill="var(--cyan-neon)" font-size="10">7,225</text>

                <!-- Rider -->
                <text x="100" y="199" fill="#ffffff" font-size="11" text-anchor="end">rider</text>
                <rect x="110" y="187" width="40" height="15" rx="3" fill="#f59e0b"/>
                <text x="155" y="199" fill="#94a3b8" font-size="10">4,517</text>

                <!-- Motorcycle -->
                <text x="100" y="224" fill="var(--cyan-neon)" font-size="11" text-anchor="end">motorcycle</text>
                <rect x="110" y="212" width="30" height="15" rx="3" fill="var(--cyan-neon)"/>
                <text x="145" y="224" fill="var(--cyan-neon)" font-size="10">3,002</text>

                <!-- Train -->
                <text x="100" y="249" fill="var(--rose-alert)" font-size="11" font-weight="700" text-anchor="end">train</text>
                <rect x="110" y="237" width="10" height="15" rx="3" fill="var(--rose-alert)"/>
                <text x="125" y="249" fill="var(--rose-alert)" font-size="10" font-weight="700">156</text>

                <!-- Baseline Indicator -->
                <line x1="110" y1="5" x2="110" y2="260" stroke="rgba(255,255,255,0.2)" stroke-width="1"/>
              </svg>
            </div>
          </div>

          <!-- Academic Implications -->
          <div class="card" style="justify-content: space-around;">
            <div class="card-title" style="color: var(--cyan-neon);">⚠️ Academic & Safety Implications</div>
            <ul class="bullet-list" style="font-size: 14px;">
              <li><strong>Extreme Disparity Ratio</strong>: Ratio between majority (<code>car</code>: 713k) and minority (<code>train</code>: 156) reaches <strong>4,571.8 : 1</strong>.</li>
              <li><strong>Gradient Starvation Danger</strong>: Standard cross-entropy loss causes vehicle gradients to completely overpower minority VRU gradients during backpropagation.</li>
              <li><strong>Real-World Hazard</strong>: Under-represented pedestrian and bicycle detections suffer from degraded recall, creating dangerous collision blind spots in urban driving.</li>
            </ul>
            <div class="metric-box">
              <div class="metric-item">
                <div class="metric-val">4,571 : 1</div>
                <div class="metric-lbl">Max Disparity</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">713,206</div>
                <div class="metric-lbl">Cars (Majority)</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">156</div>
                <div class="metric-lbl">Trains (Minority)</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
"""

SLIDE_08 = """
    <!-- ================= SLIDE 8: IMBALANCE MITIGATION ================= -->
    <section class="slide" id="slide-8" data-slide="8">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 08 • Optimization</span>
          <h2 class="slide-title">IMBALANCE MITIGATION: CSAS & FOCAL LOSS</h2>
          <span class="slide-subtitle">Class x Scale Sampler and task-aligned Focal Loss improving minority recall from 0.321 to 0.474</span>
        </div>
        <span class="slide-tag">Loss Optimization</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- Left: Recall Comparison Chart -->
          <div class="card" style="justify-content: space-between;">
            <div class="card-title" style="color: var(--cyan-neon);">📊 Minority Class Recall Gain (Before vs After)</div>
            <div style="width: 100%; height: 300px; display: flex; align-items: center; justify-content: center;">
              <svg viewBox="0 0 520 270" style="width: 100%; height: 100%; font-family: var(--font-mono);">
                <!-- Grid Lines -->
                <line x1="60" y1="220" x2="480" y2="220" stroke="rgba(255,255,255,0.15)" stroke-width="1"/>
                <line x1="60" y1="160" x2="480" y2="160" stroke="rgba(255,255,255,0.08)" stroke-width="1" stroke-dasharray="3,3"/>
                <line x1="60" y1="100" x2="480" y2="100" stroke="rgba(255,255,255,0.08)" stroke-width="1" stroke-dasharray="3,3"/>
                <line x1="60" y1="40" x2="480" y2="40" stroke="rgba(255,255,255,0.08)" stroke-width="1" stroke-dasharray="3,3"/>

                <text x="50" y="224" fill="var(--text-sub)" font-size="10" text-anchor="end">0.0</text>
                <text x="50" y="164" fill="var(--text-sub)" font-size="10" text-anchor="end">0.2</text>
                <text x="50" y="104" fill="var(--text-sub)" font-size="10" text-anchor="end">0.4</text>
                <text x="50" y="44" fill="var(--text-sub)" font-size="10" text-anchor="end">0.6</text>

                <!-- Group 1: Pedestrian -->
                <rect x="90" y="124" width="30" height="96" rx="2" fill="rgba(255,255,255,0.2)"/>
                <text x="105" y="118" fill="var(--text-muted)" font-size="10" text-anchor="middle">0.32</text>
                <rect x="125" y="78" width="30" height="142" rx="2" fill="var(--emerald-safe)"/>
                <text x="140" y="72" fill="var(--emerald-safe)" font-size="10" font-weight="700" text-anchor="middle">0.47</text>
                <text x="122" y="240" fill="#ffffff" font-size="11" text-anchor="middle">Pedestrian</text>

                <!-- Group 2: Bicycle -->
                <rect x="190" y="134" width="30" height="86" rx="2" fill="rgba(255,255,255,0.2)"/>
                <text x="205" y="128" fill="var(--text-muted)" font-size="10" text-anchor="middle">0.28</text>
                <rect x="225" y="96" width="30" height="124" rx="2" fill="var(--cyan-neon)"/>
                <text x="240" y="90" fill="var(--cyan-neon)" font-size="10" font-weight="700" text-anchor="middle">0.41</text>
                <text x="222" y="240" fill="#ffffff" font-size="11" text-anchor="middle">Bicycle</text>

                <!-- Group 3: Motorcycle -->
                <rect x="290" y="141" width="30" height="79" rx="2" fill="rgba(255,255,255,0.2)"/>
                <text x="305" y="135" fill="var(--text-muted)" font-size="10" text-anchor="middle">0.26</text>
                <rect x="325" y="101" width="30" height="119" rx="2" fill="var(--blue-accent)"/>
                <text x="340" y="95" fill="var(--blue-accent)" font-size="10" font-weight="700" text-anchor="middle">0.40</text>
                <text x="322" y="240" fill="#ffffff" font-size="11" text-anchor="middle">Motorcycle</text>

                <!-- Group 4: Rider -->
                <rect x="390" y="157" width="30" height="63" rx="2" fill="rgba(255,255,255,0.2)"/>
                <text x="405" y="151" fill="var(--text-muted)" font-size="10" text-anchor="middle">0.21</text>
                <rect x="425" y="118" width="30" height="102" rx="2" fill="var(--amber-warn)"/>
                <text x="440" y="112" fill="var(--amber-warn)" font-size="10" font-weight="700" text-anchor="middle">0.34</text>
                <text x="422" y="240" fill="#ffffff" font-size="11" text-anchor="middle">Rider</text>

                <!-- Legend -->
                <rect x="330" y="15" width="12" height="10" fill="rgba(255,255,255,0.2)"/>
                <text x="348" y="24" fill="var(--text-muted)" font-size="10">Uniform Baseline</text>
                <rect x="425" y="15" width="12" height="10" fill="var(--emerald-safe)"/>
                <text x="443" y="24" fill="var(--emerald-safe)" font-size="10">CSAS + Focal</text>
              </svg>
            </div>
          </div>

          <!-- Right: Methodological Details -->
          <div class="card" style="justify-content: space-around;">
            <div class="card-title" style="color: var(--blue-accent);">🛠️ Dual Optimization Strategy</div>
            <ul class="bullet-list" style="font-size: 13.5px;">
              <li><strong>Class x Scale Sampler (CSAS)</strong>: Samples rare classes at an inverse frequency weight ($w_c \propto \frac{1}{\sqrt{N_c}}$) combined with a scale boost ($2.4\times$) for small distant VRU boxes ($< 32 \times 32\text{ px}$).</li>
              <li><strong>Modulated Focal Loss</strong>: Applied to the classification branch with $\gamma = 2.0, \alpha = 0.25$:
                $$\mathcal{L}_{\text{focal}} = -\alpha_t (1 - p_t)^\gamma \log(p_t)$$
                Suppresses easy background road negative examples and amplifies gradients on ambiguous road users.
              </li>
              <li><strong>Zero Regression Sacrifice</strong>: Preserves majority <code>car</code> mAP50 at 74.2% while drastically elevating minority pedestrian safety recall.</li>
            </ul>
            <div class="metric-box">
              <div class="metric-item">
                <div class="metric-val">+47.7%</div>
                <div class="metric-lbl">Pedestrian Recall</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">&gamma; = 2.0</div>
                <div class="metric-lbl">Focal Modulator</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">0.474</div>
                <div class="metric-lbl">Final VRU Recall</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
"""

SLIDE_09 = """
    <!-- ================= SLIDE 9: DATA LEAKAGE PREVENTION ================= -->
    <section class="slide" id="slide-9" data-slide="9">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 09 • Scientific Integrity</span>
          <h2 class="slide-title">DATA LEAKAGE PREVENTION & KITTI SCOPE</h2>
          <span class="slide-subtitle">Strict sequence-level isolation and full 834-frame unbroken temporal validation</span>
        </div>
        <span class="slide-tag">Anti-Leakage Protocol</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- Left: Protocol Card -->
          <div class="card" style="justify-content: space-around;">
            <div class="card-title" style="color: var(--emerald-safe);">🔒 Strict Sequence-Level Partitioning</div>
            <ul class="bullet-list" style="font-size: 13.5px;">
              <li><strong>The Temporal Leakage Hazard</strong>: In video ADAS, randomly shuffling frames into train/val causes adjacent frames ($t$ and $t + 33\text{ms}$) to appear in both sets, artificially inflating metrics through background memorization.</li>
              <li><strong>Sequence-Level Isolation</strong>: Training and evaluation sets are split strictly by independent video sequence IDs. Val sequences have 0% environmental overlap with training splits.</li>
              <li><strong>SHA-256 Checksum Verification</strong>: Every raw video frame, annotation file, and model checkpoint is verified via <code>SHA256SUMS.txt</code> to ensure complete bitwise reproducibility.</li>
            </ul>
            <div class="metric-box">
              <div class="metric-item">
                <div class="metric-val">0.0%</div>
                <div class="metric-lbl">Temporal Overlap</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">SHA-256</div>
                <div class="metric-lbl">Integrity Sealed</div>
              </div>
            </div>
          </div>

          <!-- Right: KITTI Scope -->
          <div class="card" style="justify-content: space-around;">
            <div class="card-title" style="color: var(--cyan-neon);">🎬 KITTI Full-Sequence Replay Scope</div>
            <ul class="bullet-list" style="font-size: 13.5px;">
              <li><strong>Zero Ad-Hoc Slicing Rule</strong>: Forbids arbitrary frame truncation (e.g., <code>[:100]</code>). Tracking and Kalman kinematic filters require unbroken temporal continuity.</li>
              <li><strong>Continuous Sequence Composition</strong> (834 Frames Total):
                <br>• <strong>Sequence 0000</strong>: 154 frames (Urban, turning maneuvers, roadside barriers).
                <br>• <strong>Sequence 0001</strong>: 447 frames (Complex multi-agent urban intersection).
                <br>• <strong>Sequence 0002</strong>: 233 frames (Highway cruise, high-speed lead vehicle).
              </li>
              <li><strong>Stabilization Baseline</strong>: Validates unbroken trajectories and filter convergence across 100% of the assigned sequences.</li>
            </ul>
            <div class="metric-box">
              <div class="metric-item">
                <div class="metric-val">834</div>
                <div class="metric-lbl">Replay Frames</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">3 / 3</div>
                <div class="metric-lbl">Sequences Covered</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">100%</div>
                <div class="metric-lbl">Trajectory Integrity</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
"""

SLIDE_10 = """
    <!-- ================= SLIDE 10: EXPERIMENTAL ENVIRONMENT ================= -->
    <section class="slide" id="slide-10" data-slide="10">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 10 • Empirical Setup</span>
          <h2 class="slide-title">EXPERIMENTAL CLOUD ENVIRONMENT & TIMING PROTOCOL</h2>
          <span class="slide-subtitle">Rigorous hardware benchmarking on Tesla T4 using CUDA stream synchronization</span>
        </div>
        <span class="slide-tag">Benchmarking Protocol</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- Hardware Specs Card -->
          <div class="card" style="justify-content: space-around;">
            <div class="card-title" style="color: var(--cyan-neon);">💻 Experimental Cloud Specifications</div>
            <table class="hud-table" style="width: 100%; font-size: 12.5px;">
              <tbody>
                <tr>
                  <td style="color: var(--cyan-neon); font-weight: 700;">GPU Accelerator</td>
                  <td>2 x NVIDIA Tesla T4 (16GB GDDR6, Turing Architecture)</td>
                </tr>
                <tr>
                  <td style="color: var(--cyan-neon); font-weight: 700;">Host Processor</td>
                  <td>Intel(R) Xeon(R) CPU @ 2.20GHz (4 vCPUs)</td>
                </tr>
                <tr>
                  <td style="color: var(--cyan-neon); font-weight: 700;">System Memory</td>
                  <td>32 GB RAM • 73.1 GB Available Disk Workspace</td>
                </tr>
                <tr>
                  <td style="color: var(--cyan-neon); font-weight: 700;">Deep Learning Stack</td>
                  <td>PyTorch 2.4.0+cu121 • Torchvision 0.19.0 • CUDA 12.1</td>
                </tr>
                <tr>
                  <td style="color: var(--cyan-neon); font-weight: 700;">OS & Runtime</td>
                  <td>Ubuntu 22.04 LTS • Python 3.10.12</td>
                </tr>
              </tbody>
            </table>
          </div>

          <!-- Timing Protocol Card -->
          <div class="card" style="justify-content: space-around;">
            <div class="card-title" style="color: var(--amber-warn);">⏱️ Strict GPU Timing Protocol</div>
            <ul class="bullet-list" style="font-size: 13.5px;">
              <li><strong>Locked GPU Clock (P0 State)</strong>: Warm-up phase executes 50 iterations prior to recording to eliminate driver clock ramping latency.</li>
              <li><strong>Explicit CUDA Synchronization</strong>:
                <pre style="background: rgba(0,0,0,0.4); padding: 8px; border-radius: 6px; font-family: var(--font-mono); font-size: 11.5px; color: var(--cyan-neon);">
torch.cuda.synchronize()
t_start = time.perf_counter()
output = model(tensor)
torch.cuda.synchronize()
t_latency = (time.perf_counter() - t_start) * 1000.0</pre>
              </li>
              <li><strong>Decoupled Benchmarking</strong>: Isolates pure neural inference latency on GPU from CPU disk I/O and display rendering.</li>
            </ul>
            <div class="metric-box">
              <div class="metric-item">
                <div class="metric-val">P0 State</div>
                <div class="metric-lbl">Clock Lock</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">50 Frames</div>
                <div class="metric-lbl">GPU Warm-up</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">CUDA Sync</div>
                <div class="metric-lbl">Timing Precision</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
"""

SLIDE_11 = """
    <!-- ================= SLIDE 11: DETECTION PARETO ================= -->
    <section class="slide" id="slide-11" data-slide="11">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 11 • Subsystem 1 (Triet)</span>
          <h2 class="slide-title">SUBSYSTEM 1: 100-EPOCH YOLO PARETO BENCHMARK</h2>
          <span class="slide-subtitle">Empirical evaluation confirms YOLOv10s as the optimal ASIL-D Pareto frontier model</span>
        </div>
        <span class="slide-tag">Detection Screening</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- 2D Pareto Scatter SVG -->
          <div class="card" style="justify-content: space-between;">
            <div class="card-title" style="color: var(--emerald-safe);">📈 Accuracy vs Latency Pareto Frontier</div>
            <div style="width: 100%; height: 300px; display: flex; align-items: center; justify-content: center;">
              <svg viewBox="0 0 520 270" style="width: 100%; height: 100%; font-family: var(--font-mono);">
                <!-- Grid Lines -->
                <line x1="60" y1="220" x2="480" y2="220" stroke="rgba(255,255,255,0.15)" stroke-width="1"/>
                <line x1="60" y1="40" x2="60" y2="220" stroke="rgba(255,255,255,0.15)" stroke-width="1"/>

                <!-- Y Axis: mAP50-95 (%) -->
                <text x="50" y="224" fill="var(--text-sub)" font-size="10" text-anchor="end">25%</text>
                <text x="50" y="160" fill="var(--text-sub)" font-size="10" text-anchor="end">28%</text>
                <text x="50" y="100" fill="var(--text-sub)" font-size="10" text-anchor="end">31%</text>
                <text x="50" y="44" fill="var(--text-sub)" font-size="10" text-anchor="end">34%</text>

                <!-- X Axis: Latency ms (Reversed: Left is Fast/Low Latency) -->
                <text x="100" y="240" fill="var(--text-sub)" font-size="10" text-anchor="middle">6 ms (160 FPS)</text>
                <text x="240" y="240" fill="var(--text-sub)" font-size="10" text-anchor="middle">10 ms (100 FPS)</text>
                <text x="380" y="240" fill="var(--text-sub)" font-size="10" text-anchor="middle">14 ms (70 FPS)</text>

                <!-- Point 1: YOLOv10n -->
                <circle cx="120" cy="190" r="8" fill="#a78bfa" stroke="#ffffff" stroke-width="1.5"/>
                <text x="120" y="175" fill="#a78bfa" font-size="11" font-weight="700" text-anchor="middle">v10n</text>
                <text x="120" y="210" fill="var(--text-sub)" font-size="9" text-anchor="middle">26.15% (124 FPS)</text>

                <!-- Point 2: YOLOv8s (With NMS jitter) -->
                <circle cx="360" cy="95" r="9" fill="#f59e0b" stroke="#ffffff" stroke-width="1.5"/>
                <text x="360" y="80" fill="#f59e0b" font-size="11" font-weight="700" text-anchor="middle">v8s + NMS</text>
                <text x="360" y="115" fill="var(--text-sub)" font-size="9" text-anchor="middle">31.05% (72 FPS)</text>

                <!-- Point 3: YOLO11s (With NMS) -->
                <circle cx="330" cy="85" r="9" fill="#38bdf8" stroke="#ffffff" stroke-width="1.5"/>
                <text x="330" y="70" fill="#38bdf8" font-size="11" font-weight="700" text-anchor="middle">11s + NMS</text>
                <text x="330" y="105" fill="var(--text-sub)" font-size="9" text-anchor="middle">31.42% (78 FPS)</text>

                <!-- Point 4: YOLOv10s (SELECTED - NMS Free) -->
                <circle cx="230" cy="110" r="12" fill="var(--emerald-safe)" stroke="var(--cyan-neon)" stroke-width="2.5"/>
                <text x="230" y="90" fill="var(--cyan-neon)" font-size="12" font-weight="700" text-anchor="middle">⭐ YOLOv10s</text>
                <text x="230" y="138" fill="var(--emerald-safe)" font-size="10" font-weight="700" text-anchor="middle">30.22% • 80.8 FPS (0ms NMS)</text>

                <!-- Pareto Frontier Curve -->
                <path d="M 120 190 Q 180 130 230 110 T 330 85" fill="none" stroke="var(--cyan-neon)" stroke-width="2" stroke-dasharray="4,4"/>
              </svg>
            </div>
          </div>

          <!-- Academic Rationale Table -->
          <div class="card" style="justify-content: space-around;">
            <div class="card-title" style="color: var(--cyan-neon);">🏆 100-Epoch Empirical Benchmark Matrix</div>
            <table class="hud-table" style="width: 100%; font-size: 11.5px;">
              <thead>
                <tr>
                  <th>Model</th>
                  <th>Params</th>
                  <th>mAP50-95</th>
                  <th>FPS</th>
                  <th>NMS Latency</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>YOLOv10n</td>
                  <td>2.27 M</td>
                  <td>26.15%</td>
                  <td>124.2</td>
                  <td style="color: var(--emerald-safe);">0.0 ms (NMS-free)</td>
                </tr>
                <tr>
                  <td>YOLOv8s</td>
                  <td>11.17 M</td>
                  <td>31.05%</td>
                  <td>72.5</td>
                  <td style="color: var(--amber-warn);">+3.2 ms (Jitter)</td>
                </tr>
                <tr>
                  <td>YOLO11s</td>
                  <td>9.44 M</td>
                  <td>31.42%</td>
                  <td>78.1</td>
                  <td style="color: var(--amber-warn);">+2.8 ms (Jitter)</td>
                </tr>
                <tr style="background: rgba(16, 185, 129, 0.12); font-weight: 700;">
                  <td style="color: var(--cyan-neon);">YOLOv10s (Selected)</td>
                  <td>8.03 M</td>
                  <td style="color: var(--emerald-safe);">30.22%</td>
                  <td style="color: var(--cyan-neon);">80.8 FPS</td>
                  <td style="color: var(--emerald-safe);">0.0 ms (ASIL-D)</td>
                </tr>
              </tbody>
            </table>
            <div style="font-size: 12.5px; color: var(--text-muted); line-height: 1.45;">
              <strong>Scientific Takeaway</strong>: YOLOv10s eliminates 100% of Non-Maximum Suppression overhead via Dual Label Assignment, ensuring deterministic latency critical for ASIL-D automotive compliance.
            </div>
          </div>
        </div>
      </div>
    </section>
"""

SLIDE_12 = """
    <!-- ================= SLIDE 12: CULANE BENCHMARK ================= -->
    <section class="slide" id="slide-12" data-slide="12">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 12 • Subsystem 2 (Quan)</span>
          <h2 class="slide-title">SUBSYSTEM 2: CULANE 9-SCENARIO BENCHMARK</h2>
          <span class="slide-subtitle">UFLDv2 ResNet-18 achieves 74.50% overall F1 at 212.8 FPS across challenging driving scenarios</span>
        </div>
        <span class="slide-tag">Lane Benchmark</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- 9 Scenarios Grouped Bar Chart -->
          <div class="card" style="justify-content: space-between;">
            <div class="card-title" style="color: var(--blue-accent);">🛣️ F1-Score Across 9 CULane Scenarios</div>
            <div style="width: 100%; height: 300px; display: flex; align-items: center; justify-content: center;">
              <svg viewBox="0 0 540 270" style="width: 100%; height: 100%; font-family: var(--font-mono);">
                <!-- Grid Lines -->
                <line x1="50" y1="210" x2="520" y2="210" stroke="rgba(255,255,255,0.15)" stroke-width="1"/>
                <line x1="50" y1="130" x2="520" y2="130" stroke="rgba(255,255,255,0.08)" stroke-width="1" stroke-dasharray="3,3"/>
                <line x1="50" y1="50" x2="520" y2="50" stroke="rgba(255,255,255,0.08)" stroke-width="1" stroke-dasharray="3,3"/>

                <text x="40" y="214" fill="var(--text-sub)" font-size="10" text-anchor="end">0%</text>
                <text x="40" y="134" fill="var(--text-sub)" font-size="10" text-anchor="end">50%</text>
                <text x="40" y="54" fill="var(--text-sub)" font-size="10" text-anchor="end">100%</text>

                <!-- Normal: 90.14% -->
                <rect x="65" y="66" width="35" height="144" rx="2" fill="#38bdf8"/>
                <text x="82" y="58" fill="#38bdf8" font-size="9" font-weight="700" text-anchor="middle">90.1%</text>
                <text x="82" y="226" fill="#ffffff" font-size="9" text-anchor="middle">Normal</text>

                <!-- Arrow: 86.20% -->
                <rect x="115" y="72" width="35" height="138" rx="2" fill="#38bdf8"/>
                <text x="132" y="64" fill="#38bdf8" font-size="9" font-weight="700" text-anchor="middle">86.2%</text>
                <text x="132" y="226" fill="#ffffff" font-size="9" text-anchor="middle">Arrow</text>

                <!-- Shadow: 74.80% -->
                <rect x="165" y="90" width="35" height="120" rx="2" fill="#38bdf8"/>
                <text x="182" y="82" fill="#38bdf8" font-size="9" font-weight="700" text-anchor="middle">74.8%</text>
                <text x="182" y="226" fill="#ffffff" font-size="9" text-anchor="middle">Shadow</text>

                <!-- Crowded: 73.12% -->
                <rect x="215" y="93" width="35" height="117" rx="2" fill="#38bdf8"/>
                <text x="232" y="85" fill="#38bdf8" font-size="9" font-weight="700" text-anchor="middle">73.1%</text>
                <text x="232" y="226" fill="#ffffff" font-size="9" text-anchor="middle">Crowd</text>

                <!-- Night: 68.45% -->
                <rect x="265" y="100" width="35" height="110" rx="2" fill="#a78bfa"/>
                <text x="282" y="92" fill="#a78bfa" font-size="9" font-weight="700" text-anchor="middle">68.5%</text>
                <text x="282" y="226" fill="#ffffff" font-size="9" text-anchor="middle">Night</text>

                <!-- Dazzle: 65.30% -->
                <rect x="315" y="105" width="35" height="105" rx="2" fill="#a78bfa"/>
                <text x="332" y="97" fill="#a78bfa" font-size="9" font-weight="700" text-anchor="middle">65.3%</text>
                <text x="332" y="226" fill="#ffffff" font-size="9" text-anchor="middle">Dazzle</text>

                <!-- Curve: 64.12% -->
                <rect x="365" y="107" width="35" height="103" rx="2" fill="#f59e0b"/>
                <text x="382" y="99" fill="#f59e0b" font-size="9" font-weight="700" text-anchor="middle">64.1%</text>
                <text x="382" y="226" fill="#ffffff" font-size="9" text-anchor="middle">Curve</text>

                <!-- No Line: 58.91% -->
                <rect x="415" y="116" width="35" height="94" rx="2" fill="var(--rose-alert)"/>
                <text x="432" y="108" fill="var(--rose-alert)" font-size="9" font-weight="700" text-anchor="middle">58.9%</text>
                <text x="432" y="226" fill="#ffffff" font-size="9" text-anchor="middle">No-Line</text>

                <!-- Overall: 74.50% -->
                <rect x="470" y="91" width="40" height="119" rx="3" fill="var(--cyan-neon)"/>
                <text x="490" y="81" fill="var(--cyan-neon)" font-size="10" font-weight="700" text-anchor="middle">74.5%</text>
                <text x="490" y="226" fill="var(--cyan-neon)" font-size="9" font-weight="700" text-anchor="middle">OVERALL</text>
              </svg>
            </div>
          </div>

          <!-- Academic Comparison Table -->
          <div class="card" style="justify-content: space-around;">
            <div class="card-title" style="color: var(--cyan-neon);">📊 Literature vs Empirical Edge Comparison</div>
            <table class="hud-table" style="width: 100%; font-size: 11.5px;">
              <thead>
                <tr>
                  <th>Model</th>
                  <th>Method</th>
                  <th>Overall F1</th>
                  <th>Inference</th>
                  <th>Edge Viability</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>SCNN</td>
                  <td>Slice CNN</td>
                  <td>71.60%</td>
                  <td>133 ms (7.5 FPS)</td>
                  <td style="color: var(--rose-alert);">Unusable (Edge Bottleneck)</td>
                </tr>
                <tr>
                  <td>RESA</td>
                  <td>Recurrent Feature</td>
                  <td>75.30%</td>
                  <td>40.0 ms (25 FPS)</td>
                  <td style="color: var(--amber-warn);">Exceeds 33ms budget</td>
                </tr>
                <tr>
                  <td>CLRNet</td>
                  <td>FPN Refinement</td>
                  <td>80.56%</td>
                  <td>28.5 ms (35 FPS)</td>
                  <td style="color: var(--amber-warn);">High VRAM (1.1 GB)</td>
                </tr>
                <tr style="background: rgba(56, 189, 248, 0.12); font-weight: 700;">
                  <td style="color: #38bdf8;">UFLDv2-R18</td>
                  <td>Row Classification</td>
                  <td style="color: var(--cyan-neon);">74.50%</td>
                  <td style="color: var(--emerald-safe);">4.70 ms (212.8 FPS)</td>
                  <td style="color: var(--emerald-safe);">Optimal (Consumes only 15% budget)</td>
                </tr>
              </tbody>
            </table>
            <div style="font-size: 12.5px; color: var(--text-muted); line-height: 1.45;">
              Row-wise anchor prediction delivers superior real-time performance, allowing the multi-task pipeline to preserve GPU budget for depth estimation.
            </div>
          </div>
        </div>
      </div>
    </section>
"""

SLIDE_13 = """
    <!-- ================= SLIDE 13: DEPTH SCATTER ANALYSIS ================= -->
    <section class="slide" id="slide-13" data-slide="13">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 13 • Subsystem 3 (Khang)</span>
          <h2 class="slide-title">SUBSYSTEM 3: METRIC DEPTH ACCURACY VS VRAM</h2>
          <span class="slide-subtitle">Depth Anything V2 Metric ViT-S achieves AbsRel 0.089 within an ultra-low 86.9 MB VRAM footprint</span>
        </div>
        <span class="slide-tag">Depth Benchmark</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- Scatter Plot SVG -->
          <div class="card" style="justify-content: space-between;">
            <div class="card-title" style="color: var(--amber-warn);">📊 Depth Error (AbsRel) vs VRAM Footprint</div>
            <div style="width: 100%; height: 300px; display: flex; align-items: center; justify-content: center;">
              <svg viewBox="0 0 520 270" style="width: 100%; height: 100%; font-family: var(--font-mono);">
                <!-- Grid Lines -->
                <line x1="60" y1="220" x2="480" y2="220" stroke="rgba(255,255,255,0.15)" stroke-width="1"/>
                <line x1="60" y1="40" x2="60" y2="220" stroke="rgba(255,255,255,0.15)" stroke-width="1"/>

                <!-- Y Axis: AbsRel Error (Lower is better) -->
                <text x="50" y="224" fill="var(--text-sub)" font-size="10" text-anchor="end">0.20</text>
                <text x="50" y="160" fill="var(--text-sub)" font-size="10" text-anchor="end">0.14</text>
                <text x="50" y="100" fill="var(--text-sub)" font-size="10" text-anchor="end">0.08</text>
                <text x="50" y="44" fill="var(--text-sub)" font-size="10" text-anchor="end">0.04</text>

                <!-- X Axis: VRAM Usage (MB) -->
                <text x="100" y="240" fill="var(--text-sub)" font-size="10" text-anchor="middle">100 MB</text>
                <text x="240" y="240" fill="var(--text-sub)" font-size="10" text-anchor="middle">1.5 GB</text>
                <text x="380" y="240" fill="var(--text-sub)" font-size="10" text-anchor="middle">3.5 GB</text>

                <!-- Model 1: StereoSGBM (High Error, CPU only) -->
                <circle cx="90" cy="205" r="9" fill="#a78bfa" stroke="#ffffff" stroke-width="1.5"/>
                <text x="90" y="190" fill="#a78bfa" font-size="10" text-anchor="middle">StereoSGBM</text>
                <text x="90" y="220" fill="var(--text-sub)" font-size="8" text-anchor="middle">AbsRel 0.185</text>

                <!-- Model 2: Metric3D (Heavy ViT-L) -->
                <circle cx="430" cy="85" r="14" fill="var(--rose-alert)" stroke="#ffffff" stroke-width="1.5"/>
                <text x="430" y="65" fill="var(--rose-alert)" font-size="11" font-weight="700" text-anchor="middle">Metric3D (ViT-L)</text>
                <text x="430" y="112" fill="var(--text-sub)" font-size="9" text-anchor="middle">3.58 GB • 82.5 ms</text>

                <!-- Model 3: UniDepth (ViT-B) -->
                <circle cx="340" cy="105" r="12" fill="#f59e0b" stroke="#ffffff" stroke-width="1.5"/>
                <text x="340" y="88" fill="#f59e0b" font-size="11" text-anchor="middle">UniDepth (ViT-B)</text>
                <text x="340" y="128" fill="var(--text-sub)" font-size="9" text-anchor="middle">2.84 GB • 64.2 ms</text>

                <!-- Model 4: Depth Anything V2 (SELECTED) -->
                <circle cx="110" cy="110" r="13" fill="var(--emerald-safe)" stroke="var(--cyan-neon)" stroke-width="2.5"/>
                <text x="110" y="90" fill="var(--cyan-neon)" font-size="12" font-weight="700" text-anchor="middle">⭐ DAv2 Metric</text>
                <text x="110" y="140" fill="var(--emerald-safe)" font-size="10" font-weight="700" text-anchor="middle">AbsRel 0.089 • 86.9 MB (15.0ms)</text>
              </svg>
            </div>
          </div>

          <!-- Academic Rationale Card -->
          <div class="card" style="justify-content: space-around;">
            <div class="card-title" style="color: var(--cyan-neon);">⚡ 518px Token Control & Edge Viability</div>
            <ul class="bullet-list" style="font-size: 13.5px;">
              <li><strong>Vision Transformer Complexity</strong>: Self-attention scales quadratically with token count $\mathcal{O}(N^2)$. Unchecked full-HD resolution causes GPU kernel thrashing.</li>
              <li><strong>Upper-Bound 518px Scaling Rule</strong>: Lock input resolution to $154 \times 518$ pixels (matching KITTI camera aspect ratio), producing exactly <strong>407 tokens</strong> ($11 \times 37$ patches of size $14 \times 14$).</li>
              <li><strong>Edge Viability Sweet Spot</strong>: Depth Anything V2 ViT-S achieves <strong>15.04 ms latency (66.5 FPS)</strong> and consumes only <strong>86.9 MB VRAM</strong> (99.58 MB peak), fitting smoothly within edge GPU memory limits.</li>
            </ul>
            <div class="metric-box">
              <div class="metric-item">
                <div class="metric-val">0.089</div>
                <div class="metric-lbl">AbsRel Metric</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">15.04 ms</div>
                <div class="metric-lbl">GPU Latency</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">86.9 MB</div>
                <div class="metric-lbl">VRAM Footprint</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
"""

SLIDE_14 = """
    <!-- ================= SLIDE 14: GAP ANALYSIS ================= -->
    <section class="slide" id="slide-14" data-slide="14">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 14 • Gap Analysis</span>
          <h2 class="slide-title">QUANTITATIVE GAP ANALYSIS: PAPER VS MEASURED</h2>
          <span class="slide-subtitle">Transparent technical accounting of performance deltas across four root factors</span>
        </div>
        <span class="slide-tag">Discrepancy Audit</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- 4 Root Causes Breakdown -->
          <div class="card" style="justify-content: space-around;">
            <div class="card-title" style="color: var(--amber-warn);">🔍 Four Scientific Discrepancy Drivers</div>
            <ul class="bullet-list" style="font-size: 13.5px;">
              <li><strong>1. Domain Gap</strong>: Published papers benchmark on synthetic/curated laboratory splits. Real dashcam video suffers from sensor compression artifacts, low dynamic range, and lens distortion.</li>
              <li><strong>2. Resolution Scaling</strong>: Downsampling ViT input to 518px reduces token quadratic overhead by 85%, introducing a minor +1.2% depth variance in exchange for a 4x latency speedup.</li>
              <li><strong>3. Hardware Architectural Shift</strong>: Official benchmarks utilize enterprise server GPUs (RTX 3090 / A100) with 384-bit memory buses; Tesla T4 features a constrained 128-bit GDDR6 interface.</li>
              <li><strong>4. Evaluation Protocol Rigor</strong>: The team enforces unbroken temporal sequence testing rather than cherry-picked random frame evaluations.</li>
            </ul>
          </div>

          <!-- Comparison Table Card -->
          <div class="card" style="justify-content: space-around;">
            <div class="card-title" style="color: var(--cyan-neon);">📊 Paper Claims vs In-House GPU Measurements</div>
            <table class="hud-table" style="width: 100%; font-size: 11.5px;">
              <thead>
                <tr>
                  <th>Component</th>
                  <th>Paper Claim</th>
                  <th>In-House Measured</th>
                  <th>Root Delta Factor</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>YOLOv10s Latency</td>
                  <td>6.5 ms (A100)</td>
                  <td>9.31 ms (Tesla T4)</td>
                  <td>FP32 Hardware Compute Ceiling</td>
                </tr>
                <tr>
                  <td>UFLDv2 CULane F1</td>
                  <td>76.50% (Official)</td>
                  <td>74.50% (Full Val)</td>
                  <td>Zero Crossroad FP suppression tuning</td>
                </tr>
                <tr>
                  <td>DAv2 Metric AbsRel</td>
                  <td>0.075 (Full Res)</td>
                  <td>0.089 (518px Scale)</td>
                  <td>Token Scaling for Real-Time Budget</td>
                </tr>
                <tr>
                  <td>Peak Memory VRAM</td>
                  <td>Unreported</td>
                  <td>1.95 GB (Full Pipeline)</td>
                  <td>Decoupled Memory Management</td>
                </tr>
              </tbody>
            </table>
            <div class="metric-box">
              <div class="metric-item">
                <div class="metric-val">100%</div>
                <div class="metric-lbl">Audited Delta</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">0</div>
                <div class="metric-lbl">Fabricated Data</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">Fail Fast</div>
                <div class="metric-lbl">Honest Protocol</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
"""

SLIDE_15 = """
    <!-- ================= SLIDE 15: MASTER ARCHITECTURE ================= -->
    <section class="slide" id="slide-15" data-slide="15">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 15 • Proposed Solution</span>
          <h2 class="slide-title">PROPOSED MASTER INTEGRATED PIPELINE ARCHITECTURE</h2>
          <span class="slide-subtitle">Contract-driven modular architecture coordinating 3 perception branches via FrameRecord v1.0</span>
        </div>
        <span class="slide-tag">Proposed System</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- Architecture Flow SVG -->
          <div class="card" style="justify-content: space-between;">
            <div class="card-title" style="color: var(--cyan-neon);">⚡ Multi-Task Coordination Flowchart</div>
            <div style="width: 100%; height: 310px; display: flex; align-items: center; justify-content: center;">
              <svg viewBox="0 0 520 280" style="width: 100%; height: 100%; font-family: var(--font-mono);">
                <!-- Camera Ingestion -->
                <rect x="180" y="10" width="160" height="35" rx="5" fill="rgba(0, 229, 255, 0.15)" stroke="var(--cyan-neon)" stroke-width="1.5"/>
                <text x="260" y="32" fill="#ffffff" font-size="11" font-weight="700" text-anchor="middle">RGB Camera (720p @ 30 FPS)</text>

                <!-- Fan-out Bus -->
                <line x1="260" y1="45" x2="260" y2="65" stroke="var(--cyan-neon)" stroke-width="2"/>
                <line x1="85" y1="65" x2="435" y2="65" stroke="var(--cyan-neon)" stroke-width="2"/>

                <!-- Branch 1: Lane -->
                <line x1="85" y1="65" x2="85" y2="85" stroke="#38bdf8" stroke-width="2"/>
                <rect x="20" y="85" width="130" height="55" rx="5" fill="rgba(56, 189, 248, 0.12)" stroke="#38bdf8" stroke-width="1.5"/>
                <text x="85" y="106" fill="#ffffff" font-size="11" font-weight="700" text-anchor="middle">UFLDv2-R18</text>
                <text x="85" y="124" fill="#38bdf8" font-size="9" text-anchor="middle">Row Anchors (4.7ms)</text>

                <!-- Branch 2: Det + Track -->
                <line x1="260" y1="65" x2="260" y2="85" stroke="var(--emerald-safe)" stroke-width="2"/>
                <rect x="195" y="85" width="130" height="55" rx="5" fill="rgba(16, 185, 129, 0.12)" stroke="var(--emerald-safe)" stroke-width="1.5"/>
                <text x="260" y="106" fill="#ffffff" font-size="11" font-weight="700" text-anchor="middle">YOLOv10s + Byte</text>
                <text x="260" y="124" fill="var(--emerald-safe)" font-size="9" text-anchor="middle">NMS-Free (12.4ms)</text>

                <!-- Branch 3: Depth -->
                <line x1="435" y1="65" x2="435" y2="85" stroke="var(--amber-warn)" stroke-width="2"/>
                <rect x="370" y="85" width="130" height="55" rx="5" fill="rgba(245, 158, 11, 0.12)" stroke="var(--amber-warn)" stroke-width="1.5"/>
                <text x="435" y="106" fill="#ffffff" font-size="11" font-weight="700" text-anchor="middle">Depth Anything V2</text>
                <text x="435" y="124" fill="var(--amber-warn)" font-size="9" text-anchor="middle">Metric ViT-S (15.0ms)</text>

                <!-- Merge Layer -->
                <line x1="85" y1="140" x2="85" y2="165" stroke="#38bdf8" stroke-width="2"/>
                <line x1="260" y1="140" x2="260" y2="165" stroke="var(--emerald-safe)" stroke-width="2"/>
                <line x1="435" y1="140" x2="435" y2="165" stroke="var(--amber-warn)" stroke-width="2"/>
                <line x1="85" y1="165" x2="435" y2="165" stroke="var(--purple-accent)" stroke-width="2"/>
                <line x1="260" y1="165" x2="260" y2="180" stroke="var(--purple-accent)" stroke-width="2"/>

                <rect x="110" y="180" width="300" height="40" rx="6" fill="rgba(168, 85, 247, 0.15)" stroke="var(--purple-accent)" stroke-width="2"/>
                <text x="260" y="205" fill="#ffffff" font-size="11" font-weight="700" text-anchor="middle">Immutable Contract: FrameRecord v1.0</text>

                <!-- Downstream Risk Engine -->
                <line x1="260" y1="220" x2="260" y2="240" stroke="var(--cyan-neon)" stroke-width="2"/>
                <rect x="80" y="240" width="360" height="35" rx="6" fill="rgba(0, 229, 255, 0.12)" stroke="var(--cyan-neon)" stroke-width="1.5"/>
                <text x="260" y="262" fill="var(--cyan-neon)" font-size="11" font-weight="700" text-anchor="middle">Risk Engine: Theil-Sen TTC & ISO 17361 LDW Alerts</text>
              </svg>
            </div>
          </div>

          <!-- Architecture Innovations Card -->
          <div class="card" style="justify-content: space-around;">
            <div class="card-title" style="color: var(--purple-accent);">🛡️ Core Engineering Safeguards</div>
            <ul class="bullet-list" style="font-size: 13.5px;">
              <li><strong>Zero Gradient Interference</strong>: Decoupled independent branches eliminate multi-task gradient conflict entirely. Each network operates at its optimal Pareto sweet spot.</li>
              <li><strong>Immutable Data Fusion</strong>: <code>FrameRecord contract v1.0</code> binds synchronized timestamps, bounding boxes, lane polylines, and depth tensors into a frozen dataclass, preventing race conditions.</li>
              <li><strong>Dynamic Memory Reclamation</strong>: Managed inference cycles invoke <code>torch.cuda.empty_cache()</code> to cap peak VRAM firmly below 2.0 GB.</li>
            </ul>
            <div class="metric-box">
              <div class="metric-item">
                <div class="metric-val">30.27 ms</div>
                <div class="metric-lbl">Total GPU Latency</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">33.0 FPS</div>
                <div class="metric-lbl">Throughput</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">&lt; 2.0 GB</div>
                <div class="metric-lbl">Peak VRAM</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
"""

SLIDE_16 = """
    <!-- ================= SLIDE 16: SYSTEM COMPARISON ================= -->
    <section class="slide" id="slide-16" data-slide="16">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 16 • Comparative Benchmark</span>
          <h2 class="slide-title">HEAD-TO-HEAD SYSTEM COMPARATIVE MATRIX</h2>
          <span class="slide-subtitle">Benchmarking Master Integrated Pipeline against all-in-one multi-task and heavy ViT architectures</span>
        </div>
        <span class="slide-tag">System Comparison</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- Comparison Table Card -->
          <div class="card" style="justify-content: space-around;">
            <div class="card-title" style="color: var(--cyan-neon);">📊 Comprehensive System Benchmark Matrix</div>
            <table class="hud-table" style="width: 100%; font-size: 11.5px;">
              <thead>
                <tr>
                  <th>System Capability</th>
                  <th style="color: var(--cyan-neon);">Master Pipeline (Ours)</th>
                  <th>YOLOPv2 (2022)</th>
                  <th>Heavy ViT Pipeline</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>Full 10-Class Detection</td>
                  <td style="color: var(--emerald-safe);">✅ 10 Classes (YOLOv10s)</td>
                  <td style="color: var(--rose-alert);">❌ Car only</td>
                  <td style="color: var(--emerald-safe);">✅ 10 Classes</td>
                </tr>
                <tr>
                  <td>Physical Metric Depth</td>
                  <td style="color: var(--emerald-safe);">✅ True Meters (DAv2)</td>
                  <td style="color: var(--rose-alert);">❌ No Depth Branch</td>
                  <td style="color: var(--emerald-safe);">✅ True Meters</td>
                </tr>
                <tr>
                  <td>Physical TTC Derivation</td>
                  <td style="color: var(--emerald-safe);">✅ Theil-Sen / Kalman</td>
                  <td style="color: var(--rose-alert);">❌ Unavailable</td>
                  <td style="color: var(--amber-warn);">⚠️ Unfiltered</td>
                </tr>
                <tr>
                  <td>Gradient Conflict</td>
                  <td style="color: var(--emerald-safe);">✅ Zero (Decoupled)</td>
                  <td style="color: var(--rose-alert);">❌ Severe Interference</td>
                  <td style="color: var(--emerald-safe);">✅ Zero</td>
                </tr>
                <tr>
                  <td>Total GPU Latency</td>
                  <td style="color: var(--cyan-neon); font-weight: 700;">30.27 ms (33.0 FPS)</td>
                  <td>24.50 ms (40.8 FPS)</td>
                  <td style="color: var(--rose-alert);">&gt; 110 ms (&lt; 9 FPS)</td>
                </tr>
                <tr>
                  <td>Peak GPU Memory (VRAM)</td>
                  <td style="color: var(--emerald-safe);">~1.95 GB (&lt; 2.0 GB)</td>
                  <td>~1.45 GB</td>
                  <td style="color: var(--rose-alert);">&gt; 6.50 GB</td>
                </tr>
              </tbody>
            </table>
          </div>

          <!-- Core Academic Advantages -->
          <div class="card" style="justify-content: space-around;">
            <div class="card-title" style="color: var(--emerald-safe);">💡 Why Master Pipeline Wins for Automotive Edge</div>
            <ul class="bullet-list" style="font-size: 13.5px;">
              <li><strong>Beyond Single-Object Heuristics</strong>: Unlike YOLOPv2 which detects only cars, Master Pipeline recognizes cyclists, pedestrians, trucks, and buses across 10 classes.</li>
              <li><strong>Object-Level Forward Collision Warning</strong>: End-to-end multi-task baselines lack physical metric distance, making true Time-to-Collision (TTC) derivation impossible.</li>
              <li><strong>ASIL-D Temporal Feasibility</strong>: Heavy ViT ensembles (Metric3D + CLRNet) exceed 110 ms per frame (< 9 FPS), causing catastrophic warning lag; Master Pipeline delivers real-time throughput at 33.0 FPS.</li>
            </ul>
            <div class="metric-box">
              <div class="metric-item">
                <div class="metric-val">33.0 FPS</div>
                <div class="metric-lbl">Real-Time</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">100%</div>
                <div class="metric-lbl">Metric Depth</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">&lt; $800</div>
                <div class="metric-lbl">Target Edge BOM</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
"""
