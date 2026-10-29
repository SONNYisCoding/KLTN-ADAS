# Slide 22 to 28 definitions and complete speakerNotes dictionary
slides_p4 = {}
notes_p4 = {}

# SLIDE 22: Ablation Study Subsystem 3: 12 TTC Combinations (SVG Chart)
slides_p4[22] = """
    <section class="slide" id="slide-22" data-slide="22">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 22 • Chương III: Nghiên Cứu Bóc Tách</span>
          <h2 class="slide-title">ABLATION STUDY PHÂN HỆ 3: MA TRẬN 12 TỔ HỢP TTC</h2>
          <span class="slide-subtitle">So sánh 3 mô hình chiều sâu x 4 bộ ước lượng vận tốc vi phân; Theil-Sen Robust đạt sai số thấp nhất 0.21 m/s</span>
        </div>
        <span class="slide-tag">TTC Matrix</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- SVG Bar / Heatmap Chart -->
          <div class="card" style="padding: 12px;">
            <div class="card-title">📊 Sai Số Vận Tốc Tương Đối MAE Giữa 4 Bộ Ước Lượng (m/s)</div>
            <div class="chart-container" style="height: 250px;">
              <svg class="hud-chart" viewBox="0 0 500 240">
                <line x1="50" y1="20" x2="50" y2="190" stroke="rgba(255,255,255,0.2)" stroke-width="1.2"/>
                <line x1="50" y1="190" x2="480" y2="190" stroke="rgba(255,255,255,0.2)" stroke-width="1.2"/>

                <text x="42" y="30" fill="#94a3b8" font-size="8.5" text-anchor="end">4.0 m/s</text>
                <text x="42" y="70" fill="#94a3b8" font-size="8.5" text-anchor="end">3.0 m/s</text>
                <text x="42" y="110" fill="#94a3b8" font-size="8.5" text-anchor="end">2.0 m/s</text>
                <text x="42" y="150" fill="#94a3b8" font-size="8.5" text-anchor="end">1.0 m/s</text>
                <text x="42" y="190" fill="#94a3b8" font-size="8.5" text-anchor="end">0.0 m/s</text>

                <!-- Spec line 0.50 m/s -> y = 170 -->
                <line x1="50" y1="170" x2="480" y2="170" stroke="#ef4444" stroke-dasharray="3,3" stroke-width="1.2"/>
                <text x="475" y="165" fill="#ef4444" font-size="8" text-anchor="end">Ngưỡng ISO Mục Tiêu (&le; 0.50 m/s)</text>

                <!-- Finite Difference: 3.97 m/s -> y = 32 -->
                <rect x="75" y="32" width="60" height="158" fill="#ef4444" rx="3"/>
                <text x="105" y="205" fill="#e2e8f0" font-size="9" text-anchor="middle">Finite Diff</text>
                <text x="105" y="25" fill="#ef4444" font-size="9" font-weight="bold" text-anchor="middle">3.97 m/s</text>

                <!-- Linear OLS: 0.58 m/s -> y = 167 -->
                <rect x="175" y="167" width="60" height="23" fill="#f59e0b" rx="3"/>
                <text x="205" y="205" fill="#e2e8f0" font-size="9" text-anchor="middle">Linear OLS</text>
                <text x="205" y="160" fill="#f59e0b" font-size="8.5" font-weight="bold" text-anchor="middle">0.58 m/s</text>

                <!-- Kalman CV 1D: 0.33 m/s -> y = 177 -->
                <rect x="275" y="177" width="60" height="13" fill="#3b82f6" rx="3"/>
                <text x="305" y="205" fill="#e2e8f0" font-size="9" text-anchor="middle">Kalman CV</text>
                <text x="305" y="170" fill="#38bdf8" font-size="8.5" font-weight="bold" text-anchor="middle">0.33 m/s</text>

                <!-- Theil-Sen Robust (Ours): 0.21 m/s -> y = 182 -->
                <rect x="375" y="182" width="60" height="8" fill="#10b981" rx="3" stroke="#00e5ff" stroke-width="1.5"/>
                <text x="405" y="205" fill="#00e5ff" font-size="9" font-weight="bold" text-anchor="middle">Theil-Sen (Ours)</text>
                <text x="405" y="150" fill="#00e5ff" font-size="9" font-weight="bold" text-anchor="middle">0.21 m/s</text>
                <text x="405" y="162" fill="#10b981" font-size="7.5" text-anchor="middle">Tốt nhất (Overhead 0.05ms)</text>
              </svg>
            </div>
          </div>

          <!-- Comparative Summary Table -->
          <div class="card">
            <div class="card-title">🔍 Ma Trận 12 Tổ Hợp &amp; Chi Phí Tính Toán CPU</div>
            <table class="hud-table">
              <thead>
                <tr>
                  <th>Phương Pháp TTC</th>
                  <th>Sai Số Vận Tốc MAE</th>
                  <th>Overhead CPU</th>
                  <th>Khả Năng Chống Outliers</th>
                  <th>Đánh Giá Thực Nghiệm</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>Finite Difference</td>
                  <td><span class="badge-alert">3.97 m/s</span></td>
                  <td>0.002 ms</td>
                  <td>0% (Rất nhạy với nhiễu)</td>
                  <td>Rung lắc dữ dội, không dùng được</td>
                </tr>
                <tr>
                  <td>Standard Linear OLS</td>
                  <td>0.58 m/s</td>
                  <td>0.015 ms</td>
                  <td>0% (Bị kéo bởi 1 frame outlier)</td>
                  <td>Chưa đạt chuẩn mục tiêu &le; 0.50m/s</td>
                </tr>
                <tr>
                  <td>Kalman CV 1D</td>
                  <td>0.33 m/s</td>
                  <td>0.082 ms</td>
                  <td>Tốt (Nhờ hiệp phương sai thích nghi)</td>
                  <td>Rất tốt cho bám vết dài hạn</td>
                </tr>
                <tr style="background: rgba(0,229,255,0.08);">
                  <td><strong style="color:var(--cyan-neon);">Theil-Sen Robust (Ours)</strong></td>
                  <td><strong style="color:#10b981;">0.21 m/s</strong></td>
                  <td><strong style="color:var(--cyan-neon);">0.049 ms</strong></td>
                  <td><strong style="color:#10b981;">29.3% Breakdown Point</strong></td>
                  <td><span class="badge-safe">TỐI ƯU TOÀN DIỆN</span></td>
                </tr>
              </tbody>
            </table>
            <div style="font-size: 11.5px; color: var(--text-muted); margin-top: 6px;">
              * Theil-Sen tính trung vị độ dốc giữa mọi cặp điểm trong cửa sổ trượt $N = 7$ frames, triệt tiêu hoàn toàn hiện tượng nhảy vọt số đo.
            </div>
          </div>
        </div>
      </div>
    </section>
"""
notes_p4[22] = "Ở phân hệ 3, nhóm bóc tách ma trận 12 tổ hợp giữa 3 depth models và 4 phương pháp tính TTC. Kết quả thực nghiệm khẳng định Theil-Sen Robust đạt sai số vận tốc thấp nhất chỉ 0.21 m/s với chi phí CPU vỏn vẹn 0.049 ms, vượt trội hoàn toàn so với sai số 3.97 m/s của vi phân bậc 1 Finite Difference."

