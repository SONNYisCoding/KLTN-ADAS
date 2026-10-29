# Slide 15 to 21 definitions
slides_p3 = {}
notes_p3 = {}

# SLIDE 15: Master Integrated Pipeline Proposed Architecture (SVG Diagram)
slides_p3[15] = """
    <section class="slide" id="slide-15" data-slide="15">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 15 • Chương III: Kiến Trúc Đề Xuất</span>
          <h2 class="slide-title">KIẾN TRÚC MASTER INTEGRATED PIPELINE ĐỀ XUẤT (V1)</h2>
          <span class="slide-subtitle">Tích hợp đồng bộ 3 phân hệ qua Hợp đồng dữ liệu bất biến FrameRecord v1.0, đạt 33.0 FPS thuần GPU</span>
        </div>
        <span class="slide-tag">Proposed System</span>
      </div>
      <div class="slide-body">
        <div class="card" style="flex: 1; padding: 12px; display: flex; flex-direction: column; justify-content: center;">
          <div class="chart-container" style="height: 380px;">
            <svg class="hud-chart" viewBox="0 0 900 360">
              <!-- Camera Ingestion Box -->
              <rect x="20" y="140" width="140" height="80" rx="8" fill="rgba(56,189,248,0.12)" stroke="#38bdf8" stroke-width="1.8"/>
              <text x="90" y="170" fill="#38bdf8" font-size="12" font-weight="bold" text-anchor="middle">CAMERA INGESTION</text>
              <text x="90" y="190" fill="#cbd5e1" font-size="10" text-anchor="middle">RGB Frame (H x W)</text>
              <text x="90" y="205" fill="#94a3b8" font-size="9" text-anchor="middle">FrameRecord v1.0</text>

              <!-- Broadcast Paths -->
              <path d="M 160 180 L 220 70 L 250 70" fill="none" stroke="#00e5ff" stroke-width="1.6"/>
              <path d="M 160 180 L 250 180" fill="none" stroke="#00e5ff" stroke-width="1.6"/>
              <path d="M 160 180 L 220 290 L 250 290" fill="none" stroke="#00e5ff" stroke-width="1.6"/>

              <!-- Subsystem 1: YOLOv10s + ByteTrack -->
              <rect x="250" y="30" width="230" height="80" rx="8" fill="rgba(16,185,129,0.12)" stroke="#10b981" stroke-width="1.8"/>
              <text x="365" y="55" fill="#10b981" font-size="12" font-weight="bold" text-anchor="middle">SUB-1: DET &amp; BYTETRACK</text>
              <text x="365" y="75" fill="#ffffff" font-size="10.5" text-anchor="middle">YOLOv10s NMS-Free (9.31 ms)</text>
              <text x="365" y="95" fill="#94a3b8" font-size="9.5" text-anchor="middle">ByteTrack Spatial Association (1.22 ms)</text>

              <!-- Subsystem 2: UFLDv2 Hybrid Anchor -->
              <rect x="250" y="140" width="230" height="80" rx="8" fill="rgba(56,189,248,0.12)" stroke="#38bdf8" stroke-width="1.8"/>
              <text x="365" y="165" fill="#38bdf8" font-size="12" font-weight="bold" text-anchor="middle">SUB-2: LANE &amp; LDW</text>
              <text x="365" y="185" fill="#ffffff" font-size="10.5" text-anchor="middle">UFLDv2-ResNet18 (4.70 ms)</text>
              <text x="365" y="205" fill="#94a3b8" font-size="9.5" text-anchor="middle">Hybrid Anchors (72 Rows, 81 Cols)</text>

              <!-- Subsystem 3: Depth Anything V2 -->
              <rect x="250" y="250" width="230" height="80" rx="8" fill="rgba(245,158,11,0.12)" stroke="#f59e0b" stroke-width="1.8"/>
              <text x="365" y="275" fill="#f59e0b" font-size="12" font-weight="bold" text-anchor="middle">SUB-3: METRIC DEPTH</text>
              <text x="365" y="295" fill="#ffffff" font-size="10.5" text-anchor="middle">Depth Anything V2 ViT-S (15.04 ms)</text>
              <text x="365" y="315" fill="#94a3b8" font-size="9.5" text-anchor="middle">Adaptive Inset 20% + LiDAR OLS</text>

              <!-- Convergence Paths -->
              <path d="M 480 70 L 530 70 L 560 180" fill="none" stroke="#10b981" stroke-width="1.6"/>
              <path d="M 480 180 L 560 180" fill="none" stroke="#38bdf8" stroke-width="1.6"/>
              <path d="M 480 290 L 530 290 L 560 180" fill="none" stroke="#f59e0b" stroke-width="1.6"/>

              <!-- Master Fusion & Risk Engine -->
              <rect x="560" y="125" width="200" height="110" rx="8" fill="rgba(168,85,247,0.15)" stroke="#a855f7" stroke-width="2"/>
              <text x="660" y="152" fill="#c084fc" font-size="12" font-weight="bold" text-anchor="middle">MASTER SAFETY ENGINE</text>
              <text x="660" y="172" fill="#ffffff" font-size="10" text-anchor="middle">Theil-Sen TTC Engine (0.05 ms)</text>
              <text x="660" y="190" fill="#e2e8f0" font-size="9.5" text-anchor="middle">ISO 15623 FCW (3 Levels)</text>
              <text x="660" y="208" fill="#e2e8f0" font-size="9.5" text-anchor="middle">ISO 17361 LDW Departure</text>
              <text x="660" y="224" fill="#10b981" font-size="9" font-weight="bold" text-anchor="middle">Total AI Latency: 30.27 ms</text>

              <!-- Final Output Stream -->
              <path d="M 760 180 L 800 180" fill="none" stroke="#10b981" stroke-width="2" marker-end="url(#arrow)"/>
              <rect x="800" y="145" width="90" height="70" rx="6" fill="rgba(16,185,129,0.2)" stroke="#10b981" stroke-width="1.5"/>
              <text x="845" y="175" fill="#10b981" font-size="10.5" font-weight="bold" text-anchor="middle">HUD &amp; REPLAY</text>
              <text x="845" y="195" fill="#cbd5e1" font-size="9" text-anchor="middle">33.0 FPS</text>
            </svg>
          </div>
        </div>
      </div>
    </section>
"""
notes_p3[15] = "Bước sang Chương III, Slide 15 trình bày sơ đồ tổng thể của Master Integrated Pipeline. Ba phân hệ nhận frame và suy luận song song; sau đó được hợp nhất tại Master Safety Engine để tính TTC bằng Theil-Sen Robust trong 0.05 ms và ban hành quyết định cảnh báo chuẩn ISO 15623 và ISO 17361."

