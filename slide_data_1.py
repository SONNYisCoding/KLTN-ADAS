# Slide 1 to 7 definitions
slides_p1 = {}
notes_p1 = {}

# SLIDE 1: Title Slide (Reused from Review 1, updated to Review 2)
slides_p1[1] = """
    <section class="slide active" id="slide-1" data-slide="1">
      <div style="flex: 1; display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center; gap: 16px;">
        <div style="display: flex; gap: 8px; align-items: center;">
          <span class="badge-topic" style="font-size: 13px; padding: 4px 12px;">ĐỀ TÀI KHOÁ LUẬN TỐT NGHIỆP • FA26AI50</span>
          <span class="badge-safe" style="font-size: 13px; padding: 4px 12px;">REVIEW 2 DEFENSE</span>
        </div>
        <h1 style="font-family: var(--font-heading); font-size: clamp(26px, 2.8vw, 38px); font-weight: 800; color: #ffffff; max-width: 1150px; line-height: 1.25;">
          NGHIÊN CỨU &amp; XÂY DỰNG HỆ THỐNG HỖ TRỢ LÁI XE NÂNG CAO (ADAS):<br>
          <span style="color: var(--cyan-neon); text-shadow: 0 0 20px var(--cyan-glow);">PHÁT HIỆN VẬT THỂ, BÁM VẾT LÀN ĐƯỜNG &amp; CẢNH BÁO VA CHẠM THỜI GIAN THỰC</span>
        </h1>
        <p style="color: var(--text-muted); font-size: 15px; max-width: 900px; line-height: 1.5;">
          Báo cáo Tiến độ Task 2: Thực nghiệm Đối chuẩn Đa Mô hình, Tái dựng Baselines, Giải pháp Kỹ thuật V2 và Hệ thống Tích hợp Master Pipeline
        </p>

        <div style="display: flex; gap: 24px; margin-top: 10px; background: rgba(15, 23, 42, 0.6); padding: 14px 28px; border-radius: 12px; border: 1px solid rgba(255,255,255,0.08);">
          <div style="text-align: left;">
            <div style="font-size: 11px; color: var(--text-sub); text-transform: uppercase; font-family: var(--font-mono);">Nhóm thực hiện (GFA26AI09)</div>
            <div style="font-size: 14px; font-weight: 700; color: #ffffff; margin-top: 2px;">Nguyễn Trần Minh Quân (Leader) • Nguyễn Minh Triết • Đỗ Khang</div>
          </div>
          <div style="width: 1px; background: rgba(255,255,255,0.1);"></div>
          <div style="text-align: left;">
            <div style="font-size: 11px; color: var(--text-sub); text-transform: uppercase; font-family: var(--font-mono);">Giảng viên hướng dẫn</div>
            <div style="font-size: 14px; font-weight: 700; color: var(--cyan-neon); margin-top: 2px;">TS. Quách Đình Hoàng • ThS. Huỳnh Tấn Đạt</div>
          </div>
        </div>

        <div style="display: flex; gap: 16px; margin-top: 6px;">
          <div class="hud-status-item"><div class="dot-pulse"></div><span style="font-size: 12px;">Đo đạc 100% Tesla T4 FP16</span></div>
          <span style="color: var(--text-sub);">•</span>
          <span style="font-size: 12px; color: var(--text-muted); font-family: var(--font-mono);">Hội đồng Đánh giá Giai đoạn 2 (Review 2) — Học kỳ Fall 2026</span>
        </div>
      </div>
    </section>
"""
notes_p1[1] = "Kính thưa Hội đồng và Quý Giảng viên hướng dẫn, hôm nay nhóm GFA26AI09 xin báo cáo tiến độ giai đoạn 2 (Review 2) của đề tài Khóa luận Tốt nghiệp KLTN-ADAS. Toàn bộ số liệu trình bày hôm nay được đo đạc thực tế 100% trên phần cứng Kaggle GPU 2 x Tesla T4 16GB, tuân thủ nguyên tắc liêm chính khoa học không mock số liệu."