# SLIDE 23: Decoupled 2-Phase Replay Architecture (SVG Flowchart)
slides_p4[23] = """
    <section class="slide" id="slide-23" data-slide="23">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 23 • Chương IV: Tích Hợp Hệ Thống</span>
          <h2 class="slide-title">KIẾN TRÚC REPLAY TÍCH HỢP 2 PHA ĐỘC LẬP</h2>
          <span class="slide-subtitle">Bóc tách hoàn toàn Pha 1 (AI Pipeline thuần GPU) và Pha 2 (CPU Async Render HUD) để bảo đảm đo trễ khách quan</span>
        </div>
        <span class="slide-tag">2-Phase Replay</span>
      </div>
      <div class="slide-body">
        <div class="card" style="flex: 1; padding: 12px; display: flex; flex-direction: column; justify-content: center;">
          <div class="chart-container" style="height: 380px;">
            <svg class="hud-chart" viewBox="0 0 900 360">
              <!-- Phase 1 Box -->
              <rect x="30" y="30" width="380" height="300" rx="10" fill="rgba(16,185,129,0.06)" stroke="#10b981" stroke-width="1.8" stroke-dasharray="4,4"/>
              <text x="220" y="60" fill="#10b981" font-size="14" font-weight="bold" text-anchor="middle">PHA 1: AI PERCEPTION PIPELINE (THUẦN GPU)</text>
              <text x="220" y="80" fill="#94a3b8" font-size="10.5" text-anchor="middle">Đo đạc Latency khách quan bằng torch.cuda.synchronize()</text>

              <rect x="50" y="100" width="340" height="45" rx="6" fill="rgba(2,132,199,0.15)" stroke="#0284c7" stroke-width="1.2"/>
              <text x="220" y="127" fill="#38bdf8" font-size="11" font-weight="bold" text-anchor="middle">1. YOLOv10s NMS-Free (9.31 ms) + ByteTrack (1.22 ms)</text>

              <rect x="50" y="155" width="340" height="45" rx="6" fill="rgba(16,185,129,0.15)" stroke="#10b981" stroke-width="1.2"/>
              <text x="220" y="182" fill="#34d399" font-size="11" font-weight="bold" text-anchor="middle">2. UFLDv2-ResNet18 Hybrid Anchor (4.70 ms)</text>

              <rect x="50" y="210" width="340" height="45" rx="6" fill="rgba(245,158,11,0.15)" stroke="#f59e0b" stroke-width="1.2"/>
              <text x="220" y="237" fill="#fbbf24" font-size="11" font-weight="bold" text-anchor="middle">3. Depth Anything V2 ViT-S + Inset 20% (15.04 ms)</text>

              <rect x="50" y="265" width="340" height="45" rx="6" fill="rgba(168,85,247,0.15)" stroke="#a855f7" stroke-width="1.2"/>
              <text x="220" y="292" fill="#c084fc" font-size="11" font-weight="bold" text-anchor="middle">4. Theil-Sen Dynamic TTC Engine (0.05 ms)</text>

              <!-- Intermediate Handoff Artifacts -->
              <path d="M 410 180 L 480 180" fill="none" stroke="#00e5ff" stroke-width="2.5" marker-end="url(#arrow)"/>
              <rect x="440" y="125" width="110" height="110" rx="8" fill="rgba(0,229,255,0.12)" stroke="#00e5ff" stroke-width="1.5"/>
              <text x="495" y="150" fill="#00e5ff" font-size="10" font-weight="bold" text-anchor="middle">INTERMEDIATE</text>
              <text x="495" y="165" fill="#00e5ff" font-size="10" font-weight="bold" text-anchor="middle">HANDOFF</text>
              <text x="495" y="185" fill="#cbd5e1" font-size="9" text-anchor="middle">• JSONL Traces</text>
              <text x="495" y="200" fill="#cbd5e1" font-size="9" text-anchor="middle">• Summary JSON</text>
              <text x="495" y="215" fill="#cbd5e1" font-size="9" text-anchor="middle">• CSV Log Raw</text>

              <!-- Phase 2 Box -->
              <path d="M 550 180 L 600 180" fill="none" stroke="#00e5ff" stroke-width="2.5"/>
              <rect x="600" y="30" width="270" height="300" rx="10" fill="rgba(56,189,248,0.06)" stroke="#38bdf8" stroke-width="1.8" stroke-dasharray="4,4"/>
              <text x="735" y="60" fill="#38bdf8" font-size="14" font-weight="bold" text-anchor="middle">PHA 2: HUD RENDER (CPU ASYNC)</text>
              <text x="735" y="80" fill="#94a3b8" font-size="10.5" text-anchor="middle">Đọc metadata &amp; vẽ giao diện độc lập</text>

              <rect x="620" y="110" width="230" height="55" rx="6" fill="rgba(15,23,42,0.8)" stroke="rgba(255,255,255,0.1)" stroke-width="1"/>
              <text x="735" y="132" fill="#ffffff" font-size="10.5" font-weight="bold" text-anchor="middle">Render BBox, Track ID &amp; Dist</text>
              <text x="735" y="150" fill="#94a3b8" font-size="9" text-anchor="middle">Vẽ 4 hộp cảnh báo màu theo cấp độ</text>

              <rect x="620" y="180" width="230" height="55" rx="6" fill="rgba(15,23,42,0.8)" stroke="rgba(255,255,255,0.1)" stroke-width="1"/>
              <text x="735" y="202" fill="#ffffff" font-size="10.5" font-weight="bold" text-anchor="middle">Draw Lane Polylines &amp; Corridor</text>
              <text x="735" y="220" fill="#94a3b8" font-size="9" text-anchor="middle">Phối cảnh đường &amp; vạch tim đường</text>

              <rect x="620" y="250" width="230" height="55" rx="6" fill="rgba(16,185,129,0.15)" stroke="#10b981" stroke-width="1.2"/>
              <text x="735" y="272" fill="#10b981" font-size="11" font-weight="bold" text-anchor="middle">Output MP4 Video Demo</text>
              <text x="735" y="290" fill="#cbd5e1" font-size="9" text-anchor="middle">Banner bóc tách GPU 30.3ms vs CPU 15.2ms</text>
            </svg>
          </div>
        </div>
      </div>
    </section>
"""
notes_p4[23] = "Bước sang Chương IV về Tích hợp, Slide 23 minh họa kiến trúc 2 Pha độc lập: Pha 1 chạy thuần GPU liên tục để đo đạc chính xác 30.27 ms; sau đó lưu file JSONL và summary. Pha 2 chạy bất đồng bộ trên CPU để đọc ảnh vẽ giao diện HUD và ghi MP4. Việc này bảo đảm thời gian mã hóa video không làm sai lệch FPS của AI."