# SLIDE 16: Head-to-Head System Comparative Matrix
slides_p3[16] = """
    <section class="slide" id="slide-16" data-slide="16">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 16 • Chương III: Kiến Trúc Đề Xuất</span>
          <h2 class="slide-title">BẢNG ĐỐI ĐẦU HỆ THỐNG TOÀN DIỆN TRÊN TESLA T4</h2>
          <span class="slide-subtitle">So sánh Master Pipeline với All-in-One Panoptic và các chuỗi xử lý nặng nề khác</span>
        </div>
        <span class="slide-tag">System Benchmark</span>
      </div>
      <div class="slide-body">
        <table class="hud-table">
          <thead>
            <tr>
              <th>Hệ Thống / Pipeline</th>
              <th>Độ Trễ GPU</th>
              <th>FPS</th>
              <th>Peak VRAM</th>
              <th>Ước Lượng Metric Depth</th>
              <th>Tính Ổn Định Thời Gian Thực</th>
              <th>Khả Năng FCW ISO 15623</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td><strong>All-in-One YOLOPv2</strong> (2022)</td>
              <td>≈ 24.00 ms</td>
              <td>41.0 FPS</td>
              <td>1.60 GB</td>
              <td><span class="badge-alert">KHÔNG</span></td>
              <td>Biến thiên do NMS (>5ms)</td>
              <td><span class="badge-alert">Không khả thi (Thiếu Z)</span></td>
            </tr>
            <tr>
              <td><strong>All-in-One HybridNets</strong> (2022)</td>
              <td>≈ 33.00 ms</td>
              <td>30.0 FPS</td>
              <td>1.85 GB</td>
              <td><span class="badge-alert">KHÔNG</span></td>
              <td>Biến thiên do NMS</td>
              <td><span class="badge-alert">Không khả thi (Thiếu Z)</span></td>
            </tr>
            <tr>
              <td><strong>Pipeline w/ UniDepth</strong> (2024)</td>
              <td>≈ 69.00 ms</td>
              <td>14.5 FPS</td>
              <td>4.70 GB</td>
              <td><span class="badge-safe">CÓ (Metric)</span></td>
              <td><span class="badge-alert">VI PHẠM (&lt; 30 FPS)</span></td>
              <td>Trễ cảnh báo &gt; 69ms</td>
            </tr>
            <tr>
              <td><strong>Pipeline w/ Metric3D</strong> (2023)</td>
              <td>≈ 76.00 ms</td>
              <td>13.1 FPS</td>
              <td>&gt; 5.20 GB</td>
              <td><span class="badge-safe">CÓ (Metric)</span></td>
              <td><span class="badge-alert">VI PHẠM (&lt; 30 FPS)</span></td>
              <td>Trễ cảnh báo &gt; 76ms</td>
            </tr>
            <tr style="background: rgba(0,229,255,0.08);">
              <td><strong style="color:var(--cyan-neon);">MASTER PIPELINE (OURS)</strong></td>
              <td><strong style="color:#10b981;">30.27 ms</strong></td>
              <td><strong style="color:var(--cyan-neon);">33.00 FPS</strong></td>
              <td><strong style="color:#10b981;">1.95 GB</strong></td>
              <td><strong style="color:#10b981;">CÓ (Calibrated)</strong></td>
              <td><strong style="color:var(--cyan-neon);">Định tính 100% (NMS-free)</strong></td>
              <td><span class="badge-safe">ĐÁP ỨNG TRỌN VẸN</span></td>
            </tr>
          </tbody>
        </table>

        <div style="background: rgba(0,229,255,0.05); border: 1px solid rgba(0,229,255,0.25); border-radius: 8px; padding: 10px 16px; margin-top: 6px;">
          <div style="font-size: 12px; color: #cbd5e1;">
            <strong style="color: var(--cyan-neon);">Điểm Vượt Trội Cốt Lõi:</strong> Master Pipeline của nhóm là hệ thống <strong>duy nhất</strong> vừa có khả năng xuất cự ly vật lý mét chính xác, vừa giữ vững tốc độ thời gian thực $\ge 30 \text{ FPS}$ với mức tiêu thụ VRAM chỉ dưới 2.0 GB trên phần cứng phổ thông.
          </div>
        </div>
      </div>
    </section>
"""
notes_p3[16] = "Slide 16 đối đầu trực diện giữa Master Pipeline và các giải pháp hiện nay. Các mạng All-in-One như YOLOP dù nhanh nhưng hoàn toàn không thể tính TTC do thiếu chiều sâu. Trong khi các chuỗi dùng UniDepth hay Metric3D lại chạy dưới 15 FPS và ngốn tới 5 GB VRAM. Hệ thống của nhóm là duy nhất đáp ứng cả Metric Depth và 33 FPS."

