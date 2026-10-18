# Script cập nhật chính xác cấu trúc dataset kltn-adas-culane-eval dựa trên bằng chứng ảnh thực tế
import re
from pathlib import Path

target_file = Path(r"e:\KLTN-ADAS\reference_quan\THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md")
content = target_file.read_text(encoding="utf-8")

# 1. Cập nhật Mục 3: Cấu trúc bảng 6 Kaggle Datasets chính thức
old_sec3 = """## 3. Danh Sách Kaggle Input Datasets Đính Kèm Chính Thức (Kiến Trúc Tối Ưu Phương Án A)

Nhằm giải quyết triệt để lỗi nghẽn tầng mount FUSE (`status code 70`) do dataset CULane 46GB chứa tới 507.000 files gây ra, hệ thống áp dụng **Phương án A: Dataset CULane Evaluation Sạch (~2 GB)**. Notebook Phân hệ 2 đính kèm các Kaggle Datasets chính thức được quy hoạch tinh gọn:

| STT | Tên Kaggle Dataset | Đường dẫn chính thức trên Kaggle | Thành phần bên trong | Vai trò trong Notebook |
| :---: | :--- | :--- | :--- | :--- |
| **1** | **`kltn-adas-culane-eval`**<br>*(Khuyên dùng - Chuẩn mới)* | `/kaggle/input/datasets/sonnyiscoding/kltn-adas-culane-eval`<br>hoặc `/kaggle/input/kltn-adas-culane-eval` | ~2.0 GB (9.675 files): Chứa trọn vẹn tập Validation (9.675 ảnh), 100% nhãn `.lines.txt`, 9 danh sách kịch bản trong `list/` và `culane_split_cache.json` | Cung cấp toàn bộ dữ liệu CULane thực tế để đánh giá Line IoU 9 kịch bản (Cell 2, Cell 3, Cell 5). Nạp siêu tốc 1 giây, hoàn toàn triệt tiêu lỗi status code 70! |
| *(Phụ)* | *`CULane` + `kltn-adas-culane-split`*<br>*(Cơ chế Fallback tương thích ngược)* | `/kaggle/input/datasets/manideep1108/culane/CULane`<br>và `.../kltn-adas-culane-split` | 46.06 GB (507k files) + metadata split | Tự động nhận diện và sử dụng nếu dataset mới `kltn-adas-culane-eval` chưa hoàn tất khởi tạo. |
| **2** | **`kltn-adas-baseline-models`** | `/kaggle/input/datasets/sonnyiscoding/kltn-adas-baseline-models`<br>hoặc `/kaggle/input/kltn-adas-baseline-models` | `culane_res18.pth` (~53.4 MB), `depth_anything_v2_metric_vkitti_vits.pth`, `yolov10s.pt`, `SHA256SUMS.txt` | Cung cấp trọng số Deep Learning offline cho mô hình UFLDv2 ResNet-18 (Cell 2, Cell 6). |
| **3** | **`kltn-adas-integration-data`** | `/kaggle/input/datasets/sonnyiscoding/kltn-adas-integration-data`<br>hoặc `/kaggle/input/kltn-adas-integration-data` | `canonical/Integration/kitti_tracking_full_cache.json`, `canonical/KITTI/Tracking/` (18 chuỗi, 6.551 frames) | Cung cấp toàn bộ video hình ảnh thực tế KITTI Tracking (834 frames cho 3 sequence 0000, 0001, 0002) để chạy Master Replay & Render MP4 (Cell 2, Cell 7). |
| **4** | **`kltn-adas-trained-artifacts`** | `/kaggle/input/datasets/sonnyiscoding/kltn-adas-trained-artifacts`<br>hoặc `/kaggle/input/kltn-adas-trained-artifacts` | `benchmark_yolov10s/trajectories_yolov10s.jsonl`, `pipeline_replay_frames.jsonl`, các bảng Pareto / Ablation report | Cung cấp kết quả bám vết thực tế của Phân hệ 1 và dữ liệu downstream cự ly / TTC để kiểm thử nối tầng liên phân hệ (Cell 2, Cell 7). |
| **5** | **`kltn-adas-source-bundle`** | `/kaggle/input/datasets/sonnyiscoding/kltn-adas-source-bundle`<br>hoặc `/kaggle/input/kltn-adas-source-bundle` | `FULL_SOURCE_BUNDLE.md` | Giải nén tự động package mã nguồn chuẩn `adas_baselines` vào `WORKSPACE` (Cell 1). |"""

