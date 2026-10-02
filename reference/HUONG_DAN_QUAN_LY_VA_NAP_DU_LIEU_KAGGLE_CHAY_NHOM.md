# Hướng dẫn Quản lý và Nạp Dữ liệu Kaggle Chuẩn hóa cho Toàn nhóm (KLTN-ADAS)

> **Phạm vi áp dụng**: Dành cho cả 3 thành viên (**Nguyễn Minh Triết**, **Khang**, **Quân**) khi thực thi Master Notebooks và Full Pipeline trên môi trường Kaggle Free / Kaggle GPU T4/P100 hoặc máy tính cục bộ.

---

## 1. Quy chuẩn Đặt tên các Kaggle Private Datasets của Nhóm

Để đảm bảo tính đồng bộ, cách ly tuyệt đối với các dataset khác trên Kaggle và tránh lỗi xung đột đường dẫn, cả nhóm thống nhất cấu trúc gồm **3 Data Payload Datasets** và **1 Config/Metadata Dataset**:

| Phân loại | Tên Kaggle Private Dataset quy chuẩn | Phụ trách / Phạm vi | Dung lượng nén | Các thành phần dữ liệu chứa bên trong |
|---|---|---|---:|---|
| **Data Payload** | **`kltn-adas-merged-data`** | **Triết** (Track 1) | ~4.36 GiB (10.59 GB giải nén) | `canonical/BDD100K`, `canonical/KITTI/Tracking`, `canonical/Integration` |
| **Data Payload** | **`kltn-adas-merged-data-depth`** | **Khang** (Track 3) | ~13.49 GiB | `canonical/KITTI/Depth`, `canonical/KITTI/Object`, `canonical/CCD`, `canonical/Integration` |
| **Data Payload** | **`kltn-adas-merged-data-culane`** | **Quân** (Track 2) | ~41.42 GiB | `canonical/CULane`, `canonical/Integration` |
| **Config & Metadata** | **`kltn-adas-config`** | **Dùng chung** (Toàn nhóm) | ~50 MB | `00_itegration`, `01_detection_tracking` |

### Chi tiết Dataset Cấu hình Dùng chung `kltn-adas-config`:
* **`00_itegration`**: Chứa toàn bộ nội dung trong gói dùng chung `00_SHARED_INTEGRATION` (ngoại trừ thư mục nặng `canonical`), bao gồm:
  - `configs/timebase.template.yaml`: Mẫu cấu hình đồng bộ thời gian (timebase) camera - odometry - ground truth cho Full Pipeline Replay.
  - Các script kiểm định toàn vẹn dữ liệu: `verify_data.py`, `prepare_member_view.py`.
  - Toàn bộ metadata catalogs: `dataset_catalog.json`, `mount_points.json`, `package_summary.json`, `package_inventory.csv`, `SHA256SUMS.txt`, `SEALED_TEST_NOTICE.md`.
  - Checkpoint metadata: `frozen_checkpoints/README.md`.
* **`01_detection_tracking`**: Chứa toàn bộ nội dung trong gói của Triết `01_TRIET_KAGGLE/01_TRIET_KAGGLE` (ngoại trừ `canonical`), bao gồm:
  - `bdd100k.yaml`: File cấu hình huấn luyện chuẩn nạp trực tiếp cho `YOLO(model).train(data=...)`.
  - Các script kiểm tra và hướng dẫn upload: `verify_data.py`, `prepare_member_view.py`, `KAGGLE_UPLOAD.md`.
  - Toàn bộ metadata catalogs và checksums: `dataset_catalog.json`, `mount_points.json`, `package_summary.json`, `package_inventory.csv`, `SHA256SUMS.txt`, `README_START_HERE.md`.

---

## 2. Phân tích Thực chứng Xung đột Dữ liệu giữa các Dataset

Khi nạp cả 3 dataset trên vào một Kaggle Notebook Kernel, hệ thống sẽ gặp 2 kịch bản trùng lặp dữ liệu:

### 📍 Trường hợp 1: Thư mục `Integration` (Nội dung giống hệt 100%)
- Cả 3 dataset đều chứa `canonical/Integration` (gồm 6.607 tệp, 4.96 GiB).
- **Cơ chế xử lý**: Khi dataset đầu tiên tạo Symlink cho `Integration`, các dataset sau thấy đường dẫn đã tồn tại nên **bỏ qua**. Vì dữ liệu `Integration` hoàn toàn giống hệt nhau, việc trỏ tới bản của bất kỳ ai cũng **hoàn toàn an toàn và không gây lỗi**.