# SLIDE 17: Subsystem 2 Failure Cases: Unmarked Urban Road on KITTI 0000/0001
slides_p3[17] = """
    <section class="slide" id="slide-17" data-slide="17">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 17 • Chương III: Phân Tích Thất Bại</span>
          <h2 class="slide-title">BÁO CÁO THẤT BẠI THỰC TẾ: PHÂN HỆ LÀN ĐƯỜNG (V1)</h2>
          <span class="slide-subtitle">Hiện tượng vỡ làn trên đường đô thị không có vạch kẻ sơn trong chuỗi KITTI 0000 và 0001</span>
        </div>
        <span class="slide-tag">Failure Analysis</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- Visual Evidence Card -->
          <div class="card">
            <div class="card-title">⚠️ Bằng Chứng Thất Bại Thực Tế (KITTI Frame 27 &amp; 45)</div>
            <div style="background: rgba(0,0,0,0.4); border-radius: 8px; padding: 14px; border: 1px dashed rgba(239,68,68,0.5); text-align: center;">
              <div style="color: #f87171; font-family: var(--font-mono); font-size: 13px; font-weight: bold;">
                🚨 UFLDv2 False-Positive Delineations
              </div>
              <div style="font-size: 12px; color: #cbd5e1; margin-top: 8px; line-height: 1.5; text-align: left;">
                • <strong>Mặt đường nhựa phong hóa không có vạch sơn:</strong> Mạng nơ-ron UFLDv2 bị ép phải giải mã 72 hàng anchor, dẫn đến việc bắt nhầm:
                <br>&nbsp;&nbsp;&nbsp;&nbsp;1. Vỉa hè đá lát ven đường (Curbstone edge).
                <br>&nbsp;&nbsp;&nbsp;&nbsp;2. Chân quầy báo / ki-ốt ven vỉa hè.
                <br>&nbsp;&nbsp;&nbsp;&nbsp;3. Vệt bóng đổ cây cối và gầm xe Peugeot đỗ bên lề.
              </div>
            </div>
            <div style="margin-top: auto; font-size: 11.5px; color: #94a3b8;">
              * Tình trạng: Khiến hành lang phối cảnh bị uốn cong lệch đột ngột 45 độ, kích hoạt cảnh báo LDW sai nghiêm trọng.
            </div>
          </div>

          <!-- Root Cause Diagnosis Card -->
          <div class="card">
            <div class="card-title">🔍 Bản Chất Kỹ Thuật &amp; Nguyên Nhân Gốc Rễ</div>
            <ul class="bullet-list">
              <li><strong>Giới hạn của Ordinal Classification:</strong> UFLDv2 được thiết kế dựa trên giả định luôn tồn tại vạch kẻ phân làn trên cao tốc (CULane/TuSimple). Khi vào ngõ đô thị cũ, xác suất Softmax tại các cell bị san phẳng đồng đều.</li>
              <li><strong>Độ rộng làn đường biến dạng vô lý:</strong> Khoảng cách ngang tính theo pixel giữa hai làn chủ (Làn 1 và 2) tụt xuống chỉ còn 80 pixels (tương đương $< 1.20 \text{ m}$ ngoài thực tế) hoặc giãn rộng $> 6.0 \text{ m}$.</li>
              <li><strong>Cần thiết lập cơ chế chuyển trạng thái:</strong> Hệ thống không thể để thuật toán tiếp tục ngoại suy parabol một cách mù quáng.</li>
            </ul>
            <div style="margin-top: auto; background: rgba(239,68,68,0.1); border: 1px solid var(--rose-alert); border-radius: 6px; padding: 8px 12px;">
              <span style="color: var(--rose-alert); font-weight: 700; font-size: 12px;">Hành Động Trung Thực:</span>
              <span style="color: #e2e8f0; font-size: 12px;"> Nhóm thẳng thắn thừa nhận giới hạn này và công bố công khai trước Hội đồng, làm tiền đề xây dựng Giải pháp V2.</span>
            </div>
          </div>
        </div>
      </div>
    </section>
"""
notes_p3[17] = "Tại tiêu chí 10, nhóm báo cáo minh bạch ca thất bại nghiêm trọng của UFLDv2 trong chuỗi KITTI 0000 và 0001: khi xe đi vào phố cũ không có vạch sơn, mạng cố gắng đoán vạch kẻ nên bắt nhầm vỉa hè và thân xe đỗ bên đường, làm hành lang rẽ ngoặt 45 độ. Đây là lỗi thực tế không thể giấu giếm."

