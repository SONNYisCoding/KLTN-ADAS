
def get_speaker_notes():
    notes = {
        1: "Kính thưa quý Thầy Cô trong Hội đồng Review 2. Hôm nay nhóm xin báo cáo tiến độ và kết quả thực nghiệm Task 2 của Đề tài Hệ thống Hỗ trợ Lái xe Thời gian thực dựa trên Thị giác Máy tính (Mã FA26AI50).",
        2: "Đề tài được tổ chức thành 3 phân hệ kỹ thuật độc lập gắn kết qua hợp đồng dữ liệu bất biến FrameRecord v1.0: Phân hệ 1 chuyên trách Phát hiện và Bám vết vật cản; Phân hệ 2 chuyên trách Nhận diện Làn đường và Cảnh báo lệch làn LDW; Phân hệ 3 chuyên trách Chiều sâu Metric và Cảnh báo va chạm TTC.",
        3: "Xuất phát từ thực trạng tai nạn giao thông và chi phí LiDAR đắt đỏ, mục tiêu cốt lõi của đề tài là xây dựng hệ thống ADAS đa nhiệm toàn trình chỉ sử dụng duy nhất một Camera RGB đơn gắn kính lái, thay thế LiDAR trên các dòng xe thương mại phổ thông.",
        4: "Khoảng trống nghiên cứu then chốt mà nhóm giải quyết là nghịch lý: Pixel Metric không đồng nghĩa với System Metric. Một mô hình Monocular Depth có AbsRel thấp trên pixel không đồng nghĩa với cự ly chính xác tại tâm vật thể, và vi phân cự ly đơn thuần sẽ làm bùng vỡ sai số vận tốc. Nhóm đã xây dựng cầu nối vững chắc từ pixel depth sang khoảng cách metric và TTC.",
        5: "Nhóm đã thiết lập hệ sinh thái dữ liệu đa tác vụ gồm 5 bộ dữ liệu chuẩn quốc tế: BDD100K 10 lớp cho vật cản, CULane cho làn đường, KITTI Tracking cho bám vết và hiệu chuẩn LiDAR, Car Crash Dataset cho stress-test và CARLA Simulator làm oracle baseline.",
        6: "Về kỹ thuật dữ liệu, nhóm đã phát hiện và khắc phục triệt để lỗi mất nhãn lịch sử do thiếu bí danh category aliases, phục hồi thành công 755,927 nhãn cho người đi bộ, xe máy và xe đạp, loại bỏ hoàn toàn rủi ro thiếu nhãn VRU.",
        7: "Dữ liệu BDD100K thể hiện sự mất cân bằng đuôi dài cực đoan: lớp Car có tới 713,206 mẫu trong khi lớp Train chỉ có 156 mẫu, tỷ lệ mất cân bằng đối kháng lên tới 4,571 : 1.",
        8: "Để khắc phục mất cân bằng, nhóm áp dụng bộ lấy mẫu Class x Scale-Aware Sampler kết hợp Focal Loss, tăng tần suất bốc mẫu đối tượng hiếm lên 1.8 đến 2.5 lần, giúp Recall lớp hiếm tăng từ 0.32 lên 0.47 mà không làm giảm độ chính xác của lớp Car.",
        9: "Nhóm tuân thủ nghiêm ngặt giao thức chống rò rỉ dữ liệu: phân chia train/val trước khi augmentation. Đối với tập KITTI, giai đoạn 1 nhóm chạy trên 834 frames (3 sequences đại diện) để xác thực tính ổn định pipeline trước khi mở rộng toàn bộ 21 sequences ở Task 3.",
        10: "Toàn bộ thực nghiệm được niêm phong 100% trên Kaggle Cloud GPU gồm 2 x NVIDIA Tesla T4 16GB. Độ trễ suy luận được đo thuần trên GPU bằng lệnh torch.cuda.synchronize(), tuyệt đối không lẫn độ trễ CPU.",
        11: "Trong sàng lọc Phân hệ 1 qua 100 epochs, YOLOv10s là lựa chọn tối ưu vượt bậc nhờ cơ chế Dual Label Assignments loại bỏ hoàn toàn NMS (0.00 ms), đạt 53.52% mAP50, 30.22% mAP50-95 và thông lượng 80.8 FPS.",
        12: "Ở Phân hệ 2, UFLDv2-ResNet18 đạt F1 tổng hợp 74.50% trên 9 kịch bản CULane với tốc độ suy luận cực nhanh 4.70 ms (212.8 FPS), nhanh gấp 2.26 lần CLRNet và 8.94 lần SCNN.",
        13: "Ở Phân hệ 3, Depth Anything V2 Metric Small khống chế kích thước 518px chỉ tiêu tốn 15.04 ms và 86.9 MB VRAM, tiết kiệm bộ nhớ gấp 30 lần so với UniDepth (2.8 GB) và Metric3D (3.5 GB).",
        14: "Bảng Gap Analysis giải trình 4 nguyên nhân khoa học gây chênh lệch giữa số liệu bài báo gốc và đo thực tế trên GPU: do Domain gap ảnh giao thông, sự khác biệt phần cứng T4 vs A100, độ sâu backbone ResNet-18 và môi trường triển khai PyTorch thuần.",
        15: "Kiến trúc Master Integrated Pipeline đề xuất tích hợp 3 phân hệ chuyên biệt thông qua hợp đồng dữ liệu bất biến FrameRecord v1.0, đạt tổng độ trễ suy luận AI thuần là 30.27 ms (33.00 FPS) với Peak VRAM chỉ 1.95 GB.",
        16: "So sánh trực diện toàn hệ thống chứng minh Master Pipeline là kiến trúc duy nhất vừa đạt chuẩn thời gian thực trên 30 FPS, vừa trích xuất được khoảng cách vật lý mét và cảnh báo va chạm FCW theo ISO 15623.",
        17: "Báo cáo chẩn đoán thất bại chỉ ra hiện tượng bung vỡ cấu trúc của mô hình làn đường khi chạy trên đường đô thị không vạch kẻ (KITTI 0000, 0001), khiến mô hình bắt nhầm vào vỉa hè và kéo lệch hành lang xe chủ.",
        18: "Ở Phân hệ 1 và 3, hiện tượng nhảy ID xảy ra khi chói đèn do ngưỡng track_low_thresh quá thấp (0.10), và phép tính vi phân cự ly đơn thuần khuếch đại sai số vận tốc lên tới 3.97 m/s.",
        19: "Giải pháp V2 cho Phân hệ Làn là cơ chế phòng vệ Unmarked Urban Corridor Fallback theo ISO 17361: khi độ tin cậy dưới 0.40 hoặc độ rộng làn bất thường, hệ thống tự động khóa hành lang an toàn 2.20 mét thẳng tâm camera xe chủ.",
        20: "Giải pháp V2 cho Chiều sâu & TTC gồm 3 trụ cột: Co ngót thích nghi ROI 20% thân vỏ kim loại, Hiệu chuẩn tuyến tính OLS đối chuẩn 4,294 cặp điểm LiDAR 64 tia, và Bộ lọc Kalman CV 1D ràng buộc gia tốc ô tô dưới 6.0 m/s^2.",
        21: "Ablation study trên ByteTrack khẳng định việc nâng ngưỡng track_low_thresh lên 0.30 giúp giảm 27.7% số lần nhảy ID (từ 101 xuống 73) và tối ưu IDF1 lên 61.22% ở tốc độ 81.8 FPS.",
        22: "Ma trận thực nghiệm 12 tổ hợp TTC chứng minh Theil-Sen Robust đạt sai số vận tốc nhỏ nhất (0.21 m/s), vượt trội hoàn toàn so với Sai phân hữu hạn (3.97 m/s) với chi phí CPU chỉ 0.049 ms.",
        23: "Kiến trúc Replay bóc tách 2 pha độc lập: Pha 1 AI GPU thuần chạy liên tục đo trễ khách quan xuất JSONL; Pha 2 CPU Async Render vẽ giao diện HUD không làm méo mó bộ đếm thời gian GPU.",
        24: "Minh chứng tái hiện Replay trên toàn bộ 834 khung hình của 3 chuỗi KITTI (0000, 0001, 0002) với dải banner bóc tách minh bạch AI Latency 30.27 ms (33.0 FPS) và Render Latency 15.2 ms.",
        25: "Phân tích lan truyền sai số toàn hệ thống chứng minh dù sai số pixel đầu vào dao động 1 đến 3 pixel, chuỗi lọc Adaptive Inset, OLS LiDAR và Theil-Sen đã dập tắt sai số, đưa sai số TTC về mức 0.05 s.",
        26: "Đánh giá khả thi phần cứng xác nhận tổng độ trễ 30.27 ms thỏa mãn chuẩn trên 30 FPS, và tổng VRAM 1.95 GB chỉ chiếm 12.2% GPU T4, hoàn toàn tương thích với máy tính nhúng NVIDIA Jetson 8GB.",
        27: "Nhóm đã hoàn thiện bản thảo bài báo khoa học sn-article.tex theo chuẩn Springer Nature (7 chương, 6 bảng số liệu thật, 20 citations) và xác lập lộ trình Task 3 thử nghiệm trên phần cứng nhúng trên ô tô.",
        28: "Tổng kết lại, đề tài đã giải quyết trọn vẹn 3 mục tiêu nghiên cứu lớn của Task 2 với số liệu thực nghiệm trung thực 100%. Nhóm xin trân trọng cảm ơn và sẵn sàng lắng nghe ý kiến đóng góp từ Hội đồng."
    }
    return notes

