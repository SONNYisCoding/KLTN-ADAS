# slides_content_vn_5_to_16.py
# Các Slide từ 5 đến 16 cho Bài Báo Cáo Học Thuật Review 2 (Bản Tiếng Việt)

SLIDE_05_VN = """
    <!-- ================= SLIDE 5: KIẾN TRÚC DỮ LIỆU ================= -->
    <section class="slide" id="slide-5" data-slide="5">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 05 • Kiến trúc Dữ liệu</span>
          <h2 class="slide-title">BẢN ĐỒ 5 BỘ DỮ LIỆU CHUẨN ĐỐI SÁNH ĐA NHIỆM</h2>
          <span class="slide-subtitle">Năm bộ dữ liệu độc lập phục vụ nhận diện 2D, bám vết thời gian, độ sâu mét và kiểm thử an toàn</span>
        </div>
        <span class="slide-tag">Kiến trúc Dữ liệu</span>
      </div>
      <div class="slide-body">
        <div class="grid-2" style="gap: 16px;">
          <!-- Trái: Sơ đồ Kiến trúc Dữ liệu -->
          <div class="card" style="justify-content: space-between;">
            <div class="card-title" style="color: var(--cyan-neon);">🗺️ Phân bổ Tập Dữ liệu Độc lập theo Phân hệ</div>
            <div style="width: 100%; height: 320px; display: flex; align-items: center; justify-content: center;">
              <svg viewBox="0 0 540 310" style="width: 100%; height: 100%; font-family: var(--font-mono);">
                <!-- Khung Trung tâm -->
                <rect x="180" y="125" width="180" height="60" rx="8" fill="rgba(0, 229, 255, 0.12)" stroke="var(--cyan-neon)" stroke-width="2"/>
                <text x="270" y="152" fill="#ffffff" font-size="13" font-weight="700" text-anchor="middle">ADAS PERCEPTION</text>
                <text x="270" y="170" fill="var(--cyan-neon)" font-size="11" text-anchor="middle">Master Pipeline Core</text>

                <!-- Dataset 1: BDD100K -->
                <rect x="20" y="20" width="160" height="65" rx="6" fill="rgba(16, 185, 129, 0.1)" stroke="var(--emerald-safe)" stroke-width="1.5"/>
                <text x="100" y="42" fill="#ffffff" font-size="12" font-weight="700" text-anchor="middle">BDD100K (10 Lớp)</text>
                <text x="100" y="60" fill="var(--text-muted)" font-size="10" text-anchor="middle">100k Ảnh • Object Detection</text>
                <text x="100" y="74" fill="var(--emerald-safe)" font-size="9" text-anchor="middle">Gói Niêm Phong 4.69 GB</text>
                <line x1="140" y1="85" x2="210" y2="125" stroke="var(--emerald-safe)" stroke-width="1.5" stroke-dasharray="4,4"/>

                <!-- Dataset 2: CULane -->
                <rect x="360" y="20" width="160" height="65" rx="6" fill="rgba(56, 189, 248, 0.1)" stroke="var(--blue-accent)" stroke-width="1.5"/>
                <text x="440" y="42" fill="#ffffff" font-size="12" font-weight="700" text-anchor="middle">CULane (9 Kịch bản)</text>
                <text x="440" y="60" fill="var(--text-muted)" font-size="10" text-anchor="middle">133k Khung hình • Row Anchors</text>
                <text x="440" y="74" fill="var(--blue-accent)" font-size="9" text-anchor="middle">Tập Val Chuẩn 3.39 GB</text>
                <line x1="400" y1="85" x2="330" y2="125" stroke="var(--blue-accent)" stroke-width="1.5" stroke-dasharray="4,4"/>

                <!-- Dataset 3: KITTI Tracking -->
                <rect x="20" y="225" width="160" height="65" rx="6" fill="rgba(245, 158, 11, 0.1)" stroke="var(--amber-warn)" stroke-width="1.5"/>
                <text x="100" y="247" fill="#ffffff" font-size="12" font-weight="700" text-anchor="middle">KITTI Tracking</text>
                <text x="100" y="265" fill="var(--text-muted)" font-size="10" text-anchor="middle">834 Frames Replay • LiDAR</text>
                <text x="100" y="279" fill="var(--amber-warn)" font-size="9" text-anchor="middle">Quỹ đạo Động học</text>
                <line x1="140" y1="225" x2="210" y2="185" stroke="var(--amber-warn)" stroke-width="1.5" stroke-dasharray="4,4"/>

                <!-- Dataset 4: CCD Tai Nạn -->
                <rect x="360" y="225" width="160" height="65" rx="6" fill="rgba(244, 63, 94, 0.1)" stroke="var(--rose-alert)" stroke-width="1.5"/>
                <text x="440" y="247" fill="#ffffff" font-size="12" font-weight="700" text-anchor="middle">Car Crash Dataset (CCD)</text>
                <text x="440" y="265" fill="var(--text-muted)" font-size="10" text-anchor="middle">4.500 Video • Ca Nguy Hiểm</text>
                <text x="440" y="279" fill="var(--rose-alert)" font-size="9" text-anchor="middle">Kiểm thử Cực hạn FCW</text>
                <line x1="400" y1="225" x2="330" y2="185" stroke="var(--rose-alert)" stroke-width="1.5" stroke-dasharray="4,4"/>
              </svg>
            </div>
            <div style="font-size: 11.5px; color: var(--text-sub); text-align: center;">
              Cấu trúc tách rời từng tập dữ liệu bảo đảm tính kiểm thử khách quan, triệt tiêu hiện tượng ô nhiễm chéo giữa các tác vụ.
            </div>
          </div>

          <!-- Phải: Thông số Kỹ thuật Tập Dữ liệu -->
          <div class="card" style="justify-content: space-around;">
            <div class="card-title" style="color: var(--blue-accent);">📊 Quy chuẩn và Đặc trưng Dữ liệu</div>
            <ul class="bullet-list" style="font-size: 13.5px; gap: 10px;">
              <li><strong>BDD100K 10 Lớp</strong>: Quy mô 100k ảnh đa dạng thời tiết, ban đêm chói đèn và đô thị. Phục hồi đầy đủ 3 lớp đối tượng yếu thế (VRU).</li>
              <li><strong>CULane Benchmark</strong>: 133k khung hình bao quát 9 điều kiện khắc nghiệt (bóng râm, chói đèn, ban đêm, đường cong, mất vạch kẻ).</li>
              <li><strong>KITTI Temporal Tracking</strong>: Chuỗi thời gian liên tục 834 khung hình đối chuẩn trực tiếp với LiDAR 64 tia Velodyne ($Z \le 80\text{m}$).</li>
              <li><strong>Car Crash Dataset (CCD)</strong>: Bộ video va chạm thực tế kiểm thử ngưỡng kích hoạt cảnh báo va chạm trước (TTC).</li>
              <li><strong>CARLA Simulator</strong>: Dữ liệu mô phỏng cung cấp Ground Truth 3D tuyệt đối để xác lập giới hạn sai số trên lý thuyết.</li>
            </ul>
            <div class="metric-box">
              <div class="metric-item">
                <div class="metric-val">5</div>
                <div class="metric-lbl">Bộ Benchmark</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">100%</div>
                <div class="metric-lbl">Tách Rời Tác Vụ</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">4.69 GB</div>
                <div class="metric-lbl">Gói Niêm Phong</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
"""

