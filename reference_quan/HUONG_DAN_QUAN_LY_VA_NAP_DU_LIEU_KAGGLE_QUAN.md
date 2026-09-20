# Hướng dẫn Quản lý và Nạp Dữ liệu Kaggle cho Quân

> **Phạm vi**: Dành cho **Quân (Track 2: Lane Detection & Master Pipeline Integration Architecture)** khi thực thi trên môi trường Kaggle Free / Kaggle GPU T4/P100 hoặc GPU Cục bộ (RTX 4060/5060 Ti).

---

## 1. Môi trường Kaggle & Các Gói Dữ liệu Nạp

Quân cần mount 2 Private Kaggle Datasets sau vào Notebook Kernel:

1. `02_QUAN_CULANE` (41.42 GiB) — Chứa ảnh và nhãn CULane đầy đủ 6 driver clips và 9 scenario lists.
2. `00_SHARED_INTEGRATION` (4.96 GiB) — Chứa chuỗi video và ground truth đánh giá downstream end-to-end.

---

## 2. Quy trình Nạp & Giải nén Tối ưu Dung lượng Đĩa (Disk-Efficient Pipeline)

Môi trường Kaggle Notebook giới hạn `/kaggle/working` khoảng 20GB. Để tránh lỗi hết dung lượng đĩa (Out of Disk Space), áp dụng chiến lược giải nén trực tiếp vào thư mục tạm hoặc mount trực tiếp:

### Bước 1: Thiết lập Biến Môi trường `ADAS_DATA_ROOT`

```python
import os
from pathlib import Path

# Cấu hình ADAS_DATA_ROOT trỏ tới thư mục dữ liệu đã sẵn sàng
DATA_ROOT = Path("/kaggle/working/data")
DATA_ROOT.mkdir(parents=True, exist_ok=True)
os.environ["ADAS_DATA_ROOT"] = str(DATA_ROOT)

print(f"ADAS_DATA_ROOT đã được đặt tại: {os.environ['ADAS_DATA_ROOT']}")
```

### Bước 2: Giải nén Nhanh danh sách List & Evaluation Manifests

```python
import zipfile
import tarfile

kaggle_input = Path("/kaggle/input")
culane_zip_dir = list(kaggle_input.glob("*quan-culane*")) + list(kaggle_input.glob("*02_quan_culane*"))

if culane_zip_dir:
    input_path = culane_zip_dir[0]
    print(f"Tìm thấy gói input: {input_path}")
    
    # Giải nén tệp chứa list và annotations nhỏ trước
    for zip_file in input_path.glob("*.zip"):
        print(f"Đang giải nén nhãn: {zip_file.name}")
        with zipfile.ZipFile(zip_file, 'r') as zip_ref:
            zip_ref.extractall(DATA_ROOT / "canonical" / "CULane")
```

---

## 3. Cấu trúc Cây Thư mục Chi tiết 4 Cấp của Gói `02_QUAN_CULANE`

Khi nạp gói Private Kaggle Dataset `02_QUAN_CULANE` và giải nén tại `$ADAS_DATA_ROOT/canonical/CULane/` (hoặc `/kaggle/working/data/canonical/CULane/`), cấu trúc đĩa thực tế bao gồm các cấp sau:

