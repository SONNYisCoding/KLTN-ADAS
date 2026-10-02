# CẨM NANG TOÀN DIỆN CẤU TRÚC, MÃ NGUỒN VÀ QUY TRÌNH THỰC THI GÓI DỮ LIỆU `01_TRIET_KAGGLE`

> **Tài liệu tham chiếu chuẩn kỹ thuật và thực nghiệm (Nhánh Triết - Object Detection & Tracking)**  
> **Dự án**: Hệ thống hỗ trợ lái xe thời gian thực dựa trên thị giác máy tính: nhận diện làn đường, vật cản và cảnh báo va chạm (FA26AI50 / FA26AI71).  
> **Đường dẫn vật lý gốc**: [`h:\My Drive\KLTN-ADAS\Data\01_TRIET_KAGGLE\01_TRIET_KAGGLE`](file:///h:/My%20Drive/KLTN-ADAS/Data/01_TRIET_KAGGLE/01_TRIET_KAGGLE)  
> **Dung lượng lưu trữ**: **4.36 GiB** (4.682.580.086 bytes) | **159.728 tệp payload** (tập dữ liệu BDD100K)  
> **Mục tiêu tài liệu**: Lưu trữ toàn bộ cấu trúc thư mục, toàn văn mã nguồn Python, file cấu hình YAML/JSON, hướng dẫn thực thi Kaggle Private, và phân tích chi tiết vai trò của gói dữ liệu này đối với quy trình **CHẠY PIPELINE ĐỘC LẬP** của Triết.

---

## MỤC LỤC

- [PHẦN I: TỔNG QUAN, CẤU TRÚC VẬT LÝ VÀ THÔNG SỐ KỸ THUẬT](#phần-i-tổng-quan-cấu-trúc-vật-lý-và-thông-số-kỹ-thuật)
  - [1. Sơ Đồ Cây Thư Mục Toàn Diện (ASCII Directory Tree)](#1-sơ-đồ-cây-thư-mục-toàn-diện-ascii-directory-tree)
  - [2. Bảng Thông Số Kỹ Thuật Chi Tiết](#2-bảng-thông-số-kỹ-thuật-chi-tiết)
  - [3. Kiến Trúc Phân Tầng: Gói Chuyên Sâu vs Gói Tích Hợp Chung](#3-kiến-trúc-phân-tầng-gói-chuyên-sâu-vs-gói-tích-hợp-chung)
- [PHẦN II: VAI TRÒ CỦA GÓI `01_TRIET_KAGGLE` ĐỐI VỚI "PIPELINE ĐỘC LẬP"](#phần-ii-vai-trò-của-gói-01_triet_kaggle-đối-với-pipeline-độc-lập)
  - [4. Hai Pha Thực Nghiệm Độc Lập Của Triết](#4-hai-pha-thực-nghiệm-độc-lập-của-triết)
    - [4.1. Pha 1: Huấn luyện & Tinh chỉnh Độc lập Mô hình Detector (BDD100K)](#41-pha-1-huấn-luyện--tinh-chỉnh-độc-lập-mô-hình-detector-bdd100k)
    - [4.2. Pha 2: Chạy Pipeline Độc Lập Toàn Trình (Tracking + Reference Stack)](#42-pha-2-chạy-pipeline-độc-lập-toàn-trình-tracking--reference-stack)
  - [5. Hợp Đồng Phụ Thuộc (Dependency Contract) Giữa 2 Gói](#5-hợp-đồng-phụ-thuộc-dependency-contract-giữa-2-gói)
- [PHẦN III: TOÀN VĂN MÃ NGUỒN VÀ CÁC TỆP CẤU HÌNH](#phần-iii-toàn-văn-mã-nguồn-và-các-tệp-cấu-hình)
  - [6. Toàn Văn Tệp Cấu Hình YOLO `bdd100k.yaml`](#6-toàn-văn-tệp-cấu-hình-yolo-bdd100kyaml)
  - [7. Toàn Văn Các Tệp Cấu Hình Quản Trị JSON](#7-toàn-văn-các-tệp-cấu-hình-quản-trị-json)
  - [8. Toàn Văn Các Tệp Hướng Dẫn Kỹ Thuật (`README_START_HERE.md` & `KAGGLE_UPLOAD.md`)](#8-toàn-văn-các-tệp-hướng-dẫn-kỹ-thuật-readme_start_heremd--kaggle_uploadmd)
  - [9. Toàn Văn Mã Nguồn Python (`prepare_member_view.py` & `verify_data.py`)](#9-toàn-văn-mã-nguồn-python-prepare_member_viewpy--verify_datapy)
- [PHẦN IV: HƯỚNG DẪN THAO TÁC THỰC THI TRÊN KAGGLE (RUNBOOK)](#phần-iv-hướng-dẫn-thao-tác-thực-thi-trên-kaggle-runbook)
  - [10. Quy Trình 3 Bước Thực Thi Trên Môi Trường Kaggle GPU](#10-quy-trình-3-bước-thực-thi-trên-môi-trường-kaggle-gpu)
- [PHẦN V: GIẢI ĐÁP CÁC CÂU HỎI KỸ THUẬT CỐT LÕI](#phần-v-giải-đáp-các-câu-hỏi-kỹ-thuật-cốt-lõi)
  - [11. Câu Hỏi Về DataLoader, File Phi Dữ Liệu & Quyền Ghi Read-Only](#11-câu-hỏi-về-dataloader-file-phi-dữ-liệu--quyền-ghi-read-only)

---

# PHẦN I: TỔNG QUAN, CẤU TRÚC VẬT LÝ VÀ THÔNG SỐ KỸ THUẬT

## 1. SƠ ĐỒ CÂY THƯ MỤC TOÀN DIỆN (ASCII DIRECTORY TREE)

```text
01_TRIET_KAGGLE/
│
├── README_START_HERE.md          # Hướng dẫn nạp package, quy chuẩn split và lệnh train
├── KAGGLE_UPLOAD.md               # Quy định upload private dataset trên giao diện Kaggle UI
├── dataset_catalog.json          # Khai báo phụ thuộc: cần cả 01_TRIET_KAGGLE và 00_SHARED_INTEGRATION
├── package_summary.json          # Thống kê chi tiết kích thước, số lượng file, SHA-256 cấu trúc
├── mount_points.json             # Danh sách điểm gắn kết: canonical/BDD100K
├── UPLOAD_READY.json             # Đánh dấu trạng thái sẵn sàng đóng gói
├── bdd100k.yaml                  # File cấu hình dữ liệu YOLOv10 (10 lớp ADAS chuẩn)
├── prepare_member_view.py        # Script Python tạo liên kết ảo NTFS Junction / Symlink
├── verify_data.py                # Script Python xác thực tính toàn vẹn 159.728 tệp bằng mã băm
├── SHA256SUMS.txt                # Bảng mã băm SHA-256 chi tiết cho 159.728 tệp (19.7 MB)
├── package_inventory.csv         # Bảng kiểm kê đường dẫn và kích thước byte từng tệp (26.9 MB)
│
└── canonical/
    └── BDD100K/
        └── images/
            └── 100k/
                ├── train/        # 69.863 ảnh huấn luyện độ phân giải 720p (.jpg)
                └── val/          # 10.000 ảnh đánh giá và tinh chỉnh (.jpg)
```

---

## 2. BẢNG THÔNG SỐ KỸ THUẬT CHI TIẾT

Theo kiểm tra trực tiếp từ `package_summary.json` và `dataset_catalog.json`:

| Chỉ số kỹ thuật | Giá trị thực tế | Ý nghĩa & Ghi chú |
| :--- | :---: | :--- |
| **Dung lượng lưu trữ** | **4.36 GiB** (4.682.580.086 bytes) | Tối ưu hóa dung lượng thông qua chế độ NTFS Hardlink |
| **Tổng số tệp payload** | **159.728 tệp** | Gồm ảnh JPEG và các nhãn bounding box tương ứng |
| **Tập Huấn luyện (`train`)** | **69.863 ảnh có nhãn** | Dùng để huấn luyện mô hình YOLOv10 (Screening 50 epochs, Confirmation 100 epochs) |
| **Tập Đánh giá (`val`)** | **10.000 ảnh có nhãn** | Dùng để đánh giá mAP50, mAP50-95 và chọn checkpoint `best.pt` |
| **Tập Kiểm thử (`test`)** | `test_included: false` | Không tải tập test unlabeled để tránh rò rỉ dữ liệu (Zero Data Leakage) |
| **Mã băm SHA-256 cấu trúc** | `29b8f1b6f5f2f3c94ccb...` | Khóa bất biến để đảm bảo tính toàn vẹn |
| **Chế độ chia sẻ** | `Private only` | Upload ở chế độ Kaggle Private Dataset, không công khai |

---

## 3. KIẾN TRÚC PHÂN TẦNG: GÓI CHUYÊN SÂU VS GÓI TÍCH HỢP CHUNG

Theo tài liệu điều phối chung tại [`h:\My Drive\KLTN-ADAS\Data\README.md`](file:///h:/My%20Drive/KLTN-ADAS/Data/README.md), toàn bộ dữ liệu của dự án được phân chia thành 2 tầng logic:

1. **Tầng 1 - Gói Nền Tảng Dùng Chung (`00_SHARED_INTEGRATION`)**:
   - Chứa 18 video sequences liên tục (6.551 frames) trích từ KITTI Tracking kèm nhãn 3D LiDAR và calib camera.
   - Vai trò: Là "sân chơi chung" để cả 3 thành viên cùng kiểm thử bám vết, đo độ trễ FPS và kiểm nghiệm nguy cơ va chạm trên chuỗi thời gian liên tục.
2. **Tầng 2 - Gói Chuyên Sâu Cá Nhân (`01_TRIET_KAGGLE`)**:
   - Chứa 79.863 ảnh tĩnh BDD100K đa dạng điều kiện giao thông đường phố (nắng, mưa, đêm, sương mù).
   - Vai trò: Là "nhiên liệu rèn luyện" chuyên biệt giúp Triết huấn luyện mạng nơ-ron tích chập YOLOv10 nhận diện chính xác 10 lớp vật cản ADAS.

---

# PHẦN II: VAI TRÒ CỦA GÓI `01_TRIET_KAGGLE` ĐỐI VỚI "PIPELINE ĐỘC LẬP"

## 4. HAI PHA THỰC NGHIỆM ĐỘC LẬP CỦA TRIẾT

Quy trình nghiên cứu và thực nghiệm độc lập của Triết được thiết kế thành 2 pha liên hoàn:

```mermaid
graph TD
    subgraph PHA_1["PHA 1: HUẤN LUYỆN DETECTOR ĐỘC LẬP (01_TRIET_KAGGLE)"]
        DATA_TRIET["01_TRIET_KAGGLE<br>(69.863 train + 10.000 val BDD100K)"] --> CFG_YAML["bdd100k.yaml<br>(10 classes ADAS)"]
        CFG_YAML --> TRAIN["YOLOv10s Training (50 Epochs / Kaggle T4 GPU)"]
        TRAIN --> BEST_PT["Trọng số tối ưu: best.pt<br>(mAP50 >= 52.87%)"]
    end

    subgraph PHA_2["PHA 2: CHẠY PIPELINE ĐỘC LẬP (GỘP VỚI 00_SHARED_INTEGRATION)"]
        BEST_PT --> TRACK_ENGINE["ByteTrack Association<br>(Bám vết vật thể theo thời gian)"]
        SHARED_DATA["00_SHARED_INTEGRATION<br>(18 video sequences KITTI)"] --> TRACK_ENGINE
        REF_STACK["Frozen Reference Stack<br>(Ref Lane: UFLD-R18 | Ref Depth: DAV2)"] --> TRACK_ENGINE
        
        TRACK_ENGINE --> EVAL_METRIC["ĐỐI SOÁT VỚI NHÃN 3D label_02:<br>• HOTA, MOTA, IDF1, ID Switches<br>• Đo độ trễ FPS khi có/không có NMS<br>• Xuất predictions.jsonl (FrameRecord v1.0)"]
    end
```

### 4.1. Pha 1: Huấn luyện & Tinh chỉnh Độc lập Mô hình Detector (BDD100K)
- **Tính độc lập tuyệt đối**: Triết không cần bất kỳ file nào từ Quân hay Khang.
- **Thực thi**: Sử dụng trực tiếp tệp cấu hình `bdd100k.yaml` trong gói này:
  ```bash
  yolo detect train data=bdd100k.yaml model=yolov10s.pt epochs=50 imgsz=640 batch=16
  ```
- **Sản phẩm đầu ra**: Tệp trọng số `yolov10s_best.pt` đạt các chỉ số khoa học cam kết ($mAP_{50} \ge 52.87\%$, $mAP_{50-95} \ge 31.41\%$) để đưa vào Chương Thực nghiệm của Luận văn.

### 4.2. Pha 2: Chạy Pipeline Độc Lập Toàn Trình (Tracking + Reference Stack)
- **Nhiệm vụ**: Triết phải chứng minh detector của mình hoạt động ổn định khi kết hợp với thuật toán bám vết **ByteTrack** trên chuỗi thời gian liên tục.
- **Sự phối hợp giữa 2 gói dữ liệu**:
  - Gói `01_TRIET_KAGGLE` cung cấp **mô hình đã rèn luyện** (`best.pt`).
  - Gói `00_SHARED_INTEGRATION` cung cấp **chuỗi video tuần tự** và **nhãn ground-truth bám vết 3D** (`label_02`).
  - Triết dùng script `prepare_member_view.py` để gộp 2 gói thành một thư mục làm việc chung `ADAS_DATA_ROOT`.
- **Kết quả khoa học**: Đo lường chính xác các chỉ số bám vết học thuật khắt khe nhất (**HOTA, MOTA, IDF1, ID Switches**) trên dữ liệu thực tế 100%, phục vụ việc bảo vệ trước Hội đồng chấm thi.

---

## 5. HỢP ĐỒNG PHỤ THUỘC (DEPENDENCY CONTRACT) GIỮA 2 GÓI

Chính tệp [`dataset_catalog.json`](#7-toàn-văn-các-tệp-cấu-hình-quản-trị-json) nằm ngay trong gói `01_TRIET_KAGGLE` đã khẳng định rõ giao ước kỹ thuật này:

```json
{
  "member": "Triết",
  "specialist": "Detection/Tracking",
  "required_packages": [
    "01_TRIET_KAGGLE",
    "00_SHARED_INTEGRATION"
  ]
}
```

* Ý nghĩa: Để hoàn thành trọn vẹn nhiệm vụ của Triết (cả Phát hiện lẫn Bám vết), **Triết bắt buộc phải mount đồng thời cả 2 gói dữ liệu này**.

---

# PHẦN III: TOÀN VĂN MÃ NGUỒN VÀ CÁC TỆP CẤU HÌNH

## 6. TOÀN VĂN TỆP CẤU HÌNH YOLO `bdd100k.yaml`

Đường dẫn: `01_TRIET_KAGGLE/bdd100k.yaml`  
File này định nghĩa chuẩn mực cho thư viện Ultralytics YOLOv10:

```yaml
path: canonical/BDD100K
train: images/100k/train
val: images/100k/val
names:
  0: "pedestrian"
  1: "rider"
  2: "car"
  3: "truck"
  4: "bus"
  5: "train"
  6: "motorcycle"
  7: "bicycle"
  8: "traffic light"
  9: "traffic sign"
```

> [!NOTE]
> Thứ tự 10 lớp vật thể trên đã được khóa cố định (locked order) để bảo đảm sự đồng bộ với các module tính toán khoảng cách và nhận diện rủi ro của Khang và Quân.

---

## 7. TOÀN VĂN CÁC TỆP CẤU HÌNH QUẢN TRỊ JSON

### 7.1. `dataset_catalog.json`
```json
{
  "datasets": {
    "BDD100K": {
      "test_included": false,
      "train_labeled": 69863,
      "val_labeled": 10000
    }
  },
  "member": "Triết",
  "required_packages": [
    "01_TRIET_KAGGLE",
    "00_SHARED_INTEGRATION"
  ],
  "specialist": "Detection/Tracking"
}
```

### 7.2. `package_summary.json`
```json
{
  "content_hash_scope": "all",
  "datasets": {
    "BDD100K": {
      "test_included": false,
      "train_labeled": 69863,
      "val_labeled": 10000
    }
  },
  "mount_points": [
    "canonical/BDD100K"
  ],
  "package": "01_TRIET_KAGGLE",
  "payload_file_count": 159728,
  "payload_size_bytes": 4682580086,
  "source_untouched": true,
  "staging_mode": "hardlink",
  "status": "READY_FOR_PRIVATE_UPLOAD",
  "structural_sha256": "29b8f1b6f5f2f3c94ccb01aaaccdc0fd06e1c828c3432e6a1ced9b858679a03c"
}
```

### 7.3. `mount_points.json` & `UPLOAD_READY.json`

* **`mount_points.json`**:
```json
{
  "mount_points": [
    "canonical/BDD100K"
  ]
}
```

* **`UPLOAD_READY.json`**:
```json
{
  "package": "01_TRIET_KAGGLE",
  "status": "READY_FOR_PRIVATE_UPLOAD"
}
```

---

## 8. TOÀN VĂN CÁC TỆP HƯỚNG DẪN KỸ THUẬT (`README_START_HERE.md` & `KAGGLE_UPLOAD.md`)

### 8.1. `README_START_HERE.md`
```markdown
# START HERE — Triết

## Dùng dữ liệu nào?

- Train detector: BDD100K `train` **69,863 labeled images**.
- Tune/evaluate detector: BDD100K `val` **10,000 labeled images**.
- Không dùng BDD100K test unlabeled để tune hoặc báo local metric.
- ByteTrack/full pipeline: mount thêm package `00_SHARED_INTEGRATION`.

## Kiểm tra trước khi train

```bash
python verify_data.py --root .
```

Kaggle: đặt package root theo `/kaggle/input/<private-dataset-slug>` hoặc tạo merged view bằng `prepare_member_view.py`.
YOLO data config: `bdd100k.yaml`. Class order đã khóa, không sửa.

## Notebook và hướng dẫn

Đọc `Phân chia/Triết/README.md` trong source bundle. Train YOLOv10n/s/m cùng split, 640x640 và fairness protocol đã khóa.
```

### 8.2. `KAGGLE_UPLOAD.md`
```markdown
# Upload Kaggle private

1. Tạo **private Kaggle Dataset** từ toàn bộ folder này; không public dataset.
2. Không upload BDD100K test unlabeled và không dùng cho training.
3. Mount package này và `00_SHARED_INTEGRATION` trong notebook.
4. Chạy `verify_data.py`; chỉ train khi nhận `READY`.
5. Dùng `prepare_member_view.py` nếu cần hợp nhất hai package dưới một `ADAS_DATA_ROOT`.

Không dùng `dataset-metadata.json` tự sinh khi chưa khóa Kaggle account/slug; upload qua UI để tránh schema hoặc ID sai.
```

---

## 9. TOÀN VĂN MÃ NGUỒN PYTHON (`prepare_member_view.py` & `verify_data.py`)

### 9.1. `prepare_member_view.py` (Script gộp thư mục ảo NTFS Junction / Symlink)
```python
#!/usr/bin/env python3
import argparse
import json
import os
from pathlib import Path
import subprocess

def link_directory(source, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists() or destination.is_symlink():
        if destination.resolve() == source.resolve():
            return
        raise FileExistsError(f"mount conflict: {destination}")
    try:
        os.symlink(source, destination, target_is_directory=True)
    except OSError:
        if os.name != "nt":
            raise
        subprocess.run(
            ["cmd", "/c", "mklink", "/J", str(destination), str(source)],
            check=True,
            capture_output=True,
            text=True,
        )

parser = argparse.ArgumentParser()
parser.add_argument("--package-root", type=Path, action="append", required=True)
parser.add_argument("--output", type=Path, required=True)
args = parser.parse_args()
output = args.output.resolve()
for package in args.package_root:
    package = package.resolve()
    config = json.loads((package / "mount_points.json").read_text(encoding="utf-8"))
    for relative in config["mount_points"]:
        link_directory(package / relative, output / relative)
print(f"ADAS_DATA_ROOT={output}")
```

### 9.2. `verify_data.py` (Script xác thực tính toàn vẹn gói dữ liệu bằng SHA-256)
```python
#!/usr/bin/env python3
import argparse
import csv
import hashlib
from pathlib import Path

def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def verify(root, full=False):
    inventory = root / "package_inventory.csv"
    if not inventory.is_file():
        raise FileNotFoundError(inventory)
    checked = 0
    with inventory.open("r", encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            path = root / row["relative_path"]
            if not path.is_file():
                raise FileNotFoundError(path)
            if path.stat().st_size != int(row["size_bytes"]):
                raise ValueError(f"size mismatch: {path}")
            checked += 1
    hashes = 0
    if full:
        for line in (root / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
            if not line or line.startswith("#"):
                continue
            expected, relative = line.split("  ", 1)
            path = root / relative
            if sha256_file(path) != expected:
                raise ValueError(f"SHA-256 mismatch: {path}")
            hashes += 1
    print(f"READY files={checked} hashes={hashes}")

parser = argparse.ArgumentParser()
parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
parser.add_argument("--full", action="store_true")
args = parser.parse_args()
verify(args.root.resolve(), full=args.full)
```

---

# PHẦN IV: HƯỚNG DẪN THAO TÁC THỰC THI TRÊN KAGGLE (RUNBOOK)

## 10. QUY TRÌNH 3 BƯỚC THỰC THI TRÊN MÔI TRƯỜNG KAGGLE GPU

### Bước 1: Nạp 2 Gói Dữ Liệu Vào Kaggle Notebook
1. Tạo Private Dataset `01_TRIET_KAGGLE` và `00_SHARED_INTEGRATION` trên Kaggle.
2. Thêm (Add Input) cả 2 dataset vào Notebook của Triết:
   - `/kaggle/input/01-triet-kaggle/`
   - `/kaggle/input/00-shared-integration/`

### Bước 2: Tạo Môi Trường Hợp Nhất `ADAS_DATA_ROOT`
Chạy đoạn code sau trong Cell đầu tiên của Notebook:

```python
import subprocess
from pathlib import Path

# Khởi tạo thư mục hợp nhất trên vùng làm việc có quyền ghi
data_root = Path("/kaggle/working/ADAS_DATA_ROOT")
data_root.mkdir(parents=True, exist_ok=True)

# Chạy prepare_member_view.py để link BDD100K và KITTI Tracking
subprocess.run([
    "python", "/kaggle/input/01-triet-kaggle/prepare_member_view.py",
    "--package-root", "/kaggle/input/01-triet-kaggle",
    "--package-root", "/kaggle/input/00-shared-integration",
    "--output", str(data_root)
], check=True)

print(f"✅ Môi trường ADAS_DATA_ROOT đã sẵn sàng tại: {data_root}")
```

### Bước 3: Huấn Luyện YOLOv10 Và Đánh Giá Tracking
```bash
# Huấn luyện mô hình YOLOv10s 50 epochs
yolo detect train \
  data=/kaggle/input/01-triet-kaggle/bdd100k.yaml \
  model=yolov10s.pt \
  epochs=50 \
  imgsz=640 \
  batch=16 \
  device=0 \
  project=/kaggle/working/runs/detect \
  name=train_yolov10s_bdd100k
```

---

# PHẦN V: GIẢI ĐÁP CÁC CÂU HỎI KỸ THUẬT CỐT LÕI

## 11. CÂU HỎI VỀ DATALOADER, FILE PHI DỮ LIỆU & QUYỀN GHI READ-ONLY

### ❓ 1. Các file script (`.py`), file văn bản (`.txt`, `.md`), file cấu hình (`.yaml`, `.json`) nằm chung với Dataset có làm ảnh hưởng đến chất lượng huấn luyện không?
* **Khẳng định: HOÀN TOÀN KHÔNG ẢNH HƯỞNG GÌ.**
* **Cơ chế hoạt động của PyTorch/Ultralytics DataLoader**:
  - `DataLoader` hoạt động dựa vào chỉ định đường dẫn trong `bdd100k.yaml`: `path: canonical/BDD100K`, `train: images/100k/train`.
  - Bộ nạp dữ liệu chỉ quét chính xác các tệp có định dạng hình ảnh (`.jpg`, `.png`, `.jpeg`) và tìm file nhãn tương ứng.
  - Mọi tệp phi hình ảnh nằm ở thư mục cha hoặc thư mục song song (`verify_data.py`, `package_summary.json`, `SHA256SUMS.txt`,...) đều bị `DataLoader` **bỏ qua 100% (Ignored)**.
  - Các thông số toán học của mô hình (loss function, gradient, weights, mAP) không hề bị tác động bởi sự hiện diện của các tệp này.

### ❓ 2. Các file script có chạy được trên môi trường Kaggle không?
* **Có thể thực thi đọc (`Read & Execute`)**: Bạn có thể gọi `python /kaggle/input/.../verify_data.py` bình thường.
* **Cảnh giác lỗi Read-only**: Vùng `/kaggle/input/` là hệ thống tệp chỉ đọc. Do đó, tham số `--output` của script `prepare_member_view.py` bắt buộc phải trỏ vào `/kaggle/working/` (nơi có toàn quyền Đọc/Ghi), không được trỏ vào trong `/kaggle/input/`.

---

## 📌 KẾT LUẬN

1. Gói dữ liệu `01_TRIET_KAGGLE` là **gói huấn luyện chuyên sâu hoàn chỉnh 100%** của Triết.
2. Nội dung code và cấu hình trong gói này phục vụ trực tiếp cho cả 2 pha của **Pipeline Độc Lập**:
   - Cung cấp `bdd100k.yaml` để tự huấn luyện Detector mà không phụ thuộc vào ai.
   - Cung cấp cơ chế `prepare_member_view.py` để gộp với `00_SHARED_INTEGRATION`, cho phép Triết chạy kiểm thử bám vết thời gian thực ByteTrack trên chuỗi video tuần tự và đối chiếu nhãn 3D `label_02` lấy số liệu học thuật cho Luận văn.
3. Việc lưu trữ toàn văn các tệp cấu hình và mã nguồn này trong tài liệu giúp người dùng và AI có thể tra cứu, sao chép code và triển khai Notebook Kaggle tức thì mà không cần tốn thời gian truy quét Google Drive.
