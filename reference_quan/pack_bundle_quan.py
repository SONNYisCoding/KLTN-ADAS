import os
import sys
from pathlib import Path

def pack_quan_bundle():
    script_dir = Path(__file__).parent.resolve()
    project_root = script_dir.parent
    source_dir = project_root / "Phân chia" / "Quân"
    output_bundle = script_dir / "FULL_SOURCE_BUNDLE_QUAN.md"

    if not source_dir.exists():
        raise FileNotFoundError(f"Source directory not found: {source_dir}")

    files_to_pack = []
    for root, dirs, files in os.walk(source_dir):
        # Exclude hidden directories, bytecode, pytest cache, etc.
        dirs[:] = [d for d in dirs if not d.startswith('.') and d != '__pycache__' and d != 'artifacts']
        for file in files:
            if file.startswith('.'):
                continue
            full_path = Path(root) / file
            rel_path = full_path.relative_to(source_dir)
            files_to_pack.append((full_path, rel_path))

    files_to_pack.sort(key=lambda x: str(x[1]))

    header = f"""# FULL SOURCE BUNDLE - QUÂN (TRACK 2: LANE DETECTION & MASTER PIPELINE INTEGRATION ARCHITECTURE)

> **Cảnh báo**: Tệp này chứa toàn bộ mã nguồn ({len(files_to_pack)} tệp) thuộc nhánh phát triển của Quân (`Phân chia/Quân`).
> Tệp này được tạo tự động bởi script `pack_bundle_quan.py`.
> Dùng Notebook Cell 2 trong `CONG_VIEC_QUAN_LANE_INTEGRATION.md` để tự động bung tệp này ra môi trường Kaggle Notebook.

---

"""

    with open(output_bundle, 'w', encoding='utf-8') as f_out:
        f_out.write(header)
        for full_path, rel_path in files_to_pack:
            rel_str = str(rel_path).replace('\\', '/')
            f_out.write(f"## FILE: {rel_str}\n\n")
            f_out.write("```python\n")
            try:
                with open(full_path, 'r', encoding='utf-8') as f_in:
                    f_out.write(f_in.read())
            except Exception:
                with open(full_path, 'r', encoding='latin-1') as f_in:
                    f_out.write(f_in.read())
            f_out.write("\n```\n\n---\n\n")

    print(f"DONE. Total packed for Quan: {len(files_to_pack)} files into {output_bundle.name}")

if __name__ == "__main__":
    pack_quan_bundle()
