# -*- coding: utf-8 -*-
"""
generate_review_2_presentation.py
Builds the complete 28-slide HTML presentation for KLTN-ADAS Review 2.
"""

import sys, os

def build_all_slides():
    slides = []

    # ================= SLIDE 1 =================
    slides.append('''
    <!-- ================= SLIDE 1: TITLE ================= -->
    <section class="slide active" id="slide-1" data-slide="1">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 01 • Title Cover</span>
          <h2 class="slide-title">KLTN-AI-FA26AI50_GFA26AI09 • BÁO CÁO TIẾN ĐỘ REVIEW 2</h2>
          <span class="slide-subtitle">Hội đồng Đánh giá Khóa luận Tốt nghiệp Ngành Trí tuệ Nhân tạo — FPT University</span>
        </div>
        <span class="slide-tag">FA26 • Task 2 Review</span>
      </div>
      <div class="slide-body" style="justify-content: center; align-items: center; text-align: center; gap: 24px;">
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
              <li><strong>Thầy Nguyễn Xuân Huy</strong> — GVHD Chính</li>
              <li><strong>Thầy Nguyễn Quốc Trung</strong> — GVHD Phụ trách Kỹ thuật</li>
            </ul>
          </div>

          <div class="card" style="text-align: left;">
            <div class="card-title" style="font-size: 14.5px; color: var(--emerald-safe);">🏛️ ĐƠN VỊ & MÔI TRƯỜNG THỰC HIỆN</div>
            <ul class="bullet-list">
              <li><strong>Khoa Công nghệ Thông tin</strong> — Đại học FPT</li>
              <li><strong>Môi trường Thực nghiệm</strong>: Kaggle Cloud GPU (2 &times; NVIDIA Tesla T4 16GB GDDR6)</li>
            </ul>
          </div>
        </div>
      </div>
    </section>
''')

    # ================= SLIDE 2 =================
    slides.append('''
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
          <!-- Phân hệ 1 -->
          <div class="card" style="border-top: 3px solid var(--blue-accent);">
            <div class="card-title" style="color: var(--blue-accent);">🚗 PHÂN HỆ 1: VẬT CẢN & BÁM VẾT</div>
            <div style="font-size: 12px; color: var(--text-muted); font-family: var(--font-mono);">Object Detection & Multi-Object Tracking</div>
            <ul class="bullet-list" style="margin-top: 8px;">
              <li>Sàng lọc 100 epochs BDD100K 10 lớp: YOLOv10n, YOLOv8s, YOLO11s, YOLOv10s.</li>
              <li>Tích hợp ByteTrack liên kết spatial-IoU 2 giai đoạn.</li>
              <li>Triệt tiêu độ trễ NMS: Đạt suy luận tất định 9.31 ms (80.8 FPS).</li>
              <li>Đánh giá trên KITTI Tracking: Đạt 73 ID switches, IDF1 61.22%.</li>
            </ul>
            <div class="metric-row" style="margin-top: auto;">
              <span>Checkpoint / FLOPs:</span>
              <span class="metric-val">15.76 MB / 21.6 G</span>
            </div>
          </div>

          <!-- Phân hệ 2 -->
          <div class="card" style="border-top: 3px solid var(--cyan-neon);">
            <div class="card-title" style="color: var(--cyan-neon);">🛣️ PHÂN HỆ 2: LÀN ĐƯỜNG & LDW</div>
            <div style="font-size: 12px; color: var(--text-muted); font-family: var(--font-mono);">Hybrid-Anchor Lane & ISO 17361 Departure</div>
            <ul class="bullet-list" style="margin-top: 8px;">
              <li>Mô hình UFLDv2-ResNet18: Phân loại ordinal 72 hàng neo &times; 81 cột neo.</li>
              <li>Đo đạc thực tế trên 9 kịch bản CULane: F1 tổng hợp 74.50%.</li>
              <li>Tốc độ suy luận cực cao: 4.70 ms (212.8 FPS) trên GPU Tesla T4.</li>
              <li>Lọc mượt B-Spline + EMA giảm 70% rung giật ngang; phòng vệ Unmarked Road.</li>
            </ul>
            <div class="metric-row" style="margin-top: auto;">
              <span>Throughput / VRAM:</span>
              <span class="metric-val">212.8 FPS / 1,150 MB</span>
            </div>
          </div>

          <!-- Phân hệ 3 -->
          <div class="card" style="border-top: 3px solid var(--purple-accent);">
            <div class="card-title" style="color: var(--purple-accent);">📏 PHÂN HỆ 3: CHIỀU SÂU & TTC</div>
            <div style="font-size: 12px; color: var(--text-muted); font-family: var(--font-mono);">Metric Monocular Depth & ISO 15623 FCW</div>
            <ul class="bullet-list" style="margin-top: 8px;">
              <li>Mô hình Depth Anything V2 ViT-Small (24.8M tham số, khống chế 518px).</li>
              <li>Trích xuất khoảng cách qua Adaptive 20% ROI Inset + trung vị tensor.</li>
              <li>Hiệu chuẩn OLS đối chuẩn LiDAR 64 tia: MAE 0.671 m (sai số 2.35%).</li>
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
''')

    # ================= SLIDE 3 =================
    slides.append('''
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
          <!-- Bối cảnh -->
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

          <!-- Sơ đồ Sợi luồng AI -->
          <div class="card" style="display: flex; flex-direction: column; justify-content: center; align-items: center; gap: 14px; background: rgba(5, 8, 17, 0.75);">
            <div style="width: 100%; text-align: center; font-family: var(--font-mono); font-size: 12px; color: var(--text-muted);">
              SƠ ĐỒ KHỐI PHÂN RÃ LUỒNG DỮ LIỆU THỜI GIAN THỰC
            </div>
            
            <div style="width: 90%; background: rgba(56, 189, 248, 0.15); border: 1px solid var(--blue-accent); padding: 10px; border-radius: 6px; text-align: center; font-weight: 700; font-size: 13.5px;">
              📹 CAMERA RGB ĐƠN (1280 &times; 720p @ 30 FPS)
            </div>

            <div style="color: var(--cyan-neon); font-size: 18px;">&darr;</div>

            <div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10px; width: 100%;">
              <div style="background: rgba(18, 27, 48, 0.9); border: 1px solid var(--blue-accent); padding: 10px 6px; border-radius: 6px; text-align: center; font-size: 12px;">
                <strong style="color: var(--blue-accent);">Module 1: DET & TRACK</strong><br>
                YOLOv10s + ByteTrack<br>
                <span style="color: var(--cyan-neon); font-family: var(--font-mono);">9.31ms + 3.07ms</span>
              </div>
              <div style="background: rgba(18, 27, 48, 0.9); border: 1px solid var(--cyan-neon); padding: 10px 6px; border-radius: 6px; text-align: center; font-size: 12px;">
                <strong style="color: var(--cyan-neon);">Module 2: LANE & LDW</strong><br>
                UFLDv2-ResNet18<br>
                <span style="color: var(--cyan-neon); font-family: var(--font-mono);">4.70ms (212.8 FPS)</span>
              </div>
              <div style="background: rgba(18, 27, 48, 0.9); border: 1px solid var(--purple-accent); padding: 10px 6px; border-radius: 6px; text-align: center; font-size: 12px;">
                <strong style="color: var(--purple-accent);">Module 3: DEPTH & TTC</strong><br>
                Depth Anything V2 S<br>
                <span style="color: var(--cyan-neon); font-family: var(--font-mono);">15.04ms (518px)</span>
              </div>
            </div>

            <div style="color: var(--cyan-neon); font-size: 18px;">&darr;</div>

            <div style="width: 100%; background: rgba(0, 229, 255, 0.1); border: 1px dashed var(--cyan-neon); padding: 10px; border-radius: 6px; text-align: center; font-size: 12.5px;">
              <strong>BỘ ĐIỀU PHỐI AN TOÀN TRUNG TÂM (Decision Engine - 3.17 ms)</strong><br>
              <span style="color: var(--text-muted); font-size: 11.5px;">Hồi quy Theil-Sen TTC + Hiệu chuẩn OLS LiDAR + Phán quyết ISO 17361/15623</span>
            </div>

            <div style="color: var(--cyan-neon); font-size: 18px;">&darr;</div>

            <div style="width: 100%; background: rgba(16, 185, 129, 0.15); border: 1px solid var(--emerald-safe); padding: 8px; border-radius: 6px; text-align: center; font-weight: 700; font-size: 13px; color: var(--emerald-safe);">
              HUD REPLAY KHÔNG GIAN XE CHỦ (E2E Latency: 30.27 ms &rArr; 33.00 FPS)
            </div>
          </div>
        </div>
      </div>
    </section>
''')

    # ================= SLIDE 4 =================
    slides.append('''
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
          <!-- Research Questions -->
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

          <!-- Research Gap: Pixel Metric != System Metric -->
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
''')

    # Continue generating all slides...
    print("Slide 1-4 generated")
    return slides

print("Generator functions ready")
