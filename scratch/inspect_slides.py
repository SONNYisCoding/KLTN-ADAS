import re, os, sys
sys.stdout.reconfigure(encoding='utf-8')

p_vi = os.path.join(r'e:\KLTN-ADAS', 'reference', 'adas_review_1_presentation.html')
with open(p_vi, 'r', encoding='utf-8') as f:
    text = f.read()

# Look for slide in text
for line in text.splitlines():
    if 'slide' in line.lower() and ('<' in line):
        print(line[:120])
        if '<div class="slide' in line or '<section' in line:
            pass