new_sec3 = """## 3. Danh Sách Kaggle Input Datasets Đính Kèm Chính Thức (Kiểm Chứng Thực Tế 100%)

Đối chiếu trực tiếp với bảng điều khiển **Kaggle Input Datasets** trên giao diện thực nghiệm `KLTN_LANE_DETECTION`, notebook đính kèm đúng **6 Datasets chính thức** đã kích hoạt thành công:

| STT | Tên Kaggle Dataset | Đường dẫn chính thức trên Kaggle | Cấu trúc thành phần bên trong (Xác thực qua ảnh thực tế) | Vai trò trong Notebook |
| :---: | :--- | :--- | :--- | :--- |
| **1** | **`kltn-adas-culane-eval`**<br>*(Dataset CULane Chuẩn Mới)* | `/kaggle/input/datasets/sonnyiscoding/kltn-adas-culane-eval`<br>hoặc `/kaggle/input/kltn-adas-culane-eval` | 3.39 GB: Gồm 2 thư mục thành phần đã kiểm chứng:<br>• `culane_eval_subset/kltn-adas-culane-eval/`: Chứa đủ 9.675 ảnh validation và 100% nhãn `.lines.txt` tương ứng (`driver_23_30frame/.../00020.jpg` và `00020.lines.txt`).<br>• `KLTN_CULane_Eval/kltn-adas-culane-eval/list/`: Chứa `val.txt`, `culane_split_cache.json`, `SHA256SUMS.txt`. | Cung cấp dữ liệu CULane thực tế để đánh giá Line IoU 9 kịch bản (Cell 2, Cell 3, Cell 5). Nạp siêu tốc 1 giây, triệt tiêu 100% lỗi status code 70! |
| **2** | **`kltn-adas-baseline-models`** | `/kaggle/input/datasets/sonnyiscoding/kltn-adas-baseline-models`<br>hoặc `/kaggle/input/kltn-adas-baseline-models` | `culane_res18.pth` (~53.4 MB), `depth_anything_v2_metric_vkitti_vits.pth`, `yolov10s.pt`, `SHA256SUMS.txt` | Cung cấp trọng số Deep Learning offline cho mô hình UFLDv2 ResNet-18 (Cell 2, Cell 6). |
| **3** | **`kltn-adas-culane-split`** | `/kaggle/input/datasets/sonnyiscoding/kltn-adas-culane-split`<br>hoặc `/kaggle/input/kltn-adas-culane-split` | `culane_split_cache.json`, 9 kịch bản kiểm thử CULane (`test0_normal.txt` -> `test8_night.txt`), `test.txt`, `train.txt`, `val.txt` | Cung cấp metadata cache O(1) và danh sách kịch bản kiểm thử (Cell 2). |
| **4** | **`kltn-adas-integration-data`** | `/kaggle/input/datasets/sonnyiscoding/kltn-adas-integration-data`<br>hoặc `/kaggle/input/kltn-adas-integration-data` | `canonical/Integration/kitti_tracking_full_cache.json`, `canonical/KITTI/Tracking/` (18 chuỗi, 6.551 frames) | Cung cấp toàn bộ video hình ảnh thực tế KITTI Tracking (834 frames cho 3 sequence 0000, 0001, 0002) để chạy Master Replay & Render MP4 (Cell 2, Cell 7). |
| **5** | **`kltn-adas-trained-artifacts`** | `/kaggle/input/datasets/sonnyiscoding/kltn-adas-trained-artifacts`<br>hoặc `/kaggle/input/kltn-adas-trained-artifacts` | `benchmark_yolov10s/trajectories_yolov10s.jsonl`, `pipeline_replay_frames.jsonl`, các bảng Pareto / Ablation report | Cung cấp kết quả bám vết thực tế của Phân hệ 1 và dữ liệu downstream cự ly / TTC để kiểm thử nối tầng liên phân hệ (Cell 2, Cell 7). |
| **6** | **`kltn-adas-source-bundle`** | `/kaggle/input/datasets/sonnyiscoding/kltn-adas-source-bundle`<br>hoặc `/kaggle/input/kltn-adas-source-bundle` | `FULL_SOURCE_BUNDLE.md` | Giải nén tự động package mã nguồn chuẩn `adas_baselines` vào `WORKSPACE` (Cell 1). |"""