# SLIDE 24: Visual Replay Demonstration on KITTI 834 frames
slides_p4[24] = """
    <section class="slide" id="slide-24" data-slide="24">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 24 • Chương IV: Tích Hợp Hệ Thống</span>
          <h2 class="slide-title">MINH CHỨNG TÁI HIỆN VISUAL REPLAY KITTI (834 FRAMES)</h2>
          <span class="slide-subtitle">Duyệt trọn vẹn 100% dữ liệu cả 3 chuỗi sequence chuẩn; xuất đầy đủ banner telemetry HUD minh bạch</span>
        </div>
        <span class="slide-tag">Visual Proof</span>
      </div>
      <div class="slide-body">
        <div class="grid-3">
          <!-- Sequence 0000 -->
          <div class="card">
            <div style="display: flex; justify-content: space-between; align-items: center;">
              <span class="badge-safe">SEQ 0000</span>
              <span style="font-family: var(--font-mono); font-size: 11px; color: var(--text-muted);">154 Frames</span>
            </div>
            <div class="card-title">Đô Thị Cũ &amp; Xe Đỗ Lề</div>
            <ul class="bullet-list">
              <li><strong>Bối cảnh:</strong> Đường phố không có vạch sơn, hai bên nhiều xe đỗ và bóng râm cây cối.</li>
              <li><strong>Kích hoạt V2:</strong> Tự động bật <em>Unmarked Urban Corridor</em> (khóa hành lang 2.20m).</li>
              <li><strong>Tracking:</strong> Bám vết liên tục 12 phương tiện, 0 lần vỡ khung hình.</li>
            </ul>
            <div class="metric-box">
              <div class="metric-item"><div class="metric-val">30.2 ms</div><div class="metric-lbl">GPU Latency</div></div>
              <div class="metric-item"><div class="metric-val">33.1 FPS</div><div class="metric-lbl">Pure Throughput</div></div>
            </div>
          </div>

          <!-- Sequence 0001 -->
          <div class="card">
            <div style="display: flex; justify-content: space-between; align-items: center;">
              <span class="badge-safe">SEQ 0001</span>
              <span style="font-family: var(--font-mono); font-size: 11px; color: var(--text-muted);">447 Frames</span>
            </div>
            <div class="card-title">Ngã Tư Đô Thị &amp; Vòng Xoay</div>
            <ul class="bullet-list">
              <li><strong>Bối cảnh:</strong> Chuỗi dài nhất với nhiều khúc cua gắt và xe cộ di chuyển đa hướng.</li>
              <li><strong>Hiệu chuẩn LiDAR:</strong> Đối soát 2.100 cặp điểm LiDAR, MAE cự ly đạt 0.65m.</li>
              <li><strong>Phanh khẩn cấp:</strong> Cảnh báo FCW Critical phát lệnh đúng tại frame 382.</li>
            </ul>
            <div class="metric-box">
              <div class="metric-item"><div class="metric-val">30.4 ms</div><div class="metric-lbl">GPU Latency</div></div>
              <div class="metric-item"><div class="metric-val">32.9 FPS</div><div class="metric-lbl">Pure Throughput</div></div>
            </div>
          </div>

          <!-- Sequence 0002 -->
          <div class="card">
            <div style="display: flex; justify-content: space-between; align-items: center;">
              <span class="badge-safe">SEQ 0002</span>
              <span style="font-family: var(--font-mono); font-size: 11px; color: var(--text-muted);">233 Frames</span>
            </div>
            <div class="card-title">Đường Ngoại Ô Vận Tốc Cao</div>
            <ul class="bullet-list">
              <li><strong>Bối cảnh:</strong> Xe chủ tăng tốc theo sau đoàn xe tải và ô tô con trên đường nhựa mới.</li>
              <li><strong>Làn đường:</strong> UFLDv2 bắt vạch kẻ rõ nét, độ tin cậy $&gt; 0.85$.</li>
              <li><strong>TTC Động học:</strong> Theil-Sen xuất giá trị trơn tru, triệt tiêu hoàn toàn gián đoạn.</li>
            </ul>
            <div class="metric-box">
              <div class="metric-item"><div class="metric-val">30.1 ms</div><div class="metric-lbl">GPU Latency</div></div>
              <div class="metric-item"><div class="metric-val">33.2 FPS</div><div class="metric-lbl">Pure Throughput</div></div>
            </div>
          </div>
        </div>

        <div style="background: rgba(16, 185, 129, 0.08); border: 1px solid var(--emerald-safe); border-radius: 8px; padding: 9px 16px; display: flex; justify-content: space-between; align-items: center;">
          <div style="font-size: 12px; color: #cbd5e1;">
            <strong style="color: var(--emerald-safe);">Minh chứng Deliverables TR-11 &amp; TR-12:</strong> Đầy đủ 3 file video MP4 có dải banner telemetry, 3 tệp quỹ đạo <code>trajectories_*.jsonl</code> và tệp tóm tắt <code>tracking_summary.json</code>.
          </div>
          <span class="badge-safe">DoD Criteria #14: PASSED</span>
        </div>
      </div>
    </section>
"""
notes_p4[24] = "Slide 24 tóm tắt kết quả Replay trên cả 3 video KITTI với tổng cộng 834 khung hình. Hệ thống chạy ổn định xuyên suốt ở tốc độ 33 FPS trên cả 3 chuỗi với độ trễ thuần dao động cực hẹp từ 30.1 đến 30.4 ms, chứng minh tính ổn định tuyệt đối của kiến trúc NMS-free."

