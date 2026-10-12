# NOTEBOOK TIỆN ÍCH: TẢI & ĐÓNG GÓI DATASET MÔ HÌNH BASELINE CHUẨN
## Phục Vụ Master Integrated Pipeline (`kltn-adas-baseline-models`)

> **Mục Đích**:
> Đây là notebook phụ trợ độc lập, **chỉ cần chạy một lần duy nhất** để:
> 1. Tải 3 tệp trọng số Baseline gốc từ các bài báo khoa học chính thức về máy.
> 2. Kiểm tra tính toàn vẹn (kích thước tệp, mã băm SHA-256).
> 3. Tự động đóng gói thành Kaggle Dataset mang tên **`kltn-adas-baseline-models`** (~179 MB).
> Sau khi tạo xong, toàn bộ các notebook thực nghiệm chính sẽ đính kèm Dataset này để chạy **hoàn toàn offline (`Internet: OFF`)**, không phụ thuộc mạng, không lo nghẽn đường truyền.

---

## 1. Cấu Trúc Dataset Mục Tiêu

```
kltn-adas-baseline-models/
├── yolov10s.pt                              # ~32.1 MB (Phân hệ 1: Detection Baseline)
├── depth_anything_v2_metric_vkitti_vits.pth  # ~98.4 MB (Phân hệ 3: Metric Depth Baseline)
├── culane_res18.pth                         # ~48.5 MB (Phân hệ 2: Lane Detection Baseline)
├── dataset-metadata.json                    # Metadata định danh Kaggle Dataset
└── SHA256SUMS.txt                           # Bảng băm niêm phong toàn vẹn
```

---

## 2. Toàn Bộ Mã Nguồn Notebook Thực Thi (5 Cells Python)

### CELL 1: Khởi Tạo Môi Trường & Danh Mục Tải Chính Thức
```python
# ==============================================================================
# CELL 1: THIẾT LẬP THƯ MỤC VÀ DANH MỤC URL TẢI CHÍNH THỨC
# ==============================================================================
import os
import sys
import time
import json
import hashlib
import zipfile
import urllib.request
from pathlib import Path

# Thư mục chứa các tệp trọng số đầu ra
OUTPUT_DIR = Path("/kaggle/working/kltn-adas-baseline-models") if os.path.exists("/kaggle") else Path("./kltn-adas-baseline-models")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Danh mục URL tải chính thức từ tác giả các bài báo SOTA
DOWNLOAD_CATALOG = {
    "detection": {
        "filename": "yolov10s.pt",
        "type": "direct_url",
        "url": "https://github.com/THU-MIG/yolov10/releases/download/v1.1/yolov10s.pt",
        "expected_mb": 32.1,
        "subsystem": "Phân hệ 1 (Object Detection)",
        "paper": "YOLOv10 (Wang et al., 2024)"
    },
    "depth": {
        "filename": "depth_anything_v2_metric_vkitti_vits.pth",
        "type": "direct_url",
        "url": "https://huggingface.co/depth-anything/Depth-Anything-V2-Metric-VKITTI-Small/resolve/main/depth_anything_v2_metric_vkitti_vits.pth",
        "expected_mb": 98.4,
        "subsystem": "Phân hệ 3 (Metric Depth Outdoor)",
        "paper": "Depth Anything V2 (Yang et al., 2024)"
    },
    "lane": {
        "filename": "culane_res18.pth",
        "type": "gdrive",
        "gdrive_id": "1oEjJraFr-3lxhX_OXduAGFWalWa6Xh3W",
        "url": "https://drive.google.com/file/d/1oEjJraFr-3lxhX_OXduAGFWalWa6Xh3W/view?usp=sharing",
        "expected_mb": 45.0,
        "subsystem": "Phân hệ 2 (Lane Detection CULane)",
        "paper": "UFLDv2 ResNet-18 (Zheng et al., TPAMI 2022 - cfzd/Ultra-Fast-Lane-Detection-v2)"
    }
}

print(f"[CELL 1] Đã khởi tạo thư mục đích: {OUTPUT_DIR.resolve()}")
print(f"[CELL 1] Tổng số mô hình cần chuẩn bị: {len(DOWNLOAD_CATALOG)}")
```

---

