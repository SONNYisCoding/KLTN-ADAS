
    // Speaker Notes Data Dictionary for all 17 slides
    const speakerNotes = {
      1: `
<h4>Slide 1: Trang Bìa & Thông tin Đề tài</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN NÓI (THUYẾT TRÌNH):</div>
          <p>Kính thưa Thầy Nguyễn Trọng Tài, Thầy Lê Phú Nguyên cùng quý Thầy Cô trong Hội đồng Review 1 Khóa luận Tốt nghiệp.</p>
          <p>Hôm nay, nhóm chúng em xin đại diện báo cáo tiến độ Review 1 Đề tài <strong>FA26AI50: "Real-time Vision-Based Lane Detection, Object Detection, and Collision Warning System for Driver Assistance"</strong> dưới sự hướng dẫn chuyên môn của Thầy Nguyễn Xuân Huy và Thầy Nguyễn Quốc Trung.</p>
          <p>Đề tài tập trung vào việc giải quyết bài toán cốt lõi: Mang lại khả năng cảnh báo va chạm sớm và giữ làn an toàn cho ô tô với chi phí phần cứng biên tối ưu (&lt; $800) dựa trên 01 camera RGB duy nhất kết hợp bộ xử lý AI nhúng NVIDIA Jetson.</p>
        </div>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--amber-warn);">🔬 GIẢNG GIẢI CHI TIẾT & CƠ SỞ KỸ THUẬT:</div>
          <ul>
            <li><strong>Ý nghĩa Đề tài</strong>: ADAS (Advanced Driver Assistance Systems) là hệ thống trợ lái nâng cao. Thay vì dùng cảm biến đắt đỏ, đề tài xây dựng chu trình khép kín 3 bài toán thị giác máy tính: Nhận diện làn đường (Lane Detection), Phát hiện & Bám vết vật thể (Object Detection & Tracking), Ước lượng độ sâu và Cảnh báo va chạm (Monocular Depth & FCW).</li>
            <li><strong>Cấu trúc Đề tài & Mã nhóm</strong>: Mã đề tài đăng ký <code>FA26AI50</code> thuộc Học kỳ Fall 2026, Chuyên ngành AI, Khóa luận tốt nghiệp. Nhóm thực hiện <code>KLTN-AI-FA26AI50_GFA26AI09</code> gồm 3 thành viên: Nguyễn Trần Minh Quân (Leader), Nguyễn Minh Triết, Đỗ Khang.</li>
            <li><strong>Ý nghĩa Kinh tế - Kỹ thuật</strong>: Hạ giá thành hệ thống từ $5.000 - $10.000 (hệ thống Radar/LiDAR xe sang) xuống dưới <strong>$800</strong> (Camera RGB $20 - $80 + Kit AI nhúng NVIDIA Jetson Orin Nano $300 - $499), mở ra cơ hội phổ cập ADAS cho xe phổ thông tại Việt Nam.</li>
          </ul>
        </div>
      `,

      2: `
<h4>Slide 2: Phân công Trách nhiệm Kỹ thuật 3 Thành viên</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN NÓI (THUYẾT TRÌNH):</div>
          <p>Để đảm bảo tính độc lập học thuật và chiều sâu nghiên cứu, nhóm được phân công phụ trách 3 phân hệ kỹ thuật riêng biệt gắn với năng lực chuyên môn:</p>
          <ul>
            <li><strong>Nguyễn Trần Minh Quân (Leader)</strong>: Chịu trách nhiệm Phân hệ Làn đường (Lane Track trên CULane, mô hình UFLDv2) và kiến trúc hóa khung điều phối chung <code>IntegratedPipeline</code>.</li>
            <li><strong>Nguyễn Minh Triết</strong>: Chịu trách nhiệm Phân hệ Phát hiện & Bám vết vật thể (Object Detection & ByteTrack trên BDD100K 10 lớp với YOLOv10 NMS-free) cùng bài toán tối ưu Pareto Trade-off.</li>
            <li><strong>Đỗ Khang</strong>: Chịu trách nhiệm Phân hệ Đo độ sâu đơn ảnh & Tính toán va chạm (Monocular Metric Depth trên KITTI/CARLA với Depth Anything V2) và thuật toán TTC cảnh báo FCW 3 cấp độ.</li>
          </ul>
        </div>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--amber-warn);">🔬 GIẢNG GIẢI CHI TIẾT & CƠ SỞ KỸ THUẬT:</div>
          <ul>
            <li><strong>Tính Độc lập Học thuật (Academic Independence)</strong>: Mỗi thành viên chịu trách nhiệm độc lập 100% về: Tập dữ liệu riêng, 2 Mô hình đối chứng Baseline riêng, 1 Mô hình đề xuất SOTA riêng, và Bộ độ đo định lượng riêng.</li>
            <li><strong>Vai trò Leader - Nguyễn Trần Minh Quân (SE194342)</strong>: Thiết kế kiến trúc tổng thể, xây dựng chuẩn Hợp đồng dữ liệu <code>FrameRecord v1.0</code>, điều phối luồng video đồng bộ giữa 3 nhánh, và tối ưu hóa mạng phân loại neo hàng UFLDv2 đạt $F_1 \\ge 76.5\\%$, tốc độ suy luận $> 120\\text{ FPS}$.</li>
            <li><strong>Vai trò Member - Nguyễn Minh Triết (SE194257)</strong>: Triển khai bài toán Object Detection 10 lớp BDD100K; khai thác cơ chế Dual Label Assignment của YOLOv10 để triệt tiêu khâu NMS; tích hợp ByteTrack 2 tầng; giải quyết bài toán tối ưu Pareto 4 chiều ($mAP$, $p95\\text{ Latency}$, $\\text{FPS}$, $\\text{VRAM}$).</li>
            <li><strong>Vai trò Member - Đỗ Khang (SE196305)</strong>: Nghiên cứu mô hình nền tảng Depth Anything V2 ViT-S; chuyển đổi từ Relative Depth sang Metric Depth (mét thực tế); xây dựng module <code>ttc.py</code> tính vận tốc tiếp cận $v_z$ và thời gian va chạm $TTC = \\frac{Z}{v_z}$ để phân cấp cảnh báo FCW 3 mức.</li>
          </ul>
        </div>
      `,

      3: `
<h4>Slide 3: Bài toán Cần Giải quyết & Luồng AI Pipeline</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN NÓI (THUYẾT TRÌNH):</div>
          <p>Các giải pháp ADAS thương mại hiện nay phụ thuộc nhiều vào cảm biến Radar/LiDAR đắt đỏ (&gt; $5.000). Đồng thời, sóng Radar truyền thống thiếu độ phân giải góc đứng nên rất dễ bị phản xạ kim loại từ nắp cống hoặc khe co giãn mố cầu gây cảnh báo giả và phanh gấp (Phantom Braking) cực kỳ nguy hiểm.</p>
          <p>Nhóm đề xuất giải pháp <strong>AI Pipeline toàn trình trên 01 Camera RGB đơn kết hợp bộ xử lý AI nhúng</strong> (tổng chi phí phần cứng &lt; $800):</p>
          <ul>
            <li><strong>Ngữ nghĩa Hình ảnh (Vision Semantics)</strong>: Camera nhận biết chính xác nắp cống/gờ cầu thuộc mặt đường di chuyển (drivable road surface), loại bỏ triệt để hiện tượng kích hoạt phanh giả.</li>
            <li><strong>Input</strong>: Luồng video 720p @ 30 FPS từ 01 camera RGB đơn giản gắn kính lái.</li>
            <li><strong>Pipeline</strong>: 3 nhánh mạng xử lý song song/tuần tự, đóng gói đầu ra qua hợp đồng dữ liệu bất biến <code>FrameRecord contract v1.0</code>.</li>
            <li><strong>Output</strong>: Giao diện HUD trực quan kèm cảnh báo va chạm trước FCW 3 màu (Xanh/Vàng/Đỏ) với độ trễ phân vị p95 &lt; 33ms.</li>
          </ul>
        </div>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--amber-warn);">🔬 GIẢNG GIẢI CHI TIẾT 6 KHỐI KIẾN TRÚC AI PIPELINE (KHI MỞ LƯU ĐỒ NGANG):</div>
          <ul>
            <li><strong>1. Camera Ingestion</strong>: 01 Monocular CMOS RGB Camera 720p @ 30 FPS gắn sau kính chiếu hậu. Giao tiếp V4L2/OpenCV đọc frame trực tiếp vào bộ đệm đơn single-slot tránh trễ tích lũy, gán nhãn <code>timestamp_seconds</code> độ chính xác nano-giây.</li>
            <li><strong>2. Preprocessing & Tensor Dispatcher</strong>: Chuẩn hóa màu RGB [0.0, 1.0], tạo Tensor [1, 3, 720, 1280]. Tận dụng bộ nhớ chia sẻ Zero-copy Pinned Memory phân phối cho 3 luồng công nhân xử lý song song dưới cơ chế bảo vệ an toàn bộ nhớ <code>with torch.no_grad():</code>.</li>
            <li><strong>3. Bộ 3 Luồng Baseline Hoạt động Song song</strong>:
              <br>• <em>Quân (Lane)</em>: UFLDv2 ResNet-18 phân loại neo hàng 72 dòng x 100 cột trên CULane, tốc độ &gt; 120 FPS (~7.5 ms). Kết hợp thuật toán nội suy B-Spline làm mịn đường cong, triệt tiêu rung giật vạch kẻ qua các khung hình.
              <br>• <em>Triết (Detection & Track)</em>: YOLOv10s NMS-Free (Dual Label Assignment One-to-One) trên BDD100K 10 lớp, triệt tiêu hoàn toàn 100% độ trễ NMS (tiết kiệm 2.5 ~ 4.0 ms đuôi p95). Kết hợp ByteTrack 2 tầng (tận dụng cả box cao ≥ 0.25 và box thấp 0.1 ≤ conf &lt; 0.25) để giữ ID ổn định khi xe bị che khuất tạm thời (Full Track 72.2 FPS).
              <br>• <em>Khang (Depth & TTC)</em>: Foundation Model Depth Anything V2 ViT-S ước lượng độ sâu đơn mục, chuyển đổi sang Metric Depth Z (mét) nhờ hiệu chuẩn dữ liệu KITTI/CARLA (AbsRel &lt; 0.12). Lấy giá trị trung vị Z_obj = median(Z[bbox]), lọc vận tốc tiếp cận v_z = dZ/dt qua Moving Average Filter để tính thời gian va chạm TTC = Z_obj / v_z.
            </li>
            <li><strong>4. Immutable Contract Fusion Layer</strong>: Cấu trúc dữ liệu bất biến <code>FrameRecord contract v1.0</code> đóng gói toàn bộ kết quả thành một đối tượng dữ liệu duy nhất kèm timestamp đồng bộ, loại trừ hoàn toàn hiện tượng race condition. Context Manager tự động dọn rác bằng <code>torch.cuda.empty_cache()</code> để giữ mức trần Peak VRAM &lt; 2.5 GB.</li>
            <li><strong>5. Safety Decision Logic (Chuẩn ISO 15623)</strong>:
              <br>• <em>Phân cấp rủi ro FCW 3 mức</em>: 🟢 Safe (TTC &gt; 3.0s hoặc cự ly &gt; 30m), 🟡 Warning (1.5s &lt; TTC ≤ 3.0s), 🔴 Critical (TTC ≤ 1.5s — tính trên 0.9s phản xạ tài xế + 0.5s trễ kích hoạt phanh cơ học).
              <br>• <em>Lọc Mục tiêu Trọng tâm (Primary Threat / Lead Vehicle Filter)</em>: Quét toàn bộ các vật thể trong làn di chuyển để tìm xe dẫn đầu nguy hiểm nhất theo tiêu chí min(TTC) và min(Z), gắn nhãn mục tiêu ưu tiên xử lý tức thì.
              <br>• <em>Khoảng cách an toàn động theo vận tốc xe</em>: Căn cứ vận tốc xe chủ v_ego (từ GPS/CAN bus) để ước lượng cự ly phanh an toàn: <code>d_safe = v_ego × t_react + v_ego² / (2μg)</code>, thích ứng linh hoạt giữa môi trường đô thị và cao tốc thay vì dùng ngưỡng khoảng cách cố định (Fixed Distance Threshold) dễ gây cảnh báo giả.
              <br>• <em>Cảnh báo lệch làn (LDW Alert)</em>: Kích hoạt khi độ lệch tâm ngang xe chủ so với tim đường |y_offset| &gt; 0.45m mà không bật đèn xi-nhan.
            </li>
            <li><strong>6. Real-time AR Cockpit HUD & Telemetry</strong>:
              <br>• <em>Trực quan hóa AR Cockpit HUD</em>: Lớp phủ hành lang di chuyển an toàn màu Cyan (Drivable Corridor Polygon), vạch làn Neon B-Spline, Bounding Box 3D, thẻ đo khoảng cách thực tế (mét) và thời gian va chạm TTC (giây).
              <br>• <em>Bảng Đo lường Hành trình (Object Telemetry List)</em>: Thống kê danh sách vật thể phía trước xếp theo cự ly tiệm cận (ví dụ: các mốc 16m, 40m, 63m, 90m), huy hiệu xe nguy hiểm nhất (Lead Vehicle ID & Cự ly) và đồng hồ đo vận tốc GPS (62 km/h) kèm thẻ trạng thái an toàn (SAFE DIST / WARNING / CRITICAL).
              <br>• <em>Cam kết Hiệu năng Công nghiệp</em>: Thông lượng toàn trình ≥ 30 FPS và trễ đuôi p95 &lt; 33.3 ms trên Kit AI nhúng giá rẻ NVIDIA Jetson Orin Nano (&lt; $800).
            </li>
          </ul>
        </div>
      `,

      4: `
<h4>Slide 4: Câu hỏi Nghiên cứu & Khoảng trống Học thuật</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN NÓI (THUYẾT TRÌNH):</div>
          <p>Đề tài tập trung giải quyết 1 Câu hỏi nghiên cứu chính (Main RQ) và 3 RQ phụ tương ứng 3 phân hệ.</p>
          <p>Đồng thời chỉ ra <strong>3 Khoảng trống nghiên cứu (Research Gaps)</strong> từ các công trình trước:</p>
          <ol>
            <li><em>Task Isolation Gap</em>: Các nghiên cứu trước chỉ làm đơn lẻ 1 tác vụ. Nhóm giải quyết sự tích hợp khép kín end-to-end.</li>
            <li><em>Latency Bottleneck Gap</em>: Mạng Depth quá nặng. Nhóm chưng cất ViT-S nhẹ để duy trì tốc độ ≥ 30 FPS.</li>
            <li><em>Gradient Conflict Gap</em>: Khắc phục hiện tượng cạnh tranh gradient của mạng dùng chung backbone như YOLOPv2 bằng kiến trúc module hóa hướng hợp đồng.</li>
          </ol>
        </div>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--amber-warn);">🔬 GIẢNG GIẢI CHI TIẾT & CƠ SỞ KỸ THUẬT:</div>
          <ul>
            <li><strong>Main RQ</strong>: Đặt bài toán tối ưu hóa đa mục tiêu: Làm sao để tích hợp đồng thời 3 tác vụ nặng mà vẫn duy trì thông lượng $\\ge 30\\text{ FPS}$ và $p95 < 33\\text{ ms}$ trên GPU biên thương mại.</li>
            <li><strong>Sub-RQ1 (Lane)</strong>: Nghiên cứu phương pháp phân loại neo hàng (Row-based anchor classification) của UFLDv2 có thể thay thế mạng phân vùng điểm ảnh (Segmentation) để giảm $90\\%$ khối lượng tính toán trên tập CULane trong điều kiện ánh sáng yếu/bóng râm hay không.</li>
            <li><strong>Sub-RQ2 (Detection & Tracking)</strong>: Chứng minh định lượng rằng kiến trúc NMS-free Dual Label Assignment của YOLOv10 kết hợp ByteTrack giúp triệt tiêu độ trễ hậu xử lý ($2 \\sim 4\\text{ ms}$) và giảm dao động $p95\\text{ Latency}$ trên tập BDD100K 10 lớp.</li>
            <li><strong>Sub-RQ3 (Depth & TTC)</strong>: Khảo sát khả năng ước lượng bản đồ độ sâu khoảng cách thực (Metric Depth) từ mô hình nền tảng Depth Anything V2 với sai số $\\text{AbsRel} < 0.12$ để tính $TTC = \\frac{Z}{v_z}$ phục vụ cảnh báo sớm trước $\\ge 1.5\\text{s}$ mà không cần LiDAR.</li>
            <li><strong>Bản chất Gradient Conflict Gap</strong>: Khi huấn luyện chung 1 backbone cho nhiều tác vụ (như YOLOPv2), gradient lan truyền ngược từ nhánh Detection và nhánh Lane/Depth thường triệt tiêu hoặc làm lệch hướng trọng số chung, dẫn đến độ chính xác tổng thể thấp hơn so với việc tối ưu độc lập từng nhánh rồi ghép nối qua Pipeline.</li>
          </ul>
        </div>
      `,

      5: `
<h4>Slide 5: Tổng quan Nghiên cứu Tiên phong & SOTA (Đối sánh 6 Mô hình)</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN NÓI (THUYẾT TRÌNH):</div>
          <p>Kính thưa Hội đồng, để xây dựng nền tảng học thuật vững chắc, nhóm khảo sát toàn diện 6 mô hình tiên phong tiêu biểu nhất hiện nay. Mỗi mô hình đều có đột phá lớn nhưng đồng thời bộc lộ những hạn chế cốt lõi khi ứng dụng vào hệ thống ADAS thời gian thực:</p>
          <ul>
            <li><strong>1. YOLOv10 (2024)</strong>: Đột phá loại bỏ 100% độ trễ khâu NMS, nhưng chỉ là Detector frame tĩnh, hoàn toàn thiếu bộ nhớ bám vết liên tục theo thời gian (Tracking ID).</li>
            <li><strong>2. ByteTrack (2022)</strong>: Thuật toán liên kết 2 tầng thông minh, nhưng phụ thuộc hoàn toàn 100% vào chất lượng hộp của Detector, dễ sinh track giả nếu phát hiện sai.</li>
            <li><strong>3. UFLDv2 (2022)</strong>: Tốc độ cực nhanh (&gt; 150 FPS) nhờ phân loại neo hàng, nhưng thuật toán quét ngang bị giới hạn hình học khi gặp góc cua gắt (&gt; 90°) hoặc ngã tư phân nhánh.</li>
            <li><strong>4. CLRNet (2022)</strong>: Độ chính xác SOTA trên CULane (F1 = 79.6%), nhưng kiến trúc FPN đa tầng quá nặng, tốc độ chỉ ~ 35 FPS gây nghẽn toàn bộ hệ thống biên.</li>
            <li><strong>5. Depth Anything V2 (2024)</strong>: Bản đồ độ sâu sắc nét chi tiết từ camera đơn, nhưng đầu ra chỉ là thang đo tương đối [0, 1], thiếu đơn vị mét vật lý để tính vận tốc và thời gian va chạm TTC.</li>
            <li><strong>6. YOLOPv2 (2022)</strong>: Tích hợp 3 tác vụ trên 1 mạng duy nhất, nhưng chịu hiện tượng xung đột Gradient (Gradient Conflict) nghiêm trọng giữa các nhánh làm giảm độ chính xác chung.</li>
          </ul>
        </div>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--amber-warn);">🔬 GIẢNG GIẢI CHI TIẾT & BẢN CHẤT KỸ THUẬT TỪNG HẠN CHẾ (PHỤC VỤ PHẢN BIỆN):</div>
          <ul>
            <li><strong>YOLOv10 - Vì sao thiếu Temporal Tracking là điểm yếu lớn trong ADAS?</strong>
              <br>• <em>Bản chất</em>: Cơ chế Dual Label Assignment giúp One-to-One Head chỉ dự đoán duy nhất 1 box/vật thể, loại bỏ triệt để NMS (tiết kiệm 2 ~ 4 ms). Tuy nhiên, mô hình chỉ nhận diện ảnh tĩnh độc lập từng frame, không có trạng thái không gian-thời gian (spatio-temporal continuity).
              <br>• <em>Hệ quả trong ADAS</em>: Xe ô tô di chuyển liên tục, nếu không gán ID ổn định thì ID xe phía trước sẽ nhảy liên tục giữa các khung hình (ID Switches). Hệ quả là không thể tính toán đạo hàm vận tốc tiếp cận v_z và không thể dự đoán được quỹ đạo di chuyển của đối tượng. Nhóm giải quyết bằng cách ghép nối với ByteTrack.
            </li>
            <li><strong>ByteTrack - Vì sao phụ thuộc 100% vào chất lượng Bounding Box của Detector?</strong>
              <br>• <em>Bản chất</em>: ByteTrack là thuật toán Tracking-by-Detection thuần túy dựa trên bộ lọc Kalman và Hungarian Matching theo ma trận hình học IoU, loại bỏ mạng trích xuất đặc trưng Re-ID nặng nề để đạt tốc độ cao.
              <br>• <em>Hệ quả trong ADAS</em>: Nếu Detector dự đoán kích thước bounding box bị dao động co giật hoặc nhầm lẫn nền đường (False Positive), ByteTrack vẫn sẽ gán ghép và sinh ra các vết bám sai lệch (False Tracks). Ngược lại, nếu xe bị che khuất quá lâu vượt quá ngưỡng max_time_lost thì quỹ đạo sẽ bị cắt đứt. Nhóm khắc phục bằng cách thiết lập ngưỡng ghép nối 2 cấp nghiêm ngặt (0.1 ≤ conf &lt; 0.25).
            </li>
            <li><strong>UFLDv2 - Vì sao nhạy cảm khi góc cua quá gắt (&gt; 90°) và đường phân nhánh?</strong>
              <br>• <em>Bản chất</em>: UFLDv2 rời rạc hóa bài toán nhận diện làn đường thành việc dự đoán ô cột trên N_row = 72 dòng quét ngang. Tiền đề hình học cốt lõi là: vạch kẻ đường luôn cắt ngang các dòng quét từ dưới lên trên và mỗi dòng quét chỉ có tối đa 1 điểm cắt cho mỗi làn.
              <br>• <em>Hệ quả trong ADAS</em>: Khi xe vào khúc cua tay áo (hairpin bend) hoặc góc rẽ gắt (&gt; 90°), vạch kẻ đường sẽ nằm ngang song song với dòng quét hoặc uốn cong cắt nhiều lần trên cùng 1 dòng quét, khiến giả định toán học bị vi phạm hoàn toàn. Nhóm khắc phục bằng việc tích hợp thuật toán làm mịn đường cong tham số B-Spline để ngoại suy hình học.
            </li>
            <li><strong>CLRNet - Vì sao đạt SOTA (F1 = 79.6%) nhưng không phù hợp cho Edge ADAS?</strong>
              <br>• <em>Bản chất</em>: CLRNet sử dụng cơ chế Cross Layer Refinement, liên tục truyền ngược và tinh chỉnh đặc trưng qua cả 3 tầng Feature Pyramid Network (FPN) từ low-level đến high-level.
              <br>• <em>Hệ quả trong ADAS</em>: Mô hình này ngốn băng thông bộ nhớ (Memory Bandwidth) và tài nguyên tính toán cực lớn. Trên GPU nhúng như Jetson Orin Nano, CLRNet chỉ chạy được ~ 35 FPS khi chạy một mình; nếu chạy cùng lúc với Detection và Depth thì tốc độ toàn hệ thống sẽ sập xuống dưới 10 ~ 15 FPS, vi phạm tiêu chuẩn an toàn thời gian thực.
            </li>
            <li><strong>Depth Anything V2 - Vì sao độ sâu tương đối [0, 1] là rào cản chí mạng cho FCW?</strong>
              <br>• <em>Bản chất</em>: Nhờ mô hình nền tảng ViT học tự giám sát trên 62 triệu ảnh, Depth Anything V2 phân biệt cực kỳ sắc nét ranh giới giữa các vật thể. Tuy nhiên, hàm loss chuẩn của mạng chỉ tối ưu thứ tự sâu/nông tương đối (Affine-invariant Relative Depth), giá trị đầu ra vô hướng d ∈ [0, 1].
              <br>• <em>Hệ quả trong ADAS</em>: Tiêu chuẩn an toàn ô tô quốc tế ISO 15623 quy định công thức tính thời gian va chạm TTC = Z / v_z (trong đó khoảng cách Z và vận tốc tiếp cận v_z phải đo bằng mét và mét/giây). Nếu chỉ có thang đo [0, 1] thì không thể biết xe phía trước cách 5 mét hay 50 mét để kích hoạt phanh tự động. Nhóm giải quyết bằng cách căn chỉnh tỷ lệ Metric Depth trên tập dữ liệu KITTI/CARLA.
            </li>
            <li><strong>YOLOPv2 - Bản chất kỹ thuật của hiện tượng xung đột Gradient (Gradient Conflict)?</strong>
              <br>• <em>Bản chất</em>: YOLOPv2 ép 1 backbone duy nhất phải chia sẻ đặc trưng đồng thời cho 3 nhánh đầu ra: Object Detection, Drivable Area Segmentation và Lane Detection.
              <br>• <em>Hệ quả trong ADAS</em>: Trong quá trình lan truyền ngược (Backpropagation), gradient của nhánh Segmentation (vốn cần đặc trưng diện rộng và màu sắc mặt đường) thường có hướng vector đối nghịch hoặc triệt tiêu gradient của nhánh Detection (vốn cần đặc trưng viền cạnh sắc nhọn của xe cộ). Kết quả là cả 3 nhánh đều không đạt độ chính xác tối ưu. Hơn nữa, việc ghép chung vào 1 mạng khiến hệ thống mất tính linh hoạt, không thể nâng cấp từng module độc lập. Nhóm khắc phục bằng kiến trúc AI Pipeline hướng hợp đồng (Contract-driven Modular Pipeline).
            </li>
          </ul>
        </div>
      `,

      6: `
<h4>Slide 6: Phân hệ Làn đường — Khảo sát Baseline & Luận chứng UFLDv2 (Quân)</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN NÓI (THUYẾT TRÌNH):</div>
          <p>Kính thưa Hội đồng, nhóm xin trình bày chi tiết Phân hệ Làn đường do bạn Quân phụ trách. Trong đề cương và quá trình khảo sát thực nghiệm trên tập CULane:</p>
          <ul>
            <li><strong>Quyết định Lựa chọn</strong>: Nhóm chọn <strong>UFLDv2 ResNet-18</strong> (TPAMI 2022) làm mô hình hạt nhân cho Master Pipeline nhờ tốc độ vượt trội &gt; 150-322 FPS (~4.0ms), VRAM &lt; 250MB, F1 = 76.50%, chỉ chiếm đúng <strong>11% ngân sách thời gian thực (4.0ms / 33.3ms)</strong>.</li>
            <li><strong>Hai Mô hình Đối ứng (Reference Baselines)</strong>:
              <br>• <strong>CLRNet (DLA-34)</strong>: Giữ làm đối ứng SOTA về độ chính xác (F1 = 80.56%) để chứng minh: UFLDv2 tuy thấp hơn ~4% F1 nhưng nhanh gấp 4 lần và nhẹ hơn 3 lần VRAM, là lựa chọn tối ưu cho hệ thống biên.
              <br>• <strong>LaneATT (ResNet-18)</strong>: Giữ làm đối ứng Anchor-based Attention (F1 = 76.68%, trễ 7.1ms) để so sánh trực tiếp cơ chế neo chú ý 2D vs neo hàng ngang.
            </li>
            <li><strong>Các Mô hình Bị Loại</strong>: Canny-Hough (F1 &lt; 40%, thất bại khi chói sáng/bóng râm), SCNN (7.5 FPS / 133ms, nghẽn nặng pipeline do tính tuần tự), RESA (40ms, vượt trần chu kỳ 33.3ms).</li>
          </ul>
        </div>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--amber-warn);">🔬 GIẢNG GIẢI CHI TIẾT & CƠ SỞ KỸ THUẬT (TRẢ LỜI PHẢN BIỆN):</div>
          <ul>
            <li><strong>Bản chất Row-based Anchor Classification</strong>: Rời rạc hóa bài toán phân vùng điểm ảnh thành việc chọn ô cột trên $N_{\text{row}} = 72$ dòng quét ngang ($C \times 72 \times 101$). Tiền đề hình học giúp cắt giảm <strong>90% phép tính</strong> so với segmentation pixel-wise.</li>
            <li><strong>Đánh đổi SOTA CLRNet vs UFLDv2</strong>: CLRNet đạt F1 80.56% nhưng ngốn 1.1GB VRAM và mất 28.5ms; RESA mất 40ms. Nếu phân hệ Lane chiếm 28–40ms thì toàn bộ pipeline đa nhiệm sẽ bị sập dưới 10–15 FPS. UFLDv2 chỉ mất 4.0ms là điều kiện tiên quyết để tích hợp.</li>
            <li><strong>Kế thừa & Cải tiến Thuật toán B-Spline</strong>: Khắc phục nhược điểm nhạy cảm khi cua gấp (&gt; 90°) của UFLDv2 bằng cách tích hợp thuật toán nội suy làm mịn đường cong tham số B-Spline Smoothing, triệt tiêu rung giật vạch qua các frame.</li>
            <li><strong>Chuẩn Hóa Handoff Downstream</strong>: Xuất tọa độ đa tuyến vạch trái/phải đóng gói qua <code>FrameRecord v1.0</code> để phục vụ tính toán cảnh báo lệch làn (LDW Alert) và xác định hành lang di chuyển an toàn (Drivable Corridor).</li>
          </ul>
        </div>
        <div class="notes-section" style="border-top: 1px dashed rgba(56, 189, 248, 0.3); padding-top: 8px; margin-top: 10px;">
          <div class="notes-heading" style="color: var(--blue-accent);">📚 TRA CỨU CHI TIẾT TẠI SUB-PAGE MINH CHỨNG:</div>
          <p style="font-size: 13px; font-family: var(--font-mono); color: #cbd5e1;">Bấm vào badge <code>🔗 Xem bảng đối chứng CULane chi tiết ↗</code> trên Slide 06 hoặc truy cập sub-page <a href="adas_baseline_verification.html#quan-baseline" target="_blank" style="color: var(--cyan-neon);">adas_baseline_verification.html#quan-baseline</a> để đối chiếu bảng số đo 9 kịch bản CULane cùng trích dẫn paper TPAMI 2022.</p>
        </div>
      `,`

      7: `
<h4>Slide 7: Phân hệ Vật thể & Bám vết — Khảo sát Baseline & Luận chứng YOLOv10s NMS-Free (Triết)</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN NÓI (THUYẾT TRÌNH):</div>
          <p>Kính thưa Hội đồng, tiếp theo là Phân hệ Phát hiện & Bám vết vật thể do bạn Triết phụ trách:</p>
          <ul>
            <li><strong>Quyết định Lựa chọn</strong>: Nhóm chọn <strong>YOLOv10s</strong> kết hợp bộ bám vết 2 tầng <strong>ByteTrack</strong> làm giải pháp Master Pipeline nhờ triệt tiêu hoàn toàn 100% độ trễ NMS, đạt trễ xác định chuẩn an toàn ASIL-D (7.15ms) và Full Tracking 72.2 FPS ($p95 = 15.38\text{ ms}$).</li>
            <li><strong>Hai Mô hình Đối ứng (Reference Baselines)</strong>:
              <br>• <strong>YOLOv8s</strong>: Giữ làm đối ứng công nghiệp kiến trúc One-to-Many truyền thống có NMS để đối chiếu trực tiếp hiện tượng dao động trễ đuôi $p95$ khi đường đông xe ($2.5 \sim 4.0\text{ ms}$ overhead NMS).
              <br>• <strong>YOLOv10n</strong>: Giữ làm đối ứng cận dưới siêu nhẹ (Nano 2.27M params) để minh chứng khoa học: bản Nano quá bé dẫn đến bỏ sót người đi bộ xa ($mAP$ 56.41%), khẳng định bản Small (v10s, 8.03M params) là điểm ngọt Pareto hoàn hảo.
            </li>
            <li><strong>Mô hình Bị Loại</strong>: <strong>YOLO11s</strong> (Ultralytics, 09/2024) bị loại do quay lại kiến trúc One-to-Many có NMS $O(N^2)$, gây jitter trễ phân vị p95 biến thiên không thể kiểm soát, vi phạm tiêu chuẩn an toàn ISO 26262 ASIL-D.</li>
          </ul>
        </div>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--amber-warn);">🔬 GIẢNG GIẢI CHI TIẾT & CƠ SỞ KỸ THUẬT (TRẢ LỜI PHẢN BIỆN):</div>
          <ul>
            <li><strong>Bản chất Hàm Khớp One-to-One Head</strong>: Tối ưu trực tiếp hàm matching cost $\mathcal{M} = s^\alpha \cdot \text{IoU}^\beta$ qua Hungarian algorithm mà không cần ngưỡng IoU NMS tĩnh, đảm bảo mỗi vật thể chỉ sinh ra đúng 1 bounding box duy nhất.</li>
            <li><strong>Vì sao chọn Small thay vì Nano/Medium?</strong>: Bản Nano (2.27M params) có dung lượng quá bé, bỏ sót người đi bộ xa; bản Medium (16.5M params, 68.5 GFLOPs) quá nặng. YOLOv10s (8.03M params, 24.8 GFLOPs) là điểm ngọt cân bằng hoàn hảo.</li>
            <li><strong>Cơ chế ByteTrack 2 tầng</strong>: Gán ghép lần 1 với box tin cậy cao ($\ge 0.25$), gán ghép lần 2 với box thấp ($0.1 \le \text{conf} < 0.25$) để giữ vững ID khi xe bị che khuất tạm thời (Occlusion). Full Track đạt 72.2 FPS.</li>
          </ul>
        </div>
        <div class="notes-section" style="border-top: 1px dashed rgba(16, 185, 129, 0.3); padding-top: 8px; margin-top: 10px;">
          <div class="notes-heading" style="color: var(--green-neon);">📚 TRA CỨU CHI TIẾT TẠI SUB-PAGE MINH CHỨNG:</div>
          <p style="font-size: 13px; font-family: var(--font-mono); color: #cbd5e1;">Bấm vào badge <code>🔗 Xem bảng đối chứng Vật thể & Trích dẫn ↗</code> trên Slide 07 hoặc truy cập sub-page <a href="adas_baseline_verification.html#triet-baseline" target="_blank" style="color: var(--cyan-neon);">adas_baseline_verification.html#triet-baseline</a> để đối chiếu bảng số đo 10 lớp BDD100K cùng trích dẫn paper Tsinghua 2024.</p>
        </div>
      `,`

      8: `
<h4>Slide 8: Phân hệ Độ sâu & TTC — Khảo sát Baseline & Luận chứng Depth Anything V2 Metric (Khang)</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN NÓI (THUYẾT TRÌNH):</div>
          <p>Kính thưa Hội đồng, phân hệ thứ ba là Ước lượng độ sâu đơn ảnh & Cảnh báo va chạm trước do bạn Khang phụ trách:</p>
          <ul>
            <li><strong>Quyết định Lựa chọn</strong>: Nhóm chọn <strong>Depth Anything V2 Metric Depth (ViT-Small)</strong> làm hạt nhân Master Pipeline nhờ dung lượng VRAM siêu nhẹ (&lt; 500MB), trễ 12.0ms, đo mét thực tế với $\text{AbsRel} < 0.095$, sai số cự ly $&lt; 4.0\text{m}$, cho phép tính TTC chuẩn ISO 15623.</li>
            <li><strong>Hai Mô hình Đối ứng (Reference Baselines)</strong>:
              <br>• <strong>Metric3D v2</strong>: Giữ làm đối ứng SOTA đỉnh cao về đo độ sâu mét thực (AbsRel = 0.071) để chứng minh: Depth Anything V2 bám sát độ chính xác của Metric3D v2 nhưng tốc độ nhanh gấp 4 lần và VRAM nhẹ hơn nhiều.
              <br>• <strong>UniDepth</strong>: Giữ làm đối ứng Zero-shot Foundation ViT đa năng (AbsRel = 0.078) để đối chứng và chỉ ra điểm nghẽn VRAM (2.8GB, 35% GPU) nếu đem tích hợp hệ thống nhúng.
            </li>
            <li><strong>Mô hình Bị Loại</strong>: <strong>StereoSGBM</strong> bị loại vì bắt buộc phải có 2 camera cơ khí đắt tiền và rất dễ lệch trục quang học khi xe rung lắc.</li>
            <li><strong>Loại bỏ Depth Anything V1</strong>: Không đưa vào khảo sát bảng đối chứng do V1 chỉ dự đoán độ sâu tương đối không thứ nguyên $[0, 1]$, không đo được mét thực để tính TTC và không nằm trong đề cương ban đầu.</li>
          </ul>
        </div>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--amber-warn);">🔬 GIẢNG GIẢI CHI TIẾT & CƠ SỞ KỸ THUẬT (TRẢ LỜI PHẢN BIỆN):</div>
          <ul>
            <li><strong>Bóc tách sự cố số liệu 33.91m ban đầu</strong>: Do Khang từng nạp nhầm checkpoint Relative Depth (chỉ xuất thang $[0, 1]$ không thứ nguyên); khi quy đổi sang mét mà thiếu ma trận tiêu cự camera, sai số bị phóng đại. Khi nạp đúng checkpoint Metric Depth chính thức, sai số giảm sâu về $\text{AbsRel} < 0.095$ và $\text{MAE} < 4.0\text{m}$.</li>
            <li><strong>Công thức Tính TTC & Lọc Nhiễu</strong>: $TTC = \frac{Z_{\text{obj}}}{v_z}$, với $Z_{\text{obj}} = \text{median}(Z[\text{bbox}])$ để loại trừ nhiễu biên. Lọc vận tốc tiếp cận qua Moving Average Filter để triệt tiêu dao động giả.</li>
            <li><strong>Phân cấp An toàn FCW (ISO 15623)</strong>: Safe ($TTC > 3.0\text{s}$), Warning ($1.5 < TTC \le 3.0\text{s}$), Critical ($TTC \le 1.5\text{s}$ — chuẩn hóa trên 0.9s phản xạ tài xế + 0.5s trễ cơ khí phanh).</li>
            <li><strong>Bảng Cân đối Ngân sách Master Pipeline</strong>: Lane (4.0ms) + YOLOv10s (7.15ms) + ByteTrack (13.85ms) + DAV2 (12.0ms) $\approx 37.0\text{ ms} \implies \sim 30\text{ FPS}$ tuần tự và $\ge 30-45\text{ FPS}$ đa luồng, Peak VRAM &lt; 2.5 GB hoàn toàn khả thi trên NVIDIA Jetson Orin Nano (&lt; $800).</li>
          </ul>
        </div>
        <div class="notes-section" style="border-top: 1px dashed rgba(245, 158, 11, 0.3); padding-top: 8px; margin-top: 10px;">
          <div class="notes-heading" style="color: var(--amber-warn);">📚 TRA CỨU CHI TIẾT TẠI SUB-PAGE MINH CHỨNG:</div>
          <p style="font-size: 13px; font-family: var(--font-mono); color: #cbd5e1;">Bấm vào badge <code>🔗 Xem bảng đối chứng Độ sâu & TTC ↗</code> trên Slide 08 hoặc truy cập sub-page <a href="adas_baseline_verification.html#khang-baseline" target="_blank" style="color: var(--cyan-neon);">adas_baseline_verification.html#khang-baseline</a> để đối chiếu bảng số đo KITTI cùng trích dẫn paper TikTok/HKU 2024.</p>
        </div>
      `,`

      9: `
