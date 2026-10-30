# build_full_25_presentation.py
import os, re
from generate_25_slides_all import extract_slides_list
from build_25_slides import (
    build_merged_slide_07_en, build_merged_slide_07_vn,
    build_merged_slide_16_en, build_merged_slide_16_vn,
    build_merged_slide_21_en, build_merged_slide_21_vn,
    renumber_slide
)

def extract_speaker_notes_dict(footer_text):
    """Extract individual slide speaker notes from the JS footer."""
    notes = {}
    pattern = re.compile(r'(\d+):\s*`([\s\S]*?)`,', re.DOTALL)
    for m in pattern.finditer(footer_text):
        idx = int(m.group(1))
        notes[idx] = m.group(2).strip()
    return notes

def generate_speaker_notes_js_en(old_notes):
    new_notes = {}
    for i in range(1, 7):
        new_notes[i] = old_notes.get(i, "")
    
    # Merged 7
    new_notes[7] = f"""
        <h4>Slide 07: Class Imbalance & CSAS Mitigation</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ PRESENTATION SCRIPT:</div>
          <p>Moving to data distribution, we observe an extreme frequency disparity of 4,571.8 to 1 between passenger cars (713,206) and minority classes like train (156) or pedestrian (91,405). To prevent vehicle gradients from starving minority vulnerable road users, we developed the Class x Scale Sampler (CSAS) paired with task-aligned Focal Loss.</p>
          <p>This targeted strategy significantly lifts pedestrian recall from 0.321 to 0.474 (+47.7% gain) and bicycle recall from 0.28 to 0.41, closing critical urban safety blind spots.</p>
        </div>
    """
    
    # 8 to 15 (old 9 to 16)
    mapping = {8: 9, 9: 10, 10: 11, 11: 12, 12: 13, 13: 14, 14: 15, 15: 16}
    for n_idx, o_idx in mapping.items():
        note = old_notes.get(o_idx, "")
        note = re.sub(r'Slide \d+:', f'Slide {n_idx:02d}:', note)
        new_notes[n_idx] = note
    
    # Merged 16 (old 17 & 18)
    new_notes[16] = f"""
        <h4>Slide 16: Comprehensive 3-Track Failure Diagnosis</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ PRESENTATION SCRIPT:</div>
          <p>In accordance with zero-mock academic honesty, we audited empirical failure cases across all 834 KITTI Tracking frames.</p>
          <p>In Subsystem 2 (Lane), unmarked cobblestone streets in KITTI 0000/0001 cause row anchors to falsely hook into sidewalk curb seams and parked cars. In Subsystem 1 (Detection), optical flare blinding causes 73 ID switches across 834 frames. In Subsystem 3 (Depth), receding targets ($v_z \le 0$) cause derivative explosion; we resolve this by enforcing ISO 15623 standardized safety latching with TTC = null.</p>
        </div>
    """
    
    # 17 to 20 (old 19 to 22)
    mapping2 = {17: 19, 18: 20, 19: 21, 20: 22}
    for n_idx, o_idx in mapping2.items():
        note = old_notes.get(o_idx, "")
        note = re.sub(r'Slide \d+:', f'Slide {n_idx:02d}:', note)
        new_notes[n_idx] = note
    
    # Merged 21 (old 23 & 24)
    new_notes[21] = f"""
        <h4>Slide 21: Decoupled Replay & KITTI Cockpit HUD</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ PRESENTATION SCRIPT:</div>
          <p>To measure true deep learning latency without UI distortion, our Replay pipeline decouples execution into two independent phases: Phase 1 executes pure GPU AI perception at locked P0 state (30.27 ms / 33.0 FPS), while Phase 2 asynchronously renders the Cockpit HUD and video output with 15.2 ms CPU overhead.</p>
          <p>We verified full temporal continuity across all 834 continuous frames of KITTI Sequences 0000, 0001, and 0002 with zero benchmark contamination.</p>
        </div>
    """
    
    # 22 to 25 (old 25 to 28)
    mapping3 = {22: 25, 23: 26, 24: 27, 25: 28}
    for n_idx, o_idx in mapping3.items():
        note = old_notes.get(o_idx, "")
        note = re.sub(r'Slide \d+:', f'Slide {n_idx:02d}:', note)
        new_notes[n_idx] = note

    # Build JS string
    js_lines = ["    const speakerNotes = {"]
    for i in range(1, 26):
        js_lines.append(f"      {i}: `\n        {new_notes[i].strip()}\n      `,")
    js_lines.append("    };")
    return "\n".join(js_lines)

