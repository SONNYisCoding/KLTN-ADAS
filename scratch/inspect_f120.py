import json

jsonl_path = r"e:\KLTN_ADAS_ARTIFACT\CULane_Test_5\pipeline_replay_frames.jsonl"

target_fid = "0000_000120"
found_item = None

with open(jsonl_path, "r", encoding="utf-8") as f:
    for line in f:
        if not line.strip(): continue
        item = json.loads(line)
        if item.get("frame_id") == target_fid:
            found_item = item
            break

if found_item:
    lanes = found_item.get("lanes", {})
    l1 = lanes.get("left", [])
    l2 = lanes.get("right", [])
    lc = lanes.get("lane_c", [])
    ll = lanes.get("lane_l", [])
    lr = lanes.get("lane_r", [])
    
    print(f"=== CHI TIET FRAME {target_fid} ===")
    print(f"Confidence: {lanes.get('confidence')}")
    print(f"LDW Status: {lanes.get('ldw_status')}")
    print(f"Lateral Offset: {lanes.get('lateral_offset_meters')} m")
    print(f"Curvature Radius: {lanes.get('curvature_radius_m')} m")
    print(f"Lane 1 (left): {len(l1)} diem")
    print(f"Lane 2 (right): {len(l2)} diem")
    print(f"Lane C (center): {len(lc)} diem")
    print(f"Lane L (left bound): {len(ll)} diem")
    print(f"Lane R (right bound): {len(lr)} diem")
    
    print("\n--- 5 DIEM DAU VA 5 DIEM CUOI CUA LANE 1 ---")
    for p in l1[:5]: print("  ", p)
    print("  ...")
    for p in l1[-5:]: print("  ", p)

    print("\n--- 5 DIEM DAU VA 5 DIEM CUOI CUA LANE 2 ---")
    for p in l2[:5]: print("  ", p)
    print("  ...")
    for p in l2[-5:]: print("  ", p)
else:
    print(f"Khong tim thay frame {target_fid}")