<h4>Slide 9: Phương pháp Đề xuất & Điểm Mới Cải tiến</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN NÓI (THUYẾT TRÌNH):</div>
          <ul>
            <li><strong>Quân</strong>: UFLDv2 phân loại neo hàng trên lưới thô + làm mịn B-Spline, đạt F1 ≥ 76.5% và tốc độ &gt; 120 FPS.</li>
            <li><strong>Triết</strong>: YOLOv10s NMS-free + ByteTrack. Trong pha Screening 50 epochs trên BDD100K đã đạt $mAP_{50} = 52.87\%$, Detector 7.15ms (140 FPS), Full Track 72.2 FPS ($p95 = 15.38\\text{ ms}$). Mục tiêu pha Confirmation 100 epochs tiếp theo hướng tới $mAP_{50} \\ge 58 \\sim 60\%$.</li>
            <li><strong>Khang</strong>: Depth Anything V2 ViT-S Metric Depth + Module <code>ttc.py</code> phân cấp cảnh báo FCW 3 cấp độ: Safe (&gt; 3s), Warning (1.5 - 3s), Critical (≤ 1.5s).</li>
            <li><strong>Core</strong>: Khung <code>IntegratedPipeline</code> tự giải phóng VRAM bằng Context Manager, duy trì Peak VRAM &lt; 2.5 GB.</li>
          </ul>
        </div>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--amber-warn);">🔬 GIẢNG GIẢI CHI TIẾT & CƠ SỞ KỸ THUẬT:</div>
          <ul>
            <li><strong>Quân (UFLDv2 + B-Spline Smoothing)</strong>:
              <br>• Lưới dòng thô $C \\times N_{\\text{row}} \\times (N_{\\text{col}} + 1)$ chia khung hình thành 72 dòng quét ngang và 100 ô cột. Mô hình chỉ cần dự đoán ô cột nào chứa vạch làn.
              <br>• Tích hợp thuật toán nội suy làm mịn đường cong B-Spline giúp loại bỏ hiện tượng rung lắc tọa độ vạch làn giữa các khung hình liên tiếp.
            </li>
            <li><strong>Triết (YOLOv10s NMS-free + ByteTrack)</strong>:
              <br>• *Cơ chế Dual Label Assignment*: Trong quá trình huấn luyện, mô hình học song song 2 nhánh: One-to-Many Head (cung cấp nhiều tín hiệu giám sát phong phú để trích xuất đặc trưng) và One-to-One Head (tối ưu hàm khớp $\\mathcal{M} = s^\\alpha \\cdot \\text{IoU}^\\beta$). Khi Inference, nhánh One-to-Many bị loại bỏ hoàn toàn, chỉ giữ lại One-to-One $\\implies$ Đầu ra tự động chỉ có duy nhất 1 box/vật thể, triệt tiêu $100\\%$ khâu NMS!
              <br>• *Kết quả đo đạc thực nghiệm 50 epochs (Screening BDD100K)*: $mAP_{50} = \\mathbf{52.87\\%}$, $mAP_{50-95} = \\mathbf{31.41\\%}$, Tốc độ Detector: $\\mathbf{7.15\\text{ ms}}$ ($\\approx 140\\text{ FPS}$), Toàn bộ chuỗi Tracking: $\\mathbf{72.2\\text{ FPS}}$, độ trễ phân vị $p95 = \\mathbf{15.38\\text{ ms}}$. Mục tiêu Confirmation 100 epochs với Focal Loss $\\implies mAP_{50} \\ge 58 \\sim 60\\%$.
            </li>
            <li><strong>Khang (Depth Anything V2 ViT-S + Module <code>ttc.py</code>)</strong>:
              <br>• Trích xuất giá trị độ sâu trung vị của vật thể: $Z_{\\text{obj}} = \\text{median}(Z[\\text{bbox}])$ để loại bỏ nhiễu hạt biên.
              <br>• Vận tốc tiếp cận: $v_z = \\frac{dZ}{dt} = \\frac{Z_{t} - Z_{t-\\Delta t}}{\\Delta t} \\implies TTC = \\frac{Z_{\\text{obj}}}{v_z}$.
              <br>• Tiêu chuẩn phân cấp FCW 3 cấp: Safe ($TTC > 3.0\\text{s}$), Warning ($1.5 < TTC \\le 3.0\\text{s}$), Critical ($TTC \\le 1.5\\text{s}$). Ngưỡng $1.5\\text{s}$ tuân thủ tiêu chuẩn an toàn ô tô quốc tế ISO 15623 (thời gian phản xạ của tài xế $0.9\\text{s}$ + thời gian trễ cơ khí phanh xe $0.5\\text{s}$).
            </li>
            <li><strong>Khung Tích hợp <code>IntegratedPipeline</code></strong>: Chuẩn hóa qua giao diện <code>BaseAdapter</code> bọc bộ quản lý ngữ cảnh Context Manager (<code>with torch.no_grad():</code>) và tự động giải phóng bộ nhớ đệm (<code>torch.cuda.empty_cache()</code>), bảo đảm tổng mức chiếm dụng GPU Peak VRAM luôn $< 2.5\\text{ GB}$.</li>
          </ul>
        </div>
        <div class="notes-section" style="border-top: 1px dashed rgba(56, 189, 248, 0.3); padding-top: 8px; margin-top: 10px;">
          <div class="notes-heading" style="color: var(--blue-accent);">📚 MINH CHỨNG HỌC THUẬT & TRÍCH DẪN CHUẨN IEEE:</div>
          <ul style="font-size: 13px; font-family: var(--font-mono);">
            <li><strong>[Quân - UFLDv2]</strong>: Z. Qin, P. Wang, and X. Li, <em>"Ultra Fast Deep Lane Detection with Hybrid Anchor Driving,"</em> <strong>IEEE Transactions on Pattern Analysis and Machine Intelligence (TPAMI)</strong>, vol. 45, no. 6, pp. 7800–7812, 2022. DOI: <a href="https://doi.org/10.1109/TPAMI.2022.3182081" target="_blank" style="color: var(--cyan-neon);">10.1109/TPAMI.2022.3182081</a> | <a href="https://arxiv.org/abs/2206.07389" target="_blank" style="color: var(--cyan-neon);">arXiv:2206.07389</a>.</li>
            <li><strong>[Triết - YOLOv10]</strong>: A. Wang, H. Chen, L. Liu, K. Chen, Z. Lin, J. Han, and G. Ding, <em>"YOLOv10: Real-Time End-to-End Object Detection,"</em> <strong>arXiv preprint arXiv:2405.14458</strong> (Tsinghua University), 2024. Link: <a href="https://arxiv.org/abs/2405.14458" target="_blank" style="color: var(--cyan-neon);">arXiv:2405.14458</a>.</li>
            <li><strong>[Triết - ByteTrack]</strong>: Y. Zhang, P. Sun, Y. Jiang, D. Yu, F. Weng, Z. Yuan, P. Luo, W. Liu, and X. Wang, <em>"ByteTrack: Multi-Object Tracking by Associating Every Detection Box,"</em> in <strong>European Conference on Computer Vision (ECCV)</strong>, Springer, pp. 1–21, 2022. Link: <a href="https://arxiv.org/abs/2110.06864" target="_blank" style="color: var(--cyan-neon);">arXiv:2110.06864</a>.</li>
            <li><strong>[Khang - Depth Anything V2]</strong>: L. Yang, B. Kang, Z. Huang, Z. Zhao, X. Xu, J. Feng, and H. Zhao, <em>"Depth Anything V2: A Foundation Model for Monocular Depth Estimation,"</em> <strong>arXiv preprint arXiv:2406.09414</strong> (TikTok / HKU), 2024. Link: <a href="https://arxiv.org/abs/2406.09414" target="_blank" style="color: var(--cyan-neon);">arXiv:2406.09414</a>.</li>
            <li><strong>[Khang - Chuẩn FCW ISO 15623]</strong>: ISO, <em>"ISO 15623:2013 - Intelligent transport systems — Forward collision warning systems — Performance requirements and test procedures,"</em> ISO Standard, 2013. Link: <a href="https://www.iso.org/standard/57424.html" target="_blank" style="color: var(--cyan-neon);">ISO 15623:2013</a>.</li>
          </ul>
        </div>
      `,

      10: `
