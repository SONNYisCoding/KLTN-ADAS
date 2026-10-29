import re

with open('e:/KLTN-ADAS/reference/adas_review_2_presentation_en.html', 'r', encoding='utf-8') as f:
    r2_text = f.read()

with open('e:/KLTN-ADAS/reference/adas_review_1_presentation_en.html', 'r', encoding='utf-8') as f:
    r1_text = f.read()

# 1. Count slide elements
slide_ids = re.findall(r'<section class="slide[^"]*" id="([^"]+)" data-slide="([^"]+)"', r2_text)
print(f"Total slides found in HTML: {len(slide_ids)}")
assert len(slide_ids) == 28, f"Expected 28 slides, found {len(slide_ids)}"

for idx, (s_id, d_slide) in enumerate(slide_ids, start=1):
    assert s_id == f"slide-{idx}", f"Slide ID mismatch at {idx}: {s_id}"
    assert d_slide == str(idx), f"data-slide mismatch at {idx}: {d_slide}"
print("All 28 slide IDs and data-slide attributes match perfectly (1 to 28)!")

# 2. Check Slides 1 to 4 verbatim match with R1
r1_lines = r1_text.splitlines(keepends=True)
r2_lines = r2_text.splitlines(keepends=True)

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

assert r1_s1 == r2_s1, "Slide 1 is NOT 100% identical to Review 1!"
assert r1_s2 == r2_s2, "Slide 2 is NOT 100% identical to Review 1!"
assert r1_s3 == r2_s3, "Slide 3 is NOT 100% identical to Review 1!"
assert r1_s4 == r2_s4, "Slide 4 is NOT 100% identical to Review 1!"
print("Slides 1, 2, 3, 4 are 100% VERBATIM character-for-character identical to Review 1!")

# Verify final slide content matches R1 Slide 17 (except for id/data-slide/title tag 17->28)
r1_s17_adjusted = r1_s17.replace('id="slide-17" data-slide="17"', 'id="slide-28" data-slide="28"').replace('Slide 17 • Thank You & Q&A', 'Slide 28 • Thank You & Q&A')
assert r1_s17_adjusted == r2_s28, "Slide 28 is NOT identical to Review 1 Slide 17!"
print("Slide 28 is 100% VERBATIM character-for-character identical to Review 1 Slide 17 (with updated slide number 28)!")

print("ALL 5 MANDATORY VERBATIM SLIDES AND 28 TOTAL SLIDES VERIFIED 100% SUCCESSFULLY!")