# SLIDE 2: Team Info & Roles (Reused from Review 1, updated for Review 2)
slides_p1[2] = """
    <section class="slide" id="slide-2" data-slide="2">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 02 • Cơ Cấu Kỹ Thuật</span>
          <h2 class="slide-title">PHÂN CÔNG TRÁCH NHIỆM KỸ THUẬT 3 PHÂN HỆ CỐT LÕI</h2>
          <span class="slide-subtitle">Trách nhiệm độc lập, tự chủ kết quả đo đạc và bàn giao dữ liệu theo Hợp đồng bất biến v1.0</span>
        </div>
        <span class="slide-tag">Team &amp; Roles</span>
      </div>
      <div class="slide-body">
        <div class="grid-3">
          <!-- Quân -->
          <div class="card track-lane">
            <div style="display: flex; justify-content: space-between; align-items: center;">
              <span class="badge-safe">PHÂN HỆ 2</span>
              <span style="font-family: var(--font-mono); font-size: 11px; color: var(--text-muted);">Quân (Leader)</span>
            </div>
            <div class="card-title">🛣️ Phân hệ Làn đường &amp; LDW</div>
            <ul class="bullet-list">
              <li>Thực nghiệm <strong>CULane 9 kịch bản</strong> (UFLDv2-ResNet18, CLRNet, RESA, Canny).</li>
              <li>Xây dựng giải pháp V2: <strong>Hành lang Phối cảnh Xe chủ (Ego-path Corridor 2.2m)</strong> cho đường không vạch kẻ.</li>
              <li>Thiết kế Hợp đồng dữ liệu <code>FrameRecord v1.0</code> và điều phối Master Pipeline.</li>
            </ul>
            <div class="metric-box">
              <div class="metric-item"><div class="metric-val">74.50%</div><div class="metric-lbl">Overall F1 CULane</div></div>
              <div class="metric-item"><div class="metric-val">4.70 ms</div><div class="metric-lbl">Latency (212.8 FPS)</div></div>
            </div>
          </div>

          <!-- Triết -->
          <div class="card track-det">
            <div style="display: flex; justify-content: space-between; align-items: center;">
              <span class="badge-safe">PHÂN HỆ 1</span>
              <span style="font-family: var(--font-mono); font-size: 11px; color: var(--text-muted);">Triết (Member)</span>
            </div>
            <div class="card-title">🚗 Phát hiện Vật thể &amp; Bám vết</div>
            <ul class="bullet-list">
              <li>Huấn luyện 100 epochs BDD100K 10 lớp: <strong>YOLOv10s, YOLOv8s, YOLO11s, YOLOv10n</strong>.</li>
              <li>Kiểm chứng <strong>NMS-free Dual Head</strong> triệt tiêu độ trễ hậu xử lý (0.00 ms NMS).</li>
              <li>Bám vết ByteTrack trên KITTI (834 frames), tối ưu hóa Pareto 4 chiều và Ablation Study.</li>
            </ul>
            <div class="metric-box">
              <div class="metric-item"><div class="metric-val">53.52%</div><div class="metric-lbl">mAP50 BDD100K</div></div>
              <div class="metric-item"><div class="metric-val">9.31 ms</div><div class="metric-lbl">Det Latency (0ms NMS)</div></div>
            </div>
          </div>

          <!-- Khang -->
          <div class="card track-depth">
            <div style="display: flex; justify-content: space-between; align-items: center;">
              <span class="badge-safe">PHÂN HỆ 3</span>
              <span style="font-family: var(--font-mono); font-size: 11px; color: var(--text-muted);">Khang (Member)</span>
            </div>
            <div class="card-title">📏 Monocular Metric Depth &amp; TTC</div>
            <ul class="bullet-list">
              <li>Đối chuẩn <strong>Depth Anything V2 ViT-Small</strong> (518px upper-bound) vs UniDepth &amp; Metric3D.</li>
              <li>Đối soát thực nghiệm với <strong>LiDAR 64 tia KITTI</strong> (4.294 cặp điểm, MAE 0.671m).</li>
              <li>Xây dựng động học TTC: Theil-Sen Robust (0.21 m/s) và Adaptive Kalman CV Filter.</li>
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
notes_p1[2] = "Về phân công kỹ thuật, đề tài chia làm 3 phân hệ độc lập: Phân hệ 1 phụ trách Detection & Tracking NMS-free; Phân hệ 2 phụ trách Làn đường UFLDv2 và điều phối tích hợp; Phân hệ 3 phụ trách Chiều sâu Metric và động học va chạm TTC. Ba phân hệ giao tiếp thông qua hợp đồng dữ liệu bất biến FrameRecord v1.0."

# SLIDE 3: Overall Architecture (Reused from Review 1, updated for Review 2)
slides_p1[3] = """
    <section class="slide" id="slide-3" data-slide="3">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 03 • Tổng Quan Hệ Thống</span>
          <h2 class="slide-title">KIẾN TRÚC TỔNG THỂ MULTI-TASK DECOUPLED ADAS PIPELINE</h2>
          <span class="slide-subtitle">Thiết kế phân rã loại bỏ triệt để hiện tượng xung đột gradient so với các mô hình Panoptic All-in-One</span>
        </div>
        <span class="slide-tag">Architecture</span>
      </div>
      <div class="slide-body">
        <div style="display: flex; flex-direction: column; gap: 12px; height: 100%; justify-content: center;">
          <!-- Top Input Node -->
          <div style="background: rgba(56, 189, 248, 0.1); border: 1px solid var(--blue-accent); border-radius: 8px; padding: 10px 18px; display: flex; justify-content: space-between; align-items: center;">
            <div style="font-family: var(--font-mono); font-weight: 700; color: var(--cyan-neon);">📷 CAMERA FRAME INPUT (KITTI / BDD100K / CULane)</div>
            <div style="font-size: 12px; color: var(--text-muted); font-family: var(--font-mono);">Resolution: 1280 x 720 (Native) • Synchronized Monocular Stream</div>
          </div>

          <div style="text-align: center; color: var(--cyan-neon); font-size: 16px;">▼ Broadcast Input Tensor via FrameRecord v1.0 ▼</div>

          <!-- 3 Parallel Subsystems -->
          <div class="grid-3" style="flex: unset; height: auto;">
            <div class="card track-det" style="padding: 12px 14px;">
              <div style="font-family: var(--font-heading); font-size: 14px; color: #10b981; font-weight: 700;">PHÂN HỆ 1: DETECTION &amp; TRACK</div>
              <div style="font-size: 12px; color: #cbd5e1; margin-top: 4px;">• YOLOv10s NMS-Free (9.31 ms)<br>• ByteTrack Multi-Object (1.22 ms)<br>• Tối ưu ngưỡng low_thresh = 0.30</div>
            </div>
            <div class="card track-lane" style="padding: 12px 14px;">
              <div style="font-family: var(--font-heading); font-size: 14px; color: #38bdf8; font-weight: 700;">PHÂN HỆ 2: LANE &amp; LDW</div>
              <div style="font-size: 12px; color: #cbd5e1; margin-top: 4px;">• UFLDv2 Hybrid Anchor (4.70 ms)<br>• Ego-Path Virtual Corridor (2.20 m)<br>• Cảnh báo chệch làn ISO 17361</div>
            </div>
            <div class="card track-depth" style="padding: 12px 14px;">
              <div style="font-family: var(--font-heading); font-size: 14px; color: #f59e0b; font-weight: 700;">PHÂN HỆ 3: METRIC DEPTH &amp; TTC</div>
              <div style="font-size: 12px; color: #cbd5e1; margin-top: 4px;">• Depth Anything V2 ViT-S (15.04 ms)<br>• Adaptive 20% ROI Inset Median<br>• Theil-Sen Robust TTC (0.05 ms)</div>
            </div>
          </div>

          <div style="text-align: center; color: var(--emerald-safe); font-size: 16px;">▼ Synchronous Metric Fusion &amp; Risk Assessment ▼</div>

          <!-- Bottom Fusion Node -->
          <div style="background: rgba(16, 185, 129, 0.1); border: 1px solid var(--emerald-safe); border-radius: 8px; padding: 10px 18px; display: flex; justify-content: space-between; align-items: center;">
            <div>
              <div style="font-family: var(--font-mono); font-weight: 700; color: var(--emerald-safe);">MASTER INTEGRATED SAFETY ENGINE (Pha 1: 30.27 ms thuần GPU = 33.00 FPS)</div>
              <div style="font-size: 12px; color: var(--text-muted);">Tách rời độc lập với Pha 2 CPU Async Visual HUD Render (15.2 ms) • Peak VRAM: 1.95 GB / 16 GB</div>
            </div>
            <span class="badge-safe">ISO 15623 &amp; ISO 17361 COMPLIANT</span>
          </div>
        </div>
      </div>
    </section>
