import ast
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
target = Path(r"e:\KLTN-ADAS\reference_quan\CONG_VIEC_QUAN_LANE_INTEGRATION.md")
text = target.read_text(encoding="utf-8")
blocks = re.findall(r"```python\n(.*?)\n```", text, re.DOTALL)

for i in [6, 7]:
    lines = blocks[i].split("\n")
    print(f"=== BLOCK {i+1} LINES 20 to 45 ===")
    for ln in range(20, min(len(lines), 45)):
        print(f"{ln+1}: {repr(lines[ln])}")