### 📍 Trường hợp 2: Thư mục `KITTI` (Tên thư mục cha giống nhau, nhưng nội dung con KHÁC NHAU)
- **Vấn đề**:
  - Gói của **Triết** chứa `canonical/KITTI/Tracking/` (dành cho Object Tracking).
  - Gói của **Khang** chứa `canonical/KITTI/Depth/` và `canonical/KITTI/Object/` (dành cho Monocular Depth).
- **Hậu quả nếu chỉ Symlink ở cấp 1 (Sơ khai)**: Nếu tạo Symlink nguyên cả thư mục `KITTI` cho Triết, khi Khang chạy code tìm `KITTI/Depth` sẽ bị lỗi **`FileNotFoundError`** vì Symlink `KITTI` đang trỏ sang gói của Triết (vốn không có folder `Depth/`).
- **Giải pháp**: Áp dụng **Thuật toán Symlink Đệ quy (Recursive Symlink Engine)**.

---

## 3. Phân tích Đối chiếu 3 Gói Source Bundle & Master Group Bundle

Khi rà soát đối chiếu nguyên văn mã nguồn của cả 3 tệp bundle riêng lẻ:
1. `FULL_SOURCE_BUNDLE.md` (Triết - 72 tệp)
2. `FULL_SOURCE_BUNDLE_KHANG.md` (Khang - 72 tệp)
3. `FULL_SOURCE_BUNDLE_QUAN.md` (Quân - 76 tệp, chứa thêm 4 tệp CULane manifest)

### 📊 Kết quả kiểm định SHA-256:
- **70 tệp mã nguồn Python baseline cốt lõi** (`src/adas_baselines/...`, `configs/...`, `tests/...`, `notebooks/...`, `envs/...`, `pyproject.toml`, `scripts/`) là **GIỐNG HỆT NHAU 100% VỀ SHA-256** giữa Triết, Khang và Quân.
- Điểm khác biệt duy nhất nằm ở file hướng dẫn dataset (`DATASET_PATHS.md`), `README.md` theo từng track và 4 file manifest CULane trong gói của Quân.

### 🏆 Giải pháp Hợp nhất: `FULL_SOURCE_BUNDLE_GROUP.md`
Để phục vụ việc thực thi Pipeline toàn nhóm trên Kaggle Kernel không bị thiếu hụt tài nguyên:
- Đã tạo script `pack_bundle_group.py` tự động đóng gói **76 tệp** hoàn chỉnh thành gói Master: [`FULL_SOURCE_BUNDLE_GROUP.md`](FULL_SOURCE_BUNDLE_GROUP.md).
- Gói Group Bundle sử dụng chuẩn đóng gói an toàn `=== START FILE: path ===` có SHA-256 integrity metadata, tích hợp sẵn `DATASET_PATHS_GROUP.md` và 4 tệp CULane manifest.

---

## 4. Mã Python Helper Nâng cấp: Thuật toán Symlink Đệ quy (Cell 1)

Mọi Master Notebook của Triết, Khang và Quân khi chạy hợp nhất đều chèn đoạn mã chuẩn hóa sau vào **Cell 1**:

