# BẢN ĐẶC TẢ VÀ HƯỚNG DẪN PHỤC DỰNG TOÀN DIỆN HỆ THỐNG PHÂN CHIA (KLTN-ADAS)
> **Mục đích tài liệu**: Cung cấp toàn bộ bản thiết kế kiến trúc, danh mục file, hợp đồng dữ liệu bất biến (contracts), phân rã mô-đun và quy trình phục dựng chuẩn xác 100% để bất kỳ AI Agent hoặc kỹ sư nào ở một project/workspace khác đều có thể đọc hiểu và tái lập thành công cấu trúc phân chia của dự án.

---

## 1. TỔNG QUAN VÀ BẢN ĐỒ PHÂN CHIA HỆ THỐNG

Thư mục `Phân chia/` được thiết kế theo mô hình **Ba Full Pipeline Độc Lập - Đồng Nhất Contract**:
- Mỗi thành viên sở hữu một workspace độc lập (chứa đủ toàn bộ pipeline end-to-end), nhưng mỗi người chỉ nghiên cứu sâu và train/fine-tune một thành phần chuyên môn hóa.
- Các thành phần còn lại sử dụng chung một **Reference Stack** cố định (Frozen Baseline).
- Điểm giao tiếp duy nhất giữa các module là **Data Contract v1 (`FrameRecord`)** chuẩn hóa trong `src/adas_baselines/contracts.py`.

```
Video/Camera Frame 
       │
       ├───> [Lane Detection Adapter]  ─────> LanePolyline (left, right, other)
       │
       ├───> [Detection/Tracking Adapter] ──> Detections (bbox, class_id, track_id)
       │
       └───> [Metric Depth Adapter]   ─────> DepthEstimate (metric depth map/stats)
                                                      │
                                                      ▼
                                           [IntegratedPipeline Merge]
                                                      │
                                                      ▼
                                             [TTC & Risk Assessment]
                                                      │
                                                      ▼
                                       FrameRecord (JSONL / Artifacts / Demo)
```

### 1.1. Bảng phân công trách nhiệm & Reference Stack

| Thành viên | Thư mục bundle | Thành phần chuyên sâu | Mô hình / Phương pháp khảo sát | Reference Stack cố định dùng chung |
| :--- | :--- | :--- | :--- | :--- |
| **Triết** | `Phân chia/Triết/` | **Detection & Multi-Object Tracking** | YOLOv10 (nano, small, medium) + ByteTrack | • Lane: UFLD-R18 (frozen)<br>• Depth: Depth Anything V2 Metric Small (frozen)<br>• TTC: Robust temporal windowed regression (frozen) |
| **Quân** | `Phân chia/Quân/` | **Lane Detection & Final Integration** | Canny-Hough, UFLD-R18, LaneATT, RESA, CLRNet | • Detection: YOLOv10s (frozen)<br>• Tracking: ByteTrack (frozen)<br>• Depth: Depth Anything V2 Metric Small (frozen)<br>• TTC: Robust temporal regression |
| **Khang** | `Phân chia/Khang/` | **Metric Depth & TTC / Collision Risk** | Depth Anything V2 Metric Small, Metric3D, UniDepth × 4 thuật toán TTC | • Lane: UFLD-R18 (frozen)<br>• Detection: YOLOv10s (frozen)<br>• Tracking: ByteTrack (frozen) |

---

## 2. NGUYÊN TẮC BẢO TOÀN KIẾN TRÚC & QUAN HỆ FILE

### 2.1. Bản chất sự giống và khác nhau giữa 3 thư mục thành viên
Qua kiểm toán SHA-256 mã nguồn:
1. **76 files dùng chung giống nhau tuyệt đối 100%** giữa cả 3 thư mục `Khang/`, `Quân/`, `Triết/` (bao gồm toàn bộ package `src/adas_baselines/`, bộ test `tests/`, các script kiểm thử `scripts/verify.ps1`, `scripts/verify.sh`, configs chung, notebooks demo).
2. **2 files có nội dung điều chỉnh theo từng thành viên**:
   - `README.md`: Hướng dẫn mục tiêu nghiên cứu và timeline chuyên môn riêng của từng người.
   - `DATASET_PATHS.md`: Đường dẫn dataset được phân quyền truy cập riêng cho người đó.
