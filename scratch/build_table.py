import json
from pathlib import Path

# Load canonical matrix
json_path = Path("e:/KLTN_ADAS_ARTIFACT/canonical_lane_anchors_matrix.json")
with open(json_path, "r", encoding="utf-8") as f:
    raw_data = json.load(f)

# Reverse so Idx 0 is at hood (y_norm = 1.0) and Idx 71 is at horizon (y_norm = 0.42)
reversed_data = list(reversed(raw_data))

# CULane & KITTI camera constants
H_cu = 590
W_cu = 1640

H_k = 375
W_k = 1242
fu_k = 721.54
cv_k = 172.8
cu_k = 609.56
h_k = 1.65
W_lane = 3.50

table_rows = []
for new_idx, r in enumerate(reversed_data):
    y_norm = r["y_norm"]
    y_px_cu = r["y_px"]
    x0 = str(r["x0"]) if r["x0"] is not None else "-"
    x1 = str(r["x1"]) if r["x1"] is not None else "-"
    xc = str(r["xc"]) if r["xc"] is not None else "-"
    x2 = str(r["x2"]) if r["x2"] is not None else "-"
    x3 = str(r["x3"]) if r["x3"] is not None else "-"
    w_ego = str(r["w_ego_px"]) if r["w_ego_px"] is not None else "-"
    w_norm = f"{r['w_norm']:.4f}" if r["w_norm"] is not None else "-"
    
    # KITTI P2 ground projection
    y_px_k = y_norm * H_k
    dy_k = y_px_k - cv_k
    if dy_k > 0:
        z_k = (fu_k * h_k) / dy_k
        w_k = (W_lane / h_k) * dy_k
        z_k_str = f"{z_k:.2f}m"
        w_k_str = f"{w_k:.1f}px"
    else:
        z_k_str = "Chân trời / Trời"
        w_k_str = "-"
    
    table_rows.append(f"| {new_idx:2d} | {y_norm:.4f} | {y_px_cu:3d} | {x0} | {x1} | {xc} | {x2} | {x3} | {w_ego} | {w_norm} | {z_k_str} | {w_k_str} |")

table_text = "\n".join(table_rows)

print("Generated table rows:", len(table_rows))
with open("e:/KLTN-ADAS/scratch/table_72_rows.md", "w", encoding="utf-8") as f:
    f.write(table_text)
print("Saved table to scratch/table_72_rows.md")