<h4>Slide 10: Quy trình Dữ liệu & Data Engineering (3 Phân hệ)</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN NÓI (THUYẾT TRÌNH):</div>
          <ul>
            <li><strong>Quân</strong>: CULane (133k frames, 9 cảnh) chuẩn hóa tọa độ và Augmentation góc nghiêng/ánh sáng.</li>
            <li><strong>Triết</strong>: BDD100K 10 lớp (80k ảnh). Tích hợp hàm kiểm định chéo mã băm SHA-256 <code>validate_disjoint_manifests()</code> chứng minh 100% không rò rỉ dữ liệu giữa Train và Validation; áp dụng Focal Loss cân bằng các lớp người đi bộ, xe máy.</li>
            <li><strong>Khang</strong>: KITTI LiDAR + CARLA Simulator chiếu điểm 3D lên mặt phẳng 2D camera, lọc ngưỡng an toàn Z ≤ 80m.</li>
          </ul>
        </div>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--amber-warn);">🔬 GIẢNG GIẢI CHI TIẾT & CƠ SỞ KỸ THUẬT:</div>
          <ul>
            <li><strong>Quân (CULane Dataset)</strong>:
              <br>• Tập dữ liệu lớn gồm $133.235$ khung hình video ($88.880$ train, $9.675$ val, $34.680$ test) thu thập tại Bắc Kinh với 9 kịch bản thực tế (bình thường, đêm, ngược sáng, bóng cây, đường đông, vạch đứt, đường cong, không vạch kẻ).
              <br>• Quy trình xử lý: Đọc tọa độ điểm đa giác từ <code>.lines.txt</code>, chuẩn hóa tọa độ ảnh về tỉ lệ $[0.0, 1.0]$, áp dụng kỹ thuật Data Augmentation lật ngang ngẫu nhiên, xoay góc nghiêng $\\pm 10^\\circ$ và biến đổi độ sáng/tương phản.
            </li>
            <li><strong>Triết (BDD100K 10 Classes)</strong>:
              <br>• $80.000$ ảnh ($70.000$ train / $10.000$ val) với 10 lớp giao thông: <code>car</code>, <code>truck</code>, <code>bus</code>, <code>pedestrian</code>, <code>rider</code>, <code>motorcycle</code>, <code>bicycle</code>, <code>traffic light</code>, <code>traffic sign</code>, <code>train</code>.
              <br>• *Kiểm định chống rò rỉ dữ liệu (Anti Data-Leakage)*: Xây dựng hàm <code>validate_disjoint_manifests()</code> tính toán mã băm SHA-256 cho từng tệp ảnh và nhãn annotation, chứng minh $100\\%$ không có bất kỳ ảnh nào bị trùng lặp giữa tập Train và Validation.
              <br>• *Cân bằng lớp*: Nhóm người đi bộ (<code>pedestrian</code>), người lái xe (<code>rider</code>), xe đạp (<code>bicycle</code>) chiếm tỷ lệ nhỏ ($< 8\\%$ tổng nhãn) $\\implies$ Áp dụng Focal Loss $(\\alpha = 0.25, \\gamma = 2.0)$ và gán trọng số lớp (Class Weights) để ép mô hình tập trung học các lớp yếu thế dễ gây tai nạn.
            </li>
            <li><strong>Khang (KITTI Raw & CARLA Simulator)</strong>:
              <br>• Sử dụng dữ liệu mây điểm 3D LiDAR (Velodyne HDL-64E) đồng bộ với camera màu phía trước từ KITTI Raw kết hợp $5.000$ ảnh quang học từ trình giả lập CARLA Simulator.
              <br>• Quy trình hình học: Chiếu điểm 3D $(X, Y, Z)$ lên mặt phẳng ảnh 2D $(u, v)$ thông qua phương trình chiếu phối cảnh: $\\begin{bmatrix} u \\\\ v \\\\ 1 \\end{bmatrix} \\sim K \\cdot [R \\mid T] \\cdot \\begin{bmatrix} X \\\\ Y \\\\ Z \\\\ 1 \\end{bmatrix}$.
              <br>• Lọc ngưỡng an toàn $Z \\le 80\\text{m}$: Cắt bỏ các điểm mây ở cự ly $> 80\\text{m}$ (ngoài tầm kiểm soát phanh ở vận tốc $100\\text{ km/h}$) để tối ưu mật độ gradient cho vùng gần xe.
            </li>
          </ul>
        </div>
        <div class="notes-section" style="border-top: 1px dashed rgba(56, 189, 248, 0.3); padding-top: 8px; margin-top: 10px;">
          <div class="notes-heading" style="color: var(--blue-accent);">📚 NGUỒN DATASET & MINH CHỨNG CHUẨN IEEE:</div>
          <ul style="font-size: 13px; font-family: var(--font-mono);">
            <li><strong>[Quân - CULane Dataset]</strong>: X. Pan, J. Shi, P. Luo, X. Wang, and X. Tang, <em>"Spatial As Deep: Spatial CNN for Traffic Lane Detection,"</em> in <strong>IEEE/CVF CVPR</strong>, pp. 7260–7269, 2018. Portal: <a href="https://xingangpan.github.io/projects/CULane.html" target="_blank" style="color: var(--cyan-neon);">xingangpan.github.io/projects/CULane.html</a> | <a href="https://arxiv.org/abs/1712.06080" target="_blank" style="color: var(--cyan-neon);">arXiv:1712.06080</a>.</li>
            <li><strong>[Triết - BDD100K Dataset]</strong>: F. Yu, H. Chen, X. Wang, W. Xian, Y. Chen, F. Liu, V. Madhavan, and T. Darrell, <em>"BDD100K: A Diverse Driving Dataset for Heterogeneous Multitask Learning,"</em> in <strong>IEEE/CVF CVPR</strong>, pp. 2636–2645, 2020. Portal: <a href="https://www.bdd100k.com" target="_blank" style="color: var(--cyan-neon);">bdd100k.com</a> | <a href="https://arxiv.org/abs/1805.04687" target="_blank" style="color: var(--cyan-neon);">arXiv:1805.04687</a>.</li>
            <li><strong>[Khang - KITTI Vision Benchmark]</strong>: A. Geiger, P. Lenz, and R. Urtasun, <em>"Are we ready for Autonomous Driving? The KITTI Vision Benchmark Suite,"</em> in <strong>IEEE/CVF CVPR</strong>, pp. 3354–3361, 2012. Portal: <a href="https://www.cvlibs.net/datasets/kitti/raw_data.php" target="_blank" style="color: var(--cyan-neon);">cvlibs.net/datasets/kitti</a>.</li>
            <li><strong>[Khang - CARLA Simulator]</strong>: A. Dosovitskiy, G. Ros, F. Codevilla, A. Lopez, and V. Koltun, <em>"CARLA: An Open Urban Driving Simulator,"</em> in <strong>Conference on Robot Learning (CoRL)</strong>, pp. 1–16, 2017. Portal: <a href="https://carla.org" target="_blank" style="color: var(--cyan-neon);">carla.org</a>.</li>
          </ul>
        </div>
      `,

      11: `
