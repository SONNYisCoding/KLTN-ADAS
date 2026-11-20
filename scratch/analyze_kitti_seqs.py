import cv2
import numpy as np
from pathlib import Path

kitti_img_dir = Path("h:/My Drive/KLTN-ADAS/Data/00_SHARED_INTEGRATION/canonical/KITTI/Tracking/training/image_02")
seqs = ['0000', '0001', '0002', '0003', '0005', '0006', '0007', '0008', '0010', '0011', '0012', '0014', '0015', '0016', '0017', '0018', '0019', '0020']

print("=== SO BO PHAN TICH CUNG DUONG TUNG SEQUENCE KITTI ===")
for seq in seqs:
    p = kitti_img_dir / seq
    imgs = sorted(p.glob('*.png'))
    if not imgs:
        continue
    
    # Kiem tra 3 anh: dau, giua, cuoi
    indices = [0, len(imgs) // 2, len(imgs) - 1]
    brightness_list = []
    contrast_list = []
    for idx in indices:
        img_path = imgs[idx]
        img = cv2.imread(str(img_path))
        if img is not None:
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            # Cắt nửa dưới mặt đường (từ y = 180 đến 375)
            h, w = gray.shape
            road_roi = gray[int(h * 0.5):, :]
            brightness_list.append(float(np.mean(road_roi)))
            contrast_list.append(float(np.std(road_roi)))
    
    mean_bright = np.mean(brightness_list) if brightness_list else 0.0
    mean_contrast = np.mean(contrast_list) if contrast_list else 0.0
    print(f"Seq {seq:4s}: {len(imgs):4d} frames | ROI Brightness={mean_bright:5.1f} | ROI Contrast={mean_contrast:5.1f}")
