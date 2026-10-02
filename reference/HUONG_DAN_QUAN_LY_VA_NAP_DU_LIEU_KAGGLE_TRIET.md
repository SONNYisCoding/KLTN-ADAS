# HƯỚNG DẪN QUẢN LÝ VÀ NẠP DỮ LIỆU CHUẨN LÊN KAGGLE (NHÁNH TRIẾT)

> **Thời điểm cập nhật**: 17/09/2026  
> **Phạm vi áp dụng**: Nhánh nghiên cứu Detection & Tracking của Triết (Nhiệm vụ `TR-01` $\rightarrow$ `TR-12`).  
> **Mục tiêu**: Cung cấp hướng dẫn toàn diện về quy trình chuẩn hóa dữ liệu trực tiếp (Flat `canonical.zip` Direct Upload $\rightarrow$ Kaggle Private Dataset $\rightarrow$ Master Training Notebook), loại bỏ 100% rủi ro giới hạn Google Drive và bảo đảm tính tương thích 100% với hệ thống KLTN-ADAS.

---

## 📋 1. TỔNG QUAN KIẾN TRÚC DỮ LIỆU DỰ ÁN

Hệ sinh thái KLTN-ADAS áp dụng nguyên tắc **Tách biệt tuyệt đối giữa Code và Data Payload**:

```text
[ BƯỚC A: TẠO GÓI NẠP CHUẨN CANONICAL TRÊN MÁY LOCAL ]
  1. Gom 3 thư mục dữ liệu (BDD100K, KITTI, Integration) vào chung 1 thư mục mẹ tên là "canonical".
  2. Nén thư mục "canonical" thành 1 file duy nhất "canonical.zip".

                                       │
                                       ▼
[ BƯỚC B: TẠO KAGGLE PRIVATE DATASET (Chạy 1 lần duy nhất) ]
  1. Mở Kaggle.com ──► Create New Dataset ──► Kéo thả file "canonical.zip".
  2. Đặt tên Dataset: "kltn-adas-merged-data" (Chế độ Private).
  3. Serve                                        ▼
[ BƯỚC C: MASTER TRAINING NOTEBOOK (KIẾN TRÚC 3 TẦNG KAGGLE) ]
  • Mount Data Payload:        /kaggle/input/kltn-adas-merged-data (10.59 GB)
  • Mount Config & Metadata:   /kaggle/input/kltn-adas-config (~50 MB)
  • Mount Source Bundle:       /kaggle/input/kltn-adas-source-bundle (~300 KB)

  🧩 Cell 1: Thiết lập ADAS_DATA_ROOT, ADAS_CONFIG_ROOT, cài đặt môi trường & bung source.
  🧩 Cell 2: Kiểm tra GPU & Pytest xác thực codebase.
  🧩 Cell 3: Convert nhãn BDD100K & Symlink ảnh (dùng bdd100k.py).
  🧩 Cell 4: Nạp bdd100k.yaml trực tiếp từ ADAS_CONFIG_ROOT/01_detection_tracking/bdd100k.yaml.
  🧩 Cell 5: Train YOLOv10 (50 epochs).
  🧩 Cell 6: Eval mAP & ByteTrack Adapter độc lập trên 18 KITTI tracking sequences.
  🧩 Cell 7: Tính SHA-256 best.pt & Zip artifacts bàn giao.
```

### Chi tiết 3 tầng tài nguyên phục vụ nhánh Triết:
1. **Tầng 1 - Data Payload (`kltn-adas-merged-data` - 10.59 GiB)**:
   - `canonical/BDD100K/` (`69,863` ảnh train có nhãn, `10,000` ảnh val có nhãn).
   - `canonical/KITTI/Tracking/` (Dữ liệu tracking benchmark cho ByteTrack - 21 train seqs, 29 test seqs).
   - `canonical/Integration/` (Dữ liệu Replay Full Pipeline 3 thành viên: dev/val/test splits).
2. **Tầng 2 - Source Code (`kltn-adas-source-bundle` - ~300 KB)**:
   - Gói markdown đóng gói toàn bộ mã nguồn Python (`FULL_SOURCE_BUNDLE.md`).