<h4>Slide 11: Chiến lược Đánh giá, Ablation Study & Error Analysis</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN NÓI (THUYẾT TRÌNH):</div>
          <ul>
            <li>Thiết lập bộ độ đo khoa học độc lập: F1-score/Accuracy (Quân), mAP/p95 Latency/FPS (Triết), AbsRel/RMSE/TTC Error (Khang), và End-to-End Latency/Peak VRAM (Pipeline).</li>
            <li>Kế hoạch Ablation Study TR-10 tinh chỉnh ngưỡng ghép nối ByteTrack (0.1 vs 0.2 vs 0.3) và phân tích lỗi che khuất (Occlusion) / ban đêm chói đèn pha.</li>
          </ul>
        </div>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--amber-warn);">🔬 GIẢNG GIẢI CHI TIẾT & CƠ SỞ KỸ THUẬT:</div>
          <ul>
            <li><strong>Bộ Độ đo Khoa học Độc lập</strong>:
              <br>• *Quân (Lane)*: $F_1\\text{-score} = \\frac{2 \\cdot P \\cdot R}{P + R}$ tại ngưỡng Line IoU $0.5$, Tỷ lệ phát hiện đúng Accuracy (%), Tốc độ FPS.
              <br>• *Triết (Detection & Tracking)*: $mAP_{50}$, $mAP_{50-95}$, Độ trễ phân vị $p95\\text{ Latency}$, Tốc độ $\\text{FPS}$, Chỉ số bám vết $\\text{MOTA}$ (Multiple Object Tracking Accuracy) và $\\text{IDF1}$.
              <br>• *Khang (Depth & TTC)*: Sai số tương đối tuyệt đối $\\text{AbsRel} = \\frac{1}{M}\\sum \\frac{|Z - Z^*|}{Z^*}$, Sai số bình phương trung bình $\\text{RMSE} = \\sqrt{\\frac{1}{M}\\sum (Z - Z^*)^2}$, Sai số thời gian va chạm $\\text{TTC Error (s)}$, Độ chính xác phân cấp cảnh báo FCW (%).
              <br>• *Toàn Pipeline*: Độ trễ phân vị toàn trình $p95 < 33\\text{ ms}$, Thông lượng $\\text{FPS} \\ge 30$, Đỉnh bộ nhớ $\\text{Peak VRAM} < 2.5\\text{ GB}$.
            </li>
            <li><strong>Nghiên cứu Bóc tách (Ablation Studies)</strong>:
              <br>• *Ablation TR-10 (Triết)*: Đánh giá thực nghiệm 3 mức ngưỡng ghép nối cấp 2 của ByteTrack (<code>track_low_thresh</code>: $0.1$ vs $0.2$ vs $0.3$). Mục đích: Tìm điểm cân bằng tối ưu giữa việc giảm tỷ lệ nhảy nhầm ID (ID Switches) và tránh sinh ra các track bám giả (False Positive Tracks).
              <br>• *Ablation Quân*: So sánh backbone ResNet-18 vs ResNet-34 cho UFLDv2 để đo lường mức độ đánh đổi giữa điểm $F_1$ và tốc độ FPS.
              <br>• *Ablation Khang*: Thử nghiệm 4 phương pháp làm mịn đạo hàm vận tốc $v_z$ (đạo hàm sai phân bậc 1, hồi quy tuyến tính khoảng cách, bộ lọc Kalman, trung bình trượt) để chọn giải pháp chống nhiễu hạt tốt nhất khi xe dằn xóc.
            </li>
            <li><strong>Phân tích Lỗi Chuyên sâu (Error Analysis)</strong>:
              <br>• *Vật thể bị che khuất (Occlusion)*: Đánh giá ma trận nhầm lẫn khi người đi bộ/xe máy bị ô tô che khuất một phần để kiểm tra độ bền vững của bộ lọc Kalman trong ByteTrack.
              <br>• *Chói đèn pha ban đêm (Night High-beam)*: Đo lường mức độ sai lệch bản đồ độ sâu khi xe đối diện rọi đèn pha trực tiếp và đề xuất cơ chế tự động cân bằng phơi sáng thích ứng (Auto-Exposure Normalization).
            </li>
          </ul>
        </div>
      `,

      12: `