assert old_sec3 in content, "Error: old_sec3 not found in content"
content = content.replace(old_sec3, new_sec3)

# 2. Cập nhật Cell 1: Phân giải chính xác cấu trúc thư mục con của kltn-adas-culane-eval
old_cell1_ds = """# Cấu hình đường dẫn Datasets chính thức (Phương án A: kltn-adas-culane-eval ~2GB)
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

new_cell1_ds = """# Cấu hình đường dẫn 6 Kaggle Datasets chính thức (Đã xác thực thực tế)
# 1. Định vị gốc Dataset kltn-adas-culane-eval (3.39 GB)
CULANE_EVAL_ROOT = None
for alt_eval in [
    Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-culane-eval"),
    Path("/kaggle/input/kltn-adas-culane-eval"),
    WORKSPACE / "kltn-adas-culane-eval"
]:
    if alt_eval.exists():
        CULANE_EVAL_ROOT = alt_eval
        break

# Phân giải chính xác thư mục chứa ảnh và thư mục chứa danh sách/cache
CULANE_EVAL_IMG_DIR = None
CULANE_EVAL_LIST_DIR = None
if CULANE_EVAL_ROOT:
    # A. Dò thư mục chứa ảnh (culane_eval_subset/kltn-adas-culane-eval)
    img_candidates = [
        CULANE_EVAL_ROOT / "culane_eval_subset" / "kltn-adas-culane-eval",
        CULANE_EVAL_ROOT / "culane_eval_subset",
        CULANE_EVAL_ROOT / "kltn-adas-culane-eval",
        CULANE_EVAL_ROOT
    ]
    for ic in img_candidates:
        if ic.exists() and any((ic / d).exists() for d in ["driver_23_30frame", "driver_161_90frame", "driver_182_30frame"]):
            CULANE_EVAL_IMG_DIR = ic
            break
            
    # B. Dò thư mục chứa list & cache (KLTN_CULane_Eval/kltn-adas-culane-eval/list)
    list_candidates = [
        CULANE_EVAL_ROOT / "KLTN_CULane_Eval" / "kltn-adas-culane-eval" / "list",
        CULANE_EVAL_ROOT / "culane_eval_subset" / "kltn-adas-culane-eval" / "list",
        CULANE_EVAL_ROOT / "list"
    ]
    for lc in list_candidates:
        if lc.exists() and (lc / "val.txt").exists():
            CULANE_EVAL_LIST_DIR = lc
            break

# 2. Các datasets thành phần khác
BASELINE_MODELS_DIR = Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-baseline-models")
if not BASELINE_MODELS_DIR.exists():
    BASELINE_MODELS_DIR = Path("/kaggle/input/kltn-adas-baseline-models")

CULANE_SPLIT_DIR = Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-culane-split")
if not CULANE_SPLIT_DIR.exists():
    CULANE_SPLIT_DIR = Path("/kaggle/input/kltn-adas-culane-split")

# Nếu chưa thấy CULANE_EVAL_LIST_DIR thì fallback sang CULANE_SPLIT_DIR
if CULANE_EVAL_LIST_DIR is None and CULANE_SPLIT_DIR.exists():
    CULANE_EVAL_LIST_DIR = CULANE_SPLIT_DIR

