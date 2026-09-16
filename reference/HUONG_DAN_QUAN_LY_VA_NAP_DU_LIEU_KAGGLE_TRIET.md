# HƯỚNG DẪN QUẢN LÝ VÀ NẠP DỮ LIỆU TỰ ĐỘNG LÊN KAGGLE (NHÁNH TRIẾT)

> **Thời điểm cập nhật**: 16/09/2026  
> **Phạm vi áp dụng**: Nhánh nghiên cứu Detection & Tracking của Triết (Nhiệm vụ `TR-01` $\rightarrow$ `TR-12`).  
> **Mục tiêu**: Cung cấp cẩm nang toàn diện về kiến trúc 2-Notebooks tối ưu (Data Prep Notebook $\rightarrow$ Kaggle Private Dataset $\rightarrow$ Master Training Notebook), giải thích tính tương thích 100% với hệ thống KLTN-ADAS.

---

## 📋 1. TỔNG QUAN KIẾN TRÚC DỮ LIỆU DỰ ÁN

Hệ sinh thái KLTN-ADAS áp dụng nguyên tắc **Tách biệt tuyệt đối giữa Code và Data Payload**:

```
[ BƯỚC A: DATA PREPARATION NOTEBOOK (Chạy 1 lần duy nhất) ]
  1. Tải 01_TRIET_KAGGLE.zip & 00_SHARED_INTEGRATION.zip từ Google Drive (gdown).
  2. Giải nén vào /kaggle/working/data/canonical/...
  3. Bấm "Save & Run All (Commit)".
  4. Tại trang Output của Notebook A ──► Bấm "Create New Dataset" ──► Đặt tên "kltn-adas-merged-data" (Private).

                                      │
                                      ▼
[ BƯỚC B: MASTER TRAINING NOTEBOOK (BƯỚC 11 Trong Tài Liệu) ]
  • Mount Dataset vừa tạo: /kaggle/input/kltn-adas-merged-data
  • Mount Source Bundle: /kaggle/input/kltn-adas-source-bundle

  🧩 Cell 1: Cài ultralytics, set ADAS_DATA_ROOT=/kaggle/input/kltn-adas-merged-data, bung source code.
  🧩 Cell 2: Kiểm tra GPU & Pytest xác thực.
  🧩 Cell 3: Convert nhãn BDD100K & Symlink ảnh.
  🧩 Cell 4: Tạo bdd100k.yaml.
  🧩 Cell 5: Train YOLOv10 (50 epochs).
  🧩 Cell 6: Eval mAP & ByteTrack Adapter.
  🧩 Cell 7: Tính SHA-256 best.pt & Zip artifacts bàn giao.
```

### Chi tiết 2 gói dữ liệu phục vụ Triết:
1. **`01_TRIET_KAGGLE` (4.36 GiB - 159,728 files)**: Chứa dữ liệu gốc `BDD100K` (`69,863` ảnh train có nhãn, `10,000` ảnh val có nhãn). Đã loại bỏ tập test không nhãn để ngăn ngừa rò rỉ dữ liệu.
2. **`00_SHARED_INTEGRATION` (4.96 GiB - 6,607 files)**: Chứa dữ liệu dùng chung (`KITTI Tracking`, `KITTI Depth`, `Integration manifests`) phục vụ bài toán bám vết ByteTrack và Replay Full Pipeline 3 thành viên.

---

## 🏗️ 2. NGUYÊN TẮC HỢP NHẤT DỮ LIỆU VÀ TÍNH TƯƠNG THÍCH CHỨC NĂNG

