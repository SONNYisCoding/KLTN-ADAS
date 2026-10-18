path = r'e:\KLTN-ADAS\reference_quan\THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md'

with open(path, 'r', encoding='utf-8') as f:
    text = f.read()

old_cell7_fallback = """# 2. Fallback quét đĩa truyền thống nếu chưa có cache
if not tracking_seqs and not DRY_RUN:
    kitti_patterns = [
        "/kaggle/input/kltn-adas-integration-data/canonical/KITTI/Tracking/training/image_02/*",
        "/kaggle/input/**/canonical/KITTI/Tracking/training/image_02/*",
        "/kaggle/input/**/image_02/*"
    ]
    for pat in kitti_patterns:
        found = [d for d in glob.glob(pat, recursive=True) if os.path.isdir(d)]
        target_keys = ["0000", "0001", "0002"] if ACTIVE_REPLAY_SEQUENCES != "all" else [os.path.basename(d) for d in found]
        target_seqs = [d for d in found if os.path.basename(d) in target_keys]
        if target_seqs:
            tracking_seqs = sorted(target_seqs)
            break"""

new_cell7_fallback = """# 2. Fallback quét thư mục nếu chưa có cache (TUYỆT ĐỐI KHÔNG dùng glob(**) tránh duyệt 507k file CULane)
if not tracking_seqs and not DRY_RUN:
    kitti_candidate_dirs = [
        INTEGRATION_DIR / "canonical" / "KITTI" / "Tracking" / "training" / "image_02",
        Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-integration-data/canonical/KITTI/Tracking/training/image_02"),
        Path("/kaggle/input/kltn-adas-integration-data/canonical/KITTI/Tracking/training/image_02")
    ]
    for kd in kitti_candidate_dirs:
        if kd.exists():
            target_keys = ["0000", "0001", "0002"] if ACTIVE_REPLAY_SEQUENCES != "all" else [p.name for p in kd.iterdir() if p.is_dir()]
            found = [str(kd / s) for s in target_keys if (kd / s).exists()]
            if found:
                tracking_seqs = sorted(found)
                break"""

assert old_cell7_fallback in text, "old_cell7_fallback not found"
text = text.replace(old_cell7_fallback, new_cell7_fallback)

with open(path, 'w', encoding='utf-8') as f:
    f.write(text)

print("SUCCESS: Removed recursive glob from Cell 7 fallback.")