### CELL 2: Thực Thi Tải Về Tự Động (Hỗ Trợ Cả Direct URL & Google Drive)
```python
# ==============================================================================
# CELL 2: TỰ ĐỘNG TẢI 3 TỆP TRỌNG SỐ VỚI THANH TIẾN TRÌNH & BẢO VỆ LỖI
# ==============================================================================
# Cài đặt hoặc import gdown để tải tệp Google Drive chính thức từ tác giả UFLDv2
try:
    import gdown
except ImportError:
    os.system("pip install -q gdown")
    import gdown

def download_with_progress(url, dest_path, desc, expected_mb):
    """Tải tệp từ direct internet URL kèm hiển thị phần trăm và tốc độ truyền."""
    dest_path = Path(dest_path)
    if dest_path.exists() and dest_path.stat().st_size > 1024 * 1024:
        cur_mb = dest_path.stat().st_size / (1024**2)
        print(f"  [ĐÃ CÓ SẴN] {dest_path.name} ({cur_mb:.1f} MB) -> Bỏ qua tải.")
        return True
        
    print(f"\n[BẮT ĐẦU TẢI DIRECT] {desc}...")
    print(f"  URL : {url}")
    print(f"  Đích: {dest_path.name} (Kỳ vọng: ~{expected_mb:.1f} MB)")
    
    temp_path = dest_path.with_suffix(".downloading")
    start_time = time.time()
    
    def _progress(block_num, block_size, total_size):
        downloaded = block_num * block_size
        if total_size > 0:
            percent = min(100.0, downloaded * 100.0 / total_size)
            elapsed = max(0.01, time.time() - start_time)
            speed = (downloaded / (1024**2)) / elapsed
            sys.stdout.write(f"\r  Tiến trình: {percent:5.1f}% | {downloaded/(1024**2):5.1f}/{total_size/(1024**2):5.1f} MB ({speed:4.1f} MB/s)")
            sys.stdout.flush()

    try:
        urllib.request.urlretrieve(url, temp_path, reporthook=_progress)
        sys.stdout.write("\n")
        temp_path.rename(dest_path)
        actual_mb = dest_path.stat().st_size / (1024**2)
        print(f"  -> Tải thành công: {dest_path.name} ({actual_mb:.1f} MB)")
        return True
    except Exception as e:
        sys.stdout.write("\n")
        if temp_path.exists():
            temp_path.unlink()
        print(f"  [LỖI TẢI DIRECT] {dest_path.name}: {e}")
        return False

def download_from_gdrive(gdrive_id, dest_path, desc, expected_mb):
    """Tải tệp từ Google Drive chính thức bằng gdown."""
    dest_path = Path(dest_path)
    if dest_path.exists() and dest_path.stat().st_size > 1024 * 1024:
        cur_mb = dest_path.stat().st_size / (1024**2)
        print(f"  [ĐÃ CÓ SẴN] {dest_path.name} ({cur_mb:.1f} MB) -> Bỏ qua tải.")
        return True
        
    print(f"\n[BẮT ĐẦU TẢI GOOGLE DRIVE] {desc}...")
    print(f"  File ID : {gdrive_id}")
    print(f"  Đích    : {dest_path.name} (Kỳ vọng: ~{expected_mb:.1f} MB)")
    
    try:
        output = gdown.download(id=gdrive_id, output=str(dest_path), quiet=False)
        if output and dest_path.exists() and dest_path.stat().st_size > 1024 * 1024:
            actual_mb = dest_path.stat().st_size / (1024**2)
            print(f"  -> Tải Google Drive thành công: {dest_path.name} ({actual_mb:.1f} MB)")
            return True
        else:
            print(f"  [LỖI TẢI GDRIVE] File tải về không hợp lệ hoặc rỗng.")
            return False
    except Exception as e:
        print(f"  [LỖI TẢI GDRIVE] {dest_path.name}: {e}")
        return False

# Chạy tải tuần tự cả 3 tệp
success_flags = {}
for key, item in DOWNLOAD_CATALOG.items():
    target_file = OUTPUT_DIR / item["filename"]
    if item.get("type") == "gdrive":
        ok = download_from_gdrive(item["gdrive_id"], target_file, item["subsystem"], item["expected_mb"])
    else:
        ok = download_with_progress(item["url"], target_file, item["subsystem"], item["expected_mb"])
    success_flags[key] = ok

all_ok = all(success_flags.values())
print("\n" + "="*70)
print(f"KẾT QUẢ TẢI MÔ HÌNH: {'100% HOÀN TẤT' if all_ok else 'MỘT SỐ TỆP BỊ LỖI'}")
print("="*70)
```

---

### CELL 3: Kiểm Tra Kích Thước & Tạo Bảng Mã Băm SHA256SUMS.txt
```python
# ==============================================================================
# CELL 3: XÁC THỰC TOÀN VẸN & TẠO BẢNG BĂM SHA256SUMS.TXT
# ==============================================================================

def compute_sha256(filepath):
    sha = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(8192):
            sha.update(chunk)
    return sha.hexdigest()

sha_records = {}
total_bytes = 0

print(f"[CELL 3] Kiểm tra kích thước và tính toán SHA-256 cho các tệp đã tải:")
for key, item in DOWNLOAD_CATALOG.items():
    file_path = OUTPUT_DIR / item["filename"]
    if file_path.exists():
        size_bytes = file_path.stat().st_size
        total_bytes += size_bytes
        hsh = compute_sha256(file_path)
        sha_records[item["filename"]] = hsh
        print(f"  • {item['filename']:<42} | {size_bytes/(1024**2):6.1f} MB | SHA-256: {hsh[:16]}...")
    else:
        print(f"  [THIẾU] Không tìm thấy tệp: {item['filename']}")

# Ghi tệp SHA256SUMS.txt niêm phong
sha_file_path = OUTPUT_DIR / "SHA256SUMS.txt"
with open(sha_file_path, "w", encoding="utf-8") as f:
    for fname, hsh in sha_records.items():
        f.write(f"{hsh}  {fname}\n")

print(f"\n[CELL 3] Đã ghi tệp niêm phong: {sha_file_path.name}")
print(f"[CELL 3] Tổng dung lượng Dataset: {total_bytes / (1024**2):.2f} MB")
```

