# Nguồn gốc Chính thức & Liên kết Google Drive Bộ Dữ liệu CULane (Quân)

> **Phạm vi**: Dành cho **Quân (Track 2: Lane Detection & Master Pipeline Integration Architecture)**.
> **Mục đích**: Ghi nhận nguồn gốc chính thức, liên kết Google Drive trực tiếp từ tác giả bài báo CULane và quy trình nạp/giải nén bộ dữ liệu `02_QUAN_CULANE`.

---

## 1. Thông tin Nguồn gốc & Tác giả Chính thức

- **Tác giả công bố**: Tiến sĩ **Xingang Pan** (Bài báo gốc *Spatial CNN for Traffic Lane Detection*, CVPR/AAAI 2018).
- **Chủ sở hữu Google Drive**: `XingangPan1994`
- **Trang chủ Dự án CULane Official**: [`https://xingangpan.github.io/projects/CULane.html`](https://xingangpan.github.io/projects/CULane.html)
- **Kho lưu trữ GitHub Chính thức**: [`https://github.com/cfzd/Ultra-Fast-Lane-Detection`](https://github.com/cfzd/Ultra-Fast-Lane-Detection) / [`https://github.com/Turoad/CLRNet`](https://github.com/Turoad/CLRNet)
- **Liên kết Google Drive Trực tiếp**: [`https://drive.google.com/drive/folders/1mSLgwVTiaUMAb4AVOWWlCD5JcWdrwpvu`](https://drive.google.com/drive/folders/1mSLgwVTiaUMAb4AVOWWlCD5JcWdrwpvu)

---

## 2. Bảng Thống kê 10 Tệp Archive Gốc trên Google Drive Official

Dưới đây là danh sách 10 tệp archive nén gốc nằm trong thư mục Google Drive chính thức của tác giả:

| Tên tệp nén trên Google Drive | Dung lượng hiển thị | Ngày cập nhật | Vai trò & Thành phần tương ứng trong Dự án |
|---|---:|---|---|
| **`driver_23_30frame.tar.gz`** | **20.44 GB** | 11/05/2018 | Clip lái xe 23 (chứa 125,064 ảnh, chiếm gần 50% dữ liệu) |
| **`driver_182_30frame.tar.gz`** | **5.49 GB** | 16/04/2018 | Clip lái xe 182 (chứa 35,580 ảnh) |
| **`driver_100_30frame.tar.gz`** | **4.75 GB** | 16/12/2017 | Clip lái xe 100 (chứa 36,458 ảnh) |
| **`driver_161_90frame.tar.gz`** | **4.69 GB** | 16/04/2018 | Clip lái xe 161 (chứa 36,466 ảnh) |
| **`driver_193_90frame.tar.gz`** | **4.20 GB** | 16/12/2017 | Clip lái xe 193 (chứa 27,645 ảnh) |
| **`driver_37_30frame.tar.gz`** | **1.04 GB** | 16/12/2017 | Clip lái xe 37 (chứa 6,714 ảnh) |
| **`laneseg_label_w16.tar.gz`** | **249.7 MB** | 01/03/2018 | Nhãn phân đoạn lane segmentation mask width 16px tập Train/Val |
| **`laneseg_label_w16_test.zip`** | **129.5 MB** | 01/03/2018 | Nhãn phân đoạn lane segmentation mask width 16px tập Test |
| **`annotations_new.tar.gz`** | **38.0 MB** | 16/04/2018 | Tệp tọa độ nhãn vạch kẻ đường bổ sung (`.lines.txt`) |
| **`list.tar.gz`** | **1.1 MB** | 11/05/2018 | Tệp danh sách phân chia `train.txt`, `val.txt`, `test.txt` & **9 Scenario splits** |

---

## 3. Cấu trúc Giải nén Đích dưới `ADAS_DATA_ROOT`

Sau khi tải 10 tệp trên từ Google Drive về máy cục bộ hoặc môi trường Kaggle, giải nén theo đúng sơ đồ thư mục phẳng bên dưới:

```text
$ADAS_DATA_ROOT/
└── canonical/
    └── CULane/
        ├── driver_23_30frame/         <-- Giải nén từ driver_23_30frame.tar.gz
        ├── driver_37_30frame/         <-- Giải nén từ driver_37_30frame.tar.gz
        ├── driver_100_30frame/        <-- Giải nén từ driver_100_30frame.tar.gz
        ├── driver_161_90frame/        <-- Giải nén từ driver_161_90frame.tar.gz
        ├── driver_182_30frame/        <-- Giải nén từ driver_182_30frame.tar.gz
        ├── driver_193_90frame/        <-- Giải nén từ driver_193_90frame.tar.gz
        ├── laneline_label_with_lines/ <-- Tọa độ nhãn vạch kẻ đường
        ├── laneseg_label_w16/         <-- Giải nén từ laneseg_label_w16.tar.gz
        └── list/                      <-- Giải nén từ list.tar.gz
            ├── train.txt
            ├── val.txt
            ├── test.txt
            └── test_split/
                ├── normal.txt
                ├── crowd.txt
                ├── night.txt
                ├── no_line.txt
                ├── shadow.txt
                ├── arrow.txt
                ├── highlight.txt
                ├── curve.txt
                └── crossroad.txt
```

---

## 4. Lệnh Kiểm định Tự động sau khi Giải nén

Chạy đoạn mã Python sau để xác minh toàn bộ dữ liệu CULane đã giải nén đúng cấu trúc:

```python
import os
from pathlib import Path

data_root = Path(os.environ.get("ADAS_DATA_ROOT", "E:/Đồ án/data"))
culane_dir = data_root / "canonical" / "CULane"

required_subdirs = [
    "driver_23_30frame", "driver_37_30frame", "driver_100_30frame",
    "driver_161_90frame", "driver_182_30frame", "driver_193_90frame",
    "laneseg_label_w16", "list"
]

print(f"Kiểm tra thư mục CULane root ({culane_dir}):")
for subdir in required_subdirs:
    target = culane_dir / subdir
    status = "OK ✅" if target.exists() else "MISSING ❌"
    print(f" - {subdir:<20}: {status}")
```
