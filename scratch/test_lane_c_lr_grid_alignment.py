import cv2
import numpy as np
from pathlib import Path

# ==============================================================================
# BÀI TOÁN ĐỐI CHUẨN MA TRẬN LƯỚI 72 ĐIỂM NEO: LANE C, LANE L, LANE R & UFLD-R18
# ==============================================================================
# Thông số camera KITTI P2 chính thức:
IMG_W = 1242
IMG_H = 375
CU = 609.5593
CV = 172.8
FU = 721.5377
H_CAM = 1.65
LANE_WIDTH_NOM = 3.50  # mét tiêu chuẩn

# 72 hàng neo ngang của UFLDv2 (sắp xếp thống nhất từ nắp capo y=1.0 lên chân trời y=0.42)
ROW_ANCHORS_72 = np.linspace(1.0, 0.42, 72)

def compute_grid_elevation_and_depth():
    """
    Tính toán bảng đối chiếu cao độ ảnh y, khoảng cách pixel tới chân trời dy,
    và cự ly mét thực tế trên mặt đất Z cho từng hàng trong 72 row anchors.
    """
    grid = []
    y_horizon_norm = CV / float(IMG_H)  # 172.8 / 375 = 0.4608
    
    for idx, y_norm in enumerate(ROW_ANCHORS_72):
        y_px = y_norm * IMG_H
        dy_px = y_px - CV
        
        if dy_px > 1.0:
            # Điểm nằm trên mặt đất: tính cự ly mặt đất Z_m
            z_m = (FU * H_CAM) / dy_px
            is_ground = True
        else:
            # Điểm tại hoặc trên đường chân trời (bầu trời / vô cực)
            z_m = 999.0
            is_ground = False
            
        grid.append({
            "idx": idx,
            "y_norm": float(y_norm),
            "y_px": float(y_px),
            "dy_px": float(dy_px),
            "z_m": float(z_m),
            "is_ground": is_ground
        })
    return grid

def generate_lane_c_l_r_grid(grid, best_lane_pts=None, best_side=None, w_lane=LANE_WIDTH_NOM):
    """
    Tạo ma trận 3 dải làn:
    - Lane C (tim xe): Luôn đi qua tâm quang học cu
    - Lane L & Lane R: Đồng bộ cao độ 100% với Lane C và UFLD-R18
    - Nếu có 1 vạch tốt nhất: Dựng vạch còn lại tỷ lệ với vạch đó
    """
    lane_c = []
    lane_l = []
    lane_r = []
    
    # Nếu có vạch tốt nhất từ UFLD-R18, lập bản đồ tra cứu theo y_norm
    meas_x_map = {}
    if best_lane_pts:
        for p in best_lane_pts:
            # p có thể là (x, y) pixel hoặc chuẩn hóa
            px = p[0] / float(IMG_W) if p[0] > 1.0 else p[0]
            py = p[1] / float(IMG_H) if p[1] > 1.0 else p[1]
            # tìm hàng neo gần nhất
            closest_y = min(ROW_ANCHORS_72, key=lambda ya: abs(ya - py))
            if abs(closest_y - py) < 0.015:
                meas_x_map[round(float(closest_y), 4)] = px
                
    for item in grid:
        y_norm = item["y_norm"]
        dy_px = max(0.0, item["dy_px"])
        xc_norm = CU / float(IMG_W)
        
        # Nửa bề rộng hành lang tính bằng pixel tại cao độ này theo phối cảnh
        half_w_px = (w_lane / 2.0 * dy_px) / H_CAM
        half_w_norm = half_w_px / float(IMG_W)
        
        y_key = round(float(y_norm), 4)
        has_meas = y_key in meas_x_map
        
        if has_meas and best_side == "left":
            # Vạch trái đo được từ UFLDv2
            xl_norm = meas_x_map[y_key]
            # Vạch phải dựng theo tỷ lệ bề rộng chuẩn tại cùng cao độ z
            xr_norm = xl_norm + 2.0 * half_w_norm
        elif has_meas and best_side == "right":
            # Vạch phải đo được từ UFLDv2
            xr_norm = meas_x_map[y_key]
            # Vạch trái dựng theo tỷ lệ bề rộng chuẩn tại cùng cao độ z
            xl_norm = xr_norm - 2.0 * half_w_norm
        else:
            # Đường không vạch: đối xứng quanh tim xe Lane C
            xl_norm = xc_norm - half_w_norm
            xr_norm = xc_norm + half_w_norm
            
        xl_norm = float(np.clip(xl_norm, 0.0, 1.0))
        xr_norm = float(np.clip(xr_norm, 0.0, 1.0))
        
        lane_c.append([float(xc_norm), float(y_norm)])
        lane_l.append([xl_norm, float(y_norm)])
        lane_r.append([xr_norm, float(y_norm)])
        
    return lane_l, lane_r, lane_c