SLIDE_06_VN = """
    <!-- ================= SLIDE 6: PHỤC HỒI NHÃN BDD100K ================= -->
    <section class="slide" id="slide-6" data-slide="6">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 06 • Tiền Xử Lý Dữ Liệu</span>
          <h2 class="slide-title">PHỤC HỒI NHÃN 10 LỚP & QUY TRÌNH LÀM SẠCH BDD100K</h2>
          <span class="slide-subtitle">Sửa lỗi thiếu bí danh danh mục, khôi phục 755.927 nhãn cho người đi bộ và phương tiện hai bánh</span>
        </div>
        <span class="slide-tag">Làm sạch Nhãn</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- Lưu đồ Phục hồi Nhãn -->
          <div class="card" style="justify-content: space-between;">
            <div class="card-title" style="color: var(--emerald-safe);">⚙️ Luồng Xử Lý Khắc Phục Lỗi Nhãn Bí Danh</div>
            <div style="width: 100%; height: 310px; display: flex; align-items: center; justify-content: center;">
              <svg viewBox="0 0 520 280" style="width: 100%; height: 100%; font-family: var(--font-mono);">
                <!-- Bước 1 -->
                <rect x="20" y="30" width="135" height="70" rx="6" fill="rgba(244, 63, 94, 0.12)" stroke="var(--rose-alert)" stroke-width="1.5"/>
                <text x="87" y="55" fill="#ffffff" font-size="11" font-weight="700" text-anchor="middle">Bộ Parser Cũ</text>
                <text x="87" y="72" fill="var(--rose-alert)" font-size="10" text-anchor="middle">Thiếu Quy Tắc Alias</text>
                <text x="87" y="88" fill="var(--text-sub)" font-size="9" text-anchor="middle">755k Nhãn Bị Rớt</text>

                <!-- Mũi tên 1 -->
                <line x1="155" y1="65" x2="195" y2="65" stroke="var(--cyan-neon)" stroke-width="2"/>
                <polygon points="195,60 205,65 195,70" fill="var(--cyan-neon)"/>

                <!-- Bước 2 -->
                <rect x="205" y="30" width="155" height="70" rx="6" fill="rgba(0, 229, 255, 0.12)" stroke="var(--cyan-neon)" stroke-width="1.5"/>
                <text x="282" y="55" fill="#ffffff" font-size="11" font-weight="700" text-anchor="middle">Khắc Phục Alias Map</text>
                <text x="282" y="72" fill="var(--cyan-neon)" font-size="10" text-anchor="middle">Khớp Đúng Danh Mục</text>
                <text x="282" y="88" fill="var(--text-sub)" font-size="9" text-anchor="middle">pedestrian, bike, motor</text>

                <!-- Mũi tên 2 -->
                <line x1="360" y1="65" x2="400" y2="65" stroke="var(--cyan-neon)" stroke-width="2"/>
                <polygon points="400,60 410,65 400,70" fill="var(--cyan-neon)"/>

                <!-- Bước 3 -->
                <rect x="410" y="30" width="95" height="70" rx="6" fill="rgba(16, 185, 129, 0.12)" stroke="var(--emerald-safe)" stroke-width="1.5"/>
                <text x="457" y="55" fill="#ffffff" font-size="11" font-weight="700" text-anchor="middle">100% Nhãn</text>
                <text x="457" y="72" fill="var(--emerald-safe)" font-size="10" text-anchor="middle">Đủ 10 Lớp</text>
                <text x="457" y="88" fill="var(--text-sub)" font-size="9" text-anchor="middle">1.289k Instances</text>

                <!-- Mũi tên xuống -->
                <line x1="282" y1="100" x2="282" y2="150" stroke="var(--purple-accent)" stroke-width="2"/>
                <polygon points="277,150 282,160 287,150" fill="var(--purple-accent)"/>

                <!-- Hộp Đóng gói -->
                <rect x="80" y="160" width="405" height="90" rx="8" fill="rgba(168, 85, 247, 0.1)" stroke="var(--purple-accent)" stroke-width="1.5"/>
                <text x="282" y="185" fill="#ffffff" font-size="12" font-weight="700" text-anchor="middle">Dataset Chuẩn Niêm Phong: kltn-adas-merged-data</text>
                <text x="282" y="205" fill="#c084fc" font-size="11" text-anchor="middle">4.69 GB • 160.000 tệp (ảnh + nhãn txt tọa độ chuẩn)</text>
                <text x="282" y="225" fill="var(--text-muted)" font-size="10" text-anchor="middle">Niêm phong mã băm SHA-256 • Tự túc hoàn toàn</text>
              </svg>
            </div>
          </div>

          <!-- Chi tiết Thống kê -->
          <div class="card" style="justify-content: space-around;">
            <div class="card-title" style="color: var(--cyan-neon);">📈 Thống Kê Số Lượng Nhãn Phục Hồi</div>
            <ul class="bullet-list" style="font-size: 14px;">
              <li><strong>Bản chất lỗi cũ</strong>: Script convert cũ thiếu ánh xạ bí danh (`BDD100K_CATEGORY_ALIASES`), dẫn đến việc 3 lớp quan trọng mang giá trị 0 instance trong tập train/val.</li>
              <li><strong>Kết quả phục hồi trực tiếp từ JSON gốc</strong>:
                <br>• Phục hồi <strong>+91.405 Người đi bộ (pedestrian)</strong> (sống còn cho bài toán FCW/VRU).
                <br>• Phục hồi <strong>+7.225 Xe đạp (bicycle)</strong> & <strong>+3.002 Xe máy (motorcycle)</strong>.
              </li>
              <li><strong>Chuẩn An toàn Ô tô</strong>: Đáp ứng yêu cầu bảo vệ đối tượng yếu thế theo chuẩn Euro NCAP và ISO 26262.</li>
            </ul>
            <div class="metric-box">
              <div class="metric-item">
                <div class="metric-val">+755.927</div>
                <div class="metric-lbl">Nhãn Phục Hồi</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">10 / 10</div>
                <div class="metric-lbl">Lớp Hiện Diện</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">0</div>
                <div class="metric-lbl">Lớp Bị Rớt</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
"""

SLIDE_07_VN = """
    <!-- ================= SLIDE 7: MẤT CÂN BẰNG LỚP ================= -->
    <section class="slide" id="slide-7" data-slide="7">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 07 • Phân Bố Mẫu</span>
          <h2 class="slide-title">PHÂN TÍCH ĐỊNH LƯỢNG MẤT CÂN BẰNG MẪU BDD100K</h2>
          <span class="slide-subtitle">Tỷ lệ mất cân bằng đối kháng cực đoan 4.571,8 : 1 giữa ô tô con và các phương tiện hiếm</span>
        </div>
        <span class="slide-tag">Mất cân bằng Mẫu</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- Biểu đồ Thanh Ngang SVG -->
          <div class="card" style="justify-content: space-between;">
            <div class="card-title" style="color: var(--amber-warn);">📊 Phân Bố Mẫu 10 Lớp Đối Tượng BDD100K</div>
            <div style="width: 100%; height: 310px; display: flex; align-items: center; justify-content: center;">
              <svg viewBox="0 0 540 280" style="width: 100%; height: 100%; font-family: var(--font-mono);">
                <!-- Ô tô con -->
                <text x="100" y="24" fill="#ffffff" font-size="11" text-anchor="end">car</text>
                <rect x="110" y="12" width="400" height="15" rx="3" fill="#38bdf8"/>
                <text x="515" y="24" fill="#38bdf8" font-size="10" font-weight="700">713.206</text>

                <!-- Biển báo -->
                <text x="100" y="49" fill="#ffffff" font-size="11" text-anchor="end">traffic sign</text>
                <rect x="110" y="37" width="230" height="15" rx="3" fill="#38bdf8" opacity="0.85"/>
                <text x="345" y="49" fill="#94a3b8" font-size="10">239.944</text>

                <!-- Đèn tín hiệu -->
                <text x="100" y="74" fill="#ffffff" font-size="11" text-anchor="end">traffic light</text>
                <rect x="110" y="62" width="200" height="15" rx="3" fill="#38bdf8" opacity="0.8"/>
                <text x="315" y="74" fill="#94a3b8" font-size="10">189.450</text>

                <!-- Người đi bộ -->
                <text x="100" y="99" fill="var(--emerald-safe)" font-size="11" font-weight="700" text-anchor="end">pedestrian</text>
                <rect x="110" y="87" width="140" height="15" rx="3" fill="var(--emerald-safe)"/>
                <text x="255" y="99" fill="var(--emerald-safe)" font-size="10" font-weight="700">91.405</text>

                <!-- Xe tải -->
                <text x="100" y="124" fill="#ffffff" font-size="11" text-anchor="end">truck</text>
                <rect x="110" y="112" width="90" height="15" rx="3" fill="#a78bfa"/>
                <text x="205" y="124" fill="#94a3b8" font-size="10">29.871</text>

                <!-- Xe buýt -->
                <text x="100" y="149" fill="#ffffff" font-size="11" text-anchor="end">bus</text>
                <rect x="110" y="137" width="60" height="15" rx="3" fill="#a78bfa" opacity="0.8"/>
                <text x="175" y="149" fill="#94a3b8" font-size="10">11.878</text>

                <!-- Xe đạp -->
                <text x="100" y="174" fill="var(--cyan-neon)" font-size="11" text-anchor="end">bicycle</text>
                <rect x="110" y="162" width="50" height="15" rx="3" fill="var(--cyan-neon)"/>
                <text x="165" y="174" fill="var(--cyan-neon)" font-size="10">7.225</text>

                <!-- Người lái xe -->
                <text x="100" y="199" fill="#ffffff" font-size="11" text-anchor="end">rider</text>
                <rect x="110" y="187" width="40" height="15" rx="3" fill="#f59e0b"/>
                <text x="155" y="199" fill="#94a3b8" font-size="10">4.517</text>

                <!-- Xe máy -->
                <text x="100" y="224" fill="var(--cyan-neon)" font-size="11" text-anchor="end">motorcycle</text>
                <rect x="110" y="212" width="30" height="15" rx="3" fill="var(--cyan-neon)"/>
                <text x="145" y="224" fill="var(--cyan-neon)" font-size="10">3.002</text>

                <!-- Tàu hỏa -->
                <text x="100" y="249" fill="var(--rose-alert)" font-size="11" font-weight="700" text-anchor="end">train</text>
                <rect x="110" y="237" width="10" height="15" rx="3" fill="var(--rose-alert)"/>
                <text x="125" y="249" fill="var(--rose-alert)" font-size="10" font-weight="700">156</text>

                <line x1="110" y1="5" x2="110" y2="260" stroke="rgba(255,255,255,0.2)" stroke-width="1"/>
              </svg>
            </div>
          </div>

          <!-- Nhận định Học thuật -->
          <div class="card" style="justify-content: space-around;">
            <div class="card-title" style="color: var(--cyan-neon);">⚠️ Rủi Ro Kỹ Thuật & An Toàn Thực Tế</div>
            <ul class="bullet-list" style="font-size: 14px;">
              <li><strong>Tỷ lệ Chênh lệch Cực đoan</strong>: Tỷ lệ giữa lớp áp đảo (`car`: 713k) và lớp hiếm nhất (`train`: 156) đạt <strong>4.571,8 : 1</strong>.</li>
              <li><strong>Hiện tượng Đói Gradient (Gradient Starvation)</strong>: Hàm mất mát Cross-Entropy truyền thống sẽ bị áp đảo hoàn toàn bởi gradient của lớp ô tô, làm tiêu biến tín hiệu học của người đi bộ và xe máy.</li>
              <li><strong>Hệ quả ADAS</strong>: Dẫn đến rủi ro bỏ sót người đi bộ từ xa, gây nguy cơ va chạm nghiêm trọng trong giao thông đô thị.</li>
            </ul>
            <div class="metric-box">
              <div class="metric-item">
                <div class="metric-val">4.571 : 1</div>
                <div class="metric-lbl">Chênh Lệch Tối Đa</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">713.206</div>
                <div class="metric-lbl">Ô Tô (Đa Số)</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">156</div>
                <div class="metric-lbl">Tàu Hỏa (Thiểu Số)</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
"""