# SLIDE 18: Subsystems 1 & 3 Failure Cases: Night Glare & Receding Objects
slides_p3[18] = """
    <section class="slide" id="slide-18" data-slide="18">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 18 • Chương III: Phân Tích Thất Bại</span>
          <h2 class="slide-title">BÁO CÁO THẤT BẠI PHÂN HỆ 1 &amp; 3: NHẢY ID VÀ XE XA DẦN</h2>
          <span class="slide-subtitle">Hiện tượng đứt đoạn bám vết khi chói đèn ban đêm và rủi ro chia cho 0 trong tính toán TTC</span>
        </div>
        <span class="slide-tag">Failure Analysis</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- Subsystem 1 Failure -->
          <div class="card track-det">
            <div class="card-title">🚗 Phân Hệ 1: Nhảy ID Do Chói Đèn &amp; Che Khuất</div>
            <ul class="bullet-list">
              <li><strong>Hiện tượng (Symptom):</strong> Khi hai ô tô vượt nhau trong điều kiện ngược sáng đèn pha ban đêm (Night Glare), bộ lọc Kalman của ByteTrack bị mất liên lạc trong 2-3 frames liên tiếp.</li>
              <li><strong>Hậu quả:</strong> Khi xe xuất hiện trở lại, tracker gán một <code>track_id</code> mới, gây hiện tượng <strong>ID Switch</strong> (tổng cộng 101 lần nhảy ID với ngưỡng mặc định).</li>
              <li><strong>Tác động hạ tầng:</strong> Quỹ đạo lịch sử cự ly $Z(t)$ bị đứt gãy, khiến bộ ước lượng vận tốc vi phân bị xóa trắng bộ nhớ đệm (buffer reset).</li>
            </ul>
            <div style="margin-top: auto; font-family: var(--font-mono); font-size: 11px; color: #10b981;">
              💡 Giải pháp: Nghiên cứu Ablation Study điều chỉnh <code>track_low_thresh</code> (Slide 21).
            </div>
          </div>

          <!-- Subsystem 3 Failure -->
          <div class="card track-depth">
            <div class="card-title">📏 Phân Hệ 3: Phép Chia Cho 0 Khi Xe Xa Dần</div>
            <ul class="bullet-list">
              <li><strong>Hiện tượng (Symptom):</strong> Xe phía trước tăng tốc rời xa ($v_z \le 0$) hoặc hai xe chạy song song cùng vận tốc ($v_z \approx 0$).</li>
              <li><strong>Hậu quả công thức:</strong> Phương trình $\text{TTC} = Z / v_z$ xuất hiện giá trị âm hoặc chia cho 0 ($\text{TTC} \to \infty$ hoặc nhảy vọt từ 1.2s lên 99s).</li>
              <li><strong>Rủi ro an toàn:</strong> Gây hiện tượng nhấp nháy đèn cảnh báo buồng lái (Warning Jitter), làm tài xế mất tập trung và hoang mang.</li>
            </ul>
            <div style="margin-top: auto; font-family: var(--font-mono); font-size: 11px; color: #f59e0b;">
              💡 Giải pháp: Tiêu chuẩn hóa mã lý do <code>TTC = null</code> khi $v_z \le 0.5 \text{ m/s}$ (Slide 20).
            </div>
          </div>
        </div>
      </div>
    </section>
"""
notes_p3[18] = "Tiếp theo là thất bại ở phân hệ 1 và 3: Chói đèn ban đêm khiến ByteTrack nhảy ID làm đứt gãy lịch sử cự ly; còn xe phía trước chạy nhanh hơn thì vận tốc tiếp cận âm, khiến công thức TTC bị chia cho 0. Nhóm đã nhận diện chính xác bản chất để đưa ra giải pháp kỹ thuật V2 tương ứng."

