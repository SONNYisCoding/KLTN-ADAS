import cv2
import numpy as np
import json
from pathlib import Path

img = cv2.imread(r"e:\KLTN_ADAS_ARTIFACT\ufldv2_cell2_5_verification.jpg")
H, W = img.shape[:2]

mask_green = (img[:, :, 1] > 180) & (img[:, :, 0] < 70) & (img[:, :, 2] < 70)
mask_orange = (img[:, :, 2] > 200) & (img[:, :, 1] > 100) & (img[:, :, 1] < 210) & (img[:, :, 0] < 70)

# Build map from y to x for each lane
lane1_map = {}
lane2_map = {}
lane0_map = {}
lane3_map = {}

for y in range(H):
    xs_g = np.where(mask_green[y, :])[0]
    if len(xs_g) > 0:
        diffs = np.diff(xs_g)
        split_idx = np.where(diffs > 20)[0]
        if len(split_idx) > 0:
            lane1_map[y] = int(np.mean(xs_g[:split_idx[0]+1]))
            lane2_map[y] = int(np.mean(xs_g[split_idx[0]+1:]))
        else:
            mx = int(np.mean(xs_g))
            if mx < 800: lane1_map[y] = mx
            else: lane2_map[y] = mx

    xs_o = np.where(mask_orange[y, :])[0]
    if len(xs_o) > 0:
        diffs_o = np.diff(xs_o)
        split_idx_o = np.where(diffs_o > 40)[0]
        if len(split_idx_o) > 0:
            lane0_map[y] = int(np.mean(xs_o[:split_idx_o[0]+1]))
            lane3_map[y] = int(np.mean(xs_o[split_idx_o[0]+1:]))
        else:
            mx = int(np.mean(xs_o))
            if mx < 800: lane0_map[y] = mx
            else: lane3_map[y] = mx

# 72 row anchors của UFLDv2
row_anchor = np.linspace(0.42, 1.0, 72)
anchor_y = [int(r * H) for r in row_anchor]

print("=" * 105)
print("MA TRAN 72 HANG NEO CUA 4 LAN VA TIM XE LANE C TRICH XUAT TU ANH VERIFICATION")
print("=" * 105)
print(f"{'Idx':<4} {'y_norm':<8} {'y_px':<6} {'Lane 0':<10} {'Lane 1 (L)':<12} {'Lane C (tim)':<14} {'Lane 2 (R)':<12} {'Lane 3':<10} {'W_ego(px)':<10} {'W_norm':<8}")
print("-" * 105)

data_rows = []
for k in range(72):
    y = anchor_y[k]
    r_norm = row_anchor[k]
    x0 = lane0_map.get(y, None)
    x1 = lane1_map.get(y, None)
    x2 = lane2_map.get(y, None)
    x3 = lane3_map.get(y, None)
    
    xc = None
    w_ego = None
    w_norm = None
    if x1 is not None and x2 is not None:
        xc = int((x1 + x2) / 2.0)
        w_ego = x2 - x1
        w_norm = round(w_ego / float(W), 4)
        
    data_rows.append({
        "idx": k, "y_norm": float(r_norm), "y_px": int(y),
        "x0": x0, "x1": x1, "xc": xc, "x2": x2, "x3": x3,
        "w_ego_px": w_ego, "w_norm": w_norm
    })
    
    s0 = str(x0) if x0 is not None else "-"
    s1 = str(x1) if x1 is not None else "-"
    sc = str(xc) if xc is not None else "-"
    s2 = str(x2) if x2 is not None else "-"
    s3 = str(x3) if x3 is not None else "-"
    sw = str(w_ego) if w_ego is not None else "-"
    swn = str(w_norm) if w_norm is not None else "-"
    
    # Print every 2nd or all if valid
    if k % 2 == 0 or x1 is not None:
        print(f"{k:<4} {r_norm:<8.4f} {y:<6} {s0:<10} {s1:<12} {sc:<14} {s2:<12} {s3:<10} {sw:<10} {swn:<8}")

# Save JSON
out_json = Path(r"e:\KLTN_ADAS_ARTIFACT\canonical_lane_anchors_matrix.json")
with open(out_json, "w", encoding="utf-8") as f:
    json.dump(data_rows, f, indent=2)

print(f"\nSaved canonical matrix to: {out_json}")
