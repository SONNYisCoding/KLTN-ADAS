import re, sys

sys.stdout.reconfigure(encoding='utf-8')
path = r'e:\KLTN-ADAS\reference\adas_review_1_presentation_en.html'

with open(path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

content = ''.join(lines)

slide_indices = []
for idx, line in enumerate(lines):
    m = re.search(r'<section class=\"slide[^\"]*\"\s+id=\"(slide-\d+)\"', line)
    if m:
        slide_indices.append((m.group(1), idx))

for i, (sid, lidx) in enumerate(slide_indices):
    end_lidx = slide_indices[i+1][1] if i+1 < len(slide_indices) else lidx + 180
    chunk = ''.join(lines[lidx:end_lidx])
    
    # Strip HTML tags for clean text preview
    clean = re.sub(r'<[^>]+>', ' ', chunk)
    clean = re.sub(r'\s+', ' ', clean).strip()
    print(f"=== {sid} (Lines {lidx+1} to {end_lidx}) ===")
    print(clean[:350] + '...\n')