# SLIDE 25: Full-System Error Propagation Chain (SVG Diagram)
slides_p4[25] = """
    <section class="slide" id="slide-25" data-slide="25">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 25 • Chương IV: Tích Hợp Hệ Thống</span>
          <h2 class="slide-title">LAN TRUYỀN SAI SỐ TOÀN HỆ THỐNG (ERROR PROPAGATION)</h2>
          <span class="slide-subtitle">Phân tích tác động dây chuyền từ rung lắc Bounding Box đến Độ trôi Chiều sâu và Cảnh báo va chạm TTC</span>
        </div>
        <span class="slide-tag">Error Propagation</span>
      </div>
      <div class="slide-body">
        <div class="card" style="flex: 1; padding: 14px; display: flex; flex-direction: column; justify-content: center;">
          <div class="chart-container" style="height: 360px;">
            <svg class="hud-chart" viewBox="0 0 900 320">
              <!-- Stage 1 -->
              <rect x="30" y="80" width="240" height="160" rx="8" fill="rgba(2,132,199,0.12)" stroke="#0284c7" stroke-width="1.8"/>
              <text x="150" y="110" fill="#38bdf8" font-size="12" font-weight="bold" text-anchor="middle">GIAI ĐOẠN 1: DET &amp; TRACK</text>
              <text x="150" y="135" fill="#ffffff" font-size="10.5" text-anchor="middle">Bounding Box Jitter: &plusmn; 2.1 px</text>
              <text x="150" y="155" fill="#94a3b8" font-size="9.5" text-anchor="middle">Sai số tọa độ tâm (cx, cy)</text>
              <text x="150" y="180" fill="#f59e0b" font-size="10" font-weight="bold" text-anchor="middle">Tác động: Dịch chuyển ROI</text>
              <text x="150" y="200" fill="#cbd5e1" font-size="9" text-anchor="middle">Lấy nhầm một phần viền nền</text>
              <rect x="50" y="215" width="200" height="18" rx="3" fill="rgba(245,158,11,0.2)"/>
              <text x="150" y="227" fill="#f59e0b" font-size="8.5" text-anchor="middle">Khắc phục: Co ngót Inset 20%</text>

              <!-- Arrow 1 to 2 -->
              <path d="M 270 160 L 330 160" fill="none" stroke="#00e5ff" stroke-width="2" marker-end="url(#arrow)"/>
              <text x="300" y="150" fill="#00e5ff" font-size="9" font-weight="bold" text-anchor="middle">ROI Drift</text>

              <!-- Stage 2 -->
              <rect x="330" y="80" width="240" height="160" rx="8" fill="rgba(245,158,11,0.12)" stroke="#f59e0b" stroke-width="1.8"/>
              <text x="450" y="110" fill="#fbbf24" font-size="12" font-weight="bold" text-anchor="middle">GIAI ĐOẠN 2: DEPTH ESTIMATION</text>
              <text x="450" y="135" fill="#ffffff" font-size="10.5" text-anchor="middle">Depth Median Drift: &plusmn; 0.35 m</text>
              <text x="450" y="155" fill="#94a3b8" font-size="9.5" text-anchor="middle">Nhiễu đo đạc monocular vi-mô</text>
              <text x="450" y="180" fill="#ef4444" font-size="10" font-weight="bold" text-anchor="middle">Tác động: Nhiễu Vi phân dz/dt</text>
              <text x="450" y="200" fill="#cbd5e1" font-size="9" text-anchor="middle">Nếu đạo hàm thô: sai số 3.97 m/s</text>
              <rect x="350" y="215" width="200" height="18" rx="3" fill="rgba(16,185,129,0.2)"/>
              <text x="450" y="227" fill="#10b981" font-size="8.5" text-anchor="middle">Khắc phục: Hồi quy Theil-Sen (N=7)</text>

              <!-- Arrow 2 to 3 -->
              <path d="M 570 160 L 630 160" fill="none" stroke="#00e5ff" stroke-width="2" marker-end="url(#arrow)"/>
              <text x="600" y="150" fill="#00e5ff" font-size="9" font-weight="bold" text-anchor="middle">Kinematics</text>

              <!-- Stage 3 -->
              <rect x="630" y="80" width="240" height="160" rx="8" fill="rgba(16,185,129,0.12)" stroke="#10b981" stroke-width="1.8"/>
              <text x="750" y="110" fill="#34d399" font-size="12" font-weight="bold" text-anchor="middle">GIAI ĐOẠN 3: TTC &amp; FCW ALERT</text>
              <text x="750" y="135" fill="#ffffff" font-size="10.5" text-anchor="middle">TTC Output Error: &plusmn; 0.05 s</text>
              <text x="750" y="155" fill="#94a3b8" font-size="9.5" text-anchor="middle">Kiểm chứng với 4.294 cặp LiDAR</text>
              <text x="750" y="180" fill="#10b981" font-size="10" font-weight="bold" text-anchor="middle">Kết quả: Cảnh Báo Chuẩn Xác</text>
              <text x="750" y="200" fill="#cbd5e1" font-size="9" text-anchor="middle">Thời gian kích hoạt phanh trước va chạm</text>
              <rect x="650" y="215" width="200" height="18" rx="3" fill="rgba(16,185,129,0.2)"/>
              <text x="750" y="227" fill="#10b981" font-size="8.5" text-anchor="middle">&Delta;t_react &ge; 1.50s (ISO 15623 Passed)</text>
            </svg>
          </div>
        </div>
      </div>
    </section>
"""
notes_p4[25] = "Tại tiêu chí 13, nhóm phân tích chuỗi lan truyền sai số Error Propagation: rung lắc bounding box khoảng 2 pixel sẽ kéo theo sai số trung vị độ sâu 0.35m. Nếu dùng vi phân đơn giản sẽ nhân sai số lên thành 4 m/s. Nhờ có Theil-Sen trên cửa sổ 7 frame, sai số TTC cuối cùng được ghìm chặt chỉ còn 0.05 giây."

