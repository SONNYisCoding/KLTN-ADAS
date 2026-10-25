# ==============================================================================
# CELL 2: NẠP CULANE 9 KỊCH BẢN & INGEST QUỸ ĐẠO BÀN GIAO (PHÂN HỆ 1 & PHÂN HỆ 3)
# ==============================================================================
# Áp dụng bài học kinh nghiệm: Khớp nối 100% frame_id bằng hàm normalize_fid()

print("=" * 85)
print(f"🚀 [CELL 2] TỰ ĐỘNG KHÁM PHÁ DỮ LIỆU CULANE & INGEST DOWNSTREAM (DRY_RUN = {DRY_RUN})")
print("=" * 85)

# 1. Hàm chuẩn hóa frame_id triệt tiêu lỗi lệch padding 0
def normalize_fid(fid_val):
    """Chuẩn hóa mọi biến thể frame_id ('0000_0', '0000_00000') về dạng chuẩn 'seq_index'."""
    s = str(fid_val).strip()
    parts = s.split("_")
    if len(parts) >= 2:
        try:
            seq = parts[0]
            idx = int(parts[1])
            return f"{seq}_{idx}"
        except ValueError:
            pass
    return s

# 2. Quét tập dữ liệu CULane 9 Scenarios & Ghép Nối Ảnh Thật (Dataset CULane 46GB)
culane_samples = {sc: [] for sc in CULANE_SCENARIOS}
culane_image_files = {sc: [] for sc in CULANE_SCENARIOS}
kitti_tracking_cache = None

if DRY_RUN:
    print("ℹ️ Chế độ DRY_RUN = True: Khởi tạo dữ liệu giả lập ngắn (5 mẫu/kịch bản) để kiểm tra cú pháp.")
    for sc in CULANE_SCENARIOS:
        culane_samples[sc] = [f"simulated_culane_{sc}_{i:04d}.jpg" for i in range(5)]
