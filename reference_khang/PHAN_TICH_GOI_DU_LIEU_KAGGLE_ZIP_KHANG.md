# PHÂN TÍCH CHI TIẾT GÓI DỮ LIỆU NẠP KAGGLE: 03_KHANG_DEPTH_TTC

> **Dành riêng cho**: Nhánh nghiên cứu Monocular Depth Estimation & TTC Estimation (Thành viên: Khang).  
> **Phạm vi nhiệm vụ**: `KH-01` $\rightarrow$ `KH-12`.  
> **Cấu trúc gói nạp**: Đĩa phẳng (Flat Directory Structure) gốc `canonical/`.

---

## 1. PHÂN TÍCH THÀNH PHẦN VÀ DUNG LƯỢNG GÓI DỮ LIỆU `03_KHANG_DEPTH_TTC`

```text
03_KHANG_DEPTH_TTC/
├── canonical/
│   ├── CCD/                 <-- Critical Casual Dataset (2.880 train / 720 val / 900 test)
│   └── KITTI/
│       ├── Depth/           <-- 1.000 labeled val, 500 unlabeled test (Evaluation-only)
│       └── Object/          <-- 5.985 train / 1.496 val labeled boxes & calibration
├── dataset_catalog.json
├── mount_points.json
├── package_inventory.csv
├── package_summary.json
└── prepare_member_view.py
```

### Kết quả sau khi Kaggle giải nén ngầm vào Dataset `kltn-adas-merged-data`:
```text
/kaggle/input/kltn-adas-merged-data/
└── canonical/
    ├── CCD/
    └── KITTI/
        ├── Depth/
        └── Object/
```

---

## 3. CÁCH TRUY XUẤT DỮ LIỆU TRONG MÃ NGUỒN PYTHON

Toàn bộ các module trong `adas_baselines.depth` truy cập dữ liệu thông qua biến môi trường `ADAS_DATA_ROOT`:

```python
import os
from pathlib import Path

# Lấy ADAS_DATA_ROOT từ môi trường
adas_root = Path(os.environ.get("ADAS_DATA_ROOT", "/kaggle/input/kltn-adas-merged-data"))

# Đường dẫn chuẩn tới từng tập dữ liệu:
kitti_depth_dir = adas_root / "canonical" / "KITTI" / "Depth"
kitti_tracking_dir = adas_root / "canonical" / "KITTI" / "Tracking"
ccd_dir = adas_root / "canonical" / "CCD"
integration_dir = adas_root / "canonical" / "Integration"
```

---

## 4. TÍNH BẢO MẬT VÀ QUYỀN RIÊNG TƯ (PRIVATE DATASET)

- Dataset khi tạo trên Kaggle đặt ở chế độ **Private**.
- Chỉ chia sẻ quyền truy cập cho các thành viên trong nhóm KLTN-ADAS.