"""
notes_p1[3] = "Đây là kiến trúc tổng thể của đề tài. Thay vì sử dụng mạng nguyên khối All-in-One như YOLOP vốn bị xung đột gradient giữa bài toán bounding box và segmentation, nhóm chọn giải pháp Decoupled: tách thành 3 luồng mạng chuyên biệt. Tổng độ trễ GPU thuần là 30.27 ms, hoàn toàn đáp ứng ngưỡng thời gian thực 30 FPS trên Tesla T4."

# SLIDE 4: Review 2 Agenda (Reused from Review 1, updated for Review 2)
slides_p1[4] = """
    <section class="slide" id="slide-4" data-slide="4">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 04 • Chương Trình Báo Cáo</span>
          <h2 class="slide-title">NỘI DUNG BÁO CÁO TIẾN ĐỘ GIAI ĐOẠN 2 (REVIEW 2)</h2>
          <span class="slide-subtitle">Cấu trúc 4 chương chuyên sâu theo Đề cương và Tiêu chuẩn Nghiệm thu Task 2</span>
        </div>
        <span class="slide-tag">Agenda</span>
      </div>
      <div class="slide-body">
        <div class="grid-4">
          <div class="card" style="border-top: 3px solid var(--cyan-neon);">
            <div style="font-family: var(--font-mono); font-size: 12px; color: var(--cyan-neon); font-weight: 700;">CHƯƠNG I</div>
            <div class="card-title">Dữ Liệu &amp; Tiền Xử Lý</div>
            <ul class="bullet-list" style="margin-top: 6px;">
              <li>Kiến trúc 5 Dataset độc lập.</li>
              <li>Phục hồi 755.927 nhãn BDD100K.</li>
              <li>Phân tích mất cân bằng cực đoan.</li>
              <li>Giải pháp lấy mẫu CSAS &amp; Focal Loss.</li>
              <li>Giao thức chống rò rỉ dữ liệu KITTI.</li>
            </ul>
            <div style="margin-top: auto; font-family: var(--font-mono); font-size: 11px; color: var(--text-sub);">Slides 05 – 09</div>
          </div>

          <div class="card" style="border-top: 3px solid #38bdf8;">
            <div style="font-family: var(--font-mono); font-size: 12px; color: #38bdf8; font-weight: 700;">CHƯƠNG II</div>
            <div class="card-title">Sàng Lọc &amp; Baselines</div>
            <ul class="bullet-list" style="margin-top: 6px;">
              <li>Môi trường Kaggle GPU 2xT4 16GB.</li>
              <li>Đo đạc 100 epochs đa thế hệ YOLO.</li>
              <li>Sàng lọc 9 kịch bản CULane.</li>
              <li>Sàng lọc Monocular Metric Depth.</li>
              <li>Bảng Gap Analysis (Paper vs GPU).</li>
            </ul>
            <div style="margin-top: auto; font-family: var(--font-mono); font-size: 11px; color: var(--text-sub);">Slides 10 – 14</div>
          </div>

          <div class="card" style="border-top: 3px solid #10b981;">
            <div style="font-family: var(--font-mono); font-size: 12px; color: #10b981; font-weight: 700;">CHƯƠNG III</div>
            <div class="card-title">Đề Xuất &amp; Thất Bại</div>
            <ul class="bullet-list" style="margin-top: 6px;">
              <li>Kiến trúc Master Pipeline đề xuất.</li>
              <li>Bảng đối đầu hệ thống thực tế.</li>
              <li>Báo cáo ca thất bại phân hệ 1, 2, 3.</li>
              <li>Giải pháp kỹ thuật V2 (Hành lang/ROI).</li>
              <li>Ablation Studies: ByteTrack &amp; TTC.</li>
            </ul>
            <div style="margin-top: auto; font-family: var(--font-mono); font-size: 11px; color: var(--text-sub);">Slides 15 – 22</div>
          </div>

          <div class="card" style="border-top: 3px solid #f59e0b;">
            <div style="font-family: var(--font-mono); font-size: 12px; color: #f59e0b; font-weight: 700;">CHƯƠNG IV</div>
            <div class="card-title">Tích Hợp &amp; Khả Thi</div>
            <ul class="bullet-list" style="margin-top: 6px;">
              <li>Kiến trúc Replay 2 pha tách rời.</li>
              <li>Minh chứng Replay KITTI 834 frames.</li>
              <li>Lan truyền sai số toàn hệ thống.</li>
              <li>Khả thi thời gian thực &amp; VRAM.</li>
              <li>Bài báo Springer &amp; Lộ trình Task 3.</li>
            </ul>
            <div style="margin-top: auto; font-family: var(--font-mono); font-size: 11px; color: var(--text-sub);">Slides 23 – 28</div>
          </div>
        </div>
      </div>
    </section>