# SLIDE 26: Real-Time GPU Latency & VRAM Feasibility (SVG Stacked Bar)
slides_p4[26] = """
    <section class="slide" id="slide-26" data-slide="26">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 26 • Chương IV: Tích Hợp Hệ Thống</span>
          <h2 class="slide-title">ĐÁNH GIÁ KHẢ THI THỜI GIAN THỰC &amp; VRAM TRÊN TESLA T4</h2>
          <span class="slide-subtitle">Tổng thời gian suy luận GPU thuần là 30.27 ms (33.0 FPS), nằm trọn vẹn trong ngân sách 33.33 ms (30 FPS)</span>
        </div>
        <span class="slide-tag">Latency Feasibility</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- Stacked Bar of Master Pipeline Components -->
          <div class="card" style="padding: 12px;">
            <div class="card-title">⏱️ Phân Bổ Ngân Sách Thời Gian 30 FPS (33.33 ms Budget)</div>
            <div class="chart-container" style="height: 250px;">
              <svg class="hud-chart" viewBox="0 0 500 240">
                <!-- Stacked Horizontal Bar -->
                <!-- Width 400px = 33.33ms -> 12px per ms -->
                <rect x="40" y="70" width="400" height="40" fill="rgba(255,255,255,0.05)" stroke="rgba(255,255,255,0.2)" stroke-dasharray="2,2"/>
                <text x="440" y="60" fill="#ef4444" font-size="8.5" text-anchor="end">Budget Limit: 33.33 ms (30 FPS)</text>

                <!-- YOLOv10s: 9.31ms -> 111.7px -->
                <rect x="40" y="70" width="112" height="40" fill="#0284c7"/>
                <text x="96" y="94" fill="#ffffff" font-size="8.5" font-weight="bold" text-anchor="middle">YOLOv10s</text>
                <text x="96" y="105" fill="#e2e8f0" font-size="7.5" text-anchor="middle">9.31 ms</text>

                <!-- ByteTrack: 1.22ms -> 14.6px -->
                <rect x="152" y="70" width="15" height="40" fill="#38bdf8"/>

                <!-- UFLDv2: 4.70ms -> 56.4px -->
                <rect x="167" y="70" width="56" height="40" fill="#10b981"/>
                <text x="195" y="94" fill="#ffffff" font-size="8.5" font-weight="bold" text-anchor="middle">UFLDv2</text>
                <text x="195" y="105" fill="#e2e8f0" font-size="7.5" text-anchor="middle">4.70 ms</text>

                <!-- Depth Anything V2: 15.04ms -> 180.5px -->
                <rect x="223" y="70" width="180" height="40" fill="#f59e0b"/>
                <text x="313" y="94" fill="#ffffff" font-size="8.5" font-weight="bold" text-anchor="middle">Depth Anything V2</text>
                <text x="313" y="105" fill="#e2e8f0" font-size="7.5" text-anchor="middle">15.04 ms (ViT-Small 518px)</text>

                <!-- Safety Decision: 0.05ms -> 1px -->
                <rect x="403" y="70" width="2" height="40" fill="#ec4899"/>

                <!-- Margin Left: 3.06ms -> 36.7px -->
                <rect x="405" y="70" width="35" height="40" fill="rgba(16,185,129,0.2)"/>
                <text x="422" y="94" fill="#10b981" font-size="8" font-weight="bold" text-anchor="middle">DƯ</text>
                <text x="422" y="105" fill="#10b981" font-size="7" text-anchor="middle">3.06ms</text>

                <!-- Summary callout -->
                <line x1="40" y1="125" x2="405" y2="125" stroke="#00e5ff" stroke-width="1.5"/>
                <text x="222" y="145" fill="#00e5ff" font-size="11" font-weight="bold" text-anchor="middle">
                  TỔNG CỘNG GPU THUẦN: 30.27 ms (33.00 FPS)
                </text>

                <!-- Legend below -->
                <rect x="50" y="175" width="10" height="8" fill="#0284c7"/>
                <text x="65" y="182" fill="#cbd5e1" font-size="8">Det: 9.31ms</text>
                <rect x="135" y="175" width="10" height="8" fill="#38bdf8"/>
                <text x="150" y="182" fill="#cbd5e1" font-size="8">Track: 1.22ms</text>
                <rect x="225" y="175" width="10" height="8" fill="#10b981"/>
                <text x="240" y="182" fill="#cbd5e1" font-size="8">Lane: 4.70ms</text>
                <rect x="315" y="175" width="10" height="8" fill="#f59e0b"/>
                <text x="330" y="182" fill="#cbd5e1" font-size="8">Depth: 15.04ms</text>
                <rect x="415" y="175" width="10" height="8" fill="#10b981" opacity="0.4"/>
                <text x="430" y="182" fill="#10b981" font-size="8">Buffer: 3.06ms</text>
              </svg>
            </div>
          </div>

          <!-- VRAM Footprint Card -->
          <div class="card">
            <div class="card-title">💾 Phân Bổ Bộ Nhớ GPU VRAM (Peak: 1.95 GB / 16 GB)</div>
            <table class="hud-table">
              <thead>
                <tr>
                  <th>Thành Phần Pipeline</th>
                  <th>Model Weight Checkpoint</th>
                  <th>VRAM Tĩnh + Tensor Động</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>YOLOv10s Detector</td>
                  <td>15.76 MB (.pt)</td>
                  <td>~ 420 MB (Input 640x640)</td>
                </tr>
                <tr>
                  <td>ByteTrack Tracker</td>
                  <td>None (Heuristic / Kalman)</td>
                  <td>~ 65 MB (State buffer)</td>
                </tr>
                <tr>
                  <td>UFLDv2-ResNet18 Lane</td>
                  <td>48.20 MB (.pth)</td>
                  <td>~ 1.150 MB (72x81 Anchors)</td>
                </tr>
                <tr>
                  <td>Depth Anything V2 ViT-S</td>
                  <td>97.50 MB (.pth)</td>
                  <td>~ 86.9 MB (Input 518x154)</td>
                </tr>
                <tr>
                  <td>CUDA Context &amp; Buffers</td>
                  <td>None</td>
                  <td>~ 230 MB</td>
                </tr>
                <tr style="background: rgba(0,229,255,0.08);">
                  <td><strong style="color:var(--cyan-neon);">TỔNG PEAK VRAM THỰC TẾ</strong></td>
                  <td><strong>161.46 MB</strong></td>
                  <td><strong style="color:var(--cyan-neon);">1.95 GB / 16.0 GB (12.2%)</strong></td>
                </tr>
              </tbody>
            </table>
            <div style="font-size: 11.5px; color: var(--text-muted); margin-top: 4px;">
              * Đo trực tiếp bằng <code>torch.cuda.max_memory_allocated() / (1024**2)</code>, hoàn toàn không gán tĩnh.
            </div>
          </div>
        </div>
      </div>
    </section>
"""
notes_p4[26] = "Slide 26 là bằng chứng then chốt về tính khả thi: Tổng độ trễ GPU thuần là 30.27 ms, giúp hệ thống dư ra 3.06 ms an toàn so với trần 33.33 ms của 30 FPS. Đồng thời, toàn bộ pipeline chỉ tốn 1.95 GB VRAM trên tổng số 16 GB của Tesla T4, mở ra khả năng triển khai thực tế trên các dòng máy tính nhúng mini."