def generate_speaker_notes_js_vn(old_notes):
    new_notes = {}
    for i in range(1, 7):
        new_notes[i] = old_notes.get(i, "")
    
    # Merged 7
    new_notes[7] = f"""
        <h4>Slide 07: Định Lượng Mất Cân Bằng Mẫu & Giải Pháp CSAS / Focal Loss</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN THUYẾT MINH:</div>
          <p>Kính thưa Hội đồng, phân tích phân bố dữ liệu BDD100K cho thấy sự chênh lệch tần suất cực đoan lên tới 4.571:1 giữa ô tô con (713.206 mẫu) và các lớp hiếm như tàu hỏa (156 mẫu) hay người đi bộ. Để tránh việc gradient của ô tô triệt tiêu tín hiệu học của người đi bộ, nhóm xây dựng giải pháp Class x Scale Sampler (CSAS) kết hợp hàm tổn thất Focal Loss.</p>
          <p>Giải pháp này giúp nâng vượt bậc độ nhạy Recall của người đi bộ từ 0.321 lên 0.474 (+47.7%) và xe đạp từ 0.28 lên 0.41, triệt tiêu các điểm mù nguy hiểm trong đô thị.</p>
        </div>
    """
    
    # 8 to 15 (old 9 to 16)
    mapping = {8: 9, 9: 10, 10: 11, 11: 12, 12: 13, 13: 14, 14: 15, 15: 16}
    for n_idx, o_idx in mapping.items():
        note = old_notes.get(o_idx, "")
        note = re.sub(r'Slide \d+:', f'Slide {n_idx:02d}:', note)
        new_notes[n_idx] = note
    
    # Merged 16 (old 17 & 18)
    new_notes[16] = f"""
        <h4>Slide 16: Báo Cáo Toàn Diện Ca Thất Bại Trên 3 Phân Hệ</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN THUYẾT MINH:</div>
          <p>Tuân thủ tuyệt đối tính trung thực khoa học, nhóm đã rà soát toàn diện các ca thất bại thực tế trên cả 834 khung hình KITTI Tracking.</p>
          <p>Ở Phân hệ 2 (Làn đường), đường không vạch sơn ở KITTI 0000/0001 khiến điểm neo bắt nhầm vào vỉa hè lát đá và quầy báo. Ở Phân hệ 1 (Phát hiện & Bám vết), đèn pha ban đêm chiếu chói làm nhảy 73 lần ID. Ở Phân hệ 3 (Độ sâu & TTC), xe phía trước chạy xa dần làm nổ công thức tính đạo hàm TTC; nhóm xử lý bằng cơ chế khóa an toàn ISO 15623 gán TTC = null.</p>
        </div>
    """
    
    # 17 to 20 (old 19 to 22)
    mapping2 = {17: 19, 18: 20, 19: 21, 20: 22}
    for n_idx, o_idx in mapping2.items():
        note = old_notes.get(o_idx, "")
        note = re.sub(r'Slide \d+:', f'Slide {n_idx:02d}:', note)
        new_notes[n_idx] = note
    
    # Merged 21 (old 23 & 24)
    new_notes[21] = f"""
        <h4>Slide 21: Kiến Trúc Replay 2 Pha & HUD Buồng Lái (834f)</h4>
        <div class="notes-section">
          <div class="notes-heading" style="color: var(--cyan-neon);">🗣️ KỊCH BẢN THUYẾT MINH:</div>
          <p>Để đo độ trễ suy luận AI thuần GPU mà không bị méo mó bởi giao diện, pipeline Replay tách rời 2 pha độc lập: Pha 1 chạy suy luận AI thuần GPU ở trạng thái P0 đạt 30.27 ms (33.0 FPS), Pha 2 vẽ HUD buồng lái và ghi video bất đồng bộ tốn 15.2 ms CPU.</p>
          <p>Nhóm đã chạy kiểm thử tái hiện thành công toàn bộ 834 khung hình KITTI 0000, 0001, 0002 mà không làm sai lệch số đo GPU.</p>
        </div>
    """
    
    # 22 to 25 (old 25 to 28)
    mapping3 = {22: 25, 23: 26, 24: 27, 25: 28}
    for n_idx, o_idx in mapping3.items():
        note = old_notes.get(o_idx, "")
        note = re.sub(r'Slide \d+:', f'Slide {n_idx:02d}:', note)
        new_notes[n_idx] = note

    # Build JS string
    js_lines = ["    const speakerNotes = {"]
    for i in range(1, 26):
        js_lines.append(f"      {i}: `\n        {new_notes[i].strip()}\n      `,")
    js_lines.append("    };")
    return "\n".join(js_lines)

