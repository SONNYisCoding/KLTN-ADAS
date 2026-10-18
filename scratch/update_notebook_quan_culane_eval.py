# Script cập nhật reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md
# Tích hợp kiến trúc Phương án A: kltn-adas-culane-eval (~2GB) thay thế CULane 46GB
import re
from pathlib import Path

target_file = Path(r"e:\KLTN-ADAS\reference_quan\THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md")
content = target_file.read_text(encoding="utf-8")

# 1. Cập nhật Mục 3: Bảng danh sách Kaggle Input Datasets
old_sec3 = """## 3. Danh Sách 6 Kaggle Input Datasets Đính Kèm Chính Thức (Official Multi-Dataset Layout)

Để vận hành trọn vẹn 100% dữ liệu thực tế và xuất đủ các deliverables (`QU-07` đến `QU-14`), Notebook Phân hệ 2 đính kèm đúng **6 Kaggle Datasets chính thức** đã kích hoạt thành công trên Kaggle Kernel `KLTN_LANE_DETECTION`:

| STT | Tên Kaggle Dataset | Đường dẫn chính thức trên Kaggle | Thành phần bên trong | Vai trò trong Notebook |
| :---: | :--- | :--- | :--- | :--- |
| **1** | **`CULane`** (Manideep Sridhara) | `/kaggle/input/datasets/manideep1108/culane/CULane`<br>hoặc `/kaggle/input/culane/CULane` | 46.06 GB (507k files): Đủ 6 thư mục `driver_23_30frame` đến `driver_193_90frame`, `laneseg_label_w16`, `list`, `annotations_new` | Cung cấp toàn bộ 100% kho ảnh và video frame gốc của CULane Benchmark phục vụ kiểm thử thị giác và đo đạc Line IoU (Cell 2, Cell 3, Cell 5). |
| **2** | **`kltn-adas-baseline-models`** | `/kaggle/input/datasets/sonnyiscoding/kltn-adas-baseline-models`<br>hoặc `/kaggle/input/kltn-adas-baseline-models` | `culane_res18.pth` (~53.4 MB), `depth_anything_v2_metric_vkitti_vits.pth`, `yolov10s.pt`, `SHA256SUMS.txt` | Cung cấp trọng số Deep Learning offline cho mô hình UFLDv2 ResNet-18 (Cell 2, Cell 6). |
| **3** | **`kltn-adas-culane-split`** | `/kaggle/input/datasets/sonnyiscoding/kltn-adas-culane-split`<br>hoặc `/kaggle/input/kltn-adas-culane-split` | `culane_split_cache.json`, 9 kịch bản kiểm thử CULane (`test0_normal.txt` -> `test8_night.txt`), `test.txt`, `train.txt`, `val.txt`, `dataset_manifest.json`, `SHA256SUMS.txt`, `README.md` | Cung cấp metadata cache O(1) và danh sách phân tách 9 kịch bản kiểm thử CULane (Cell 2, Cell 3, Cell 5). |
| **4** | **`kltn-adas-integration-data`** | `/kaggle/input/datasets/sonnyiscoding/kltn-adas-integration-data`<br>hoặc `/kaggle/input/kltn-adas-integration-data` | `canonical/Integration/kitti_tracking_full_cache.json`, `canonical/KITTI/Tracking/` (18 chuỗi, 6.551 frames) | Cung cấp toàn bộ video hình ảnh thực tế KITTI Tracking (834 frames cho 3 sequence 0000, 0001, 0002) để chạy Master Replay & Render MP4 (Cell 2, Cell 7). |
| **5** | **`kltn-adas-trained-artifacts`** | `/kaggle/input/datasets/sonnyiscoding/kltn-adas-trained-artifacts`<br>hoặc `/kaggle/input/kltn-adas-trained-artifacts` | `benchmark_yolov10s/trajectories_yolov10s.jsonl`, `pipeline_replay_frames.jsonl`, các bảng Pareto / Ablation report | Cung cấp kết quả bám vết thực tế của Phân hệ 1 và dữ liệu downstream cự ly / TTC để kiểm thử nối tầng liên phân hệ (Cell 2, Cell 7). |
| **6** | **`kltn-adas-source-bundle`** | `/kaggle/input/datasets/sonnyiscoding/kltn-adas-source-bundle`<br>hoặc `/kaggle/input/kltn-adas-source-bundle` | `FULL_SOURCE_BUNDLE.md` | Giải nén tự động package mã nguồn chuẩn `adas_baselines` vào `WORKSPACE` (Cell 1). |"""

