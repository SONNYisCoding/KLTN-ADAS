import json
from collections import defaultdict

jsonl_path = r"e:\KLTN_ADAS_ARTIFACT\CULane_Test_5\pipeline_replay_frames.jsonl"
seq_stats = defaultdict(lambda: {"total": 0, "both_lanes": 0, "one_lane": 0, "no_lane": 0})

with open(jsonl_path, "r", encoding="utf-8") as f:
    for line in f:
        item = json.loads(line)
        fid = item.get("frame_id", "")
        seq = fid.split("_")[0]
        lanes = item.get("lanes", {})
        l1 = len(lanes.get("left", [])) > 0
        l2 = len(lanes.get("right", [])) > 0
        seq_stats[seq]["total"] += 1
        if l1 and l2:
            seq_stats[seq]["both_lanes"] += 1
        elif l1 or l2:
            seq_stats[seq]["one_lane"] += 1
        else:
            seq_stats[seq]["no_lane"] += 1

print("=== THONG KE NHAN DIEN VACH THEO TUNG SEQUENCE KITTI ===")
for seq, st in sorted(seq_stats.items()):
    pct = (st["both_lanes"] / st["total"]) * 100
    print(f"Sequence {seq}: Tong {st['total']} frames | Du 2 vach: {st['both_lanes']} ({pct:.1f}%) | 1 vach: {st['one_lane']} | 0 vach: {st['no_lane']}")
