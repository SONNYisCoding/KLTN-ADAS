import re

with open('e:/KLTN-ADAS/reference/adas_review_2_presentation.html', 'r', encoding='utf-8') as f:
    text = f.read()

ids = re.findall(r'<section class="slide[^"]*" id="([^"]+)"', text)
print('Total IDs found:', len(ids))
print('IDs:', ids)
for i in range(1, 29):
    if f'slide-{i}' not in ids:
        print(f'MISSING: slide-{i}')