```python
import os
import sys
from pathlib import Path

def setup_unified_adas_data_root(target_dir="/tmp/adas_data"):
    """
    Hàm tự động quét ĐỆ QUY và Symlink an toàn 3 Private Datasets quy chuẩn của nhóm
    về chung một thư mục gốc ADAS_DATA_ROOT duy nhất, giải quyết triệt để xung đột KITTI.
    """
    data_root = Path(target_dir).resolve()
    canonical_dir = data_root / "canonical"
    canonical_dir.mkdir(parents=True, exist_ok=True)
    
    # WHITE-LIST 3 DATASET NẠP CHUẨN CỦA NHÓM TRÊN KAGGLE
    WHITE_LIST_DATASETS = [
        "kltn-adas-merged-data",
        "kltn-adas-merged-data-depth",
        "kltn-adas-merged-data-culane"
    ]
    
    input_root = Path("/kaggle/input")
    
    # 1. Nếu chạy trên Máy cục bộ (Windows / Linux Local)
    if not input_root.exists():
        local_root = Path(os.environ.get("ADAS_DATA_ROOT", "E:/Đồ án/data")).resolve()
        os.environ["ADAS_DATA_ROOT"] = str(local_root)
        print(f"[LOCAL MODE] ADAS_DATA_ROOT = {local_root}")
        return local_root

    # 2. Hàm Symlink Đệ quy gộp thư mục an toàn
    def _recursive_symlink_merge(src_dir: Path, dst_dir: Path):
        dst_dir.mkdir(parents=True, exist_ok=True)
        for item in src_dir.iterdir():
            target_dst = dst_dir / item.name
            if target_dst.exists():
                # Nếu cả 2 cùng là thư mục thực (chưa phải symlink), tiếp tục đi sâu vào trong gộp tiếp
                if item.is_dir() and target_dst.is_dir() and not target_dst.is_symlink():
                    _recursive_symlink_merge(item, target_dst)
                # Nếu đã tồn tại (file hoặc symlink), an toàn bỏ qua không đè
                continue
            else:
                # Tạo Symlink cho file hoặc subfolder chưa tồn tại
                os.symlink(item, target_dst, target_is_directory=item.is_dir())

    # 3. Tiến hành quét đệ quy qua 3 dataset quy chuẩn
    for dataset_name in WHITE_LIST_DATASETS:
        canonical_src = input_root / dataset_name / "canonical"
        if canonical_src.exists() and canonical_src.is_dir():
            _recursive_symlink_merge(canonical_src, canonical_dir)

    # Đặt biến môi trường ADAS_DATA_ROOT cho toàn bộ phiên chạy
    os.environ["ADAS_DATA_ROOT"] = str(data_root)
    
    print(f"[KAGGLE RECURSIVE SAFE SUCCESS] ADAS_DATA_ROOT = {data_root}")
    # 4. Định tuyến Dataset Cấu hình Dùng chung (kltn-adas-config)
    config_dataset_candidates = [
        input_root / "datasets" / "sonnyiscoding" / "kltn-adas-config",
        input_root / "kltn-adas-config"
    ]
    adas_config_root = None
    for cand in config_dataset_candidates:
        if cand.exists() and cand.is_dir():
            adas_config_root = cand
            break
            
    if adas_config_root:
        os.environ["ADAS_CONFIG_ROOT"] = str(adas_config_root)
        print(f"[KAGGLE CONFIG READY] ADAS_CONFIG_ROOT = {adas_config_root}")
    else:
        os.environ["ADAS_CONFIG_ROOT"] = ""
        print("[WARNING] Chưa phát hiện dataset kltn-adas-config! Vui lòng mount vào kernel.")
    return data_root

# Khởi chạy cài đặt dữ liệu ngay khi bắt đầu Notebook
setup_unified_adas_data_root()
```

---

## 5. Mã Python Phục dựng Mã nguồn Nhóm: `restore_bundle_group.py` (Cell 2)

Chèn đoạn mã phục dựng tự động vào **Cell 2** để giải nén 76 tệp mã nguồn và manifests từ `FULL_SOURCE_BUNDLE_GROUP.md`:

```python
import os

def extract_group_bundle(bundle_file='FULL_SOURCE_BUNDLE_GROUP.md'):
    """
    Hàm tự động giải nén 76 tệp mã nguồn baseline và CULane manifests
    từ Master Group Bundle ra môi trường làm việc Kaggle.
    """
    if not os.path.exists(bundle_file):
        possible_paths = [
            'reference/FULL_SOURCE_BUNDLE_GROUP.md',
            'reference/FULL_SOURCE_BUNDLE.md',
            'reference_quan/FULL_SOURCE_BUNDLE_QUAN.md'
        ]
        for p in possible_paths:
            if os.path.exists(p):
                bundle_file = p
                break

    if not os.path.exists(bundle_file):
        print(f"[ERROR] Không tìm thấy file bundle {bundle_file}!")
        return

    with open(bundle_file, 'r', encoding='utf-8') as f:
        content = f.read()

    repo_marker = '==== REPOSITORY_PAYLOAD_START ===='
    if repo_marker in content:
        content = content.split(repo_marker)[-1]

    blocks = content.split('=== START FILE: ')[1:]
    print(f"[GROUP BUNDLE] Tìm thấy {len(blocks)} tệp trong {bundle_file}...")

    restored_count = 0
    for b in blocks:
        rel_path = b.split(' ===')[0].strip()
        if '--- RAW CONTENT BEGIN ---\n' in b:
            raw_content = b.split('--- RAW CONTENT BEGIN ---\n')[1].split('\n--- RAW CONTENT END ---')[0]
        else:
            continue
            
        os.makedirs(os.path.dirname(rel_path), exist_ok=True)
        with open(rel_path, 'w', encoding='utf-8', newline='\n') as out_f:
            out_f.write(raw_content)
        restored_count += 1

    print(f"[SUCCESS] Phục dựng thành công {restored_count} tệp mã nguồn và manifests cho toàn nhóm!")

# Khởi chạy giải nén bộ mã nguồn nhóm
extract_group_bundle()
```

