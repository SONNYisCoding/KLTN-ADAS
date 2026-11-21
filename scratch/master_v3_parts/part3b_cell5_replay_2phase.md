### CELL 5: Thực Thi Replay Tách Rời 2 Pha Trên 100% KITTI Tracking (834 Frames) & Render Video HUD 2 Tầng
```python
# ==============================================================================
# CELL 5: REPLAY TÁCH RỜI 2 PHA (PHA 1: AI THUẦN GPU | PHA 2: RENDER VIDEO HUD 2 TẦNG)
# ==============================================================================
print("=" * 90)
print(f"🎬 [CELL 5] THỰC THI REPLAY TÁCH RỜI 2 PHA — KỊCH BẢN {ACTIVE_CASE} (DRY_RUN = {DRY_RUN})")
print("=" * 90)


def json_serializable_converter(obj):
    """Chuẩn hóa kiểu NumPy/Path khi xuất tệp JSON/JSONL (tránh TypeError)."""
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.floating,)):
        return float(obj)
    if isinstance(obj, (np.bool_,)):
        return bool(obj)
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if isinstance(obj, Path):
        return str(obj)
    return str(obj)


def discover_kitti_replay_frames(sequences=ACTIVE_SEQUENCES):
    """Nạp 100% danh sách khung hình KITTI Tracking (834 frames / 3 sequences) — ZERO Heuristic Slicing.
    Ưu tiên đọc Metadata Cache O(1) nằm sẵn trong kltn-adas-integration-data/canonical/Integration/."""
    if DRY_RUN:
        # Chế độ kiểm thử cú pháp nhanh 3 khung hình giả lập
        return [
            {"sequence": "0000", "frame_idx": i, "frame_id": f"0000_{i:06d}", "timestamp_s": round(i * 0.1, 3), "image_path": None}
            for i in range(3)
        ]

    root_candidates = [
        Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-integration-data"),
        Path("/kaggle/input/kltn-adas-integration-data"),
        Path("./Data/00_SHARED_INTEGRATION"),
        Path("./00_SHARED_INTEGRATION")
    ]
    data_root = next((p for p in root_candidates if p.exists()), None)
    if data_root is None:
        raise FileNotFoundError(
            "[CELL 5 FAIL-FAST] Không tìm thấy dataset 'kltn-adas-integration-data' khi DRY_RUN = False! "
            "Vui lòng gắn dataset qua '+ Add Input' trên Kaggle."
        )

    img_root = data_root / "canonical" / "KITTI" / "Tracking" / "training" / "image_02"
    cache_path = data_root / "canonical" / "Integration" / "kitti_tracking_full_cache.json"
    frame_list = []

    if cache_path.is_file():
        cache_data = json.loads(cache_path.read_text(encoding="utf-8"))
        seq_dict = cache_data.get("sequences", cache_data) if isinstance(cache_data, dict) else {}
        for seq in sequences:
            seq_info = seq_dict.get(seq, {})
            files = seq_info.get("frames", []) if isinstance(seq_info, dict) else []
            for idx, item in enumerate(files):
                rel_p = item.get("image_rel_path", "") if isinstance(item, dict) else str(item)
                p_abs = data_root / rel_p if rel_p else (img_root / seq / f"{idx:06d}.png")
                if not p_abs.is_file():
                    p_abs = img_root / seq / f"{idx:06d}.png"
                if p_abs.is_file():
                    frame_list.append({
                        "sequence": seq,
                        "frame_idx": idx,
                        "frame_id": f"{seq}_{idx:06d}",
                        "timestamp_s": round(idx * 0.1, 3),
                        "image_path": p_abs
                    })

    if not frame_list:
        for seq in sequences:
            seq_dir = img_root / seq
            if not seq_dir.is_dir():
                continue
            imgs = sorted(list(seq_dir.glob("*.png")) + list(seq_dir.glob("*.jpg")))
            for idx, p_abs in enumerate(imgs):
                frame_list.append({
                    "sequence": seq,
                    "frame_idx": idx,
                    "frame_id": f"{seq}_{idx:06d}",
                    "timestamp_s": round(idx * 0.1, 3),
                    "image_path": p_abs
                })

    if not frame_list:
        raise FileNotFoundError(f"[CELL 5 FAIL-FAST] Thư mục {img_root} không có ảnh KITTI cho các chuỗi {sequences}!")
    return frame_list


# 1. Khởi tạo MasterIntegratedPipeline & Warmup GPU
pipeline = MasterIntegratedPipeline(CURRENT_CONFIG, device=DEVICE)
pipeline.warmup(num_frames=2)

replay_schedule = discover_kitti_replay_frames(ACTIVE_SEQUENCES)
print(f"[CELL 5] Tổng số khung hình thực thi (100% phạm vi, không cắt xén): {len(replay_schedule)} frames.")

# ==============================================================================
# 🚀 PHA 1: AI PERCEPTION PIPELINE THUẦN GPU (ĐO ĐẠC ĐỘ TRỄ & VRAM TRUNG THỰC 100%)
# ==============================================================================
print("\n[CELL 5 — PHA 1] Bắt đầu suy luận AI thuần GPU (tách biệt hoàn toàn khỏi Render HUD)...")
replay_records = []
current_seq = None
if torch.cuda.is_available():
    torch.cuda.synchronize()
    torch.cuda.reset_peak_memory_stats()

t_phase1_start = time.perf_counter()
for i_f, item in enumerate(replay_schedule):
    seq = item["sequence"]
    if seq != current_seq:
        pipeline.reset_sequence_state()
        current_seq = seq
        print(f"  -> Đang xử lý chuỗi KITTI Sequence {seq} (đã reset tracker/Kalman/EMA)...")

    if DRY_RUN or item["image_path"] is None:
        frame_bgr = np.zeros((CAMERA_IMG_H, CAMERA_IMG_W, 3), dtype=np.uint8)
    else:
        frame_bgr = cv2.imread(str(item["image_path"]))
        if frame_bgr is None:
            raise RuntimeError(f"[CELL 5 FAIL-FAST] Không thể đọc ảnh thật tại: {item['image_path']}")

    res = pipeline.process_frame(frame_bgr, frame_id=item["frame_id"], timestamp=item["timestamp_s"])
    res["sequence"] = seq
    res["frame_idx"] = item["frame_idx"]
    res["image_path"] = str(item["image_path"]) if item["image_path"] is not None else None
    replay_records.append(res)

    if (i_f + 1) % 200 == 0 or (i_f + 1) == len(replay_schedule):
        t_ai = res["timing_ms"]["total_ai"]
        print(f"     [Pha 1] Đã xử lý {i_f + 1:4d}/{len(replay_schedule)} frames | Frame cuối AI E2E: {t_ai:.2f} ms")

if torch.cuda.is_available():
    torch.cuda.synchronize()
    PEAK_VRAM_MB = float(torch.cuda.max_memory_allocated() / (1024 ** 2))
else:
    PEAK_VRAM_MB = 0.0

PHASE1_WALL_S = time.perf_counter() - t_phase1_start

# Xuất tệp hợp đồng bất biến FrameRecord v1.0.0 (pipeline_replay_frames.jsonl)
JSONL_PATH = RUN_DIR / "pipeline_replay_frames.jsonl"
with open(JSONL_PATH, "w", encoding="utf-8") as fj:
    for rec in replay_records:
        fj.write(json.dumps(rec, ensure_ascii=False, default=json_serializable_converter) + "\n")

ai_latencies = [r["timing_ms"]["total_ai"] for r in replay_records]
MEAN_AI_MS = float(np.mean(ai_latencies)) if ai_latencies else 0.0
P95_AI_MS = float(np.percentile(ai_latencies, 95)) if ai_latencies else 0.0
MEAN_AI_FPS = (1000.0 / MEAN_AI_MS) if MEAN_AI_MS > 0.0 else 0.0

print(f"\n✅ [CELL 5 — PHA 1 HOÀN TẤT] {len(replay_records)} frames | Wall: {PHASE1_WALL_S:.2f}s")
print(f"   • AI E2E Mean Latency : {MEAN_AI_MS:.2f} ms ({MEAN_AI_FPS:.1f} FPS) | P95: {P95_AI_MS:.2f} ms")
print(f"   • Peak GPU VRAM Thực  : {PEAK_VRAM_MB:.1f} MB")
print(f"   • Hợp đồng JSONL      : {JSONL_PATH.name}")

# ==============================================================================
# 🚀 PHA 2: RENDER DEMO VIDEO MP4 CÓ HUD 2 TẦNG CHUYÊN NGHIỆP (TÁCH BIỆT HOÀN TOÀN)
# ==============================================================================
print("\n[CELL 5 — PHA 2] Bắt đầu Render Video HUD 2 tầng tách biệt (không ảnh hưởng số liệu AI)...")
RAW_MP4_PATH = RUN_DIR / "visualizations" / f"demo_master_{ACTIVE_CASE.lower()}_raw.mp4"
FINAL_MP4_PATH = RUN_DIR / "visualizations" / f"demo_master_{ACTIVE_CASE.lower()}.mp4"

fourcc = cv2.VideoWriter_fourcc(*"mp4v")
writer = cv2.VideoWriter(str(RAW_MP4_PATH), fourcc, 10.0, (CAMERA_IMG_W, CAMERA_IMG_H))

t_phase2_start = time.perf_counter()
for rec in replay_records:
    if DRY_RUN or rec["image_path"] is None:
        canvas = np.zeros((CAMERA_IMG_H, CAMERA_IMG_W, 3), dtype=np.uint8)
    else:
        canvas = cv2.imread(rec["image_path"])
        if canvas is None:
            continue
        if canvas.shape[1] != CAMERA_IMG_W or canvas.shape[0] != CAMERA_IMG_H:
            canvas = cv2.resize(canvas, (CAMERA_IMG_W, CAMERA_IMG_H))

    t_ui0 = time.perf_counter()
    fl = rec["five_lane"]

    # 1. Vẽ Hệ 5 Làn (Hành lang an toàn bán trong suốt + vạch vật lý Lane 1, 2 + tim Lane C)
    if len(fl["lane_l_px"]) >= 2 and len(fl["lane_r_px"]) >= 2:
        overlay = canvas.copy()
        poly_pts = np.array(fl["lane_l_px"] + fl["lane_r_px"][::-1], dtype=np.int32)
        cv2.fillPoly(overlay, [poly_pts], (0, 180, 100))
        cv2.addWeighted(overlay, 0.20, canvas, 0.80, 0, canvas)
        cv2.polylines(canvas, [np.array(fl["lane_l_px"], dtype=np.int32)], False, (255, 220, 0), 2)
        cv2.polylines(canvas, [np.array(fl["lane_r_px"], dtype=np.int32)], False, (255, 220, 0), 2)

    if len(fl["lane1_px"]) >= 2:
        cv2.polylines(canvas, [np.array(fl["lane1_px"], dtype=np.int32)], False, (0, 255, 0), 3)
    if len(fl["lane2_px"]) >= 2:
        cv2.polylines(canvas, [np.array(fl["lane2_px"], dtype=np.int32)], False, (0, 255, 255), 3)
    if len(fl["lane_c_px"]) >= 2:
        for k_c in range(0, len(fl["lane_c_px"]) - 1, 2):
            cv2.line(canvas, tuple(fl["lane_c_px"][k_c]), tuple(fl["lane_c_px"][k_c + 1]), (255, 255, 255), 1)

    # 2. Vẽ Bounding Boxes với nhãn Track ID, Cự ly Z(m), TTC(s) và cờ [EGO]
    for obj in rec["objects_3d"]:
        x1, y1, x2, y2 = [int(v) for v in obj["bbox"]]
        in_ego = obj.get("in_ego_lane", False)
        r_lvl = obj.get("risk_level", "SAFE")
        if in_ego and r_lvl == "CRITICAL_BRAKE":
            color = (0, 0, 255)
        elif in_ego and r_lvl == "CAUTION":
            color = (0, 165, 255)
        elif in_ego:
            color = (0, 255, 255)
        else:
            color = (180, 180, 180)
        cv2.rectangle(canvas, (x1, y1), (x2, y2), color, 2 if in_ego else 1)
        ttc_str = f" TTC:{obj['ttc_s']:.1f}s" if obj.get("ttc_s") is not None else ""
        ego_tag = " [EGO]" if in_ego else ""
        lbl = f"ID:{obj['track_id']} {obj['class']} {obj['distance_m']:.1f}m{ttc_str}{ego_tag}"
        cv2.putText(canvas, lbl, (x1, max(58, y1 - 5)), cv2.FONT_HERSHEY_SIMPLEX, 0.45, color, 1, cv2.LINE_AA)

    # 3. Vẽ HUD Banner 2 tầng chuyên nghiệp (đồng bộ chuẩn Phân hệ 2 & Phân hệ 3)
    dt_ui_ms = (time.perf_counter() - t_ui0) * 1000.0
    tm = rec["timing_ms"]
    fcw = rec["fcw"]
    ldw = rec["ldw"]
    rctx = rec["road_context"]
    fps_cur = 1000.0 / max(0.1, tm["total_ai"])

    cv2.rectangle(canvas, (0, 0), (CAMERA_IMG_W, 52), (18, 22, 30), -1)
    line1 = (
        f"MASTER ADAS [{ACTIVE_CASE}] | Seq:{rec['sequence']} | Frame:{rec['frame_idx']:04d} | "
        f"AI E2E: {tm['total_ai']:.1f}ms ({fps_cur:.1f} FPS) | FreeSpace: {rctx['free_space_width_m']:.1f}m"
    )
    lead_txt = f"{fcw['lead_distance_m']:.1f}m" if fcw["lead_distance_m"] is not None else "N/A"
    ttc_txt = f"{fcw['lead_ttc_s']:.1f}s" if fcw["lead_ttc_s"] is not None else "SAFE"
    line2 = (
        f"Det:{tm['det']:.1f} | ByT:{tm['byt']:.1f} | Dep:{tm['dep']:.1f} | TTC:{tm['ttc']:.2f} | "
        f"Lan:{tm['lan']:.1f} | Fus:{tm['fus']:.2f}ms | UI:{dt_ui_ms:.1f}ms | "
        f"Lead:{lead_txt} TTC:{ttc_txt} | Offset:{ldw['lateral_offset_meters']:+.2f}m"
    )
    cv2.putText(canvas, line1, (12, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (255, 255, 255), 1, cv2.LINE_AA)
    cv2.putText(canvas, line2, (12, 42), cv2.FONT_HERSHEY_SIMPLEX, 0.46, (180, 235, 255), 1, cv2.LINE_AA)

    # 4. Hộp hiển thị trạng thái cảnh báo kép FCW (ISO 15623) & LDW (ISO 17361)
    badge_color = (0, 0, 220) if fcw["risk_level"] == "CRITICAL_BRAKE" else ((0, 140, 255) if fcw["alert"] or ldw["alert"] else (0, 150, 60))
    ctx_tag = " | INTERSECTION" if rctx["is_intersection_open"] else (" | NARROW" if rctx["is_narrow_street"] else "")
    badge_text = f"FCW:{fcw['risk_level']} | LDW:{ldw['status']}{ctx_tag}"
    cv2.rectangle(canvas, (CAMERA_IMG_W - 430, 56), (CAMERA_IMG_W - 10, 86), badge_color, -1)
    cv2.putText(canvas, badge_text, (CAMERA_IMG_W - 420, 76), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (255, 255, 255), 1, cv2.LINE_AA)

    writer.write(canvas)

writer.release()

# Chuyển đổi sang chuẩn web H.264 (libx264) nếu có ffmpeg
try:
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(RAW_MP4_PATH), "-vcodec", "libx264", "-pix_fmt", "yuv420p", "-loglevel", "error", str(FINAL_MP4_PATH)],
        check=True
    )
    if RAW_MP4_PATH.exists():
        RAW_MP4_PATH.unlink()
except Exception:
    if RAW_MP4_PATH.exists():
        RAW_MP4_PATH.rename(FINAL_MP4_PATH)

PHASE2_WALL_S = time.perf_counter() - t_phase2_start
print(f"🎉 [CELL 5 SUCCESS] Hoàn tất Pha 2 Render Video HUD ({PHASE2_WALL_S:.2f}s): {FINAL_MP4_PATH.name}")
```
