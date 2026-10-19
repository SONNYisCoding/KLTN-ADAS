# Script thay thế Cell 5 trong THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md
import re
from pathlib import Path

target_file = Path(r"e:\KLTN-ADAS\reference_quan\THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md")
content = target_file.read_text(encoding="utf-8")

snippet_file = Path(r"e:\KLTN-ADAS\scratch\cell5_replacement.md")
new_snippet = snippet_file.read_text(encoding="utf-8")

pattern = re.compile(
    r"### 🧩 CELL 5: Xác Thực Multi-seed Top-2.*?### 🧩 CELL 6: Xây Dựng Standalone Lane Network & Tích Hợp Master Pipeline v1\.0",
    re.DOTALL
)

assert pattern.search(content), "Error: Pattern for Cell 5 not found!"
content = pattern.sub(lambda m: new_snippet, content)

target_file.write_text(content, encoding="utf-8")
print(f"SUCCESS: Successfully replaced Cell 5 in {target_file}")