<h4>Slide 12: Kế hoạch Thực hiện & Lộ trình Gantt Chart</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN NÓI (THUYẾT TRÌNH):</div>
          <p>Đồ án được triển khai chặt chẽ qua 4 giai đoạn trong Học kỳ FA26 (từ 09/2026 đến 12/2026) với 4 cột mốc đánh giá chính thức:</p>
          <ul>
            <li><strong>Giai đoạn 1 (Tháng 09/2026)</strong>: Nghiên cứu SOTA, Baseline, Chuẩn bị Dataset và <strong>Báo cáo Review 1 ngày 25/09/2026</strong> [ĐÃ HOÀN THÀNH 100%].</li>
            <li><strong>Giai đoạn 2 (Tháng 10/2026)</strong>: Huấn luyện độc lập 3 nhánh: Triết (YOLOv10s 100ep & Ablation TR-10), Quân (UFLDv2 ResNet-18 trên CULane), Khang (Metric Depth & TTC) ➔ <strong>Báo cáo Review 2 (10/2026)</strong>.</li>
            <li><strong>Giai đoạn 3 (Tháng 11/2026)</strong>: Ghép nối IntegratedPipeline v1.0, Benchmark Video Replay TR-11 trên RTX 4060 ➔ <strong>Báo cáo Review 3 (11/2026)</strong>.</li>
            <li><strong>Giai đoạn 4 (Tháng 12/2026)</strong>: Xây dựng Dashboard HUD Demo, Hoàn thiện Quyển Luận văn & Bài báo Khoa học ➔ <strong>🏆 BẢO VỆ TỐT NGHIỆP CHÍNH THỨC (12/2026)</strong>.</li>
          </ul>
        </div>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--amber-warn);">🔬 GIẢNG GIẢI CHI TIẾT & CƠ SỞ KỸ THUẬT:</div>
          <ul>
            <li><strong>Chu kỳ Học kỳ FA26 (09/2026 – 12/2026)</strong>: Toàn bộ đồ án diễn ra trong 4 tháng (15 tuần) với lộ trình phân bổ công việc tuần tự, có các điểm kiểm soát chất lượng (Quality Gates) rõ ràng.</li>
            <li><strong>Tiến độ Thực tế Giai đoạn 1</strong>: Đã hoàn thành $100\\%$ các hạng mục đề cương, chuẩn hóa 3 tập dữ liệu CULane, BDD100K, KITTI và hoàn tất đợt chạy thực nghiệm Screening 50 epochs của YOLOv10s ($mAP_{50} = 52.87\\%$, Detector $7.15\\text{ ms}$).</li>
            <li><strong>Mục tiêu Giai đoạn 2 (Tháng 10/2026)</strong>: Hoàn tất 3 bộ trọng số huấn luyện tối ưu độc lập của 3 thành viên: Triết hoàn thành Confirmation 100 epochs ($mAP_{50} \\ge 58 \\sim 60\\%$), Quân hoàn thành UFLDv2 ($F_1 \\ge 76.5\\%$), Khang hoàn thành Depth Anything V2 ViT-S Metric Depth và module <code>ttc.py</code>.</li>
            <li><strong>Mục tiêu Giai đoạn 3 (Tháng 11/2026)</strong>: Đóng gói mã nguồn theo chuẩn Clean Architecture trong <code>src/adas_baselines/</code>, chạy kiểm thử toàn trình Video Replay TR-11 trên luồng video giao thông thực tế tại Việt Nam và GPU RTX 4060 cục bộ để nghiệm thu $p95 < 33\\text{ ms}$.</li>
            <li><strong>Mục tiêu Giai đoạn 4 (Tháng 12/2026)</strong>: Xây dựng ứng dụng HUD Dashboard trực quan, hoàn tất quyển Luận văn Tốt nghiệp và bảo vệ chính thức trước Hội đồng.</li>
          </ul>
        </div>
      `,

      13: `