new_sec3 = """## 3. Danh Sách Kaggle Input Datasets Đính Kèm Chính Thức (Kiến Trúc Tối Ưu Phương Án A)

Nhằm giải quyết triệt để lỗi nghẽn tầng mount FUSE (`status code 70`) do dataset CULane 46GB chứa tới 507.000 files gây ra, hệ thống áp dụng **Phương án A: Dataset CULane Evaluation Sạch (~2 GB)**. Notebook Phân hệ 2 đính kèm các Kaggle Datasets chính thức được quy hoạch tinh gọn:

| STT | Tên Kaggle Dataset | Đường dẫn chính thức trên Kaggle | Thành phần bên trong | Vai trò trong Notebook |
| :---: | :--- | :--- | :--- | :--- |
| **1** | **`kltn-adas-culane-eval`**<br>*(Khuyên dùng - Chuẩn mới)* | `/kaggle/input/datasets/sonnyiscoding/kltn-adas-culane-eval`<br>hoặc `/kaggle/input/kltn-adas-culane-eval` | ~2.0 GB (9.675 files): Chứa trọn vẹn tập Validation (9.675 ảnh), 100% nhãn `.lines.txt`, 9 danh sách kịch bản trong `list/` và `culane_split_cache.json` | Cung cấp toàn bộ dữ liệu CULane thực tế để đánh giá Line IoU 9 kịch bản (Cell 2, Cell 3, Cell 5). Nạp siêu tốc 1 giây, hoàn toàn triệt tiêu lỗi status code 70! |
| *(Phụ)* | *`CULane` + `kltn-adas-culane-split`*<br>*(Cơ chế Fallback tương thích ngược)* | `/kaggle/input/datasets/manideep1108/culane/CULane`<br>và `.../kltn-adas-culane-split` | 46.06 GB (507k files) + metadata split | Tự động nhận diện và sử dụng nếu dataset mới `kltn-adas-culane-eval` chưa hoàn tất khởi tạo. |
| **2** | **`kltn-adas-baseline-models`** | `/kaggle/input/datasets/sonnyiscoding/kltn-adas-baseline-models`<br>hoặc `/kaggle/input/kltn-adas-baseline-models` | `culane_res18.pth` (~53.4 MB), `depth_anything_v2_metric_vkitti_vits.pth`, `yolov10s.pt`, `SHA256SUMS.txt` | Cung cấp trọng số Deep Learning offline cho mô hình UFLDv2 ResNet-18 (Cell 2, Cell 6). |
| **3** | **`kltn-adas-integration-data`** | `/kaggle/input/datasets/sonnyiscoding/kltn-adas-integration-data`<br>hoặc `/kaggle/input/kltn-adas-integration-data` | `canonical/Integration/kitti_tracking_full_cache.json`, `canonical/KITTI/Tracking/` (18 chuỗi, 6.551 frames) | Cung cấp toàn bộ video hình ảnh thực tế KITTI Tracking (834 frames cho 3 sequence 0000, 0001, 0002) để chạy Master Replay & Render MP4 (Cell 2, Cell 7). |
| **4** | **`kltn-adas-trained-artifacts`** | `/kaggle/input/datasets/sonnyiscoding/kltn-adas-trained-artifacts`<br>hoặc `/kaggle/input/kltn-adas-trained-artifacts` | `benchmark_yolov10s/trajectories_yolov10s.jsonl`, `pipeline_replay_frames.jsonl`, các bảng Pareto / Ablation report | Cung cấp kết quả bám vết thực tế của Phân hệ 1 và dữ liệu downstream cự ly / TTC để kiểm thử nối tầng liên phân hệ (Cell 2, Cell 7). |
| **5** | **`kltn-adas-source-bundle`** | `/kaggle/input/datasets/sonnyiscoding/kltn-adas-source-bundle`<br>hoặc `/kaggle/input/kltn-adas-source-bundle` | `FULL_SOURCE_BUNDLE.md` | Giải nén tự động package mã nguồn chuẩn `adas_baselines` vào `WORKSPACE` (Cell 1). |"""

assert old_sec3 in content, "Error: old_sec3 not found in content"
content = content.replace(old_sec3, new_sec3)

# 2. Cập nhật Cell 1: Thêm nhận diện CULANE_EVAL_DIR
old_cell1_ds = """# Cấu hình đường dẫn 6 Kaggle Datasets chính thức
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

new_cell1_ds = """# Cấu hình đường dẫn Datasets chính thức (Phương án A: kltn-adas-culane-eval ~2GB)
# 1. Dataset CULane Evaluation (Ưu tiên dataset sạch kltn-adas-culane-eval ~2GB)
CULANE_EVAL_DIR = None
for alt_eval in [
    Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-culane-eval/kltn-adas-culane-eval"),
    Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-culane-eval"),
    Path("/kaggle/input/kltn-adas-culane-eval/kltn-adas-culane-eval"),
    Path("/kaggle/input/kltn-adas-culane-eval"),
    WORKSPACE / "kltn-adas-culane-eval"
]:
    if alt_eval.exists():
        CULANE_EVAL_DIR = alt_eval
        break

# Fallback sang dataset 46GB gốc nếu dataset mới đang tạo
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

