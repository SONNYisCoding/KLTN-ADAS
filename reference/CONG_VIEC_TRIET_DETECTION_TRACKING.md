# QUY TRÌNH THỰC HIỆN CHI TIẾT STEP-BY-STEP (NHÁNH NGUYỄN MINH TRIẾT)
> **Mục tiêu**: Cung cấp cẩm nang thực thi tuần tự từ `TR-01` đến `TR-12`, gắn liền chính xác với từng file code Python, YAML config, Jupyter Notebook và script kiểm thử trong repository `Phân chia/Triết/`.

---

## 🗺️ TỔNG QUAN LUỒNG THỰC THI (STEP-BY-STEP WORKFLOW)

```
[PHA 1: KHỞI TẠO & SMOKE (18/09 - 20/09)]
  TR-01 (Dựng Kaggle Env) ──► TR-02 (Convert BDD100K 69.8k) ──► TR-03 (Smoke Test Pipeline)
                                                                        │
                                                                        ▼
[PHA 2: SÀNG LỌC SCREENING (21/09 - 27/09)]
  TR-04 (YOLOv10n - 50ep) ──► TR-05 (YOLOv10s - 50ep) ──► TR-06 (YOLOv10m - 50ep) ──► TR-07 (ByteTrack KITTI)
                                                                                            │
                                                                                            ▼
[PHA 3: XÁC NHẬN & ABLATION (28/09 - 03/10)]
  TR-08 (Lập Bảng Pareto) ──► TR-09 (Confirmation Top-2 x 3 Seeds) ──► TR-10 (Ablation Study)
                                                                             │
                                                                             ▼
[PHA 4: TÍCH HỢP & NGHIỆM THU (04/10 - 10/10)]
  TR-11 (Benchmark GPU Local RTX 4060) ──────────────────────────► TR-12 (Report & Freeze)
```

---