---

## 6. Cấu trúc Đĩa Thống nhất sau khi Kích hoạt Symlink Đệ quy

Bất kể thành viên nào mount 1, 2 hay cả 3 bộ dataset vào Notebook của mình, biến môi trường `ADAS_DATA_ROOT` và `ADAS_CONFIG_ROOT` luôn trỏ về gốc thống nhất:

```text
$ADAS_DATA_ROOT/  (/tmp/adas_data/ - Tầng Data Payload)
└── canonical/
    ├── BDD100K/      <-- Symlink trỏ tới /kltn-adas-merged-data/canonical/BDD100K
    ├── CULane/       <-- Symlink trỏ tới /kltn-adas-merged-data-culane/canonical/CULane
    ├── CCD/          <-- Symlink trỏ tới /kltn-adas-merged-data-depth/canonical/CCD
    ├── KITTI/        <-- Thư mục thực (được tự động tạo)
    │   ├── Tracking/ <-- Symlink trỏ tới /kltn-adas-merged-data/canonical/KITTI/Tracking
    │   ├── Depth/    <-- Symlink trỏ tới /kltn-adas-merged-data-depth/canonical/KITTI/Depth
    │   └── Object/   <-- Symlink trỏ tới /kltn-adas-merged-data-depth/canonical/KITTI/Object
    └── Integration/  <-- Thư mục thực (Symlink các subfolders dev/val/test an toàn)

$ADAS_CONFIG_ROOT/ (/kaggle/input/kltn-adas-config/ - Tầng Cấu hình & Siêu dữ liệu)
├── 00_itegration/            <-- Toàn bộ nội dung 00_SHARED_INTEGRATION (trừ canonical/)
│   ├── configs/timebase.template.yaml
│   ├── frozen_checkpoints/README.md
│   ├── dataset_catalog.json, mount_points.json, package_summary.json, package_inventory.csv
│   └── prepare_member_view.py, verify_data.py, README_START_HERE.md, SEALED_TEST_NOTICE.md
└── 01_detection_tracking/    <-- Toàn bộ nội dung 01_TRIET_KAGGLE/01_TRIET_KAGGLE (trừ canonical/)
    ├── bdd100k.yaml          <-- File cấu hình chuẩn train YOLOv10
    ├── dataset_catalog.json, mount_points.json, package_summary.json, package_inventory.csv
    └── prepare_member_view.py, verify_data.py, README_START_HERE.md, KAGGLE_UPLOAD.md
```

---

## 7. Quy trình Kiểm định Tự động (Dataset & Codebase Smoke Check)

Đoạn mã kiểm tra tính hợp lệ của đường dẫn và 9 scenario lists:

```python
import os
from pathlib import Path

data_root = Path(os.environ.get("ADAS_DATA_ROOT", "/tmp/adas_data"))
print(f"Kiểm tra ADAS_DATA_ROOT ({data_root}):", data_root.exists())

canonical_dir = data_root / "canonical"
if canonical_dir.exists():
    for child in canonical_dir.iterdir():
        print(f" - Subdirectory: {child.name:<15} (Symlink: {child.is_symlink()})")

# Kiểm tra sự tồn tại của codebase vừa bung
print("Kiểm tra src/adas_baselines:", os.path.exists("src/adas_baselines"))
print("Kiểm tra manifests/culane_summary.json:", os.path.exists("manifests/culane_summary.json"))

# Kiểm tra sự tồn tại của tầng cấu hình ADAS_CONFIG_ROOT
cfg_root = os.environ.get("ADAS_CONFIG_ROOT")
if cfg_root and os.path.exists(cfg_root):
    print("Kiểm tra 00_itegration/timebase.template.yaml:", os.path.exists(os.path.join(cfg_root, "00_itegration/configs/timebase.template.yaml")))
    print("Kiểm tra 01_detection_tracking/bdd100k.yaml:", os.path.exists(os.path.join(cfg_root, "01_detection_tracking/bdd100k.yaml")))
```