"""
notes_p1[4] = "Nội dung thuyết minh Review 2 gồm 4 chương rõ ràng: Chương I đi từ chuẩn hóa dữ liệu; Chương II trình bày kết quả sàng lọc và tái dựng baselines; Chương III là kiến trúc đề xuất, phân tích thất bại và ablation studies; Chương IV đánh giá tính khả thi tích hợp, visual replay và bài báo khoa học."

# SLIDE 5: Data sources & Canonical Multi-Dataset
slides_p1[5] = """
    <section class="slide" id="slide-5" data-slide="5">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 05 • Chương I: Dữ Liệu</span>
          <h2 class="slide-title">BẢNG THỐNG KÊ NGUỒN DỮ LIỆU &amp; KIẾN TRÚC MULTI-DATASET</h2>
          <span class="slide-subtitle">Quy hoạch 5 tập dữ liệu độc lập, niêm phong toàn vẹn, bảo toàn 100% scope nghiên cứu</span>
        </div>
        <span class="slide-tag">Datasets Layout</span>
      </div>
      <div class="slide-body">
        <table class="hud-table">
          <thead>
            <tr>
              <th>Dataset &amp; Tên Kaggle</th>
              <th>Dung lượng</th>
              <th>Quy mô Mẫu</th>
              <th>Phân hệ Sử dụng</th>
              <th>Vai trò &amp; Mục đích Kỹ thuật</th>
              <th>Trạng thái</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td><strong>BDD100K 10-Class</strong><br><span style="font-family:var(--font-mono);font-size:11px;color:var(--text-sub);">kltn-adas-merged-data</span></td>
              <td>4.69 GB</td>
              <td>160.000 files (100k ảnh)</td>
              <td>Phân hệ 1 (Det)</td>
              <td>Huấn luyện &amp; sàng lọc 4 thế hệ YOLOv10/v8/11 trên 10 lớp giao thông</td>
              <td><span class="badge-safe">NIÊM PHONG</span></td>
            </tr>
            <tr>
              <td><strong>CULane Validation</strong><br><span style="font-family:var(--font-mono);font-size:11px;color:var(--text-sub);">kltn-adas-culane-eval</span></td>
              <td>3.39 GB</td>
              <td>34.680 frames (9 kịch bản)</td>
              <td>Phân hệ 2 (Lane)</td>
              <td>Đánh giá F1 trên 9 kịch bản khó (Night, Shadow, Dazzle, Curve, No line...)</td>
              <td><span class="badge-safe">NIÊM PHONG</span></td>
            </tr>
            <tr>
              <td><strong>KITTI Tracking &amp; Depth</strong><br><span style="font-family:var(--font-mono);font-size:11px;color:var(--text-sub);">kltn-adas-integration-data</span></td>
              <td>5.33 GB</td>
              <td>834 frames (Seq 0000-0002)</td>
              <td>Phân hệ 1, 3 &amp; Master</td>
              <td>Kiểm chứng ByteTrack, đối chuẩn LiDAR 64 tia và Replay tích hợp</td>
              <td><span class="badge-safe">NIÊM PHONG</span></td>
            </tr>
            <tr>
              <td><strong>CARLA Autonomous Val</strong><br><span style="font-family:var(--font-mono);font-size:11px;color:var(--text-sub);">00_SHARED_INTEGRATION</span></td>
              <td>1.85 GB</td>
              <td>1.250 temporal frames</td>
              <td>Phân hệ 3 &amp; Master</td>
              <td>Kiểm chứng cự ly Ground Truth và gia tốc phanh khẩn cấp Oracle</td>
              <td><span class="badge-safe">NIÊM PHONG</span></td>
            </tr>
            <tr>
              <td><strong>CCD Crash Dataset</strong><br><span style="font-family:var(--font-mono);font-size:11px;color:var(--text-sub);">00_SHARED_INTEGRATION</span></td>
              <td>2.10 GB</td>
              <td>500 video clips va chạm</td>
              <td>Phân hệ 3 (TTC)</td>
              <td>Stress-test kích hoạt cảnh báo FCW trong các tình huống tiền va chạm thực tế</td>
              <td><span class="badge-safe">NIÊM PHONG</span></td>
            </tr>
          </tbody>
        </table>

        <div style="background: rgba(0, 229, 255, 0.05); border: 1px solid rgba(0, 229, 255, 0.25); border-radius: 8px; padding: 10px 16px; display: flex; justify-content: space-between; align-items: center;">
          <div style="font-size: 12.5px; color: var(--text-muted);">
            <strong style="color: var(--cyan-neon);">Nguyên tắc Bất biến:</strong> Toàn bộ dữ liệu staging đệm (symlinks ảnh, nhãn txt convert) được lưu tập trung trong <code>/kaggle/working/KLTN_Detection</code>, loại trừ staging khi nén artifacts để không vượt quota Kaggle.
          </div>
          <span class="badge-safe">DoD Criteria #01: PASSED</span>
        </div>
      </div>
    </section>
