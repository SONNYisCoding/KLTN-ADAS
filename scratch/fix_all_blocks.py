import ast
import re
import sys
from pathlib import Path

target = Path(r"e:\KLTN-ADAS\reference_quan\CONG_VIEC_QUAN_LANE_INTEGRATION.md")
text = target.read_text(encoding="utf-8")

# Fix the broken newlines in string literals
text = text.replace('print(f"\n--- Đang xử lý', 'print(f"\\n--- Đang xử lý')
text = text.replace('f.write(json.dumps(rec, ensure_ascii=False) + "\n")', 'f.write(json.dumps(rec, ensure_ascii=False) + "\\n")')
text = text.replace('print(f"\n[CELL 8 SUCCESS]', 'print(f"\\n[CELL 8 SUCCESS]')

target.write_text(text, encoding="utf-8")

# Validate all blocks
blocks = re.findall(r"```python\n(.*?)\n```", text, re.DOTALL)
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
    print("ALL 8 CODE BLOCKS IN CONG_VIEC_QUAN_LANE_INTEGRATION.md PASSED AST VALIDATION!")
else:
    sys.exit(1)
