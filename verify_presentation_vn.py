import re

with open('e:/KLTN-ADAS/reference/adas_review_2_presentation.html', 'r', encoding='utf-8') as f:
    r2_vn_text = f.read()

with open('e:/KLTN-ADAS/reference/adas_review_1_presentation.html', 'r', encoding='utf-8') as f:
    r1_vn_text = f.read()

with open('e:/KLTN-ADAS/reference/adas_review_2_presentation_en.html', 'r', encoding='utf-8') as f:
    r2_en_text = f.read()

# 1. Check total slides in Vietnamese Review 2
slide_ids = re.findall(r'<section class="slide[^"]*" id="([^"]+)" data-slide="([^"]+)"', r2_vn_text)
print(f"Total slides found in VN HTML: {len(slide_ids)}")
assert len(slide_ids) == 28, f"Expected 28 slides, found {len(slide_ids)}"

for idx, (s_id, d_slide) in enumerate(slide_ids, start=1):
    assert s_id == f"slide-{idx}", f"Slide ID mismatch at {idx}: {s_id}"
    assert d_slide == str(idx), f"data-slide mismatch at {idx}: {d_slide}"
print("All 28 slide IDs and data-slide attributes match perfectly (1 to 28) in Vietnamese deck!")

# 2. Check all buttons in DOM
required_buttons = ['btnPrev', 'btnNext', 'btnOverview', 'btnNotes', 'btnFullscreen', 'btnCloseNotes', 'btnCloseOverview']
for btn in required_buttons:
    assert f'id="{btn}"' in r2_vn_text, f"Missing button: {btn}"
print("All interactive control buttons exist in Vietnamese DOM!")

# 3. Check Slides 1 to 4 verbatim match with Review 1 Vietnamese
r1_lines = r1_vn_text.splitlines(keepends=True)
r2_lines = r2_vn_text.splitlines(keepends=True)

def extract_section(lines, s_id):
    start = None
    end = None
    for i, l in enumerate(lines):
        if f'id="{s_id}"' in l:
            start = i
        elif start is not None and '</section>' in l:
            end = i + 1
            break
    return "".join(lines[start:end])

r1_s1 = extract_section(r1_lines, 'slide-1')
r1_s2 = extract_section(r1_lines, 'slide-2')
r1_s3 = extract_section(r1_lines, 'slide-3')
r1_s4 = extract_section(r1_lines, 'slide-4')
r1_s17 = extract_section(r1_lines, 'slide-17')

r2_s1 = extract_section(r2_lines, 'slide-1')
r2_s2 = extract_section(r2_lines, 'slide-2')
r2_s3 = extract_section(r2_lines, 'slide-3')
r2_s4 = extract_section(r2_lines, 'slide-4')
r2_s28 = extract_section(r2_lines, 'slide-28')

assert r1_s1 == r2_s1, "Slide 1 VN is NOT 100% identical to Review 1 VN!"
assert r1_s2 == r2_s2, "Slide 2 VN is NOT 100% identical to Review 1 VN!"
assert r1_s3 == r2_s3, "Slide 3 VN is NOT 100% identical to Review 1 VN!"
assert r1_s4 == r2_s4, "Slide 4 VN is NOT 100% identical to Review 1 VN!"
print("Vietnamese Slides 1, 2, 3, 4 are 100% VERBATIM character-for-character identical to Review 1 VN!")

# Verify final slide content matches R1 Slide 17
r1_s17_adjusted = r1_s17.replace('id="slide-17" data-slide="17"', 'id="slide-28" data-slide="28"').replace('Slide 17 • Thank You & Q&A', 'Slide 28 • Thank You & Q&A')
assert r1_s17_adjusted == r2_s28, "Slide 28 VN is NOT identical to Review 1 Slide 17 VN!"
print("Vietnamese Slide 28 is 100% VERBATIM character-for-character identical to Review 1 VN Slide 17!")

# 4. Check that all slides 1 to 28 have valid .slide-title
for i in range(1, 29):
    sec = extract_section(r2_lines, f'slide-{i}')
    title_match = re.search(r'class="slide-title">([^<]+)<', sec)
    assert title_match is not None, f"Slide {i} missing slide-title!"
print("All 28 slides contain valid .slide-title elements (No null textContent crash)!")

# 5. Check 1-to-1 slide count and synchronization between EN and VN decks
en_slide_ids = re.findall(r'<section class="slide[^"]*" id="([^"]+)" data-slide="([^"]+)"', r2_en_text)
assert len(en_slide_ids) == len(slide_ids) == 28, "Slide count mismatch between EN and VN!"
print("EN and VN presentations are 100% synchronized with exactly 28 slides each!")

print("ALL VIETNAMESE PRESENTATION CHECKS PASSED 100% SUCCESSFULLY!")
