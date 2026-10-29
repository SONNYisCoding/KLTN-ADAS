import re, os, sys
sys.stdout.reconfigure(encoding='utf-8')

p_vi = os.path.join(r'e:\KLTN-ADAS', 'reference', 'adas_review_1_presentation.html')
with open(p_vi, 'r', encoding='utf-8') as f:
    text = f.read()

# Extract script at the bottom
script_m = re.search(r'<script>(.*?)</script>', text, re.DOTALL)
if script_m:
    script = script_m.group(1)
    print("Script length:", len(script))
    lines = script.splitlines()
    print("Script total lines:", len(lines))
    # print the navigation logic (after speakerNotes)
    for i, line in enumerate(lines):
        if 'const totalSlides' in line or 'let currentSlide' in line or 'function showSlide' in line:
            print('\n'.join(lines[i:i+60]))
            break