def get_html_script(speaker_notes):
    notes_json = "{\n"
    for k, v in speaker_notes.items():
        notes_json += f'      {k}: `{v}`,\n'
    notes_json += "    };"

    return f'''
  </main>

  <!-- Speaker Notes Drawer -->
  <div id="notesDrawer">
    <div class="notes-header">
      <span style="font-family: var(--font-mono); font-size: 13px; font-weight: 700; color: var(--cyan-neon);">
        📝 SPEAKER NOTES & THUYẾT TRÌNH (BÁM SÁT SLIDE)
      </span>
      <button class="btn-hud" id="btnCloseNotes">Đóng (N)</button>
    </div>
    <div class="notes-content" id="notesContent"></div>
  </div>

  <!-- Overview Grid Modal -->
  <div id="overviewModal">
    <div class="overview-header">
      <h2 style="font-family: var(--font-heading); font-size: 20px; color: #ffffff;">
        ⊞ DANH SÁCH TOÀN BỘ 28 SLIDES BÁO CÁO REVIEW 2
      </h2>
      <button class="btn-hud" id="btnCloseOverview">Đóng (ESC / O)</button>
    </div>
    <div class="overview-grid" id="overviewGrid"></div>
  </div>

  <script>
    // Speaker Notes Data Dictionary for all 28 slides
    const speakerNotes = {notes_json}

    let currentSlide = 1;
    const totalSlides = 28;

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
    for (let i = 1; i <= totalSlides; i++) {{
      const card = document.createElement('div');
      card.className = `overview-card ${{i === 1 ? 'current' : ''}}`;
      card.dataset.slide = i;

      const slideEl = document.getElementById(`slide-${{i}}`);
      const title = slideEl ? slideEl.querySelector('.slide-title').textContent : `Slide ${{i}}`;
      const badge = slideEl && slideEl.querySelector('.slide-num-badge') ? slideEl.querySelector('.slide-num-badge').textContent : `Slide ${{i}}`;

      card.innerHTML = `
        <div class="num">${{badge}}</div>
        <div class="title">${{title}}</div>
      `;
      card.addEventListener('click', () => {{
        goToSlide(i);
        closeOverview();
      }});
      overviewGrid.appendChild(card);
    }}

    function updatePresentation() {{
      slides.forEach((slide, idx) => {{
        const slideNum = idx + 1;
        if (slideNum === currentSlide) {{
          slide.classList.add('active');
        }} else {{
          slide.classList.remove('active');
        }}
      }});

      // Update progress bar
      const progressPercent = ((currentSlide - 1) / (totalSlides - 1)) * 100;
      progressBar.style.width = `${{progressPercent}}%`;

      // Update HUD counter
      currSlideNumEl.textContent = currentSlide.toString().padStart(2, '0');

      // Update speaker notes
      notesContent.innerHTML = speakerNotes[currentSlide] || '<p><em>Chưa có ghi chú cho slide này.</em></p>';

      // Update overview active card
      document.querySelectorAll('.overview-card').forEach(card => {{
        if (parseInt(card.dataset.slide, 10) === currentSlide) {{
          card.classList.add('current');
        }} else {{
          card.classList.remove('current');
        }}
      }});
    }}

    function goToSlide(slideNum) {{
      if (slideNum >= 1 && slideNum <= totalSlides) {{
        currentSlide = slideNum;
        updatePresentation();
      }}
    }}

    function nextSlide() {{
      if (currentSlide < totalSlides) {{
        currentSlide++;
        updatePresentation();
      }}
    }}

    function prevSlide() {{
      if (currentSlide > 1) {{
        currentSlide--;
        updatePresentation();
      }}
    }}

    function toggleNotes() {{
      notesDrawer.classList.toggle('active');
    }}

    function toggleOverview() {{
      overviewModal.classList.toggle('active');
    }}

    function closeOverview() {{
      overviewModal.classList.remove('active');
    }}

    function toggleFullscreen() {{
      if (!document.fullscreenElement) {{
        document.documentElement.requestFullscreen().catch(err => {{
          console.warn(`Error attempting to enable fullscreen: ${{err.message}}`);
        }});
      }} else {{
        if (document.exitFullscreen) {{
          document.exitFullscreen();
        }}
      }}
    }}

    // Event Listeners for HUD Controls
    document.getElementById('btnPrev').addEventListener('click', prevSlide);
    document.getElementById('btnNext').addEventListener('click', nextSlide);
    document.getElementById('btnNotes').addEventListener('click', toggleNotes);
    document.getElementById('btnCloseNotes').addEventListener('click', toggleNotes);
    document.getElementById('btnOverview').addEventListener('click', toggleOverview);
    document.getElementById('btnCloseOverview').addEventListener('click', closeOverview);
    document.getElementById('btnFullscreen').addEventListener('click', toggleFullscreen);

    // Keyboard Shortcuts
    document.addEventListener('keydown', (e) => {{
      if (overviewModal.classList.contains('active')) {{
        if (e.key === 'Escape' || e.key.toLowerCase() === 'o') {{
          closeOverview();
        }}
        return;
      }}

      switch (e.key) {{
        case 'ArrowRight':
        case ' ':
          e.preventDefault();
          nextSlide();
          break;
        case 'ArrowLeft':
        case 'Backspace':
          e.preventDefault();
          prevSlide();
          break;
        case 'n':
        case 'N':
          e.preventDefault();
          toggleNotes();
          break;
        case 'o':
        case 'O':
          e.preventDefault();
          toggleOverview();
          break;
        case 'f':
        case 'F':
          e.preventDefault();
          toggleFullscreen();
          break;
        case 'Home':
          e.preventDefault();
          goToSlide(1);
          break;
        case 'End':
          e.preventDefault();
          goToSlide(totalSlides);
          break;
      }}
    }});

    // Initialize presentation state
    updatePresentation();
  </script>
</body>

</html>
'''

def main():
    from build_review_2_presentation import get_html_head
    
    head = get_html_head()
    p1 = get_slides_part1()
    p2 = get_slides_part2()
    p3 = get_slides_part3()
    p4 = get_slides_part4()
    
    all_slides = p1 + p2 + p3 + p4
    print(f"Total slides compiled: {len(all_slides)}")
    assert len(all_slides) == 28, f"Expected 28 slides, got {len(all_slides)}"
    
    notes = get_speaker_notes()
    script = get_html_script(notes)
    
    full_html = head + '\n'.join(all_slides) + script
    
    out_paths = [
        r'e:\KLTN-ADAS\reference\adas_review_2_presentation.html',
        r'e:\KLTN-ADAS\adas_review_2_presentation.html'
    ]
    
    for op in out_paths:
        with open(op, 'w', encoding='utf-8') as f:
            f.write(full_html)
        print(f"Successfully wrote {op} ({len(full_html)} chars, {os.path.getsize(op)} bytes)")

if __name__ == '__main__':
    main()