### Tại sao gộp 2 gói dữ liệu lại đúng 100% với thiết kế dự án?
Nhiều thành viên lo lắng việc nạp gộp `01_TRIET_KAGGLE` và `00_SHARED_INTEGRATION` vào cùng một thư mục có thể gây đè file hoặc sai lệch chức năng. Tuy nhiên, **đây chính là thiết kế chuẩn bắt buộc** được nhóm quy định trong tài liệu [`Data/README.md`](file:///j:/Capstone/KLTN-ADAS/Data/README.md) và script [`prepare_member_view.py`](file:///i:/01_TRIET_KAGGLE/01_TRIET_KAGGLE/prepare_member_view.py).

#### A. Cấu trúc không bao giờ bị ghi đè (No Directory Collision)
Hai gói dữ liệu nằm ở hai nhánh con hoàn toàn độc lập trong cây thư mục `canonical/`:
```text
/kaggle/input/kltn-adas-merged-data/ (Biến môi trường ADAS_DATA_ROOT)
└── canonical/
    ├── BDD100K/              <-- Từ gói 01_TRIET_KAGGLE (Train & Val YOLOv10)
    ├── KITTI/                <-- Từ gói 00_SHARED_INTEGRATION (Benchmark ByteTrack)
    │   └── Tracking/
    └── Integration/          <-- Từ gói 00_SHARED_INTEGRATION (Full Pipeline Replay)
```

#### B. Các chức năng tự động định tuyến dữ liệu (Data Resolution)
Các module Python trong `adas_baselines` truy cập dữ liệu thông qua biến môi trường `ADAS_DATA_ROOT`:
* **Huấn luyện YOLOv10 (`bdd100k.py`)**: Tự động trỏ tới `ADAS_DATA_ROOT / "canonical/BDD100K"`.
* **Đánh giá ByteTrack (`external.py`)**: Tự động trỏ tới `ADAS_DATA_ROOT / "canonical/KITTI/Tracking"`.
* **Full Pipeline Replay (`pipeline.py`)**: Tự động trỏ tới `ADAS_DATA_ROOT / "canonical/Integration"`.

---

## ⚡ 3. NOTEBOOK A: DATA PREPARATION NOTEBOOK (TẢI TỰ ĐỘNG & TẠO DATASET)

Notebook này chạy 1 lần duy nhất để tải 2 file zip từ Google Drive về, giải nén và tạo Kaggle Private Dataset:

```python
# [NOTEBOOK DATA PREP - CELL 1]
import os, sys

!pip install -q --no-warn-conflicts gdown

ID_TRIET_KAGGLE = "FILE_ID_CUA_01_TRIET_KAGGLE_ZIP"
ID_SHARED_INTEGRATION = "FILE_ID_CUA_00_SHARED_INTEGRATION_ZIP"
DATA_ROOT = "/kaggle/working/data"

print("⏳ Đang tải gói 01_TRIET_KAGGLE (4.36GB)...")
!gdown --id {ID_TRIET_KAGGLE} -O /kaggle/working/01_TRIET_KAGGLE.zip

print("⏳ Đang tải gói 00_SHARED_INTEGRATION (4.96GB)...")
!gdown --id {ID_SHARED_INTEGRATION} -O /kaggle/working/00_SHARED_INTEGRATION.zip

print("⏳ Đang giải nén và hợp nhất dữ liệu...")
os.makedirs(DATA_ROOT, exist_ok=True)
!unzip -q -o /kaggle/working/01_TRIET_KAGGLE.zip -d {DATA_ROOT}
!unzip -q -o /kaggle/working/00_SHARED_INTEGRATION.zip -d {DATA_ROOT}

os.remove("/kaggle/working/01_TRIET_KAGGLE.zip")
os.remove("/kaggle/working/00_SHARED_INTEGRATION.zip")
print("✅ Đã hoàn tất! Hãy nhấn Save & Run All (Commit) rồi Create Dataset từ Output.")
```

Sau khi Commit Notebook A thành công $\rightarrow$ Vào giao diện Output $\rightarrow$ Bấm **Create New Dataset** $\rightarrow$ Đặt tên `kltn-adas-merged-data` (Private).

---

## 🎯 4. NOTEBOOK B: MASTER TRAINING NOTEBOOK (BƯỚC 11)

Đính kèm Dataset `kltn-adas-merged-data` vừa tạo ở Bước 3. Code Cell 1 vô cùng ngắn gọn và mượt mà:

```python
# [CELL 1] Cài đặt Môi trường, Thiết lập ADAS_DATA_ROOT & Bung Mã nguồn Dự án
import os, sys, shutil

# 1. Cài đặt các thư viện cần thiết
!pip install -q --no-warn-conflicts ultralytics==8.2.50 lapx cython_bbox

# 2. Định nghĩa cấu trúc thư mục làm việc và trỏ ADAS_DATA_ROOT về Private Dataset
WORKSPACE = "/kaggle/working/KLTN_Detection"
DATASET_INPUT = "/kaggle/input/kltn-adas-merged-data"
os.environ["ADAS_DATA_ROOT"] = DATASET_INPUT if os.path.exists(DATASET_INPUT) else "/kaggle/input/bdd100k-dataset"
os.makedirs(WORKSPACE, exist_ok=True)
os.chdir(WORKSPACE)
print(f"✅ Đã thiết lập ADAS_DATA_ROOT = {os.environ['ADAS_DATA_ROOT']}")

# 3. Trích xuất mã nguồn tự động từ bundle
BUNDLE_FILE = "/kaggle/input/kltn-adas-source-bundle/FULL_SOURCE_BUNDLE.md"
if os.path.exists(BUNDLE_FILE):
    print("⏳ Đang tự động phục dựng mã nguồn...")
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

# 4. Đăng ký package adas_baselines ở dạng editable
if os.path.exists(os.path.join(WORKSPACE, "pyproject.toml")):
    !pip install -e . -q

print("🎉 Môi trường và Dữ liệu đã sẵn sàng 100% để thực thi!")
```

---

## 🔍 5. BẢNG XÁC MINH TOÀN VẸN VÀ TUÂN THỦ QUY CHUẨN

| Hạng mục kiểm tra | Quy chuẩn dự án | Trạng thái thực tế | Đánh giá |
| :--- | :--- | :--- | :---: |
| **Tiết kiệm GPU Quota** | Không tốn thời gian tải lại mạng ở mỗi phiên Train. | Đã nạp 1 lần ở Notebook A, Notebook B đính kèm Read-Only. | **ĐẠT (PASS)** |
| **Số lượng ảnh Train** | BDD100K exact `69,863` labeled images. | Đã xác minh qua `package_inventory.csv`. | **ĐẠT (PASS)** |
| **Số lượng ảnh Val** | BDD100K exact `10,000` labeled images. | Đã xác minh qua `package_inventory.csv`. | **ĐẠT (PASS)** |
| **Tính Toàn Vẹn SHA-256** | File `SHA256SUMS.txt` dài 19.7 MB chứa mã băm mọi file. | Kiểm tra qua `verify_data.py`. | **ĐẠT (PASS)** |
| **Bảo mật Data** | Không public dữ liệu private của dự án. | Kaggle Private Dataset trỏ vào `/kaggle/input/`. | **ĐẠT (PASS)** |
