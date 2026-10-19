# Script sửa lỗi unescaped newline trong Cell 3 và Cell 4
from pathlib import Path

target_file = Path(r"e:\KLTN-ADAS\reference_quan\THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md")
content = target_file.read_text(encoding="utf-8")

# 1. Sửa lỗi trong Cell 3:
content = content.replace('print("\n" + "=" * 90)', 'print("\\n" + "=" * 90)')
content = content.replace('print("\r\n" + "=" * 90)', 'print("\\n" + "=" * 90)')

# 2. Sửa lỗi trong Cell 4:
content = content.replace('f"{m_name}\n({lat:.2f}ms, {f1:.1f}%)"', 'f"{m_name}\\n({lat:.2f}ms, {f1:.1f}%)"')
content = content.replace('f"{m_name}\r\n({lat:.2f}ms, {f1:.1f}%)"', 'f"{m_name}\\n({lat:.2f}ms, {f1:.1f}%)"')

content = content.replace('f"{m_name} (Paper)\n({lat:.1f}ms, {f1:.1f}%)"', 'f"{m_name} (Paper)\\n({lat:.1f}ms, {f1:.1f}%)"')
content = content.replace('f"{m_name} (Paper)\r\n({lat:.1f}ms, {f1:.1f}%)"', 'f"{m_name} (Paper)\\n({lat:.1f}ms, {f1:.1f}%)"')

target_file.write_text(content, encoding="utf-8")
print("Đã thực hiện thay thế sửa chuỗi!")
