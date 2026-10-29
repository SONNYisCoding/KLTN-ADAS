with open('e:/KLTN-ADAS/reference/adas_review_1_presentation_en.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines[1300:1655], start=1301):
    if '<!-- ===' in l or '</section>' in l or 'id="slide-' in l:
        print(f'{i}: {l.strip()}')