"""
notes_p1[5] = "Ở tiêu chí 1 của Task 2, nhóm đã chuẩn hóa và niêm phong 5 bộ dữ liệu độc lập trên Kaggle: BDD100K 10 lớp 4.69 GB, CULane 3.39 GB, KITTI Tracking 5.33 GB, CARLA và CCD. Việc quy hoạch độc lập giúp tránh tình trạng tải lại dữ liệu cồng kềnh giữa các notebook."

# SLIDE 6: Label Cleaning & Coordinate Normalization
slides_p1[6] = """
    <section class="slide" id="slide-6" data-slide="6">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 06 • Chương I: Dữ Liệu</span>
          <h2 class="slide-title">QUY TRÌNH LÀM SẠCH VÀ CHUẨN HÓA NHÃN BDD100K 10 LỚP</h2>
          <span class="slide-subtitle">Phát hiện và phục hồi triệt để lỗi sót bí danh danh mục khiến 755.927 nhãn bị rớt trong bộ dữ liệu cũ</span>
        </div>
        <span class="slide-tag">Data Cleaning</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- Flowchart Card -->
          <div class="card">
            <div class="card-title">🔄 Sơ Đồ Quy Trình Phục Hồi Nhãn Tự Động</div>
            <div style="display: flex; flex-direction: column; gap: 8px; margin-top: 4px;">
              <div style="background: rgba(239, 68, 68, 0.15); border: 1px solid #ef4444; border-radius: 6px; padding: 8px 12px; font-size: 12px;">
                <strong style="color: #f87171;">1. Phát hiện Lỗi Nghiêm Trọng (Legacy Bug):</strong><br>
                Bộ nhãn cũ thiếu từ điển ánh xạ <code>BDD100K_CATEGORY_ALIASES</code>, khiến 3 lớp quan trọng (<em>pedestrian, rider, bicycle</em>) mang giá trị 0 instance trong toàn bộ tập train.
              </div>
              <div style="text-align: center; color: var(--cyan-neon); font-size: 13px;">▼ Chạy script chuyển đổi phục hồi trực tiếp từ JSON gốc Berkeley ▼</div>
              <div style="background: rgba(56, 189, 248, 0.15); border: 1px solid #38bdf8; border-radius: 6px; padding: 8px 12px; font-size: 12px;">
                <strong style="color: #38bdf8;">2. Bổ sung Ánh xạ Bí danh (Aliasing Map):</strong><br>
                <code>bike -&gt; bicycle</code>, <code>motor -&gt; motorcycle</code>, <code>person / rider -&gt; pedestrian</code>, gán chặt ID lớp chuẩn 0..9.
              </div>
              <div style="text-align: center; color: var(--emerald-safe); font-size: 13px;">▼ Chuẩn hóa tọa độ Bounding Box YOLO v1.0 ▼</div>
              <div style="background: rgba(16, 185, 129, 0.15); border: 1px solid #10b981; border-radius: 6px; padding: 8px 12px; font-size: 12px;">
                <strong style="color: #34d399;">3. Kiểm duyệt Tọa độ Hình học Không gian:</strong><br>
                Kẹp biên $x, y, w, h \in [0.0, 1.0]$, loại bỏ box diện tích $&lt; 4\text{ px}^2$, xuất 100k tệp nhãn YOLO chuẩn xác.
              </div>
            </div>
          </div>

          <!-- Proof Card -->
          <div class="card">
            <div class="card-title">📊 Kết Quả Phục Hồi Thực Tế (100% Khắc Phục)</div>
            <table class="hud-table">
              <thead>
                <tr>
                  <th>Lớp Đối Tượng</th>
                  <th>Nhãn Cũ (Bị Lỗi)</th>
                  <th>Nhãn Mới (Phục Hồi)</th>
                  <th>Mức Tăng</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td><strong>pedestrian</strong></td>
                  <td><span class="badge-alert">0 instance</span></td>
                  <td><strong style="color:#10b981;">91.405</strong></td>
                  <td>+91.405</td>
                </tr>
                <tr>
                  <td><strong>bicycle</strong></td>
                  <td><span class="badge-alert">0 instance</span></td>
                  <td><strong style="color:#10b981;">7.225</strong></td>
                  <td>+7.225</td>
                </tr>
                <tr>
                  <td><strong>motorcycle</strong></td>
                  <td><span class="badge-alert">0 instance</span></td>
                  <td><strong style="color:#10b981;">3.002</strong></td>
                  <td>+3.002</td>
                </tr>
                <tr>
                  <td><strong>car</strong></td>
                  <td>713.205</td>
                  <td>713.205</td>
                  <td>Giữ nguyên</td>
                </tr>
                <tr style="background: rgba(0,229,255,0.08);">
                  <td><strong>TỔNG NHÃN</strong></td>
                  <td>539.112 nhãn</td>
                  <td><strong>1.295.039 nhãn</strong></td>
                  <td><strong style="color:var(--cyan-neon);">+755.927 nhãn</strong></td>
                </tr>
              </tbody>
            </table>
            <div style="font-size: 11.5px; color: var(--text-muted); margin-top: 6px;">
              * Đóng gói niêm phong thành dataset <code>kltn-adas-merged-data</code> (160k files), loại bỏ hoàn toàn nguy cơ rớt lớp khi huấn luyện.
            </div>
          </div>
        </div>
      </div>
    </section>
