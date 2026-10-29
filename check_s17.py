with open('e:/KLTN-ADAS/reference/adas_review_1_presentation_en.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines[2965:3045], start=2966):
    if '<!-- ===' in l or '</section>' in l or 'id="slide-' in l or '</main>' in l:
        print(f'{i}: {l.strip()}')