SLIDE_08_VN = """
    <!-- ================= SLIDE 8: XỬ LÝ MẤT CÂN BẰNG ================= -->
    <section class="slide" id="slide-8" data-slide="8">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 08 • Tối Ưu Hóa Hàm Loss</span>
          <h2 class="slide-title">GIẢI PHÁP XỬ LÝ MẤT CÂN BẰNG: CSAS & FOCAL LOSS</h2>
          <span class="slide-subtitle">Bộ lấy mẫu Class x Scale Sampler kết hợp Focal Loss nâng Recall lớp hiếm từ 0.321 lên 0.474</span>
        </div>
        <span class="slide-tag">Tối ưu Loss</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- Trái: Biểu đồ Recall Trước vs Sau -->
          <div class="card" style="justify-content: space-between;">
            <div class="card-title" style="color: var(--cyan-neon);">📊 Cải Thiện Recall Nhóm Đối Tượng Yếu Thế (VRU)</div>
            <div style="width: 100%; height: 300px; display: flex; align-items: center; justify-content: center;">
              <svg viewBox="0 0 520 270" style="width: 100%; height: 100%; font-family: var(--font-mono);">
                <!-- Đường lưới -->
                <line x1="60" y1="220" x2="480" y2="220" stroke="rgba(255,255,255,0.15)" stroke-width="1"/>
                <line x1="60" y1="160" x2="480" y2="160" stroke="rgba(255,255,255,0.08)" stroke-width="1" stroke-dasharray="3,3"/>
                <line x1="60" y1="100" x2="480" y2="100" stroke="rgba(255,255,255,0.08)" stroke-width="1" stroke-dasharray="3,3"/>
                <line x1="60" y1="40" x2="480" y2="40" stroke="rgba(255,255,255,0.08)" stroke-width="1" stroke-dasharray="3,3"/>

                <text x="50" y="224" fill="var(--text-sub)" font-size="10" text-anchor="end">0.0</text>
                <text x="50" y="164" fill="var(--text-sub)" font-size="10" text-anchor="end">0.2</text>
                <text x="50" y="104" fill="var(--text-sub)" font-size="10" text-anchor="end">0.4</text>
                <text x="50" y="44" fill="var(--text-sub)" font-size="10" text-anchor="end">0.6</text>

                <!-- Nhóm 1: Người đi bộ -->
                <rect x="90" y="124" width="30" height="96" rx="2" fill="rgba(255,255,255,0.2)"/>
                <text x="105" y="118" fill="var(--text-muted)" font-size="10" text-anchor="middle">0.32</text>
                <rect x="125" y="78" width="30" height="142" rx="2" fill="var(--emerald-safe)"/>
                <text x="140" y="72" fill="var(--emerald-safe)" font-size="10" font-weight="700" text-anchor="middle">0.47</text>
                <text x="122" y="240" fill="#ffffff" font-size="11" text-anchor="middle">Pedestrian</text>

                <!-- Nhóm 2: Xe đạp -->
                <rect x="190" y="134" width="30" height="86" rx="2" fill="rgba(255,255,255,0.2)"/>
                <text x="205" y="128" fill="var(--text-muted)" font-size="10" text-anchor="middle">0.28</text>
                <rect x="225" y="96" width="30" height="124" rx="2" fill="var(--cyan-neon)"/>
                <text x="240" y="90" fill="var(--cyan-neon)" font-size="10" font-weight="700" text-anchor="middle">0.41</text>
                <text x="222" y="240" fill="#ffffff" font-size="11" text-anchor="middle">Bicycle</text>

                <!-- Nhóm 3: Xe máy -->
                <rect x="290" y="141" width="30" height="79" rx="2" fill="rgba(255,255,255,0.2)"/>
                <text x="305" y="135" fill="var(--text-muted)" font-size="10" text-anchor="middle">0.26</text>
                <rect x="325" y="101" width="30" height="119" rx="2" fill="var(--blue-accent)"/>
                <text x="340" y="95" fill="var(--blue-accent)" font-size="10" font-weight="700" text-anchor="middle">0.40</text>
                <text x="322" y="240" fill="#ffffff" font-size="11" text-anchor="middle">Motorcycle</text>

                <!-- Nhóm 4: Người điều khiển -->
                <rect x="390" y="157" width="30" height="63" rx="2" fill="rgba(255,255,255,0.2)"/>
                <text x="405" y="151" fill="var(--text-muted)" font-size="10" text-anchor="middle">0.21</text>
                <rect x="425" y="118" width="30" height="102" rx="2" fill="var(--amber-warn)"/>
                <text x="440" y="112" fill="var(--amber-warn)" font-size="10" font-weight="700" text-anchor="middle">0.34</text>
                <text x="422" y="240" fill="#ffffff" font-size="11" text-anchor="middle">Rider</text>

                <!-- Chú thích -->
                <rect x="330" y="15" width="12" height="10" fill="rgba(255,255,255,0.2)"/>
                <text x="348" y="24" fill="var(--text-muted)" font-size="10">Baseline Đồng đều</text>
                <rect x="425" y="15" width="12" height="10" fill="var(--emerald-safe)"/>
                <text x="443" y="24" fill="var(--emerald-safe)" font-size="10">CSAS + Focal</text>
              </svg>
            </div>
          </div>

          <!-- Phải: Chi tiết Phương pháp -->
          <div class="card" style="justify-content: space-around;">
            <div class="card-title" style="color: var(--blue-accent);">🛠️ Chiến Lược Tối Ưu Hóa Kép</div>
            <ul class="bullet-list" style="font-size: 13.5px;">
              <li><strong>Class x Scale Sampler (CSAS)</strong>: Lấy mẫu bù tần suất nghịch đảo ($w_c \propto \frac{1}{\sqrt{N_c}}$) kết hợp tăng trọng số $2.4\times$ cho các mẫu hộp nhỏ ở xa ($< 32 \times 32\text{ px}$).</li>
              <li><strong>Task-Aligned Focal Loss</strong>: Điều biến hàm mất mát với $\gamma = 2.0, \alpha = 0.25$:
                $$\mathcal{L}_{\text{focal}} = -\alpha_t (1 - p_t)^\gamma \log(p_t)$$
                Triệt tiêu gradient từ các mẫu nền đường dễ, tập trung sức mạnh tính toán vào các đối tượng dễ nhầm lẫn.
              </li>
              <li><strong>Bảo toàn Độ chính xác Ô tô</strong>: Duy trì mAP50 lớp `car` ở mức 74.2% trong khi tăng vọt khả năng phát hiện người đi bộ.</li>
            </ul>
            <div class="metric-box">
              <div class="metric-item">
                <div class="metric-val">+47.7%</div>
                <div class="metric-lbl">Tăng Recall Người Đi Bộ</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">&gamma; = 2.0</div>
                <div class="metric-lbl">Hệ số Điều biến</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">0.474</div>
                <div class="metric-lbl">Recall Nhóm VRU</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
"""