3. **Thư mục `manifests/` (Dữ liệu đặc thù theo nhánh)**:
   - `Quân/manifests/`: Chứa các split manifest cho CULane (`culane_summary.json`, `culane_test.jsonl`, `culane_train.jsonl`, `culane_val.jsonl`).
   - `Triết/manifests/`: Chứa các split manifest cho BDD100K (`bdd100k_train.json`, `bdd100k_val.json`).
   - `Khang/`: Không lưu manifest lớn trong bundle mà trích xuất từ dataset chuẩn `KITTI/Depth`, `KITTI/Tracking`, `CCD`.

### 2.2. Quy tắc cấm sửa đổi đơn phương (Protected Shared Files)
Agent ở project mới **tuyệt đối không được sửa đổi logic** của các file sau nếu không có sự đồng thuận của cả 3 nhánh:
- `src/adas_baselines/contracts.py`: Định nghĩa `CONTRACT_VERSION = "1.0"` và dataclasses.
- `src/adas_baselines/pipeline.py`: Logic nạp adapter và hàm gộp `merge_frame_records`.
- Thang đo toạ độ: Normalized `[0, 1]` cho Lane, Pixel space `[xmin, ymin, xmax, ymax]` cho Detection, Mét (`m`) cho Metric Depth, Giây (`s`) cho TTC.
- Semantics: Giá trị vắng mặt bắt buộc phải là `None` (`null` trong JSON), cấm dùng `-1`, `inf`, hay `NaN`.

---

## 3. CÂY THƯ MỤC CHUẨN ĐỂ PHỤC DỰNG

Một bundle chuẩn mực cho một thành viên hoặc cho cả hệ thống cần có cấu trúc như sau:

