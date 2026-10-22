# Script kiểm tra cú pháp Python trong toàn bộ các Cell của THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md
import ast
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

target_file = Path(r"e:\KLTN-ADAS\reference_quan\THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md")
content = target_file.read_text(encoding="utf-8")

# Tìm tất cả các code block python
pattern = re.compile(r"```python\s*(.*?)\s*```", re.DOTALL)
blocks = pattern.findall(content)

print(f"Tổng số code blocks python tìm thấy: {len(blocks)}")
errors_found = 0

for i, code in enumerate(blocks, 1):
    try:
        ast.parse(code)
        print(f"✅ Block {i}: Cú pháp Python hoàn toàn hợp lệ.")
    except SyntaxError as e:
        print(f"❌ Block {i}: LỖI CÚ PHÁP: {e.msg} tại dòng {e.lineno}: {e.text}")
        errors_found += 1

if errors_found == 0:
    print("🎉 TẤT CẢ CÁC CELL ĐỀU HỢP LỆ VỀ CÚ PHÁP PYTHON!")
else:
    print(f"⚠️ Phát hiện {errors_found} cell có lỗi cú pháp.")