# SLIDE 19: V2 Technical Solution for Lane (ISO 17361 Standby Mode & Ego-Corridor)
slides_p3[19] = """
    <section class="slide" id="slide-19" data-slide="19">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 19 • Chương III: Đề Xuất V2</span>
          <h2 class="slide-title">GIẢI PHÁP KỸ THUẬT V2 CHO PHÂN HỆ LÀN ĐƯỜNG</h2>
          <span class="slide-subtitle">Chế độ Chờ Standby Mode chuẩn ISO 17361 kết hợp Hành lang Xe chủ Đô thị (Ego-path Virtual Corridor)</span>
        </div>
        <span class="slide-tag">V2 Lane Solution</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- Mechanism Description Card -->
          <div class="card">
            <div class="card-title">🛡️ Quy Tắc Kích Hoạt V2 Chuyển Trạng Thái (ISO 17361)</div>
            <div style="background: rgba(0,0,0,0.3); border-radius: 8px; padding: 10px 14px; border: 1px solid rgba(255,255,255,0.06); font-family: var(--font-mono); font-size: 11.5px; color: var(--cyan-neon);">
              IF (mean_anchor_conf &lt; 0.40) OR (lane_width &lt; 2.70m) OR (lane_width &gt; 4.50m):<br>
              &nbsp;&nbsp;&nbsp;&nbsp;Suppress_Lane_Extrapolation()<br>
              &nbsp;&nbsp;&nbsp;&nbsp;Active_Mode = "STANDBY_UNMARKED_URBAN"<br>
              &nbsp;&nbsp;&nbsp;&nbsp;Draw_Virtual_Corridor(width = 2.20m, axis = CU_CAM)
            </div>
            <ul class="bullet-list" style="margin-top: 6px;">
              <li><strong>Khóa cứng trục camera:</strong> Khi mất vạch sơn, hệ thống tự động thiết lập hành lang an toàn thẳng tâm camera chủ ($CU\_CAM$), triệt tiêu 100% hiện tượng uốn cong vào vỉa hè.</li>
              <li><strong>Làm mượt thời gian EMA ($\alpha = 0.70$):</strong> Loại bỏ rung lắc giật cục điểm neo giữa các khung hình liên tiếp.</li>
            </ul>
          </div>

          <!-- Visual Outcome Card -->
          <div class="card">
            <div class="card-title">🎯 Hiệu Quả Khắc Phục Trên KITTI 0000 &amp; 0001</div>
            <table class="hud-table">
              <thead>
                <tr>
                  <th>Chỉ Tiêu Đánh Giá</th>
                  <th>Phiên Bản V1 (Gốc)</th>
                  <th>Phiên Bản V2 (Đề Xuất)</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>Trạng thái khi mất vạch kẻ</td>
                  <td><span class="badge-alert">Bắt nhầm vỉa hè, xe đỗ</span></td>
                  <td><span class="badge-safe">Khóa Hành lang Xe chủ 2.20m</span></td>
                </tr>
                <tr>
                  <td>Cảnh báo chệch làn LDW</td>
                  <td><span class="badge-alert">Báo động giả liên tục</span></td>
                  <td><span class="badge-safe">Chế độ Chờ (Standby) ISO 17361</span></td>
                </tr>
                <tr>
                  <td>Độ lệch tâm ngang ảo</td>
                  <td>Lệch $> 1.80 \text{ m}$</td>
                  <td><strong>Ổn định $\pm 0.05 \text{ m}$ tâm xe</strong></td>
                </tr>
                <tr>
                  <td>Tần số gián đoạn hiển thị</td>
                  <td>Rung lắc 15-20 Hz</td>
                  <td><strong style="color:var(--cyan-neon);">Mượt mà &lt; 2 Hz nhờ EMA</strong></td>
                </tr>
              </tbody>
            </table>
            <div style="font-size: 11.5px; color: var(--text-muted); margin-top: 6px;">
              * Giải pháp đã được thẩm định thực tế trong tệp Replay tích hợp và ghi vào báo cáo chuẩn Task 2.
            </div>
          </div>
        </div>
      </div>
    </section>
"""
notes_p3[19] = "Tại tiêu chí 11, nhóm đưa ra giải pháp V2 chuẩn hóa theo ISO 17361: Khi độ tin cậy vạch kẻ dưới 0.40 hoặc chiều rộng làn ngoài khoảng 2.7m đến 4.5m, hệ thống tự động khóa chế độ Chờ Standby và phóng chiếu một Hành lang Xe chủ ảo rộng 2.20 m thẳng theo tâm camera, loại bỏ hoàn toàn các cảnh báo lệch làn giả."