```
<project_root>/
├── README.md                                    # Hướng dẫn quy chuẩn toàn dự án
├── integration_pipeline_selection_protocol.md   # Giao thức Pareto benchmark & tuyển chọn pipeline
├── configs/
│   ├── carla/
│   │   └── recorder.yaml                        # Cấu hình kịch bản thu thập CARLA
│   ├── depth/
│   │   ├── depth_anything_v2_metric.yaml        # Config Depth Anything V2
│   │   ├── evaluation.yaml                      # Config benchmark depth metrics
│   │   ├── metric3d.yaml                        # Config Metric3D
│   │   ├── ttc_methods.yaml                     # Config 4 thuật toán TTC
│   │   └── unidepth.yaml                        # Config UniDepth
│   ├── detection/
│   │   ├── augmentation_profiles.yaml           # Cấu hình data augmentation
│   │   ├── confirmation.yaml                    # Config giai đoạn confirmation (100 epochs)
│   │   └── screening.yaml                       # Config giai đoạn screening (50 epochs)
│   └── lane/
│       ├── clrnet.yaml                          # Config CLRNet
│       ├── laneatt.yaml                         # Config LaneATT
│       ├── resa.yaml                            # Config RESA
│       └── ufld.yaml                            # Config UFLD-R18
├── envs/
│   ├── README.md                                # Hướng dẫn tạo môi trường Conda
│   ├── carla-windows.yml                        # Môi trường CARLA simulator
│   ├── depth.yml                                # Môi trường Metric Depth & TTC
│   ├── detection.yml                            # Môi trường YOLOv10 & ByteTrack
│   └── lane.yml                                 # Môi trường CULane baselines
├── notebooks/
│   ├── 00_contract_demo.ipynb                   # Demo xác thực Contract v1 và pipeline
│   ├── 01_lane_baselines.ipynb                  # Notebook khảo sát lane
│   ├── 02_detection_baselines.ipynb             # Notebook khảo sát detector
│   └── 03_depth_ttc_baselines.ipynb             # Notebook khảo sát depth & TTC
├── pyproject.toml                               # Cấu hình package editable `adas_baselines`
├── scripts/
│   ├── verify.ps1                               # Script kiểm thử trên Windows PowerShell
│   └── verify.sh                                # Script kiểm thử trên Linux/WSL2
├── src/
│   └── adas_baselines/
│       ├── __init__.py
│       ├── adapters.py                          # Lớp trừu tượng BaseAdapter
│       ├── artifacts.py                         # Trình xuất file JSONL, CSV, summary
│       ├── cli.py                               # Giao diện dòng lệnh CLI
│       ├── contracts.py                         # [TRỌNG YẾU] Định nghĩa Contract v1 Data Schema
│       ├── manifests.py                         # Xử lý hash SHA-256 và run manifest
│       ├── metrics.py                           # Tính toán FPS, latency, peak VRAM
│       ├── notebook_smoke.py                    # Trình chạy smoke test các notebook
│       ├── pipeline.py                          # Bộ điều phối IntegratedPipeline
│       ├── depth/
│       │   ├── __init__.py
│       │   ├── carla.py                         # Xử lý depth từ CARLA simulator
│       │   ├── external.py                      # Wrapper nạp checkpoint depth
│       │   ├── kitti.py                         # Xử lý dataset KITTI Depth
│       │   ├── metrics.py                       # AbsRel, SqRel, RMSE, delta1..3
│       │   └── ttc.py                           # 4 thuật toán tính TTC & va chạm
│       ├── detection/
│       │   ├── __init__.py
│       │   ├── bdd100k.py                       # Converter & Loader dataset BDD100K
│       │   ├── config.py                        # Quản lý cấu hình detection fairness
│       │   └── external.py                      # Wrapper YOLOv10 & ByteTrack
│       └── lane/
│           ├── __init__.py
│           ├── canny_hough.py                   # Classical sanity baseline
│           ├── culane.py                        # Dataset loader & scenario evaluator CULane
│           └── external.py                      # Wrapper UFLD, LaneATT, RESA, CLRNet
└── tests/
    ├── test_adapters.py
    ├── test_artifacts.py
    ├── test_contracts.py                        # Unit tests nghiêm ngặt cho schema dữ liệu
    ├── test_manifests_cli.py
    ├── test_notebook_smoke.py
    ├── test_pipeline.py
    ├── depth/
    │   ├── test_external_kitti_carla.py
    │   ├── test_metrics.py
    │   └── test_ttc.py
    ├── detection/
    │   ├── test_bdd100k_converter.py
    │   ├── test_config.py
    │   ├── test_detection_notebook.py
    │   ├── test_environment.py
    │   └── test_external_adapters.py
    └── lane/
        ├── test_canny_hough.py
        ├── test_culane.py
        ├── test_external.py
        └── test_notebook_env.py
```

---

## 4. CHI TIẾT CÁC COMPONENT CHUYÊN SÂU & PROTOCOL

### 4.1. Nhánh Detection & Tracking (Phân công Triết)
- **Mục tiêu**: Đánh giá trade-off tốc độ / độ chính xác giữa YOLOv10n, YOLOv10s, YOLOv10m và độ ổn định bám vết của ByteTrack.
- **Dataset**: BDD100K (10 classes: car, bus, truck, person, bike, motor, rider, train, traffic light, traffic sign) + KITTI Tracking.
- **Protocol thực nghiệm**:
  - *Pha Smoke*: 1 batch kiểm tra tính tương thích VRAM và schema.
  - *Pha Screening*: Train 50 epochs trên BDD100K resolution 640x640, patience 10, seed 17.
  - *Pha Confirmation*: Chọn 2 mô hình tốt nhất train 100 epochs, seeds 17/29/43.
  - *Pha Tracking*: Bắt cặp detector chiến thắng với ByteTrack; đánh giá HOTA, IDF1, MOTA và số lần ID Switch.

