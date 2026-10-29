import numpy as np

# Test 5-lane building logic
w_orig, h_orig = 1242, 375
cu_cam = 609.5593
cv_eff = 172.8540
h_cam = 1.65
w_safe_m = 2.20

canonical_y = np.linspace(0.42, 1.0, 72)
ground_indices = [i for i, y in enumerate(canonical_y) if y * h_orig >= (215.0 - 1.0)]
ground_y = canonical_y[ground_indices]

# Test stabilize_ego_centerline_fifo with 26 hood points
num_total = len(ground_y)
k = 26
cu_norm = cu_cam / w_orig
center_pts = [[cu_norm, float(y)] for y in ground_y]

for idx_local in range(k):
    g_idx = num_total - k + idx_local
    center_pts[g_idx][0] = cu_norm

print(f"Total ground points: {num_total}")
print(f"Near-hood straight points: {k} (From g_idx={num_total-k} to {num_total-1})")
print(f"Far curved points: {num_total - k}")