3. **Tầng 3 - Cấu hình & Siêu dữ liệu (`kltn-adas-config` - ~50 MB)**:
   - Lưu trữ toàn bộ file cấu hình, metadata catalogs, checksums và verification scripts bị tách rời khỏi `canonical/` khi đóng gói dữ liệu nặng.
   - Gồm 2 thư mục thành phần:
     - **`00_itegration/`**: Chứa toàn bộ nội dung trong `00_SHARED_INTEGRATION` (ngoại trừ `canonical/`), bao gồm template đồng bộ thời gian `configs/timebase.template.yaml`, script kiểm định `verify_data.py`, `prepare_member_view.py`, metadata `dataset_catalog.json`, `package_summary.json`, `mount_points.json`, `package_inventory.csv`, `SHA256SUMS.txt`, `SEALED_TEST_NOTICE.md`.
     - **`01_detection_tracking/`**: Chứa toàn bộ nội dung trong `01_TRIET_KAGGLE/01_TRIET_KAGGLE` (ngoại trừ `canonical/`), bao gồm file cấu hình huấn luyện chuẩn `bdd100k.yaml`, `dataset_catalog.json`, `package_summary.json`, `mount_points.json`, `prepare_member_view.py`, `verify_data.py`, `package_inventory.csv`, `SHA256SUMS.txt`, `README_START_HERE.md`, `KAGGLE_UPLOAD.md`.

---

## 🏗️ 2. NGUYÊN TẮC HỢP NHẤT DỮ LIỆU VÀ TÍNH TƯƠNG THÍCH CHỨC NĂNG

### Cấu trúc thư mục đĩa phẳng (Flat Directory Structure)
Ba phần dữ liệu nằm ở các nhánh con hoàn toàn độc lập trong cùng một gốc `canonical/`:
```text
/kaggle/input/kltn-adas-merged-data/ (Biến môi trường ADAS_DATA_ROOT)
└── canonical/
    ├── BDD100K/              <-- Dữ liệu Train & Val YOLOv10 (Nhánh Triết)
    ├── KITTI/                <-- Dữ liệu Benchmark ByteTrack (Dùng chung)
    │   └── Tracking/
    └── Integration/          <-- Dữ liệu Full Pipeline Replay (Dùng chung)
```

### Cấu trúc thư mục tầng Cấu hình (`kltn-adas-config`)
```text
/kaggle/input/kltn-adas-config/ (Biến môi trường ADAS_CONFIG_ROOT)
├── 00_itegration/            <-- Cấu hình dùng chung và Replay Devkit
│   ├── configs/
│   │   └── timebase.template.yaml
│   ├── frozen_checkpoints/
│   │   └── README.md
│   ├── dataset_catalog.json
│   ├── mount_points.json
│   ├── package_inventory.csv
│   ├── package_summary.json
│   ├── prepare_member_view.py
│   ├── README_START_HERE.md
│   ├── SEALED_TEST_NOTICE.md
│   ├── SHA256SUMS.txt
│   └── verify_data.py
└── 01_detection_tracking/    <-- Cấu hình Detection & Tracking (Triết)
    ├── bdd100k.yaml          <-- File cấu hình chuẩn nạp cho YOLOv10 train()
    ├── dataset_catalog.json
    ├── KAGGLE_UPLOAD.md
    ├── mount_points.json
    ├── package_inventory.csv
    ├── package_summary.json
    ├── prepare_member_view.py
    ├── README_START_HERE.md
    ├── SHA256SUMS.txt
    └── verify_data.py
```

### Các chức năng tự động định tuyến dữ liệu & cấu hình (Data & Config Resolution)
Các module Python trong `adas_baselines` truy cập dữ liệu thông qua biến môi trường `ADAS_DATA_ROOT` và `ADAS_CONFIG_ROOT`:
* **Huấn luyện YOLOv10 (`bdd100k.py`)**: Tự động trỏ tới `ADAS_DATA_ROOT / "canonical/BDD100K"`.
* **Cấu hình YOLOv10**: Nạp trực tiếp từ `ADAS_CONFIG_ROOT / "01_detection_tracking/bdd100k.yaml"`.
* **Đánh giá ByteTrack (`external.py`)**: Tự động trỏ tới `ADAS_DATA_ROOT / "canonical/KITTI/Tracking"`.
* **Full Pipeline Replay (`pipeline.py`)**: Tự động trỏ tới `ADAS_DATA_ROOT / "canonical/Integration"` kết hợp cấu hình `ADAS_CONFIG_ROOT / "00_itegration/configs/timebase.template.yaml"`.
* **Kiểm định toàn vẹn**: Thực thi `python /kaggle/input/kltn-adas-config/00_itegration/verify_data.py` hoặc `01_detection_tracking/verify_data.py`.

