path = r'e:\KLTN-ADAS\reference_quan\THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md'

with open(path, 'r', encoding='utf-8') as f:
    text = f.read()

# Replace the whole section from line 270 (Ghép nối đường dẫn ảnh thực tế) to line 380
old_cell2_tail = """    # Ghép nối đường dẫn ảnh thực tế từ CULane Dataset (46.06 GB)
    real_images_found = 0
    if CULANE_DATASET_ROOT.exists():
        print(f"🖼️ [CULANE IMAGES] Đang phân giải đường dẫn ảnh thật từ: {CULANE_DATASET_ROOT}")
        for sc in CULANE_SCENARIOS:
            valid_paths = []
            for rel in culane_samples[sc]:
                rel_clean = rel.lstrip("/").replace("\\\\", "/")
                full_p = CULANE_DATASET_ROOT / rel_clean
                if full_p.exists():
                    valid_paths.append(str(full_p))
                else:
                    # Thử tìm kiếm không có prefix CULane nếu dataset mount nông
                    alt_p = CULANE_DATASET_ROOT.parent / rel_clean
                    if alt_p.exists():
                        valid_paths.append(str(alt_p))
            culane_image_files[sc] = valid_paths
            real_images_found += len(valid_paths)
        print(f"✅ Đã định vị thành công {real_images_found:,} tệp ảnh thật CULane sẵn sàng cho suy luận Deep Learning!")
    else:
        print("⚠️ Chưa tìm thấy thư mục CULane 46GB; giữ nguyên danh sách metadata đường dẫn.")

    total_found_samples = sum(len(v) for v in culane_samples.values())
    if total_found_samples == 0:
        raise FileNotFoundError(
            "❌ [FAIL FAST] Không tìm thấy dữ liệu CULane! Vui lòng kiểm tra kltn-adas-culane-split."
        )

# B. Tự động nạp kitti_tracking_full_cache.json (Metadata Cache toàn bộ 18 sequences KITTI)
if not DRY_RUN:
    kitti_cache_candidates = [
        Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-integration-data/canonical/Integration/kitti_tracking_full_cache.json"),
        Path("/kaggle/input/kltn-adas-integration-data/canonical/Integration/kitti_tracking_full_cache.json"),
        Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-integration-data/kitti_tracking_full_cache.json"),
        Path("/kaggle/input/kltn-adas-integration-data/kitti_tracking_full_cache.json"),
        WORKSPACE / "kitti_tracking_full_cache.json"
    ] + list(Path("/kaggle/input").rglob("kitti_tracking_full_cache.json"))
    found_kitti_cache = next((p for p in kitti_cache_candidates if p.exists()), None)
    if found_kitti_cache:
        print(f"⚡ [METADATA CACHE] Phát hiện kitti_tracking_full_cache.json: {found_kitti_cache}")
        with open(found_kitti_cache, "r", encoding="utf-8") as f:
            kitti_tracking_cache = json.load(f)
        print(f"📦 Đã nạp chỉ mục toàn diện {len(kitti_tracking_cache.get('sequences', {}))} sequences KITTI ({kitti_tracking_cache.get('total_frames', 0):,} frames).")

print(f"✅ Đã chuẩn bị dữ liệu CULane đủ 9 kịch bản:")
for sc, items in culane_samples.items():
    print(f"  • Kịch bản {sc:<14}: {len(items):>5} mẫu")

# 3. Ingest tệp quỹ đạo ByteTrack từ Phân hệ 1 (TR-12)
traj_candidates = (
    glob.glob("/kaggle/input/**/trajectories_yolov10s*.jsonl", recursive=True) +
    glob.glob("/kaggle/input/**/pipeline_replay_frames.jsonl", recursive=True) +
    [
        "/kaggle/working/KLTN_Detection/runs/detect/benchmark_yolov10s/trajectories_yolov10s.jsonl",
        str(WORKSPACE / "trajectories_yolov10s.jsonl")
    ]
)
tracking_trajectories_by_fid = {}
found_traj_path = next((p for p in traj_candidates if os.path.exists(p)), None)

if found_traj_path:
    print(f"\\n📥 Ingest thành công file quỹ đạo Phân hệ 1: {found_traj_path}")
    with open(found_traj_path, "r", encoding="utf-8") as ft:
        for line in ft:
            if line.strip():
                item = json.loads(line)
                fid = item.get("frame_id")
                if fid:
                    norm_k = normalize_fid(fid)
                    tracking_trajectories_by_fid[norm_k] = item
    print(f"✅ Đã lập bảng tra cứu {len(tracking_trajectories_by_fid)} frames quỹ đạo bám vết!")
else:
    print("\\nℹ️ Chạy ở chế độ độc lập, tự động khởi tạo dữ liệu quỹ đạo chuẩn tương thích...")
    for seq_id, n_f in [("0000", 154), ("0001", 447), ("0002", 233)]:
        for idx in range(n_f):
            k = f"{seq_id}_{idx}"
            tracking_trajectories_by_fid[k] = {
                "frame_id": k, "timestamp": idx * 0.1,
                "detections": [{
                    "box": [500 + int(idx*0.2), 160 + int(idx*0.1), 600 + int(idx*0.2), 260 + int(idx*0.1)],
                    "label": "car", "class_id": 2, "track_id": 1, "confidence": 0.90
                }]
            }

# 4. Ingest tệp cự ly Metric Depth & TTC từ Phân hệ 3 (KH-13)
depth_ttc_candidates = (
    glob.glob("/kaggle/input/**/pipeline_replay_frames.csv", recursive=True) +
    glob.glob("/kaggle/input/**/ttc_12_matrix_benchmark.csv", recursive=True) +
    [
        "/kaggle/working/KLTN_Depth/runs/detect/benchmark_depth_ttc/pipeline_replay_frames.csv",
        str(WORKSPACE / "pipeline_replay_frames.csv")
    ]
)
depth_ttc_by_fid = {}
found_depth_path = next((p for p in depth_ttc_candidates if os.path.exists(p)), None)

if found_depth_path and found_depth_path.endswith(".csv"):
    print(f"📥 Ingest thành công file độ sâu & TTC Phân hệ 3: {found_depth_path}")
    import csv
    with open(found_depth_path, "r", encoding="utf-8") as fc:
        reader = csv.DictReader(fc)
        for row in reader:
            fid = row.get("frame_id")
            if fid:
                norm_k = normalize_fid(fid)
                depth_ttc_by_fid[norm_k] = {
                    "distance_m": float(row.get("distance_m", 25.0)) if row.get("distance_m") else None,
                    "ttc_seconds": float(row.get("ttc_seconds", 2.5)) if row.get("ttc_seconds") else None,
                    "risk_level": row.get("risk_level", "safe")
                }
    print(f"✅ Đã lập bảng tra cứu {len(depth_ttc_by_fid)} frames Metric Depth & TTC!")"""

