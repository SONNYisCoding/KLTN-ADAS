import json
from pathlib import Path

p = Path(r"e:\KLTN_ADAS_ARTIFACT\canonical_lane_anchors_matrix.json")
with open(p, "r", encoding="utf-8") as f:
    data = json.load(f)

# Reversing so Idx 0 is at hood (y=1.0) and Idx 71 is at horizon (y=0.42)
rev_data = list(reversed(data))

table_lines = []
table_lines.append("| Idx (Capo -> Chân trời) | y_norm | Cao độ y_px (CULane 590) | Làn 0 (Biên trái) | Làn 1 (Chủ trái) | Lane C (Tim xe) | Làn 2 (Chủ phải) | Làn 3 (Biên phải) | Bề rộng W_ego (px) | W_norm (%) |")
table_lines.append("| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")

for new_idx, r in enumerate(rev_data):
    r_norm = r["y_norm"]
    y_px = r["y_px"]
    s0 = f"{r['x0']} px" if r["x0"] is not None else "-"
    s1 = f"{r['x1']} px" if r["x1"] is not None else "-"
    sc = f"{r['xc']} px" if r["xc"] is not None else "-"
    s2 = f"{r['x2']} px" if r["x2"] is not None else "-"
    s3 = f"{r['x3']} px" if r["x3"] is not None else "-"
    sw = f"{r['w_ego_px']} px" if r["w_ego_px"] is not None else "-"
    pct = r["w_norm"] * 100.0 if r["w_norm"] is not None else None
    swn = f"{pct:.2f}%" if pct is not None else "-"
    
    # Representative rows
    if new_idx in [0, 1, 2, 4, 7, 10, 14, 18, 22, 26, 30, 34, 38, 42, 46, 50, 54, 58, 62, 63, 64, 67, 71]:
        note = " (Nắp capo)" if new_idx == 0 else (" (Đỉnh xa nhất phát hiện)" if new_idx == 63 else (" (Chân trời quang học)" if new_idx == 67 else ""))
        table_lines.append(f"| **{new_idx}**{note} | {r_norm:.4f} | {y_px} px | {s0} | {s1} | {sc} | {s2} | {s3} | {sw} | {swn} |")

md_table = "\n".join(table_lines)

with open(r"e:\KLTN-ADAS\scratch\formatted_table.md", "w", encoding="utf-8") as out:
    out.write(md_table)

print("Formatted table written successfully!")
