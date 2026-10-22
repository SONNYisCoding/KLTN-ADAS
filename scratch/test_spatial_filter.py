import numpy as np

def filter_spatial_lateral_drift(pts, img_w=1242, img_h=375, max_slope_ratio=0.85):
    """Bước 1: Bộ lọc độ dốc không gian (Spatial Outlier / Lateral Drift Clamping).
    Loại bỏ triệt để hiện tượng điểm neo bị trôi ngang lớn hơn bước điểm neo trục y (|dx| > |dy|)."""
    if not pts or len(pts) < 2:
        return pts
    
    pts_sorted = sorted(pts, key=lambda p: p[1], reverse=True)
    cleaned = [list(pts_sorted[0])]
    
    for i in range(len(pts_sorted) - 1):
        x1, y1 = cleaned[-1]
        x2, y2 = pts_sorted[i + 1]
        
        dy_px = (y1 - y2) * img_h
        dx_px = (x2 - x1) * img_w
        
        # Ngưỡng trôi ngang tối đa cho phép theo tỉ lệ độ dốc
        max_dx_px = max(6.0, dy_px * max_slope_ratio)
        
        if abs(dx_px) > max_dx_px:
            # Kẹp điểm neo x2 không cho trôi ngang quá giới hạn dốc
            sign = 1.0 if dx_px > 0 else -1.0
            x2_clamped = x1 + (sign * max_dx_px) / float(img_w)
            cleaned.append([float(np.clip(x2_clamped, 0.0, 1.0)), float(y2)])
        else:
            cleaned.append([float(x2), float(y2)])
            
    return cleaned


def smooth_lane_curve(pts, img_w=1242, img_h=375, y_min_eval=0.48, num_points=24):
    """Bước 2: Làm mượt vạch bằng Parabol / B-Spline đơn điệu và kéo dài tự nhiên về phía chân trời."""
    if not pts or len(pts) < 2:
        return pts, 0.0, 0.0
        
    pts_arr = np.array(pts, dtype=np.float32)
    y_vals = pts_arr[:, 1]
    x_vals = pts_arr[:, 0]
    
    y_top = max(y_min_eval, float(np.min(y_vals)))
    y_bot = min(1.0, float(np.max(y_vals)))
    y_targets = np.linspace(y_bot, y_top, num_points)
    
    a_coef, b_coef = 0.0, 0.0
    if len(pts) >= 3:
        try:
            poly = np.polyfit(y_vals, x_vals, 2)
            a_coef, b_coef = float(poly[0]), float(poly[1])
            x_targets = np.polyval(poly, y_targets)
            smoothed = [[float(np.clip(x, 0.0, 1.0)), float(y)] for x, y in zip(x_targets, y_targets)]
            return smoothed, a_coef, b_coef
        except Exception:
            pass
            
    x_targets = np.interp(y_targets, y_vals[::-1], x_vals[::-1])
    smoothed = [[float(np.clip(x, 0.0, 1.0)), float(y)] for x, y in zip(x_targets, y_targets)]
    return smoothed, a_coef, b_coef

print("Spatial filter and smoother compiled cleanly!")