def run_test():
    grid = compute_grid_elevation_and_depth()
    
    print("=" * 80)
    print("BANG DOI CHUAN MA TRAN 72 HANG NEO: CAO DO Y, DY PIXEL VA CU LY Z MAT DAT")
    print("=" * 80)
    print(f"{'Idx':<4} {'y_norm':<8} {'y_px':<8} {'dy_px (y-cv)':<14} {'Z (mat dat)':<14} {'Ghi chu'}")
    print("-" * 80)
    
    # In một số mốc tiêu biểu
    sample_indices = [0, 5, 10, 20, 30, 40, 50, 60, 65, 66, 67, 68, 70, 71]
    for i in sample_indices:
        item = grid[i]
        note = "Nap capo (gan nhat)" if i == 0 else ("Duong chan troi cv" if abs(item["dy_px"]) < 5.0 else ("Bau troi / Ngoai ground" if not item["is_ground"] else ""))
        z_str = f"{item['z_m']:.2f} m" if item['is_ground'] else "Infinity (cv)"
        print(f"{item['idx']:<4} {item['y_norm']:<8.4f} {item['y_px']:<8.1f} {item['dy_px']:<14.1f} {z_str:<14} {note}")
        
    print("=" * 80)
    
    # Test dựng trên ảnh KITTI thực tế: SEQ 0000 frame 000010, 000050, 000140, 000150
    kitti_base = Path(r"h:\My Drive\KLTN-ADAS\Data\00_SHARED_INTEGRATION\canonical\KITTI\Tracking\training\image_02\0000")
    out_dir = Path(r"C:\Users\Admin\.gemini\antigravity-ide\brain\58472b2b-2c38-4d11-a670-52619878cd30")
    
    test_cases = [
        ("000010.png", "Intersection (Unmarked)", None, None),
        ("000050.png", "Curve (Simulated Left Lane Detected)", "sim_left", "left"),
        ("000150.png", "Narrow street with parked cars", None, None),
    ]
    
    for fname, desc, sim_mode, side in test_cases:
        fpath = kitti_base / fname
        if not fpath.exists():
            print(f"Bỏ qua {fname} (không tìm thấy file)")
            continue
            
        img = cv2.imread(str(fpath))
        
        sim_pts = None
        if sim_mode == "sim_left":
            # Giả lập vạch trái hơi uốn cong như đường rẽ trái tại frame 50
            sim_pts = []
            for item in grid:
                if item["is_ground"]:
                    # vạch trái uốn theo đường cua: độ lệch sang trái tăng dần khi lên xa
                    dy = item["dy_px"]
                    dx = - (1.75 * dy / H_CAM) - 0.0004 * (dy ** 2)
                    sim_pts.append([(CU + dx) / float(IMG_W), item["y_norm"]])
                    
        lane_l, lane_r, lane_c = generate_lane_c_l_r_grid(grid, best_lane_pts=sim_pts, best_side=side)
        
        # Vẽ lên ảnh kiểm chứng
        pts_left = np.array([[int(p[0] * IMG_W), int(p[1] * IMG_H)] for p in lane_l], dtype=np.int32)
        pts_right = np.array([[int(p[0] * IMG_W), int(p[1] * IMG_H)] for p in lane_r], dtype=np.int32)
        pts_c = np.array([[int(p[0] * IMG_W), int(p[1] * IMG_H)] for p in lane_c], dtype=np.int32)
        
        # Dải ribbon ở giữa
        overlay = img.copy()
        poly_pts = np.vstack([pts_left, pts_right[::-1]])
        cv2.fillPoly(overlay, [poly_pts], (40, 180, 40))
        cv2.addWeighted(overlay, 0.25, img, 0.75, 0, img)
        
        # Vạch biên vàng
        cv2.polylines(img, [pts_left], False, (0, 255, 255), 2, cv2.LINE_AA)
        cv2.polylines(img, [pts_right], False, (0, 255, 255), 2, cv2.LINE_AA)
        # Đường tim xe Lane C (đường đứt đoạn hoặc màu xanh lơ mờ)
        cv2.polylines(img, [pts_c], False, (255, 200, 0), 1, cv2.LINE_AA)
        
        # Thêm text thông tin
        cv2.putText(img, f"TEST GRID 72 ROWS: {fname} | {desc}", (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        cv2.putText(img, "Lane C (Blue/Cyan centerline) | Lane L/R (Yellow bounds on exact same 72 rows)", (20, 55), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 255, 200), 1)
        
        out_path = out_dir / f"test_grid_72rows_{fname}.jpg"
        cv2.imwrite(str(out_path), img)
        print(f"Saved: {out_path.name}")

if __name__ == "__main__":
    run_test()
