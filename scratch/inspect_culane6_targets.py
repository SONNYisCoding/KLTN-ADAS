import json
from pathlib import Path

targets = ['0002_000084', '0020_000112', '0018_000091', '0020_000784']
jsonl_path = Path(r'e:\KLTN_ADAS_ARTIFACT\CULane_Test_6\pipeline_replay_frames.jsonl')

with open(jsonl_path, 'r', encoding='utf-8') as f:
    for line in f:
        item = json.loads(line)
        fid = item.get('frame_id')
        if fid in targets:
            lanes = item.get('lanes', {})
            l1 = lanes.get('left', [])
            l2 = lanes.get('right', [])
            lc = lanes.get('lane_c', [])
            ll = lanes.get('lane_l', [])
            lr = lanes.get('lane_r', [])
            print(f'=== FRAME {fid} ===')
            print(f'  L1 count={len(l1)}, L2 count={len(l2)}, LC count={len(lc)}')
            print(f"  Offset={lanes.get('lateral_offset_meters')}, LDW={lanes.get('ldw_status')}")
            if l1 and l2:
                # Tìm các điểm cùng y giữa L1 và L2
                y_common = set(round(p['y'], 4) for p in l1) & set(round(p['y'], 4) for p in l2)
                y_sorted = sorted(list(y_common))
                if y_sorted:
                    y_hood = y_sorted[-1]
                    y_top = y_sorted[0]
                    p1_hood = [p for p in l1 if abs(p['y'] - y_hood) < 1e-4][0]
                    p2_hood = [p for p in l2 if abs(p['y'] - y_hood) < 1e-4][0]
                    p1_top = [p for p in l1 if abs(p['y'] - y_top) < 1e-4][0]
                    p2_top = [p for p in l2 if abs(p['y'] - y_top) < 1e-4][0]
                    w_hood = abs(p2_hood['x'] - p1_hood['x'])
                    w_top = abs(p2_top['x'] - p1_top['x'])
                    print(f"  Real Lane Width: y={y_hood:.3f} -> w={w_hood:.4f} | y={y_top:.3f} -> w={w_top:.4f} | ratio_top_to_hood={w_top/w_hood:.4f}")
            if ll and lr:
                w_hood_safe = abs(lr[-1]['x'] - ll[-1]['x'])
                w_top_safe = abs(lr[0]['x'] - ll[0]['x'])
                print(f"  Safe Corridor (LL-LR): hood={w_hood_safe:.4f}, top={w_top_safe:.4f}")
            if lc and l1 and l2:
                p_c_hood = lc[-1]['x']
                p_c_top = lc[0]['x']
                print(f"  LC position: hood={p_c_hood:.4f}, top={p_c_top:.4f}")