# SLIDE 20: V2 Technical Solution for Depth & TTC (Adaptive Inset & Kalman CV)
slides_p3[20] = """
    <section class="slide" id="slide-20" data-slide="20">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 20 • Chương III: Đề Xuất V2</span>
          <h2 class="slide-title">GIẢI PHÁP KỸ THUẬT V2 CHO PHÂN HỆ CHIỀU SÂU &amp; TTC</h2>
          <span class="slide-subtitle">Co ngót thích nghi ROI 20%, hiệu chuẩn tuyến tính OLS với LiDAR 64 tia và Bộ lọc Kalman CV 1D</span>
        </div>
        <span class="slide-tag">V2 Depth Solution</span>
      </div>
      <div class="slide-body">
        <div class="grid-3">
          <!-- Adaptive Inset -->
          <div class="card track-depth">
            <div class="card-title">1. Co Ngót ROI 20% Thân Xe</div>
            <ul class="bullet-list">
              <li><strong>Vấn đề V1:</strong> Lấy toàn bộ bounding box bị dính mặt đường phía dưới và bầu trời phía trên, kéo lệch trung vị chiều sâu.</li>
              <li><strong>Giải pháp V2:</strong> Co ngót 20% mỗi cạnh ngang và 10% cạnh đứng:
                <br><code>ROI = [x1+0.2w, y1+0.1h, x2-0.2w, y2-0.1h]</code>
              </li>
              <li><strong>Kết quả:</strong> Tập trung 100% vào bề mặt vỏ kim loại của xe trước, triệt tiêu 95% nhiễu nền.</li>
            </ul>
          </div>

          <!-- OLS Calibration -->
          <div class="card track-depth">
            <div class="card-title">2. Hiệu Chuẩn LiDAR OLS</div>
            <div style="background: rgba(0,0,0,0.3); border-radius: 6px; padding: 8px 10px; border: 1px solid rgba(255,255,255,0.06); font-family: var(--font-mono); font-size: 11px; color: var(--cyan-neon);">
              Z_calib = 0.997823 * Z_raw + 0.059170
            </div>
            <ul class="bullet-list" style="margin-top: 6px;">
              <li><strong>Thực nghiệm 4.294 cặp điểm:</strong> Đo đạc trực tiếp với LiDAR 64 tia Velodyne HDL-64E trên KITTI.</li>
              <li><strong>Hệ số xác định:</strong> $R^2 = 0.998$, $\text{MAE} = 0.671 \text{ m}$ (sai số chỉ 2.35%).</li>
              <li>Tuyệt đối CẤM nhân hệ số cảm tính.</li>
            </ul>
          </div>

          <!-- Adaptive Kalman CV -->
          <div class="card track-depth">
            <div class="card-title">3. Bộ Lọc Kalman CV 1D</div>
            <ul class="bullet-list">
              <li><strong>Ràng buộc gia tốc vật lý ô tô:</strong> Giới hạn $|a| \le 6.0 \text{ m/s}^2$ (ngưỡng phanh tối đa của xe hơi).</li>
              <li><strong>Ma trận đo lường R(z) thích nghi:</strong>
                <br>Khi $z < 15\text{m} \implies R \approx 0.05$ (tin Camera).
                <br>Khi $z > 40\text{m} \implies R \approx 3.39$ (tin Quán tính).
              </li>
              <li><strong>Khóa TTC khi xe xa dần:</strong> Gán <code>TTC = null</code> khi $v_z \le 0.5 \text{ m/s}$.</li>
            </ul>
          </div>
        </div>
      </div>
    </section>
"""
notes_p3[20] = "Đối với Phân hệ Chiều sâu và TTC, giải pháp V2 gồm 3 trụ cột kỹ thuật: Thứ nhất, Co ngót ROI 20% để trích xuất đúng thân xe kim loại loại bỏ mặt đường; Thứ hai, phương trình hồi quy tuyến tính OLS khớp chính xác với LiDAR 64 tia đạt MAE 0.671m; Thứ ba, bộ lọc Kalman CV 1D với ràng buộc gia tốc phanh dưới 6m/s2."

