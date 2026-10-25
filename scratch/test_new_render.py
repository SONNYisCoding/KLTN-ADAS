import sys, time, json
import numpy as np
import cv2
from pathlib import Path

# Load sample frame 181 (sequence 0001 frame 27)
img_p = Path(r"e:\KLTN-ADAS\scratch\video_inspect_seq0001\seq0001_frame_0181.jpg")
img = cv2.imread(str(img_p))
assert img is not None

H, W = img.shape[:2]
CU = 609.5593
CV = 172.8
H_CAM = 1.65
W_LANE_STD = 3.50

# Load empirical matrix
json_p = Path(r"e:\KLTN_ADAS_ARTIFACT\kitti_canonical_anchor_matrix.json")
with open(json_p, "r", encoding="utf-8") as f:
    d = json.load(f)
matrix = d["anchor_matrix"]

# 1. New Cell 6 decoding
CANONICAL_ROW_ANCHORS_Y = np.linspace(0.42, 1.0, 72)
GROUND_ROW_ANCHOR_INDICES = list(range(12, 72))
GROUND_ROW_ANCHORS_Y = CANONICAL_ROW_ANCHORS_Y[GROUND_ROW_ANCHOR_INDICES]

decoded_dict = {0: [], 1: [], 2: [], 3: []}
for row in matrix:
    y_px = row["y_px_kitti"]
    # Only keep ground points (py >= CV + 18.0)
    if y_px >= int(CV + 18.0):
        for l_idx in range(4):
            x = row[f"x{l_idx}"]
            p = row[f"p{l_idx}"]
            if x is not None and p > 0.40:
                decoded_dict[l_idx].append((x, y_px))

for l_idx in decoded_dict:
    decoded_dict[l_idx].sort(key=lambda p: p[1], reverse=False)

# 2. Select best ego lanes with 2-way road synthesis
left_raw = decoded_dict[1]
right_raw = decoded_dict[2]

left_pts = [[p[0]/float(W), p[1]/float(H)] for p in left_raw]
right_pts = [[p[0]/float(W), p[1]/float(H)] for p in right_raw]

xl_px = left_pts[-1][0] * W
xr_px = right_pts[-1][0] * W
w_px_measured = xr_px - xl_px

if w_px_measured > 550.0:
    road_center_px = (xl_px + xr_px) / 2.0
    if CU > road_center_px:
        min_len = min(len(left_pts), len(right_pts))
        synthesized_left = []
        for pl, pr in zip(left_pts[-min_len:], right_pts[-min_len:]):
            xc_norm = (pl[0] + pr[0]) / 2.0
            synthesized_left.append([float(np.clip(xc_norm, 0.0, 1.0)), float(pl[1])])
        left_pts = synthesized_left

# 3. New Cell 7 rendering logic
ground_limit_y = int(CV + 18.0)
left_valid = [p for p in left_pts if int(p[1] * H) >= ground_limit_y]
right_valid = [p for p in right_pts if int(p[1] * H) >= ground_limit_y]

left_valid.sort(key=lambda p: p[1], reverse=False)
right_valid.sort(key=lambda p: p[1], reverse=False)

min_top_y = max(left_valid[0][1], right_valid[0][1])
left_valid = [p for p in left_valid if p[1] >= min_top_y]
right_valid = [p for p in right_valid if p[1] >= min_top_y]

pts_left = np.array([[int(p[0] * W), int(p[1] * H)] for p in left_valid], dtype=np.int32)
pts_right = np.array([[int(p[0] * W), int(p[1] * H)] for p in right_valid], dtype=np.int32)

vis = img.copy()
overlay = vis.copy()
poly_pts = np.vstack([pts_left, pts_right[::-1]])
cv2.fillPoly(overlay, [poly_pts], (40, 180, 40))
cv2.addWeighted(overlay, 0.25, vis, 0.75, 0, vis)

cv2.polylines(vis, [pts_left], False, (0, 255, 255), 2, cv2.LINE_AA)
cv2.polylines(vis, [pts_right], False, (0, 255, 255), 2, cv2.LINE_AA)

min_pts = min(len(pts_left), len(pts_right))
pts_center = (pts_left[:min_pts] + pts_right[:min_pts]) // 2
for s_i in range(0, len(pts_center) - 1, 2):
    cv2.line(vis, tuple(pts_center[s_i]), tuple(pts_center[s_i + 1]), (255, 255, 255), 2, cv2.LINE_AA)

out_p = Path(r"e:\KLTN-ADAS\scratch\test_cell6_cell7_new_render_frame181.jpg")
cv2.imwrite(str(out_p), vis)
print(f"Rendered new Cell 6/7 result to: {out_p}")
print(f"pts_left count: {len(pts_left)}, top_y: {pts_left[0][1]}, bot_y: {pts_left[-1][1]}")
print(f"pts_right count: {len(pts_right)}, top_y: {pts_right[0][1]}, bot_y: {pts_right[-1][1]}")
print(f"w_top: {pts_right[0][0] - pts_left[0][0]} px, w_hood: {pts_right[-1][0] - pts_left[-1][0]} px")