<h4>Slide 13: Kế hoạch Bài báo Khoa học (Paper Plan)</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN NÓI (THUYẾT TRÌNH):</div>
          <p>Nhóm định hướng viết bài báo khoa học công bố tại Hội nghị Quốc tế / Tạp chí chuyên ngành uy tín với 3 đóng góp cốt lõi: Khung tích hợp triệt tiêu xung đột gradient, bằng chứng định lượng NMS-free giảm p95 latency, và thuật toán TTC camera đơn kết hợp Edge AI nhúng giá thành tối ưu (&lt; $800).</p>
        </div>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--amber-warn);">🔬 GIẢNG GIẢI CHI TIẾT & CƠ SỞ KỸ THUẬT:</div>
          <ul>
            <li><strong>Tên bài báo dự kiến</strong>: *"A Real-Time End-to-End Vision-Based ADAS: Integrating Lane Detection, NMS-Free Object Tracking, and Monocular Depth for Forward Collision Warning"*.</li>
            <li><strong>Mục tiêu Công bố (Target Publication)</strong>: Các hội nghị/tạp chí quốc tế thuộc danh mục Scopus / Web of Science (như IEEE Access, MDPI Sensors, hoặc các Hội nghị Quốc tế uy tín về Xử lý Tín hiệu & AI).</li>
            <li><strong>Đóng góp Khoa học 1 (Kiến trúc Hướng Hợp đồng)</strong>: Đề xuất giải pháp kiến trúc module hóa <code>IntegratedPipeline</code> với Data Contract <code>FrameRecord v1.0</code> giúp tránh hiện tượng cạnh tranh gradient (Gradient Conflict) cố hữu của các mô hình chia sẻ chung backbone như YOLOPv2, đồng thời loại bỏ rò rỉ VRAM.</li>
            <li><strong>Đóng góp Khoa học 2 (Định lượng NMS-Free trong ADAS Tracking)</strong>: Cung cấp bộ dữ liệu thực nghiệm định lượng đầu tiên chứng minh việc ứng dụng cơ chế NMS-free Dual Label Assignment của YOLOv10 kết hợp ByteTrack giúp triệt tiêu dao động độ trễ đuôi $p95\\text{ Latency} < 16\\text{ ms}$ và duy trì $> 70\\text{ FPS}$ trên tập dữ liệu BDD100K 10 lớp.</li>
            <li><strong>Đóng góp Khoa học 3 (Độ sâu Đơn ảnh & Thuật toán TTC Giá Rẻ)</strong>: Phát triển thuật toán lọc nhiễu vận tốc tiếp cận $v_z$ và tính $TTC$ chống rung lắc dựa trên bản đồ Monocular Metric Depth của Depth Anything V2 cho camera đơn, giúp toàn bộ hệ thống đạt chuẩn an toàn ISO 15623 với tổng chi phí phần cứng biên dưới $\$800$.</li>
            <li><strong>Tài liệu Phân tích Học thuật & Tiềm năng Thương mại</strong>: Xem toàn văn báo cáo phân tích tính mới mẻ khoa học, so sánh đối chứng với các công trình SOTA (YOLOPv2, HybridNets, CLRNet) và hệ thống 11 bài báo quốc tế (CVPR, ECCV, TPAMI, ISO 15623) tại: <a href="PHAN_TICH_TINH_HOC_THUAT_VA_TIEM_NANG_THUONG_MAI_KLTN_ADAS.html" target="_blank" style="color: var(--cyan-neon); text-decoration: underline; font-family: var(--font-mono); font-size: 11.5px; font-weight: 700;">📑 Báo cáo Phân tích Trực quan (.html)</a> | <a href="PHAN_TICH_TINH_HOC_THUAT_VA_TIEM_NANG_THUONG_MAI_KLTN_ADAS.md" target="_blank" style="color: var(--text-muted); text-decoration: underline; font-family: var(--font-mono); font-size: 11px;">[Bản Raw .md]</a>.</li>
          </ul>
        </div>
      `,

      14: `