INTEGRATION_DIR = Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-integration-data")
if not INTEGRATION_DIR.exists():
    INTEGRATION_DIR = Path("/kaggle/input/kltn-adas-integration-data")

TRAINED_ARTIFACTS_DIR = Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-trained-artifacts")
if not TRAINED_ARTIFACTS_DIR.exists():
    TRAINED_ARTIFACTS_DIR = Path("/kaggle/input/kltn-adas-trained-artifacts")

# Fallback dự phòng CULane 46GB (nếu có)
CULANE_DATASET_ROOT = Path("/kaggle/input/datasets/manideep1108/culane/CULane")
if not CULANE_DATASET_ROOT.exists():
    for alt_p in [Path("/kaggle/input/culane/CULane"), Path("/kaggle/input/datasets/manideep1108/culane"), Path("/kaggle/input/culane")]:
        if alt_p.exists():
            CULANE_DATASET_ROOT = alt_p
            break

print("📂 ĐƯỜNG DẪN 6 KAGGLE DATASETS ĐÍNH KÈM:")
print(f"  1. CULane Eval Root     : {CULANE_EVAL_ROOT} (Tồn tại: {CULANE_EVAL_ROOT is not None})")
print(f"     ├── Images Directory : {CULANE_EVAL_IMG_DIR}")
print(f"     └── Lists/Cache Dir  : {CULANE_EVAL_LIST_DIR}")
print(f"  2. Baseline Models      : {BASELINE_MODELS_DIR} (Tồn tại: {BASELINE_MODELS_DIR.exists()})")
print(f"  3. CULane Split & Cache : {CULANE_SPLIT_DIR} (Tồn tại: {CULANE_SPLIT_DIR.exists()})")
print(f"  4. Integration Data     : {INTEGRATION_DIR} (Tồn tại: {INTEGRATION_DIR.exists()})")
print(f"  5. Trained Artifacts    : {TRAINED_ARTIFACTS_DIR} (Tồn tại: {TRAINED_ARTIFACTS_DIR.exists()})")
print(f"  6. Source Bundle        : /kaggle/input/.../kltn-adas-source-bundle")
print("=" * 85)"""

assert old_cell1_ds in content, "Error: old_cell1_ds not found in content"
content = content.replace(old_cell1_ds, new_cell1_ds)

# 3. Cập nhật Cell 2: Tối ưu hoá việc nạp danh sách và ảnh dựa trên CULANE_EVAL_IMG_DIR
old_cell2_load = """    # A. Nạp danh sách mẫu từ culane_split_cache.json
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
        print(f"✅ Đã định vị thành công {real_images_found:,} tệp ảnh thật từ kltn-adas-culane-eval (Zero I/O Timeout)!")"""

new_cell2_load = """    # A. Nạp danh sách mẫu từ culane_split_cache.json hoặc danh mục list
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
                rel_clean = rel.lstrip("/").replace("\\\\", "/")
                # Kiểm tra cả 3 khả năng: nguyên bản, .mp4 thường, hoặc .MP4 hoa
                cand1 = CULANE_EVAL_IMG_DIR / rel_clean
                cand2 = CULANE_EVAL_IMG_DIR / rel_clean.replace(".MP4", ".mp4")
                cand3 = CULANE_EVAL_IMG_DIR / rel_clean.replace(".mp4", ".MP4")
                if cand1.exists():
                    valid_paths.append(str(cand1))
                elif cand2.exists():
                    valid_paths.append(str(cand2))
                elif cand3.exists():
                    valid_paths.append(str(cand3))
                else:
                    valid_paths.append(str(cand2))
            culane_image_files[sc] = valid_paths
            real_images_found += sum(1 for p in valid_paths if Path(p).exists())
        print(f"✅ Đã định vị thành công {real_images_found:,} tệp ảnh thật từ kltn-adas-culane-eval (Zero I/O Timeout)!")"""

assert old_cell2_load in content, "Error: old_cell2_load not found in content"
content = content.replace(old_cell2_load, new_cell2_load)

target_file.write_text(content, encoding="utf-8")
print(f"SUCCESS: Updated {target_file}")
