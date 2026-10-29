import re

with open('e:/KLTN-ADAS/reference/adas_review_2_presentation.html', 'r', encoding='utf-8') as f:
    text = f.read()

# Find slides
slides = re.findall(r'<section class="slide[^"]*" id="([^"]+)"', text)
print(f"Total slides found: {len(slides)}")
print("Slide IDs:", slides)

for i in range(1, 29):
    pattern = rf'<section class="slide[^"]*" id="slide-{i}"[\s\S]*?</section>'
    match = re.search(pattern, text)
    if not match:
        print(f"FAILED to find complete section for slide-{i}")
    else:
        title_match = re.search(r'class="slide-title">([^<]+)<', match.group(0))
        if not title_match:
            print(f"MISSING .slide-title in slide-{i}!")
        else:
            print(f"Slide {i} OK: {title_match.group(1).strip()[:40]}")