SLIDE_09_VN = """
    <!-- ================= SLIDE 9: CHỐNG RÒ RỈ DỮ LIỆU ================= -->
    <section class="slide" id="slide-9" data-slide="9">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 09 • Liêm Chính Khoa Học</span>
          <h2 class="slide-title">GIAO THỨC CHỐNG RÒ RỈ DỮ LIỆU & QUY MÔ KITTI</h2>
          <span class="slide-subtitle">Cách ly tuyệt đối theo chuỗi video và đánh giá trọn vẹn 834 khung hình liên tục</span>
        </div>
        <span class="slide-tag">Giao thức Chống Rò Rỉ</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- Trái: Giao thức Cách ly -->
          <div class="card" style="justify-content: space-around;">
            <div class="card-title" style="color: var(--emerald-safe);">🔒 Cách Ly Tuyệt Đối Theo Chuỗi (Sequence-Level)</div>
            <ul class="bullet-list" style="font-size: 13.5px;">
              <li><strong>Hiểm họa Rò rỉ Thời gian (Temporal Leakage)</strong>: Trong dữ liệu video ADAS, nếu xáo trộn khung hình ngẫu nhiên (random shuffle), các frame sát nhau ($t$ và $t + 33\text{ms}$) sẽ lọt vào cả tập train và val, dẫn đến việc mô hình chỉ học vẹt hậu cảnh.</li>
              <li><strong>Phân chia Độc lập theo Chuỗi</strong>: Tập train và val được cắt theo mã định danh video độc lập. 100% video kiểm thử chưa từng xuất hiện trong quá trình huấn luyện.</li>
              <li><strong>Kiểm Định Toàn Vẹn SHA-256</strong>: Mọi tệp ảnh, nhãn và checkpoint mô hình đều được niêm phong bằng bảng mã băm `SHA256SUMS.txt`.</li>
            </ul>
            <div class="metric-box">
              <div class="metric-item">
                <div class="metric-val">0.0%</div>
                <div class="metric-lbl">Gối Khung Thời Gian</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">SHA-256</div>
                <div class="metric-lbl">Niêm Phong Toàn Diện</div>
              </div>
            </div>
          </div>

          <!-- Phải: Quy mô KITTI Replay -->
          <div class="card" style="justify-content: space-around;">
            <div class="card-title" style="color: var(--cyan-neon);">🎬 Phạm Vi Dữ Liệu KITTI Tracking Replay</div>
            <ul class="bullet-list" style="font-size: 13.5px;">
              <li><strong>Quy tắc Cấm Cắt Xén Heuristic</strong>: Tuyệt đối cấm các lệnh cắt ngắn frame như `[:100]`. Bám vết và bộ lọc Kalman đòi hỏi tính liên tục động học 100%.</li>
              <li><strong>Chi Tiết 3 Chuỗi Video Kiểm Thử (834 Khung hình)</strong>:
                <br>• <strong>Sequence 0000</strong>: 154 khung hình (Đô thị hẹp, góc rẽ, rào chắn ven đường).
                <br>• <strong>Sequence 0001</strong>: 447 khung hình (Ngã tư đông đúc, nhiều đối tượng che khuất).
                <br>• <strong>Sequence 0002</strong>: 233 khung hình (Đường thoáng tốc độ cao, bám đuôi xe trước).
              </li>
              <li><strong>Khóa Chuẩn Ổn Định</strong>: Đánh giá hội tụ bộ lọc và quỹ đạo động học trọn vẹn 100% thời lượng.</li>
            </ul>
            <div class="metric-box">
              <div class="metric-item">
                <div class="metric-val">834</div>
                <div class="metric-lbl">Frames Thực Nghiệm</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">3 / 3</div>
                <div class="metric-lbl">Chuỗi Video Đủ</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">100%</div>
                <div class="metric-lbl">Bảo Toàn Quỹ Đạo</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
"""

SLIDE_10_VN = """
    <!-- ================= SLIDE 10: MÔI TRƯỜNG THỰC NGHIỆM ================= -->
    <section class="slide" id="slide-10" data-slide="10">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 10 • Cơ Sở Thực Nghiệm</span>
          <h2 class="slide-title">KHÓA MÔI TRƯỜNG CLOUD & QUY CHUẨN ĐO GPU</h2>
          <span class="slide-subtitle">Đo đạc độ trễ thuần trên Tesla T4 bằng cơ chế khóa xung P0 và đồng bộ CUDA Stream</span>
        </div>
        <span class="slide-tag">Quy chuẩn Đo đạc</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- Bảng Thông số Phần cứng -->
          <div class="card" style="justify-content: space-around;">
            <div class="card-title" style="color: var(--cyan-neon);">💻 Cấu Hình Phần Cứng Thực Nghiệm Cloud</div>
            <table class="hud-table" style="width: 100%; font-size: 12.5px;">
              <tbody>
                <tr>
                  <td style="color: var(--cyan-neon); font-weight: 700;">Bộ Tăng Tốc GPU</td>
                  <td>2 x NVIDIA Tesla T4 (16GB GDDR6, Kiến trúc Turing)</td>
                </tr>
                <tr>
                  <td style="color: var(--cyan-neon); font-weight: 700;">Bộ Xử Lý CPU</td>
                  <td>Intel(R) Xeon(R) CPU @ 2.20GHz (4 vCPUs)</td>
                </tr>
                <tr>
                  <td style="color: var(--cyan-neon); font-weight: 700;">Bộ Nhớ Hệ Thống</td>
                  <td>32 GB RAM • 73.1 GB Không gian đĩa đệm</td>
                </tr>
                <tr>
                  <td style="color: var(--cyan-neon); font-weight: 700;">Nền Tảng Deep Learning</td>
                  <td>PyTorch 2.4.0+cu121 • Torchvision 0.19.0 • CUDA 12.1</td>
                </tr>
                <tr>
                  <td style="color: var(--cyan-neon); font-weight: 700;">Hệ Điều Hành & Môi Trường</td>
                  <td>Ubuntu 22.04 LTS • Python 3.10.12</td>
                </tr>
              </tbody>
            </table>
          </div>

          <!-- Quy chuẩn Đo Đồng bộ -->
          <div class="card" style="justify-content: space-around;">
            <div class="card-title" style="color: var(--amber-warn);">⏱️ Quy Chuẩn Đo Độ Trễ Thuần GPU</div>
            <ul class="bullet-list" style="font-size: 13.5px;">
              <li><strong>Khóa Trạng Thái Xung P0</strong>: Thực hiện Warm-up 50 vòng lặp trước khi bấm giờ để loại bỏ độ trễ tăng xung nhịp của driver GPU.</li>
              <li><strong>Đồng Bộ Hóa CUDA Bắt Buộc</strong>:
                <pre style="background: rgba(0,0,0,0.4); padding: 8px; border-radius: 6px; font-family: var(--font-mono); font-size: 11.5px; color: var(--cyan-neon);">
torch.cuda.synchronize()
t_start = time.perf_counter()
output = model(tensor)
torch.cuda.synchronize()
t_latency = (time.perf_counter() - t_start) * 1000.0</pre>
              </li>
              <li><strong>Tách Biệt Pha Đo Đạc</strong>: Tách rời hoàn toàn thời gian suy luận mạng nơ-ron GPU khỏi thao tác đọc đĩa CPU và vẽ giao diện video.</li>
            </ul>
            <div class="metric-box">
              <div class="metric-item">
                <div class="metric-val">P0 State</div>
                <div class="metric-lbl">Khóa Xung GPU</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">50 Frames</div>
                <div class="metric-lbl">Làm Nóng GPU</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">CUDA Sync</div>
                <div class="metric-lbl">Chuẩn Đo Đồng Bộ</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
"""

