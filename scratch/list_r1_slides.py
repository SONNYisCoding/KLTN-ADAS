import re, os, sys
sys.stdout.reconfigure(encoding='utf-8')

p_vi = os.path.join(r'e:\KLTN-ADAS', 'reference', 'adas_review_1_presentation.html')
with open(p_vi, 'r', encoding='utf-8') as f:
    text = f.read()

slides = re.findall(r'<section class="slide[^"]*" id="slide-(\d+)"[^>]*>(.*?)</section>', text, re.DOTALL)
print(f"Total sections found: {len(slides)}")

for s_num, s_html in slides:
    t_m = re.search(r'<h2 class="slide-title">(.*?)</h2>', s_html)
    title = t_m.group(1) if t_m else "No Title"
    sub_m = re.search(r'<span class="slide-subtitle">(.*?)</span>', s_html)
    sub = sub_m.group(1) if sub_m else ""
    badge_m = re.search(r'<span class="slide-num-badge">(.*?)</span>', s_html)
    badge = badge_m.group(1) if badge_m else ""
    print(f"Slide {s_num}: [{badge}] {title} | {sub}")
