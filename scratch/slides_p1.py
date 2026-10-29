# -*- coding: utf-8 -*-
"""slides_p1.py: Slides 1 to 7"""

def get_p1():
    return [
        # Slide 1: Title Cover
        '''
    <!-- ================= SLIDE 1: TITLE COVER ================= -->
    <section class="slide active" id="slide-1" data-slide="1">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 01 • Title Cover</span>
          <h2 class="slide-title">KLTN-AI-FA26AI50_GFA26AI09 • BÁO CÁO TIẾN ĐỘ REVIEW 2</h2>
          <span class="slide-subtitle">Hội đồng Đánh giá Khóa luận Tốt nghiệp Ngành Trí tuệ Nhân tạo — FPT University</span>
        </div>
        <span class="slide-tag">FA26 • Review 2 Defense</span>
      </div>
      <div class="slide-body" style="justify-content: center; align-items: center; text-align: center; gap: 22px;">
        <div style="max-width: 1000px; display: flex; flex-direction: column; gap: 14px;">
          <div style="font-family: var(--font-mono); font-size: 18px; color: var(--cyan-neon); letter-spacing: 1.5px; font-weight: 700;">
            MÃ ĐỀ TÀI: FA26AI50 • MÃ NHÓM: GFA26AI09
          </div>
          <h1 style="font-family: var(--font-heading); font-size: clamp(24px, 2.3vw, 34px); font-weight: 800; color: #ffffff; line-height: 1.25;">
            HỆ THỐNG HỖ TRỢ LÁI XE THỜI GIAN THỰC DỰA TRÊN THỊ GIÁC MÁY TÍNH:<br>
            NHẬN DIỆN LÀN ĐƯỜNG, VẬT CẢN VÀ CẢNH BÁO VA CHẠM
          </h1>
          <p style="font-size: clamp(14px, 1.1vw, 16px); color: var(--text-muted); max-width: 880px; margin: 0 auto;">
            Real-Time Vision-Based Lane Detection, Object Detection, and Collision Warning System for Driver Assistance
          </p>
        </div>

        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 20px; width: 100%; max-width: 920px; margin-top: 8px;">
          <div class="card" style="text-align: left;">
            <div class="card-title" style="font-size: 14.5px; color: var(--blue-accent);">👨‍🏫 GIẢNG VIÊN HƯỚNG DẪN</div>
            <ul class="bullet-list">
              <li><strong>Thầy Nguyễn Xuân Huy</strong> — Giảng viên Hướng dẫn Chính</li>
              <li><strong>Thầy Nguyễn Quốc Trung</strong> — Giảng viên Phụ trách Kỹ thuật</li>
            </ul>
          </div>

          <div class="card" style="text-align: left;">
            <div class="card-title" style="font-size: 14.5px; color: var(--emerald-safe);">🏛️ ĐƠN VỊ & NỀN TẢNG THỰC HIỆN</div>
            <ul class="bullet-list">
              <li><strong>Bộ môn Trí tuệ Nhân tạo</strong> — Đại học FPT</li>
              <li><strong>Hạ tầng Thực nghiệm</strong>: Kaggle Cloud GPU (2 &times; NVIDIA Tesla T4 16GB GDDR6)</li>
            </ul>
          </div>
        </div>
      </div>
    </section>
        ''',

        # Slide 2: Technical Division
        '''
    <!-- ================= SLIDE 2: SUBSYSTEM STRUCTURE ================= -->
    <section class="slide" id="slide-2" data-slide="2">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 02 • Technical Division</span>
          <h2 class="slide-title">CƠ CẤU PHÂN CÔNG & QUẢN TRỊ 3 PHÂN HỆ KỸ THUẬT</h2>
          <span class="slide-subtitle">Trách nhiệm kỹ thuật module độc lập gắn kết qua Hợp đồng dữ liệu bất biến FrameRecord v1.0</span>
        </div>
        <span class="slide-tag">Modular Architecture</span>
      </div>
      <div class="slide-body">
        <div class="grid-3">
          <div class="card" style="border-top: 3px solid var(--blue-accent);">
            <div class="card-title" style="color: var(--blue-accent);">🚗 PHÂN HỆ 1: VẬT CẢN & BÁM VẾT</div>
            <div style="font-size: 12px; color: var(--text-muted); font-family: var(--font-mono);">Object Detection & Tracking</div>
            <ul class="bullet-list" style="margin-top: 8px;">
              <li>Sàng lọc 100 epochs BDD100K 10 lớp: YOLOv10n, YOLOv8s, YOLO11s, YOLOv10s.</li>
              <li>Tích hợp ByteTrack liên kết spatial-IoU 2 giai đoạn.</li>
              <li>Triệt tiêu trễ NMS: Suy luận tất định <strong>9.31 ms (80.8 FPS)</strong>.</li>
              <li>Đánh giá KITTI Tracking: Đạt 73 ID switches, IDF1 61.22%.</li>
            </ul>
            <div class="metric-row" style="margin-top: auto;">
              <span>Checkpoint / FLOPs:</span>
              <span class="metric-val">15.76 MB / 21.6 G</span>
            </div>
          </div>

          <div class="card" style="border-top: 3px solid var(--cyan-neon);">
            <div class="card-title" style="color: var(--cyan-neon);">🛣️ PHÂN HỆ 2: LÀN ĐƯỜNG & LDW</div>
            <div style="font-size: 12px; color: var(--text-muted); font-family: var(--font-mono);">Hybrid-Anchor Lane & ISO 17361</div>
            <ul class="bullet-list" style="margin-top: 8px;">
              <li>Mô hình UFLDv2-ResNet18: Phân loại neo 72 hàng &times; 81 cột.</li>
              <li>Đo đạc 9 kịch bản CULane: F1 tổng hợp <strong>74.50%</strong>.</li>
              <li>Tốc độ suy luận GPU: <strong>4.70 ms (212.8 FPS)</strong>.</li>
              <li>Lọc mượt B-Spline + EMA giảm 70% rung giật; phòng vệ Unmarked Road.</li>
            </ul>
            <div class="metric-row" style="margin-top: auto;">
              <span>Throughput / VRAM:</span>
              <span class="metric-val">212.8 FPS / 1,150 MB</span>
            </div>
          </div>

          <div class="card" style="border-top: 3px solid var(--purple-accent);">
            <div class="card-title" style="color: var(--purple-accent);">📏 PHÂN HỆ 3: CHIỀU SÂU & TTC</div>
            <div style="font-size: 12px; color: var(--text-muted); font-family: var(--font-mono);">Metric Depth & ISO 15623 FCW</div>
            <ul class="bullet-list" style="margin-top: 8px;">
              <li>Depth Anything V2 ViT-Small (24.8M tham số, khống chế 518px).</li>
              <li>Trích xuất khoảng cách qua Adaptive 20% ROI Inset + trung vị tensor.</li>
              <li>Hiệu chuẩn OLS đối chuẩn LiDAR 64 tia: <strong>MAE 0.671 m (sai số 2.35%)</strong>.</li>
              <li>Hồi quy động học Theil-Sen Robust: Sai số vận tốc 0.21 m/s, sai số TTC 0.05 s.</li>
            </ul>
            <div class="metric-row" style="margin-top: auto;">
              <span>LiDAR GT Pairs / MAE:</span>
              <span class="metric-val">4,294 cặp / 0.671 m</span>
            </div>
          </div>
        </div>
      </div>
    </section>
        ''',

        # Slide 3: Problem Statement
        '''
    <!-- ================= SLIDE 3: PROBLEM STATEMENT ================= -->
    <section class="slide" id="slide-3" data-slide="3">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 03 • Problem Statement</span>
          <h2 class="slide-title">BÀI TOÁN & SƠ ĐỒ LUỒNG THỊ GIÁC ADAS CAMERA ĐƠN</h2>
          <span class="slide-subtitle">Camera RGB đơn chi phí thấp thay thế cụm cảm biến LiDAR đắt đỏ trên xe thương mại</span>
        </div>
        <span class="slide-tag">Perception Flow</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <div class="card" style="justify-content: space-around;">
            <div class="card-title" style="color: var(--cyan-neon);">🎯 Vấn đề Thực tế & Mục tiêu Đề tài</div>
            <ul class="bullet-list">
              <li><strong>Thực trạng tai nạn</strong>: Theo WHO (2023), 1.19 triệu ca tử vong/năm; trên 90% nguyên nhân do mất tập trung, phán đoán sai cự ly và phản xạ phanh trễ.</li>
              <li><strong>Rào cản LiDAR/RADAR</strong>: Giá thành đắt đỏ (500 – 10,000 USD), dễ báo động giả / phanh gấp (Phantom Braking) do nhiễu phản xạ kim loại, nắp cống hoặc thời tiết xấu.</li>
              <li><strong>Giải pháp Camera RGB đơn</strong>: Tận dụng tối đa ngữ nghĩa thị giác (Vision Semantics), trích xuất đồng thời 3 luồng nhận thức với chi phí phần cứng quang học cực thấp.</li>
              <li><strong>Ràng buộc an toàn chuẩn mực</strong>: Vận hành thời gian thực &ge; 30 FPS, tuân thủ nghiêm ngặt chuẩn ISO 17361 (Lệch làn LDW) và ISO 15623 (Cảnh báo va chạm FCW).</li>
            </ul>
            <div style="background: rgba(0, 229, 255, 0.08); border: 1px solid var(--cyan-neon); border-radius: 6px; padding: 10px; font-size: 13px;">
              <span style="color: var(--cyan-neon); font-weight: 700;">Ý tưởng Cốt lõi:</span> 1 Luồng Camera RGB &rarr; 3 Phân hệ song song tất định &rarr; Hợp đồng FrameRecord v1.0 &rarr; Ra quyết định an toàn.
            </div>
          </div>

          <div class="card" style="display: flex; flex-direction: column; justify-content: center; align-items: center; gap: 12px; background: rgba(5, 8, 17, 0.75);">
            <div style="width: 100%; text-align: center; font-family: var(--font-mono); font-size: 12px; color: var(--text-muted);">
              SƠ ĐỒ KHỐI PHÂN RÃ LUỒNG DỮ LIỆU THỜI GIAN THỰC
            </div>
            
            <div style="width: 90%; background: rgba(56, 189, 248, 0.15); border: 1px solid var(--blue-accent); padding: 10px; border-radius: 6px; text-align: center; font-weight: 700; font-size: 13.5px;">
              📹 CAMERA RGB ĐƠN (1280 &times; 720p @ 30 FPS)
            </div>

            <div style="color: var(--cyan-neon); font-size: 18px;">&darr;</div>

            <div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 8px; width: 100%;">
              <div style="background: rgba(18, 27, 48, 0.9); border: 1px solid var(--blue-accent); padding: 10px 4px; border-radius: 6px; text-align: center; font-size: 11.5px;">
                <strong style="color: var(--blue-accent);">Module 1: DET & TRACK</strong><br>
                YOLOv10s + ByteTrack<br>
                <span style="color: var(--cyan-neon); font-family: var(--font-mono);">9.31ms + 3.07ms</span>
              </div>
              <div style="background: rgba(18, 27, 48, 0.9); border: 1px solid var(--cyan-neon); padding: 10px 4px; border-radius: 6px; text-align: center; font-size: 11.5px;">
                <strong style="color: var(--cyan-neon);">Module 2: LANE & LDW</strong><br>
                UFLDv2-ResNet18<br>
                <span style="color: var(--cyan-neon); font-family: var(--font-mono);">4.70ms (212.8 FPS)</span>
              </div>
              <div style="background: rgba(18, 27, 48, 0.9); border: 1px solid var(--purple-accent); padding: 10px 4px; border-radius: 6px; text-align: center; font-size: 11.5px;">
                <strong style="color: var(--purple-accent);">Module 3: DEPTH & TTC</strong><br>
                Depth Anything V2 S<br>
                <span style="color: var(--cyan-neon); font-family: var(--font-mono);">15.04ms (518px)</span>
              </div>
            </div>

            <div style="color: var(--cyan-neon); font-size: 18px;">&darr;</div>

            <div style="width: 100%; background: rgba(0, 229, 255, 0.1); border: 1px dashed var(--cyan-neon); padding: 10px; border-radius: 6px; text-align: center; font-size: 12px;">
              <strong>BỘ ĐIỀU PHỐI AN TOÀN TRUNG TÂM (Decision Engine - 3.17 ms)</strong><br>
              <span style="color: var(--text-muted); font-size: 11px;">Theil-Sen Robust TTC + Hiệu chuẩn OLS LiDAR + Phán quyết ISO 17361/15623</span>
            </div>

            <div style="color: var(--cyan-neon); font-size: 18px;">&darr;</div>

            <div style="width: 100%; background: rgba(16, 185, 129, 0.15); border: 1px solid var(--emerald-safe); padding: 8px; border-radius: 6px; text-align: center; font-weight: 700; font-size: 13px; color: var(--emerald-safe);">
              HUD REPLAY KHÔNG GIAN XE CHỦ (E2E Latency: 30.27 ms &rArr; 33.00 FPS)
            </div>
          </div>
        </div>
      </div>
    </section>
        ''',

        # Slide 4: Research Questions & Gap
        '''
    <!-- ================= SLIDE 4: RESEARCH QUESTIONS & GAPS ================= -->
    <section class="slide" id="slide-4" data-slide="4">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 04 • Research Questions & Gap</span>
          <h2 class="slide-title">CÂU HỎI NGHIÊN CỨU & KHOẢNG TRỐNG "PIXEL != SYSTEM METRIC"</h2>
          <span class="slide-subtitle">Ranh giới khoa học giữa đo đạc hình ảnh cục bộ và an toàn động học xe thực tế</span>
        </div>
        <span class="slide-tag">Academic Gaps</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <div class="card" style="justify-content: space-around;">
            <div class="card-title" style="color: var(--cyan-neon);">🎯 3 Câu hỏi Nghiên cứu Cốt lõi (RQ)</div>
            <ul class="bullet-list">
              <li><strong>RQ1 (Độ trễ tất định & NMS-Free)</strong>: Làm thế nào loại bỏ hoàn toàn hiện tượng đột biến trễ phi tất định của thuật toán NMS để bảo đảm độ trễ phân vị p95 &le; 33 ms trong cảnh đông đúc?</li>
              <li><strong>RQ2 (Tính bền vững làn đường)</strong>: Cơ chế phân loại neo hàng/cột (Hybrid Anchors) kết hợp hành lang ảo xe chủ (Ego-path Corridor) giải quyết bài toán mất vạch kẻ đường đô thị thế nào?</li>
              <li><strong>RQ3 (Khoảng cách & TTC Metric)</strong>: Làm thế nào khắc phục tính bất định tỷ lệ vật lý của camera đơn để đạt sai số cự ly &le; 1.0 m và cảnh báo va chạm trước TTC &ge; 1.6 s?</li>
            </ul>
            <div class="metric-row">
              <span>Mục tiêu Chuẩn hóa:</span>
              <span class="metric-val">Đáp ứng trọn vẹn ISO 17361 & ISO 15623</span>
            </div>
          </div>

          <div class="card" style="justify-content: space-around; border-color: rgba(245, 158, 11, 0.4);">
            <div class="card-title" style="color: var(--amber-warn);">🔍 Khoảng Trống Học Thuật: "Pixel Metric &ne; System Metric"</div>
            <ul class="bullet-list">
              <li><strong>Nghịch lý độ đo cục bộ</strong>: Mô hình Monocular Depth SOTA (Depth Anything V2) đạt chỉ số học thuật rất đẹp (AbsRel = 0.075), nhưng <em>AbsRel thấp trên pixel không đồng nghĩa với cự ly chính xác tại tâm vật thể</em> (bị nhiễu mặt đường, bóng đổ, kính xe).</li>
              <li><strong>Bung vỡ động học khi tính vi phân</strong>: Lấy đạo hàm khoảng cách đơn thuần bằng Sai phân hữu hạn (Finite Difference) gây khuếch đại nhiễu làm nhảy vọt vận tốc &gt; 3.9 m/s, khiến cảnh báo TTC bị nhấp nháy liên tục (Flickering Warning).</li>
              <li><strong>Đóng góp phương pháp luận của nhóm</strong>: Xây dựng cầu nối vững chắc từ <em>Pixel Depth &rarr; Adaptive ROI Inset &rarr; OLS LiDAR Calibration &rarr; Theil-Sen Robust TTC Engine</em>.</li>
            </ul>
            <div class="metric-row" style="border-left-color: var(--amber-warn);">
              <span>Bước đột phá:</span>
              <span class="metric-val" style="color: var(--amber-warn);">Sai số TTC từ 3.97s &darr; 0.05s</span>
            </div>
          </div>
        </div>
      </div>
    </section>
        ''',

        # Slide 5: Data Ecosystem Map
        '''
    <!-- ================= SLIDE 5: DATA ECOSYSTEM ================= -->
    <section class="slide" id="slide-5" data-slide="5">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 05 • Data Ecosystem</span>
          <h2 class="slide-title">HỆ SINH THÁI DỮ LIỆU ĐA TÁC VỤ CHO 3 PHÂN HỆ</h2>
          <span class="slide-subtitle">Bản đồ tích hợp 5 bộ dữ liệu chuẩn quốc tế phục vụ huấn luyện, sàng lọc và kiểm thử sức chịu tải</span>
        </div>
        <span class="slide-tag">Chapter I • Datasets</span>
      </div>
      <div class="slide-body">
        <div class="grid-4" style="grid-template-columns: repeat(5, 1fr); gap: 10px;">
          <div class="card" style="border-top: 3px solid var(--blue-accent);">
            <div class="card-title" style="font-size: 13px; color: var(--blue-accent);">BDD100K 10-CLASS</div>
            <span class="badge badge-cyan" style="font-size: 10px;">Phân hệ 1 • OD</span>
            <ul class="bullet-list" style="font-size: 11.5px; gap: 4px; margin-top: 6px;">
              <li>100,000 khung hình đô thị đa thời tiết & ánh sáng.</li>
              <li>Phục hồi 755,927 nhãn sau khi sửa category aliases.</li>
              <li>Đầy đủ 10 lớp vật cản đường bộ chuẩn.</li>
            </ul>
            <div class="metric-row" style="font-size: 11px; margin-top: auto; padding: 4px 6px;">
              <span>Volume:</span>
              <span class="metric-val">4.69 GB (160k files)</span>
            </div>
          </div>

          <div class="card" style="border-top: 3px solid var(--cyan-neon);">
            <div class="card-title" style="font-size: 13px; color: var(--cyan-neon);">CULANE BENCHMARK</div>
            <span class="badge badge-cyan" style="font-size: 10px;">Phân hệ 2 • Lane</span>
            <ul class="bullet-list" style="font-size: 11.5px; gap: 4px; margin-top: 6px;">
              <li>Bộ dữ liệu chuẩn SOTA đánh giá làn đường.</li>
              <li>Tập val chính thức gồm 44,355 khung hình.</li>
              <li>Đủ 9 kịch bản thực tế (Normal, Night, Curve, No line...).</li>
            </ul>
            <div class="metric-row" style="font-size: 11px; margin-top: auto; padding: 4px 6px;">
              <span>Scenarios:</span>
              <span class="metric-val">9 Kịch bản (3.39 GB)</span>
            </div>
          </div>

          <div class="card" style="border-top: 3px solid var(--purple-accent);">
            <div class="card-title" style="font-size: 13px; color: var(--purple-accent);">KITTI TRACKING</div>
            <span class="badge badge-cyan" style="font-size: 10px;">Phân hệ 1 & 3</span>
            <ul class="bullet-list" style="font-size: 11.5px; gap: 4px; margin-top: 6px;">
              <li>Đầy đủ: 21 sequences train (8,008f) + 29 seqs test.</li>
              <li>Task 2: Chạy kiểm thử ổn định 3 sequences (834 frames).</li>
              <li>Đồng bộ cảm biến LiDAR Velodyne HDL-64E.</li>
            </ul>
            <div class="metric-row" style="font-size: 11px; margin-top: auto; padding: 4px 6px;">
              <span>LiDAR GT:</span>
              <span class="metric-val">64 tia đối chuẩn</span>
            </div>
          </div>

          <div class="card" style="border-top: 3px solid var(--rose-alert);">
            <div class="card-title" style="font-size: 13px; color: var(--rose-alert);">CAR CRASH (CCD)</div>
            <span class="badge badge-alert" style="font-size: 10px;">Stress-Test • FCW</span>
            <ul class="bullet-list" style="font-size: 11.5px; gap: 4px; margin-top: 6px;">
              <li>4,500 video va chạm xe hơi thực tế từ Dashcam.</li>
              <li>Kiểm thử độ nhạy cảnh báo va chạm khẩn cấp.</li>
              <li>Không nhận vơ metric depth GT; chỉ stress-test rủi ro.</li>
            </ul>
            <div class="metric-row" style="font-size: 11px; margin-top: auto; padding: 4px 6px;">
              <span>Clips:</span>
              <span class="metric-val">4,500 Tai nạn</span>
            </div>
          </div>

          <div class="card" style="border-top: 3px solid var(--emerald-safe);">
            <div class="card-title" style="font-size: 13px; color: var(--emerald-safe);">CARLA SIMULATOR</div>
            <span class="badge badge-safe" style="font-size: 10px;">Oracle GT Baseline</span>
            <ul class="bullet-list" style="font-size: 11.5px; gap: 4px; margin-top: 6px;">
              <li>Môi trường mô phỏng 3D động học xe chủ hoàn hảo.</li>
              <li>Ground Truth cự ly & vận tốc tuyệt đối (Zero Noise).</li>
              <li>Đo đạc trần cận trên (Upper-bound) thuật toán TTC.</li>
            </ul>
            <div class="metric-row" style="font-size: 11px; margin-top: auto; padding: 4px 6px;">
              <span>Role:</span>
              <span class="metric-val">Oracle Reference</span>
            </div>
          </div>
        </div>
      </div>
    </section>
        ''',

        # Slide 6: Label Recovery & Data Cleaning
        '''
    <!-- ================= SLIDE 6: LABEL RECOVERY FLOWCHART ================= -->
    <section class="slide" id="slide-6" data-slide="6">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 06 • Label Recovery Protocol</span>
          <h2 class="slide-title">QUY TRÌNH LÀM SẠCH & PHỤC HỒI NHÃN 10 LỚP BDD100K</h2>
          <span class="slide-subtitle">Khắc phục triệt để lỗi mất nhãn lịch sử (Aliases Drop), phục hồi 755,927 annotations cho VRU</span>
        </div>
        <span class="slide-tag">Data Engineering</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <div class="card" style="justify-content: space-around;">
            <div class="card-title" style="color: var(--cyan-neon);">⚙️ Bản chất Kỹ thuật & Sự cố Lịch sử</div>
            <ul class="bullet-list">
              <li><strong>Sự cố nhãn cũ</strong>: Bộ dữ liệu BDD100K cũ từng bị lỗi parser thiếu bí danh (<code>category aliases</code>), dẫn đến việc 755,927 nhãn bị bỏ rơi (drop) và 3 lớp yếu thế quan trọng nhất (<em>pedestrian, bicycle, motorcycle</em>) bị mang giá trị <strong>0 instance</strong>.</li>
              <li><strong>Hệ quả học máy</strong>: Mô hình khi huấn luyện không thể nhận diện được người đi bộ và xe máy, gây rủi ro an toàn chết người cho hệ thống ADAS đô thị.</li>
              <li><strong>Giải pháp triệt để</strong>: Tải nhãn gốc từ Berkeley DeepDrive, xây dựng bảng ánh xạ bí danh chính quy và trích xuất lại toàn bộ 100% nhãn 10 lớp sang định dạng YOLO chuẩn.</li>
            </ul>
            <div class="metric-row">
              <span>Số lượng nhãn VRU được phục hồi:</span>
              <span class="metric-val">91,405 người • 7,225 xe đạp • 3,002 xe máy</span>
            </div>
          </div>

          <div class="card" style="display: flex; flex-direction: column; justify-content: center; align-items: center; background: rgba(5, 8, 17, 0.7);">
            <div style="font-family: var(--font-mono); font-size: 12px; color: var(--text-muted); margin-bottom: 8px;">
              FLOWCHART XỬ LÝ NHÃN CHÍNH QUI BDD100K
            </div>
            
            <div style="display: flex; flex-direction: column; align-items: center; gap: 8px; width: 100%;">
              <div style="background: rgba(244, 63, 94, 0.15); border: 1px solid var(--rose-alert); padding: 8px 16px; border-radius: 6px; font-size: 12px; width: 85%; text-align: center;">
                📁 Berkeley BDD100K Raw JSON (bdd100k_labels_images_train/val.json)
              </div>
              <div style="color: var(--cyan-neon); font-size: 14px;">&darr;</div>
              <div style="background: rgba(245, 158, 11, 0.15); border: 1px solid var(--amber-warn); padding: 8px 16px; border-radius: 6px; font-size: 12px; width: 85%; text-align: center;">
                🔄 Bảng Ánh xạ Bí danh: {'pedestrian': 'pedestrian', 'bike': 'bicycle', 'motor': 'motorcycle'}
              </div>
              <div style="color: var(--cyan-neon); font-size: 14px;">&darr;</div>
              <div style="background: rgba(0, 229, 255, 0.15); border: 1px solid var(--cyan-neon); padding: 8px 16px; border-radius: 6px; font-size: 12px; width: 85%; text-align: center;">
                🛡️ Bộ lọc Hợp lệ (Zero Drop Filtering): Chuyển đổi BBox sang (x_center, y_center, w, h)
              </div>
              <div style="color: var(--cyan-neon); font-size: 14px;">&darr;</div>
              <div style="background: rgba(16, 185, 129, 0.15); border: 1px solid var(--emerald-safe); padding: 8px 16px; border-radius: 6px; font-size: 12px; width: 85%; text-align: center; font-weight: 700; color: var(--emerald-safe);">
                ✅ Tập nhãn Chuẩn 10 Lớp Hoàn chỉnh: canonical/BDD100K/labels/100k (65.26 MB)
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
        ''',

        # Slide 7: Class Imbalance
        '''
    <!-- ================= SLIDE 7: CLASS IMBALANCE BAR CHART ================= -->
    <section class="slide" id="slide-7" data-slide="7">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 07 • Long-Tail Distribution</span>
          <h2 class="slide-title">PHÂN TÍCH ĐỊNH LƯỢNG MẤT CÂN BẰNG MẪU ĐỐI KHÁNG</h2>
          <span class="slide-subtitle">Biểu đồ thanh ngang thể hiện tỷ lệ chênh lệch cực đoan 4,571 : 1 giữa lớp Car và lớp Train</span>
        </div>
        <span class="slide-tag">Distribution Analysis</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <div class="card" style="justify-content: space-around;">
            <div class="card-title" style="color: var(--rose-alert);">⚠️ Thách thức Mất cân bằng Đuôi dài (Long-Tail)</div>
            <ul class="bullet-list">
              <li><strong>Phân bố tự nhiên của giao thông</strong>: Xe con (Car) áp đảo hoàn toàn với <strong>713,206 mẫu</strong>, trong khi Tàu hỏa (Train) chỉ có <strong>156 mẫu</strong> và Xe máy (Motorcycle) chỉ có <strong>3,002 mẫu</strong>.</li>
              <li><strong>Tỷ lệ mất cân bằng đối kháng</strong>: Đạt mức kỷ lục <strong>4,571.83 : 1</strong>.</li>
              <li><strong>Rủi ro thuật toán</strong>: Nếu huấn luyện bằng Cross-Entropy thông thường, gradient từ lớp Car sẽ đè bẹp các lớp hiếm, khiến mô hình đạt mAP chung cao nhưng hoàn toàn mù tịt trước các đối tượng yếu thế (VRU) nguy hiểm.</li>
            </ul>
            <div class="metric-row" style="border-left-color: var(--rose-alert);">
              <span>Mức chênh lệch mẫu:</span>
              <span class="metric-val" style="color: var(--rose-alert);">713,206 vs 156 (4,571x)</span>
            </div>
          </div>

          <div class="card" style="display: flex; flex-direction: column; justify-content: center;">
            <div style="font-family: var(--font-mono); font-size: 12px; color: var(--text-muted); margin-bottom: 10px; text-align: center;">
              PHÂN BỐ SỐ LƯỢNG MẪU 10 LỚP BDD100K (LOGARITHMIC SCALE)
            </div>
            
            <div style="display: flex; flex-direction: column; gap: 7px; width: 100%; font-size: 11.5px; font-family: var(--font-mono);">
              <div style="display: flex; align-items: center; gap: 8px;">
                <span style="width: 75px; text-align: right;">Car</span>
                <div style="flex: 1; background: rgba(255,255,255,0.06); border-radius: 3px; height: 16px; overflow: hidden;">
                  <div style="width: 100%; background: var(--cyan-neon); height: 100%;"></div>
                </div>
                <span style="width: 70px; text-align: right; color: var(--cyan-neon); font-weight: 700;">713,206</span>
              </div>

              <div style="display: flex; align-items: center; gap: 8px;">
                <span style="width: 75px; text-align: right;">Traffic Sign</span>
                <div style="flex: 1; background: rgba(255,255,255,0.06); border-radius: 3px; height: 16px; overflow: hidden;">
                  <div style="width: 40%; background: var(--blue-accent); height: 100%;"></div>
                </div>
                <span style="width: 70px; text-align: right;">280,000</span>
              </div>

              <div style="display: flex; align-items: center; gap: 8px;">
                <span style="width: 75px; text-align: right;">Traffic Light</span>
                <div style="flex: 1; background: rgba(255,255,255,0.06); border-radius: 3px; height: 16px; overflow: hidden;">
                  <div style="width: 32%; background: var(--blue-accent); height: 100%;"></div>
                </div>
                <span style="width: 70px; text-align: right;">220,000</span>
              </div>

              <div style="display: flex; align-items: center; gap: 8px;">
                <span style="width: 75px; text-align: right;">Pedestrian</span>
                <div style="flex: 1; background: rgba(255,255,255,0.06); border-radius: 3px; height: 16px; overflow: hidden;">
                  <div style="width: 20%; background: var(--emerald-safe); height: 100%;"></div>
                </div>
                <span style="width: 70px; text-align: right; color: var(--emerald-safe); font-weight: 700;">91,405</span>
              </div>

              <div style="display: flex; align-items: center; gap: 8px;">
                <span style="width: 75px; text-align: right;">Truck</span>
                <div style="flex: 1; background: rgba(255,255,255,0.06); border-radius: 3px; height: 16px; overflow: hidden;">
                  <div style="width: 14%; background: var(--purple-accent); height: 100%;"></div>
                </div>
                <span style="width: 70px; text-align: right;">40,000</span>
              </div>

              <div style="display: flex; align-items: center; gap: 8px;">
                <span style="width: 75px; text-align: right;">Bus</span>
                <div style="flex: 1; background: rgba(255,255,255,0.06); border-radius: 3px; height: 16px; overflow: hidden;">
                  <div style="width: 9%; background: var(--purple-accent); height: 100%;"></div>
                </div>
                <span style="width: 70px; text-align: right;">16,000</span>
              </div>

              <div style="display: flex; align-items: center; gap: 8px;">
                <span style="width: 75px; text-align: right;">Rider</span>
                <div style="flex: 1; background: rgba(255,255,255,0.06); border-radius: 3px; height: 16px; overflow: hidden;">
                  <div style="width: 6%; background: var(--amber-warn); height: 100%;"></div>
                </div>
                <span style="width: 70px; text-align: right;">7,500</span>
              </div>

              <div style="display: flex; align-items: center; gap: 8px;">
                <span style="width: 75px; text-align: right;">Bicycle</span>
                <div style="flex: 1; background: rgba(255,255,255,0.06); border-radius: 3px; height: 16px; overflow: hidden;">
                  <div style="width: 5.5%; background: var(--amber-warn); height: 100%;"></div>
                </div>
                <span style="width: 70px; text-align: right; color: var(--amber-warn); font-weight: 700;">7,225</span>
              </div>

              <div style="display: flex; align-items: center; gap: 8px;">
                <span style="width: 75px; text-align: right;">Motorcycle</span>
                <div style="flex: 1; background: rgba(255,255,255,0.06); border-radius: 3px; height: 16px; overflow: hidden;">
                  <div style="width: 3.5%; background: var(--rose-alert); height: 100%;"></div>
                </div>
                <span style="width: 70px; text-align: right; color: var(--rose-alert); font-weight: 700;">3,002</span>
              </div>

              <div style="display: flex; align-items: center; gap: 8px;">
                <span style="width: 75px; text-align: right;">Train</span>
                <div style="flex: 1; background: rgba(255,255,255,0.06); border-radius: 3px; height: 16px; overflow: hidden;">
                  <div style="width: 1.5%; background: var(--rose-alert); height: 100%;"></div>
                </div>
                <span style="width: 70px; text-align: right; color: var(--rose-alert); font-weight: 700;">156</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
        '''
    ]
