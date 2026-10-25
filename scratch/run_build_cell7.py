import ast

with open(r'e:\KLTN-ADAS\scratch\cell_7_current.py', 'r', encoding='utf-8') as f:
    c7 = f.read()

old_draw = '''    # 1. Vẽ dải vạch làn đường (Overlay Ribbon) & Lane C tâm xe
    if lane and lane.left and lane.right:
        overlay = img.copy()
        pts_left = np.array([[int(p.x * v_w), int(p.y * v_h)] for p in lane.left], dtype=np.int32)
        pts_right = np.array([[int(p.x * v_w), int(p.y * v_h)] for p in lane.right], dtype=np.int32)
        
        # Dải hành lang làn ở giữa: khép kín từ Nắp capo -> Chân trời (L) -> Chân trời (R) -> Nắp capo (R)
        if len(pts_left) > 0 and len(pts_right) > 0:
            poly_pts = np.vstack([pts_left, pts_right[::-1]])
            cv2.fillPoly(overlay, [poly_pts], (40, 180, 40))
            cv2.addWeighted(overlay, 0.25, img, 0.75, 0, img)
            
        cv2.polylines(img, [pts_left], False, (0, 255, 255), 2, cv2.LINE_AA)
        cv2.polylines(img, [pts_right], False, (0, 255, 255), 2, cv2.LINE_AA)
        
        # Vẽ Lane C (Đường tim xe chủ) bằng đường nét đứt ngắt quãng thanh thoát
        if len(pts_left) == len(pts_right) and len(pts_left) > 1:
            pts_center = (pts_left + pts_right) // 2
            for s_i in range(0, len(pts_center) - 1, 2):
                cv2.line(img, tuple(pts_center[s_i]), tuple(pts_center[s_i + 1]), (255, 255, 255), 1, cv2.LINE_AA)'''

new_draw = '''    # 1. Vẽ dải vạch làn đường (Overlay Ribbon) & Lane C tâm xe
    if lane and lane.left and lane.right:
        # Lọc nghiêm ngặt: Chỉ lấy điểm trên mặt đất thật (y_px >= CV_KITTI + 8.0 px)
        ground_limit_y = int(CV_KITTI + 8.0)
        left_valid = [p for p in lane.left if int(p.y * v_h) >= ground_limit_y]
        right_valid = [p for p in lane.right if int(p.y * v_h) >= ground_limit_y]
        
        # Sắp xếp đồng nhất 100%: Từ nắp capo (y lớn) lên chân trời (y nhỏ)
        left_valid.sort(key=lambda p: p.y, reverse=True)
        right_valid.sort(key=lambda p: p.y, reverse=True)
        
        if len(left_valid) >= 2 and len(right_valid) >= 2:
            pts_left = np.array([[int(p.x * v_w), int(p.y * v_h)] for p in left_valid], dtype=np.int32)
            pts_right = np.array([[int(p.x * v_w), int(p.y * v_h)] for p in right_valid], dtype=np.int32)
            
            # Dải hành lang làn ở giữa: khép kín từ Nắp capo -> Chân trời (L) -> Chân trời (R) -> Nắp capo (R)
            overlay = img.copy()
            poly_pts = np.vstack([pts_left, pts_right[::-1]])
            cv2.fillPoly(overlay, [poly_pts], (40, 180, 40))
            cv2.addWeighted(overlay, 0.25, img, 0.75, 0, img)
            
            # Vẽ 2 dải vạch biên màu vàng sáng chuẩn nét
            cv2.polylines(img, [pts_left], False, (0, 255, 255), 2, cv2.LINE_AA)
            cv2.polylines(img, [pts_right], False, (0, 255, 255), 2, cv2.LINE_AA)
            
            # Vẽ Lane C (Đường tim xe chủ) bằng đường nét đứt màu trắng ngắt quãng thanh thoát
            min_pts = min(len(pts_left), len(pts_right))
            pts_center = (pts_left[:min_pts] + pts_right[:min_pts]) // 2
            for s_i in range(0, len(pts_center) - 1, 2):
                cv2.line(img, tuple(pts_center[s_i]), tuple(pts_center[s_i + 1]), (255, 255, 255), 2, cv2.LINE_AA)'''

assert old_draw in c7, 'old_draw not found in cell 7'
c7 = c7.replace(old_draw, new_draw, 1)

# Kiểm tra AST cho c7
ast.parse(c7)
assert c7.count('$') == 0, 'Cell 7 contains dollar sign!'
print('Cell 7 AST parsed successfully! Length:', len(c7.splitlines()), 'lines, 0 dollars.')
with open(r'e:\KLTN-ADAS\scratch\cell_7_meticulous.py', 'w', encoding='utf-8') as f:
    f.write(c7)
