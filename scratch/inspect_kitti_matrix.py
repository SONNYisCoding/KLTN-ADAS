import json
from pathlib import Path

json_path = Path(r"e:\KLTN_ADAS_ARTIFACT\kitti_canonical_anchor_matrix.json")
with open(json_path, "r", encoding="utf-8") as f:
    data = json.load(f)

matrix = data["anchor_matrix"]
lines = []
lines.append(f"Total rows in matrix: {len(matrix)}")
lines.append(f"Sample image: {data.get('sample_image')}")
lines.append(f"Checkpoint: {data.get('checkpoint')}")

rows_with_any_p = [r for r in matrix if any(r.get(f"p{i}", 0) > 0.05 for i in range(4))]
lines.append(f"Rows with any prob > 0.05: {len(rows_with_any_p)}")

for r in matrix:
    p_max = max(r.get(f"p{i}", 0) for i in range(4))
    lines.append(f"Row {r['idx']:>2} (y_norm={r['y_norm']:.4f}, y_px={r['y_px_kitti']}): "
                 f"x0={r['x0']}, x1={r['x1']}, xc={r['xc']}, x2={r['x2']}, x3={r['x3']} | "
                 f"W_ego={r['W_ego']} | p=[{r['p0']}, {r['p1']}, {r['p2']}, {r['p3']}] | {r['status']}")

lines.append("\nMax probabilities across all rows:")
for lane_idx in range(4):
    p_lane = [r.get(f"p{lane_idx}", 0) for r in matrix]
    lines.append(f"Lane {lane_idx}: max_p = {max(p_lane):.4f}, mean_p = {sum(p_lane)/len(p_lane):.4f}, rows > 0.5 = {sum(1 for p in p_lane if p > 0.5)}")

out_txt = Path(r"e:\KLTN-ADAS\scratch\kitti_matrix_inspected.txt")
with open(out_txt, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
print("Saved to", out_txt)
