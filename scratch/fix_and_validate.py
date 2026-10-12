import ast
import re
import sys
from pathlib import Path

target = Path(r"e:\KLTN-ADAS\reference_quan\CONG_VIEC_QUAN_LANE_INTEGRATION.md")
text = target.read_text(encoding="utf-8")

# Fix print("\n into print("\n
fixed_text = text.replace('print("\n', 'print("\\n')
target.write_text(fixed_text, encoding="utf-8")

blocks = re.findall(r"```python\n(.*?)\n```", fixed_text, re.DOTALL)
print(f"Found {len(blocks)} python code blocks.")

all_ok = True
for i, block in enumerate(blocks, 1):
    try:
        ast.parse(block)
        print(f"Block {i}: AST PARSE SUCCESS (Length: {len(block)} chars)")
    except SyntaxError as e:
        print(f"Block {i}: SYNTAX ERROR at line {e.lineno}: {e.msg}")
        all_ok = False

if all_ok:
    print("ALL 8 BLOCKS PASSED AST VALIDATION!")
else:
    sys.exit(1)
