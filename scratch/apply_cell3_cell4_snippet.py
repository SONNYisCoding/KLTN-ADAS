# Script áp dụng snippet vào THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md
import re
from pathlib import Path

target_file = Path(r"e:\KLTN-ADAS\reference_quan\THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md")
content = target_file.read_text(encoding="utf-8")

snippet_file = Path(r"e:\KLTN-ADAS\scratch\cell3_cell4_replacement.md")
new_snippet = snippet_file.read_text(encoding="utf-8")

pattern = re.compile(
    r"### 🧩 CELL 3: Screening 5 Lane Baselines trên 9 Kịch Bản CULane \(QU-07, QU-08\).*?### 🧩 CELL 5: Xác Thực Multi-seed Top-2",
    re.DOTALL
)

assert pattern.search(content), "Error: Pattern for Cell 3 and Cell 4 not found!"
content = pattern.sub(new_snippet, content)

target_file.write_text(content, encoding="utf-8")
print(f"SUCCESS: Successfully replaced Cell 3 and Cell 4 in {target_file}")
