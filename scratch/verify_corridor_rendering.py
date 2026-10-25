import cv2
import numpy as np
from pathlib import Path

# Thông số camera P2 KITTI
img_w, img_h = 1242, 375
cu, cv = 609.5593, 172.8
fu, h_cam = 721.5377, 1.65
CORRIDOR_WIDTH = 3.5
w_half_m = CORRIDOR_WIDTH / 2.0

# 72 row anchors từ 1.0 đến 0.44
UFLD_ROW_ANCHORS = [round(float(y), 4) for y in np.linspace(1.0, 0.44, 72)]

def generate_corridor(w_nom=3.5):
    out_l, out_r = [], []
    for y in UFLD_ROW_ANCHORS:
        dy_px = max(10.0, y * img_h - cv)
        delta_norm = (w_half_m * dy_px) / (h_cam * img_w)
        xc_norm = cu / float(img_w)
        out_l.append([float(np.clip(xc_norm - delta_norm, 0.0, 1.0)), float(y)])
        out_r.append([float(np.clip(xc_norm + delta_norm, 0.0, 1.0)), float(y)])
    return out_l, out_r

# Thử render frame 0010 và 0150
img_dir = Path(r"h:\My Drive\KLTN-ADAS\Data\00_SHARED_INTEGRATION\canonical\KITTI\Tracking\training\image_02\0000")
out_dir = Path(r"C:\Users\Admin\.gemini\antigravity-ide\brain\58472b2b-2c38-4d11-a670-52619878cd30")

for fid in ["000010.png", "000140.png", "000150.png"]:
    fpath = img_dir / fid
    if not fpath.exists():
        continue
    img = cv2.imread(str(fpath))
    corr_l, corr_r = generate_corridor()
    
    pts_left = np.array([[int(p[0] * img_w), int(p[1] * img_h)] for p in corr_l], dtype=np.int32)
    pts_right = np.array([[int(p[0] * img_w), int(p[1] * img_h)] for p in corr_r], dtype=np.int32)
    
    overlay = img.copy()
    poly_pts = np.vstack([pts_left, pts_right[::-1]])
    cv2.fillPoly(overlay, [poly_pts], (40, 180, 40))
    cv2.addWeighted(overlay, 0.25, img, 0.75, 0, img)
    
    cv2.polylines(img, [pts_left], False, (0, 255, 255), 2, cv2.LINE_AA)
    cv2.polylines(img, [pts_right], False, (0, 255, 255), 2, cv2.LINE_AA)
    
    out_file = out_dir / f"test_corr_{fid}.jpg"
    cv2.imwrite(str(out_file), img)
    print(f"Saved: {out_file}")