# SLIDE 27: Springer Nature Paper Package & Task 3 Embedded Deployment Roadmap
slides_p4[27] = """
    <section class="slide" id="slide-27" data-slide="27">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 27 • Chương IV: Tích Hợp Hệ Thống</span>
          <h2 class="slide-title">BÀI BÁO SPRINGER NATURE &amp; LỘ TRÌNH TASK 3</h2>
          <span class="slide-subtitle">Bàn giao bản thảo bài báo khoa học chuẩn Springer Nature và kế hoạch triển khai nhúng trên xe thực tế</span>
        </div>
        <span class="slide-tag">Paper &amp; Roadmap</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- Paper Package Card -->
          <div class="card">
            <div class="card-title">📄 Bản Thảo Bài Báo Khoa Học (Springer Nature Template)</div>
            <ul class="bullet-list">
              <li><strong>Template chuẩn Springer Nature:</strong> Tệp bản thảo <code>sn-article.tex</code> và bản độc lập <code>standalone_article.tex</code> biên dịch 100% không lỗi trên Overleaf.</li>
              <li><strong>Hình vẽ khoa học Vector 300 DPI:</strong> Tích hợp trọn bộ 6 biểu đồ đối chuẩn thực nghiệm trong thư mục <code>figures/</code> (Pareto curve, CULane breakdown, LiDAR scatter plot, TTC stability, System throughput).</li>
              <li><strong>Gói nén tự túc:</strong> Đóng gói niêm phong <code>springer_nature_overleaf_package.zip</code> kèm file trích dẫn BibTeX 20 bài báo SOTA.</li>
            </ul>
            <div style="margin-top: auto; font-family: var(--font-mono); font-size: 11px; color: var(--emerald-safe); background: rgba(16,185,129,0.1); padding: 6px 10px; border-radius: 4px; border: 1px solid var(--emerald-safe);">
              ✓ Trạng thái: Hoàn thành 100% khung bài báo và số liệu thực nghiệm Task 2.
            </div>
          </div>

          <!-- Task 3 Roadmap Card -->
          <div class="card">
            <div class="card-title">🚀 Kế Hoạch &amp; Lộ Trình Triển Khai Task 3</div>
            <div style="display: flex; flex-direction: column; gap: 8px; margin-top: 4px;">
              <div style="background: rgba(0,229,255,0.08); border: 1px solid var(--cyan-neon); border-radius: 6px; padding: 8px 12px; font-size: 12px;">
                <strong style="color: var(--cyan-neon);">1. Mở Rộng 21 Chuỗi KITTI (8.008 Frames):</strong><br>
                Chạy toàn bộ tập kiểm thử mở rộng để kiểm tra tính ổn định temporal dài hạn.
              </div>
              <div style="background: rgba(168,85,247,0.08); border: 1px solid var(--purple-accent); border-radius: 6px; padding: 8px 12px; font-size: 12px;">
                <strong style="color: var(--purple-accent);">2. Tối Ưu Hóa TensorRT Engine (FP16 / INT8):</strong><br>
                Chuyển đổi trọng số sang TensorRT để nén độ trễ xuống $&lt; 20 \text{ ms}$ trên GPU biên.
              </div>
              <div style="background: rgba(245,158,11,0.08); border: 1px solid var(--amber-warn); border-radius: 6px; padding: 8px 12px; font-size: 12px;">
                <strong style="color: var(--amber-warn);">3. Triển Khai Phần Cứng Nhúng Ô Tô (In-Vehicle Test):</strong><br>
                Cài đặt trực tiếp lên NVIDIA Jetson Orin Nano / Xavier NX gắn trên xe ô tô thực tế.
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
"""
notes_p4[27] = "Tại tiêu chí 16, nhóm đã hoàn thiện bản thảo bài báo chuẩn Springer Nature kèm gói nén Overleaf với 6 đồ thị khoa học độ phân giải cao. Kế hoạch Task 3 sẽ tập trung vào quét trọn bộ 8.008 frames KITTI, tối ưu hóa TensorRT FP16/INT8 và thử nghiệm trên phần cứng máy tính nhúng NVIDIA Jetson."