def build_presentation(lang="en"):
    backup_file = f"reference/adas_review_2_presentation_{lang}_28slides_backup.html" if lang == "en" else "reference/adas_review_2_presentation_28slides_backup.html"
    head_and_nav, old_slides, footer_and_scripts = extract_slides_list(backup_file)
    
    # 1. Update navigation counter to 25
    head_and_nav = re.sub(r'<span id="totalSlideNum">\d+</span>', '<span id="totalSlideNum">25</span>', head_and_nav)
    
    # 2. Build 25 slides list
    slides_25 = []
    # 1 to 6
    for i in range(1, 7):
        slides_25.append(old_slides[i])
    
    # 7: Merged
    if lang == "en":
        slides_25.append(build_merged_slide_07_en())
    else:
        slides_25.append(build_merged_slide_07_vn())
    
    # 8 to 15 (old 9 to 16)
    mapping = {8: 9, 9: 10, 10: 11, 11: 12, 12: 13, 13: 14, 14: 15, 15: 16}
    for n_idx, o_idx in mapping.items():
        slides_25.append(renumber_slide(old_slides[o_idx], n_idx))
    
    # 16: Merged
    if lang == "en":
        slides_25.append(build_merged_slide_16_en())
    else:
        slides_25.append(build_merged_slide_16_vn())
    
    # 17 to 20 (old 19 to 22)
    mapping2 = {17: 19, 18: 20, 19: 21, 20: 22}
    for n_idx, o_idx in mapping2.items():
        slides_25.append(renumber_slide(old_slides[o_idx], n_idx))
    
    # 21: Merged
    if lang == "en":
        slides_25.append(build_merged_slide_21_en())
    else:
        slides_25.append(build_merged_slide_21_vn())
    
    # 22 to 25 (old 25 to 28)
    mapping3 = {22: 25, 23: 26, 24: 27, 25: 28}
    for n_idx, o_idx in mapping3.items():
        slides_25.append(renumber_slide(old_slides[o_idx], n_idx))
    
    # 3. Replace speakerNotes in footer
    old_notes = extract_speaker_notes_dict(footer_and_scripts)
    if lang == "en":
        new_notes_js = generate_speaker_notes_js_en(old_notes)
    else:
        new_notes_js = generate_speaker_notes_js_vn(old_notes)
    
    # Replace speakerNotes definition in footer using lambda to prevent escape errors
    footer_updated = re.sub(
        r'const speakerNotes = \{[\s\S]*?\};',
        lambda _: new_notes_js,
        footer_and_scripts
    )
    footer_updated = re.sub(
        r'const totalSlides = \d+;',
        'const totalSlides = document.querySelectorAll(\'.slide\').length || 25;',
        footer_updated
    )
    footer_updated = footer_updated.replace('all 28 slides', 'all 25 slides').replace('cả 28 slide', 'cả 25 slide')
    
    # Assemble full html
    full_html = head_and_nav + "\n".join(slides_25) + "\n" + footer_updated
    return full_html

if __name__ == '__main__':
    print("Building 25-slide presentations...")
    html_en = build_presentation("en")
    html_vn = build_presentation("vn")
    
    with open("reference/adas_review_2_presentation_en.html", "w", encoding="utf-8") as f:
        f.write(html_en)
    with open("adas_review_2_presentation_en.html", "w", encoding="utf-8") as f:
        f.write(html_en)
        
    with open("reference/adas_review_2_presentation.html", "w", encoding="utf-8") as f:
        f.write(html_vn)
    with open("adas_review_2_presentation.html", "w", encoding="utf-8") as f:
        f.write(html_vn)
        
    print(f"Generated EN: {len(html_en)} bytes")
    print(f"Generated VN: {len(html_vn)} bytes")
