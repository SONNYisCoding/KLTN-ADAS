import json
from pathlib import Path

nb_path = Path(r"e:\KLTN_ADAS_ARTIFACT\kltn-lane-detection.ipynb")
with open(nb_path, "r", encoding="utf-8") as f:
    nb = json.load(f)

code_cells = [c for c in nb["cells"] if c["cell_type"] == "code"]

scratch_dir = Path(r"e:\KLTN-ADAS\scratch")

for i, c in enumerate(code_cells):
    src = "".join(c["source"])
    first_lines = src.split("\n")[:5]
    cell_tag = f"cell_{i}"
    for l in first_lines:
        if "CELL" in l:
            cell_tag = l.strip().replace("=", "").replace("#", "").strip()
            break
    # Save each cell code
    out_file = scratch_dir / f"orig_cell_{i}.py"
    with open(out_file, "w", encoding="utf-8") as out_f:
        out_f.write(src)
    print(f"Saved cell {i} ({len(src)} chars) to orig_cell_{i}.py")

print("Done dumping all cells!")