<h4>Slide 14: Nhận diện Rủi ro & Phương án Xử lý (Mitigation Plan)</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN NÓI (THUYẾT TRÌNH):</div>
          <p>Nhóm chủ động nhận diện 5 rủi ro kỹ thuật lớn (Tràn VRAM, Rò rỉ dữ liệu, Trễ thời gian thực, Nhiễu rung lắc TTC, Thời tiết xấu) và đã chuẩn bị sẵn các giải pháp kỹ thuật cụ thể (BaseAdapter Context Manager, SHA-256 Check, TensorRT FP16, Kalman Filter, Data Augmentation).</p>
        </div>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--amber-warn);">🔬 GIẢNG GIẢI CHI TIẾT & CƠ SỞ KỸ THUẬT:</div>
          <ul>
            <li><strong>Rủi ro 1: Tràn bộ nhớ GPU VRAM khi nạp 3 models song song (Impact: HIGH, Prob: Medium)</strong>:
              <br>• *Nguyên nhân*: Nạp đồng thời 3 mô hình Deep Learning có thể vượt quá dung lượng VRAM 8GB của RTX 4060 hoặc 8GB của Jetson Orin Nano.
              <br>• *Giải pháp*: Chuẩn hóa lớp <code>BaseAdapter</code> bọc Context Manager tự động dọn sạch cache GPU sau mỗi frame; chọn biến thể ViT-S cho Depth và ResNet-18 cho UFLDv2 $\\implies$ Duy trì Peak VRAM $< 2.5\\text{ GB}$.
            </li>
            <li><strong>Rủi ro 2: Rò rỉ dữ liệu giữa tập Train và Validation (Impact: HIGH, Prob: Low)</strong>:
              <br>• *Nguyên nhân*: Ảnh trong tập Val vô tình xuất hiện trong Train làm kết quả đánh giá bị sai lệch/phóng đại ảo.
              <br>• *Giải pháp*: Chạy hàm <code>validate_disjoint_manifests()</code> kiểm tra mã băm SHA-256 trước khi huấn luyện $\\implies$ Chống leak $100\\%$.
            </li>
            <li><strong>Rủi ro 3: Độ trễ toàn trình vượt ngưỡng thời gian thực (Impact: HIGH, Prob: Medium)</strong>:
              <br>• *Nguyên nhân*: Độ trễ cộng dồn 3 nhánh vượt quá $33.3\\text{ ms}$ ($< 30\\text{ FPS}$).
              <br>• *Giải pháp*: Tối ưu hóa nửa độ chính xác FP16; xuất mô hình sang TensorRT Engine chạy trực tiếp trên Tensor Cores; tách luồng tiền xử lý GPU Resizing $\\implies p95 < 33\\text{ ms}$.
            </li>
            <li><strong>Rủi ro 4: Sai số TTC bị giật cục do xe rung lắc (Impact: MEDIUM, Prob: High)</strong>:
              <br>• *Nguyên nhân*: Mặt đường mấp mô khiến camera rung lắc, làm đạo hàm khoảng cách $v_z = \\frac{dZ}{dt}$ bị nhiễu nhảy số liên tục.
              <br>• *Giải pháp*: Tích hợp bộ lọc làm mịn Kalman Filter và Moving Average trong module <code>ttc.py</code> để làm mịn chuỗi tín hiệu $v_z$.
            </li>
            <li><strong>Rủi ro 5: Điều kiện thời tiết bất lợi - Mưa, Sương mù, Đêm (Impact: MEDIUM, Prob: High)</strong>:
              <br>• *Nguyên nhân*: Ánh sáng yếu hoặc gạt mưa che khuất làm giảm độ tin cậy của camera.
              <br>• *Giải pháp*: Bổ sung Data Augmentation thời tiết trong BDD100K/CULane; tích hợp cơ chế ngưỡng tin cậy động thích ứng với ánh sáng (Dynamic Confidence Thresholding).
            </li>
          </ul>
        </div>
      `,

      15: `
<h4>Slide 15: Kết quả & Sản phẩm Bàn giao (Deliverables)</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN NÓI (THUYẾT TRÌNH):</div>
          <p>Sau khi hoàn thành, nhóm cam kết bàn giao đầy đủ 5 nhóm sản phẩm: 3 models đã fine-tuned, Gói thư viện Python <code>adas_baselines</code> chuẩn Clean Architecture, Bộ báo cáo thực nghiệm định lượng, Ứng dụng Real-time HUD Dashboard Demo và Bản thảo Bài báo khoa học.</p>
        </div>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--amber-warn);">🔬 GIẢNG GIẢI CHI TIẾT & CƠ SỞ KỸ THUẬT:</div>
          <ul>
            <li><strong>3 Models Deep Learning Đã Tối Ưu</strong>:
              <br>• <code>yolov10s_best.pt</code> ($15.75\\text{ MB}$): Phát hiện và bám vết 10 lớp giao thông, NMS-free.
              <br>• <code>ufldv2_culane.pth</code> (ResNet-18): Phát hiện vạch làn đường siêu nhanh ($> 120\\text{ FPS}$).
              <br>• <code>depth_anything_v2_vits.pth</code> (ViT-S Metric): Ước lượng bản đồ độ sâu mét và tính thời gian va chạm $TTC$.
            </li>
            <li><strong>Khung Phần mềm Chuẩn <code>src/adas_baselines/</code></strong>:
              <br>• Cấu trúc mã nguồn chuẩn Clean Architecture / SOLID: <code>adapters/</code>, <code>core/</code>, <code>contracts/</code>, <code>evaluation/</code>, <code>visualization/</code>.
              <br>• Bộ Unit Tests đạt $100\\%$ pass rate với PyTest, độc lập và dễ bảo trì.
            </li>
            <li><strong>Bộ Báo cáo Thực nghiệm Định lượng</strong>:
              <br>• Tệp <code>summary.json</code>, <code>frames.jsonl</code>, <code>frames.csv</code> ghi nhận chi tiết độ trễ, FPS, VRAM của từng frame phục vụ nghiệm thu định lượng trước Hội đồng.
            </li>
            <li><strong>Ứng dụng Real-time HUD Dashboard Demo</strong>:
              <br>• Giao diện trực quan viết bằng PyQt / OpenCV hiển thị luồng video camera, vẽ vạch làn neon, hộp nhận diện BBox, ID bám vết, heatmap độ sâu góc nhỏ và bảng tín hiệu cảnh báo va chạm trước FCW 3 màu (Xanh/Vàng/Đỏ).
            </li>
            <li><strong>Tài liệu & Học thuật</strong>:
              <br>• Toàn văn Quyển Luận văn Tốt nghiệp KLTN và Bản thảo Research Paper hoàn chỉnh.
            </li>
          </ul>
        </div>
      `,

      16: `