SLIDE_11_VN = """
    <!-- ================= SLIDE 11: PARETO DETECTION ================= -->
    <section class="slide" id="slide-11" data-slide="11">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 11 • Phân hệ 1 (Triết)</span>
          <h2 class="slide-title">SÀNG LỌC PHÂN HỆ 1: 100 EPOCHS ĐA THẾ HỆ YOLO</h2>
          <span class="slide-subtitle">Thực nghiệm đối chứng xác nhận YOLOv10s là điểm ngọt Pareto tối ưu chuẩn an toàn ASIL-D</span>
        </div>
        <span class="slide-tag">Sàng lọc Detector</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- Đồ thị Phân tán Pareto 2D -->
          <div class="card" style="justify-content: space-between;">
            <div class="card-title" style="color: var(--emerald-safe);">📈 Đồ Thị Đánh Đổi Pareto (Độ Chính Xác vs Tốc Độ)</div>
            <div style="width: 100%; height: 300px; display: flex; align-items: center; justify-content: center;">
              <svg viewBox="0 0 520 270" style="width: 100%; height: 100%; font-family: var(--font-mono);">
                <!-- Lưới trục -->
                <line x1="60" y1="220" x2="480" y2="220" stroke="rgba(255,255,255,0.15)" stroke-width="1"/>
                <line x1="60" y1="40" x2="60" y2="220" stroke="rgba(255,255,255,0.15)" stroke-width="1"/>

                <text x="50" y="224" fill="var(--text-sub)" font-size="10" text-anchor="end">25%</text>
                <text x="50" y="160" fill="var(--text-sub)" font-size="10" text-anchor="end">28%</text>
                <text x="50" y="100" fill="var(--text-sub)" font-size="10" text-anchor="end">31%</text>
                <text x="50" y="44" fill="var(--text-sub)" font-size="10" text-anchor="end">34%</text>

                <text x="100" y="240" fill="var(--text-sub)" font-size="10" text-anchor="middle">6 ms (160 FPS)</text>
                <text x="240" y="240" fill="var(--text-sub)" font-size="10" text-anchor="middle">10 ms (100 FPS)</text>
                <text x="380" y="240" fill="var(--text-sub)" font-size="10" text-anchor="middle">14 ms (70 FPS)</text>

                <!-- Điểm 1: YOLOv10n -->
                <circle cx="120" cy="190" r="8" fill="#a78bfa" stroke="#ffffff" stroke-width="1.5"/>
                <text x="120" y="175" fill="#a78bfa" font-size="11" font-weight="700" text-anchor="middle">v10n</text>
                <text x="120" y="210" fill="var(--text-sub)" font-size="9" text-anchor="middle">26.15% (124 FPS)</text>

                <!-- Điểm 2: YOLOv8s (Dính NMS) -->
                <circle cx="360" cy="95" r="9" fill="#f59e0b" stroke="#ffffff" stroke-width="1.5"/>
                <text x="360" y="80" fill="#f59e0b" font-size="11" font-weight="700" text-anchor="middle">v8s + NMS</text>
                <text x="360" y="115" fill="var(--text-sub)" font-size="9" text-anchor="middle">31.05% (72 FPS)</text>

                <!-- Điểm 3: YOLO11s (Dính NMS) -->
                <circle cx="330" cy="85" r="9" fill="#38bdf8" stroke="#ffffff" stroke-width="1.5"/>
                <text x="330" y="70" fill="#38bdf8" font-size="11" font-weight="700" text-anchor="middle">11s + NMS</text>
                <text x="330" y="105" fill="var(--text-sub)" font-size="9" text-anchor="middle">31.42% (78 FPS)</text>

                <!-- Điểm 4: YOLOv10s (ĐƯỢC CHỌN - NMS Free) -->
                <circle cx="230" cy="110" r="12" fill="var(--emerald-safe)" stroke="var(--cyan-neon)" stroke-width="2.5"/>
                <text x="230" y="90" fill="var(--cyan-neon)" font-size="12" font-weight="700" text-anchor="middle">⭐ YOLOv10s</text>
                <text x="230" y="138" fill="var(--emerald-safe)" font-size="10" font-weight="700" text-anchor="middle">30.22% • 80.8 FPS (0ms NMS)</text>

                <!-- Đường cong Pareto -->
                <path d="M 120 190 Q 180 130 230 110 T 330 85" fill="none" stroke="var(--cyan-neon)" stroke-width="2" stroke-dasharray="4,4"/>
              </svg>
            </div>
          </div>

          <!-- Bảng Số Liệu 100 Epochs Thực Nghiệm -->
          <div class="card" style="justify-content: space-around;">
            <div class="card-title" style="color: var(--cyan-neon);">🏆 Ma Trận Đo Đạc 100 Epochs BDD100K Thực Tế</div>
            <table class="hud-table" style="width: 100%; font-size: 11.5px;">
              <thead>
                <tr>
                  <th>Mô hình</th>
                  <th>Tham số</th>
                  <th>mAP50-95</th>
                  <th>Tốc độ FPS</th>
                  <th>Trễ NMS</th>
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
                  <td style="color: var(--amber-warn);">+3.2 ms (Rung giật)</td>
                </tr>
                <tr>
                  <td>YOLO11s</td>
                  <td>9.44 M</td>
                  <td>31.42%</td>
                  <td>78.1</td>
                  <td style="color: var(--amber-warn);">+2.8 ms (Rung giật)</td>
                </tr>
                <tr style="background: rgba(16, 185, 129, 0.12); font-weight: 700;">
                  <td style="color: var(--cyan-neon);">YOLOv10s (Đề Xuất)</td>
                  <td>8.03 M</td>
                  <td style="color: var(--emerald-safe);">30.22%</td>
                  <td style="color: var(--cyan-neon);">80.8 FPS</td>
                  <td style="color: var(--emerald-safe);">0.0 ms (Chuẩn ASIL-D)</td>
                </tr>
              </tbody>
            </table>
            <div style="font-size: 12.5px; color: var(--text-muted); line-height: 1.45;">
              <strong>Kết luận học thuật</strong>: YOLOv10s triệt tiêu 100% chi phí hậu xử lý NMS nhờ cơ chế gán nhãn kép One-to-One Head, bảo đảm độ trễ có tính tất định cao (deterministic latency) đáp ứng tiêu chuẩn an toàn ô tô ISO 26262.
            </div>
          </div>
        </div>
      </div>
    </section>
"""