print("📂 ĐƯỜNG DẪN KAGGLE DATASETS:")
if CULANE_EVAL_DIR:
    print(f"  1. CULane Eval (~2GB)   : {CULANE_EVAL_DIR} (Tồn tại: True) ⚡ [PHƯƠNG ÁN A SẠCH]")
else:
    print(f"  1. CULane Images (46GB) : {CULANE_DATASET_ROOT} (Tồn tại: {CULANE_DATASET_ROOT.exists()}) [FALLBACK]")
print(f"  2. Baseline Models      : {BASELINE_MODELS_DIR} (Tồn tại: {BASELINE_MODELS_DIR.exists()})")
print(f"  3. CULane Split & Cache : {CULANE_SPLIT_DIR} (Tồn tại: {CULANE_SPLIT_DIR.exists()})")
print(f"  4. Integration Data     : {INTEGRATION_DIR} (Tồn tại: {INTEGRATION_DIR.exists()})")
print(f"  5. Trained Artifacts    : {TRAINED_ARTIFACTS_DIR} (Tồn tại: {TRAINED_ARTIFACTS_DIR.exists()})")
print(f"  6. Source Bundle        : /kaggle/input/.../kltn-adas-source-bundle")
print("=" * 85)"""

assert old_cell1_ds in content, "Error: old_cell1_ds not found in content"
content = content.replace(old_cell1_ds, new_cell1_ds)

# 3. Cập nhật Cell 2: Tối ưu hóa việc nạp ảnh từ CULANE_EVAL_DIR
old_cell2_load = """    # A. Nạp danh sách mẫu từ culane_split_cache.json (Dataset kltn-adas-culane-split)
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
        )"""

new_cell2_load = """    # A. Nạp danh sách mẫu từ culane_split_cache.json
    culane_cache_candidates = [
        (CULANE_EVAL_DIR / "list" / "culane_split_cache.json") if CULANE_EVAL_DIR else None,
        (CULANE_EVAL_DIR / "culane_split_cache.json") if CULANE_EVAL_DIR else None,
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
        # Nạp trực tiếp từ các file .txt trong CULANE_EVAL_DIR/list hoặc CULANE_SPLIT_DIR
        list_dirs = [
            (CULANE_EVAL_DIR / "list") if CULANE_EVAL_DIR else None,
            CULANE_SPLIT_DIR,
            CULANE_DATASET_ROOT / "list"
        ]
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

    # B. Ghép nối đường dẫn ảnh thực tế (Ưu tiên Phương án A: kltn-adas-culane-eval)
    real_images_found = 0
    if CULANE_EVAL_DIR and CULANE_EVAL_DIR.exists():
        print(f"⚡ [PHƯƠNG ÁN A SẠCH] Đang định vị ảnh từ Dataset kltn-adas-culane-eval: {CULANE_EVAL_DIR}")
        for sc in CULANE_SCENARIOS:
            valid_paths = []
            for rel in culane_samples[sc]:
                rel_clean = rel.lstrip("/").replace("\\\\", "/")
                # Kiểm tra cả 2 dạng đuôi hoa thường (.MP4 vs .mp4)
                cand1 = CULANE_EVAL_DIR / rel_clean
                cand2 = CULANE_EVAL_DIR / rel_clean.replace(".MP4", ".mp4")
                if cand1.exists():
                    valid_paths.append(str(cand1))
                elif cand2.exists():
                    valid_paths.append(str(cand2))
                else:
                    valid_paths.append(str(cand1))
            culane_image_files[sc] = valid_paths
            real_images_found += sum(1 for p in valid_paths if Path(p).exists())
        print(f"✅ Đã định vị thành công {real_images_found:,} tệp ảnh thật từ kltn-adas-culane-eval (Zero I/O Timeout)!")
    elif CULANE_DATASET_ROOT.exists():
        print(f"🖼️ [FALLBACK CULANE 46GB] Đang phân giải đường dẫn ảnh từ CULane gốc: {CULANE_DATASET_ROOT}")
        sample_probe = None
        for sc in CULANE_SCENARIOS:
            if culane_samples[sc]:
                sample_probe = culane_samples[sc][0].lstrip("/").replace("\\\\", "/")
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
        print("⚠️ Chưa tìm thấy dataset ảnh CULane; giữ nguyên danh sách metadata đường dẫn.")

    total_found_samples = sum(len(v) for v in culane_samples.values())
    if total_found_samples == 0:
        raise FileNotFoundError(
            "❌ [FAIL FAST] Không tìm thấy dữ liệu CULane! Vui lòng kiểm tra kltn-adas-culane-eval hoặc kltn-adas-culane-split."
        )"""

assert old_cell2_load in content, "Error: old_cell2_load not found in content"
content = content.replace(old_cell2_load, new_cell2_load)

target_file.write_text(content, encoding="utf-8")
print(f"✅ ĐÃ CẬP NHẬT THÀNH CÔNG: {target_file}")