---

## ⚡ 3. HƯỚNG DẪN TẠO VÀ UPLOAD DATASET LÊN KAGGLE (THAO TÁC 1 LẦN)

### 3.1. Tạo Dataset Dữ liệu Nặng: `kltn-adas-merged-data` (10.59 GB)
1. Mở máy tính cá nhân, tạo một thư mục làm việc tạm đặt tên là **`canonical`**.
2. Copy 3 thư mục dữ liệu vào bên trong thư mục `canonical`:
   * `BDD100K` (từ gói `01_TRIET_KAGGLE`)
   * `KITTI` (từ gói `00_SHARED_INTEGRATION`)
   * `Integration` (từ gói `00_SHARED_INTEGRATION`)
3. **Thao tác nén chuẩn**: Bôi đen/Chọn cả 3 thư mục con này (`BDD100K`, `KITTI`, `Integration`) $\rightarrow$ Nhấp chuột phải chọn **Compress to ZIP** $\rightarrow$ Đặt tên file nén là **`canonical.zip`**.  
   *(Lưu ý: Không nhấp chuột phải vào thư mục mẹ `canonical` để nén, vì Kaggle sẽ dùng tên file zip tạo thêm 1 thư mục `canonical` gây ra lỗi lồng 2 tầng thư mục trùng tên).*