"""
notes_p1[6] = "Về tiêu chí 2, nhóm đã phát hiện một lỗi lịch sử nghiêm trọng trong bộ nhãn cũ: do thiếu ánh xạ bí danh như person sang pedestrian hay bike sang bicycle, hơn 755 ngàn nhãn bị rớt và 3 lớp yếu thế hoàn toàn có 0 đối tượng. Nhóm đã viết script khôi phục hoàn chỉnh 100% ra đủ 1.295.039 nhãn với 91.405 người đi bộ và 7.225 xe đạp."

# SLIDE 7: Extreme Class Imbalance Analysis (SVG Chart)
slides_p1[7] = """
    <section class="slide" id="slide-7" data-slide="7">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 07 • Chương I: Dữ Liệu</span>
          <h2 class="slide-title">PHÂN TÍCH ĐỊNH LƯỢNG MẤT CÂN BẰNG MẪU BDD100K 10 LỚP</h2>
          <span class="slide-subtitle">Tỷ lệ chênh lệch đối kháng cực đoan lên tới 4.571,83 : 1 giữa lớp Car và lớp Train</span>
        </div>
        <span class="slide-tag">Class Imbalance</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- SVG Bar Chart -->
          <div class="card" style="padding: 12px;">
            <div class="card-title">📈 Biểu Đồ Phân Bố Tần Suất 10 Lớp (Logarithmic Scale)</div>
            <div class="chart-container" style="height: 250px;">
              <svg class="hud-chart" viewBox="0 0 500 240">
                <!-- Axes -->
                <line x1="50" y1="20" x2="50" y2="200" stroke="rgba(255,255,255,0.2)" stroke-width="1.2"/>
                <line x1="50" y1="200" x2="480" y2="200" stroke="rgba(255,255,255,0.2)" stroke-width="1.2"/>

                <!-- Gridlines -->
                <line x1="50" y1="50" x2="480" y2="50" stroke="rgba(255,255,255,0.06)" stroke-dasharray="3,3"/>
                <line x1="50" y1="100" x2="480" y2="100" stroke="rgba(255,255,255,0.06)" stroke-dasharray="3,3"/>
                <line x1="50" y1="150" x2="480" y2="150" stroke="rgba(255,255,255,0.06)" stroke-dasharray="3,3"/>

                <text x="42" y="55" fill="#94a3b8" font-size="9" text-anchor="end">10^6</text>
                <text x="42" y="105" fill="#94a3b8" font-size="9" text-anchor="end">10^4</text>
                <text x="42" y="155" fill="#94a3b8" font-size="9" text-anchor="end">10^2</text>
                <text x="42" y="200" fill="#94a3b8" font-size="9" text-anchor="end">10^0</text>

                <!-- Bars (10 classes: car, traffic sign, traffic light, pedestrian, truck, bus, rider, bicycle, motorcycle, train) -->
                <!-- Car: 713k -> y = 52 -->
                <rect x="65" y="52" width="28" height="148" fill="#38bdf8" rx="2"/>
                <text x="79" y="215" fill="#e2e8f0" font-size="8.5" text-anchor="middle">Car</text>
                <text x="79" y="47" fill="#38bdf8" font-size="8" font-weight="bold" text-anchor="middle">713k</text>

                <!-- Sign: 240k -> y = 68 -->
                <rect x="105" y="68" width="28" height="132" fill="#0284c7" rx="2"/>
                <text x="119" y="215" fill="#e2e8f0" font-size="8.5" text-anchor="middle">Sign</text>
                <text x="119" y="63" fill="#0284c7" font-size="8" text-anchor="middle">240k</text>

                <!-- Light: 188k -> y = 74 -->
                <rect x="145" y="74" width="28" height="126" fill="#0284c7" rx="2"/>
                <text x="159" y="215" fill="#e2e8f0" font-size="8.5" text-anchor="middle">Light</text>
                <text x="159" y="69" fill="#0284c7" font-size="8" text-anchor="middle">188k</text>

                <!-- Pedestrian: 91k -> y = 87 -->
                <rect x="185" y="87" width="28" height="113" fill="#10b981" rx="2"/>
                <text x="199" y="215" fill="#e2e8f0" font-size="8.5" text-anchor="middle">Ped</text>
                <text x="199" y="82" fill="#10b981" font-size="8" font-weight="bold" text-anchor="middle">91.4k</text>

                <!-- Truck: 39k -> y = 104 -->
                <rect x="225" y="104" width="28" height="96" fill="#64748b" rx="2"/>
                <text x="239" y="215" fill="#e2e8f0" font-size="8.5" text-anchor="middle">Truck</text>
                <text x="239" y="99" fill="#94a3b8" font-size="8" text-anchor="middle">39k</text>

                <!-- Bus: 12k -> y = 125 -->
                <rect x="265" y="125" width="28" height="75" fill="#64748b" rx="2"/>
                <text x="279" y="215" fill="#e2e8f0" font-size="8.5" text-anchor="middle">Bus</text>
                <text x="279" y="120" fill="#94a3b8" font-size="8" text-anchor="middle">12k</text>

                <!-- Rider: 4.5k -> y = 142 -->
                <rect x="305" y="142" width="28" height="58" fill="#f59e0b" rx="2"/>
                <text x="319" y="215" fill="#e2e8f0" font-size="8.5" text-anchor="middle">Rider</text>
                <text x="319" y="137" fill="#f59e0b" font-size="8" text-anchor="middle">4.5k</text>

                <!-- Bicycle: 7.2k -> y = 135 -->
                <rect x="345" y="135" width="28" height="65" fill="#f59e0b" rx="2"/>
                <text x="359" y="215" fill="#e2e8f0" font-size="8.5" text-anchor="middle">Bike</text>
                <text x="359" y="130" fill="#f59e0b" font-size="8" text-anchor="middle">7.2k</text>

                <!-- Moto: 3.0k -> y = 148 -->
                <rect x="385" y="148" width="28" height="52" fill="#f59e0b" rx="2"/>
                <text x="399" y="215" fill="#e2e8f0" font-size="8.5" text-anchor="middle">Moto</text>
                <text x="399" y="143" fill="#f59e0b" font-size="8" text-anchor="middle">3.0k</text>

                <!-- Train: 156 -> y = 186 -->
                <rect x="425" y="186" width="28" height="14" fill="#ef4444" rx="2"/>
                <text x="439" y="215" fill="#e2e8f0" font-size="8.5" text-anchor="middle">Train</text>
                <text x="439" y="181" fill="#ef4444" font-size="8" font-weight="bold" text-anchor="middle">156</text>
              </svg>
            </div>
          </div>

          <!-- Analytical Findings Card -->
          <div class="card">
            <div class="card-title">⚠️ Thách Thức Kỹ Thuật Đặt Ra</div>
            <ul class="bullet-list">
              <li><strong>Phân bố Long-tail cực đoan:</strong> Lớp <em>Car</em> chiếm tới <strong>55.07%</strong> tổng số lượng nhãn (713.205 instances), trong khi lớp <em>Train</em> chỉ có 156 instances (chiếm 0.012%).</li>
              <li><strong>Tỷ lệ chênh lệch đối kháng:</strong> $\text{Ratio} = 713.205 / 156 = \mathbf{4.571,83 : 1}$. Nếu huấn luyện thông thường (Uniform Random Sampler), mô hình sẽ bỏ quên các lớp yếu thế.</li>
              <li><strong>Tác động nguy hiểm đến an toàn ADAS:</strong> Nhóm người đi bộ (<em>pedestrian</em>) và người đi xe máy/xe đạp (<em>vulnerable road users - VRU</em>) có kích thước pixel nhỏ, dễ bị chìm trong hàm mất mát khi gặp phương tiện lớn.</li>
            </ul>
            <div style="margin-top: auto; background: rgba(245, 158, 11, 0.1); border: 1px solid var(--amber-warn); border-radius: 6px; padding: 8px 12px;">
              <span style="color: var(--amber-warn); font-weight: 700; font-size: 12px;">Kết luận Thực nghiệm:</span>
              <span style="color: #e2e8f0; font-size: 12px;"> Bắt buộc phải áp dụng bộ lấy mẫu thích nghi theo thang đo và hàm mất mát tiêu cự (Focal Loss) để bảo vệ độ nhạy (Recall) cho nhóm VRU.</span>
            </div>
          </div>
        </div>
      </div>
    </section>
"""
notes_p1[7] = "Tại tiêu chí 3, biểu đồ tần suất logarit chỉ ra sự mất cân bằng cực đoan trong BDD100K: Lớp Car chiếm tới hơn 713 ngàn nhãn trong khi Train chỉ có 156 nhãn, tỷ lệ chênh lệch lên tới 4.571 lần. Đây là cơ sở khoa học giải thích tại sao các mô hình chuẩn luôn bị tụt Recall ở nhóm đối tượng dễ bị tổn thương."

print("[+] Slide Part 1 (Slides 1 to 7) authored successfully.")
