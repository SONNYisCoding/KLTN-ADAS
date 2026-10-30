# speaker_notes_vn.py
# Speaker Notes dictionary for all 28 slides of Review 2 (Vietnamese)

SPEAKER_NOTES_VN_JS = """
    // Speaker Notes Data Dictionary for all 28 slides (Vietnamese)
    const speakerNotes = {
      1: `
        <h4>Slide 01: Báo Cáo Tiến Độ Review 2 — Trang Bìa</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN THUYẾT TRÌNH:</div>
          <p>Kính thưa quý Thầy Cô trong Hội đồng Đánh giá Khóa luận Tốt nghiệp, hôm nay nhóm FA26AI50 xin báo cáo tiến độ Review 2 đề tài "Hệ thống hỗ trợ lái xe thời gian thực dựa trên thị giác máy tính: nhận diện làn đường, vật thể và cảnh báo va chạm" dưới sự hướng dẫn của Thầy Nguyễn Xuân Huy và Thầy Nguyễn Quốc Trung.</p>
          <p>Tại mốc Review 2, nhóm đã hoàn thiện trọn vẹn chu trình tích hợp đa nhiệm trên 01 camera RGB đơn, đo đạc độ trễ thuần GPU 30.27 ms và cảnh báo va chạm thực tế trên 834 khung hình xe chạy liên tục.</p>
        </div>
      `,

      2: `
        <h4>Slide 02: Cơ Cấu & Phân Công Kỹ Thuật 3 Thành Viên</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN THUYẾT TRÌNH:</div>
          <p>Để đảm bảo tính độc lập học thuật và chiều sâu nghiên cứu, nhóm phân định trách nhiệm rõ ràng:</p>
          <ul>
            <li><strong>Nguyễn Trần Minh Quân (Leader)</strong>: Phân hệ Làn đường (UFLDv2 ResNet-18, CULane) và khung điều phối chung FrameRecord v1.0.</li>
            <li><strong>Nguyễn Minh Triết</strong>: Phân hệ Vật thể & Bám vết (YOLOv10s NMS-free, BDD100K 10 lớp, ByteTrack).</li>
            <li><strong>Đỗ Khang</strong>: Phân hệ Đo độ sâu mét & Cảnh báo va chạm (Depth Anything V2 ViT-S, LiDAR 64 tia, Theil-Sen TTC).</li>
          </ul>
        </div>
      `,

      3: `
        <h4>Slide 03: Bài Toán & Sơ Đồ Luồng AI Pipeline</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN THUYẾT TRÌNH:</div>
          <p>Hệ thống Radar ô tô truyền thống dễ bị phanh gấp ảo (Phantom Braking) do nhầm nắp cống kim loại hoặc khe co giãn mố cầu. Nhóm sử dụng 01 camera RGB đơn tận dụng ngữ nghĩa hình ảnh để loại bỏ phanh ảo, đồng thời bảo đảm trần độ trễ p95 < 33.3 ms trên phần cứng biên chi phí thấp (< $800).</p>
        </div>
      `,

      4: `
        <h4>Slide 04: Câu Hỏi Nghiên Cứu & Khoảng Trống Học Thuật</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN THUYẾT TRÌNH:</div>
          <p>Đề tài giải quyết câu hỏi trung tâm: Làm thế nào để tích hợp đồng thời làn đường, bám vết vật thể và độ sâu mét trên 01 camera RGB đạt tốc độ ≥ 30 FPS?</p>
          <p>Chúng em khắc phục 3 khoảng trống: Task Isolation Gap, Latency Bottleneck Gap của mạng Depth, và Gradient Conflict Gap của mạng chia sẻ backbone.</p>
        </div>
      `,

      5: `
        <h4>Slide 05: Bản Đồ 5 Bộ Dữ Liệu Chuẩn Đối Sánh</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN THUYẾT TRÌNH:</div>
          <p>Nhóm sử dụng 5 bộ dữ liệu chuẩn hóa độc lập: BDD100K 10 lớp cho phát hiện vật thể, CULane cho làn đường, KITTI Tracking (834 frames liên tục đối chuẩn LiDAR 64 tia), CCD cho kiểm thử va chạm cực hạn, và CARLA cho giới hạn lý thuyết.</p>
        </div>
      `,

      6: `
        <h4>Slide 06: Phục Hồi Nhãn 10 Lớp & Làm Sạch BDD100K</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN THUYẾT TRÌNH:</div>
          <p>Nhóm phát hiện và sửa dứt điểm lỗi rớt nhãn bí danh của bộ convert cũ, phục hồi trọn vẹn 755.927 nhãn bao gồm 91.405 người đi bộ, 7.225 xe đạp và 3.002 xe máy, đóng gói niêm phong bộ dữ liệu kltn-adas-merged-data 4.69 GB độc lập 100%.</p>
        </div>
      `,

      7: `
        <h4>Slide 07: Phân Tích Định Lượng Mất Cân Bằng Mẫu BDD100K</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN THUYẾT TRÌNH:</div>
          <p>Khảo sát định lượng chỉ ra tỷ lệ chênh lệch mẫu cực đoan 4.571,8 : 1 giữa ô tô con (713.206 mẫu) và tàu hỏa (156 mẫu). Nếu dùng hàm loss thông thường, các lớp người đi bộ và xe máy sẽ bị triệt tiêu gradient, gây nguy cơ bỏ sót vật cản khi lái xe.</p>
        </div>
      `,

      8: `
        <h4>Slide 08: Giải Pháp Xử Lý Mất Cân Bằng: CSAS & Focal Loss</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN THUYẾT TRÌNH:</div>
          <p>Nhóm áp dụng bộ lấy mẫu CSAS kết hợp Task-Aligned Focal Loss (gamma = 2.0). Giải pháp này giúp nâng Recall nhóm người đi bộ từ 0.321 lên 0.474 (tăng 47.7% hiệu quả bảo vệ) mà không làm suy giảm độ chính xác của lớp ô tô.</p>
        </div>
      `,

      9: `
        <h4>Slide 09: Giao Thức Chống Rò Rỉ Dữ Liệu & Quy Mô KITTI</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN THUYẾT TRÌNH:</div>
          <p>Tập train và val được cắt độc lập tuyệt đối theo mã chuỗi video (0% rò rỉ bối cảnh). Đồng thời, nhóm tuân thủ nghiêm ngặt quy tắc không cắt xén khung hình, duyệt trọn vẹn 100% cả 3 video KITTI (834 khung hình) để bảo toàn quỹ đạo động học.</p>
        </div>
      `,

      10: `
        <h4>Slide 10: Khóa Môi Trường Cloud & Quy Chuẩn Đo GPU</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN THUYẾT TRÌNH:</div>
          <p>Mọi phép đo được thực hiện trên Kaggle GPU Tesla T4 16GB ở trạng thái khóa xung P0. Nhóm sử dụng lệnh torch.cuda.synchronize() trước và sau forward pass để đo độ trễ suy luận AI thuần túy, bóc tách hoàn toàn khỏi thời gian hiển thị giao diện.</p>
        </div>
      `,

      11: `
        <h4>Slide 11: Sàng Lọc Phân Hệ 1: 100 Epochs Đa Thế Hệ YOLO</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN THUYẾT TRÌNH:</div>
          <p>Qua 100 epochs huấn luyện trên BDD100K 10 lớp, YOLOv10s được chọn làm mô hình tối ưu với 30.22% mAP50-95 tại tốc độ 80.8 FPS. Điểm mấu chốt là kiến trúc One-to-One Head giúp loại bỏ hoàn toàn độ trễ khâu NMS (0.0 ms), đáp ứng tiêu chuẩn an toàn ô tô ASIL-D.</p>
        </div>
      `,

      12: `
        <h4>Slide 12: Sàng Lọc Phân Hệ 2: Đo Đạc 9 Kịch Bản CULane</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN THUYẾT TRÌNH:</div>
          <p>Phân hệ làn đường UFLDv2-ResNet18 đạt F1 tổng hợp 74.50% trên tập CULane validation với tốc độ 212.8 FPS (chỉ mất 4.70 ms và 99.6 MB VRAM). Nhờ đó, phân hệ làn đường chỉ chiếm 15% quỹ thời gian, dành trọn GPU cho phân hệ đo độ sâu.</p>
        </div>
      `,

      13: `
        <h4>Slide 13: Sàng Lọc Phân Hệ 3: Monocular Metric Depth</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN THUYẾT TRÌNH:</div>
          <p>Đối chuẩn các mô hình độ sâu cho thấy Metric3D và UniDepth ngốn hơn 2.8 GB VRAM và mất 64-82 ms. Depth Anything V2 Metric ViT-S khóa kích thước 518px (chỉ sinh 407 tokens) đạt sai số AbsRel 0.089 tại tốc độ 15.04 ms với chỉ 86.9 MB VRAM.</p>
        </div>
      `,

      14: `
        <h4>Slide 14: Bảng Gap Analysis: Số Liệu Bài Báo vs Thực Nghiệm</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN THUYẾT TRÌNH:</div>
          <p>Nhóm giải trình minh bạch độ lệch giữa số liệu bài báo và số liệu đo thực tế qua 4 nguyên nhân: Nhiễu cảm biến dashcam thực tế, co kích thước ViT để chống bùng nổ token, bus bộ nhớ GPU thương mại, và quy trình kiểm thử chuỗi thời gian liên tục.</p>
        </div>
      `,

      15: `
        <h4>Slide 15: Kiến Trúc Master Integrated Pipeline Đề Xuất</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN THUYẾT TRÌNH:</div>
          <p>Kiến trúc đề xuất tách rời 3 luồng công nhân độc lập, tích hợp dữ liệu qua đối tượng bất biến FrameRecord contract v1.0. Giải pháp này loại bỏ 100% xung đột gradient của các mạng chia sẻ backbone và giữ mức trần VRAM dưới 2.0 GB.</p>
        </div>
      `,

      16: `
        <h4>Slide 16: Bảng So Sánh Đối Chứng Toàn Hệ Thống</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN THUYẾT TRÌNH:</div>
          <p>So với YOLOPv2 (chỉ nhận diện ô tô và không có độ sâu mét) hay chuỗi ViT nặng (suy giảm dưới 9 FPS), Master Pipeline đạt đầy đủ 10 lớp đối tượng, có chiều sâu mét thực tế, tính toán TTC chính xác và duy trì thông lượng 33.0 FPS.</p>
        </div>
      `,

      17: `
        <h4>Slide 17: Báo Cáo Thất Bại Thực Tế: Phân Hệ Làn Đường</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN THUYẾT TRÌNH:</div>
          <p>Tại chuỗi KITTI 0000 và 0001 đường đô thị không vạch kẻ, mạng UFLDv2 bị bắt nhầm vào vỉa hè và quầy báo, bẻ cong làn 60°. Đây là lỗi kỹ thuật thực tế được nhóm phát hiện trung thực và làm cơ sở cho giải pháp V2.</p>
        </div>
      `,

      18: `
        <h4>Slide 18: Báo Cáo Thất Bại Phân Hệ 1 & Phân Hệ 3</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN THUYẾT TRÌNH:</div>
          <p>Ở Phân hệ 1, chói đèn pha ban đêm làm co hộp BBox gây 73 lần nhảy ID. Ở Phân hệ 3, xe chạy xa dần khiến công thức TTC phân kỳ; nhóm chuẩn hóa thành TTC = null kèm mã NON_CLOSING_OBJECT theo chuẩn ISO 15623.</p>
        </div>
      `,

      19: `
        <h4>Slide 19: Giải Pháp Kỹ Thuật V2 Cho Phân Hệ Làn Đường</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN THUYẾT TRÌNH:</div>
          <p>Giải pháp V2 tích hợp Chế độ Chờ Standby Mode (ISO 17361) tự tắt dự đoán khi độ tin cậy thấp, đồng thời kích hoạt Hành lang Xe Chủ Đô thị 2.20m khóa thẳng theo trục quang camera, triệt tiêu 100% hiện tượng đâm vào vỉa hè.</p>
        </div>
      `,

      20: `
        <h4>Slide 20: Giải Pháp Kỹ Thuật V2 Cho Độ Sâu & TTC</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN THUYẾT TRÌNH:</div>
          <p>Phân hệ 3 ở V2 áp dụng Co ngót thích nghi ROI 20% vỏ kim loại xe loại bỏ nhiễu bóng đường, hiệu chuẩn tuyến tính với LiDAR 64 tia và lọc Kalman CV 1D ràng buộc gia tốc ô tô, hạ sai số TTC từ 2.12s xuống dưới 0.05s.</p>
        </div>
      `,

      21: `
        <h4>Slide 21: Ablation Study 1: Ngưỡng Ghép Nối ByteTrack</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN THUYẾT TRÌNH:</div>
          <p>Nghiên cứu bóc tách TR-10 trên 834 khung hình KITTI khẳng định ngưỡng track_low_thresh = 0.30 là điểm ngọt Pareto tối ưu, giúp giảm số lần nhảy ID xuống mức thấp nhất (73 lần) và nâng chỉ số bám vết IDF1 lên 61.22%.</p>
        </div>
      `,

      22: `
        <h4>Slide 22: Ablation Study 3: Ma Trận 12 Tổ Hợp Đạo Hàm TTC</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN THUYẾT TRÌNH:</div>
          <p>Khảo sát 12 tổ hợp giữa 3 mô hình độ sâu và 4 phương pháp vận tốc chứng minh Theil-Sen Robust đạt sai số vận tốc thấp nhất (0.21 m/s, giảm 19 lần so với sai phân) với thời gian tính toán siêu tốc chỉ 0.049 ms.</p>
        </div>
      `,

      23: `
        <h4>Slide 23: Kiến Trúc Replay Tích Hợp 2 Pha Độc Lập</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN THUYẾT TRÌNH:</div>
          <p>Quy trình Replay tách rời 2 pha: Pha 1 chạy suy luận Deep Learning thuần GPU đo chính xác 30.27 ms (33.0 FPS), Pha 2 đọc metadata vẽ banner HUD bất đồng bộ trên CPU (15.2 ms), đảm bảo số đo GPU không bị méo mó.</p>
        </div>
      `,

      24: `
        <h4>Slide 24: Minh Chứng Tái Hiện Visual Replay KITTI (834f)</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN THUYẾT TRÌNH:</div>
          <p>Nhóm tái hiện trọn vẹn 834 khung hình trên cả 3 chuỗi KITTI. Giao diện buồng lái hiển thị minh bạch dải banner GPU vs CPU, cự ly mét thực tế, vận tốc tiếp cận và thẻ phân cấp cảnh báo va chạm trước FCW 3 mức.</p>
        </div>
      `,

      25: `
        <h4>Slide 25: Lan Truyền Sai Số Toàn Hệ Thống (Error Propagation)</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN THUYẾT TRÌNH:</div>
          <p>Nhóm mô hình hóa chuỗi lan truyền sai số: Nhiễu rung lắc BBox ±2.1 px truyền qua độ sâu ±0.35m được giảm chấn bằng Theil-Sen xuống ±0.21 m/s, khống chế sai số phán quyết an toàn TTC trong giới hạn an toàn ≤ 0.05 giây.</p>
        </div>
      `,

      26: `
        <h4>Slide 26: Đánh Giá Khả Thi: Latency Thuần GPU & VRAM</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN THUYẾT TRÌNH:</div>
          <p>Tổng thời gian suy luận toàn hệ thống trên GPU Tesla T4 là 30.27 ms (tương đương 33.0 FPS), vượt chuẩn thời gian thực ≥ 30 FPS. Bộ nhớ VRAM chiếm dụng chỉ 1.95 GB (12.2%), hoàn toàn sẵn sàng chuyển giao lên Jetson Orin Nano 8GB.</p>
        </div>
      `,

      27: `
        <h4>Slide 27: Bài Báo Springer Nature & Lộ Trình Task 3</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN THUYẾT TRÌNH:</div>
          <p>Nhóm đã hoàn thành bản thảo bài báo chuẩn Springer Nature (sn-article.tex) với trọn bộ 6 hình xuất bản. Lộ trình Task 3 sẽ tập trung lượng tử hóa TensorRT FP16, gắn lên xe ô tô thật và hoàn tất bảo vệ KLTN xuất sắc.</p>
        </div>
      `,

      28: `
        <h4>Slide 28: Lời Cảm Ơn & Phiên Giải Trình Q&A</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN THUYẾT TRÌNH:</div>
          <p>Nhóm FA26AI50 xin chân thành cảm ơn Thầy Nguyễn Trọng Tài, Thầy Lê Phú Nguyên cùng quý Thầy Cô trong Hội đồng Review 2 đã chú ý lắng nghe. Nhóm kính mời quý Thầy Cô đặt câu hỏi chất vấn và đóng góp chuyên môn.</p>
        </div>
      `
    };
"""