4. Upload lên Kaggle:
   - Truy cập [Kaggle.com](https://www.kaggle.com) $\rightarrow$ **`+ Create`** $\rightarrow$ **`New Dataset`**.
   - Kéo thả file **`canonical.zip`**.
   - Đặt tên Dataset: **`kltn-adas-merged-data`** (Private) $\rightarrow$ Nhấn **Create**.

### 3.2. Tạo Dataset Cấu hình Siêu nhẹ: `kltn-adas-config` (~50 MB)
1. Trên máy cá nhân, tạo thư mục làm việc tên là **`kltn-adas-config`**.
2. Bên trong tạo 2 thư mục con:
   * **`00_itegration`**: Copy toàn bộ nội dung trong `h:\My Drive\KLTN-ADAS\Data\00_SHARED_INTEGRATION` (ngoại trừ thư mục `canonical`) vào đây.
   * **`01_detection_tracking`**: Copy toàn bộ nội dung trong `h:\My Drive\KLTN-ADAS\Data\01_TRIET_KAGGLE\01_TRIET_KAGGLE` (ngoại trừ thư mục `canonical`) vào đây.
3. Nén thư mục hoặc trực tiếp upload thư mục `kltn-adas-config` lên Kaggle:
   - Nhấn **`+ Create`** $\rightarrow$ **`New Dataset`**.
   - Đặt tên Dataset: **`kltn-adas-config`** (Private) $\rightarrow$ Nhấn **Create**.
   - Kết quả đường dẫn Kaggle: `/kaggle/input/kltn-adas-config/00_itegration/` và `/kaggle/input/kltn-adas-config/01_detection_tracking/`.

---

## 🎯 4. MASTER TRAINING NOTEBOOK (CELL 1 KIẾN TRÚC SẠCH)

Khi khởi tạo Master Training Notebook, đính kèm cả 3 Dataset (`kltn-adas-merged-data`, `kltn-adas-config`, `kltn-adas-source-bundle`). Mã nguồn Cell 1 đạt chuẩn Kiến trúc Sạch (Clean Architecture) cực kỳ ngắn gọn và mượt mà:

```python
# [CELL 1] Cài đặt Môi trường, Thiết lập ADAS_DATA_ROOT & ADAS_CONFIG_ROOT
import os, sys, shutil
from pathlib import Path

# 1. Cài đặt các thư viện cần thiết
!pip install -q --no-warn-conflicts ultralytics==8.2.50 lapx cython_bbox

# 2. Định nghĩa cấu trúc thư mục làm việc và trỏ ADAS_DATA_ROOT với chuỗi Fallback Chain an toàn
WORKSPACE = "/kaggle/working/KLTN_Detection"

DATASET_INPUT_PRIMARY = "/kaggle/input/datasets/sonnyiscoding/kltn-adas-merged-data"
DATASET_INPUT_SECONDARY = "/kaggle/input/kltn-adas-merged-data"

if os.path.exists(DATASET_INPUT_PRIMARY):
    os.environ["ADAS_DATA_ROOT"] = DATASET_INPUT_PRIMARY
elif os.path.exists(DATASET_INPUT_SECONDARY):
    os.environ["ADAS_DATA_ROOT"] = DATASET_INPUT_SECONDARY
else:
    os.environ["ADAS_DATA_ROOT"] = "/kaggle/input/bdd100k-dataset"

print(f"✅ ADAS_DATA_ROOT đã trỏ tới: {os.environ['ADAS_DATA_ROOT']}")

# 3. Thiết lập ADAS_CONFIG_ROOT (Trỏ tới kltn-adas-config)
CONFIG_INPUT_PRIMARY = "/kaggle/input/datasets/sonnyiscoding/kltn-adas-config"
CONFIG_INPUT_SECONDARY = "/kaggle/input/kltn-adas-config"

if os.path.exists(CONFIG_INPUT_PRIMARY):
    os.environ["ADAS_CONFIG_ROOT"] = CONFIG_INPUT_PRIMARY
elif os.path.exists(CONFIG_INPUT_SECONDARY):
    os.environ["ADAS_CONFIG_ROOT"] = CONFIG_INPUT_SECONDARY
else:
    os.environ["ADAS_CONFIG_ROOT"] = ""
    print("⚠️ CẢNH BÁO: Chưa tìm thấy dataset kltn-adas-config!")

if os.environ.get("ADAS_CONFIG_ROOT"):
    print(f"✅ ADAS_CONFIG_ROOT đã trỏ tới: {os.environ['ADAS_CONFIG_ROOT']}")
    # Hiển thị kiểm tra nhanh sự hiện diện của bdd100k.yaml
    cfg_file = Path(os.environ["ADAS_CONFIG_ROOT"]) / "01_detection_tracking" / "bdd100k.yaml"
    print(f"   - File bdd100k.yaml: {'TỒN TẠI' if cfg_file.exists() else 'CHƯA TÌM THẤY'} ({cfg_file})")

# 4. Trích xuất mã nguồn tự động từ bundle (Chuẩn hóa CRLF thành LF cho Linux)
BUNDLE_FILE_PRIMARY = "/kaggle/input/datasets/sonnyiscoding/kltn-adas-source-bundle/FULL_SOURCE_BUNDLE.md"
BUNDLE_FILE_SECONDARY = "/kaggle/input/kltn-adas-source-bundle/FULL_SOURCE_BUNDLE.md"
BUNDLE_FILE = BUNDLE_FILE_PRIMARY if os.path.exists(BUNDLE_FILE_PRIMARY) else BUNDLE_FILE_SECONDARY

if os.path.exists(BUNDLE_FILE):
    print("⏳ Đang tự động phục dựng 69 files mã nguồn từ bundle...")
    with open(BUNDLE_FILE, 'r', encoding='utf-8') as f:
        content = f.read().replace('\r\n', '\n')
    repo_marker = '==== REPOSITORY_PAYLOAD_START ===='
    if repo_marker in content:
        content = content.split(repo_marker)[-1]
        blocks = content.split('=== START FILE: ')[1:]
        for b in blocks:
            rel_path = b.split(' ===')[0].strip()
            raw_content = b.split('--- RAW CONTENT BEGIN ---\n')[1].split('\n--- RAW CONTENT END ---')[0]
            target_path = os.path.join(WORKSPACE, rel_path)
            os.makedirs(os.path.dirname(target_path), exist_ok=True)
            with open(target_path, 'w', encoding='utf-8', newline='\n') as out_f:
                out_f.write(raw_content)
        print(f"✅ Phục dựng thành công {len(blocks)} files mã nguồn vào {WORKSPACE}!")

# 5. Đăng ký package adas_baselines ở dạng editable
if os.path.exists(os.path.join(WORKSPACE, "pyproject.toml")):
    !pip install -e {WORKSPACE} -q

print("🎉 Môi trường, Cấu hình và Dữ liệu đã sẵn sàng 100% để thực thi!")
```

---

## 🔄 5. QUY TRÌNH NẠP CHECKPOINT & HUẤN LUYỆN NỐI TIẾP ĐA PHIÊN (MULTI-SESSION RESUME WORKFLOW)

Do giới hạn cứng **12 giờ/session** của Kaggle, trong khi tập dữ liệu BDD100K gồm 70.000 ảnh:
* **`YOLOv10-N`**: Hoàn tất 50 Epochs trong **1 phiên duy nhất** ($\approx 11.4\text{ giờ}$).
* **`YOLOv10-S`**: Cần **2 phiên** ($\approx 18.0\text{ giờ}$ tổng cộng: Pha 1 chạy $\approx 33$ Epochs; Pha 2 chạy tiếp $34 \rightarrow 50$ Epochs).
* **`YOLOv10-M`**: Cần **3 phiên** ($\approx 33.5\text{ giờ}$ tổng cộng: Pha 1 chạy 17 Epochs; Pha 2 chạy $18 \rightarrow 34$ Epochs; Pha 3 chạy $35 \rightarrow 50$ Epochs).

### 5.1. Quy trình 4 Bước Thao tác Chuẩn hóa cho Pha Tiếp theo (Khuyên dùng)
Để bảo toàn 100% output, append liên tục `results.csv` và vẽ biểu đồ 50 epochs hoàn chỉnh:
1. **Bước 1 (Tạo Dataset từ Output)**: Tại tab **Output** của Notebook pha trước, bấm nút **`Create Dataset`** đặt tên: `<tên_notebook>_to_phase_<số_pha>` (Ví dụ: `kltn-detection-v2-yolov10s-to-phase-2` hoặc `kltn-detection-v2-yolov10m-to-phase-2`).
2. **Bước 2 (Nhân bản Notebook)**: Từ Notebook pha trước, chọn nút **`Copy & Edit`** và đổi tên Notebook thành: `<tên_notebook>_phase_<số_pha>` (Ví dụ: `KLTN_Detection_v2_yolov10s_phase2`).
3. **Bước 3 (Gắn Input Dataset)**: Bấm **`+ Add Input`** $\rightarrow$ Tab **`Your Work`** $\rightarrow$ Chọn Dataset vừa tạo ở Bước 1 $\rightarrow$ Bấm **Add**.
4. **Bước 4 (Thực thi)**: Bấm **`Save Version` $\rightarrow$ `Save & Run All (Commit)`**. Hệ thống sẽ chạy tuần tự Cell 1 $\rightarrow$ 4 ($\sim 40\text{s}$), sau đó Cell 5-A sẽ tự động copy thư mục `runs` cũ vào workspace và kích hoạt `resume=True`.

### 5.2. Mã nguồn Cell 5-A Chuẩn mực (Ghi nối tiếp results.csv & best.pt)
```python
# [CELL 5-A] Huấn luyện Nối tiếp từ Dataset Pha trước (Tự động khôi phục runs & ghi nối tiếp results.csv)
import os, shutil, torch
from ultralytics import YOLO

# 🛠 1. Khắc phục PyTorch 2.6+ weights_only cho Ultralytics Checkpoints
_orig_torch_load = torch.load
def _patched_torch_load(*args, **kwargs):
    if "weights_only" not in kwargs: kwargs["weights_only"] = False
    return _orig_torch_load(*args, **kwargs)
torch.load = _patched_torch_load

# 📌 2. Cấu hình bài toán và đường dẫn nguồn từ Dataset vừa tạo
#    - YOLOv10-S (Pha 2): RUN_NAME = "yolov10s_screening"
#    - YOLOv10-M (Pha 2): RUN_NAME = "yolov10m_screening"
#    - YOLOv10-M (Pha 3): RUN_NAME = "yolov10m_screening"
RUN_NAME = "yolov10s_screening"

# Đường dẫn nguồn từ Dataset Input (Thay đúng tên Dataset bạn đã tạo ở Bước 1)
SRC_RUN_DIR = f"/kaggle/input/datasets/sonnyiscoding/kltn-detection-v2-yolov10s-to-phase-2/KLTN_Detection/runs/detect/{RUN_NAME}"
DST_RUN_DIR = f"runs/detect/{RUN_NAME}"

# 📦 3. Khôi phục toàn bộ thư mục runs cũ (weights, results.csv, args.yaml) vào Workspace
if not os.path.exists(DST_RUN_DIR):
    if os.path.exists(SRC_RUN_DIR):
        print(f"📦 Đang nạp thư mục runs cũ từ Dataset vào {DST_RUN_DIR}...")
        shutil.copytree(SRC_RUN_DIR, DST_RUN_DIR, dirs_exist_ok=True)
        print("✅ Đã khôi phục dữ liệu runs thành công! results.csv sẽ được ghi nối tiếp.")
    else:
        raise FileNotFoundError(f"❌ Không tìm thấy thư mục nguồn tại: {SRC_RUN_DIR}. Vui lòng kiểm tra lại tên Dataset Input!")

# 🚀 4. Kích hoạt Resume Training trực tiếp từ file last.pt trong không gian làm việc
LOCAL_LAST_CKPT = f"{DST_RUN_DIR}/weights/last.pt"
print(f"🔄 Bắt đầu HUẤN LUYỆN NỐI TIẾP từ: {LOCAL_LAST_CKPT}...")

model = YOLO(LOCAL_LAST_CKPT)
results = model.train(resume=True)

print(f"🎉 Huấn luyện nối tiếp hoàn tất! results.csv và best.pt đã được cập nhật trọn vẹn tại {DST_RUN_DIR}!")
```

---

## 🔄 6. QUY TRÌNH TẬP HỢP CHECKPOINTS GIỮA CÁC TÀI KHOẢN (MULTI-ACCOUNT AGGREGATION PROTOCOL)

Khi chạy song song 3 tài khoản ở Phase 1 (Screening TR-04/05/06), kết quả cần được tập hợp về **Account 1 (Triết chính)** để thực hiện các bước tuần tự Phase 2 (TR-07 -> TR-12):

### 1. Nguyên lý Container Clean State khi mở Session mới
- Mỗi phiên làm việc mới trên Kaggle (hoặc khi bấm *Save & Run All / Commit*), máy chủ Docker được khởi tạo ở trạng thái sạch (`fresh container`).
- Thư mục làm việc được khởi tạo lại và tự động chạy nối tiếp từ Cell 1 đến Cell 4 ($\sim 45\text{s}$) để cài đặt dependencies và mount lại môi trường làm việc.

### 2. Hai Phương án Tập hợp Checkpoints về Account 1

- **Phương án A (Khuyên dùng - Trực quan via Local Download/Upload)**:
  1. **Tải file kết quả**: Sau khi Account 2 (`yolov10s`) và Account 3 (`yolov10m`) hoàn thành tất cả các pha huấn luyện, truy cập tab **Output** trên trình duyệt, tải file `best.pt` hoặc zip artifacts về đĩa máy tính.
  2. **Upload lên Account 1**: Mở Notebook ở **Account 1**, chọn **"+ Add Input" $\rightarrow$ "Upload New Dataset"**, tải 2 file vừa download lên dưới dạng Input Datasets.
  3. **Mount tự động**: Máy chủ Account 1 tự động nhận 2 file weights tại:
     - `/kaggle/input/yolov10s-screening-weights/best.pt`
     - `/kaggle/input/yolov10m-screening-weights/best.pt`

- **Phương án B (Tạo Kaggle Dataset trực tiếp trên Cloud)**:
  1. Tại trang Output của Account 2 & 3, bấm nút **"Create Dataset"** và bật chế độ Public (hoặc Share cho Account 1).
  2. Mở Notebook trên Account 1, bấm **"+ Add Input"**, tìm tên Dataset vừa tạo và bấm **Add**.

---

## 🚀 7. KHẢ NĂNG MỞ RỘNG CHO GIAI ĐOẠN TIẾP THEO (MULTITASK SOTA & END-TO-END)

Quy trình nạp dữ liệu đĩa phẳng với gốc `canonical/` mang lại khả năng mở rộng tuyệt vời:
* **Tích hợp phần của Khang & Quân**: Sau này khi cần làm bài toán MultiTask SOTA hoặc Benchmark Full Pipeline toàn nhóm, chỉ cần dùng tính năng **"New Version"** trên Dataset `kltn-adas-merged-data` để upload bổ sung gói `02_QUAN_CULANE` (thư mục `CULane`) và `03_KHANG_DEPTH_TTC` (thư mục `NYUv2_TTC`).
* **Hệ thống mở rộng phẳng**:
  ```text
  /kaggle/input/kltn-adas-merged-data/
  └── canonical/
      ├── BDD100K/       <-- Triết (Detection & Tracking)
      ├── KITTI/         <-- Dùng chung (Tracking)
      ├── Integration/   <-- Dùng chung (Replay)
      ├── CULane/        <-- Quân (Lane Detection)
      └── NYUv2_TTC/     <-- Khang (Depth Estimation)
  ```
* Toàn bộ dự án sẽ dùng chung một Dataset duy nhất mà không cần thay đổi bất kỳ dòng mã nguồn truy xuất dữ liệu nào.