else:
    # A. Nạp danh sách mẫu từ culane_split_cache.json hoặc danh mục list
    culane_cache_candidates = [
        (CULANE_EVAL_LIST_DIR / "culane_split_cache.json") if CULANE_EVAL_LIST_DIR else None,
        CULANE_SPLIT_DIR / "culane_split_cache.json",
        Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-culane-split/culane_split_cache.json"),
        Path("/kaggle/input/kltn-adas-culane-split/culane_split_cache.json"),
        WORKSPACE / "data" / "culane_split_cache.json",
        Path("culane_split_cache.json")
    ]
    found_culane_cache = next((p for p in culane_cache_candidates if p and p.exists()), None)

    if found_culane_cache:
        print(f"⚡ [METADATA CACHE] Phát hiện culane_split_cache.json: {found_culane_cache}")
        with open(found_culane_cache, "r", encoding="utf-8") as f:
            c_data = json.load(f)
            sc_dict = c_data.get("scenarios", {})
            for sc in CULANE_SCENARIOS:
                if sc in sc_dict:
                    culane_samples[sc] = sc_dict[sc].get("samples", [])
                elif sc == "crowded" and "crowd" in sc_dict:
                    culane_samples[sc] = sc_dict["crowd"].get("samples", [])
                elif sc == "dazzle_light" and "hlight" in sc_dict:
                    culane_samples[sc] = sc_dict["hlight"].get("samples", [])
    else:
        # Nạp trực tiếp từ các file .txt trong CULANE_EVAL_LIST_DIR hoặc CULANE_SPLIT_DIR
        list_dirs = [CULANE_EVAL_LIST_DIR, CULANE_SPLIT_DIR, CULANE_DATASET_ROOT / "list"]
        list_dirs = [d for d in list_dirs if d and d.exists()]
        alias_map = {
            "normal": "test0_normal.txt", "crowded": "test1_crowd.txt",
            "dazzle_light": "test2_hlight.txt", "shadow": "test3_shadow.txt",
            "no_line": "test4_noline.txt", "arrow": "test5_arrow.txt",
            "curve": "test6_curve.txt", "crossroad": "test7_cross.txt",
            "night": "test8_night.txt"
        }
        for l_dir in list_dirs:
            for sc in CULANE_SCENARIOS:
                if not culane_samples[sc]:
                    f_name = alias_map.get(sc, f"{sc}.txt")
                    sc_file = l_dir / f_name
                    if sc_file.exists():
                        with open(sc_file, "r", encoding="utf-8") as f:
                            culane_samples[sc] = [line.strip() for line in f if line.strip()]

    # B. Ghép nối đường dẫn ảnh thực tế từ CULANE_EVAL_IMG_DIR (Xác thực qua ảnh thực tế)
    real_images_found = 0
    if CULANE_EVAL_IMG_DIR and CULANE_EVAL_IMG_DIR.exists():
        print(f"⚡ [XÁC THỰC THỰC TẾ] Đang định vị ảnh từ CULANE_EVAL_IMG_DIR: {CULANE_EVAL_IMG_DIR}")
        for sc in CULANE_SCENARIOS:
            valid_paths = []
            for rel in culane_samples[sc]:
                rel_clean = rel.lstrip("/").replace("\\", "/")
                # Kiểm tra các biến thể đường dẫn khả dĩ
                cand1 = CULANE_EVAL_IMG_DIR / rel_clean
                cand2 = CULANE_EVAL_IMG_DIR / rel_clean.replace(".MP4", ".mp4")
                cand3 = CULANE_EVAL_IMG_DIR / rel_clean.replace(".mp4", ".MP4")
                cand4 = CULANE_EVAL_IMG_DIR / "kltn-adas-culane-eval" / rel_clean
                cand5 = CULANE_EVAL_IMG_DIR / "kltn-adas-culane-eval" / rel_clean.replace(".MP4", ".mp4")
                if cand1.exists():
                    valid_paths.append(str(cand1))
                elif cand2.exists():
                    valid_paths.append(str(cand2))
                elif cand3.exists():
                    valid_paths.append(str(cand3))
                elif cand4.exists():
                    valid_paths.append(str(cand4))
                elif cand5.exists():
                    valid_paths.append(str(cand5))
                # Tuyệt đối CẤM gán đường dẫn ảo khi không tìm thấy file!
            culane_image_files[sc] = valid_paths
            real_images_found += len(valid_paths)
        print(f"📦 [TỔNG KẾT CULANE] Đã định vị thành công {real_images_found:,}/34,680 tệp ảnh thật cho 9 kịch bản CULane!")
    elif CULANE_DATASET_ROOT.exists():
        print(f"🖼️ [FALLBACK CULANE 46GB] Đang phân giải đường dẫn ảnh từ CULane gốc: {CULANE_DATASET_ROOT}")
        sample_probe = None
        for sc in CULANE_SCENARIOS:
            if culane_samples[sc]:
                sample_probe = culane_samples[sc][0].lstrip("/").replace("\\", "/")
                break
        
        path_transform = None
        if sample_probe:
            parts = sample_probe.split("/")
            d_name = parts[0]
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
        
        for sc in CULANE_SCENARIOS:
            valid_paths = []
            for rel in culane_samples[sc]:
                rel_clean = rel.lstrip("/").replace("\\", "/")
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
                if full_p.exists():
                    valid_paths.append(str(full_p))
            culane_image_files[sc] = valid_paths
            real_images_found += len(valid_paths)
        print(f"✅ Đã định vị thành công {real_images_found:,} tệp ảnh thật CULane sẵn sàng cho suy luận Deep Learning!")
    else:
        print("⚠️ Không tìm thấy thư mục ảnh CULane trên hệ thống!")

    # CƠ CHẾ FAIL-FAST NGHIÊM NGẶT (TUÂN THỦ RULE 1 & RULE 5.1)
    if not DRY_RUN:
        if real_images_found == 0:
            raise FileNotFoundError(
                "❌ [FAIL FAST] Không tìm thấy bất kỳ tệp ảnh CULane thật nào trên đĩa! "
                f"Đã quét 9 kịch bản nhưng real_images_found = 0. "
                "Vui lòng tạo/cập nhật Dataset 'kltn-adas-culane-eval' bản đầy đủ (44.355 ảnh bao gồm cả 9 kịch bản test) "
                "bằng cách chạy NOTEBOOK_TRICH_XUAT_VA_DONG_GOI_CULANE_EVAL trên Kaggle (CPU)."
            )
        elif real_images_found < 34680:
            print(f"⚠️ [CẢNH BÁO THIẾU ẢNH] Chỉ tìm thấy {real_images_found:,}/34,680 ảnh của 9 kịch bản test CULane!")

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
    print(f"\n📥 Ingest thành công file quỹ đạo Phân hệ 1: {found_traj_path}")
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
    if not DRY_RUN:
        raise FileNotFoundError(
            "❌ [FAIL FAST] Không tìm thấy file quỹ đạo trajectories_yolov10s.jsonl từ Phân hệ 1! "
            "Vui lòng kiểm tra dataset 'kltn-adas-trained-artifacts' hoặc thư mục runs/detect/benchmark_yolov10s."
        )
    print("\nℹ️ [DRY_RUN = True] Khởi tạo dữ liệu mẫu 5 frames để kiểm thử cú pháp...")
    for idx in range(5):
        k = f"0000_{idx}"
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
    print(f"✅ Đã lập bảng tra cứu {len(depth_ttc_by_fid)} frames Metric Depth & TTC!")
else:
    if not DRY_RUN:
        raise FileNotFoundError(
            "❌ [FAIL FAST] Không tìm thấy tệp pipeline_replay_frames.csv từ Phân hệ 3! "
            "Vui lòng kiểm tra dataset 'kltn-adas-trained-artifacts' hoặc thư mục runs/detect/benchmark_depth_ttc."
        )
    print("ℹ️ [DRY_RUN = True] Khởi tạo dữ liệu mẫu 5 frames để kiểm thử cú pháp...")
    for idx in range(5):
        k = f"0000_{idx}"
        depth_ttc_by_fid[k] = {"distance_m": 25.0, "ttc_seconds": 2.5, "risk_level": "safe"}

print("=" * 85)
print("🎉 [CELL 2 SUCCESS] Handoff liên kết 3 phân hệ đã sẵn sàng 100%!")
print("=" * 85)