### 4.2. Nhánh Lane Detection & Integration (Phân công Quân)
- **Mục tiêu**: Tái lập và so sánh 5 baseline phát hiện làn đường trên tập CULane (9 kịch bản khó: normal, crowded, night, no line, shadow, arrow, dazzle light, curve, crossroad).
- **Mô hình**:
  1. `Canny-ROI-Hough`: Classical baseline (không train, chỉ tinh chỉnh ngưỡng trên tập val).
  2. `UFLD-R18`: Reference lane model.
  3. `LaneATT`: Anchor-based detector.
  4. `RESA`: Spatial feature recurrent aggregator.
  5. `CLRNet`: Cross-layer refinement network.
- **Nhiệm vụ tích hợp**: Điều phối hợp đồng dữ liệu chung, đảm bảo cả 3 bundle replay được đồng thời trên `Integration manifest`.

### 4.3. Nhánh Metric Depth & TTC (Phân công Khang)
- **Mục tiêu**: Chứng minh depth model có metric AbsRel tốt nhất chưa chắc đã ước tính TTC chuẩn nhất; đánh giá sự lan truyền sai số từ depth sang cảnh báo rủi ro.
- **Mô hình Depth (Zero-shot / Pretrained Metric)**:
  1. `Depth Anything V2 Metric Small` (Reference baseline).
  2. `Metric3D`.
  3. `UniDepth`.
- **4 Thuật toán ước tính TTC (`src/adas_baselines/depth/ttc.py`)**:
  1. `finite_difference`: Vận tốc tương đối lấy từ vi phân 2 frame cuối $v = \frac{z_t - z_{t-1}}{\Delta t}$; $TTC = -\frac{z}{v}$.
  2. `linear_regression`: Hồi quy tuyến tính khoảng cách theo thời gian trong một cửa sổ trượt (window).
  3. `theil_sen`: Ước lượng độ dốc trung vị giữa mọi cặp điểm trong cửa sổ (loại bỏ nhiễu ngoại lai).
  4. `kalman_constant_velocity`: Lọc Kalman 1D với trạng thái $[z, v]^T$ theo mô hình vận tốc không đổi.
- **Ma trận thực nghiệm**: 3 Depth models × 4 TTC algorithms = 12 tổ hợp. Đánh giá trên KITTI Depth/Tracking và kịch bản va chạm CCD.

---

## 5. HỢP ĐỒNG GIAO TIẾP DỮ LIỆU CỐT LÕI (CORE CONTRACT SPEC)

Bất kỳ Agent nào khi phục dựng lại hệ thống đều phải tạo file `src/adas_baselines/contracts.py` thỏa mãn đúng cấu trúc sau:

```python
from dataclasses import dataclass
from typing import Tuple, Optional, Any

CONTRACT_VERSION = "1.0"

@dataclass(frozen=True)
class Timing:
    preprocess_ms: float
    inference_ms: float
    postprocess_ms: float
    total_ms: float
    fps: Optional[float] = None
    peak_vram_mb: Optional[float] = None

@dataclass(frozen=True)
class LanePolyline:
    points: Tuple[Tuple[float, float], ...]  # Normalized coordinates in [0.0, 1.0]
    confidence: float
    role: str = "other"                     # "left", "right", "other"

@dataclass(frozen=True)
class LaneEstimate:
    left: Optional[LanePolyline]
    right: Optional[LanePolyline]
    lanes: Tuple[LanePolyline, ...]

@dataclass(frozen=True)
class DetectionBox:
    xmin: float  # Pixel coordinate
    ymin: float  # Pixel coordinate
    xmax: float  # Pixel coordinate
    ymax: float  # Pixel coordinate
    confidence: float
    class_id: Optional[int] = None
    label: Optional[str] = None
    track_id: Optional[int] = None

@dataclass(frozen=True)
class DepthEstimate:
    path: Optional[str]                     # Relative path to .npz or .png map
    units: str = "meters"                   # "meters" or "relative"
    min_depth: Optional[float] = None
    max_depth: Optional[float] = None
    mean_depth: Optional[float] = None
    valid_ratio: Optional[float] = None

@dataclass(frozen=True)
class RiskAssessment:
    tracked_object_risks: Tuple[Any, ...]   # List of per-track TTC, distance, risk_level
    min_ttc_seconds: Optional[float] = None # None when no approaching objects
    overall_risk_level: str = "safe"        # "safe", "caution", "critical"

@dataclass(frozen=True)
class FrameRecord:
    frame_id: str
    timestamp_seconds: float
    lanes: Optional[LaneEstimate]
    detections: Tuple[DetectionBox, ...]
    depth: Optional[DepthEstimate]
    risk: Optional[RiskAssessment]
    timing: Timing
```

