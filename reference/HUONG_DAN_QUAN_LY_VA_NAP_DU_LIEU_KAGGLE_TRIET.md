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
  3. Server Kaggle tự động giải nén ngầm cho ra cây đĩa chuẩn:
     /kaggle/input/kltn-adas-merged-data/canonical/
     ├── BDD100K/
     ├── KITTI/
     └── Integration/

                                       │
                                       ▼
[ BƯỚC C: MASTER TRAINING NOTEBOOK (BƯỚC 11 Trong Tài Liệu) ]
  • Mount Dataset: /kaggle/input/kltn-adas-merged-data
  • Mount Source Bundle: /kaggle/input/kltn-adas-source-bundle

  🧩 Cell 1: Trỏ ADAS_DATA_ROOT=/kaggle/input/kltn-adas-merged-data & cài đặt môi trường.
  🧩 Cell 2: Kiểm tra GPU & Pytest xác thực.
  🧩 Cell 3: Convert nhãn BDD100K & Symlink ảnh.
  🧩 Cell 4: Tạo bdd100k.yaml.
  🧩 Cell 5: Train YOLOv10 (50 epochs).
  🧩 Cell 6: Eval mAP & ByteTrack Adapter.
  🧩 Cell 7: Tính SHA-256 best.pt & Zip artifacts bàn giao.
```

### Chi tiết dữ liệu phục vụ nhánh Triết:
1. **`BDD100K` (4.36 GiB - 159,728 files)**: Chứa dữ liệu gốc `BDD100K` (`69,863` ảnh train có nhãn, `10,000` ảnh val có nhãn). Đã loại bỏ tập test không nhãn để ngăn ngừa rò rỉ dữ liệu.
2. **`KITTI Tracking` & `Integration` (4.96 GiB - 6,607 files)**: Chứa dữ liệu dùng chung (`KITTI Tracking`, `Integration manifests`) phục vụ bài toán bám vết ByteTrack và Replay Full Pipeline 3 thành viên.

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

### Các chức năng tự động định tuyến dữ liệu (Data Resolution)
Các module Python trong `adas_baselines` truy cập dữ liệu thông qua biến môi trường `ADAS_DATA_ROOT`:
* **Huấn luyện YOLOv10 (`bdd100k.py`)**: Tự động trỏ tới `ADAS_DATA_ROOT / "canonical/BDD100K"`.
* **Đánh giá ByteTrack (`external.py`)**: Tự động trỏ tới `ADAS_DATA_ROOT / "canonical/KITTI/Tracking"`.
* **Full Pipeline Replay (`pipeline.py`)**: Tự động trỏ tới `ADAS_DATA_ROOT / "canonical/Integration"`.

---

## ⚡ 3. HƯỚNG DẪN TẠO VÀ UPLOAD DATASET LÊN KAGGLE (THAO TÁC 1 LẦN)

### Bước 1: Đóng gói chuẩn hóa trên máy cá nhân (Local Machine)
1. Mở máy tính cá nhân, tạo một thư mục làm việc tạm đặt tên là **`canonical`**.
2. Copy 3 thư mục dữ liệu vào bên trong thư mục `canonical`:
   * `BDD100K` (từ gói `01_TRIET_KAGGLE`)
   * `KITTI` (từ gói `00_SHARED_INTEGRATION`)
   * `Integration` (từ gói `00_SHARED_INTEGRATION`)
3. **Thao tác nén chuẩn**: Bôi đen/Chọn cả 3 thư mục con này (`BDD100K`, `KITTI`, `Integration`) $\rightarrow$ Nhấp chuột phải chọn **Compress to ZIP** $\rightarrow$ Đặt tên file nén là **`canonical.zip`**.  
   *(Lưu ý: Không nhấp chuột phải vào thư mục mẹ `canonical` để nén, vì Kaggle sẽ dùng tên file zip tạo thêm 1 thư mục `canonical` gây ra lỗi lồng 2 tầng thư mục trùng tên).*

### Bước 2: Upload lên Kaggle Datasets
1. Truy cập [Kaggle.com](https://www.kaggle.com) $\rightarrow$ Đăng nhập tài khoản.
2. Tại menu góc trên bên trái, nhấn **`+ Create`** $\rightarrow$ Chọn **`New Dataset`**.
3. Kéo thả duy nhất 1 file **`canonical.zip`** từ máy tính vào giao diện tải lên.
4. Đặt tên cho Dataset: **`kltn-adas-merged-data`**.
5. Chọn quyền riêng tư: **Private**.
6. Nhấn **Create**. Hệ thống Kaggle sẽ tự động giải nén ngầm thành cây đĩa phẳng chuẩn `canonical/`.

---

## 🎯 4. MASTER TRAINING NOTEBOOK (CELL 1 KIẾN TRÚC SẠCH)

Khi khởi tạo Notebook B (Master Training Notebook), đính kèm Dataset `kltn-adas-merged-data` vừa tạo ở Bước 3. Mã nguồn Cell 1 đạt chuẩn Kiến trúc Sạch (Clean Architecture) cực kỳ ngắn gọn và mượt mà:

```python
# [CELL 1] Cài đặt Môi trường & Thiết lập ADAS_DATA_ROOT
import os, sys, shutil

# 1. Cài đặt các thư viện cần thiết
!pip install -q --no-warn-conflicts ultralytics==8.2.50 lapx cython_bbox

# 2. Định nghĩa cấu trúc thư mục làm việc và trỏ ADAS_DATA_ROOT với chuỗi Fallback Chain 3 cấp an toàn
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

# 3. Trích xuất mã nguồn tự động từ bundle (Chuẩn hóa CRLF thành LF cho Linux)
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

# 4. Đăng ký package adas_baselines ở dạng editable
if os.path.exists(os.path.join(WORKSPACE, "pyproject.toml")):
    !pip install -e {WORKSPACE} -q

print("🎉 Môi trường và Dữ liệu đã sẵn sàng 100% để thực thi!")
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

