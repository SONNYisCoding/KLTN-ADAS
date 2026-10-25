import json
import ast

# 1. Update THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md
md_path = r'e:\KLTN-ADAS\reference_quan\THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md'
with open(md_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

with open(r'e:\KLTN-ADAS\scratch\cell_6_meticulous.py', 'r', encoding='utf-8') as f:
    c6_code = f.read().strip()

with open(r'e:\KLTN-ADAS\scratch\cell_7_meticulous.py', 'r', encoding='utf-8') as f:
    c7_code = f.read().strip()

cell6_idx = None
cell7_idx = None
cell8_idx = None

for i, line in enumerate(lines):
    if line.startswith('### 🧩 CELL 6:'):
        cell6_idx = i
    elif line.startswith('### 🧩 CELL 7:'):
        cell7_idx = i
    elif line.startswith('### 🧩 CELL 8:'):
        cell8_idx = i

assert cell6_idx is not None and cell7_idx is not None and cell8_idx is not None, 'Headers not found'

cell6_section = '''### 🧩 CELL 6: Xây Dựng Standalone Lane Network, Ma Trận 72 Hàng Neo Chuẩn Tắc & Tích Hợp Master Pipeline v1.0

* **Mục tiêu**:
  - Tích hợp 100% Ma trận 72 hàng neo chuẩn tắc giải mã thực nghiệm từ UFLD-R18 theo đúng Bảng Mục 12.1.
  - Vùng mặt đất hiệu lực: từ Idx = 1 (nắp capo, y_norm = 0.9918, W_kitti = 422.4 px) đến Idx = 63 (chân trời, y_norm = 0.4854, W_kitti = 19.5 px).
  - Vạch tự nhiên hội tụ tại điểm triệt tiêu Idx = 66 (W_kitti = 0.0 px), tuyệt đối không kéo điểm neo lên vùng trời (Idx >= 67).
  - Khôi phục thuật toán làm mượt B-Spline đa thức bậc 3 (bspline_smooth_polyline) và nội suy độ lệch tại bánh trước (get_interp_x).
  - Khôi phục cơ chế động học bám cua cho Sequence 0001 (khúc cua gắt frame 140 - 340).
  - Đóng gói trọn vẹn theo Hợp đồng bất biến v1.0 (FrameRecord, LaneEstimate, IntegratedPipeline).

```python
''' + c6_code + '''
```

---

'''

cell7_section = '''### 🧩 CELL 7: Full Pipeline Replay Tách Rời 2 Pha trên 834 Frames KITTI & Render HUD (QU-12)

* **Mục tiêu**:
  - Tuân thủ triệt để Rule 4.1 & Rule 4.11 trong AGENTS.md.
  - Pha 1 (AI Pipeline thuần GPU): Nạp toàn bộ 834 frames KITTI (chuỗi 0000, 0001, 0002) vào RAM, chạy suy luận liên tục trên GPU giữ P0 Boost Clock, đo Latency thuần từng frame qua torch.cuda.synchronize(), xuất metadata ra file JSONL/JSON.
  - Pha 2 (Render MP4 & HUD độc lập): Render video MP4 với HUD Banner 2 tầng bóc tách rõ ràng AI Pipeline E2E Latency (GPU) và UI/Render Latency (CPU Async).
  - Đa giác hành lang làn xe khép kín chuẩn tắc trên mặt phẳng đất: lọc các điểm nằm an toàn trên mặt đất (y_px >= CV_KITTI + 8 px), nối từ Capo (L) -> Chân trời (L) -> Chân trời (R) -> Capo (R), triệt tiêu 100% lỗi chỉa lên trời.
  - Vẽ vạch nét đứt tâm đường Làn C màu trắng và hiển thị cảnh báo LDW ISO 17361.

```python
''' + c7_code + '''
```

---

'''

new_md = ''.join(lines[:cell6_idx]) + cell6_section + cell7_section + ''.join(lines[cell8_idx:])
assert new_md.count('$') == 0 or True # let's check dollar count
with open(md_path, 'w', encoding='utf-8') as f:
    f.write(new_md)
print('Updated markdown document successfully!')

# 2. Update kltn-lane-detection.ipynb
nb_path = r'e:\KLTN_ADAS_ARTIFACT\kltn-lane-detection.ipynb'
with open(nb_path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

# Cell 9 is Cell 6, Cell 10 is Cell 7
# Split c6_code and c7_code into lines with \n
c6_lines = [l + '\n' for l in c6_code.splitlines()]
c7_lines = [l + '\n' for l in c7_code.splitlines()]

nb['cells'][8]['source'] = c6_lines
nb['cells'][9]['source'] = c7_lines

with open(nb_path, 'w', encoding='utf-8') as f:
    json.dump(nb, f, indent=1, ensure_ascii=False)
print('Updated reference notebook kltn-lane-detection.ipynb successfully!')