# SLIDE 21: Ablation Study Subsystem 1: ByteTrack Threshold (SVG Chart)
slides_p3[21] = """
    <section class="slide" id="slide-21" data-slide="21">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 21 • Chương III: Nghiên Cứu Bóc Tách</span>
          <h2 class="slide-title">ABLATION STUDY PHÂN HỆ 1: NGƯỠNG BYTETRACK (TR-10)</h2>
          <span class="slide-subtitle">Nghiên cứu bóc tách bài toán ByteTrack thực chất: Đánh đổi giữa Nhảy ID (ID Switches) và Vết bám giả (FP Tracks)</span>
        </div>
        <span class="slide-tag">Ablation Study</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- SVG Dual-Axis Line Chart -->
          <div class="card" style="padding: 12px;">
            <div class="card-title">📈 Tác Động Của track_low_thresh Lên ID Switches &amp; IDF1</div>
            <div class="chart-container" style="height: 250px;">
              <svg class="hud-chart" viewBox="0 0 500 240">
                <!-- Axes -->
                <line x1="60" y1="20" x2="60" y2="190" stroke="rgba(255,255,255,0.2)" stroke-width="1.2"/>
                <line x1="60" y1="190" x2="440" y2="190" stroke="rgba(255,255,255,0.2)" stroke-width="1.2"/>
                <line x1="440" y1="20" x2="440" y2="190" stroke="rgba(255,255,255,0.2)" stroke-width="1.2"/>

                <!-- Left Y-Axis (ID Switches: 60 to 110) -->
                <text x="50" y="30" fill="#ef4444" font-size="8.5" text-anchor="end">110</text>
                <text x="50" y="80" fill="#ef4444" font-size="8.5" text-anchor="end">95</text>
                <text x="50" y="130" fill="#ef4444" font-size="8.5" text-anchor="end">80</text>
                <text x="50" y="180" fill="#ef4444" font-size="8.5" text-anchor="end">65</text>

                <!-- Right Y-Axis (IDF1: 58% to 62%) -->
                <text x="450" y="30" fill="#38bdf8" font-size="8.5" text-anchor="start">62.0%</text>
                <text x="450" y="80" fill="#38bdf8" font-size="8.5" text-anchor="start">61.0%</text>
                <text x="450" y="130" fill="#38bdf8" font-size="8.5" text-anchor="start">60.0%</text>
                <text x="450" y="180" fill="#38bdf8" font-size="8.5" text-anchor="start">59.0%</text>

                <!-- X Ticks: 0.10, 0.20, 0.30 -->
                <text x="120" y="205" fill="#e2e8f0" font-size="9" text-anchor="middle">thresh = 0.10</text>
                <text x="250" y="205" fill="#e2e8f0" font-size="9" text-anchor="middle">thresh = 0.20</text>
                <text x="380" y="205" fill="#00e5ff" font-size="9" font-weight="bold" text-anchor="middle">thresh = 0.30 (Ours)</text>

                <!-- Curve 1: ID Switches (101 -> 82 -> 73) in Red -->
                <!-- 101 -> y = 60, 82 -> y = 120, 73 -> y = 150 -->
                <polyline points="120,60 250,120 380,150" fill="none" stroke="#ef4444" stroke-width="2.5"/>
                <circle cx="120" cy="60" r="5" fill="#ef4444"/>
                <text x="120" y="50" fill="#ef4444" font-size="8.5" font-weight="bold" text-anchor="middle">101</text>
                <circle cx="250" cy="120" r="5" fill="#ef4444"/>
                <text x="250" y="112" fill="#ef4444" font-size="8.5" font-weight="bold" text-anchor="middle">82</text>
                <circle cx="380" cy="150" r="6" fill="#ef4444" stroke="#ffffff" stroke-width="1.5"/>
                <text x="380" y="140" fill="#ef4444" font-size="9" font-weight="bold" text-anchor="middle">73 (Thấp nhất)</text>

                <!-- Curve 2: IDF1 (59.4% -> 60.5% -> 61.22%) in Cyan -->
                <!-- 59.4 -> y = 160, 60.5 -> y = 105, 61.22 -> y = 65 -->
                <polyline points="120,160 250,105 380,65" fill="none" stroke="#38bdf8" stroke-width="2.5" stroke-dasharray="4,4"/>
                <circle cx="120" cy="160" r="5" fill="#38bdf8"/>
                <text x="120" y="175" fill="#38bdf8" font-size="8.5" text-anchor="middle">59.4%</text>
                <circle cx="250" cy="105" r="5" fill="#38bdf8"/>
                <text x="250" y="95" fill="#38bdf8" font-size="8.5" text-anchor="middle">60.5%</text>
                <circle cx="380" cy="65" r="6" fill="#38bdf8" stroke="#00e5ff" stroke-width="1.5"/>
                <text x="380" y="55" fill="#00e5ff" font-size="9" font-weight="bold" text-anchor="middle">61.22% (Cao nhất)</text>

                <!-- Legend -->
                <line x1="160" y1="25" x2="185" y2="25" stroke="#ef4444" stroke-width="2"/>
                <text x="190" y="28" fill="#ef4444" font-size="8.5">ID Switches (Giảm là Tốt)</text>
                <line x1="310" y1="25" x2="335" y2="25" stroke="#38bdf8" stroke-width="2" stroke-dasharray="3,3"/>
                <text x="340" y="28" fill="#38bdf8" font-size="8.5">IDF1 Score (Tăng là Tốt)</text>
              </svg>
            </div>
          </div>

          <!-- Technical Analysis Card -->
          <div class="card">
            <div class="card-title">🔍 Luận Chứng Khoa Học Ngưỡng Tối Ưu 0.30</div>
            <ul class="bullet-list">
              <li><strong>Tuân thủ Đề cương &amp; Slide Review 1:</strong> Bài toán Ablation Study bắt buộc của Phân hệ 1 là bóc tách ngưỡng ByteTrack, tuyệt đối không đánh tráo sang ngưỡng detector confidence.</li>
              <li><strong>Tại sao 0.10 gây hại:</strong> Ngưỡng 0.10 giữ lại quá nhiều box rác (bóng cây, đốm sáng), ép tracker phải liên kết thứ cấp (second-stage association), làm số lần nhảy ID vọt lên <strong>101 lần</strong>.</li>
              <li><strong>Điểm ngọt thực nghiệm 0.30:</strong> Lọc bỏ triệt để các box nhiễu mà vẫn giữ được vật thể bị che khuất một phần, giúp số lần nhảy ID giảm <strong>27.7%</strong> (từ 101 xuống 73) và IDF1 lập đỉnh <strong>61.22%</strong>.</li>
            </ul>
            <div style="margin-top: auto; font-family: var(--font-mono); font-size: 11.5px; color: var(--cyan-neon); background: rgba(0,229,255,0.08); padding: 8px 12px; border-radius: 6px; border: 1px solid var(--cyan-neon);">
              ✓ Minh chứng thực tế: file trajectories_0000_yolov10s.jsonl và raw_tracking_evaluation.log trong TR-12.
            </div>
          </div>
        </div>
      </div>
    </section>
"""
notes_p3[21] = "Tại tiêu chí 12 về Ablation Study, nhóm tuân thủ nghiêm ngặt yêu cầu của Review 1: bài toán bóc tách của Phân hệ 1 là ByteTrack threshold chứ không phải detector threshold. Thực nghiệm trên 834 frames chứng minh rằng nâng track_low_thresh từ 0.1 lên 0.3 đã giảm 28 lần nhảy ID và giúp IDF1 đạt đỉnh 61.22%."

print("[+] Slide Part 3 (Slides 15 to 21) authored successfully.")