SLIDE_12_VN = """
    <!-- ================= SLIDE 12: ĐỐI CHUẨN CULANE ================= -->
    <section class="slide" id="slide-12" data-slide="12">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 12 • Phân hệ 2 (Quân)</span>
          <h2 class="slide-title">SÀNG LỌC PHÂN HỆ 2: ĐO ĐẠC 9 KỊCH BẢN CULANE</h2>
          <span class="slide-subtitle">UFLDv2 ResNet-18 đạt F1 tổng thể 74.50% với tốc độ 212.8 FPS trên GPU Tesla T4</span>
        </div>
        <span class="slide-tag">Đo đạc CULane</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- Biểu đồ Cột 9 Kịch Bản SVG -->
          <div class="card" style="justify-content: space-between;">
            <div class="card-title" style="color: var(--blue-accent);">🛣️ F1-Score Đo Thực Tế Trên 9 Kịch Bản CULane</div>
            <div style="width: 100%; height: 300px; display: flex; align-items: center; justify-content: center;">
              <svg viewBox="0 0 540 270" style="width: 100%; height: 100%; font-family: var(--font-mono);">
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
                <text x="490" y="226" fill="var(--cyan-neon)" font-size="9" font-weight="700" text-anchor="middle">TỔNG HỢP</text>
              </svg>
            </div>
          </div>

          <!-- Bảng So Sánh với Bài Báo Gốc -->
          <div class="card" style="justify-content: space-around;">
            <div class="card-title" style="color: var(--cyan-neon);">📊 Đối Sánh Hiệu Năng Thực Tế vs Lý Thuyết</div>
            <table class="hud-table" style="width: 100%; font-size: 11.5px;">
              <thead>
                <tr>
                  <th>Mô hình</th>
                  <th>Phương pháp</th>
                  <th>F1 Tổng thể</th>
                  <th>Độ trễ GPU</th>
                  <th>Khả thi Biên</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>SCNN</td>
                  <td>Cắt lát Không gian</td>
                  <td>71.60%</td>
                  <td>133 ms (7.5 FPS)</td>
                  <td style="color: var(--rose-alert);">Nghẽn hệ thống (Quá chậm)</td>
                </tr>
                <tr>
                  <td>RESA</td>
                  <td>Truyền đặc trưng lặp</td>
                  <td>75.30%</td>
                  <td>40.0 ms (25 FPS)</td>
                  <td style="color: var(--amber-warn);">Vượt ngưỡng trần 33.3ms</td>
                </tr>
                <tr>
                  <td>CLRNet</td>
                  <td>Tinh chỉnh FPN</td>
                  <td>80.56%</td>
                  <td>28.5 ms (35 FPS)</td>
                  <td style="color: var(--amber-warn);">Ngốn VRAM (1.1 GB)</td>
                </tr>
                <tr style="background: rgba(56, 189, 248, 0.12); font-weight: 700;">
                  <td style="color: #38bdf8;">UFLDv2-R18</td>
                  <td>Phân loại Neo hàng</td>
                  <td style="color: var(--cyan-neon);">74.50%</td>
                  <td style="color: var(--emerald-safe);">4.70 ms (212.8 FPS)</td>
                  <td style="color: var(--emerald-safe);">Tối ưu (Chỉ chiếm 15% quỹ thời gian)</td>
                </tr>
              </tbody>
            </table>
            <div style="font-size: 12.5px; color: var(--text-muted); line-height: 1.45;">
              Phương pháp phân loại neo hàng giúp UFLDv2 chạy nhanh vượt trội, giải phóng tối đa tài nguyên GPU để chia sẻ cho mạng ước lượng độ sâu.
            </div>
          </div>
        </div>
      </div>
    </section>
"""

SLIDE_13_VN = """
    <!-- ================= SLIDE 13: ĐỐI CHUẨN ĐỘ SÂU ================= -->
    <section class="slide" id="slide-13" data-slide="13">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 13 • Phân hệ 3 (Khang)</span>
          <h2 class="slide-title">SÀNG LỌC PHÂN HỆ 3: MONOCULAR METRIC DEPTH</h2>
          <span class="slide-subtitle">Depth Anything V2 Metric ViT-S đạt sai số AbsRel 0.089 với bộ nhớ siêu nhẹ 86.9 MB VRAM</span>
        </div>
        <span class="slide-tag">Đo đạc Độ sâu</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- Đồ thị Phân tán Sai số vs VRAM -->
          <div class="card" style="justify-content: space-between;">
            <div class="card-title" style="color: var(--amber-warn);">📊 Sai Số Độ Sâu (AbsRel) vs Bộ Nhớ VRAM</div>
            <div style="width: 100%; height: 300px; display: flex; align-items: center; justify-content: center;">
              <svg viewBox="0 0 520 270" style="width: 100%; height: 100%; font-family: var(--font-mono);">
                <line x1="60" y1="220" x2="480" y2="220" stroke="rgba(255,255,255,0.15)" stroke-width="1"/>
                <line x1="60" y1="40" x2="60" y2="220" stroke="rgba(255,255,255,0.15)" stroke-width="1"/>

                <text x="50" y="224" fill="var(--text-sub)" font-size="10" text-anchor="end">0.20</text>
                <text x="50" y="160" fill="var(--text-sub)" font-size="10" text-anchor="end">0.14</text>
                <text x="50" y="100" fill="var(--text-sub)" font-size="10" text-anchor="end">0.08</text>
                <text x="50" y="44" fill="var(--text-sub)" font-size="10" text-anchor="end">0.04</text>

                <text x="100" y="240" fill="var(--text-sub)" font-size="10" text-anchor="middle">100 MB</text>
                <text x="240" y="240" fill="var(--text-sub)" font-size="10" text-anchor="middle">1.5 GB</text>
                <text x="380" y="240" fill="var(--text-sub)" font-size="10" text-anchor="middle">3.5 GB</text>

                <!-- StereoSGBM -->
                <circle cx="90" cy="205" r="9" fill="#a78bfa" stroke="#ffffff" stroke-width="1.5"/>
                <text x="90" y="190" fill="#a78bfa" font-size="10" text-anchor="middle">StereoSGBM</text>
                <text x="90" y="220" fill="var(--text-sub)" font-size="8" text-anchor="middle">AbsRel 0.185</text>

                <!-- Metric3D -->
                <circle cx="430" cy="85" r="14" fill="var(--rose-alert)" stroke="#ffffff" stroke-width="1.5"/>
                <text x="430" y="65" fill="var(--rose-alert)" font-size="11" font-weight="700" text-anchor="middle">Metric3D (ViT-L)</text>
                <text x="430" y="112" fill="var(--text-sub)" font-size="9" text-anchor="middle">3.58 GB • 82.5 ms</text>

                <!-- UniDepth -->
                <circle cx="340" cy="105" r="12" fill="#f59e0b" stroke="#ffffff" stroke-width="1.5"/>
                <text x="340" y="88" fill="#f59e0b" font-size="11" text-anchor="middle">UniDepth (ViT-B)</text>
                <text x="340" y="128" fill="var(--text-sub)" font-size="9" text-anchor="middle">2.84 GB • 64.2 ms</text>

                <!-- Depth Anything V2 (SELECTED) -->
                <circle cx="110" cy="110" r="13" fill="var(--emerald-safe)" stroke="var(--cyan-neon)" stroke-width="2.5"/>
                <text x="110" y="90" fill="var(--cyan-neon)" font-size="12" font-weight="700" text-anchor="middle">⭐ DAv2 Metric</text>
                <text x="110" y="140" fill="var(--emerald-safe)" font-size="10" font-weight="700" text-anchor="middle">AbsRel 0.089 • 86.9 MB (15.0ms)</text>
              </svg>
            </div>
          </div>

          <!-- Nhận định Học thuật -->
          <div class="card" style="justify-content: space-around;">
            <div class="card-title" style="color: var(--cyan-neon);">⚡ Quy Chuẩn Khóa Token 518px Cho Vision Transformer</div>
            <ul class="bullet-list" style="font-size: 13.5px;">
              <li><strong>Rủi ro Bùng nổ Tự chú ý</strong>: Ma trận Self-Attention trong ViT có độ phức tạp tỷ lệ với bình phương số lượng token $\mathcal{O}(N^2)$. Nếu để độ phân giải Full-HD sẽ làm nghẽn toàn bộ GPU.</li>
              <li><strong>Quy Chuẩn Giới Hạn Cạnh 518px</strong>: Khóa kích thước tensor chuẩn $154 \times 518$ pixels (tỷ lệ chuẩn KITTI), chỉ sinh ra đúng <strong>407 tokens</strong> ($11 \times 37$ patches kích thước $14 \times 14$).</li>
              <li><strong>Điểm Ngọt Khả Thi Biên</strong>: Depth Anything V2 ViT-S đạt tốc độ <strong>15.04 ms (66.5 FPS)</strong> và chỉ tiêu thụ <strong>86.9 MB VRAM</strong> (đỉnh 99.58 MB), hoàn toàn tương thích với phần cứng nhúng.</li>
            </ul>
            <div class="metric-box">
              <div class="metric-item">
                <div class="metric-val">0.089</div>
                <div class="metric-lbl">Chỉ số AbsRel</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">15.04 ms</div>
                <div class="metric-lbl">Độ Trễ GPU</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">86.9 MB</div>
                <div class="metric-lbl">Dung Lượng VRAM</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
"""

