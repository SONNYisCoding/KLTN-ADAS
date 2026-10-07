import re

with open('e:/KLTN-ADAS/reference/adas_review_1_presentation.html', 'r', encoding='utf-8') as f:
    text = f.read()

matches = re.findall(r'<section class="slide"[^>]*id="([^"]+)"[^>]*data-slide="([^"]+)"', text)
print(f"Total slides found in HTML: {len(matches)}")
for m in matches:
    print(m)

# Also check speakerNotes keys
notes_matches = re.findall(r'(\d+):\s*`\s*<h4>([^<]+)</h4>', text)
print(f"\nSpeaker notes count: {len(notes_matches)}")
for n in notes_matches:
    print(n)
