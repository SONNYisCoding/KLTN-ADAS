import json
from pathlib import Path
import cv2
import numpy as np

# Load the empirical JSON
json_path = Path("e:/KLTN_ADAS_ARTIFACT/kitti_canonical_anchor_matrix.json")
with open(json_path, "r", encoding="utf-8") as f:
    data = json.load(f)

matrix = data["anchor_matrix"]
W_KITTI = 1242
H_KITTI = 375
CU_KITTI = 609.5593
CV_KITTI = 172.8

# 1. Decode raw detections from matrix
decoded_lanes = {0: [], 1: [], 2: [], 3: []}
for row in matrix:
    y_px = row["y_px_kitti"]
    for l_idx in range(4):
        x = row[f"x{l_idx}"]
        p = row[f"p{l_idx}"]
        if x is not None and p > 0.40:
            decoded_lanes[l_idx].append((x, y_px, p))

print(f"Decoded points count: Lane 0={len(decoded_lanes[0])}, Lane 1={len(decoded_lanes[1])}, Lane 2={len(decoded_lanes[2])}, Lane 3={len(decoded_lanes[3])}")

# 2. Algorithm: Adaptive First Valid Anchor & Right-half Synthesis
# Check Lane 1 & Lane 2
raw_l1 = decoded_lanes[1]
raw_l2 = decoded_lanes[2]

# Match rows where both exist
row_map = {}
for x, y, p in raw_l1:
    row_map.setdefault(y, {})['x1'] = x
    row_map[y]['p1'] = p

for x, y, p in raw_l2:
    row_map.setdefault(y, {})['x2'] = x
    row_map[y]['p2'] = p

valid_rows = []
for y in sorted(row_map.keys()):
    info = row_map[y]
    if 'x1' in info and 'x2' in info:
        w_ego = info['x2'] - info['x1']
        valid_rows.append({
            'y_px': y,
            'x1': info['x1'],
            'x2': info['x2'],
            'w_ego': w_ego,
            'p1': info['p1'],
            'p2': info['p2']
        })

print(f"Total rows with both lanes: {len(valid_rows)}")

# Find First Valid Anchor (from top down, w_ego >= 60 px)
first_valid = None
for r in valid_rows:
    if r['w_ego'] >= 60:
        first_valid = r
        break

print(f"First Valid Anchor: y_px={first_valid['y_px']}, x1={first_valid['x1']}, x2={first_valid['x2']}, w_ego={first_valid['w_ego']} px")

# Check width at hood (maximum y)
hood_row = valid_rows[-1]
print(f"Hood Anchor: y_px={hood_row['y_px']}, x1={hood_row['x1']}, x2={hood_row['x2']}, W_road={hood_row['w_ego']} px")

# Ego Corridor Synthesis
corridor_pts_left = []
corridor_pts_right = []

is_wide_two_way = hood_row['w_ego'] > 550.0
road_center_x = (hood_row['x1'] + hood_row['x2']) / 2.0
is_in_right_half = CU_KITTI > road_center_x

print(f"is_wide_two_way: {is_wide_two_way}, road_center_x: {road_center_x:.1f}, is_in_right_half: {is_in_right_half}")

for r in valid_rows:
    y = r['y_px']
    if y < first_valid['y_px']:
        continue  # Cut off above first valid anchor
    x1 = r['x1']
    x2 = r['x2']
    if is_wide_two_way and is_in_right_half:
        # Synthesize centerline as left boundary
        xc = (x1 + x2) / 2.0
        corridor_pts_left.append((int(round(xc)), y))
        corridor_pts_right.append((x2, y))
    else:
        corridor_pts_left.append((x1, y))
        corridor_pts_right.append((x2, y))

# Calculate ADAS metrics at hood
ego_x_left_hood = corridor_pts_left[-1][0]
ego_x_right_hood = corridor_pts_right[-1][0]
ego_w_hood = ego_x_right_hood - ego_x_left_hood
ego_center_hood = (ego_x_left_hood + ego_x_right_hood) / 2.0
ego_offset_px = CU_KITTI - ego_center_hood
ego_offset_m = (ego_offset_px * 1.65) / max(5.0, (hood_row['y_px'] - CV_KITTI))

print("=" * 60)
print(f"EGO LANE RESULTS AT HOOD:")
print(f"  • Left Boundary (Centerline) : {ego_x_left_hood} px")
print(f"  • Right Boundary (Curb)     : {ego_x_right_hood} px")
print(f"  • Ego Lane Width            : {ego_w_hood} px (corresponds to ~3.3m)")
print(f"  • Ego Lane Center           : {ego_center_hood:.2f} px")
print(f"  • Camera Center (CU)        : {CU_KITTI:.2f} px")
print(f"  • Lateral Offset            : {ego_offset_px:+.2f} px ({ego_offset_m:+.3f}m)")
print(f"  • ISO 17361 Safe?           : {abs(ego_offset_m) <= 0.45}")
print("=" * 60)

# Render verification image on black or sample image
vis = np.zeros((H_KITTI, W_KITTI, 3), dtype=np.uint8)

# Check if original image exists to draw on top
orig_img_path = Path("e:/KLTN_ADAS_ARTIFACT/kitti_ufldv2_verification.jpg")
if orig_img_path.exists():
    vis = cv2.imread(str(orig_img_path))
    # Wipe previous green dots if desired, or draw on a fresh copy
    # Draw optical horizon
    cv2.line(vis, (0, int(CV_KITTI)), (W_KITTI, int(CV_KITTI)), (0, 0, 255), 1)

# Draw corridor polygon
pts_l = np.array(corridor_pts_left, dtype=np.int32)
pts_r = np.array(corridor_pts_right, dtype=np.int32)
poly_pts = np.vstack([pts_l, pts_r[::-1]])

overlay = vis.copy()
cv2.fillPoly(overlay, [poly_pts], (0, 200, 0))
cv2.addWeighted(overlay, 0.35, vis, 0.65, 0, vis)

# Draw boundaries
cv2.polylines(vis, [pts_l], False, (0, 255, 255), 2, cv2.LINE_AA)
cv2.polylines(vis, [pts_r], False, (0, 255, 255), 2, cv2.LINE_AA)

# Draw center line (dashed)
pts_c = ((pts_l + pts_r) // 2)
for i in range(0, len(pts_c) - 1, 2):
    cv2.line(vis, tuple(pts_c[i]), tuple(pts_c[i+1]), (255, 255, 255), 2, cv2.LINE_AA)

out_vis_path = Path("scratch/verified_ego_corridor_frame27.jpg")
cv2.imwrite(str(out_vis_path), vis)
print(f"Saved visual verification to: {out_vis_path}")
