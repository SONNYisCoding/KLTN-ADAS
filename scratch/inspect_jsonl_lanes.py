import json

jsonl_path = r"e:\KLTN_ADAS_ARTIFACT\CULane_Test_5\pipeline_replay_frames.jsonl"

stats = {
    "total": 0,
    "has_l1": 0,
    "has_l2": 0,
    "has_both": 0,
    "has_none": 0,
    "l1_fallback_0": 0,
    "l2_fallback_3": 0
}

frames_info = []

with open(jsonl_path, "r", encoding="utf-8") as f:
    for idx, line in enumerate(f):
        if not line.strip(): continue
        item = json.loads(line)
        fid = item.get("frame_id", "")
        lanes = item.get("lanes", {})
        l1 = lanes.get("left", [])
        l2 = lanes.get("right", [])
        lc = lanes.get("lane_c", [])
        ll = lanes.get("lane_l", [])
        lr = lanes.get("lane_r", [])
        ldw = lanes.get("ldw_status", "")
        
        stats["total"] += 1
        if len(l1) > 0 and len(l2) > 0:
            stats["has_both"] += 1
        elif len(l1) > 0:
            stats["has_l1"] += 1
        elif len(l2) > 0:
            stats["has_l2"] += 1
        else:
            stats["has_none"] += 1
            
        if idx < 10 or idx in [150, 151, 152, 153, 154, 440, 441, 442, 600, 700]:
            frames_info.append(f"Frame {fid}: L1={len(l1)} pts, L2={len(l2)} pts, LC={len(lc)} pts, LL={len(ll)} pts, LR={len(lr)} pts, LDW={ldw}")

print("=== STATS ===")
for k, v in stats.items():
    print(f"{k}: {v}")

print("\n=== SAMPLE FRAMES ===")
for line in frames_info:
    print(line)