```text
/kaggle/input/02_quan_culane/  (hoặc $ADAS_DATA_ROOT/canonical/CULane/)
│
├── 📁 driver_23_30frame/                   [Level 2: Clip Sequence Group 23 - 125,064 ảnh]
│   ├── 📁 05161205_0245.MP4/              [Level 3: Video Sequence Folder]
│   │   ├── 📄 00000.jpg                   [Level 4: Raw RGB Image - 1640x590]
│   │   ├── 📄 00000.lines.txt             [Level 4: 2D Points Ground Truth Annotation]
│   │   ├── 📄 00030.jpg
│   │   ├── 📄 00030.lines.txt
│   │   └── ...
│   ├── 📁 05161206_0246.MP4/
│   └── ...
│
├── 📁 driver_37_30frame/                   [Level 2: Clip Sequence Group 37 - 6,714 ảnh]
│   ├── 📁 05171420_0312.MP4/
│   │   ├── 📄 00000.jpg
│   │   └── 📄 00000.lines.txt
│   └── ...
│
├── 📁 driver_100_30frame/                  [Level 2: Clip Sequence Group 100 - 36,458 ảnh]
│   ├── 📁 05251517_0433.MP4/
│   │   ├── 📄 00000.jpg
│   │   ├── 📄 00000.lines.txt
│   │   └── ...
│   └── ...
│
├── 📁 driver_161_90frame/                  [Level 2: Clip Sequence Group 161 - 36,466 ảnh]
│   ├── 📁 05301640_0510.MP4/
│   └── ...
│
├── 📁 driver_182_30frame/                  [Level 2: Clip Sequence Group 182 - 35,580 ảnh]
│   ├── 📁 06011710_0580.MP4/
│   └── ...
│
├── 📁 driver_193_90frame/                  [Level 2: Clip Sequence Group 193 - 27,645 ảnh]
│   ├── 📁 06031800_0620.MP4/
│   └── ...
│
├── 📁 laneseg_label_w16/                   [Level 2: Lane Segmentation Masks - Width 16px]
│   ├── 📁 driver_23_30frame/              [Level 3: Matching Driver Folder]
│   │   ├── 📁 05161205_0245.MP4/          [Level 4: Segmentation Mask PNG Files]
│   │   │   ├── 📄 00000.png
│   │   │   └── 📄 00030.png
│   │   └── ...
│   └── 📁 driver_100_30frame/
│       └── ...
│
└── 📁 list/                                [Level 2: Official CULane Split & Scenario Lists]
    ├── 📄 train.txt                        [Level 3: Official Train List - 88,880 rows]
    ├── 📄 val.txt                          [Level 3: Official Val List - 9,675 rows]
    ├── 📄 test.txt                         [Level 3: Official Test List - 34,680 rows]
    └── 📁 test_split/                      [Level 3: 9 Official Scenario Test Lists]
        ├── 📄 test0_normal.txt             [Level 4: 9,621 samples]
        ├── 📄 test1_crowd.txt              [Level 4: 8,113 samples]
        ├── 📄 test2_hlight.txt             [Level 4: 486 samples]
        ├── 📄 test3_shadow.txt             [Level 4: 930 samples]
        ├── 📄 test4_noline.txt             [Level 4: 4,067 samples]
        ├── 📄 test5_arrow.txt              [Level 4: 890 samples]
        ├── 📄 test6_curve.txt              [Level 4: 422 samples]
        ├── 📄 test7_cross.txt              [Level 4: 3,122 samples]
        └── 📄 test8_night.txt              [Level 4: 7,029 samples]
```

### Chi tiết các định dạng tệp cấp 4 (Level 4):
1. **Tệp Ảnh Gốc (`.jpg`)**: Độ phân giải $1640 \times 590$ RGB 3 kênh.
2. **Tệp Nhãn Tọa độ (`.lines.txt`)**: Chứa tọa độ các điểm $(x, y)$ nối vạch kẻ đường (nối từ đáy ảnh lên trên).
3. **Tệp Mask Phân đoạn (`.png`)**: Nhãn 8-bit trong đó pixel có giá trị $1, 2, 3, 4$ đại diện cho 4 làn đường, $0$ là nền.
4. **Tệp Kịch bản Scenarios (`test_split/testX_*.txt`)**: Chứa danh sách các đường dẫn ảnh tương đối thuộc kịch bản đó.

---

## 4. Kiểm định Dữ liệu Tự động (Dataset Verification)

Sau khi giải nén hoặc tạo liên kết dữ liệu, chạy script kiểm định tính toàn vẹn:

```bash
python -c "
import os
from pathlib import Path
from adas_baselines.lane import CULANE_OFFICIAL_TEST_SPLITS

data_root = Path(os.environ.get('ADAS_DATA_ROOT', '/kaggle/working/data'))
culane_dir = data_root / 'canonical' / 'CULane'
print('Kiểm tra CULane root:', culane_dir.exists())
print('Danh sách 9 Scenarios:', CULANE_OFFICIAL_TEST_SPLITS)
"
```

---

## 5. Quản lý Artifacts & Checkpoints trên Kaggle

1. **Model Checkpoints**: Lưu checkpoint huấn luyện (`.pt`, `.pth`) tại `/kaggle/working/artifacts/checkpoints/`.
2. **Evaluation Artifacts**: Lưu kết quả official evaluator (file `.txt` raw output) và file JSONL dự đoán (`LaneEstimate`) theo đúng Output Contract v1.
3. **TensorBoard Logs**: Đặt logdir tại `/kaggle/working/artifacts/runs/` để theo dõi loss và scenario F1 trong quá trình huấn luyện.
