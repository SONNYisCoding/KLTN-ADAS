import re, os, sys
sys.stdout.reconfigure(encoding='utf-8')

p_vi = os.path.join(r'e:\KLTN-ADAS', 'reference', 'adas_review_1_presentation.html')
with open(p_vi, 'r', encoding='utf-8') as f:
    text = f.read()

# Let's inspect how slides are marked
lines = text.splitlines()

# Search for slide containers
slide_indices = []
for i, line in enumerate(lines):
    if '<div class="slide' in line:
        slide_indices.append((i, line))

print(f"Total <div class=\"slide...: {len(slide_indices)}")
for idx, line in slide_indices:
    print(f"Line {idx+1}: {line}")
