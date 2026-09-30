# HƯỚNG DẪN QUẢN LÝ VÀ NẠP DỮ LIỆU KAGGLE (NHÁNH KHANG)

> **Phạm vi áp dụng**: Nhánh nghiên cứu Monocular Depth Estimation & TTC Estimation (Thành viên: Khang).  
> **Mục tiêu**: Hướng dẫn quy trình chuẩn hóa dữ liệu đĩa phẳng (Flat `canonical.zip` Direct Upload $\rightarrow$ Kaggle Private Dataset $\rightarrow$ Master Notebook) cho nhánh Depth & TTC.

---

## 1. TỔNG QUAN KIẾN TRÚC DỮ LIỆU NHÁNH KHANG

Dữ liệu phục vụ nghiên cứu của Khang nằm trong gốc `canonical/`:

```text
/kaggle/input/kltn-adas-merged-data/
└── canonical/
    ├── CCD/               <-- Critical Casual Dataset (2.880/720/900 split)
    └── KITTI/
        ├── Depth/         <-- 1.000 labeled val, 500 unlabeled test (Evaluation-only)
        └── Object/        <-- 5.985 train / 1.496 val labeled boxes & calibration
```

---

## 2. BƯỚC ĐÓNG GÓI VÀ UPLOAD NẠP KAGGLE (THAO TÁC 1 LẦN)

1. **Trên máy tính cá nhân**:
   - Tạo thư mục mẹ `canonical`.
   - Copy các thư mục dữ liệu vào trong: `KITTI`, `CCD`, `Integration`.
   - Bôi đen/Chọn các thư mục con bên trong `canonical` $\rightarrow$ Nén thành file **`canonical_khang.zip`**.
2. **Upload lên Kaggle**:
   - Truy cập Kaggle.com $\rightarrow$ **`+ Create`** $\rightarrow$ **`New Dataset`**.
   - Kéo thả file `canonical_khang.zip`.
   - Đặt tên Dataset: **`kltn-adas-merged-data`** (Chế độ **Private**).

---

## 3. TRUY XUẤT DỮ LIỆU TRONG CELL 1 NOTEBOOK

```python
# [CELL 1] Trỏ ADAS_DATA_ROOT & Thiết lập Thư mục Làm việc
import os, glob
from pathlib import Path

WORKSPACE = "/kaggle/working/KLTN_Depth"
os.makedirs(WORKSPACE, exist_ok=True)
%cd {WORKSPACE}

# Tự động quét tìm thư mục canonical
possible_data_roots = glob.glob("/kaggle/input/**/canonical", recursive=True)
if possible_data_roots:
    os.environ["ADAS_DATA_ROOT"] = str(Path(possible_data_roots[0]).parent)
else:
    fallback_data = glob.glob("/kaggle/input/*merged-data*", recursive=True)
    os.environ["ADAS_DATA_ROOT"] = fallback_data[0] if fallback_data else "/kaggle/input/kltn-adas-merged-data"

print(f"✅ ADAS_DATA_ROOT = {os.environ['ADAS_DATA_ROOT']}")
```

---

## 4. QUY TRÌNH TẬP HỢP RESULT ARTIFACTS GIỮA CÁC TÀI KHOẢN

Khi chạy các thử nghiệm song song trên Kaggle:
- Sau khi notebook chạy xong *Commit*, mở tab **Output** trên trình duyệt, tải file `depth_ttc_artifacts.zip` về máy tính.
- Tải file zip kết quả này lên Input của Notebook Tích hợp (Account Leader/Quân) để phục vụ bước Replay Full Pipeline ngày 04/10.