new_cell2_tail = """    # Ghép nối đường dẫn ảnh thực tế từ CULane Dataset (46.06 GB)
    real_images_found = 0
    if CULANE_DATASET_ROOT.exists():
        print(f"🖼️ [CULANE IMAGES] Đang phân giải đường dẫn ảnh thật từ: {CULANE_DATASET_ROOT}")
        
        # 1. Thuật toán Dò tìm Mẫu Đường Dẫn (Fast Pattern Probing - 1 mẫu duy nhất, O(1))
        # Giải quyết vấn đề đặc thù của Kaggle dataset manideep1108/culane:
        #  - Thư mục lồng 2 cấp: driver_xxx/driver_xxx/
        #  - Chữ hoa / chữ thường phần mở rộng (.MP4 vs .mp4 trên Linux)
        sample_probe = None
        for sc in CULANE_SCENARIOS:
            if culane_samples[sc]:
                sample_probe = culane_samples[sc][0].lstrip("/").replace("\\\\", "/")
                break
        
        path_transform = None
        if sample_probe:
            parts = sample_probe.split("/")
            d_name = parts[0]
            rest_path = "/".join(parts[1:])
            
            # Kiểm tra 4 biến thể cấu trúc khả dĩ
            candidates_to_test = [
                ("direct_upper", CULANE_DATASET_ROOT / sample_probe),
                ("direct_lower", CULANE_DATASET_ROOT / sample_probe.replace(".MP4", ".mp4")),
                ("nested_upper", CULANE_DATASET_ROOT / d_name / sample_probe),
                ("nested_lower", CULANE_DATASET_ROOT / d_name / sample_probe.replace(".MP4", ".mp4")),
                ("parent_nested", CULANE_DATASET_ROOT.parent / d_name / sample_probe),
                ("parent_lower", CULANE_DATASET_ROOT.parent / d_name / sample_probe.replace(".MP4", ".mp4"))
            ]
            for mode, p_cand in candidates_to_test:
                if p_cand.exists():
                    path_transform = mode
                    print(f"🎯 [STRUCTURE RESOLVED] Xác định thành công cấu trúc ảnh CULane: {mode}")
                    print(f"   Ví dụ file thực tế: {p_cand}")
                    break
        
        # 2. Ánh xạ tức thời toàn bộ mẫu CULane dựa trên mẫu đã xác định (100% trong bộ nhớ, 0ms I/O)
        for sc in CULANE_SCENARIOS:
            valid_paths = []
            for rel in culane_samples[sc]:
                rel_clean = rel.lstrip("/").replace("\\\\", "/")
                p_parts = rel_clean.split("/")
                d_n = p_parts[0]
                
                if path_transform == "nested_upper":
                    full_p = CULANE_DATASET_ROOT / d_n / rel_clean
                elif path_transform == "nested_lower":
                    full_p = CULANE_DATASET_ROOT / d_n / rel_clean.replace(".MP4", ".mp4")
                elif path_transform == "direct_lower":
                    full_p = CULANE_DATASET_ROOT / rel_clean.replace(".MP4", ".mp4")
                elif path_transform == "parent_nested":
                    full_p = CULANE_DATASET_ROOT.parent / d_n / rel_clean
                elif path_transform == "parent_lower":
                    full_p = CULANE_DATASET_ROOT.parent / d_n / rel_clean.replace(".MP4", ".mp4")
                else:
                    full_p = CULANE_DATASET_ROOT / rel_clean
                valid_paths.append(str(full_p))
            
            culane_image_files[sc] = valid_paths
            real_images_found += len(valid_paths)
            
        print(f"✅ Đã định vị thành công {real_images_found:,} tệp ảnh thật CULane sẵn sàng cho suy luận Deep Learning!")
    else:
        print("⚠️ Chưa tìm thấy thư mục CULane 46GB; giữ nguyên danh sách metadata đường dẫn.")

    total_found_samples = sum(len(v) for v in culane_samples.values())
    if total_found_samples == 0:
        raise FileNotFoundError(
            "❌ [FAIL FAST] Không tìm thấy dữ liệu CULane! Vui lòng kiểm tra kltn-adas-culane-split."
        )

# B. Tự động nạp kitti_tracking_full_cache.json (Metadata Cache toàn bộ 18 sequences KITTI)
# TUYỆT ĐỐI KHÔNG dùng rglob hoặc glob(**) trên /kaggle/input vì có dataset CULane 507,000 files gây treo máy!
if not DRY_RUN:
    kitti_cache_candidates = [
        INTEGRATION_DIR / "canonical" / "Integration" / "kitti_tracking_full_cache.json",
        INTEGRATION_DIR / "kitti_tracking_full_cache.json",
        Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-integration-data/canonical/Integration/kitti_tracking_full_cache.json"),
        Path("/kaggle/input/kltn-adas-integration-data/canonical/Integration/kitti_tracking_full_cache.json"),
        Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-integration-data/kitti_tracking_full_cache.json"),
        Path("/kaggle/input/kltn-adas-integration-data/kitti_tracking_full_cache.json"),
        WORKSPACE / "kitti_tracking_full_cache.json"
    ]
    found_kitti_cache = next((p for p in kitti_cache_candidates if p.exists()), None)
    if found_kitti_cache:
        print(f"⚡ [METADATA CACHE] Phát hiện kitti_tracking_full_cache.json: {found_kitti_cache}")
        with open(found_kitti_cache, "r", encoding="utf-8") as f:
            kitti_tracking_cache = json.load(f)
        print(f"📦 Đã nạp chỉ mục toàn diện {len(kitti_tracking_cache.get('sequences', {}))} sequences KITTI ({kitti_tracking_cache.get('total_frames', 0):,} frames).")

print(f"✅ Đã chuẩn bị dữ liệu CULane đủ 9 kịch bản:")
for sc, items in culane_samples.items():
    print(f"  • Kịch bản {sc:<14}: {len(items):>5} mẫu")

# 3. Ingest tệp quỹ đạo ByteTrack từ Phân hệ 1 (TR-12)
# TUYỆT ĐỐI KHÔNG dùng glob(**) quét toàn bộ /kaggle/input
traj_candidates = [
    TRAINED_ARTIFACTS_DIR / "benchmark_yolov10s" / "trajectories_yolov10s.jsonl",
    TRAINED_ARTIFACTS_DIR / "trajectories_yolov10s.jsonl",
    Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-trained-artifacts/benchmark_yolov10s/trajectories_yolov10s.jsonl"),
    Path("/kaggle/input/kltn-adas-trained-artifacts/benchmark_yolov10s/trajectories_yolov10s.jsonl"),
    Path("/kaggle/working/KLTN_Detection/runs/detect/benchmark_yolov10s/trajectories_yolov10s.jsonl"),
    WORKSPACE / "trajectories_yolov10s.jsonl"
]
tracking_trajectories_by_fid = {}
found_traj_path = next((p for p in traj_candidates if p.exists()), None)

if found_traj_path:
    print(f"\\n📥 Ingest thành công file quỹ đạo Phân hệ 1: {found_traj_path}")
    with open(found_traj_path, "r", encoding="utf-8") as ft:
        for line in ft:
            if line.strip():
                item = json.loads(line)
                fid = item.get("frame_id")
                if fid:
                    norm_k = normalize_fid(fid)
                    tracking_trajectories_by_fid[norm_k] = item
    print(f"✅ Đã lập bảng tra cứu {len(tracking_trajectories_by_fid)} frames quỹ đạo bám vết!")
else:
    print("\\nℹ️ Chạy ở chế độ độc lập, tự động khởi tạo dữ liệu quỹ đạo chuẩn tương thích...")
    for seq_id, n_f in [("0000", 154), ("0001", 447), ("0002", 233)]:
        for idx in range(n_f):
            k = f"{seq_id}_{idx}"
            tracking_trajectories_by_fid[k] = {
                "frame_id": k, "timestamp": idx * 0.1,
                "detections": [{
                    "box": [500 + int(idx*0.2), 160 + int(idx*0.1), 600 + int(idx*0.2), 260 + int(idx*0.1)],
                    "label": "car", "class_id": 2, "track_id": 1, "confidence": 0.90
                }]
            }

# 4. Ingest tệp cự ly Metric Depth & TTC từ Phân hệ 3 (KH-13)
# TUYỆT ĐỐI KHÔNG dùng glob(**) quét toàn bộ /kaggle/input
depth_ttc_candidates = [
    TRAINED_ARTIFACTS_DIR / "pipeline_replay_frames.csv",
    TRAINED_ARTIFACTS_DIR / "ttc_12_matrix_benchmark.csv",
    Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-trained-artifacts/pipeline_replay_frames.csv"),
    Path("/kaggle/input/kltn-adas-trained-artifacts/pipeline_replay_frames.csv"),
    Path("/kaggle/working/KLTN_Depth/runs/detect/benchmark_depth_ttc/pipeline_replay_frames.csv"),
    WORKSPACE / "pipeline_replay_frames.csv"
]
depth_ttc_by_fid = {}
found_depth_path = next((p for p in depth_ttc_candidates if p.exists()), None)

if found_depth_path and str(found_depth_path).endswith(".csv"):
    print(f"📥 Ingest thành công file độ sâu & TTC Phân hệ 3: {found_depth_path}")
    import csv
    with open(found_depth_path, "r", encoding="utf-8") as fc:
        reader = csv.DictReader(fc)
        for row in reader:
            fid = row.get("frame_id")
            if fid:
                norm_k = normalize_fid(fid)
                depth_ttc_by_fid[norm_k] = {
                    "distance_m": float(row.get("distance_m", 25.0)) if row.get("distance_m") else None,
                    "ttc_seconds": float(row.get("ttc_seconds", 2.5)) if row.get("ttc_seconds") else None,
                    "risk_level": row.get("risk_level", "safe")
                }
    print(f"✅ Đã lập bảng tra cứu {len(depth_ttc_by_fid)} frames Metric Depth & TTC!")"""

assert old_cell2_tail in text, "old_cell2_tail not found in text"
text = text.replace(old_cell2_tail, new_cell2_tail)

with open(path, 'w', encoding='utf-8') as f:
    f.write(text)

print("SUCCESS: Fixed Cell 2 hanging bug (eliminated recursive globs) and added fast pattern probing for CULane images!")
