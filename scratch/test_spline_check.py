import json
import numpy as np
from scipy.interpolate import splprep, splev

with open('e:/KLTN_ADAS_ARTIFACT/kitti_canonical_anchor_matrix.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Extract Lane 2 (right lane)
raw_pts = []
for r in data['anchor_matrix']:
    if r['x2'] is not None and r['p2'] > 0.4:
        raw_pts.append([r['x2'] / 1242.0, r['y_px_kitti'] / 375.0])

raw_pts.sort(key=lambda p: p[1])
pts = np.array(raw_pts, dtype=np.float32)

k_deg = min(3, len(raw_pts) - 1)
tck, u = splprep([pts[:, 0], pts[:, 1]], s=1.5, k=k_deg)
u_new = np.linspace(u.min(), u.max(), 25)
x_new, y_new = splev(u_new, tck)

print('RAW PTS:')
print(f'  count: {len(raw_pts)}')
print(f'  first point: x={raw_pts[0][0]*1242:.1f}, y={raw_pts[0][1]*375:.1f}')
print(f'  last point: x={raw_pts[-1][0]*1242:.1f}, y={raw_pts[-1][1]*375:.1f}')

print('\nBSPLINE (s=1.5):')
print(f'  first point: x={x_new[0]*1242:.1f}, y={y_new[0]*375:.1f}')
print(f'  last point: x={x_new[-1]*1242:.1f}, y={y_new[-1]*375:.1f}')
print(f'  min y: {np.min(y_new)*375:.1f}')
print(f'  max y: {np.max(y_new)*375:.1f}')