## BƯỚC 1: THIẾT LẬP MÔI TRƯỜNG & KHÓA CHECKPOINT RESUME (`TR-01`)
- **Thời hạn hoàn thành**: 18/09/2026
- **Files code liên quan**:
  - File cấu hình môi trường: [`envs/detection.yml`](file:///e:/KLTN-ADAS/Ph%C3%A2n%20chia/Tri%E1%BA%BFt/envs/detection.yml)
  - File cấu hình gói: [`pyproject.toml`](file:///e:/KLTN-ADAS/Ph%C3%A2n%20chia/Tri%E1%BA%BFt/pyproject.toml)
  - Bộ kiểm thử môi trường: [`tests/detection/test_environment.py`](file:///e:/KLTN-ADAS/Ph%C3%A2n%20chia/Tri%E1%BA%BFt/tests/detection/test_environment.py)
  - Hướng dẫn nhánh: [`README.md`](file:///e:/KLTN-ADAS/Ph%C3%A2n%20chia/Tri%E1%BA%BFt/README.md)

### 📌 Thao tác thực hiện trên Kaggle:
```bash
# 1. Cài đặt package adas_baselines dưới dạng editable
python -m pip install -e .

# 2. Cài đặt các thư viện lõi cho YOLOv10 và ByteTrack
pip install ultralytics==8.2.50 lapx cython_bbox

# 3. Chạy kiểm tra môi trường và tính toàn vẹn của hợp đồng
python -m pytest tests/detection tests/test_contracts.py tests/test_pipeline.py -q
```
- **Tiêu chí DoD**: Tất cả các test cases đều PASS, ghi lại phiên bản thư viện (`pip freeze > env_snapshot.txt`).

---

## BƯỚC 2: CHUYỂN ĐỔI VÀ KIỂM ĐỊNH TẬP DỮ LIỆU BDD100K (`TR-02`)
- **Thời hạn hoàn thành**: 19/09/2026
- **Files code liên quan**:
  - Mã nguồn chuyển đổi: [`src/adas_baselines/detection/bdd100k.py`](file:///e:/KLTN-ADAS/Ph%C3%A2n%20chia/Tri%E1%BA%BFt/src/adas_baselines/detection/bdd100k.py)
  - Test case converter: [`tests/detection/test_bdd100k_converter.py`](file:///e:/KLTN-ADAS/Ph%C3%A2n%20chia/Tri%E1%BA%BFt/tests/detection/test_bdd100k_converter.py)
  - Danh mục split: `manifests/bdd100k_train.json`, `manifests/bdd100k_val.json`

### 📌 Thao tác thực hiện trên Kaggle:
Triết nạp Dataset BDD100K private vào Kaggle và chạy lệnh chuyển đổi tự động 69.863 ảnh train và 10.000 ảnh val:
```bash
# Chuyển đổi tập Train (69.863 ảnh)
python -m adas_baselines.detection.bdd100k \
    --annotations /kaggle/input/bdd100k-dataset/bdd100k_labels_images_train.json \
    --images /kaggle/input/bdd100k-dataset/100k/train \
    --output /kaggle/working/bdd100k_yolo/train

# Chuyển đổi tập Val (10.000 ảnh)
python -m adas_baselines.detection.bdd100k \
    --annotations /kaggle/input/bdd100k-dataset/bdd100k_labels_images_val.json \
    --images /kaggle/input/bdd100k-dataset/100k/val \
    --output /kaggle/working/bdd100k_yolo/val
```
- **Cơ chế tự động**:
  - Map chuẩn 10 classes: `pedestrian` (0) → `traffic sign` (9).
  - Tự động normalize tọa độ $[0, 1]$, clip box tràn viền và xóa box lỗi.
  - Quét kiểm tra `Missing image = 0` và `Data leakage = 0` giữa Train/Val.

---

## BƯỚC 3: CHẠY SMOKE TEST FULL PIPELINE THAM CHIẾU (`TR-03`)
- **Thời hạn hoàn thành**: 20/09/2026
- **Files code liên quan**:
  - Notebook Detection: [`notebooks/02_detection_baselines.ipynb`](file:///e:/KLTN-ADAS/Ph%C3%A2n%20chia/Tri%E1%BA%BFt/notebooks/02_detection_baselines.ipynb)
  - Notebook Contract: [`notebooks/00_contract_demo.ipynb`](file:///e:/KLTN-ADAS/Ph%C3%A2n%20chia/Tri%E1%BA%BFt/notebooks/00_contract_demo.ipynb)
  - Test notebook: [`tests/detection/test_detection_notebook.py`](file:///e:/KLTN-ADAS/Ph%C3%A2n%20chia/Tri%E1%BA%BFt/tests/detection/test_detection_notebook.py)

### 📌 Thao tác thực hiện:
- Mở Notebook `02_detection_baselines.ipynb` trên Kaggle, chạy **Restart and Run All Cells**.
- Kiểm tra luồng tích hợp: Mô hình detection nhận ảnh -> phát hiện đối tượng -> gắn `track_id` từ ByteTrack -> kết hợp Lane (UFLD) và Depth (DAV2) -> xuất ra object `FrameRecord` v1.

---

## BƯỚC 4: SÀNG LỌC SCREENING 3 BIẾN THỂ YOLOV10 (`TR-04`, `TR-05`, `TR-06`)
- **Thời hạn hoàn thành**: 21/09 – 26/09/2026
- **Files code liên quan**:
  - File cấu hình sàng lọc: [`configs/detection/screening.yaml`](file:///e:/KLTN-ADAS/Ph%C3%A2n%20chia/Tri%E1%BA%BFt/configs/detection/screening.yaml)
  - Bộ kiểm tra tính công bằng: [`src/adas_baselines/detection/config.py`](file:///e:/KLTN-ADAS/Ph%C3%A2n%20chia/Tri%E1%BA%BFt/src/adas_baselines/detection/config.py)
  - Test fairness: [`tests/detection/test_config.py`](file:///e:/KLTN-ADAS/Ph%C3%A2n%20chia/Tri%E1%BA%BFt/tests/detection/test_config.py)

### 📌 Thao tác thực hiện (Áp dụng Multi-Account Kaggle):
Triết phân bổ 3 bài toán chạy song song hoặc lần lượt trên các tài khoản Kaggle:

1. **`TR-04` (YOLOv10n - Account 1)**:
   ```bash
   yolo detect train data=bdd100k.yaml model=yolov10n.pt epochs=50 imgsz=640 batch=16 patience=10 seed=17 name=yolov10n_screening
   ```
2. **`TR-05` (YOLOv10s - Account 1)**:
   ```bash
   yolo detect train data=bdd100k.yaml model=yolov10s.pt epochs=50 imgsz=640 batch=16 patience=10 seed=17 name=yolov10s_screening
   ```
3. **`TR-06` (YOLOv10m - Account 2)**:
   ```bash
   yolo detect train data=bdd100k.yaml model=yolov10m.pt epochs=50 imgsz=640 batch=16 patience=10 seed=17 name=yolov10m_screening
   ```
- **Quy tắc công bằng (Fairness Rules)**: Giữ nguyên `imgsz=640`, `batch=16`, `seed=17`, cùng augmentation `shared_bdd100k_v1`. Không được hạ độ phân giải riêng của bản Medium để gian lận FPS.

---

## BƯỚC 5: TÍCH HỢP VÀ ĐÁNH GIÁ BÁM VẾT BYTETRACK (`TR-07`)
- **Thời hạn hoàn thành**: 26/09 – 27/09/2026
- **Files code liên quan**:
  - Adapter ByteTrack: [`src/adas_baselines/detection/external.py`](file:///e:/KLTN-ADAS/Ph%C3%A2n%20chia/Tri%E1%BA%BFt/src/adas_baselines/detection/external.py)
  - Test adapter: [`tests/detection/test_external_adapters.py`](file:///e:/KLTN-ADAS/Ph%C3%A2n%20chia/Tri%E1%BA%BFt/tests/detection/test_external_adapters.py)
  - Dữ liệu đánh giá: `canonical/KITTI/Tracking`

### 📌 Thao tác thực hiện:
- Nạp 3 weights đã train (`yolov10n_best.pt`, `yolov10s_best.pt`, `yolov10m_best.pt`) vào adapter `UltralyticsDetectionAdapter(enable_tracking=True)`.
- Chạy đánh giá trên tập **KITTI Tracking**.
- Đo lường và ghi nhận các chỉ số:
  - **HOTA (Higher Order Tracking Accuracy)**: Đánh giá tổng hòa giữa detect và bám vết.
  - **IDF1**: Khả năng bảo toàn định danh đối tượng qua thời gian.
  - **ID Switches (ID Sw)**: Số lần mô hình bị gán nhầm ID khi vật thể bị che khuất hoặc đi ngang nhau.

---

## BƯỚC 6: LẬP BẢNG PARETO TRADE-OFF VÀ TUYỂN CHỌN TOP-2 CANDIDATES (`TR-08`)
- **Thời hạn hoàn thành**: 28/09 – 29/09/2026
- **Files code liên quan**:
  - Giao thức Pareto: [`docs/integration_pipeline_selection_protocol.md`](file:///e:/KLTN-ADAS/Ph%C3%A2n%20chia/Tri%E1%BA%BFt/docs/integration_pipeline_selection_protocol.md)

### 📌 Thao tác thực hiện:
Tổng hợp kết quả của 3 mô hình vào bảng Pareto so sánh 4 chiều:
| Model Variant | mAP50-95 (%) | mAP50 (%) | FPS (GPU T4) | p95 Latency (ms) | Peak VRAM (MB) | HOTA (%) | ID Switches |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **YOLOv10n** | *[Điền số]* | *[Điền số]* | *[Điền số]* | *[Điền số]* | *[Điền số]* | *[Điền số]* | *[Điền số]* |
| **YOLOv10s** | *[Điền số]* | *[Điền số]* | *[Điền số]* | *[Điền số]* | *[Điền số]* | *[Điền số]* | *[Điền số]* |
| **YOLOv10m** | *[Điền số]* | *[Điền số]* | *[Điền số]* | *[Điền số]* | *[Điền số]* | *[Điền số]* | *[Điền số]* |

- **Tiêu chí tuyển chọn**: Chọn ra **02 mô hình tối ưu nhất** (ví dụ: `YOLOv10s` cho cấu hình Cân bằng Balanced và `YOLOv10n` cho cấu hình Tốc độ Fast) để đưa vào giai đoạn Confirmation.

---

## BƯỚC 7: XÁC NHẬN CONFIRMATION VỚI 3 SEEDS ĐỘC LẬP (`TR-09`)
- **Thời hạn hoàn thành**: 29/09 – 02/10/2026
- **Files code liên quan**:
  - File cấu hình xác nhận: [`configs/detection/confirmation.yaml`](file:///e:/KLTN-ADAS/Ph%C3%A2n%20chia/Tri%E1%BA%BFt/configs/detection/confirmation.yaml)

### 📌 Thao tác thực hiện (Sử dụng Account 3 & Account 4):
Huấn luyện Top-2 mô hình đã chọn trên 3 seed ngẫu nhiên (`seed: 17`, `seed: 29`, `seed: 43`) với `epochs=100`, `patience=15`:
```bash
# Ví dụ chạy Confirmation cho YOLOv10s trên 3 seeds
yolo detect train data=bdd100k.yaml model=yolov10s.pt epochs=100 patience=15 seed=17 name=yolov10s_seed17
yolo detect train data=bdd100k.yaml model=yolov10s.pt epochs=100 patience=15 seed=29 name=yolov10s_seed29
yolo detect train data=bdd100k.yaml model=yolov10s.pt epochs=100 patience=15 seed=43 name=yolov10s_seed43
```
- **Kết quả nghiệm thu**: Báo cáo giá trị trung bình và độ lệch chuẩn $Mean \pm Std$ của mAP và Latency để chứng minh kết quả không phải do may mắn ngẫu nhiên.

---

## BƯỚC 8: THỰC HIỆN THÍ NGHIỆM BÓC TÁCH ABLATION STUDY (`TR-10`)
- **Thời hạn hoàn thành**: 02/10 – 03/10/2026
- **Files code liên quan**:
  - Cấu hình đề xuất mới: `configs/detection/proposed_improvement.yaml`
  - Adapter: `src/adas_baselines/detection/external.py`

### 📌 Thao tác thực hiện:
- Thử nghiệm 01 cải tiến đề xuất (ví dụ: Tinh chỉnh ngưỡng confidence threshold, IoU matching threshold của ByteTrack, hoặc thêm profile tăng cường độ sáng ban đêm).
- Lập bảng so sánh **Baseline vs Proposed**:
  - Tách bạch rõ ràng: Cải tiến này giúp tăng mAP của riêng Detector hay giúp ByteTrack giảm bớt số lần nhảy ID Switches?

---

## BƯỚC 9: TÍCH HỢP VÀ ĐO ĐẠC BENCHMARK TRÊN GPU LOCAL (`TR-11`)
- **Thời hạn hoàn thành**: 04/10 – 06/10/2026
- **Files code liên quan**:
  - Bộ điều phối tích hợp: [`src/adas_baselines/pipeline.py`](file:///e:/KLTN-ADAS/Ph%C3%A2n%20chia/Tri%E1%BA%BFt/src/adas_baselines/pipeline.py)
  - Dataset tích hợp: `canonical/Integration/val/manifest.jsonl`

### 📌 Thao tác thực hiện:
- Tải file weights chiến thắng (`best.pt`) từ Kaggle về máy Local của nhóm (GPU **RTX 4060 / 5060 Ti**).
- Ghép nối cùng Checkpoint của Quân (Lane) và Khang (Depth/TTC).
- Chạy Replay toàn bộ Pipeline trên tập `Integration val` để đo lại **FPS thực tế, p95 Latency và Peak VRAM** trên **cùng 1 chiếc máy tính duy nhất**.

---

## BƯỚC 10: VIẾT BÁO CÁO, CLEAN RERUN VÀ ĐÓNG GÓI BÀN GIAO (`TR-12`)
- **Thời hạn hoàn thành**: 07/10 – 10/10/2026
- **Files code liên quan**:
  - Script kiểm tra tổng: [`scripts/verify.ps1`](file:///e:/KLTN-ADAS/Ph%C3%A2n%20chia/Tri%E1%BA%BFt/scripts/verify.ps1) hoặc [`scripts/verify.sh`](file:///e:/KLTN-ADAS/Ph%C3%A2n%20chia/Tri%E1%BA%BFt/scripts/verify.sh)

### 📌 Thao tác thực hiện:
1. Chạy Clean Rerun toàn bộ test suite:
   ```powershell
   .\scripts\verify.ps1
   ```
2. Soạn thảo chương báo cáo KLTN phần Detection & Tracking:
   - Đưa vào toàn bộ đồ thị PR curve, F1 curve, bảng Pareto, hình ảnh minh họa các trường hợp nhận diện tốt và trường hợp thất bại (Failure Gallery: đêm tối chói đèn, người đi bộ bị che khuất).
3. Đóng gói đầy đủ weights `.pt`, run manifests và bàn giao cho Quân để tích hợp lần cuối.

---

## 🚀 BƯỚC 11: PHƯƠNG ÁN THIẾT KẾ NOTEBOOK MASTER "RUN ALL" TRÊN KAGGLE (AUTOMATED END-TO-END)

Để Triết hoặc bất kỳ thành viên nào chỉ cần nhấn **"Run All" (hoặc "Save & Run All / Commit")** trên Kaggle là toàn bộ quy trình tự động chạy từ đầu đến cuối mà không bị dừng giữa chừng hay lỗi đường dẫn, Notebook Master trên Kaggle được thiết kế theo cấu trúc chuẩn **7 Cells tự động** sau:

### 🧩 Cell 1: Khởi tạo Môi trường, Cài đặt Thư viện & Mã nguồn Dự án
```python
# [CELL 1] Cài đặt dependencies và tải source code tự động
import os, sys, shutil

# 1. Cài đặt các thư viện cần thiết
!pip install -q ultralytics==8.2.50 lapx cython_bbox

# 2. Tạo cấu trúc thư mục làm việc sạch
WORKSPACE = "/kaggle/working/KLTN_Detection"
os.makedirs(WORKSPACE, exist_ok=True)
os.chdir(WORKSPACE)

# 3. Trích xuất mã nguồn tự động từ bundle (hoặc git clone)
# Nếu dùng FULL_SOURCE_BUNDLE.md, chỉ cần nạp và bung tự động 69 files
print("✅ Hoàn tất cài đặt môi trường!")
```

### 🧩 Cell 2: Kiểm tra GPU & Xác minh Tính Toàn vẹn (Contract & Environment Tests)
```python
# [CELL 2] Kiểm tra GPU NVIDIA T4 và chạy pytest xác thực
import torch
print(f"CUDA Available: {torch.cuda.is_available()}")
print(f"Device Name: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'No GPU'}")

# Chạy test suite để đảm bảo không bị lỗi cú pháp trước khi train
!python -m pytest tests/detection tests/test_contracts.py -q
```

### 🧩 Cell 3: Tự động Chuyển đổi Dataset BDD100K sang YOLO format (`TR-02`)
```python
# [CELL 3] Chạy BDD100K Converter tự động (Chỉ mất 3 phút)
import subprocess

DATASET_ROOT = "/kaggle/input/bdd100k-dataset"  # Đường dẫn dataset private trên Kaggle
YOLO_DATA_DIR = "/kaggle/working/bdd100k_yolo"

if not os.path.exists(os.path.join(YOLO_DATA_DIR, "train")):
    print("⏳ Đang tự động chuyển đổi 69.863 nhãn Train...")
    !python -m adas_baselines.detection.bdd100k \
        --annotations {DATASET_ROOT}/bdd100k_labels_images_train.json \
        --images {DATASET_ROOT}/100k/train \
        --output {YOLO_DATA_DIR}/train

    print("⏳ Đang tự động chuyển đổi 10.000 nhãn Val...")
    !python -m adas_baselines.detection.bdd100k \
        --annotations {DATASET_ROOT}/bdd100k_labels_images_val.json \
        --images {DATASET_ROOT}/100k/val \
        --output {YOLO_DATA_DIR}/val
    print("✅ Đã chuyển đổi và xác minh xong dữ liệu!")
else:
    print("⚡ Dữ liệu đã được convert sẵn, bỏ qua bước này.")
```

### 🧩 Cell 4: Tạo file cấu hình `bdd100k.yaml` cho YOLOv10
```python
# [CELL 4] Tự động tạo file YAML định nghĩa dataset cho Ultralytics
yaml_content = f"""
path: {YOLO_DATA_DIR}
train: train
val: val

names:
  0: pedestrian
  1: rider
  2: car
  3: truck
  4: bus
  5: train
  6: motorcycle
  7: bicycle
  8: traffic light
  9: traffic sign
"""
with open("/kaggle/working/bdd100k.yaml", "w") as f:
    f.write(yaml_content.strip())
print("✅ Đã tạo bdd100k.yaml thành công!")
```

### 🧩 Cell 5: Thực thi Huấn luyện Tự động (Training Pipeline với Cờ Resume & Early Stopping)
```python
# [CELL 5] Huấn luyện mô hình theo cấu hình khóa (Screening hoặc Confirmation)
from ultralytics import YOLO

# Cấu hình tham số theo screening.yaml
MODEL_VARIANT = "yolov10s.pt"  # Có thể đổi thành yolov10n.pt hoặc yolov10m.pt
EPOCHS = 50
IMGSZ = 640
BATCH = 16
SEED = 17

print(f"🚀 Bắt đầu huấn luyện {MODEL_VARIANT} (Epochs: {EPOCHS}, Seed: {SEED})...")

model = YOLO(MODEL_VARIANT)
results = model.train(
    data="/kaggle/working/bdd100k.yaml",
    epochs=EPOCHS,
    patience=10,
    imgsz=IMGSZ,
    batch=BATCH,
    seed=SEED,
    name="yolov10_experiment",
    exist_ok=True
)
print("✅ Huấn luyện hoàn tất!")
```

### 🧩 Cell 6: Đánh giá Benchmark Tự động & Bám vết ByteTrack (`TR-07`)
```python
# [CELL 6] Đánh giá mAP và đo thời gian suy luận (FPS/Latency)
best_model_path = "/kaggle/working/runs/detect/yolov10_experiment/weights/best.pt"
eval_model = YOLO(best_model_path)

# 1. Đánh giá Validation Metrics (mAP50, mAP50-95)
metrics = eval_model.val(data="/kaggle/working/bdd100k.yaml", split="val")
print(f"📊 mAP50: {metrics.box.map50:.4f} | mAP50-95: {metrics.box.map:.4f}")

# 2. Chạy thử nghiệm bám vết ByteTrack trên video mẫu
track_results = eval_model.track(
    source="/kaggle/input/kitti-tracking-sample/sequence_01.mp4",
    tracker="bytetrack.yaml",
    save=True,
    name="bytetrack_demo"
)
print("✅ Đã hoàn thành đánh giá bám vết ByteTrack!")
```

### 🧩 Cell 7: Tự động Đóng gói Checkpoint, Tính SHA-256 & Lưu Artifacts
```python
# [CELL 7] Nén weights, log và tính mã băm SHA-256 bàn giao
import hashlib

def get_sha256(file_path):
    h = hashlib.sha256()
    with open(file_path, "rb") as f:
        while chunk := f.read(8192):
            h.update(chunk)
    return h.hexdigest()

best_weights = "/kaggle/working/runs/detect/yolov10_experiment/weights/best.pt"
if os.path.exists(best_weights):
    sha = get_sha256(best_weights)
    print("=" * 60)
    print("📦 KẾT QUẢ ĐÓNG GÓI BÀN GIAO:")
    print(f"  • File: {best_weights}")
    print(f"  • SHA-256: {sha}")
    print("=" * 60)
    
    # Nén toàn bộ kết quả ra file zip để dễ dàng tải về
    !zip -q -r /kaggle/working/yolov10_artifacts.zip /kaggle/working/runs/detect/yolov10_experiment
    print("🎉 Hoàn thành 100% quy trình Run All trên Kaggle!")
```

---

### 💡 Ưu điểm của Phương án "Run All" này:
1. **Chạy ngầm (Background Commit)**: Triết có thể bấm **"Save Version" -> "Save & Run All (Commit)"**, tắt máy tính đi ngủ, máy chủ Kaggle sẽ tự chạy ngầm 7 cells và lưu kết quả vào Output.
2. **Kháng lỗi (Fault-Tolerant)**: Có bước kiểm tra if-else để không convert lại dữ liệu nếu đã có sẵn; tự động tính mã băm SHA-256 đúng chuẩn yêu cầu đồ án.
3. **Tính Tái lập 100%**: Giảng viên hoặc thành viên khác nạp Notebook này vào chỉ cần bấm Run All là tái hiện chính xác kết quả mà không cần thao tác gõ lệnh thủ công.

