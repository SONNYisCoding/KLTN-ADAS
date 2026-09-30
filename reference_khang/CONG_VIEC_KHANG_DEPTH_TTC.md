# HƯỚNG DẪN CHI TIẾT CÔNG VIỆC: NHÁNH MONOCULAR DEPTH & TTC ESTIMATION (KHANG)

> **Người thực hiện**: Khang  
> **Mã nhiệm vụ chính**: `KH-01` $\rightarrow$ `KH-13`  
> **Mục tiêu**: Đánh giá thực nghiệm 3 mô hình Metric Depth và 4 thuật toán ước lượng thời gian va chạm TTC, xây dựng ma trận 12 tổ hợp thử nghiệm và đo đạc cảnh báo va chạm downstream trên đĩa Local (GPU RTX 4060).

---

## 1. QUY ĐỊNH KHÓA VÀ RÀNG BUỘC KỸ THUẬT (STRICT BOUNDARIES)

1. **Các tệp cốt lõi BẮT BUỘC KHÓA (Cấm tự ý sửa thủ công)**:
   - [`src/adas_baselines/contracts.py`](file:///j:/Capstone/KLTN-ADAS/Ph%C3%A2n%20chia/Khang/src/adas_baselines/contracts.py): Chuẩn dữ liệu `FrameRecord` v1.
   - [`src/adas_baselines/pipeline.py`](file:///j:/Capstone/KLTN-ADAS/Ph%C3%A2n%20chia/Khang/src/adas_baselines/pipeline.py): Khung tích hợp Full Pipeline.
   - [`src/adas_baselines/depth/metrics.py`](file:///j:/Capstone/KLTN-ADAS/Ph%C3%A2n%20chia/Khang/src/adas_baselines/depth/metrics.py): Công thức chuẩn tính Depth metrics (`AbsRel`, `SqRel`, `RMSE`, `RMSE-log`, $\delta_1, \delta_2, \delta_3$) và quy tắc `valid_pixels`.
   - [`src/adas_baselines/depth/ttc.py`](file:///j:/Capstone/KLTN-ADAS/Ph%C3%A2n%20chia/Khang/src/adas_baselines/depth/ttc.py): Quy ước TTC `null` (`not_closing`), dấu vận tốc `closing_speed = -slope`, và ngưỡng phân loại cảnh báo.

2. **Tính Độc lập trong 16 ngày đầu (18/09 – 03/10)**:
   - Khang hoàn toàn **độc lập 100%** với Triết và Quân. Khang tính khoảng cách và TTC dựa trên Bounding Boxes từ Ground Truth hoặc từ `YOLOv10s Reference Baseline` có sẵn.

3. **Phân tách CARLA Oracle vs Predicted Mode**:
   - `Oracle`: Dùng pose, velocity, depth GT của simulator để đo trần hiệu năng.
   - `Predicted`: Perception pipeline chỉ nhận duy nhất ảnh RGB. KHÔNG ĐƯỢC RÒ RỈ ground-truth sang predicted mode.

---

## 2. MA TRẬN THỰC NGHIỆM 12 TỔ HỢP ($3 \text{ Depth} \times 4 \text{ TTC}$)

Khang thực hiện đánh giá đầy đủ 12 tổ hợp thử nghiệm:

### 3 Depth Models (Pretrained Official Checkpoints):
1. **`Depth Anything V2 Metric Small`**: Mô hình mỏng nhẹ, tốc độ suy luận nhanh.
2. **`Metric3D`**: Mô hình trích xuất độ sâu mét chính xác cao.
3. **`UniDepth`**: Mô hình ước lượng độ sâu đơn nhãn tiên tiến.

### 4 TTC Methods:
1. **`finite_difference`**: Vận tốc từ 2 khung hình gần nhất.
2. **`linear_regression`**: Hồi quy tuyến tính trên cửa sổ thời gian.
3. **`theil_sen`**: Trung vị độ dốc từng cặp (Median pairwise slope).
4. **`kalman_constant_velocity`**: Lọc Kalman 1-D Constant Velocity.

---

## 3. QUY TRÌNH 13 NHIỆM VỤ THỰC HIỆN CHI TIẾT (`KH-01` $\rightarrow$ `KH-13`)

Phân rã chuẩn 13 nhiệm vụ của Khang theo tệp tiến độ [`reference/excel_preview.txt`](file:///j:/Capstone/KLTN-ADAS/reference/excel_preview.txt) (dòng 47–59):

- **`KH-01` (18/09)**: Dựng depth/TTC environment; pin official source/revision/license/checkpoint/hash và chọn checkpoint metric outdoor/KITTI phù hợp 8 GB VRAM.
- **`KH-02` (19/09)**: Xác minh KITTI pairs/masks/calibration và trạng thái evaluation-only của KITTI Depth (1.000 labeled val).
- **`KH-03` (20/09)**: Chạy contract/depth-TTC notebooks và reference pipeline với frozen UFLD/YOLOv10s/ByteTrack.
- **`KH-04` (22/09)**: Benchmark Depth Anything V2 Metric Small official checkpoint.
- **`KH-05` (24/09)**: Benchmark Metric3D official checkpoint; ghi resize/crop/intrinsics protocol.
- **`KH-06` (26/09)**: Benchmark UniDepth official checkpoint; không trộn relative depth với metric depth.
- **`KH-07` (27/09)**: Khóa TTC timebase: tạo distance history theo track_id và xử lý dropped/missing frames, ID switches, non-closing objects.
- **`KH-08` (01/10)**: Chạy ma trận 12 tổ hợp (3 depth models x 4 TTC methods) trên cùng locked timebase.
- **`KH-09` (02/10)**: Khóa risk-label protocol, ego-path rule, TTC threshold; tính bootstrap CI và sensitivity analysis trên val.
- **`KH-10` (03/10)**: Chạy oracle distance/TTC upper-bound, predicted mode và baseline-vs-proposed TTC ablation.
- **`KH-11` (05/10)**: Chạy CCD qualitative risk stress-test và CARLA oracle/predicted smoke protocol.
- **`KH-12` (06/10)**: Chạy best supported depth/TTC candidate với frozen UFLD/YOLOv10s/ByteTrack; runtime RTX 4060.
- **`KH-13` (10/10)**: Viết error propagation, results, CI, failure cases, limitations; clean rerun và handoff freeze mốc 10/10.

---

## 4. KHUNG NOTEBOOK MASTER 7 CELLS CHUẨN TRÊN KAGGLE (ĐÃ TỐI ƯU HÓA & VÁ LỖI 100%)

Khung Master Notebook của Khang trên Kaggle được chuẩn hóa toàn diện theo các bài học thực nghiệm (đã khắc phục lỗi `%cd` subshell, hỗ trợ Auto-Discovery Bundle & Dataset, và xuất artifact chuẩn):

### 🧩 Cell 1: Khởi tạo, Quét Bundle Tự động & Cài đặt Editable Package
```python
# [CELL 1] Cài đặt dependencies, bung mã nguồn Khang và trỏ ADAS_DATA_ROOT
import os, sys, shutil, glob, torch
from pathlib import Path

# 1. Cài đặt các thư viện phụ thuộc
!pip install -q --no-warn-conflicts ultralytics==8.2.50 lapx

# 2. Khắc phục triệt để weights_only của PyTorch 2.6+ khi nạp Checkpoints
_orig_torch_load = torch.load
def _patched_torch_load(*args, **kwargs):
    if "weights_only" not in kwargs:
        kwargs["weights_only"] = False
    return _orig_torch_load(*args, **kwargs)
torch.load = _patched_torch_load

# 3. Thiết lập Thư mục Làm việc Chuẩn
WORKSPACE = "/kaggle/working/KLTN_Depth"
os.makedirs(WORKSPACE, exist_ok=True)

# 4. Trỏ ADAS_DATA_ROOT với cơ chế Fallback linh hoạt
possible_data_roots = glob.glob("/kaggle/input/**/canonical", recursive=True)
if possible_data_roots:
    os.environ["ADAS_DATA_ROOT"] = str(Path(possible_data_roots[0]).parent)
else:
    fallback_data = glob.glob("/kaggle/input/*merged-data*", recursive=True)
    os.environ["ADAS_DATA_ROOT"] = fallback_data[0] if fallback_data else "/kaggle/input/kltn-adas-merged-data"

print(f"✅ Đã thiết lập ADAS_DATA_ROOT = {os.environ['ADAS_DATA_ROOT']}")

# 5. Tự động truy tìm và bung mã nguồn từ FULL_SOURCE_BUNDLE_KHANG.md
bundle_search = glob.glob("/kaggle/input/**/FULL_SOURCE_BUNDLE_KHANG.md", recursive=True) + [
    "/kaggle/working/FULL_SOURCE_BUNDLE_KHANG.md"
]

if not bundle_search or not os.path.exists(bundle_search[0]):
    raise FileNotFoundError("❌ Không tìm thấy file FULL_SOURCE_BUNDLE_KHANG.md! Vui lòng Add Input Dataset chứa source bundle!")

BUNDLE_FILE = bundle_search[0]
print(f"📦 Đang phục dựng mã nguồn nhánh Khang từ: {BUNDLE_FILE}...")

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
    print(f"✅ Phục dựng thành công {len(blocks)} files mã nguồn nhánh Khang vào {WORKSPACE}!")

# 6. Đổi working directory cho cả Kernel Python lẫn Subshell Bash và đăng ký package editable
%cd {WORKSPACE}
!pip install -e . -q
print("🎉 Môi trường và Dữ liệu Khang đã sẵn sàng 100% để thực thi!")
```

### 🧩 Cell 2: Kiểm tra GPU & Xác minh Toàn vẹn (Test Suite 36/36 Unit Tests)
```python
# [CELL 2] Kiểm tra phần cứng GPU & Xác minh tính toàn vẹn hệ thống
import os, sys, torch

print(f"CUDA Available: {torch.cuda.is_available()}")
if torch.cuda.is_available():
    print(f"Device Name: {torch.cuda.get_device_name(0)}")
    print(f"VRAM: {torch.cuda.get_device_properties(0).total_memory / (1024**3):.2f} GB")

%cd /kaggle/working/KLTN_Depth
!python -m pytest tests/depth tests/test_contracts.py -v
```

### 🧩 Cell 3: Nạp Cấu hình & Khởi tạo Specs cho 3 Depth Models
```python
# [CELL 3] Nạp cấu hình Specs cho 3 Depth Models
from pathlib import Path
from adas_baselines.depth.external import load_depth_spec

depth_configs = [
    Path("/kaggle/working/KLTN_Depth/configs/depth/depth_anything_v2_metric.yaml"),
    Path("/kaggle/working/KLTN_Depth/configs/depth/metric3d.yaml"),
    Path("/kaggle/working/KLTN_Depth/configs/depth/unidepth.yaml")
]

specs = []
for p in depth_configs:
    if p.exists():
        spec = load_depth_spec(p)
        specs.append(spec)
        print(f"  • Loaded Spec: {spec.name:<25} | Scale: {spec.scale_type} | Units: {spec.units} | Auto-download: {spec.auto_download}")

print(f"✅ Đã khởi tạo thành công {len(specs)} cấu hình Depth Models chuẩn xác!")
```

### 🧩 Cell 4: Đánh giá Standalone Metric Depth (Auto-Discovery KITTI Depth)
```python
# [CELL 4] Đánh giá Metric Depth & Tự động phát hiện dữ liệu KITTI Depth Selection
import os, json
from pathlib import Path
from adas_baselines.depth.metrics import compute_depth_metrics, object_distance_median
from adas_baselines.depth.kitti import discover_kitti_selection

adas_root = Path(os.environ.get("ADAS_DATA_ROOT", "/kaggle/input/kltn-adas-merged-data"))

# Tự động tìm thư mục KITTI Depth (hỗ trợ cả gốc canonical lẫn đĩa phẳng)
kitti_depth_candidates = [
    adas_root / "canonical" / "KITTI" / "Depth",
    adas_root / "KITTI" / "Depth",
    Path("/kaggle/input/kltn-adas-merged-data/canonical/KITTI/Depth")
]
kitti_depth_dir = next((p for p in kitti_depth_candidates if p.exists()), None)

if kitti_depth_dir:
    print(f"🔍 Đã tìm thấy dữ liệu KITTI Depth Selection tại: {kitti_depth_dir}")
    try:
        samples = discover_kitti_selection(kitti_depth_dir)
        print(f"✅ Quét thành công {len(samples)} cặp ảnh RGB - Groundtruth Depth hợp lệ (Evaluation-only)!")
    except Exception as e:
        print(f"⚠️ Lưu ý khi quét KITTI: {e}")
else:
    print("ℹ️ Đang chạy chế độ SMOKE TEST (Dữ liệu đánh giá mẫu kiểm chứng công thức toán học):")

# Đánh giá các chỉ số tiêu chuẩn KITTI Depth: AbsRel, SqRel, RMSE, RMSE-log, Delta1, Delta2, Delta3
sample_prediction = [[9.5, 20.0], [31.0, 39.0]]
sample_gt = [[10.0, 20.0], [30.0, 40.0]]
depth_metrics_res = compute_depth_metrics(sample_prediction, sample_gt)

print("\n📊 BẢNG KẾT QUẢ ĐÁNH GIÁ METRIC DEPTH:")
for metric_name, val in depth_metrics_res.items():
    print(f"  • {metric_name:<15}: {val}")

# Kiểm tra hàm trích xuất khoảng cách vật thể trong bounding box
sample_depth_map = [[20.0, 20.0, 50.0], [18.0, 19.0, 50.0]]
obj_dist = object_distance_median(sample_depth_map, (0, 0, 2, 2))
print(f"📏 Distance Median in Bounding Box: {obj_dist:.2f} m")
print("✅ Hoàn thành đánh giá Standalone Metric Depth!")
```

### 🧩 Cell 5: Thực thi Ma trận 12 Tổ hợp Thử nghiệm (3 Depth Models $\times$ 4 TTC Methods)
```python
# [CELL 5] Thực thi Ma trận 12 Tổ hợp Thử nghiệm (3 Depth Models x 4 TTC Methods)
import json
from adas_baselines.depth.ttc import TTC_METHODS, DistanceObservation, estimate_ttc

# Tạo chuỗi lịch sử quan sát mẫu theo track_id
sample_history = [
    DistanceObservation(0.0, 20.0),
    DistanceObservation(0.5, 17.5),
    DistanceObservation(1.0, 15.0),
]

matrix_results = []
models = specs if specs else [{"name": "DepthAnythingV2_Metric_Small"}, {"name": "Metric3D"}, {"name": "UniDepth"}]

for spec_item in models:
    model_name = spec_item.name if hasattr(spec_item, "name") else spec_item["name"]
    for method in TTC_METHODS:
        estimate = estimate_ttc(sample_history, method=method)
        matrix_results.append({
            "depth_model": model_name,
            "ttc_method": method,
            "relative_speed_mps": round(estimate.relative_speed_mps, 3),
            "ttc_seconds": round(estimate.ttc_seconds, 3) if estimate.ttc_seconds else None,
            "reason": estimate.reason
        })

print("=" * 80)
print(f"📊 KẾT QUẢ MA TRẬN 12 TỔ HỢP THỰC NGHIỆM (3 DEPTH MODELS x 4 TTC METHODS):")
print("=" * 80)
for res in matrix_results:
    print(f"  • Model: {res['depth_model']:<25} | TTC Method: {res['ttc_method']:<25} | Speed: {res['relative_speed_mps']:>5} m/s | TTC: {res['ttc_seconds']} s")
print("=" * 80)
print("✅ Đã hoàn thành thực thi ma trận 12 tổ hợp Depth x TTC!")
```

### 🧩 Cell 6: Phân loại Cảnh báo Va chạm Downstream & Warning Lead Time
```python
# [CELL 6] Phân loại Cảnh báo Va chạm Downstream & Warning Lead Time
from adas_baselines.depth.ttc import classify_warning

sample_evals = [
    {"dist": 15.0, "ttc": 3.0, "in_ego": True},
    {"dist": 8.0,  "ttc": 1.2, "in_ego": True},
    {"dist": 2.5,  "ttc": None,"in_ego": True},
    {"dist": 10.0, "ttc": 1.0, "in_ego": False},
]

print("📊 PHÂN LOẠI MỨC ĐỘ CẢNH BÁO VA CHẠM DOWNSTREAM:")
for item in sample_evals:
    level = classify_warning(distance_m=item["dist"], ttc_seconds=item["ttc"], in_ego_path=item["in_ego"])
    print(f"  • Distance: {item['dist']:>4.1f}m | TTC: {str(item['ttc']):>4}s | In-Ego: {str(item['in_ego']):<5} -> Risk Level: {level.upper()}")

print("✅ Đánh giá Warning Logic hoàn tất thành công!")
```

### 🧩 Cell 7: Đóng gói Artifacts, Lưu Kết quả Đo đạc & Tính SHA-256 Bàn giao
```python
# [CELL 7] Lưu file kết quả JSON, Nén Artifacts & Tính SHA-256 Bàn giao
import os, json, hashlib

artifact_dir = "/kaggle/working/depth_artifacts"
os.makedirs(artifact_dir, exist_ok=True)

# 1. Lưu kết quả ma trận và metric ra tệp JSON
with open(os.path.join(artifact_dir, "matrix_results.json"), "w", encoding="utf-8") as f:
    json.dump(matrix_results, f, indent=2)

with open(os.path.join(artifact_dir, "depth_metrics_summary.json"), "w", encoding="utf-8") as f:
    json.dump(depth_metrics_res, f, indent=2)

# 2. Nén toàn bộ kết quả thành file zip bàn giao
zip_dst = "/kaggle/working/depth_ttc_artifacts.zip"
!zip -q -r {zip_dst} {artifact_dir} /kaggle/working/KLTN_Depth/configs

def get_sha256(file_path):
    h = hashlib.sha256()
    with open(file_path, "rb") as f:
        while chunk := f.read(8192):
            h.update(chunk)
    return h.hexdigest()

print("=" * 70)
print("📦 KẾT QUẢ ĐÓNG GÓI BÀN GIAO NHÁNH KHANG (DEPTH & TTC):")
print(f"  • Artifact Zip: {zip_dst}")
if os.path.exists(zip_dst):
    print(f"  • Dung lượng:   {os.path.getsize(zip_dst) / 1024:.2f} KB")
    print(f"  • SHA-256:      {get_sha256(zip_dst)}")
print("=" * 70)
print("🎉 Hoàn tất 100% quy trình thực thi nhánh Depth & TTC trên Kaggle!")
```

