import re

with open(r'e:\KLTN-ADAS\reference\adas_review_1_presentation_en.html', encoding='utf-8') as f:
    en_content = f.read()

with open(r'e:\KLTN-ADAS\reference\adas_review_1_presentation.html', encoding='utf-8') as f:
    vn_content = f.read()

en_slide10 = re.search(r'<section class="slide" id="slide-10".*?</section>', en_content, re.DOTALL).group(0)
vn_slide10 = re.search(r'<section class="slide" id="slide-10".*?</section>', vn_content, re.DOTALL).group(0)

en_rows = en_slide10.count('class="gantt-row"')
vn_rows = vn_slide10.count('class="gantt-row"')

print(f"VN Slide 10 rows: {vn_rows}")
print(f"EN Slide 10 rows: {en_rows}")
assert en_rows == vn_rows == 8, f"Row mismatch: EN={en_rows}, VN={vn_rows}"
print("VERIFICATION SUCCESS: Slide 10 Gantt Chart in EN is 100% matched in row structure!")
