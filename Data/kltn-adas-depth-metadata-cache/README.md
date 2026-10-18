# KLTN-ADAS: Gói Metadata Cache Đầy Đủ Cho Phân Hệ Chiều Sâu & TTC (Depth & TTC Engine)

> **Tên Dataset Kaggle**: `kltn-adas-depth-metadata-cache`  
> **Phân hệ phục vụ**: Phân hệ 3 (Monocular Metric Depth Estimation & Time-to-Collision Engine)  
> **Dataset gốc mục tiêu**: `kltn-adas-merged-data-depth` (13.5 GiB, 31.002 files)  
> **Mục tiêu kỹ thuật**: Cung cấp toàn bộ chỉ mục siêu dữ liệu (Metadata Index) nạp tức thì trong 0.01 giây, triệt tiêu 100% hiện tượng quét đĩa đệ quy (`rglob`/`glob`), ngăn chặn tình trạng nghẽn I/O và treo tiến trình trên Kaggle.

---

## 📑 Danh Mục Các Tệp Tin Trong Gói Cache

| Tên tệp tin | Dung lượng | Số lượng mẫu | Nhiệm vụ khoa học trong Đề cương |
| :--- | :---: | :---: | :--- |
| **`kitti_depth_val_selection_cache.json`** | ~420 KB | **1.000 cặp ảnh** | Đo đạc sai số **Standalone Metric Depth (`KH-07`, `KH-08`)** trên tập chuẩn `val_selection_cropped` (Depth Anything V2 vs LiDAR GT). |
| **`kitti_object_val_cache.json`** | ~240 KB | **1.496 khung hình** | Đối chuẩn khoảng cách lý tưởng **Oracle Distance Upper-bound (`KH-10`)** (cự ly thật từ 3D BBox LiDAR vs Predicted Depth). |
| **`ccd_val_cache.json`** | ~110 KB | **720 videos** | Kiểm thử ứng suất rủi ro trong tình huống nguy cấp (**Stress-test CCD `KH-11`**). |
| **`summary_depth_catalog.json`** | ~2 KB | 3 modules | Siêu dữ liệu tổng hợp liên kết toàn bộ tài nguyên của Phân hệ 3. |
| **`package_inventory.csv`** | ~1 KB | 6 files | Bảng kiểm kê chi tiết dung lượng và danh mục tệp tin. |
| **`SHA256SUMS.txt`** | ~1 KB | 6 hashes | Bảng mã băm SHA-256 niêm phong toàn vẹn dữ liệu. |

---

## 🚀 Hướng Dẫn Sử Dụng Trong Master Notebook Phân Hệ 3

Trong Kaggle Notebook, khi đã đính kèm Dataset này (đường dẫn `/kaggle/input/datasets/sonnyiscoding/kltn-adas-depth-metadata-cache` hoặc `/kaggle/input/kltn-adas-depth-metadata-cache`):

```python
import json
from pathlib import Path

CACHE_DIR = Path("/kaggle/input/kltn-adas-depth-metadata-cache")

# 1. Nạp 1.000 cặp ảnh KITTI Depth trong 0.01s (KH-07, KH-08)
with open(CACHE_DIR / "kitti_depth_val_selection_cache.json", "r", encoding="utf-8") as f:
    depth_data = json.load(f)
    samples = depth_data["samples"]
print(f"⚡ Đã nạp thành công {len(samples)} cặp ảnh KITTI Depth từ Metadata Cache!")

# 2. Nạp 1.496 mẫu KITTI Object cho bài toán Oracle Upper-bound (KH-10)
with open(CACHE_DIR / "kitti_object_val_cache.json", "r", encoding="utf-8") as f:
    object_data = json.load(f)
    obj_samples = object_data["samples"]

# 3. Nạp 720 video CCD cho bài toán Stress-test rủi ro va chạm (KH-11)
with open(CACHE_DIR / "ccd_val_cache.json", "r", encoding="utf-8") as f:
    ccd_data = json.load(f)
    ccd_videos = ccd_data["videos"]
```

---

## 🔒 Cam Kết Toàn Vẹn & Khả Năng Tái Lập
- Toàn bộ chỉ mục đường dẫn tương đối đều được chuẩn hóa theo tiền tố `canonical/...` đồng bộ với cấu trúc của `kltn-adas-merged-data-depth`.
- Tuân thủ nghiêm ngặt Quy chuẩn văn phong học thuật trung tính (Rule 5.1 & Rule 5.2).
