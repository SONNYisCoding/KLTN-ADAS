import re, sys, os

sys.stdout.reconfigure(encoding='utf-8')
path = r'e:\KLTN-ADAS\reference\adas_review_1_presentation_en.html'

with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# Find all slides
slide_matches = list(re.finditer(r'<section class=\"slide[^\"]*\"\s+id=\"(slide-\d+)\"\s+data-slide=\"(\d+)\">', content))

print(f"Total slides found: {len(slide_matches)}")

for i, m in enumerate(slide_matches):
    start = m.start()
    end = slide_matches[i+1].start() if i+1 < len(slide_matches) else start + 4000
    chunk = content[start:end]
    
    badge = re.search(r'<span class=\"slide-num-badge\">(.*?)</span>', chunk)
    title = re.search(r'<h[12] class=\"slide-title[^\"]*\">(.*?)</h[12]>', chunk)
    sub = re.search(r'<span class=\"slide-subtitle\">(.*?)</span>', chunk)
    
    b_txt = badge.group(1).strip() if badge else "No Badge"
    t_txt = title.group(1).strip() if title else "No Title"
    s_txt = sub.group(1).strip() if sub else "No Sub"
    
    print(f"Slide {m.group(2)} ({m.group(1)}): {t_txt}")
    print(f"  Badge: {b_txt}")
    print(f"  Sub:   {s_txt}")
