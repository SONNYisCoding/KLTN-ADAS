import cv2, numpy as np, json

# Detections of frame 145
f145_dets = [
  {'box': [0.0, 203.71, 255.23, 361.19], 'label': 'car', 'class_id': 2, 'track_id': 230},
  {'box': [646.81, 174.24, 769.92, 271.21], 'label': 'car', 'class_id': 2, 'track_id': 325},
  {'box': [812.25, 190.77, 1124.12, 374.62], 'label': 'car', 'class_id': 2, 'track_id': 252},
  {'box': [221.07, 179.94, 340.11, 282.74], 'label': 'car', 'class_id': 2, 'track_id': 516},
  {'box': [339.75, 192.54, 379.9, 248.33], 'label': 'car', 'class_id': 2, 'track_id': 574},
  {'box': [358.21, 185.46, 400.54, 232.02], 'label': 'car', 'class_id': 2, 'track_id': 608},
  {'box': [608.03, 179.38, 665.43, 245.14], 'label': 'car', 'class_id': 2, 'track_id': 620},
  {'box': [586.03, 179.94, 630.13, 228.04], 'label': 'car', 'class_id': 2, 'track_id': 646},
  {'box': [504.52, 168.86, 540.46, 205.07], 'label': 'car', 'class_id': 2, 'track_id': 571}
]

y_eval = np.linspace(1.0, 0.48, 24)
smooth_l = [[0.29 + 0.15 * (1.0 - y), y] for y in y_eval]
smooth_r = [[0.68 - 0.18 * (1.0 - y), y] for y in y_eval]

def clamp_corridor_with_parked_obstacles(smooth_l, smooth_r, detections, img_w=1242, img_h=375, cv=172.8):
    if not detections or not smooth_l or not smooth_r:
        return smooth_l, smooth_r, False
        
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
        
        # Chỉ xét xe trên mặt đường phía dưới chân trời
        if cy_norm < (cv / float(img_h) + 0.02):
            continue
            
        # Xe bên trái đường vs xe bên phải đường
        if cx_norm < 0.44:
            parked_left.append((xmin / float(img_w), xmax / float(img_w), ymin / float(img_h), cy_norm))
        elif cx_norm > 0.52:
            parked_right.append((xmin / float(img_w), xmax / float(img_w), ymin / float(img_h), cy_norm))
            
    is_narrow_street = (len(parked_left) >= 1 and len(parked_right) >= 1)
    
    clamped_l = []
    clamped_r = []
    margin = 0.015 # Khoảng cách an toàn tối thiểu với thân xe đỗ (~18px)
    
    for pl, pr in zip(smooth_l, smooth_r):
        xl, y = pl[0], pl[1]
        xr = pr[0]
        
        # 1. Kẹp biên trái theo sườn xe đỗ bên trái (Hard Obstacle Boundary)
        for p_xmin, p_xmax, p_ymin, p_ymax in parked_left:
            if p_ymin <= y <= p_ymax:
                xl = max(xl, p_xmax + margin)
                
        # 2. Kẹp biên phải theo sườn xe đỗ bên phải (Hard Obstacle Boundary)
        for p_xmin, p_xmax, p_ymin, p_ymax in parked_right:
            if p_ymin <= y <= p_ymax:
                xr = min(xr, p_xmin - margin)
                
        # 3. Đảm bảo tính nhất quán (xr luôn lớn hơn xl với khoảng hở an toàn)
        if xr <= xl + 0.04:
            mid = (xl + xr) / 2.0
            xl = max(0.0, mid - 0.03)
            xr = min(1.0, mid + 0.03)
            
        clamped_l.append([float(np.clip(xl, 0.0, 1.0)), float(y)])
        clamped_r.append([float(np.clip(xr, 0.0, 1.0)), float(y)])
        
    return clamped_l, clamped_r, is_narrow_street

cl_l, cl_r, is_narrow = clamp_corridor_with_parked_obstacles(smooth_l, smooth_r, f145_dets)

print(f"Is narrow street with parked cars: {is_narrow}")

# Check car 325
car325_xmin = 646.81 / 1242.0
car325_ymin = 174.24 / 375.0
car325_ymax = 271.21 / 375.0

print(f"Car 325: xmin={car325_xmin:.3f}, y range=[{car325_ymin:.3f}, {car325_ymax:.3f}]")

penetrations = 0
for p in cl_r:
    if car325_ymin <= p[1] <= car325_ymax:
        print(f"  y={p[1]:.3f}: right_line_x={p[0]:.3f} vs car_xmin={car325_xmin:.3f}")
        if p[0] > car325_xmin:
            penetrations += 1

assert penetrations == 0, f"Found {penetrations} penetration points!"
print("SUCCESS: 100% of lane points are outside parked car body!")