SLIDE_14_VN = """
    <!-- ================= SLIDE 14: PHÂN TÍCH CHÊNH LỆCH ================= -->
    <section class="slide" id="slide-14" data-slide="14">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 14 • Phân Tích Chênh Lệch</span>
          <h2 class="slide-title">BẢNG GAP ANALYSIS: SỐ LIỆU BÀI BÁO VS THỰC NGHIỆM</h2>
          <span class="slide-subtitle">Bóc tách minh bạch độ chênh lệch hiệu năng và giải trình 4 nguyên nhân khoa học cốt lõi</span>
        </div>
        <span class="slide-tag">Gap Analysis</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- 4 Nguyên Nhân Khoa Học -->
          <div class="card" style="justify-content: space-around;">
            <div class="card-title" style="color: var(--amber-warn);">🔍 4 Nguyên Nhân Gây Chênh Lệch Thực Nghiệm</div>
            <ul class="bullet-list" style="font-size: 13.5px;">
              <li><strong>1. Khoảng cách Miền (Domain Gap)</strong>: Bài báo công bố đo trên tập ảnh phòng thí nghiệm được chuẩn hóa sạch; video dashcam thực tế chịu nhiễu cảm biến, dải tương phản thấp và méo quang học.</li>
              <li><strong>2. Co Tỷ Lệ Độ Phân Giải (Resolution Scaling)</strong>: Việc nén đầu vào ViT xuống 518px giúp giảm 85% độ phức tạp tính toán, chấp nhận sai số tăng nhẹ +1.2% để đổi lấy tốc độ nhanh gấp 4 lần.</li>
              <li><strong>3. Khác Biệt Kiến Trúc Phần Cứng</strong>: Các bài báo dùng GPU máy chủ cao cấp (RTX 3090 / A100 bus 384-bit); Tesla T4 sử dụng bus bộ nhớ hẹp hơn (128-bit GDDR6).</li>
              <li><strong>4. Tính Nghiêm Ngặt của Giao Thức Đánh Giá</strong>: Nhóm duyệt trọn vẹn chuỗi thời gian liên tục thay vì chỉ đo trên các khung hình tĩnh được chọn lọc thuận lợi.</li>
            </ul>
          </div>

          <!-- Bảng Đối Chiếu Số Liệu -->
          <div class="card" style="justify-content: space-around;">
            <div class="card-title" style="color: var(--cyan-neon);">📊 Đối Chiếu Chi Tiết Số Liệu Công Bố vs Tự Đo</div>
            <table class="hud-table" style="width: 100%; font-size: 11.5px;">
              <thead>
                <tr>
                  <th>Thành phần</th>
                  <th>Công bố Bài báo</th>
                  <th>Nhóm Tự Đo GPU</th>
                  <th>Nguyên nhân Kỹ thuật</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>Trễ YOLOv10s</td>
                  <td>6.5 ms (A100)</td>
                  <td>9.31 ms (Tesla T4)</td>
                  <td>Giới hạn năng lực FP32 của phần cứng</td>
                </tr>
                <tr>
                  <td>F1 UFLDv2 CULane</td>
                  <td>76.50% (Official)</td>
                  <td>74.50% (Full Val)</td>
                  <td>Không can thiệp tune đè Crossroad FP</td>
                </tr>
                <tr>
                  <td>AbsRel DAv2 Metric</td>
                  <td>0.075 (Full Res)</td>
                  <td>0.089 (Khóa 518px)</td>
                  <td>Co độ phân giải để giữ chuẩn thời gian thực</td>
                </tr>
                <tr>
                  <td>Dung lượng Peak VRAM</td>
                  <td>Không công bố</td>
                  <td>1.95 GB (Toàn hệ)</td>
                  <td>Cơ chế quản lý bộ nhớ chống rò rỉ</td>
                </tr>
              </tbody>
            </table>
            <div class="metric-box">
              <div class="metric-item">
                <div class="metric-val">100%</div>
                <div class="metric-lbl">Minh Bạch Số Liệu</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">0</div>
                <div class="metric-lbl">Số Liệu Ngụy Tạo</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">Fail Fast</div>
                <div class="metric-lbl">Cơ Chế Báo Lỗi Thật</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
"""

SLIDE_15_VN = """
    <!-- ================= SLIDE 15: KIẾN TRÚC ĐỀ XUẤT ================= -->
    <section class="slide" id="slide-15" data-slide="15">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 15 • Đề Xuất Kỹ Thuật</span>
          <h2 class="slide-title">KIẾN TRÚC MASTER INTEGRATED PIPELINE ĐỀ XUẤT</h2>
          <span class="slide-subtitle">Kiến trúc module hóa hướng hợp đồng điều phối 3 phân hệ qua FrameRecord v1.0</span>
        </div>
        <span class="slide-tag">Kiến trúc Hệ thống</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- Lưu đồ Kiến trúc SVG -->
          <div class="card" style="justify-content: space-between;">
            <div class="card-title" style="color: var(--cyan-neon);">⚡ Sơ Đồ Điều Phối Đa Nhiệm Toàn Trình</div>
            <div style="width: 100%; height: 310px; display: flex; align-items: center; justify-content: center;">
              <svg viewBox="0 0 520 280" style="width: 100%; height: 100%; font-family: var(--font-mono);">
                <!-- Camera Ingestion -->
                <rect x="145" y="10" width="230" height="35" rx="5" fill="rgba(0, 229, 255, 0.15)" stroke="var(--cyan-neon)" stroke-width="1.5"/>
                <text x="260" y="32" fill="#ffffff" font-size="11" font-weight="700" text-anchor="middle">RGB Camera (720p @ 30 FPS)</text>

                <!-- Fan-out Bus -->
                <line x1="260" y1="45" x2="260" y2="65" stroke="var(--cyan-neon)" stroke-width="2"/>
                <line x1="85" y1="65" x2="435" y2="65" stroke="var(--cyan-neon)" stroke-width="2"/>

                <!-- Nhánh 1: Làn đường -->
                <line x1="85" y1="65" x2="85" y2="85" stroke="#38bdf8" stroke-width="2"/>
                <rect x="20" y="85" width="130" height="55" rx="5" fill="rgba(56, 189, 248, 0.12)" stroke="#38bdf8" stroke-width="1.5"/>
                <text x="85" y="106" fill="#ffffff" font-size="11" font-weight="700" text-anchor="middle">UFLDv2-R18</text>
                <text x="85" y="124" fill="#38bdf8" font-size="9" text-anchor="middle">Neo Hàng (4.7ms)</text>

                <!-- Nhánh 2: Det + Track -->
                <line x1="260" y1="65" x2="260" y2="85" stroke="var(--emerald-safe)" stroke-width="2"/>
                <rect x="195" y="85" width="130" height="55" rx="5" fill="rgba(16, 185, 129, 0.12)" stroke="var(--emerald-safe)" stroke-width="1.5"/>
                <text x="260" y="106" fill="#ffffff" font-size="11" font-weight="700" text-anchor="middle">YOLOv10s + Byte</text>
                <text x="260" y="124" fill="var(--emerald-safe)" font-size="9" text-anchor="middle">NMS-Free (12.4ms)</text>

                <!-- Nhánh 3: Độ sâu -->
                <line x1="435" y1="65" x2="435" y2="85" stroke="var(--amber-warn)" stroke-width="2"/>
                <rect x="370" y="85" width="130" height="55" rx="5" fill="rgba(245, 158, 11, 0.12)" stroke="var(--amber-warn)" stroke-width="1.5"/>
                <text x="435" y="106" fill="#ffffff" font-size="11" font-weight="700" text-anchor="middle">Depth Anything V2</text>
                <text x="435" y="124" fill="var(--amber-warn)" font-size="9" text-anchor="middle">Metric ViT-S (15.0ms)</text>

                <!-- Tầng Hợp đồng Bất biến -->
                <line x1="85" y1="140" x2="85" y2="165" stroke="#38bdf8" stroke-width="2"/>
                <line x1="260" y1="140" x2="260" y2="165" stroke="var(--emerald-safe)" stroke-width="2"/>
                <line x1="435" y1="140" x2="435" y2="165" stroke="var(--amber-warn)" stroke-width="2"/>
                <line x1="85" y1="165" x2="435" y2="165" stroke="var(--purple-accent)" stroke-width="2"/>
                <line x1="260" y1="165" x2="260" y2="180" stroke="var(--purple-accent)" stroke-width="2"/>

                <rect x="110" y="180" width="300" height="40" rx="6" fill="rgba(168, 85, 247, 0.15)" stroke="var(--purple-accent)" stroke-width="2"/>
                <text x="260" y="205" fill="#ffffff" font-size="11" font-weight="700" text-anchor="middle">Hợp Đồng Bất Biến: FrameRecord v1.0</text>

                <!-- Phân hệ Cảnh báo Rủi ro -->
                <line x1="260" y1="220" x2="260" y2="240" stroke="var(--cyan-neon)" stroke-width="2"/>
                <rect x="80" y="240" width="360" height="35" rx="6" fill="rgba(0, 229, 255, 0.12)" stroke="var(--cyan-neon)" stroke-width="1.5"/>
                <text x="260" y="262" fill="var(--cyan-neon)" font-size="11" font-weight="700" text-anchor="middle">Risk Engine: Theil-Sen TTC & Cảnh Báo Lệch Làn ISO 17361</text>
              </svg>
            </div>
          </div>

          <!-- Các Cơ Chế Bảo Vệ Kỹ Thuật -->
          <div class="card" style="justify-content: space-around;">
            <div class="card-title" style="color: var(--purple-accent);">🛡️ Cơ Chế Bảo Toàn Kiến Trúc Kỹ Thuật</div>
            <ul class="bullet-list" style="font-size: 13.5px;">
              <li><strong>Triệt Tiêu Xung Đột Gradient</strong>: Kiến trúc Decoupled độc lập giữa các nhánh loại bỏ hoàn toàn hiện tượng tranh chấp trọng số trong mạng dùng chung backbone.</li>
              <li><strong>Hợp Đồng Dữ Liệu Bất Biến</strong>: `FrameRecord contract v1.0` đóng gói đồng bộ timestamp, nhãn hộp, vạch làn và tensor độ sâu vào một đối tượng đông kết (frozen dataclass), loại trừ race condition.</li>
              <li><strong>Thu Hồi Bộ Nhớ Tự Động</strong>: Context Manager gọi `torch.cuda.empty_cache()` theo chu kỳ để giữ trần Peak VRAM dưới 2.0 GB.</li>
            </ul>
            <div class="metric-box">
              <div class="metric-item">
                <div class="metric-val">30.27 ms</div>
                <div class="metric-lbl">Tổng Trễ GPU</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">33.0 FPS</div>
                <div class="metric-lbl">Tốc Độ Xử Lý</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">&lt; 2.0 GB</div>
                <div class="metric-lbl">Trần Bộ Nhớ VRAM</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
"""

