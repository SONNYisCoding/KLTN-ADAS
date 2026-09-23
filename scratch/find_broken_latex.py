import re

with open(r'e:\KLTN-ADAS\reference\adas_review_1_presentation_en.html', encoding='utf-8') as f:
    text = f.read()

# Check for non-printable characters like \x0c, \x08, \x0b, etc.
for i, line in enumerate(text.splitlines(), 1):
    for char in ['\x0c', '\x08', '\x0b', '\x07', '\x00']:
        if char in line:
            print(f"Line {i} has ascii {ord(char)}: {repr(line)}")
    if 'ext{' in line:
        print(f"Line {i} has ext{{: {repr(line)}")
