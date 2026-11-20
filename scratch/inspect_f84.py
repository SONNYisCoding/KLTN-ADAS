import json

jsonl_path = r"e:\KLTN_ADAS_ARTIFACT\CULane_Test_5\pipeline_replay_frames.jsonl"

targets = ["0000_000082", "0000_000083", "0000_000084", "0000_000085", "0000_000086"]

with open(jsonl_path, "r", encoding="utf-8") as f:
    for line in f:
        item = json.loads(line)
        fid = item.get("frame_id")
        if fid in targets:
            lanes = item.get("lanes", {})
            l1 = lanes.get("left", [])
            l2 = lanes.get("right", [])
            lc = lanes.get("lane_c", [])
            d = lanes.get("lateral_offset_meters")
            ldw = lanes.get("ldw_status")
            print(f"Frame {fid}: L1={len(l1)} pts, L2={len(l2)} pts, LC={len(lc)} pts, d={d}, ldw={ldw}")
            if l1:
                p_hood = [p for p in l1 if p["y"] == 1.0]
                print(f"  L1 hood (y=1.0): {p_hood[0]['x'] if p_hood else 'N/A'}")
            if l2:
                p_hood = [p for p in l2 if p["y"] == 1.0]
                print(f"  L2 hood (y=1.0): {p_hood[0]['x'] if p_hood else 'N/A'}")
            if lc:
                p_hood = [p for p in lc if p["y"] == 1.0]
                p_top = [p for p in lc if abs(p["y"] - 0.575211) < 0.001]
                print(f"  LC hood: {p_hood[0]['x'] if p_hood else 'N/A'} | LC horizon: {p_top[0]['x'] if p_top else 'N/A'}")
