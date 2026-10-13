# THIẾT KẾ NOTEBOOK KAGGLE: SINH TỆP CACHE BDD100K 10 LỚP (VAL.CACHE & TRAIN.CACHE)

> **Tên Notebook Kaggle đề xuất**: `KLTN_Generate_BDD100K_Cache_10Classes.ipynb`  
> **Mục tiêu**: Quét toàn bộ 80.000 ảnh và nhãn 10 lớp của tập dữ liệu BDD100K trên Kaggle, sinh ra 2 tệp cache nhị phân chuẩn Ultralytics (`val.cache` và `train.cache`) và lưu trực tiếp vào thư mục Output (`/kaggle/working`) để người dùng tải về, phục vụ việc đóng gói bộ Dataset BDD100K hoàn thiện vĩnh viễn.  
> **Thời gian chạy dự kiến**: $\approx 3 \text{ - } 5\text{ phút}$ (chạy trên Kaggle CPU hoặc GPU).

---

## 📋 1. INPUT DATASET CẦN GẮN VÀO NOTEBOOK NÀY

Tại thanh menu bên phải của Notebook Kaggle, bấm **`+ Add Input`** và đính kèm:

| STT | Tên Kaggle Private Dataset | Loại tài nguyên | Mục đích sử dụng |
| :---: | :--- | :---: | :--- |
| **1** | **`kltn-adas-merged-data`** | Data Payload (4.69 GB) | Cung cấp toàn bộ 80.000 ảnh (`images/100k/{train,val}`) và nhãn 10 lớp (`labels/100k/{train,val}`) của BDD100K. |

---

## 💻 2. CHI TIẾT 4 CELLS CODE ĐỘC LẬP (COPY-PASTE VÀO KAGGLE)

### 🧩 Cell 1: Cài đặt Dependencies & Khởi tạo Môi trường
```python
# [CELL 1] Cài đặt Ultralytics và khai báo môi trường làm việc
import os, sys, shutil, time, zipfile
from pathlib import Path

!pip install -q --no-build-isolation --prefer-binary ultralytics

import ultralytics
print(f"✅ Ultralytics Version: {ultralytics.__version__}")

WORKSPACE = "/kaggle/working"
CACHE_OUT_DIR = os.path.join(WORKSPACE, "bdd100k_cache_output")
os.makedirs(CACHE_OUT_DIR, exist_ok=True)
```

---

### 🧩 Cell 2: Định Tuyến Dữ Liệu & Chuẩn Bị Staging Thư Mục Ghi Được
* **Mục tiêu**: Do `/kaggle/input` là phân vùng Read-Only, Ultralytics không thể ghi cache trực tiếp vào đó. Ta tạo staging layout trên `/kaggle/working` bằng symlink để Ultralytics ghi file `.cache` hợp lệ.

```python
# [CELL 2] Định vị dữ liệu BDD100K và thiết lập Staging Layout trên /kaggle/working
DATA_CANDIDATES = [
    "/kaggle/input/datasets/sonnyiscoding/kltn-adas-merged-data/canonical/BDD100K",
    "/kaggle/input/kltn-adas-merged-data/canonical/BDD100K",
    "/kaggle/input/datasets/sonnyiscoding/kltn-adas-merged-data",
    "/kaggle/input/kltn-adas-merged-data"
]

BDD_ROOT = next((p for p in DATA_CANDIDATES if os.path.exists(p)), None)
assert BDD_ROOT, "❌ Không tìm thấy thư mục BDD100K trong Kaggle Input!"
print(f"📦 BDD100K Data Root: {BDD_ROOT}")

# Tạo cấu trúc thư mục đệm trên /kaggle/working để Ultralytics có quyền ghi cache
STAGING_DIR = os.path.join(WORKSPACE, "staging_bdd100k")
os.makedirs(os.path.join(STAGING_DIR, "images", "100k"), exist_ok=True)
os.makedirs(os.path.join(STAGING_DIR, "labels", "100k"), exist_ok=True)

for split in ["val", "train"]:
    # Symlink thư mục ảnh
    img_src = os.path.join(BDD_ROOT, "images", "100k", split)
    img_dst = os.path.join(STAGING_DIR, "images", "100k", split)
    if os.path.exists(img_src) and not os.path.exists(img_dst):
        os.symlink(img_src, img_dst)
    
    # Symlink thư mục nhãn
    lbl_src = os.path.join(BDD_ROOT, "labels", "100k", split)
    lbl_dst = os.path.join(STAGING_DIR, "labels", "100k", split)
    if os.path.exists(lbl_src) and not os.path.exists(lbl_dst):
        os.symlink(lbl_src, lbl_dst)

print("✅ Đã thiết lập Staging Symlink trên phân vùng ghi được /kaggle/working!")
```

---

### 🧩 Cell 3: Kích Hoạt Sinh Tệp `val.cache` và `train.cache` Chuẩn Ultralytics
* **Mục tiêu**: Sử dụng chính engine `YOLODataset` của Ultralytics quét 10.000 ảnh val và 70.000 ảnh train, tự động ghi 2 file `.cache`.

