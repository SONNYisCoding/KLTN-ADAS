"""Tool kiem tra cu phap Python cho tat ca cac code cell trong tai lieu Markdown Notebook.

Cach dung:
    python tools/validate_markdown_notebook_cells.py <path_to_markdown> [--cell <cell_id>]

Vi du:
    python tools/validate_markdown_notebook_cells.py reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md
    python tools/validate_markdown_notebook_cells.py reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md --cell 2.1
"""

import ast
import argparse
import sys
from pathlib import Path

# Đảm bảo console trên Windows không bị crash vì emoji cp1252
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def extract_python_cells(md_path: Path):
    with open(md_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    cells = []
    current_header = "Cell Khoi Dau"
    in_python_block = False
    block_start_line = 0
    block_lines = []

    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        if stripped.startswith("### ") or stripped.startswith("## "):
            current_header = stripped

        if stripped.startswith("```python"):
            in_python_block = True
            block_start_line = idx + 1
            block_lines = []
        elif stripped.startswith("```") and in_python_block:
            in_python_block = False
            cells.append({
                "header": current_header,
                "start_line": block_start_line,
                "end_line": idx - 1,
                "code": "".join(block_lines),
                "lines": block_lines,
            })
            block_lines = []
        elif in_python_block:
            block_lines.append(line)

    return cells


def validate_cells(md_path: Path, target_cell: str = None):
    if not md_path.exists():
        print(f"[ERROR] Khong tim thay tep: {md_path}")
        return False

    cells = extract_python_cells(md_path)
    print("=" * 80)
    print(f"[VALIDATE] Kiem tra cu phap cac cell Python trong: {md_path.name}")
    print(f"[INFO] Tong so code blocks tim thay: {len(cells)}")
    print("=" * 80)

    has_error = False
    checked_count = 0

    for i, cell in enumerate(cells, start=1):
        header = cell["header"]
        start_ln = cell["start_line"]
        end_ln = cell["end_line"]

        if target_cell and (target_cell.lower() not in header.lower()):
            continue

        checked_count += 1
        code = cell["code"]

        try:
            ast.parse(code)
            print(f"[{i:02d}] [PASS] Line {start_ln:4d}-{end_ln:4d} | {header}")
        except SyntaxError as e:
            has_error = True
            err_line_in_md = start_ln + (e.lineno - 1) if e.lineno else start_ln
            print(f"\n[{i:02d}] [FAIL] Line {start_ln:4d}-{end_ln:4d} | {header}")
            print(f"     -> Cu phap loi tai dong MD: {err_line_in_md} (Dong {e.lineno} trong cell)")
            print(f"     -> Loai loi: {e.msg}")
            if e.text:
                print(f"     -> Doan code loi: {repr(e.text.strip())}")
            print("-" * 80)

    print("=" * 80)
    if checked_count == 0:
        print(f"[WARN] Khong tim thay cell nao phu hop voi tieu chi: '{target_cell}'")
        return False

    if has_error:
        print("[FAIL] Phat hien loi cu phap! Vui long kiem tra chi tiet ben tren.")
        return False
    else:
        print(f"[SUCCESS] Tat ca {checked_count} cell da duoc kiem tra va 100% HOP LE!")
        return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Kiem tra cu phap Python trong Markdown Notebook")
    parser.add_argument("md_path", type=Path, help="Duong dan den file .md")
    parser.add_argument("--cell", type=str, default=None, help="Loc cell can kiem tra (vi du: 2.1, cell 6)")
    args = parser.parse_args()

    success = validate_cells(args.md_path, args.cell)
    sys.exit(0 if success else 1)
