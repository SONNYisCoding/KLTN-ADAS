import py_compile, re, sys
from pathlib import Path

md_path = Path("reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md")
content = md_path.read_text(encoding="utf-8")

# Read new cell 6 code
new_cell_6 = Path("scratch/test_cell_6_full.py").read_text(encoding="utf-8").strip()

# Target start and end of Cell 6 in markdown
# Cell 6 is inside the 11th python block in the file or between line 2889 and 3346
start_marker = "```python\n# ==============================================================================\n# CELL 6:"
end_marker = 'print("=" * 90)\n```\n\n---\n\n### 🧩 CELL 7:'

# Find start and end
pos_start = content.find(start_marker)
if pos_start == -1:
    print("Could not find start marker!")
    sys.exit(1)

# Find the end of this code block
pos_code_end = content.find("```\n\n---\n\n### 🧩 CELL 7:", pos_start)
if pos_code_end == -1:
    print("Could not find end marker!")
    sys.exit(1)

# Replace the content inside ```python ... ```
old_block = content[pos_start:pos_code_end + 3]
new_block = f"```python\n{new_cell_6}\n```"

updated_content = content[:pos_start] + new_block + content[pos_code_end + 3:]
md_path.write_text(updated_content, encoding="utf-8")
print("Successfully replaced Cell 6 in markdown file!")

# Validate all blocks with py_compile
pattern = r'```python(.*?)```'
blocks = re.findall(pattern, updated_content, re.DOTALL)
print(f"Total python code blocks found: {len(blocks)}")

for i, code in enumerate(blocks, start=1):
    tmp_file = Path(f"scratch/tmp_block_{i}.py")
    tmp_file.write_text(code, encoding="utf-8")
    try:
        py_compile.compile(str(tmp_file), doraise=True)
        print(f"Block {i}: OK")
    except Exception as e:
        print(f"Block {i}: ERROR -> {e}")
        sys.exit(1)
    finally:
        if tmp_file.exists(): tmp_file.unlink()

print("ALL 12 BLOCKS VALIDATED SUCCESSFULLY!")
