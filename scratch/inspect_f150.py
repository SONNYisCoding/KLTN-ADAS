import json

jsonl_path = r"e:\KLTN_ADAS_ARTIFACT\CULane_Test_5\pipeline_replay_frames.jsonl"

with open(jsonl_path, "r", encoding="utf-8") as f:
    for idx, line in enumerate(f):
        if idx == 150:
            item = json.loads(line)
            lanes = item.get("lanes", {})
            l1 = lanes.get("left", [])
            l2 = lanes.get("right", [])
            print(f"Frame 150 (id={item.get('frame_id')}):")
            print("L1 length:", len(l1))
            if l1:
                print("L1[0]:", l1[0], "L1[-1]:", l1[-1])
            print("L2 length:", len(l2))
            if l2:
                print("L2[0]:", l2[0], "L2[-1]:", l2[-1])
            break
