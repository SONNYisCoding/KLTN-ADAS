import ast
from pathlib import Path

content = Path(r"e:\KLTN-ADAS\reference_quan\THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md").read_text(encoding="utf-8")
lines = content.splitlines()

cells = []
in_py = False
cur = []
cur_title = "Unknown"

for line in lines:
    if "### 🧩 CELL" in line:
        cur_title = line.strip()
    if line.strip().startswith("```python"):
        in_py = True
        cur = []
    elif line.strip() == "```" and in_py:
        in_py = False
        cells.append((cur_title, "\n".join(cur)))
    elif in_py:
        cur.append(line)

print(f"Total Python Cells Found: {len(cells)}")
all_valid = True
for title, code in cells:
    try:
        ast.parse(code)
        print(f"  ✓ Valid: {title} ({len(code.splitlines())} lines)")
    except SyntaxError as e:
        print(f"  ✗ SYNTAX ERROR in {title}: {e}")
        all_valid = False

if all_valid:
    print("\n🎉 ALL CELLS HAVE 100% VALID PYTHON SYNTAX!")