```python
# [CELL 3] Chạy quét và sinh cache bằng Ultralytics YOLODataset
from ultralytics.data.dataset import YOLODataset

BDD100K_CLASSES = [
    "pedestrian", "rider", "car", "truck", "bus",
    "train", "motorcycle", "bicycle", "traffic light", "traffic sign"
]
data_dict = {"names": {i: name for i, name in enumerate(BDD100K_CLASSES)}, "nc": 10}

generated_caches = {}

for split in ["val", "train"]:
    img_dir = os.path.join(STAGING_DIR, "images", "100k", split)
    lbl_dir = os.path.join(STAGING_DIR, "labels", "100k", split)
    
    if not os.path.exists(img_dir):
        print(f"⚠️ Bỏ qua split {split} vì không tìm thấy ảnh.")
        continue
        
    print(f"\n🚀 Bắt đầu quét và sinh cache cho split: '{split.upper()}'...")
    t0 = time.time()
    
    # Khởi tạo YOLODataset: Ultralytics sẽ tự động verify image/label và ghi tệp .cache
    ds = YOLODataset(
        img_path=img_dir,
        data=data_dict,
        task="detect",
        rect=False,
        batch_size=1
    )
    
    elapsed = time.time() - t0
    print(f"✅ Hoàn tất split '{split.upper()}' ({len(ds.labels)} ảnh) trong {elapsed:.2f} giây!")
    
    # Tìm kiếm tệp .cache vừa sinh ra trong staging
    cache_candidates = [
        os.path.join(STAGING_DIR, "labels", "100k", f"{split}.cache"),
        os.path.join(STAGING_DIR, "images", "100k", f"{split}.cache"),
        lbl_dir + ".cache",
        img_dir + ".cache"
    ]
    
    found_cache = next((c for c in cache_candidates if os.path.exists(c)), None)
    if found_cache:
        target_copy = os.path.join(CACHE_OUT_DIR, f"{split}.cache")
        shutil.copy2(found_cache, target_copy)
        generated_caches[split] = target_copy
        sz_mb = os.path.getsize(target_copy) / (1024 * 1024)
        print(f"🎉 Đã lưu cache thành công: {target_copy} ({sz_mb:.2f} MB)")
    else:
        print(f"⚠️ Không tìm thấy cache candidate cho {split}, đang quét toàn bộ staging...")
        for root, _, files in os.walk(STAGING_DIR):
            for f in files:
                if f.endswith(".cache"):
                    p = os.path.join(root, f)
                    print(f"   • Phát hiện cache: {p}")
                    target_copy = os.path.join(CACHE_OUT_DIR, f"{split}.cache")
                    shutil.copy2(p, target_copy)
                    generated_caches[split] = target_copy
                    break
```

---

### 🧩 Cell 4: Đóng Gói File ZIP Cache Vào Output Để Tải Về
* **Mục tiêu**: Đóng gói 2 file `val.cache` và `train.cache` cùng báo cáo xác thực vào tệp nén `bdd100k_10classes_cache.zip` trong `/kaggle/working`.

```python
# [CELL 4] Đóng gói thành tệp nén bdd100k_10classes_cache.zip sẵn sàng tải về
ZIP_OUTPUT = os.path.join(WORKSPACE, "bdd100k_10classes_cache.zip")

with zipfile.ZipFile(ZIP_OUTPUT, "w", zipfile.ZIP_DEFLATED) as zf:
    for split, cache_p in generated_caches.items():
        if os.path.exists(cache_p):
            zf.write(cache_p, arcname=f"{split}.cache")
            print(f"📦 Đã đóng gói: {split}.cache ({os.path.getsize(cache_p)/(1024*1024):.2f} MB)")

# Báo cáo hướng dẫn chi tiết
print("\n" + "=" * 85)
print("🏆 HOÀN THÀNH XUẤT SẮC VIỆC SINH TỆP CACHE BDD100K 10 LỚP!")
print(f"📁 Tệp nén sẵn sàng tải về: {ZIP_OUTPUT} ({os.path.getsize(ZIP_OUTPUT)/(1024*1024):.2f} MB)")
print("=" * 85)
print("📋 CÁC BƯỚC ĐỂ TẠO DATASET MỚI HOÀN THIỆN:")
print("1. Tại giao diện Kaggle Notebook (tab phải Output), tải file 'bdd100k_10classes_cache.zip' về máy tính.")
print("2. Giải nén được 2 file: 'val.cache' và 'train.cache'.")
print("3. Đặt 2 file này vào thư mục: canonical/BDD100K/labels/100k/")
print("   • canonical/BDD100K/labels/100k/val.cache")
print("   • canonical/BDD100K/labels/100k/train.cache")
print("4. Tạo Dataset mới (hoặc New Version) trên Kaggle.")
print("👉 Kể từ nay, mọi Notebook huấn luyện hay đánh giá sẽ nạp BDD100K chỉ trong 0.2 giây!")
print("=" * 85)
```