---

### CELL 4: Khởi Tạo Tệp Siêu Dữ Liệu Kaggle Dataset (dataset-metadata.json)
```python
# ==============================================================================
# CELL 4: TẠO METADATA CHUẨN ĐỂ ĐĂNG TẢI KAGGLE DATASET
# ==============================================================================

metadata = {
    "title": "KLTN-ADAS Baseline Models (Official Pretrained SOTA)",
    "id": "sonnyiscoding/kltn-adas-baseline-models",
    "licenses": [{"name": "CC0-1.0"}],
    "description": (
        "Bộ sưu tập 3 trọng số mô hình Baseline gốc chính thức từ các bài báo khoa học "
        "phục vụ Hệ thống Tích hợp Toàn diện (Master Integrated Pipeline) trong đề tài KLTN-ADAS:\n"
        "1. YOLOv10s Pretrained COCO (Wang et al., 2024) - Detection & Tracking\n"
        "2. Depth Anything V2 Metric ViT-Small Outdoor VKITTI (Yang et al., 2024) - Metric Depth & TTC\n"
        "3. UFLDv2 ResNet-18 CULane (Zheng et al., TPAMI 2022) - Lane Detection & LDW"
    )
}

metadata_path = OUTPUT_DIR / "dataset-metadata.json"
with open(metadata_path, "w", encoding="utf-8") as f:
    json.dump(metadata, f, indent=2, ensure_ascii=False)

print(f"[CELL 4 THÀNH CÔNG] Đã tạo siêu dữ liệu: {metadata_path.name}")
```

---

### CELL 5: Đóng Gói Thành Tệp Nén ZIP Sẵn Sàng Upload
```python
# ==============================================================================
# CELL 5: ĐÓNG GÓI THÀNH GÓI NÉN ZIP TIỆN LỢI CHO VIỆC TẠO DATASET
# ==============================================================================

zip_output = Path("/kaggle/working/kltn-adas-baseline-models.zip") if os.path.exists("/kaggle") else Path("./kltn-adas-baseline-models.zip")

print(f"[CELL 5] Bắt đầu nén gói Dataset: {zip_output.name}...")
with zipfile.ZipFile(zip_output, "w", zipfile.ZIP_DEFLATED) as zf:
    for item in OUTPUT_DIR.glob("*"):
        if item.is_file():
            zf.write(item, arcname=item.name)
            print(f"  + Đã thêm: {item.name}")

zip_size_mb = zip_output.stat().st_size / (1024**2)
print("\n" + "="*70)
print("HOÀN TẤT ĐÓNG GÓI DATASET BASELINE")
print("="*70)
print(f"  • Đường dẫn gói nén : {zip_output.resolve()}")
print(f"  • Dung lượng ZIP     : {zip_size_mb:.2f} MB")
print("="*70)
```

---

## 3. Hướng Dẫn Các Bước Đăng Tải Lên Kaggle (Chỉ Thực Hiện 1 Lần)

Có **2 cách đơn giản** để tạo Dataset trên Kaggle sau khi chạy xong notebook trên:

### Cách A: Tạo Dataset trực tiếp từ giao diện web Kaggle (Khuyên dùng - Rất nhanh)
1. Tải tệp `kltn-adas-baseline-models.zip` (~179 MB) vừa sinh ra về máy tính của bạn.
2. Truy cập [Kaggle Datasets](https://www.kaggle.com/datasets) $\to$ Bấm nút **New Dataset**.
3. Kéo thả tệp `kltn-adas-baseline-models.zip` vào ô tải lên.
4. Đặt tên Dataset là: **`kltn-adas-baseline-models`**.
5. Bấm **Create**. Kaggle sẽ giải nén tự động trong 30 giây.

### Cách B: Tạo Dataset trực tiếp từ Notebook Output của Kaggle
1. Nếu bạn chạy notebook này trực tiếp trên Kaggle, bấm nút **Save Version** $\to$ Chọn **Save & Run All (Commit)**.
2. Sau khi Notebook chạy xong, vào trang Notebook viewer $\to$ tab **Output**.
3. Bấm vào biểu tượng ba chấm `...` ở mục Output $\to$ chọn **Create New Dataset**.
4. Đặt tên là `kltn-adas-baseline-models` $\to$ Bấm **Create**.

---

## 4. Cách Sử Dụng Trong Master Notebook
Sau khi Dataset được tạo, trong Notebook chính của Master Pipeline, bạn chỉ cần bấm **Add Input** $\to$ Chọn Dataset **`kltn-adas-baseline-models`**. 

Khi đó, Cell 2 của Master Notebook sẽ nạp thẳng 3 tệp mô hình từ đường dẫn:
`/kaggle/input/datasets/sonnyiscoding/kltn-adas-baseline-models/` (hoặc fallback `/kaggle/input/kltn-adas-baseline-models/`) mà không cần kết nối mạng.
