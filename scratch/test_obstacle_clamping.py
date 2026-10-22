import cv2, numpy as np, json
from pathlib import Path

# Load tracking trajectories from 01_TRIET_KAGGLE
seq_id = "0000"
traj_path = Path(r"h:\My Drive\KLTN-ADAS\Data\01_TRIET_KAGGLE\01_TRIET_KAGGLE\runs\tracking\trajectories_0000.jsonl")
if not traj_path.exists():
    matches = list(Path(r"h:\My Drive\KLTN-ADAS").rglob("trajectories_0000.jsonl"))
    if matches:
        traj_path = matches[0]

print(f"Tracking trajectory path: {traj_path}")

dets_by_fid = {}
if traj_path and traj_path.exists():
    with open(traj_path, "r", encoding="utf-8") as f:
        for l in f:
            item = json.loads(l)
            fid = item.get("frame_id")
            # format fid to 4 digits or normalized
            fid_int = int(str(fid).split(".")[0])
            dets_by_fid[fid_int] = item.get("detections", [])

print(f"Loaded {len(dets_by_fid)} frames of detections")

# Check frame 145
f145_dets = dets_by_fid.get(145, [])
print(f"Frame 145 detections: {len(f145_dets)}")
for d in f145_dets:
    bx = d.get("box", [])
    lbl = d.get("label", "")
    tid = d.get("track_id", "")
    print(f"  ID:{tid} {lbl} box={bx}")

def clamp_lanes_with_obstacles(smooth_l, smooth_r, detections, img_w=1242, img_h=375, cv=172.8):
    """Kẹp biên hành lang không đâm vào xe đỗ hai bên (Obstacle-Aware Boundary Clamping)."""
    if not detections:
        return smooth_l, smooth_r, False
    
    # Phân loại xe đỗ bên trái và xe đỗ bên phải
    parked_left = []
    parked_right = []
    
    for d in detections:
        lbl = str(d.get("label", "")).lower()
        if lbl not in {"car", "truck", "van", "bus"}:
            continue
        bx = d.get("box", [])
        if len(bx) != 4:
            continue
        xmin, ymin, xmax, ymax = bx
        cx_norm = (xmin + xmax) / (2.0 * img_w)
        cy_norm = ymax / float(img_h)
        
        # Chỉ xét xe nằm ở nửa dưới ảnh (trên mặt đường)
        if cy_norm < (cv / float(img_h) + 0.05):
            continue
            
        if cx_norm < 0.45:
            parked_left.append((xmin / float(img_w), xmax / float(img_w), ymin / float(img_h), cy_norm))
        elif cx_norm > 0.52:
            parked_right.append((xmin / float(img_w), xmax / float(img_w), ymin / float(img_h), cy_norm))
            
    is_narrow_street = len(parked_left) > 0 and len(parked_right) > 0
    
    clamped_l = []
    clamped_r = []
    
    # Biên an toàn tối thiểu với xe đỗ (0.015 ~ 18px ~ 15cm)
    margin = 0.015
    
    for pl, pr in zip(smooth_l, smooth_r):
        xl, y = pl
        xr, _ = pr
        
        # Kẹp vạch trái: không được vượt quá mép phải của bất kỳ xe đỗ bên trái nào tại cùng cao độ
        for p_xmin, p_xmax, p_ymin, p_ymax in parked_left:
            if p_ymin - 0.05 <= y <= p_ymax + 0.05:
                xl = max(xl, p_xmax + margin)
                
        # Kẹp vạch phải: không được đâm sang bên phải mép trái của bất kỳ xe đỗ bên phải nào
        for p_xmin, p_xmax, p_ymin, p_ymax in parked_right:
            if p_ymin - 0.05 <= y <= p_ymax + 0.05:
                xr = min(xr, p_xmin - margin)
                
        # Đảm bảo bề rộng tối thiểu 2.2m (khoảng 0.18 tỉ lệ ảnh)
        if xr < xl + 0.15:
            mid = (xl + xr) / 2.0
            xl = mid - 0.075
            xr = mid + 0.075
            
        clamped_l.append([float(np.clip(xl, 0.0, 1.0)), float(y)])
        clamped_r.append([float(np.clip(xr, 0.0, 1.0)), float(y)])
        
    return clamped_l, clamped_r, is_narrow_street

print("Obstacle clamping function compiled successfully!")