<h4>Slide 6: Phân hệ Làn đường — Khảo sát Baseline & Luận chứng UFLDv2 (Quân)</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN NÓI (THUYẾT TRÌNH):</div>
          <p>Kính thưa Hội đồng, nhóm xin trình bày chi tiết Phân hệ Làn đường do bạn Quân phụ trách. Trong đề cương và quá trình khảo sát thực nghiệm trên tập CULane:</p>
          <ul>
            <li><strong>Quyết định Lựa chọn</strong>: Nhóm chọn <strong>UFLDv2 ResNet-18</strong> (TPAMI 2022) làm mô hình hạt nhân cho Master Pipeline nhờ tốc độ vượt trội &gt; 150-322 FPS (~4.0ms), VRAM &lt; 250MB, F1 = 76.50%, chỉ chiếm đúng <strong>11% ngân sách thời gian thực (4.0ms / 33.3ms)</strong>.</li>
            <li><strong>Hai Mô hình Đối ứng (Reference Baselines)</strong>:
              <br>• <strong>CLRNet (DLA-34)</strong>: Giữ làm đối ứng SOTA về độ chính xác (F1 = 80.56%) để chứng minh: UFLDv2 tuy thấp hơn ~4% F1 nhưng nhanh gấp 4 lần và nhẹ hơn 3 lần VRAM, là lựa chọn tối ưu cho hệ thống biên.
              <br>• <strong>LaneATT (ResNet-18)</strong>: Giữ làm đối ứng Anchor-based Attention (F1 = 76.68%, trễ 7.1ms) để so sánh trực tiếp cơ chế neo chú ý 2D vs neo hàng ngang.
            </li>
            <li><strong>Các Mô hình Bị Loại</strong>: Canny-Hough (F1 &lt; 40%, thất bại khi chói sáng/bóng râm), SCNN (7.5 FPS / 133ms, nghẽn nặng pipeline do tính tuần tự), RESA (40ms, vượt trần chu kỳ 33.3ms).</li>
          </ul>
        </div>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--amber-warn);">🔬 GIẢNG GIẢI CHI TIẾT & CƠ SỞ KỸ THUẬT (TRẢ LỜI PHẢN BIỆN):</div>
          <ul>
            <li><strong>Bản chất Row-based Anchor Classification</strong>: Rời rạc hóa bài toán phân vùng điểm ảnh thành việc chọn ô cột trên $N_{\text{row}} = 72$ dòng quét ngang ($C \times 72 \times 101$). Tiền đề hình học giúp cắt giảm <strong>90% phép tính</strong> so với segmentation pixel-wise.</li>
            <li><strong>Đánh đổi SOTA CLRNet vs UFLDv2</strong>: CLRNet đạt F1 80.56% nhưng ngốn 1.1GB VRAM và mất 28.5ms; RESA mất 40ms. Nếu phân hệ Lane chiếm 28–40ms thì toàn bộ pipeline đa nhiệm sẽ bị sập dưới 10–15 FPS. UFLDv2 chỉ mất 4.0ms là điều kiện tiên quyết để tích hợp.</li>
            <li><strong>Kế thừa & Cải tiến Thuật toán B-Spline</strong>: Khắc phục nhược điểm nhạy cảm khi cua gấp (&gt; 90°) của UFLDv2 bằng cách tích hợp thuật toán nội suy làm mịn đường cong tham số B-Spline Smoothing, triệt tiêu rung giật vạch qua các frame.</li>
            <li><strong>Chuẩn Hóa Handoff Downstream</strong>: Xuất tọa độ đa tuyến vạch trái/phải đóng gói qua <code>FrameRecord v1.0</code> để phục vụ tính toán cảnh báo lệch làn (LDW Alert) và xác định hành lang di chuyển an toàn (Drivable Corridor).</li>
          </ul>
        </div>
        <div class="notes-section" style="border-top: 1px dashed rgba(56, 189, 248, 0.3); padding-top: 8px; margin-top: 10px;">
          <div class="notes-heading" style="color: var(--blue-accent);">📚 TRA CỨU CHI TIẾT TẠI SUB-PAGE MINH CHỨNG:</div>
          <p style="font-size: 13px; font-family: var(--font-mono); color: #cbd5e1;">Bấm vào badge <code>🔗 Xem bảng đối chứng CULane chi tiết ↗</code> trên Slide 06 hoặc truy cập sub-page <a href="adas_baseline_verification.html#quan-baseline" target="_blank" style="color: var(--cyan-neon);">adas_baseline_verification.html#quan-baseline</a> để đối chiếu bảng số đo 9 kịch bản CULane cùng trích dẫn paper TPAMI 2022.</p>
        </div>
      `,`

      17: `
<h4>Slide 17: Lời Cảm Ơn & Phiên Chất Vấn Q&A</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN NÓI (THUYẾT TRÌNH):</div>
          <p>Nhóm xin chân thành cảm ơn Thầy Nguyễn Trọng Tài, Thầy Lê Phú Nguyên cùng quý Thầy Cô trong Hội đồng Review 1 đã chú ý lắng nghe phần trình bày của nhóm!</p>
          <p>Nhóm KLTN-ADAS FA26AI50 kính mời quý Thầy Cô trong Hội đồng đặt câu hỏi chất vấn và góp ý chuyên môn để nhóm hoàn thiện đồ án xuất sắc hơn trong các giai đoạn tiếp theo.</p>
        </div>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--amber-warn);">🔬 GIẢNG GIẢI CHI TIẾT & CƠ SỞ KỸ THUẬT:</div>
          <ul>
            <li><strong>Tinh thần Tiếp thu Học thuật</strong>: Lắng nghe, ghi chép đầy đủ các nhận xét, đóng góp quý báu của Hội đồng để hoàn thiện định hướng huấn luyện và tối ưu trong Giai đoạn 2 (Tháng 10/2026).</li>
            <li><strong>Cam kết Kỹ thuật</strong>: Mọi số liệu báo cáo thực nghiệm đều dựa trên dữ liệu thật $100\\%$, mã nguồn đã sẵn sàng kiểm thử và tuân thủ nghiêm ngặt tiến độ Học kỳ FA26.</li>
          </ul>
        </div>
      `
    };

    // Engine State
    let currentSlide = 1;
    const totalSlides = 17;

    const slides = document.querySelectorAll('.slide');
    const progressBar = document.getElementById('topProgressBar');
    const currSlideNumEl = document.getElementById('currSlideNum');
    const totalSlideNumEl = document.getElementById('totalSlideNum');
    const notesDrawer = document.getElementById('notesDrawer');
    const notesContent = document.getElementById('notesContent');
    const overviewModal = document.getElementById('overviewModal');
    const overviewGrid = document.getElementById('overviewGrid');

    totalSlideNumEl.textContent = totalSlides.toString().padStart(2, '0');

    // Build Overview Grid Cards
    for (let i = 1; i <= totalSlides; i++) {
      const card = document.createElement('div');
      card.className = `overview-card ${i === 1 ? 'current' : ''}`;
      card.dataset.slide = i;

      const slideEl = document.getElementById(`slide-${i}`);
      const title = slideEl ? slideEl.querySelector('.slide-title').textContent : `Slide ${i}`;

      card.innerHTML = `
        <div class="num">SLIDE ${i.toString().padStart(2, '0')}</div>
        <div class="title">${title}</div>
      `;
      card.addEventListener('click', () => {
        goToSlide(i);
        closeOverview();
      });
      overviewGrid.appendChild(card);
    }

    function renderMathIfAvailable(targetEl) {
      if (window.renderMathInElement && targetEl) {
        renderMathInElement(targetEl, {
          delimiters: [
            { left: '$$', right: '$$', display: true },
            { left: '$', right: '$', display: false }
          ],
          throwOnError: false
        });
        return true;
      }
      return false;
    }

    function updatePresentation() {
      slides.forEach((slide, idx) => {
        const slideNum = idx + 1;
        if (slideNum === currentSlide) {
          slide.classList.add('active');
        } else {
          slide.classList.remove('active');
        }
      });

      // Update progress bar
      const progressPercent = ((currentSlide - 1) / (totalSlides - 1)) * 100;
      progressBar.style.width = `${progressPercent}%`;

      // Update counter
      currSlideNumEl.textContent = currentSlide.toString().padStart(2, '0');

      // Update speaker notes content
      notesContent.innerHTML = speakerNotes[currentSlide] || '<p>Không có notes cho slide này.</p>';

      // Render math only once per slide (lazy on activation) and inside current notes
      const activeSlideEl = slides[currentSlide - 1];
      if (activeSlideEl && !activeSlideEl.dataset.mathRendered) {
        if (renderMathIfAvailable(activeSlideEl)) {
          activeSlideEl.dataset.mathRendered = "true";
        }
      }
      renderMathIfAvailable(notesContent);

      // Update overview active card
      document.querySelectorAll('.overview-card').forEach(card => {
        if (parseInt(card.dataset.slide) === currentSlide) {
          card.classList.add('current');
        } else {
          card.classList.remove('current');
        }
      });
    }

    function nextSlide() {
      if (currentSlide < totalSlides) {
        currentSlide++;
        updatePresentation();
      }
    }

    function prevSlide() {
      if (currentSlide > 1) {
        currentSlide--;
        updatePresentation();
      }
    }

    function goToSlide(num) {
      if (num >= 1 && num <= totalSlides) {
        currentSlide = num;
        updatePresentation();
      }
    }

    function toggleNotes() {
      notesDrawer.classList.toggle('open');
      document.getElementById('btnNotes').classList.toggle('active');
    }

    function toggleOverview() {
      overviewModal.classList.toggle('open');
      document.getElementById('btnOverview').classList.toggle('active');
    }

    function closeOverview() {
      overviewModal.classList.remove('open');
      document.getElementById('btnOverview').classList.remove('active');
    }

    function toggleFullscreen() {
      if (!document.fullscreenElement) {
        document.documentElement.requestFullscreen().catch(err => alert(err.message));
      } else {
        document.exitFullscreen();
      }
    }

    // Event Listeners
    document.getElementById('btnNext').addEventListener('click', nextSlide);
    document.getElementById('btnPrev').addEventListener('click', prevSlide);
    document.getElementById('btnNotes').addEventListener('click', toggleNotes);
    document.getElementById('btnCloseNotes').addEventListener('click', toggleNotes);
    document.getElementById('btnOverview').addEventListener('click', toggleOverview);
    document.getElementById('btnCloseOverview').addEventListener('click', closeOverview);
    document.getElementById('btnFullscreen').addEventListener('click', toggleFullscreen);

    // Keyboard Navigation
    window.addEventListener('keydown', (e) => {
      if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') return;

      if (e.key === 'ArrowRight' || e.key === ' ' || e.key === 'PageDown') {
        e.preventDefault();
        nextSlide();
      } else if (e.key === 'ArrowLeft' || e.key === 'Backspace' || e.key === 'PageUp') {
        e.preventDefault();
        prevSlide();
      } else if (e.key === 'Home') {
        e.preventDefault();
        goToSlide(1);
      } else if (e.key === 'End') {
        e.preventDefault();
        goToSlide(totalSlides);
      } else if (e.key === 'n' || e.key === 'N') {
        e.preventDefault();
        toggleNotes();
      } else if (e.key === 'o' || e.key === 'O') {
        e.preventDefault();
        toggleOverview();
      } else if (e.key === 'f' || e.key === 'F') {
        e.preventDefault();
        toggleFullscreen();
      } else if (e.key === 'Escape') {
        closeOverview();
        notesDrawer.classList.remove('open');
        document.getElementById('btnNotes').classList.remove('active');
      }
    });

    // Touch Swipe Navigation
    let touchStartX = 0;
    let touchEndX = 0;
    window.addEventListener('touchstart', e => { touchStartX = e.changedTouches[0].screenX; }, false);
    window.addEventListener('touchend', e => {
      touchEndX = e.changedTouches[0].screenX;
      if (touchEndX < touchStartX - 60) nextSlide();
      if (touchEndX > touchStartX + 60) prevSlide();
    }, false);

    // Initial Presentation render on load (lazy per-slide Math render to eliminate thermal spikes)
    window.addEventListener('DOMContentLoaded', () => {
      updatePresentation();
      // Retry math render after brief moment if KaTeX script was deferred
      setTimeout(() => {
        const activeSlideEl = slides[currentSlide - 1];
        if (activeSlideEl && !activeSlideEl.dataset.mathRendered) {
          if (renderMathIfAvailable(activeSlideEl)) {
            activeSlideEl.dataset.mathRendered = "true";
          }
        }
        renderMathIfAvailable(notesContent);
      }, 300);
    });
  