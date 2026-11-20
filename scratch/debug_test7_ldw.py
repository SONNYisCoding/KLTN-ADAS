import json
from pathlib import Path

jsonl_p = Path(r"e:\KLTN_ADAS_ARTIFACT\CULane_Test_7\pipeline_replay_frames.jsonl")
with open(jsonl_p, "r", encoding="utf-8") as f:
    for i in range(15):
        item = json.loads(f.readline())
        fid = item["frame_id"]
        lanes = item["lanes"]
        l1 = lanes["left"]
        l2 = lanes["right"]
        ll = lanes["lane_l"]
        lr = lanes["lane_r"]
        lc = lanes["lane_c"]
        ldw = lanes["ldw_status"]
        offset = lanes["lateral_offset_meters"]
        x_l1_hood = l1[-1]["x"] if l1 else 0
        x_ll_hood = ll[-1]["x"] if ll else 0
        x_lc_hood = lc[-1]["x"] if lc else 0
        x_lr_hood = lr[-1]["x"] if lr else 0
        x_l2_hood = l2[-1]["x"] if l2 else 0
        print(f"[{fid}] LDW={ldw:12s} | Offset={offset:+.3f}m | L1={x_l1_hood:.3f} <= LL={x_ll_hood:.3f} <= LC={x_lc_hood:.3f} <= LR={x_lr_hood:.3f} <= L2={x_l2_hood:.3f}")