---

## 6. QUY TRÌNH PHỤC DỰNG TỪNG BƯỚC CHO AGENT KHÁC (ACTIONABLE PLAYBOOK)

Khi tiếp nhận tài liệu này ở một project mới, Agent thực hiện theo 6 bước tuần tự:

### Bước 1: Tạo khung thư mục và Virtual Environment
```bash
# Tạo cấu trúc thư mục
mkdir -p src/adas_baselines/{depth,detection,lane} configs/{carla,depth,detection,lane} envs notebooks scripts tests/{depth,detection,lane} artifacts

# Cài đặt môi trường phù hợp (ví dụ lane hoặc detection)
conda env create -f envs/lane.yml
conda activate adas-lane-baselines
```

### Bước 2: Thiết lập Package dưới dạng Editable
Tại thư mục gốc, tạo file `pyproject.toml`:
```toml
[build-system]
requires = ["setuptools>=61.0"]
build-backend = "setuptools.build_meta"

[project]
name = "adas-baselines"
version = "0.1.0"
description = "Deterministic baselines for lane, detection/tracking, and metric depth/TTC"
readme = "README.md"
requires-python = ">=3.10"
dependencies = [
    "numpy",
    "scipy",
    "pyyaml",
    "pytest",
]

[tool.setuptools.packages.find]
where = ["src"]
```
Sau đó chạy:
```bash
pip install -e .
```

### Bước 3: Cấu hình biến môi trường dữ liệu `ADAS_DATA_ROOT`
Mã nguồn không chứa video/image payload nặng. Cần chỉ định thư mục data:
- **Windows PowerShell**: `$env:ADAS_DATA_ROOT = "D:\data\ADAS"`
- **Linux / WSL2**: `export ADAS_DATA_ROOT="/data/ADAS"`

### Bước 4: Tái hiện Data Contracts và Adapters
Tạo `src/adas_baselines/contracts.py` và `src/adas_baselines/pipeline.py` theo đúng đặc tả Mục 5. Đảm bảo mọi adapter của model (YOLO, UFLD, Depth Anything) đều kế thừa từ `BaseAdapter` và trả về `FrameRecord`.

### Bước 5: Chạy kiểm thử tự động (Verification Suite)
Thực thi kiểm tra tính toàn vẹn:
```powershell
# Trên Windows
.\scripts\verify.ps1

# Hoặc trên Linux/WSL2
bash scripts/verify.sh
```
Lệnh này tự động kiểm tra:
1. `python -m pytest -q`: Chạy toàn bộ unit tests cho contract, adapter, pipeline merge.
2. `python -m compileall -q src`: Đảm bảo toàn bộ syntax Python hợp lệ.
3. Validate toàn bộ file cấu hình JSON, YAML và Notebook.
4. Chạy smoke test nạp và thực thi các notebook (`00_contract_demo.ipynb`).

---

## 7. ĐỊNH NGHĨA HOÀN THÀNH (DEFINITION OF DONE)
Dự án được phục dựng thành công khi và chỉ khi:
1. Môi trường cài đặt tự động không xung đột thư viện.
2. `verify.ps1` (hoặc `verify.sh`) chạy qua 100% không phát sinh lỗi.
3. Tái lập được kết quả suy luận của **Reference Stack**: `UFLD-R18` + `YOLOv10s` + `ByteTrack` + `Depth Anything V2 Metric Small` + `Robust Temporal TTC`.
4. Xuất được file JSONL chuẩn `contract v1` với đầy đủ trường dữ liệu, timing và không có trường nào mang giá trị `-1`, `inf` hay `NaN`.