# SLIDE 28: Conclusion & Q&A (Reused closing slide from Review 1, adapted for Review 2)
slides_p4[28] = """
    <section class="slide" id="slide-28" data-slide="28">
      <div style="flex: 1; display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center; gap: 16px;">
        <span class="badge-safe" style="font-size: 13px; padding: 5px 14px;">KẾT LUẬN &amp; HOÀN THÀNH TASK 2</span>
        <h2 style="font-family: var(--font-heading); font-size: clamp(24px, 2.3vw, 32px); font-weight: 800; color: #ffffff; max-width: 1050px; line-height: 1.3;">
          3 ĐÓNG GÓP KỸ THUẬT CỐT LÕI CỦA GIAI ĐOẠN REVIEW 2
        </h2>

        <div class="grid-3" style="max-width: 1250px; text-align: left; margin-top: 10px;">
          <div class="card" style="border-top: 3px solid var(--cyan-neon);">
            <div style="font-family: var(--font-mono); font-size: 11px; color: var(--cyan-neon); font-weight: 700;">ĐÓNG GÓP 1</div>
            <div style="font-weight: 700; color: #ffffff; font-size: 14px;">Tối Ưu Pareto NMS-Free</div>
            <p style="font-size: 12.5px; color: #cbd5e1; line-height: 1.45; margin-top: 4px;">
              Khẳng định YOLOv10s triệt tiêu 100% độ trễ NMS, tiết kiệm 35.7% tham số so với YOLOv8s mà vẫn đạt mAP50-95 tương đương YOLO11s (30.22%).
            </p>
          </div>
          <div class="card" style="border-top: 3px solid #10b981;">
            <div style="font-family: var(--font-mono); font-size: 11px; color: #10b981; font-weight: 700;">ĐÓNG GÓP 2</div>
            <div style="font-weight: 700; color: #ffffff; font-size: 14px;">Giải Pháp Kỹ Thuật V2</div>
            <p style="font-size: 12.5px; color: #cbd5e1; line-height: 1.45; margin-top: 4px;">
              Thẳng thắn chỉ ra thất bại vỡ làn và đưa ra giải pháp Hành lang Phối cảnh Xe chủ 2.20m (ISO 17361) kết hợp Co ngót ROI 20% và đối chuẩn LiDAR 64 tia.
            </p>
          </div>
          <div class="card" style="border-top: 3px solid #f59e0b;">
            <div style="font-family: var(--font-mono); font-size: 11px; color: var(--f59e0b); font-weight: 700;">ĐÓNG GÓP 3</div>
            <div style="font-weight: 700; color: #ffffff; font-size: 14px;">Master Pipeline 33 FPS</div>
            <p style="font-size: 12.5px; color: #cbd5e1; line-height: 1.45; margin-top: 4px;">
              Tích hợp thành công 3 phân hệ với độ trễ GPU thuần 30.27 ms, tiêu thụ 1.95 GB VRAM, xuất đầy đủ dữ liệu telemetry và bài báo Springer Nature.
            </p>
          </div>
        </div>

        <div style="margin-top: 14px; background: rgba(15,23,42,0.6); padding: 12px 28px; border-radius: 10px; border: 1px solid rgba(255,255,255,0.08);">
          <div style="font-size: 15px; font-weight: 700; color: #ffffff;">
            NHÓM XIN TRÂN TRỌNG CẢM ƠN HỘI ĐỒNG VÀ QUÝ THẦY CÔ!
          </div>
          <div style="font-size: 13px; color: var(--cyan-neon); margin-top: 2px;">
            Sẵn sàng lắng nghe nhận xét và giải trình câu hỏi phản biện của Hội đồng
          </div>
        </div>
      </div>
    </section>
"""
notes_p4[28] = "Kính thưa Hội đồng, để kết luận, trong Giai đoạn 2 nhóm đã hoàn thành xuất sắc 15/16 tiêu chí với 3 đóng góp khoa học chính: chứng minh Pareto NMS-free, giải pháp kỹ thuật V2 giải quyết triệt để ca thất bại, và hệ thống Master Pipeline thời gian thực 33 FPS. Nhóm xin trân trọng cảm ơn và sẵn sàng trả lời các câu hỏi phản biện."

print("[+] Slide Part 4 (Slides 22 to 28) authored successfully.")
