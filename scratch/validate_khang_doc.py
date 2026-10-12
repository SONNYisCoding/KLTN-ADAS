import ast
import re
import sys
from pathlib import Path

target = Path(r"e:\KLTN-ADAS\reference_khang\CONG_VIEC_KHANG_DEPTH_TTC.md")
text = target.read_text(encoding="utf-8")
blocks = re.findall(r"```python\n(.*?)\n```", text, re.DOTALL)
print(f"Found {len(blocks)} python code blocks.")

all_ok = True
for i, block in enumerate(blocks, 1):
    # Strip ipython magic like !pip, !git, !wget before parsing AST
    clean_lines = []
    for line in block.split("\n"):
        if line.strip().startswith("!"):
            clean_lines.append("# " + line)
        else:
            clean_lines.append(line)
    clean_code = "\n".join(clean_lines)
    
    try:
        ast.parse(clean_code)
        print(f"Block {i}: AST PARSE SUCCESS (Length: {len(clean_code)} chars)")
    except SyntaxError as e:
        print(f"Block {i}: SYNTAX ERROR at line {e.lineno}: {e.msg}")
        all_ok = False

if all_ok:
    print("ALL CODE BLOCKS IN CONG_VIEC_KHANG_DEPTH_TTC.md PASSED AST VALIDATION!")
else:
    sys.exit(1)
