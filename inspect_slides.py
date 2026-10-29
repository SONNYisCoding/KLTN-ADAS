with open('e:/KLTN-ADAS/reference/adas_review_1_presentation_en.html', 'r', encoding='utf-8') as f:
    text = f.read()
    lines = text.splitlines(keepends=True)

for i, l in enumerate(lines):
    if 'id="slide-1"' in l:
        print(f"Slide 1 at line {i+1}")
    elif 'id="slide-2"' in l:
        print(f"Slide 2 at line {i+1}")
    elif 'id="slide-3"' in l:
        print(f"Slide 3 at line {i+1}")
    elif 'id="slide-4"' in l:
        print(f"Slide 4 at line {i+1}")
    elif 'id="slide-5"' in l:
        print(f"Slide 5 at line {i+1}")
    elif 'id="slide-17"' in l:
        print(f"Slide 17 at line {i+1}")
    elif '</main>' in l:
        print(f"</main> at line {i+1}")
