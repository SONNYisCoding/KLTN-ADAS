import re
import sys

sys.stdout.reconfigure(encoding='utf-8')

with open(r'e:\KLTN-ADAS\reference\adas_review_1_presentation.html', encoding='utf-8') as f:
    vn_text = f.read()

with open(r'e:\KLTN-ADAS\reference\adas_review_1_presentation_en.html', encoding='utf-8') as f:
    en_text = f.read()

# Only check slide body (before speaker-notes-data)
vn_body = vn_text.split('<div id="speaker-notes-data"')[0]
en_body = en_text.split('<div id="speaker-notes-data"')[0]

print("=== EN math blocks that contain 'ext{' or broken chars ===")
for i, line in enumerate(en_body.splitlines(), 1):
    if any(c in line for c in ['\x0c', '\x08', '\x0b', '\x07', 'ext{', 'rac{']):
        print(f"Line {i}: {repr(line)}")
