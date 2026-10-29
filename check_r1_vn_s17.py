with open('e:/KLTN-ADAS/reference/adas_review_1_presentation.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'id="slide-17"' in l or 'THANK YOU' in l:
        print(f"R1 VN Slide 17 at line {i+1}: {l.strip()}")
    elif '</main>' in l:
        print(f"R1 VN </main> at line {i+1}: {l.strip()}")