SLIDE_16_VN = """
    <!-- ================= SLIDE 16: SO SÁNH ĐỐI ĐẦU ================= -->
    <section class="slide" id="slide-16" data-slide="16">
      <div class="slide-header">
        <div class="slide-title-wrap">
          <span class="slide-num-badge">Slide 16 • Đối Chuẩn Toàn Hệ</span>
          <h2 class="slide-title">BẢNG SO SÁNH ĐỐI CHỨNG TOÀN HỆ THỐNG (BENCHMARK MATRIX)</h2>
          <span class="slide-subtitle">So sánh Master Integrated Pipeline với các mạng đa nhiệm All-in-One và chuỗi ViT nặng</span>
        </div>
        <span class="slide-tag">Đối chứng Hệ thống</span>
      </div>
      <div class="slide-body">
        <div class="grid-2">
          <!-- Bảng So Sánh Đối Chứng -->
          <div class="card" style="justify-content: space-around;">
            <div class="card-title" style="color: var(--cyan-neon);">📊 Ma Trận So Sánh Năng Lực Hệ Thống</div>
            <table class="hud-table" style="width: 100%; font-size: 11.5px;">
              <thead>
                <tr>
                  <th>Tiêu chí Đánh giá</th>
                  <th style="color: var(--cyan-neon);">Master Pipeline (Nhóm)</th>
                  <th>YOLOPv2 (2022)</th>
                  <th>Chuỗi ViT Nặng (SOTA)</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>Nhận diện Đủ 10 Lớp</td>
                  <td style="color: var(--emerald-safe);">✅ Đủ 10 lớp (YOLOv10s)</td>
                  <td style="color: var(--rose-alert);">❌ Chỉ nhận diện Ô tô</td>
                  <td style="color: var(--emerald-safe);">✅ Đủ 10 lớp</td>
                </tr>
                <tr>
                  <td>Khoảng cách Mét Thực tế</td>
                  <td style="color: var(--emerald-safe);">✅ Mét vật lý (DAv2)</td>
                  <td style="color: var(--rose-alert);">❌ Không có nhánh Depth</td>
                  <td style="color: var(--emerald-safe);">✅ Mét vật lý</td>
                </tr>
                <tr>
                  <td>Tính Toán Thời Gian TTC</td>
                  <td style="color: var(--emerald-safe);">✅ Theil-Sen / Kalman</td>
                  <td style="color: var(--rose-alert);">❌ Không khả dụng</td>
                  <td style="color: var(--amber-warn);">⚠️ Không lọc nhiễu</td>
                </tr>
                <tr>
                  <td>Xung đột Gradient</td>
                  <td style="color: var(--emerald-safe);">✅ Triệt tiêu (Decoupled)</td>
                  <td style="color: var(--rose-alert);">❌ Xung đột gay gắt</td>
                  <td style="color: var(--emerald-safe);">✅ Triệt tiêu</td>
                </tr>
                <tr>
                  <td>Tổng Độ Trễ GPU</td>
                  <td style="color: var(--cyan-neon); font-weight: 700;">30.27 ms (33.0 FPS)</td>
                  <td>24.50 ms (40.8 FPS)</td>
                  <td style="color: var(--rose-alert);">&gt; 110 ms (&lt; 9 FPS)</td>
                </tr>
                <tr>
                  <td>Chiếm Dụng VRAM Đỉnh</td>
                  <td style="color: var(--emerald-safe);">~1.95 GB (&lt; 2.0 GB)</td>
                  <td>~1.45 GB</td>
                  <td style="color: var(--rose-alert);">&gt; 6.50 GB</td>
                </tr>
              </tbody>
            </table>
          </div>

          <!-- Lợi Điểm Cốt Lõi -->
          <div class="card" style="justify-content: space-around;">
            <div class="card-title" style="color: var(--emerald-safe);">💡 Lợi Điểm Vượt Trội Khi Ứng Dụng Trên Xe Ô Tô</div>
            <ul class="bullet-list" style="font-size: 13.5px;">
              <li><strong>Vượt Ra Khỏi Giới Hạn Ô Tô Đơn Lẻ</strong>: Khác với YOLOPv2 chỉ phát hiện ô tô, Master Pipeline bao quát cả người đi bộ, xe máy, xe đạp và xe tải.</li>
              <li><strong>Cảnh Báo Va Chạm Cấp Vật Thể</strong>: Các mạng đa nhiệm cũ thiếu chiều sâu mét vật lý nên không thể tính được thời gian va chạm TTC để kích hoạt phanh an toàn.</li>
              <li><strong>Tính Khả Thi Thời Gian Thực ASIL-D</strong>: Chuỗi mạng ViT nặng (Metric3D + CLRNet) mất hơn 110 ms/frame (< 9 FPS), gây trễ cảnh báo nguy hiểm; Master Pipeline duy trì thông lượng 33.0 FPS.</li>
            </ul>
            <div class="metric-box">
              <div class="metric-item">
                <div class="metric-val">33.0 FPS</div>
                <div class="metric-lbl">Chuẩn Thời Gian Thực</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">100%</div>
                <div class="metric-lbl">Chiều Sâu Mét Thực</div>
              </div>
              <div class="metric-item">
                <div class="metric-val">&lt; $800</div>
                <div class="metric-lbl">BOM Phần Cứng Mục Tiêu</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
"""
