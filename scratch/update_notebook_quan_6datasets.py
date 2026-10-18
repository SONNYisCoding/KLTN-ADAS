path = r'e:\KLTN-ADAS\reference_quan\THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md'

with open(path, 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Update Section 3: Exact 6 Kaggle Datasets Table
old_sec3_start = "## 3. Danh Sách 5 Kaggle Input Datasets Đính Kèm Chính Thức (Official Multi-Dataset Layout)"
old_sec3_end = "## 4. Chi Tiết 8 Cells Thực Thi 100% Python Chuẩn Mực"

new_sec3 = """## 3. Danh Sách 6 Kaggle Input Datasets Đính Kèm Chính Thức (Official Multi-Dataset Layout)

Để vận hành trọn vẹn 100% dữ liệu thực tế và xuất đủ các deliverables (`QU-07` đến `QU-14`), Notebook Phân hệ 2 đính kèm đúng **6 Kaggle Datasets chính thức** đã kích hoạt thành công trên Kaggle Kernel `KLTN_LANE_DETECTION`:

| STT | Tên Kaggle Dataset | Đường dẫn chính thức trên Kaggle | Thành phần bên trong | Vai trò trong Notebook |
| :---: | :--- | :--- | :--- | :--- |
| **1** | **`CULane`** (Manideep Sridhara) | `/kaggle/input/datasets/manideep1108/culane/CULane`<br>hoặc `/kaggle/input/culane/CULane` | 46.06 GB (507k files): Đủ 6 thư mục `driver_23_30frame` đến `driver_193_90frame`, `laneseg_label_w16`, `list`, `annotations_new` | Cung cấp toàn bộ 100% kho ảnh và video frame gốc của CULane Benchmark phục vụ kiểm thử thị giác và đo đạc Line IoU (Cell 2, Cell 3, Cell 5). |
| **2** | **`kltn-adas-baseline-models`** | `/kaggle/input/datasets/sonnyiscoding/kltn-adas-baseline-models`<br>hoặc `/kaggle/input/kltn-adas-baseline-models` | `culane_res18.pth` (~53.4 MB), `depth_anything_v2_metric_vkitti_vits.pth`, `yolov10s.pt`, `SHA256SUMS.txt` | Cung cấp trọng số Deep Learning offline cho mô hình UFLDv2 ResNet-18 (Cell 2, Cell 6). |
| **3** | **`kltn-adas-culane-split`** | `/kaggle/input/datasets/sonnyiscoding/kltn-adas-culane-split`<br>hoặc `/kaggle/input/kltn-adas-culane-split` | `culane_split_cache.json`, 9 kịch bản kiểm thử CULane (`test0_normal.txt` -> `test8_night.txt`), `test.txt`, `train.txt`, `val.txt`, `dataset_manifest.json`, `SHA256SUMS.txt`, `README.md` | Cung cấp metadata cache O(1) và danh sách phân tách 9 kịch bản kiểm thử CULane (Cell 2, Cell 3, Cell 5). |
| **4** | **`kltn-adas-integration-data`** | `/kaggle/input/datasets/sonnyiscoding/kltn-adas-integration-data`<br>hoặc `/kaggle/input/kltn-adas-integration-data` | `canonical/Integration/kitti_tracking_full_cache.json`, `canonical/KITTI/Tracking/` (18 chuỗi, 6.551 frames) | Cung cấp toàn bộ video hình ảnh thực tế KITTI Tracking (834 frames cho 3 sequence 0000, 0001, 0002) để chạy Master Replay & Render MP4 (Cell 2, Cell 7). |
| **5** | **`kltn-adas-trained-artifacts`** | `/kaggle/input/datasets/sonnyiscoding/kltn-adas-trained-artifacts`<br>hoặc `/kaggle/input/kltn-adas-trained-artifacts` | `benchmark_yolov10s/trajectories_yolov10s.jsonl`, `pipeline_replay_frames.jsonl`, các bảng Pareto / Ablation report | Cung cấp kết quả bám vết thực tế của Phân hệ 1 và dữ liệu downstream cự ly / TTC để kiểm thử nối tầng liên phân hệ (Cell 2, Cell 7). |
| **6** | **`kltn-adas-source-bundle`** | `/kaggle/input/datasets/sonnyiscoding/kltn-adas-source-bundle`<br>hoặc `/kaggle/input/kltn-adas-source-bundle` | `FULL_SOURCE_BUNDLE.md` | Giải nén tự động package mã nguồn chuẩn `adas_baselines` vào `WORKSPACE` (Cell 1). |

---

"""

idx_start = text.find(old_sec3_start)
idx_end = text.find(old_sec3_end)
assert idx_start != -1 and idx_end != -1, "Cannot find Section 3 markers"
text = text[:idx_start] + new_sec3 + text[idx_end:]

# 2. Update Cell 1: Environment & dataset roots setup
old_cell1_print = """print("=" * 85)
print("🚀 [CELL 1] THIẾT LẬP HẠ TẦNG THỰC NGHIỆM PHÂN HỆ 2 (LANE DETECTION & INTEGRATION)")
print("=" * 85)
print(f"  • WORKSPACE      : {WORKSPACE.resolve()}")
print(f"  • DRY_RUN        : {DRY_RUN}")
print(f"  • Device         : {DEVICE} ({torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'})")
print(f"  • Precision      : {'Pure FP16 Tensor Cores' if USE_FP16 else 'FP32 Standard'}")
if torch.cuda.is_available():
    print(f"  • Total VRAM     : {torch.cuda.get_device_properties(0).total_memory / (1024**2):.1f} MB")
print("=" * 85)"""

new_cell1_print = """print("=" * 85)
print("🚀 [CELL 1] THIẾT LẬP HẠ TẦNG THỰC NGHIỆM PHÂN HỆ 2 (LANE DETECTION & INTEGRATION)")
print("=" * 85)
print(f"  • WORKSPACE      : {WORKSPACE.resolve()}")
print(f"  • DRY_RUN        : {DRY_RUN}")
print(f"  • Device         : {DEVICE} ({torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'})")
print(f"  • Precision      : {'Pure FP16 Tensor Cores' if USE_FP16 else 'FP32 Standard'}")
if torch.cuda.is_available():
    print(f"  • Total VRAM     : {torch.cuda.get_device_properties(0).total_memory / (1024**2):.1f} MB")
print("=" * 85)

# Cấu hình đường dẫn 6 Kaggle Datasets chính thức
CULANE_DATASET_ROOT = Path("/kaggle/input/datasets/manideep1108/culane/CULane")
if not CULANE_DATASET_ROOT.exists():
    for alt_p in [Path("/kaggle/input/culane/CULane"), Path("/kaggle/input/datasets/manideep1108/culane"), Path("/kaggle/input/culane")]:
        if alt_p.exists():
            CULANE_DATASET_ROOT = alt_p
            break

BASELINE_MODELS_DIR = Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-baseline-models")
if not BASELINE_MODELS_DIR.exists():
    BASELINE_MODELS_DIR = Path("/kaggle/input/kltn-adas-baseline-models")

CULANE_SPLIT_DIR = Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-culane-split")
if not CULANE_SPLIT_DIR.exists():
    CULANE_SPLIT_DIR = Path("/kaggle/input/kltn-adas-culane-split")

INTEGRATION_DIR = Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-integration-data")
if not INTEGRATION_DIR.exists():
    INTEGRATION_DIR = Path("/kaggle/input/kltn-adas-integration-data")

TRAINED_ARTIFACTS_DIR = Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-trained-artifacts")
if not TRAINED_ARTIFACTS_DIR.exists():
    TRAINED_ARTIFACTS_DIR = Path("/kaggle/input/kltn-adas-trained-artifacts")

print("📂 ĐƯỜNG DẪN 6 DATASETS ĐÍNH KÈM:")
print(f"  1. CULane Images (46GB) : {CULANE_DATASET_ROOT} (Tồn tại: {CULANE_DATASET_ROOT.exists()})")
print(f"  2. Baseline Models      : {BASELINE_MODELS_DIR} (Tồn tại: {BASELINE_MODELS_DIR.exists()})")
print(f"  3. CULane Split & Cache : {CULANE_SPLIT_DIR} (Tồn tại: {CULANE_SPLIT_DIR.exists()})")
print(f"  4. Integration Data     : {INTEGRATION_DIR} (Tồn tại: {INTEGRATION_DIR.exists()})")
print(f"  5. Trained Artifacts    : {TRAINED_ARTIFACTS_DIR} (Tồn tại: {TRAINED_ARTIFACTS_DIR.exists()})")
print(f"  6. Source Bundle        : /kaggle/input/.../kltn-adas-source-bundle")
print("=" * 85)"""

assert old_cell1_print in text, "old_cell1_print not found"
text = text.replace(old_cell1_print, new_cell1_print)

# 3. Update Cell 2: CULane image discovery & resolution
old_cell2_body = """# 2. Quét tập dữ liệu CULane 9 Scenarios & KITTI Tracking Metadata Cache
culane_samples = {sc: [] for sc in CULANE_SCENARIOS}
kitti_tracking_cache = None

if DRY_RUN:
    print("ℹ️ Chế độ DRY_RUN = True: Khởi tạo dữ liệu giả lập ngắn (5 mẫu/kịch bản) để kiểm tra cú pháp.")
    for sc in CULANE_SCENARIOS:
        culane_samples[sc] = [f"simulated_culane_{sc}_{i:04d}.jpg" for i in range(5)]
else:
    # A. Ưu tiên nạp CULane từ culane_split_cache.json (Dataset kltn-adas-culane-split)
    culane_cache_candidates = [
        Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-culane-split/culane_split_cache.json"),
        Path("/kaggle/input/kltn-adas-culane-split/culane_split_cache.json"),
        WORKSPACE / "data" / "culane_split_cache.json",
        Path("culane_split_cache.json")
    ] + list(Path("/kaggle/input").rglob("culane_split_cache.json"))
    found_culane_cache = next((p for p in culane_cache_candidates if p.exists()), None)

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
        # Kiểm tra danh sách tệp .txt trong dataset
        culane_candidates = [
            Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-culane-split"),
            Path("/kaggle/input/kltn-adas-culane-split"),
            WORKSPACE / "data" / "CULane"
        ]
        CULANE_ROOT = next((p for p in culane_candidates if p.exists()), None)
        if CULANE_ROOT:
            print(f"🔍 Quét tập dữ liệu CULane từ thư mục: {CULANE_ROOT}")
            list_dir = CULANE_ROOT / "list" / "test_split" if (CULANE_ROOT / "list" / "test_split").exists() else CULANE_ROOT
            alias_map = {
                "normal": "test0_normal.txt", "crowded": "test1_crowd.txt",
                "dazzle_light": "test2_hlight.txt", "shadow": "test3_shadow.txt",
                "no_line": "test4_noline.txt", "arrow": "test5_arrow.txt",
                "curve": "test6_curve.txt", "crossroad": "test7_cross.txt",
                "night": "test8_night.txt"
            }
            for sc in CULANE_SCENARIOS:
                f_name = alias_map.get(sc, f"{sc}.txt")
                sc_file = list_dir / f_name
                if sc_file.exists():
                    with open(sc_file, "r", encoding="utf-8") as f:
                        culane_samples[sc] = [line.strip() for line in f if line.strip()]
        
        # Cơ chế Fail Fast (Quy tắc chống nạp giả lập âm thầm)
        total_found_samples = sum(len(v) for v in culane_samples.values())
        if total_found_samples == 0:
            raise FileNotFoundError(
                "❌ [FAIL FAST] Không tìm thấy dữ liệu CULane hoặc file culane_split_cache.json! "
                "Vui lòng gắn dataset /kaggle/input/datasets/sonnyiscoding/kltn-adas-culane-split vào Notebook."
            )"""

new_cell2_body = """# 2. Quét tập dữ liệu CULane 9 Scenarios & Ghép Nối Ảnh Thật (Dataset CULane 46GB)
culane_samples = {sc: [] for sc in CULANE_SCENARIOS}
culane_image_files = {sc: [] for sc in CULANE_SCENARIOS}
kitti_tracking_cache = None

if DRY_RUN:
    print("ℹ️ Chế độ DRY_RUN = True: Khởi tạo dữ liệu giả lập ngắn (5 mẫu/kịch bản) để kiểm tra cú pháp.")
    for sc in CULANE_SCENARIOS:
        culane_samples[sc] = [f"simulated_culane_{sc}_{i:04d}.jpg" for i in range(5)]
else:
    # A. Nạp danh sách mẫu từ culane_split_cache.json (Dataset kltn-adas-culane-split)
    culane_cache_candidates = [
        CULANE_SPLIT_DIR / "culane_split_cache.json",
        Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-culane-split/culane_split_cache.json"),
        Path("/kaggle/input/kltn-adas-culane-split/culane_split_cache.json"),
        WORKSPACE / "data" / "culane_split_cache.json",
        Path("culane_split_cache.json")
    ]
    found_culane_cache = next((p for p in culane_cache_candidates if p.exists()), None)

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
        # Nạp trực tiếp từ các file .txt trong CULANE_SPLIT_DIR hoặc thư mục list của CULane
        list_dirs = [CULANE_SPLIT_DIR, CULANE_DATASET_ROOT / "list"]
        alias_map = {
            "normal": "test0_normal.txt", "crowded": "test1_crowd.txt",
            "dazzle_light": "test2_hlight.txt", "shadow": "test3_shadow.txt",
            "no_line": "test4_noline.txt", "arrow": "test5_arrow.txt",
            "curve": "test6_curve.txt", "crossroad": "test7_cross.txt",
            "night": "test8_night.txt"
        }
        for l_dir in list_dirs:
            if l_dir.exists():
                for sc in CULANE_SCENARIOS:
                    if not culane_samples[sc]:
                        f_name = alias_map.get(sc, f"{sc}.txt")
                        sc_file = l_dir / f_name
                        if sc_file.exists():
                            with open(sc_file, "r", encoding="utf-8") as f:
                                culane_samples[sc] = [line.strip() for line in f if line.strip()]

    # Ghép nối đường dẫn ảnh thực tế từ CULane Dataset (46.06 GB)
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
        )"""

assert old_cell2_body in text, "old_cell2_body not found"
text = text.replace(old_cell2_body, new_cell2_body)

with open(path, 'w', encoding='utf-8') as f:
    f.write(text)

print("SUCCESS: Updated THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md with 6 Kaggle Datasets.")
