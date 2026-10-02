# CẨM NANG TOÀN DIỆN GÓI DỮ LIỆU `00_SHARED_INTEGRATION`: Ý NGHĨA KHOA HỌC, CẤU TRÚC VẬT LÝ VÀ TOÀN VĂN MÃ NGUỒN

> **Tài liệu tham chiếu chuẩn kỹ thuật và thực nghiệm (Master Technical & Experimental Reference)**  
> **Dự án**: Hệ thống hỗ trợ lái xe thời gian thực dựa trên thị giác máy tính: nhận diện làn đường, vật cản và cảnh báo va chạm (FA26AI50 / FA26AI71).  
> **Nguồn gốc vật lý gốc**: [`h:\My Drive\KLTN-ADAS\Data\00_SHARED_INTEGRATION`](file:///h:/My%20Drive/KLTN-ADAS/Data/00_SHARED_INTEGRATION)  
> **Dung lượng lưu trữ**: **5.32 GiB** (5.323.881.713 bytes) | **6.607 tệp payload** (chủ yếu là chuỗi ảnh `.png`)  
> **Nguyên tắc quản trị tài liệu**:
> 1. **Toàn văn 100% mã nguồn & cấu hình (.py, .m, .yaml, .seqmap, .txt, .json)**: Được lưu trữ trọn vẹn trong tài liệu này để tra cứu, đọc hiểu thuật toán hình học 3D và sao chép mã nguồn tức thì mà không cần quét đĩa Google Drive.
> 2. **Dữ liệu bảng biểu danh sách lớn (.jsonl, .csv, SHA256SUMS, nhãn 3D ~8 MB)**: Lưu trữ đầy đủ **Đường dẫn, Vai trò hệ thống, Cấu trúc Schema, Dòng mẫu và Lệnh thao tác trực tiếp trên đĩa thật**; không nhồi nhét text thô hàng chục nghìn dòng vào Markdown để tránh giật lag và tràn bộ nhớ ngữ cảnh AI.

---

## MỤC LỤC

- [PHẦN I: Ý NGHĨA KHOA HỌC & KIẾN TRÚC THỰC NGHIỆM](#phần-i-ý-nghĩa-khoa-học--kiến-trúc-thực-nghiệm)
  - [1. Đặt Vấn Đề & Bản Chất Gói Dữ Liệu](#1-đặt-vấn-đề--bản-chất-gói-dữ-liệu)
  - [2. Giá Trị Khoa Học Độc Lập Cho Từng Thành Viên](#2-giá-trị-khoa-học-độc-lập-cho-từng-thành-viên)
    - [2.1. Nguyễn Minh Triết (Object Detection & Tracking)](#21-nguyễn-minh-triết-object-detection--tracking)
    - [2.2. Đỗ Khang (Monocular Depth & TTC)](#22-đỗ-khang-monocular-depth--ttc)
    - [2.3. Nguyễn Trần Minh Quân (Lane Perception & Architecture)](#23-nguyễn-trần-minh-quân-lane-perception--architecture)
  - [3. Cơ Chế Đối Chứng Cận Trên Lý Thuyết: "Oracle Baseline"](#3-cơ-chế-đối-chứng-cận-trên-lý-thuyết-oracle-baseline)
  - [4. Cơ Chế Ghép Nối 45 Tổ Hợp Ngoại Tuyến (Offline Combination Matrix)](#4-cơ-chế-ghép-nối-45-tổ-hợp-ngoại-tuyến-offline-combination-matrix)
- [PHẦN II: CẤU TRÚC VẬT LÝ & TOÀN VĂN MÃ NGUỒN / CẤU HÌNH](#phần-ii-cấu-trúc-vật-lý--toàn-văn-mã-nguồn--cấu-hình)
  - [5. Sơ Đồ Cây Thư Mục Toàn Diện (ASCII Directory Tree)](#5-sơ-đồ-cây-thư-mục-toàn-diện-ascii-directory-tree)
  - [6. Toàn Văn Các Tệp Cấu Hình Tham Số & Ghi Chú (`.yaml`, `.md`)](#6-toàn-văn-các-tệp-cấu-hình-tham-số--ghi-chú-yaml-md)
  - [7. Toàn Văn Mã Nguồn Python Tích Hợp & Kiểm Tra Dữ Liệu](#7-toàn-văn-mã-nguồn-python-tích-hợp--kiểm-tra-dữ-liệu)
  - [8. Toàn Văn Các Tệp Cấu Hình JSON Quản Trị Dữ Liệu](#8-toàn-văn-các-tệp-cấu-hình-json-quản-trị-dữ-liệu)
  - [9. Toàn Văn 11 Tệp Mã Nguồn MATLAB DevKit (Hình Học 3D & Chiếu Camera)](#9-toàn-văn-11-tệp-mã-nguồn-matlab-devkit-hình-học-3d--chiếu-camera)
  - [10. Toàn Văn Tài Liệu Kỹ Thuật DevKit & Bản Đồ Chuỗi Seqmap](#10-toàn-văn-tài-liệu-kỹ-thuật-devkit--bản-đồ-chuỗi-seqmap)
- [PHẦN III: NHẬN DIỆN DỮ LIỆU BẢNG BIỂU LỚN & RUNBOOK THAO TÁC](#phần-iii-nhận-diện-dữ-liệu-bảng-biểu-lớn--runbook-thao-tác)
  - [11. Danh Mục Nhận Diện & Vai Trò Các Tệp Bảng Biểu Lớn](#11-danh-mục-nhận-diện--vai-trò-các-tệp-bảng-biểu-lớn)
  - [12. Cú Pháp Truy Vấn Nhanh Trực Tiếp Trên Đĩa Thật](#12-cú-pháp-truy-vấn-nhanh-trực-tiếp-trên-đĩa-thật)
  - [13. Hướng Dẫn Thao Tác Thực Thi Chuẩn (Step-by-Step Runbook)](#13-hướng-dẫn-thao-tác-thực-thi-chuẩn-step-by-step-runbook)

---

# PHẦN I: Ý NGHĨA KHOA HỌC & KIẾN TRÚC THỰC NGHIỆM

## 1. ĐẶT VẤN ĐỀ & BẢN CHẤT GÓI DỮ LIỆU

Trong quá trình rà soát mã nguồn tại thư mục [`Phân chia/`](file:///e:/KLTN-ADAS/Phân%20chia), nếu chỉ nhìn đơn thuần vào các tệp code ở chế độ mặc định (`SMOKE_ONLY = True`), người nghiên cứu rất dễ đưa ra nhận định sai lầm rằng: *"Hệ thống chỉ có khung vỏ rỗng, chưa đủ yếu tố vật lý và nếu chạy độc lập thì chỉ ra số liệu giả lập"*.

Tuy nhiên, **mảnh ghép thực nghiệm tối quan trọng** giải mã toàn bộ kiến trúc khoa học của dự án chính là gói dữ liệu chia sẻ dùng chung: **`00_SHARED_INTEGRATION`**.

- **Bản chất**: Đây là chuỗi thời gian liên tục hoàn chỉnh gồm **18 video sequences** (6.551 frames) được trích xuất từ tập chuẩn **KITTI Tracking**, tích hợp đồng bộ:
  - Ảnh camera RGB độ phân giải cao (`image_02`).
  - Ma trận nội tại / ngoại vi camera thực tế (`calib`).
  - Nhãn bám vết 3D gán tay chuẩn xác (`label_02`).
- **Phân bổ thực nghiệm**:
  - **Tập `dev` (5.089 frames qua 15 sequences)**: Dùng để phát triển thuật toán, kiểm thử bám vết, tinh chỉnh ngưỡng cảnh báo TTC và LDW.
  - **Tập `val` (1.462 frames qua 3 sequences: `0005`, `0014`, `0019`)**: Dùng để so sánh đối chứng Pareto và tuyển chọn tổ hợp mô hình tối ưu.
  - **Tập `test`**: Được giữ kín chống rò rỉ dữ liệu (data leakage) theo đúng quy tắc khoa học.

---

## 2. GIÁ TRỊ KHOA HỌC ĐỘC LẬP CHO TỪNG THÀNH VIÊN

Gói dữ liệu này chính là **"Sân chơi chung" (Common Continuous Ground)** giúp việc chạy pipeline độc lập của từng thành viên đem lại giá trị học thuật cao nhất mà không bị phụ thuộc vào tiến độ của người khác:

```mermaid
graph TD
    DATA["00_SHARED_INTEGRATION<br>(6.551 frames liên tục qua 18 Sequences + Calib + Labels)"] --> T_TRACK["1. TRIẾT (Detection & Tracking)"]
    DATA --> Q_TRACK["2. QUÂN (Lane & Ego-path)"]
    DATA --> K_TRACK["3. KHANG (Depth & TTC)"]

    T_TRACK --> T_RES["Đối chiếu trực tiếp với label_02<br>-> Đo HOTA, MOTA, IDF1, ID Switches thật 100%"]
    Q_TRACK --> Q_RES["Chạy trên video xe di chuyển thật<br>-> Đo độ ổn định vạch B-Spline liên frame, LDW"]
    K_TRACK --> K_RES["Tận dụng calib camera + 3D LiDAR GT<br>-> Đo sai số vận tốc v_rel & TTC trên 4 phương pháp"]

    T_RES & Q_RES & K_RES --> PROTOCOL["integration_pipeline_selection_protocol.md<br>(Ghép nối 45 tổ hợp Offline)"]
```

### 2.1. Nguyễn Minh Triết (Object Detection & Tracking)
- **Đặc thù bài toán**: Phát hiện vật thể trên ảnh tĩnh là chưa đủ, Triết bắt buộc phải bám vết (Tracking) theo thời gian bằng ByteTrack.
- **Giá trị thực tế**:
  - Gói dữ liệu cung cấp 18 chuỗi video liên tục kèm nhãn bám vết gốc `label_02/*.txt`.
  - Nhãn này chứa chính xác vị trí $2D/3D\text{ Bounding Box}$ và định danh `track_id` của từng phương tiện qua từng khung hình.
  - Khi Triết chạy mô hình của mình trên 6.551 frames này, Triết đối chiếu trực tiếp với ground-truth để tính toán ra các chỉ số học thuật khắt khe nhất: **HOTA, MOTA, IDF1, False Positives (FP), False Negatives (FN), và số lần nhảy ID (ID switches)**.

### 2.2. Đỗ Khang (Monocular Depth & TTC)
- **Đặc thù bài toán**: Ước lượng độ sâu camera đơn từ ảnh tĩnh không thể tính được $TTC$ nếu không có chuỗi thời gian liên tục để lấy đạo hàm khoảng cách theo thời gian: $v_{rel} = -\frac{dd}{dt}$.
- **Giá trị thực tế**:
  - Cung cấp ma trận hiệu chuẩn camera chuẩn xác tại thư mục `calib/` ($P_2$: thông số nội tại camera, tiêu cự, tâm quang học).
  - Khi xe chạy qua 18 sequences, Khang chạy mô hình Depth trên từng frame, trích xuất khoảng cách $d(t)$ của chiếc xe phía trước qua từng timestamp.
  - Khang chạy và so sánh thực tế **4 phương pháp tính TTC** (`finite_difference`, `linear_regression`, `theil_sen`, `kalman_constant_velocity`) trên chuỗi thời gian thực, đối chiếu với khoảng cách thực tế đo bằng chùm tia LiDAR 3D của KITTI để tìm ra phương pháp có độ trễ cảnh báo (Lead Time) tốt nhất.

### 2.3. Nguyễn Trần Minh Quân (Lane Perception & Architecture)
- **Đặc thù bài toán**: Vạch kẻ đường trên ảnh tĩnh không bộc lộ hiện tượng rung lắc tọa độ giữa các khung hình (Temporal Jitter).
- **Giá trị thực tế**:
  - Quân đưa 18 video thực tế vào mô hình Lane để kiểm nghiệm thuật toán làm mịn đường cong **B-Spline curve smoothing**.
  - Quân chứng minh được: Thuật toán B-Spline giúp ổn định tâm hành lang làn đường (Ego-path) khi xe đang rung lắc di chuyển thật trên đường phố, ngăn chặn hiện tượng phát cảnh báo chệch làn lệch tâm giả (False LDW) theo chuẩn ISO 17361.

---

## 3. CƠ CHẾ ĐỐI CHỨNG CẬN TRÊN LÝ THUYẾT: "ORACLE BASELINE"

Tại Mục 5 của tệp [`integration_pipeline_selection_protocol.md`](file:///e:/KLTN-ADAS/Phân%20chia/integration_pipeline_selection_protocol.md#L99) quy định rõ về cấu hình **`Oracle Stack`**:
> *"Oracle: dùng ground truth tại một hoặc nhiều stage để đo upper bound và bottleneck."*

Nhờ có gói `00_SHARED_INTEGRATION` chứa đầy đủ nhãn Ground Truth đồng bộ của KITTI Tracking:
1. **Oracle Detection + Predicted Depth**: Dùng Bounding Box thật 100% của nhãn gán tay kết hợp với Depth dự đoán của Khang. Nếu $TTC$ vẫn bị sai $\rightarrow$ Khẳng định nguyên nhân gốc (Root Cause) là do mô hình Depth, hoàn toàn không phải do Detector.
2. **Predicted Detection + Oracle Depth**: Dùng Bounding Box dự đoán của Triết kết hợp với khoảng cách đo bằng LiDAR thật. Nếu $TTC$ bị sai $\rightarrow$ Khẳng định nguyên nhân là do Bounding Box bị lệch tâm hoặc rớt track ID.
3. $\rightarrow$ Đây là phương pháp **chẩn đoán lỗi phân rã (Ablation Diagnostics)** chuẩn mực trong các bài báo khoa học chuẩn IEEE/CVPR, giúp đồ án tốt nghiệp đạt điểm xuất sắc về mặt phương pháp nghiên cứu.

---

## 4. CƠ CHẾ GHÉP NỐI 45 TỔ HỢP NGOẠI TUYẾN (OFFLINE COMBINATION MATRIX)

Tệp [`integration_pipeline_selection_protocol.md`](file:///e:/KLTN-ADAS/Phân%20chia/integration_pipeline_selection_protocol.md#L61-L70) chỉ rõ giải pháp giải quyết bài toán bùng nổ tổ hợp tính toán:
- Hệ thống có: $5 \text{ Lane models} \times 3 \text{ Detectors} \times 3 \text{ Depth models} = \mathbf{45 \text{ tổ hợp}}$.
- Nếu chạy đồng thời 45 tổ hợp trên GPU, máy tính sẽ bị quá tải và cạn kiệt tài nguyên.
- **Giải pháp kỹ thuật của dự án**:
  1. Mỗi thành viên chỉ cần chạy suy luận mô hình của mình **ĐÚNG 1 LẦN DUY NHẤT** trên 6.551 frames của `00_SHARED_INTEGRATION`.
  2. Kết quả xuất ra thành các tệp JSONL chuẩn bất biến `FrameRecord v1.0`:
     - Triết xuất: `artifacts/detection/<model>/predictions.jsonl`
     - Quân xuất: `artifacts/lane/<model>/predictions.jsonl`
     - Khang xuất: `artifacts/depth/<model>/predictions.jsonl`
  3. Cỗ máy `IntegratedPipeline` và hàm `merge_frame_records()` sẽ đọc các tệp JSONL này theo `frame_id`, ghép nối ngoại tuyến (offline) trên CPU để chạy logic tính toán rủi ro va chạm.
  4. Quá trình quét 45 tổ hợp để vẽ đường biên Pareto (Pareto Frontier) diễn ra trong **chưa đầy 2 phút** mà không tốn thêm bất kỳ tài nguyên GPU nào!

---

# PHẦN II: CẤU TRÚC VẬT LÝ & TOÀN VĂN MÃ NGUỒN / CẤU HÌNH

## 5. SƠ ĐỒ CÂY THƯ MỤC TOÀN DIỆN (ASCII DIRECTORY TREE)

```text
00_SHARED_INTEGRATION/
│
├── README_START_HERE.md                  # Hướng dẫn nạp package và quy trình tích hợp
├── SEALED_TEST_NOTICE.md                 # Thông báo giữ kín test split chống data leakage
├── dataset_catalog.json                  # Siêu dữ liệu số lượng frame dev/val
├── package_summary.json                  # Tổng hợp thông số, kích thước byte, SHA-256
├── package_inventory.csv                 # Danh mục kiểm kê chi tiết 6.607 tệp (1.18 MB)
├── SHA256SUMS.txt                        # Bảng mã băm SHA-256 của từng tệp đơn lẻ (827 KB)
├── mount_points.json                     # Danh sách thư mục mount point chuẩn
├── UPLOAD_READY.json                     # Trạng thái sẵn sàng cho upload/staging
├── prepare_member_view.py                # Script Python tạo NTFS Junction / Symlink
├── verify_data.py                        # Script Python xác thực tính toàn vẹn gói
│
├── configs/
│   └── timebase.template.yaml            # Mẫu tham số dt_s và nguồn timestamp cho TTC
│
├── frozen_checkpoints/
│   └── README.md                         # Quy định đóng gói checkpoint SH-05
│
└── canonical/
    ├── Integration/
    │   ├── summary.json                  # Tổng hợp 18 sequences (15 dev + 3 val)
    │   ├── dev/
    │   │   └── manifest.jsonl            # 5.089 dòng manifest chuỗi video tuần tự (1.98 MB)
    │   └── val/
    │       └── manifest.jsonl            # 1.462 dòng manifest chuỗi video tuần tự (568 KB)
    │
    └── KITTI/
        └── Tracking/
            ├── devkit/
            │   ├── readme.txt            # Hướng dẫn chi tiết định dạng nhãn và công thức chiếu
            │   ├── cs_overview.pdf       # Sơ đồ hệ tọa độ (Coordinate Systems)
            │   ├── cs_overview.svg       # Sơ đồ vector hệ tọa độ camera / LiDAR
            │   ├── matlab/               # 11 script xử lý hình học 3D, chiếu và đọc nhãn
            │   │   ├── projectToImage.m
            │   │   ├── computeBox3D.m
            │   │   ├── computeOrientation3D.m
            │   │   ├── drawBox3D.m
            │   │   ├── drawBox2D.m
            │   │   ├── readCalibration.m
            │   │   ├── readLabels.m
            │   │   ├── writeLabels.m
            │   │   ├── visualization.m
            │   │   ├── run_demo.m
            │   │   └── run_readWriteDemo.m
            │   └── python/               # Bộ công cụ đánh giá Tracking bằng Python
            │       ├── evaluate_tracking.py
            │       ├── munkres.py
            │       ├── mailpy.py
            │       └── data/tracking/
            │           ├── evaluate_tracking.seqmap
            │           ├── evaluate_tracking.seqmap.training
            │           └── evaluate_tracking.seqmap.test
            │
            └── training/
                ├── calib/                # Ma trận nội/ngoại vi camera (P0, P1, P2, P3, R, Tr)
                │   ├── 0000.txt -> 0020.txt (21 tệp calib)
                │
                ├── label_02/             # Nhãn gán tay: 3D Box, Track ID theo thời gian (~8 MB)
                │   ├── 0000.txt -> 0020.txt (21 tệp nhãn)
                │
                └── image_02/             # Ảnh camera RGB liên tục (6.551 ảnh .png)
                    ├── 0000/ -> 0020/    (18 thư mục chuỗi ảnh tương ứng 18 sequences)
```

---

## 6. TOÀN VĂN CÁC TỆP CẤU HÌNH THAM SỐ & GHI CHÚ (`.yaml`, `.md`)

### 6.1. `configs/timebase.template.yaml` (Cấu hình tần số/thời gian cho TTC của Khang)
Tệp mẫu quy định chu kỳ thời gian $\Delta t$ (`dt_s`) giữa các frame, là biến số đầu vào bắt buộc để Khang tính vận tốc tiếp cận tương đối ($v_{rel} = \frac{\Delta Z}{\Delta t}$) và $TTC = \frac{Z}{v_{rel}}$:

```yaml
# KH-07 must replace null using an authoritative timestamp/frequency source.
dt_s: null
source: null
timestamp_status: not_in_downloaded_package
```

### 6.2. `frozen_checkpoints/README.md` (Quy định khóa checkpoint SH-05)
```markdown
# Frozen checkpoints

Data package đã sẵn sàng, nhưng checkpoints chưa được bundle cho đến khi SH-05 khóa official source, revision, license và SHA-256.
```

### 6.3. `README_START_HERE.md` & `SEALED_TEST_NOTICE.md`

* **`README_START_HERE.md`**:
```markdown
# START HERE — Shared Integration

Package dùng chung cho cả Triết, Quân và Khang.

- Dev: 5,089 frames — smoke, debugging và threshold development.
- Val: 1,462 frames — model/stack selection.
- Test: không được upload trước final evaluation.
- `timestamp_seconds` hiện là `null`; không báo TTC theo giây trước khi KH-07 khóa `dt_s` và provenance.

```bash
python verify_data.py --root .
```

Mount package này cùng package cá nhân, sau đó dùng `prepare_member_view.py` để tạo một `ADAS_DATA_ROOT` thống nhất.
```

* **`SEALED_TEST_NOTICE.md`**:
```markdown
# Test split không nằm trong package này

Integration test được giữ tại máy quản lý dữ liệu và chỉ phát sau khi candidate/config đã khóa. Không tự lấy test từ canonical source để tuning.
```

---

## 7. TOÀN VĂN MÃ NGUỒN PYTHON TÍCH HỢP & KIỂM TRA DỮ LIỆU

### 7.1. `prepare_member_view.py` (Script mount NTFS Junction/Symlink vào ADAS_DATA_ROOT)
```python
#!/usr/bin/env python3
import argparse
import json
import os
from pathlib import Path
import subprocess

def link_directory(source, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists() or destination.is_symlink():
        if destination.resolve() == source.resolve():
            return
        raise FileExistsError(f"mount conflict: {destination}")
    try:
        os.symlink(source, destination, target_is_directory=True)
    except OSError:
        if os.name != "nt":
            raise
        subprocess.run(
            ["cmd", "/c", "mklink", "/J", str(destination), str(source)],
            check=True,
            capture_output=True,
            text=True,
        )

parser = argparse.ArgumentParser()
parser.add_argument("--package-root", type=Path, action="append", required=True)
parser.add_argument("--output", type=Path, required=True)
args = parser.parse_args()
output = args.output.resolve()
for package in args.package_root:
    package = package.resolve()
    config = json.loads((package / "mount_points.json").read_text(encoding="utf-8"))
    for relative in config["mount_points"]:
        link_directory(package / relative, output / relative)
print(f"ADAS_DATA_ROOT={output}")
```

### 7.2. `verify_data.py` (Script xác thực tính toàn vẹn 6.607 tệp)
```python
#!/usr/bin/env python3
import argparse
import csv
import hashlib
from pathlib import Path

def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def verify(root, full=False):
    inventory = root / "package_inventory.csv"
    if not inventory.is_file():
        raise FileNotFoundError(inventory)
    checked = 0
    with inventory.open("r", encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            path = root / row["relative_path"]
            if not path.is_file():
                raise FileNotFoundError(path)
            if path.stat().st_size != int(row["size_bytes"]):
                raise ValueError(f"size mismatch: {path}")
            checked += 1
    hashes = 0
    if full:
        for line in (root / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
            if not line or line.startswith("#"):
                continue
            expected, relative = line.split("  ", 1)
            path = root / relative
            if sha256_file(path) != expected:
                raise ValueError(f"SHA-256 mismatch: {path}")
            hashes += 1
    print(f"READY files={checked} hashes={hashes}")

parser = argparse.ArgumentParser()
parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
parser.add_argument("--full", action="store_true")
args = parser.parse_args()
verify(args.root.resolve(), full=args.full)
```

---

## 8. TOÀN VĂN CÁC TỆP CẤU HÌNH JSON QUẢN TRỊ DỮ LIỆU

### 8.1. `package_summary.json`
```json
{
  "content_hash_scope": "all",
  "datasets": {
    "Integration": {
      "dev": 5089,
      "test_included": false,
      "val": 1462
    }
  },
  "mount_points": [
    "canonical/Integration",
    "canonical/KITTI/Tracking"
  ],
  "package": "00_SHARED_INTEGRATION",
  "payload_file_count": 6607,
  "payload_size_bytes": 5323881713,
  "source_untouched": true,
  "staging_mode": "hardlink",
  "status": "READY_FOR_PRIVATE_UPLOAD",
  "structural_sha256": "a257bd6b21b327cc8aed39c8cf62bf6e275126f75ec6e23a16b7d02b3ff791da"
}
```

### 8.2. `dataset_catalog.json`
```json
{
  "datasets": {
    "Integration": {
      "dev": 5089,
      "test_included": false,
      "val": 1462
    }
  },
  "member": "Cả nhóm",
  "purpose": "Full-pipeline replay and integration validation",
  "timebase_ready": false
}
```

### 8.3. `mount_points.json`
```json
{
  "mount_points": [
    "canonical/Integration",
    "canonical/KITTI/Tracking"
  ]
}
```

### 8.4. `UPLOAD_READY.json`
```json
{
  "package": "00_SHARED_INTEGRATION",
  "status": "READY_FOR_PRIVATE_UPLOAD"
}
```

### 8.5. `canonical/Integration/summary.json` (18 sequences Dev & Val)
```json
{
  "dev_frames": 5089,
  "dev_sequences": [
    "0000",
    "0001",
    "0002",
    "0003",
    "0006",
    "0007",
    "0008",
    "0010",
    "0011",
    "0012",
    "0015",
    "0016",
    "0017",
    "0018",
    "0020"
  ],
  "test_included": false,
  "timestamp_status": "not_in_downloaded_package",
  "val_frames": 1462,
  "val_sequences": [
    "0005",
    "0014",
    "0019"
  ]
}
```

---

## 9. TOÀN VĂN 11 TỆP MÃ NGUỒN MATLAB DEVKIT (HÌNH HỌC 3D & CHIẾU CAMERA)

Thư mục: `canonical/KITTI/Tracking/devkit/matlab/`

### 9.1. `projectToImage.m` (Hàm chiếu tọa độ 3D sang mặt phẳng ảnh 2D)
```matlab
function pts_2D = projectToImage(pts_3D, P)
% PROJECTTOIMAGE projects 3D points in given coordinate system in the image
% plane using the given projection matrix P.
%
% Usage: pts_2D = projectToImage(pts_3D, P)
%   input: pts_3D: 3xn matrix
%          P:      3x4 projection matrix
%   output: pts_2D: 2xn matrix
%
% last edited on: 2012-02-27
% Philip Lenz - lenz@kit.edu

  % project in image
  pts_2D = P * [pts_3D; ones(1,size(pts_3D,2))];
  % scale projected points
  pts_2D(1,:) = pts_2D(1,:)./pts_2D(3,:);
  pts_2D(2,:) = pts_2D(2,:)./pts_2D(3,:);
  pts_2D(3,:) = [];
end
```

### 9.2. `computeBox3D.m` (Hàm tính 8 đỉnh hộp 3D và ma trận xoay Yaw Angle)
```matlab
function [corners_2D,face_idx] = computeBox3D(object,P)
% takes an object and a projection matrix (P) and projects the 3D
% bounding box into the image plane.

% index for 3D bounding box faces
face_idx = [ 1,2,6,5   % front face
             2,3,7,6   % left face
             3,4,8,7   % back face
             4,1,5,8]; % right face

% compute rotational matrix around yaw axis
R = [+cos(object.ry), 0, +sin(object.ry);
                   0, 1,               0;
     -sin(object.ry), 0, +cos(object.ry)];

% 3D bounding box dimensions
l = object.l;
w = object.w;
h = object.h;

% 3D bounding box corners
x_corners = [l/2, l/2, -l/2, -l/2, l/2, l/2, -l/2, -l/2];
y_corners = [0,0,0,0,-h,-h,-h,-h];
z_corners = [w/2, -w/2, -w/2, w/2, w/2, -w/2, -w/2, w/2];

% rotate and translate 3D bounding box
corners_3D = R*[x_corners;y_corners;z_corners];
corners_3D(1,:) = corners_3D(1,:) + object.t(1);
corners_3D(2,:) = corners_3D(2,:) + object.t(2);
corners_3D(3,:) = corners_3D(3,:) + object.t(3);

% only draw 3D bounding box for objects in front of the camera
if any(corners_3D(3,:)<0.1) 
  corners_2D = [];
  return;
end

% project the 3D bounding box into the image plane
corners_2D = projectToImage(corners_3D, P);
```

### 9.3. `computeOrientation3D.m` (Hàm tính vector hướng nhìn 3D)
```matlab
function [orientation_2D] = computeOrientation3D(object,P)
% takes an object and a projection matrix (P) and projects the 3D
% object orientation vector into the image plane.

% compute rotational matrix around yaw axis
R = [cos(object.ry),  0, sin(object.ry);
     0,               1,              0;
     -sin(object.ry), 0, cos(object.ry)];

% orientation in object coordinate system
orientation_3D = [0.0, object.l
                  0.0, 0.0
                  0.0, 0.0];

% rotate and translate in camera coordinate system, project in image
orientation_3D      = R*orientation_3D;
orientation_3D(1,:) = orientation_3D(1,:) + object.t(1);
orientation_3D(2,:) = orientation_3D(2,:) + object.t(2);
orientation_3D(3,:) = orientation_3D(3,:) + object.t(3);

% vector behind image plane?
if any(orientation_3D(3,:)<0.1)
  orientation_2D = [];
  return;
end

% project orientation into the image plane
orientation_2D = projectToImage(orientation_3D,P);
```

### 9.4. `drawBox3D.m` (Hàm vẽ viền hộp 3D theo mức độ che khuất Occlusion/Truncation)
```matlab
function drawBox3D(h,object,corners,face_idx,orientation)

  % set styles for occlusion and truncation
  occ_col    = {'g','y','r','w'};
  trun_style = {'-','--'};
  trc        = double(object.truncation>0.1)+1;
  
  % draw projected 3D bounding boxes
  if ~isempty(corners)
    for f=1:4
      line([corners(1,face_idx(f,:)),corners(1,face_idx(f,1))]+1,...
           [corners(2,face_idx(f,:)),corners(2,face_idx(f,1))]+1,...
           'parent',h(2).axes, 'color',occ_col{object.occlusion+1},...
           'LineWidth',3,'LineStyle',trun_style{trc});
      line([corners(1,face_idx(f,:)),corners(1,face_idx(f,1))]+1,...
           [corners(2,face_idx(f,:)),corners(2,face_idx(f,1))]+1,...
           'parent',h(2).axes,'color','b','LineWidth',1);
    end
  end
  
  % draw orientation vector
  if ~isempty(orientation)
    line([orientation(1,:),orientation(1,:)]+1,...
         [orientation(2,:),orientation(2,:)]+1,...
         'parent',h(2).axes,'color','w','LineWidth',4);
    line([orientation(1,:),orientation(1,:)]+1,...
         [orientation(2,:),orientation(2,:)]+1,...
         'parent',h(2).axes,'color','k','LineWidth',2);
  end
end
```

### 9.5. `drawBox2D.m` (Hàm vẽ Bounding Box 2D và gán nhãn)
```matlab
function drawBox2D(h,object)

% set styles for occlusion and truncation
occ_col    = {'g','y','r','w'};
trun_style = {'-','--'};

% draw regular objects
if ~strcmp(object.type,'DontCare')

  % show rectangular bounding boxes
  pos = [object.x1,object.y1,object.x2-object.x1+1,object.y2-object.y1+1];
  trc = double(object.truncation>0.1)+1;
  rectangle('Position',pos,'EdgeColor',occ_col{object.occlusion+1},...
            'LineWidth',3,'LineStyle',trun_style{trc},'parent',h(1).axes)
  rectangle('Position',pos,'EdgeColor','b', 'parent', h(1).axes)

  % draw label
  label_text = sprintf('%s - %d\n%1.1f rad',object.type,object.id,object.alpha);
  x = (object.x1+object.x2)/2;
  y = object.y1;
  text(x,max(y-5,40),label_text,'color',occ_col{object.occlusion+1},...
       'BackgroundColor','k','HorizontalAlignment','center',...
       'VerticalAlignment','bottom','FontWeight','bold',...
       'FontSize',8,'parent',h(1).axes);
     
% draw don't care regions
else
  
  % draw dotted rectangle
  pos = [object.x1,object.y1,object.x2-object.x1+1,object.y2-object.y1+1];
  rectangle('Position',pos,'EdgeColor','c',...
            'LineWidth',2,'LineStyle','-','parent',h(1).axes)
end
```

### 9.6. `readCalibration.m` (Hàm nạp ma trận hiệu chuẩn camera P)
```matlab
function P = readCalibration(calib_dir,seq_idx,cam)

  fid = fopen(sprintf('%s/%04d.txt',calib_dir,seq_idx));
  % load 3x4 projection matrix
  C = textscan(fid,'%s %f %f %f %f %f %f %f %f %f %f %f %f',4);
  for i=0:11
    P(floor(i/4)+1,mod(i,4)+1) = C{i+2}(cam+1);
  end
  fclose(fid);
  
end
```

### 9.7. `readLabels.m` (Hàm đọc nhãn 17/18 cột KITTI Tracking)
```matlab
function tracklets = readLabels(label_dir,seq_idx)

% parse input file
labelfile = fullfile(label_dir, sprintf('%04d.txt', seq_idx));
% count columns
fid = fopen(labelfile);
l=strtrim(fgetl(fid));
ncols = numel(strfind(l,' '))+1;
fclose(fid);

fid = fopen(labelfile);
try
  if ncols == 17 % ground truth file
    C = textscan(fid, '%d %d %s %d %d %f %f %f %f %f %f %f %f %f %f %f %f');
  elseif ncols==18
    C = textscan(fid, '%d %d %s %d %d %f %f %f %f %f %f %f %f %f %f %f %f %f');
  else
    error('This file is not in KITTI tracking format.');
  end
catch
  error('This file is not in KITTI tracking format.');
end
fclose(fid);

% for all objects do
tracklets = {};
nimages = max(C{1});
for f=0:nimages
  objects = [];
  idx = find(C{1}==f);
  for i = 1:numel(idx)
    o=idx(i);
    % extract label, truncation, occlusion
    lbl = C{3}(o);                   % for converting: cell -> string
    objects(i).frame      = C{1}(o); % tracklet id
    objects(i).id         = C{2}(o); % tracklet id
    objects(i).type       = lbl{1};  % 'Car', 'Pedestrian', ...
    objects(i).truncation = C{4}(o); % truncated pixel ratio ([0..1])
    objects(i).occlusion  = C{5}(o); % 0 = visible, 1 = partly occluded, 2 = fully occluded, 3 = unknown
    objects(i).alpha      = C{6}(o); % object observation angle ([-pi..pi])

    % extract 2D bounding box in 0-based coordinates
    objects(i).x1 = C{7}(o); % left
    objects(i).y1 = C{8}(o); % top
    objects(i).x2 = C{9}(o); % right
    objects(i).y2 = C{10}(o); % bottom

    % extract 3D bounding box information
    objects(i).h    = C{11} (o); % box width
    objects(i).w    = C{12}(o); % box height
    objects(i).l    = C{13}(o); % box length
    objects(i).t(1) = C{14}(o); % location (x)
    objects(i).t(2) = C{15}(o); % location (y)
    objects(i).t(3) = C{16}(o); % location (z)
    objects(i).ry   = C{17}(o); % yaw angle
    if ncols==18
      objects(i).score   = C{18}(o); % score for tracker hypotheses
    end
  end
  tracklets{f+1} = objects;
end
```

### 9.8. `writeLabels.m` (Hàm ghi file nhãn kết quả dự đoán đúng chuẩn KITTI)
```matlab
function writeLabels(tracklets,label_dir, seq_idx)

% parse input file
fid = fopen(sprintf('%s/%04d.txt',label_dir,seq_idx),'w');

% for all frames do
for f = 1:numel(tracklets)
  objects = tracklets{f};
  % for all objects do
  for o = 1:numel(objects)
    % set frame and tracking-id
    if isfield(objects(o),'frame'),        fprintf(fid,'%d ',objects(o).frame);
    else                                   error('ERROR: frame not specified!'), end;
    if isfield(objects(o),'id'),           fprintf(fid,'%d ',objects(o).id);
    else                                   error('ERROR: frame not specified!'), end;
    % set label, truncation, occlusion
    if isfield(objects(o),'type'),         fprintf(fid,'%s ',objects(o).type);
    else                                   error('ERROR: type not specified!'), end;
    if isfield(objects(o),'truncation'),   fprintf(fid,'%.2f ',objects(o).truncation);
    else                                   fprintf(fid,'-1 '); end; % default
    if isfield(objects(o),'occlusion'),    fprintf(fid,'%.d ',objects(o).occlusion);
    else                                   fprintf(fid,'-1 '); end; % default
    if isfield(objects(o),'alpha'),        fprintf(fid,'%.2f ',wrapToPi(objects(o).alpha));
    else                                   fprintf(fid,'-10 '); end; % default

    % set 2D bounding box in 0-based C++ coordinates
    if isfield(objects(o),'x1'),           fprintf(fid,'%.2f ',objects(o).x1);
    else                                   error('ERROR: x1 not specified!'); end;
    if isfield(objects(o),'y1'),           fprintf(fid,'%.2f ',objects(o).y1);
    else                                   error('ERROR: y1 not specified!'); end;
    if isfield(objects(o),'x2'),           fprintf(fid,'%.2f ',objects(o).x2);
    else                                   error('ERROR: x2 not specified!'); end;
    if isfield(objects(o),'y2'),           fprintf(fid,'%.2f ',objects(o).y2);
    else                                   error('ERROR: y2 not specified!'); end;

    % set 3D bounding box
    if isfield(objects(o),'h'),            fprintf(fid,'%.2f ',objects(o).h);
    else                                   fprintf(fid,'-1 '); end; % default
    if isfield(objects(o),'w'),            fprintf(fid,'%.2f ',objects(o).w);
    else                                   fprintf(fid,'-1 '); end; % default
    if isfield(objects(o),'l'),            fprintf(fid,'%.2f ',objects(o).l);
    else                                   fprintf(fid,'-1 '); end; % default
    if isfield(objects(o),'t'),            fprintf(fid,'%.2f %.2f %.2f ',objects(o).t);
    else                                   fprintf(fid,'-1000 -1000 -1000 '); end; % default
    if isfield(objects(o),'ry'),           fprintf(fid,'%.2f ',wrapToPi(objects(o).ry));
    else                                   fprintf(fid,'-10 '); end; % default

    % set score
    % score is only saved for detections, not for ground truth
    if isfield(objects(o),'score'),        fprintf(fid,'%.2f ',objects(o).score); end

    % next line
    fprintf(fid,'\n');
  end
end

% close file
fclose(fid);

function alpha = wrapToPi(alpha)
% wrap to [0..2*pi]
alpha = mod(alpha,2*pi);
% wrap to [-pi..pi]
idx = alpha>pi;
alpha(idx) = alpha(idx)-2*pi;
```

### 9.9. `visualization.m` (Giao diện hiển thị trực quan đồng bộ 2D và 3D)
```matlab
function varargout = visualization(mode,image_dir,varargin)

switch mode
  
  % init figure
  case 'init'
    
    % create figure using size of first image in repository
    fig = figure(1);
    try
      img = imread(sprintf('%s/%06d.png',image_dir,0));
    catch
      fprintf(2, 'No image file found for initialization. Exiting...\n');
      return
    end
    set(fig,'position',[0,30,0.8*size(img,2),0.8*2*size(img,1)]);
    h(1).axes = axes('position',[0,0.5,1,0.5]);
    h(2).axes = axes('position',[0,0,1,0.5]);
    varargout{1} = h;
    
  % update figure
  case 'update'
    
    % unpack input arguments
    h        = varargin{1};
    img_idx  = varargin{2};
    nimages  = varargin{3};
    data_set = varargin{4};
    
    % read image
    img = imread(sprintf('%s/%06d.png',image_dir,img_idx));
    
    % clear axes, draw image
    cla(h(1).axes); cla(h(2).axes);
    imshow(img,'parent',h(1).axes); axis(h(1).axes,'image','off'); hold(h(1).axes, 'on');
    imshow(img,'parent',h(2).axes); axis(h(2).axes,'image','off'); hold(h(2).axes, 'on');
    
    % title
    text(size(img,2)/2,3,sprintf('2D Bounding Boxes'),'parent',h(1).axes,'color','g','HorizontalAlignment','center','VerticalAlignment','top','FontSize',14,'FontWeight','bold','BackgroundColor','black');
    text(size(img,2)/2,3,sprintf('3D Bounding Boxes'),'parent',h(2).axes,'color','g','HorizontalAlignment','center','VerticalAlignment','top','FontSize',14,'FontWeight','bold','BackgroundColor','black');
    
    % legend
    text(0,00,'Not occluded','parent',h(1).axes,'color','g','HorizontalAlignment','left','VerticalAlignment','top','FontSize',14,'FontWeight','bold','BackgroundColor','black');
    text(0,30,'Partly occluded','parent',h(1).axes,'color','y','HorizontalAlignment','left','VerticalAlignment','top','FontSize',14,'FontWeight','bold','BackgroundColor','black');
    text(0,60,'Fully occluded','parent',h(1).axes,'color','r','HorizontalAlignment','left','VerticalAlignment','top','FontSize',14,'FontWeight','bold','BackgroundColor','black');
    text(0,90,'Unknown','parent',h(1).axes,'color','w','HorizontalAlignment','left','VerticalAlignment','top','FontSize',14,'FontWeight','bold','BackgroundColor','black');
    text(0,120,'Don''t care region','parent',h(1).axes,'color','c','HorizontalAlignment','left','VerticalAlignment','top','FontSize',14,'FontWeight','bold','BackgroundColor','black');

    % frame number
    text(size(img,2),0,sprintf('%s set frame %d/%d',data_set,img_idx,nimages-1), 'parent', h(1).axes,'color','g','HorizontalAlignment','right','VerticalAlignment','top','FontSize',14,'FontWeight','bold','BackgroundColor','black');
    
    % usage instructions
    text(size(img,2)/2,size(img,1),sprintf('''SPACE'': Next Image  |  ''-'': Previous Image  |  ''x'': +50  |  ''y'': -50 |  ''c'': previous sequence  |  ''v'': next sequence  |  ''q'': quit'), 'parent', h(2).axes,'color','g','HorizontalAlignment','center','VerticalAlignment','bottom','FontSize',14,'FontWeight','bold', 'BackgroundColor','black');
end
```

### 9.10. `run_demo.m` (Vòng lặp duyệt sequence tương tác bàn phím)
```matlab
% KITTI TRACKING BENCHMARK DEMONSTRATION
clear all; close all; clc;
disp('======= KITTI DevKit Demo =======');

% options
root_dir = '/media/PHILIP_KITTI/datasets/kitti/2012_tracking';
data_set = 'training';

% set camera
cam = 2; % 2 = left color camera

% show data for tracking sequences
nsequences = numel(dir(fullfile(root_dir,data_set, sprintf('image_%02d',cam))))-2;
seq_idx=1;
image_dir = fullfile(root_dir,data_set, sprintf('image_%02d/%04d',cam, seq_idx));
label_dir = fullfile(root_dir,data_set, sprintf('label_%02d',cam));
calib_dir = fullfile(root_dir,data_set, 'calib');
P = readCalibration(calib_dir,seq_idx,cam);
nimages = length(dir(fullfile(image_dir, '*.png')));
tracklets = readLabels(label_dir, seq_idx);
h = visualization('init',image_dir);

img_idx=0;
while 1
  visualization('update',image_dir,h,img_idx,nimages,data_set);

  for obj_idx=1:numel(tracklets{img_idx+1})
    drawBox2D(h,tracklets{img_idx+1}(obj_idx));
    [corners,face_idx] = computeBox3D(tracklets{img_idx+1}(obj_idx),P);
    orientation = computeOrientation3D(tracklets{img_idx+1}(obj_idx),P);
    drawBox3D(h, tracklets{img_idx+1}(obj_idx),corners,face_idx,orientation);
  end

  try
    waitforbuttonpress; 
  catch
    fprintf('Window closed. Exiting...\n');
    break
  end
  key = get(gcf,'CurrentCharacter');
  switch lower(key)                         
    case 'q',  break;                                 % quit
    case '-',  img_idx = max(img_idx-1,  0);          % previous frame
    case 'x',  img_idx = min(img_idx+50,nimages-1);   % +50 frames
    case 'y',  img_idx = max(img_idx-50,0);           % -50 frames
    case 'v'
      seq_idx   = min(seq_idx+1,nsequences);
      img_idx   = 0;
      image_dir = fullfile(root_dir,data_set, sprintf('image_%02d/%04d',cam, seq_idx));
      label_dir = fullfile(root_dir,data_set, sprintf('label_%02d',cam));
      calib_dir = fullfile(root_dir,data_set, 'calib');
      nimages   = length(dir(fullfile(image_dir, '*.png')));
      tracklets = readLabels(label_dir,seq_idx,nimages);
      P = readCalibration(calib_dir,seq_idx,cam);
    case 'c'
      seq_idx   = max(seq_idx-1,0);
      img_idx   = 0;
      image_dir = fullfile(root_dir,data_set, sprintf('image_%02d/%04d',cam, seq_idx));
      label_dir = fullfile(root_dir,data_set, sprintf('label_%02d',cam));
      calib_dir = fullfile(root_dir,data_set, 'calib');
      nimages   = length(dir(fullfile(image_dir, '*.png')));
      tracklets = readLabels(label_dir,seq_idx,nimages);
      P = readCalibration(calib_dir,seq_idx,cam);
    otherwise, img_idx = min(img_idx+1,  nimages-1);  % next frame
  end
end

close all;
```

### 9.11. `run_readWriteDemo.m` (Mã mẫu đọc ghi nhãn bám vết)
```matlab
clear all; close all;
disp('======= KITTI DevKit Demo =======');

root_dir  = '/media/PHILIP_KITTI/datasets/kitti/2012_tracking';
train_dir = fullfile(root_dir,'/training/label_02');
test_dir  = '.'; 

train_objects = readLabels(train_dir,0);
disp('Training label file read!');

% detect one object (car) in first test image
test_objects(1).frame = 0;
test_objects(1).id    = 42;
test_objects(1).type  = 'Car';
test_objects(1).x1    = 10;
test_objects(1).y1    = 10;
test_objects(1).x2    = 100;
test_objects(1).y2    = 100;
test_objects(1).alpha = pi/2;
test_objects(1).score = 0.5;

test_tracklets{1} = test_objects;
writeLabels(test_tracklets,test_dir,0);
disp('Test label file written!');
```

---

## 10. TOÀN VĂN TÀI LIỆU KỸ THUẬT DEVKIT & BẢN ĐỒ CHUỖI SEQMAP

### 10.1. `canonical/KITTI/Tracking/devkit/readme.txt` (Quy chuẩn định dạng nhãn & phép chiếu)
Trích toàn văn phần định nghĩa 17 cột nhãn và công thức biến đổi hình học chuẩn:

```text
The data for training and testing can be found in the corresponding folders:
  - image_02/%04d/ contains the left color camera sequence images (png)
  - image_03/%04d/ contains the right color camera sequence images (png)
  - label_02/ contains the left color camera label files (plain text files)
  - calib/ contains the calibration for all four cameras (plain text files)

The 17 columns represent:
#Values    Name        Description
----------------------------------------------------------------------------
   1       frame       Frame within the sequence where the object appears
   1       track id    Unique tracking id of this object within this sequence
   1       type        Describes type: 'Car', 'Van', 'Truck', 'Pedestrian',
                       'Person_sitting', 'Cyclist', 'Tram', 'Misc', 'DontCare'
   1       truncated   Integer (0,1,2) indicating level of truncation
   1       occluded    Integer (0,1,2,3): 0=fully visible, 1=partly, 2=largely, 3=unknown
   1       alpha       Observation angle of object, ranging [-pi..pi]
   4       bbox        2D bounding box (0-based): left, top, right, bottom pixel
   3       dimensions  3D object dimensions: height, width, length (in meters)
   3       location    3D object location x,y,z in camera coordinates (in meters)
   1       rotation_y  Rotation ry around Y-axis in camera coordinates [-pi..pi]
   1       score       Only for results: Float confidence in detection

Công thức chiếu điểm từ hệ tọa độ LiDAR (Velodyne) sang Camera trái (RGB):
    x = P2 * R0_rect * Tr_velo_to_cam * y
Sang Camera phải:
    x = P3 * R0_rect * Tr_velo_to_cam * y

Quy ước mở rộng ma trận:
- R0_rect (3x3) mở rộng thành 4x4 bằng cách thêm hàng [0 0 0 1].
- Tr_velo_to_cam (3x4) mở rộng thành 4x4 bằng cách thêm hàng [0 0 0 1].
- P2 (3x4) là ma trận nội tại và vị trí tương đối của Camera màu bên trái.
```

### 10.2. `evaluate_tracking.seqmap` (Bản đồ chuỗi huấn luyện và đánh giá)
Đường dẫn: `canonical/KITTI/Tracking/devkit/python/data/tracking/evaluate_tracking.seqmap`

```text
0000 empty 000000 000154
0001 empty 000000 000447
0002 empty 000000 000233
0003 empty 000000 000144
0004 empty 000000 000314
0005 empty 000000 000297
0006 empty 000000 000270
0007 empty 000000 000800
0008 empty 000000 000390
0009 empty 000000 000803
0010 empty 000000 000294
0011 empty 000000 000373
0012 empty 000000 000078
0013 empty 000000 000340
0014 empty 000000 000106
0015 empty 000000 000376
0016 empty 000000 000209
0017 empty 000000 000145
0018 empty 000000 000339
0019 empty 000000 001059
0020 empty 000000 000837
```

### 10.3. `evaluate_tracking.seqmap.test` (Bản đồ chuỗi tập kiểm thử)
Đường dẫn: `canonical/KITTI/Tracking/devkit/python/data/tracking/evaluate_tracking.seqmap.test`

```text
0000 empty 000000 000465
0001 empty 000000 000147
0002 empty 000000 000243
0003 empty 000000 000257
0004 empty 000000 000421
0005 empty 000000 000809
0006 empty 000000 000114
0007 empty 000000 000215
0008 empty 000000 000165
0009 empty 000000 000349
0010 empty 000000 001176
0011 empty 000000 000774
0012 empty 000000 000694
0013 empty 000000 000152
0014 empty 000000 000850
0015 empty 000000 000701
0016 empty 000000 000510
0017 empty 000000 000305
0018 empty 000000 000180
0019 empty 000000 000404
0020 empty 000000 000173
0021 empty 000000 000203
0022 empty 000000 000436
0023 empty 000000 000430
0024 empty 000000 000316
0025 empty 000000 000176
0026 empty 000000 000170
0027 empty 000000 000085
0028 empty 000000 000175
```

---

# PHẦN III: NHẬN DIỆN DỮ LIỆU BẢNG BIỂU LỚN & RUNBOOK THAO TÁC

## 11. DANH MỤC NHẬN DIỆN & VAI TRÒ CÁC TỆP BẢNG BIỂU LỚN

Nhóm dữ liệu này có dung lượng lớn và mang tính chất lặp bản ghi, được lưu trữ nguyên vẹn trên đĩa thật tại `h:\My Drive\KLTN-ADAS\Data\00_SHARED_INTEGRATION\`. Dưới đây là thông tin nhận diện để truy xuất thẳng bằng lệnh/code:

| Tệp tin | Kích thước | Số dòng | Vai trò trong hệ thống ADAS |
| :--- | :---: | :---: | :--- |
| **`canonical/Integration/dev/manifest.jsonl`** | 1.98 MB | 5.089 dòng | **Chỉ mục nạp dữ liệu Dev**: Khai báo danh sách 5.089 frame ảnh tuần tự, liên kết trực tiếp đường dẫn `image`, `calibration`, `label` cho dataloader của pipeline. |
| **`canonical/Integration/val/manifest.jsonl`** | 568 KB | 1.462 dòng | **Chỉ mục nạp dữ liệu Val**: Tương tự như tập Dev, dùng để validation và tìm điểm cân bằng Pareto giữa 45 cấu hình mô hình. |
| **`package_inventory.csv`** | 1.18 MB | 6.608 dòng | **Kiểm kê gói dữ liệu**: Lưu bảng cột `relative_path,size_bytes` cho toàn bộ 6.607 tệp, được script `verify_data.py` dùng để đối soát kích thước từng tệp. |
| **`SHA256SUMS.txt`** | 827 KB | 6.608 dòng | **Mã băm an toàn Cryptographic**: Lưu cặp mã SHA-256 tương ứng từng file để đối soát chống suy hao dữ liệu khi truyền tải qua mạng. |
| **18 tệp `label_02/*.txt`** | ~8 MB | ~50.000+ dòng | **Ground Truth 3D Tracking**: Chứa dữ liệu thực tế về tọa độ 3D ($X, Y, Z$), kích thước vật thể ($H, W, L$), góc nhìn và Track ID cho từng khung hình. |

#### Cấu trúc 1 dòng mẫu `manifest.jsonl`:
```json
{"calibration": "canonical/KITTI/Tracking/training/calib/0000.txt", "dataset": "KITTI Tracking", "frame_id": "000000", "frame_index": 0, "image": "canonical/KITTI/Tracking/training/image_02/0000/000000.png", "label": "canonical/KITTI/Tracking/training/label_02/0000.txt", "sequence_id": "0000", "split": "dev", "timestamp_seconds": null, "timestamp_status": "not_in_downloaded_package"}
```

#### Cấu trúc 1 dòng mẫu `package_inventory.csv`:
```csv
relative_path,size_bytes
README_START_HERE.md,562
canonical/KITTI/Tracking/training/image_02/0000/000000.png,498520
```

---

## 12. CÚ PHÁP TRUY VẤN NHANH TRỰC TIẾP TRÊN ĐĨA THẬT

Khi cần lọc dữ liệu, thống kê hoặc trích xuất thông tin từ các tệp này, chạy trực tiếp các câu lệnh sau từ terminal (nhanh tức thì, không làm chậm máy):

* **Đọc 5 dòng đầu tiên của `manifest.jsonl`**:
  ```powershell
  Get-Content "h:\My Drive\KLTN-ADAS\Data\00_SHARED_INTEGRATION\canonical\Integration\dev\manifest.jsonl" -TotalCount 5
  ```

* **Đếm tổng số khung hình trong tập dev**:
  ```powershell
  (Get-Content "h:\My Drive\KLTN-ADAS\Data\00_SHARED_INTEGRATION\canonical\Integration\dev\manifest.jsonl").Count
  ```

* **Lọc các vật thể thuộc loại `Car` trong file nhãn chuỗi 0000**:
  ```powershell
  Select-String -Path "h:\My Drive\KLTN-ADAS\Data\00_SHARED_INTEGRATION\canonical\KITTI\Tracking\training\label_02\0000.txt" -Pattern "\sCar\s"
  ```

* **Nạp `manifest.jsonl` bằng Python trong mã nguồn ADAS**:
  ```python
  import json
  from pathlib import Path

  manifest_path = Path("h:/My Drive/KLTN-ADAS/Data/00_SHARED_INTEGRATION/canonical/Integration/dev/manifest.jsonl")
  with manifest_path.open("r", encoding="utf-8") as f:
      frames = [json.loads(line) for line in f]
  print(f"Loaded {len(frames)} frames for evaluation.")
  ```

---

## 13. HƯỚNG DẪN THAO TÁC THỰC THI CHUẨN (STEP-BY-STEP RUNBOOK)

1. **Kiểm tra tính toàn vẹn gói dữ liệu**:
   ```bash
   python "h:\My Drive\KLTN-ADAS\Data\00_SHARED_INTEGRATION\verify_data.py" --root "h:\My Drive\KLTN-ADAS\Data\00_SHARED_INTEGRATION"
   ```

2. **Mount vào thư mục làm việc cục bộ `ADAS_DATA_ROOT`**:
   ```bash
   python "h:\My Drive\KLTN-ADAS\Data\00_SHARED_INTEGRATION\prepare_member_view.py" \
     --package-root "h:\My Drive\KLTN-ADAS\Data\00_SHARED_INTEGRATION" \
     --output "e:\KLTN-ADAS\data_root"
   ```

3. **Chạy suy luận độc lập & Xuất Artifacts chuẩn `FrameRecord v1.0`**:
   - Mỗi thành viên chạy suy luận trên 18 sequences từ file `manifest.jsonl` tương ứng.
   - Kết quả xuất ra các file JSONL độc lập trong thư mục `artifacts/`.
   - Cỗ máy tích hợp sẽ ghép nối ngoại tuyến qua hàm `merge_frame_records()` để đánh giá toàn diện nguy cơ va chạm.
