import json
import sys

sys.stdout.reconfigure(encoding='utf-8')

with open(r'e:/KLTN_ADAS_ARTIFACT/kltn-lane-detection.ipynb', 'r', encoding='utf-8') as f:
    nb = json.load(f)

cell8_src = ''.join(nb['cells'][8].get('source', []))
lines = cell8_src.split('\n')
for idx in range(180, 250):
    if idx < len(lines):
        print(f"{idx}: {lines[idx]}")
