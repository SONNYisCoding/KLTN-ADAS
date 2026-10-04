# BỘ MÃ NGUỒN ĐẦY ĐỦ VÀ HƯỚNG DẪN TỰ ĐỘNG PHỤC DỰNG 100% (FULL SOURCE BUNDLE)

> **CAM KẾT CHÍNH XÁC 100%**: Tài liệu này chứa NGUYÊN VĂN toàn bộ mã nguồn, file cấu hình, script kiểm thử và test suite của hệ sinh thái `Phân chia/`.
> Bất kỳ AI Agent hoặc kỹ sư nào ở một project/workspace mới KHÔNG CẦN PHỎNG ĐOÁN. Chỉ cần chạy script tự động ở Mục 1 để tái tạo chính xác từng file và từng dòng code.

## 1. SCRIPT TỰ ĐỘNG BUNG MÃ NGUỒN (SELF-EXTRACTOR SCRIPT)

Lưu đoạn mã Python dưới đây thành file `restore_bundle.py` tại thư mục gốc của project mới và thực thi:

```python
# restore_bundle.py
import os

def extract_all(bundle_file='FULL_SOURCE_BUNDLE.md'):
    with open(bundle_file, 'r', encoding='utf-8') as f:
        content = f.read()

    repo_marker = '==== REPOSITORY_PAYLOAD_START ===='
    content = content.split(repo_marker)[-1]

    blocks = content.split('=== START FILE: ')[1:]
    print(f'Tìm thấy {len(blocks)} files trong bundle...')

    for b in blocks:
        rel_path = b.split(' ===')[0].strip()
        raw_content = b.split('--- RAW CONTENT BEGIN ---\n')[1].split('\n--- RAW CONTENT END ---')[0]
        os.makedirs(os.path.dirname(rel_path), exist_ok=True)
        with open(rel_path, 'w', encoding='utf-8', newline='\n') as out_f:
            out_f.write(raw_content)
        print(f'  [RESTORED] {rel_path}')

    print('Phục dựng thành công 100%!')

if __name__ == '__main__':
    extract_all()
```

---

## 2. DANH MỤC VÀ NGUYÊN VĂN NỘI DUNG TỪNG FILE

==== REPOSITORY_PAYLOAD_START ====

=== START FILE: DATASET_PATHS.md ===
- **Đường dẫn**: `DATASET_PATHS.md`
- **Dung lượng**: 631 ký tự (689 bytes)
- **SHA-256**: `761d98d76bae65aa4b4ea794fbfd0a8bf61b8c744975a8f27f2c481151fb848c`

--- RAW CONTENT BEGIN ---
# Dataset paths - Triết

Data root chuẩn: `E:\Đồ án\data`. Folder bundle không chứa image/video payload.

- Windows PowerShell: `$env:ADAS_DATA_ROOT = 'E:\Đồ án\data'`.
- WSL2: `export ADAS_DATA_ROOT='/mnt/e/Đồ án/data'`.
- Kaggle: `export ADAS_DATA_ROOT='/kaggle/input/<private-dataset-name>'`.
- Dataset được giao: `canonical/BDD100K`, `canonical/KITTI/Tracking`, `canonical/Integration`.
- Manifest copy dành cho thành viên: `E:\Đồ án\data\members\Triết\manifests`.

Đọc `E:\Đồ án\data\README.md` và README dataset trước khi chạy BDD100K và KITTI Tracking. Không resplit, sửa annotation, đổi class order hoặc dùng test để tune.

--- RAW CONTENT END ---

---

=== START FILE: README.md ===
- **Đường dẫn**: `README.md`
- **Dung lượng**: 4798 ký tự (5170 bytes)
- **SHA-256**: `5ee5703f0e7a40a96e80663cda412f2ce61e19803138b537239105d33d042eaf`

--- RAW CONTENT BEGIN ---
# Phân công Triết - Full pipeline, chuyên sâu Detection/Tracking

> **Bắt đầu tại đây.** Triết chạy toàn bộ pipeline nhưng chỉ train/tuning YOLOv10 và ByteTrack. Lane, depth và TTC dùng frozen reference stack.

## 1. Thành quả cuối cần bàn giao

Một pipeline nhận video/image và xuất lane overlay, tracked objects, metric depth, TTC/risk, JSONL và demo video. Phần research trả lời: trong cùng dữ liệu và training budget, YOLOv10n/s/m tạo trade-off accuracy-runtime và tracking stability như thế nào?

Reference stack ngoài component chuyên sâu:

- Lane: UFLD-R18 frozen checkpoint.
- Depth: Depth Anything V2 Metric Small frozen checkpoint.
- TTC: robust temporal TTC frozen config.
- Detector đối chứng trung tâm: YOLOv10s; tracking: ByteTrack.

## 2. File được sửa và không được sửa

Được sửa: adapter/config experiment mới trong `detection/`, notebook cell bổ sung, training scripts và artifacts của Triết.

Không tự sửa:

- `src/adas_baselines/contracts.py`, `pipeline.py`.
- `detection/bdd100k.py`, BDD class order, split hoặc coordinate conversion.
- Fairness rules trong `detection/config.py` và baseline configs.
- Lane/depth/TTC reference implementation/config.

Muốn cải tiến phải tạo config mới, giữ baseline result và có `baseline vs proposed` ablation.

## 3. Dataset và môi trường

Đọc `DATASET_PATHS.md`. Triết dùng BDD100K, KITTI Tracking và shared Integration manifests. Dữ liệu thật nằm tại `ADAS_DATA_ROOT`, không nằm trong bundle.

```bash
export ADAS_DATA_ROOT='/kaggle/input/<private-dataset-name>'
python -m pip install -e .
python -m pytest tests/detection tests/test_contracts.py tests/test_pipeline.py -q
```

Không bật auto-download checkpoint. Mỗi Kaggle session resume từ checkpoint có SHA-256 và ghi notebook/kernel version.

## 4. Experiment matrix

| Pha | Models | Protocol |
|---|---|---|
| Smoke | YOLOv10n/s/m | Một batch, kiểm tra schema và VRAM |
| Screening | YOLOv10n/s/m | BDD100K, 640x640, max 50 epochs, patience 10, seed 17 |
| Confirmation | Hai ứng viên tốt nhất | Max 100 epochs, patience 15, seeds 17/29/43 nếu quota cho phép |
| Tracking | Detector winner + ByteTrack | Giữ detector output/threshold cố định trước khi tuning tracker |
| Full pipeline | Stack hoàn chỉnh | Shared Integration manifest, frozen lane/depth/TTC |

Detector báo riêng trước tracking: mAP50-95, mAP50, per-class precision/recall, FPS, p95 latency và VRAM. Tracking báo HOTA/IDF1/MOTA khi có GT và phân tích ID switches/trajectory stability.

## 5. Paper-based evidence

| Thành phần | Primary source | Official implementation | Revision/checkpoint | Reproduced result |
|---|---|---|---|---|
| YOLOv10 | https://arxiv.org/abs/2405.14458 | https://github.com/THU-MIG/yolov10 | Điền commit + SHA-256 trước run | Điền sau benchmark |
| ByteTrack | https://doi.org/10.1007/978-3-031-20047-2_1 | https://github.com/ifzhang/ByteTrack | Điền commit/config | Điền sau benchmark |
| BDD100K | https://doi.org/10.1109/CVPR42600.2020.00263 | Official dataset tools | Manifest hash | N/A |

Không lấy bảng benchmark từ blog làm claimed result. Claimed result phải đối chiếu paper theo đúng model/dataset/protocol.

## 6. Workflow

1. Chạy contract notebook và `scripts/verify.*`.
2. Kiểm tra BDD converter, 69.863 labeled train records và không leakage.
3. Chạy smoke cho YOLOv10n/s/m.
4. Screening ba model với config khóa.
5. Confirmation và báo mean/std khi đủ quota.
6. Gắn ByteTrack sau khi khóa detector comparison.
7. Chạy full pipeline replay, xuất visualization và artifacts.
8. Viết methodology, result table, ablation, failure cases và limitations.

## 7. Definition of Done

- Ba YOLOv10 variants có reproducible config/command và detector metrics.
- ByteTrack output có `track_id`, metric tách khỏi detector-only result.
- Có checkpoint/link/hash, TensorBoard, raw evaluator output và failure gallery.
- Full pipeline chạy bằng frozen lane/depth/TTC, xuất JSONL/video đúng contract.
- Runtime cuối được đo lại trên RTX 4060 laptop.
- Người khác có thể làm theo README từ environment sạch.

Artifacts đặt tại `artifacts/detection/<model>/<run_id>/`. Nếu quota không đủ ba-seed confirmation, ghi rõ `compute-limited`; không tạo hoặc nội suy số liệu thiếu.

## 8. Lỗi thường gặp

- Dùng test để tune, đổi augmentation/batch/resolution riêng cho một model.
- Trộn mAP detector với tracking metrics.
- Checkpoint tự tải về nhưng không ghi provenance.
- Frame order sai làm ByteTrack ID switch giả.
- Chỉ báo model inference FPS, bỏ qua preprocessing/postprocessing.

## 9. Timeline cá nhân

Mốc freeze bắt buộc: **10/10/2026**.

- 15-20/09: environment, data checks, smoke và full reference pipeline.
- 21-27/09: screening YOLOv10n/s/m.
- 28/09-03/10: confirmation + ByteTrack ablation.
- 04-06/10: integration replay và runtime.
- 07-10/10: report, clean rerun và handoff.



--- RAW CONTENT END ---

---

=== START FILE: configs/carla/recorder.yaml ===
- **Đường dẫn**: `configs/carla/recorder.yaml`
- **Dung lượng**: 299 ký tự (299 bytes)
- **SHA-256**: `14b54e2847d18bb227a11edd148e9c45d0c0bfe8db6064c0d69361e953263e7e`

--- RAW CONTENT BEGIN ---
{
  "mode": "predicted",
  "sensors": ["rgb", "depth", "collision"],
  "record_ground_truth_separately": true,
  "output": {
    "frames": "artifacts/carla/frames.jsonl",
    "oracle": "artifacts/carla/oracle.jsonl"
  },
  "scenario_fields": ["scenario_id", "seed", "town", "weather", "route_id"]
}

--- RAW CONTENT END ---

---

=== START FILE: configs/depth/depth_anything_v2_metric.yaml ===
- **Đường dẫn**: `configs/depth/depth_anything_v2_metric.yaml`
- **Dung lượng**: 362 ký tự (362 bytes)
- **SHA-256**: `26b60a0281a0bbc88df3c40e872dd4351862df801845fa854ea2d5f411324436`

--- RAW CONTENT BEGIN ---
{
  "name": "depth_anything_v2_metric",
  "repository_url": "https://github.com/DepthAnything/Depth-Anything-V2",
  "paper_url": "https://arxiv.org/abs/2406.09414",
  "revision": "PIN_BEFORE_TRAINING",
  "checkpoint": "checkpoints/depth_anything_v2_metric_outdoor_small.pth",
  "scale_type": "metric",
  "units": "m",
  "auto_download": false,
  "command": []
}

--- RAW CONTENT END ---

---

=== START FILE: configs/depth/evaluation.yaml ===
- **Đường dẫn**: `configs/depth/evaluation.yaml`
- **Dung lượng**: 375 ký tự (375 bytes)
- **SHA-256**: `ec2b04171bc1e638077170ee5db1c32366cf70990cc331eec3e581796907dea8`

--- RAW CONTENT BEGIN ---
{
  "dataset": "kitti_depth_selection",
  "split": "val_selection_cropped",
  "min_depth_m": 0.001,
  "max_depth_m": 80.0,
  "metrics": ["mae", "abs_rel", "sq_rel", "rmse", "rmse_log", "delta1", "delta2", "delta3", "valid_ratio"],
  "runtime": {
    "warmup_runs": 1,
    "measured_runs": 5,
    "target_hardware": "RTX 4060 Laptop",
    "report_percentiles": [50, 95]
  }
}

--- RAW CONTENT END ---

---

=== START FILE: configs/depth/metric3d.yaml ===
- **Đường dẫn**: `configs/depth/metric3d.yaml`
- **Dung lượng**: 333 ký tự (333 bytes)
- **SHA-256**: `0af1acd35c042201186dad1dd918a66cca08795e3419871872c5167f1e680084`

--- RAW CONTENT BEGIN ---
{
  "name": "metric3d",
  "repository_url": "https://github.com/YvanYin/Metric3D",
  "paper_url": "https://doi.org/10.1109/ICCV51070.2023.00830",
  "revision": "PIN_BEFORE_TRAINING",
  "checkpoint": "checkpoints/metric3d-smallest-compatible.pth",
  "scale_type": "metric",
  "units": "m",
  "auto_download": false,
  "command": []
}

--- RAW CONTENT END ---

---

=== START FILE: configs/depth/ttc_methods.yaml ===
- **Đường dẫn**: `configs/depth/ttc_methods.yaml`
- **Dung lượng**: 515 ký tự (515 bytes)
- **SHA-256**: `681c6ec709bfaef164e77f840b0b93191c69d5dd560a39f6bccdb3efb029edb1`

--- RAW CONTENT BEGIN ---
{
  "protocol": "ttc_methods_v1",
  "reference_method": "linear_regression",
  "closing_epsilon_mps": 0.05,
  "methods": [
    {"name": "finite_difference", "minimum_observations": 2},
    {"name": "linear_regression", "minimum_observations": 2},
    {"name": "theil_sen", "minimum_observations": 2},
    {
      "name": "kalman_constant_velocity",
      "minimum_observations": 2,
      "process_noise": 0.05,
      "measurement_noise": 1.0
    }
  ],
  "oracle_is_upper_bound_only": true,
  "missing_ttc": null
}

--- RAW CONTENT END ---

---

=== START FILE: configs/depth/unidepth.yaml ===
- **Đường dẫn**: `configs/depth/unidepth.yaml`
- **Dung lượng**: 341 ký tự (341 bytes)
- **SHA-256**: `9b631f56242c6a1447846003c59beda42da817968612bddaf53ddc7250c5d6b0`

--- RAW CONTENT BEGIN ---
{
  "name": "unidepth",
  "repository_url": "https://github.com/lpiccinelli-eth/UniDepth",
  "paper_url": "https://doi.org/10.1109/CVPR52733.2024.00963",
  "revision": "PIN_BEFORE_TRAINING",
  "checkpoint": "checkpoints/unidepth-smallest-compatible.pth",
  "scale_type": "metric",
  "units": "m",
  "auto_download": false,
  "command": []
}

--- RAW CONTENT END ---

---

=== START FILE: configs/detection/README.md ===
- **Đường dẫn**: `configs/detection/README.md`
- **Dung lượng**: 864 ký tự (964 bytes)
- **SHA-256**: `f9e730cb5a34c31c12b44157e91501f99ccdbf04eeb5d1f3a96363143fe4ebd2`

--- RAW CONTENT BEGIN ---
# Detection experiment configs

> Baseline configs được khóa. Muốn thay hyperparameter, copy sang file experiment mới và giữ nguyên bản đối chứng.

- `screening.yaml`: YOLOv10n/s/m, tối đa 50 epochs, patience 10, seed 17.
- `confirmation.yaml`: hai ứng viên shortlist; file chuẩn giữ đủ YOLOv10n/s/m để reproducible selection, tối đa 100 epochs, patience 15, seeds 17/29/43.
- Tất cả dùng BDD100K manifests cố định, `imgsz=640`, effective batch 16 và `shared_bdd100k_v1`.
- Không bật auto-download; checkpoint phải là file local có provenance và SHA-256.
- Detector metrics được báo trước ByteTrack. Tracker tuning là experiment riêng và không được thay xếp hạng detector screening.
- Mỗi conversion dùng output directory mới; converter fail-closed nếu artifact cũ có thể gây leakage.

Các `.yaml` dùng JSON-compatible syntax để validation không phụ thuộc PyYAML.

--- RAW CONTENT END ---

---

=== START FILE: configs/detection/augmentation_profiles.yaml ===
- **Đường dẫn**: `configs/detection/augmentation_profiles.yaml`
- **Dung lượng**: 288 ký tự (288 bytes)
- **SHA-256**: `7539c81066e7d06b270a13570a68aa6759ca0975bc9b5428ac7287c7449fb49b`

--- RAW CONTENT BEGIN ---
{
  "shared_bdd100k_v1": {
    "hsv_h": 0.015,
    "hsv_s": 0.7,
    "hsv_v": 0.4,
    "degrees": 0.0,
    "translate": 0.1,
    "scale": 0.5,
    "shear": 0.0,
    "perspective": 0.0,
    "flipud": 0.0,
    "fliplr": 0.5,
    "mosaic": 1.0,
    "mixup": 0.0,
    "copy_paste": 0.0
  }
}

--- RAW CONTENT END ---

---

=== START FILE: configs/detection/confirmation.yaml ===
- **Đường dẫn**: `configs/detection/confirmation.yaml`
- **Dung lượng**: 899 ký tự (899 bytes)
- **SHA-256**: `120154b15a3954298b3f30ab760c6f3495184065ae0c54d0b3359131de4172c8`

--- RAW CONTENT BEGIN ---
{
  "phase": "confirmation",
  "dataset": {
    "name": "BDD100K",
    "train_manifest": "manifests/bdd100k_train.json",
    "validation_manifest": "manifests/bdd100k_val.json"
  },
  "training": {
    "max_epochs": 100,
    "patience": 15,
    "imgsz": 640,
    "augmentation_profile": "shared_bdd100k_v1",
    "seeds": [17, 29, 43]
  },
  "candidates": [
    {
      "plan_name": "YOLOv10n",
      "checkpoint": "yolov10n.pt",
      "auto_download": false,
      "batch": 16,
      "accumulate": 1,
      "effective_batch": 16
    },
    {
      "plan_name": "YOLOv10s",
      "checkpoint": "yolov10s.pt",
      "auto_download": false,
      "batch": 16,
      "accumulate": 1,
      "effective_batch": 16
    },
    {
      "plan_name": "YOLOv10m",
      "checkpoint": "yolov10m.pt",
      "auto_download": false,
      "batch": 16,
      "accumulate": 1,
      "effective_batch": 16
    }
  ]
}

--- RAW CONTENT END ---

---

=== START FILE: configs/detection/screening.yaml ===
- **Đường dẫn**: `configs/detection/screening.yaml`
- **Dung lượng**: 887 ký tự (887 bytes)
- **SHA-256**: `3e4ea6ce514e0adede3655419a355614fd88d4949ea29f8edf3668853f3ca997`

--- RAW CONTENT BEGIN ---
{
  "phase": "screening",
  "dataset": {
    "name": "BDD100K",
    "train_manifest": "manifests/bdd100k_train.json",
    "validation_manifest": "manifests/bdd100k_val.json"
  },
  "training": {
    "max_epochs": 50,
    "patience": 10,
    "imgsz": 640,
    "augmentation_profile": "shared_bdd100k_v1",
    "seeds": [17]
  },
  "candidates": [
    {
      "plan_name": "YOLOv10n",
      "checkpoint": "yolov10n.pt",
      "auto_download": false,
      "batch": 16,
      "accumulate": 1,
      "effective_batch": 16
    },
    {
      "plan_name": "YOLOv10s",
      "checkpoint": "yolov10s.pt",
      "auto_download": false,
      "batch": 16,
      "accumulate": 1,
      "effective_batch": 16
    },
    {
      "plan_name": "YOLOv10m",
      "checkpoint": "yolov10m.pt",
      "auto_download": false,
      "batch": 16,
      "accumulate": 1,
      "effective_batch": 16
    }
  ]
}

--- RAW CONTENT END ---

---

=== START FILE: configs/lane/clrnet.yaml ===
- **Đường dẫn**: `configs/lane/clrnet.yaml`
- **Dung lượng**: 825 ký tự (825 bytes)
- **SHA-256**: `7a721d9dda9d4a4bd491292f463ed06ca7fa6c487b5935bd7e5cf7069d81dba2`

--- RAW CONTENT BEGIN ---
{
  "name": "clrnet",
  "kind": "external_repository",
  "paper_url": "https://arxiv.org/abs/2203.10350",
  "official_repo_url": "https://github.com/Turoad/CLRNet",
  "revision": {
    "value": "TODO_PIN_VERIFIED_COMMIT",
    "status": "placeholder"
  },
  "repository_path": null,
  "checkpoint_path": null,
  "command": [],
  "readiness": {
    "status": "blocked",
    "reason": "Pin a reviewed revision and configure local repository, checkpoint, and command values."
  },
  "expected_output": {
    "format": "culane_lines",
    "coordinate_space": "pixel_xy",
    "one_file_per_frame": true,
    "row_schema": "x1 y1 x2 y2 ...",
    "path": "predictions"
  },
  "notes": "No download or upstream command is assumed. Pin a reviewed commit, set local paths, and configure the official inference command before load()."
}

--- RAW CONTENT END ---

---

=== START FILE: configs/lane/laneatt.yaml ===
- **Đường dẫn**: `configs/lane/laneatt.yaml`
- **Dung lượng**: 834 ký tự (834 bytes)
- **SHA-256**: `31b309ab2872c03746ea0bf39d63b9c85b507b6c60eaa9748eb4844e28ae5826`

--- RAW CONTENT BEGIN ---
{
  "name": "laneatt",
  "kind": "external_repository",
  "paper_url": "https://arxiv.org/abs/2009.13568",
  "official_repo_url": "https://github.com/lucastabelini/LaneATT",
  "revision": {
    "value": "TODO_PIN_VERIFIED_COMMIT",
    "status": "placeholder"
  },
  "repository_path": null,
  "checkpoint_path": null,
  "command": [],
  "readiness": {
    "status": "blocked",
    "reason": "Pin a reviewed revision and configure local repository, checkpoint, and command values."
  },
  "expected_output": {
    "format": "culane_lines",
    "coordinate_space": "pixel_xy",
    "one_file_per_frame": true,
    "row_schema": "x1 y1 x2 y2 ...",
    "path": "predictions"
  },
  "notes": "No download or upstream command is assumed. Pin a reviewed commit, set local paths, and configure the official inference command before load()."
}

--- RAW CONTENT END ---

---

=== START FILE: configs/lane/resa.yaml ===
- **Đường dẫn**: `configs/lane/resa.yaml`
- **Dung lượng**: 826 ký tự (826 bytes)
- **SHA-256**: `3f18d3252811c9ced3591f3b23d55fdd7fbb5b25dcc5e9a6a1c1ab1d1401dd36`

--- RAW CONTENT BEGIN ---
{
  "name": "resa",
  "kind": "external_repository",
  "paper_url": "https://arxiv.org/abs/2008.13719",
  "official_repo_url": "https://github.com/ZJULearning/resa",
  "revision": {
    "value": "TODO_PIN_VERIFIED_COMMIT",
    "status": "placeholder"
  },
  "repository_path": null,
  "checkpoint_path": null,
  "command": [],
  "readiness": {
    "status": "blocked",
    "reason": "Pin a reviewed revision and configure local repository, checkpoint, and command values."
  },
  "expected_output": {
    "format": "culane_lines",
    "coordinate_space": "pixel_xy",
    "one_file_per_frame": true,
    "row_schema": "x1 y1 x2 y2 ...",
    "path": "predictions"
  },
  "notes": "No download or upstream command is assumed. Pin a reviewed commit, set local paths, and configure the official inference command before load()."
}

--- RAW CONTENT END ---

---

=== START FILE: configs/lane/ufld.yaml ===
- **Đường dẫn**: `configs/lane/ufld.yaml`
- **Dung lượng**: 840 ký tự (840 bytes)
- **SHA-256**: `ead1340488ba84c8aa22bc8e32de4fd4a91aaaf205c81d139a90de93378ac136`

--- RAW CONTENT BEGIN ---
{
  "name": "ufld",
  "kind": "external_repository",
  "paper_url": "https://arxiv.org/abs/2004.11757",
  "official_repo_url": "https://github.com/cfzd/Ultra-Fast-Lane-Detection",
  "revision": {
    "value": "TODO_PIN_VERIFIED_COMMIT",
    "status": "placeholder"
  },
  "repository_path": null,
  "checkpoint_path": null,
  "command": [],
  "readiness": {
    "status": "blocked",
    "reason": "Pin a reviewed revision and configure local repository, checkpoint, and command values."
  },
  "expected_output": {
    "format": "culane_lines",
    "coordinate_space": "pixel_xy",
    "one_file_per_frame": true,
    "row_schema": "x1 y1 x2 y2 ...",
    "path": "predictions"
  },
  "notes": "No download or upstream command is assumed. Pin a reviewed commit, set local paths, and configure the official inference command before load()."
}

--- RAW CONTENT END ---

---

=== START FILE: docs/integration_pipeline_selection_protocol.md ===
- **Đường dẫn**: `docs/integration_pipeline_selection_protocol.md`
- **Dung lượng**: 8417 ký tự (9632 bytes)
- **SHA-256**: `1c8a6e9fb9b2e216459628004f0a41661e0908b556ee464a9c1e26b76a400c1e`

--- RAW CONTENT BEGIN ---
# Protocol chọn pipeline tích hợp cuối cùng

Ngày chốt: 2026-09-15

## Kết luận cốt lõi

Không được giả định rằng model có metric độc lập tốt nhất của từng track khi ghép lại sẽ tạo ra hệ thống tốt nhất. Lane F1, detection mAP và depth AbsRel chỉ dùng để sàng lọc ứng viên. Pipeline cuối phải được chọn bằng end-to-end benchmark theo mục tiêu collision warning.

Kết luận hợp lệ của đồ án là:

> Pipeline được chọn là pipeline tốt nhất trong các cấu hình đã đánh giá, trên dữ liệu, hardware, constraint và experimental protocol đã công bố.

Không tuyên bố đây là pipeline tốt nhất tuyệt đối trong mọi model hoặc mọi điều kiện.

## Vì sao standalone winner chưa chắc là system winner?

- Detector có mAP cao nhưng bounding box dao động theo thời gian có thể làm tracking, relative speed và TTC kém ổn định.
- Depth model có AbsRel tổng thể tốt nhưng sai nhiều trên vùng xe gần có thể làm giảm chất lượng cảnh báo nguy hiểm.
- Lane model có F1 cao nhưng nhận sai ego lane có thể tạo cảnh báo giả cho xe ở làn bên cạnh.
- Model chính xác hơn nhưng chậm hơn có thể làm giảm warning lead time hoặc khiến pipeline không còn real time.
- Lỗi từ lane, detection, tracking và depth có thể cộng dồn hoặc tương tác; các metric riêng lẻ cũng không cùng đơn vị để cộng trực tiếp.

UniAD mô tả chính vấn đề này: các task tuần tự được tối ưu riêng có thể gặp `accumulative errors` và `deficient task coordination`; hệ thống nên được đánh giá theo mục tiêu downstream cuối cùng.

## Quy trình sau khi ba track hoàn thành

### 1. Kiểm tra handoff

Mỗi model phải có:

- Checkpoint, config và exact command để tái lập.
- Paper, official repository, commit/tag và checkpoint provenance.
- Dataset/split manifest hash, seed, environment và hardware.
- Prediction theo shared output contract.
- Standalone metrics, latency, FPS và peak VRAM.
- Raw evaluator output và failure cases.

Không nhận model vào integration nếu output contract, units, coordinates hoặc split bị thay đổi riêng.

### 2. Benchmark và shortlist theo Pareto frontier

Standalone benchmark dùng để tạo shortlist, không trực tiếp quyết định pipeline cuối:

| Track | Metric sàng lọc chính |
|---|---|
| Lane | CULane F1, scenario F1, FPS, p95 latency, VRAM |
| Detection | mAP50-95, per-class recall, FPS, p95 latency, VRAM |
| Tracking | Track continuity, ID switches và HOTA/IDF1 khi có ground truth phù hợp |
| Depth | AbsRel, RMSE, object-region distance MAE, FPS, p95 latency, VRAM |

Mỗi track nên giữ 2-3 ứng viên đại diện:

- `Accuracy`: accuracy độc lập tốt nhất.
- `Fast`: nhanh nhất nhưng vẫn đạt ngưỡng chất lượng tối thiểu.
- `Balanced`: nằm trên accuracy-latency Pareto frontier.

Một model bị model khác vượt đồng thời về accuracy, latency và VRAM có thể bị loại, trừ khi có bằng chứng về lợi thế downstream hoặc temporal stability.

### 3. Ghép các tổ hợp trên integration validation

Toàn bộ baseline hiện tại tạo tối đa:

```text
5 lane models x 3 detectors x 3 depth models = 45 combinations
```

ByteTrack và TTC/risk logic được giữ cố định trong vòng so sánh đầu để tránh thêm biến gây nhiễu. Nếu chỉ giữ hai ứng viên mỗi track thì còn tám tổ hợp chính.

Để tiết kiệm tài nguyên, mỗi model chạy inference một lần và xuất artifact chuẩn hóa. Integration evaluator ghép lane, detection/tracking và depth prediction theo `frame_id` và timestamp, sau đó chạy TTC/risk logic offline. Cách này cho phép đánh giá nhiều tổ hợp mà không cần chạy lại neural network cho từng tổ hợp.

### 4. Định nghĩa pipeline "tốt nhất"

Pipeline không được chọn bằng tổng tùy ý của F1, mAP và AbsRel. Thứ tự ưu tiên của mục tiêu cuối là:

1. Giảm `missed-danger rate`.
2. Tăng dangerous-event recall tại mức false alarm đã khóa.
3. Tăng warning lead time.
4. Giảm TTC MAE và object-distance MAE.
5. Thỏa real-time latency và giới hạn 8 GB VRAM trên laptop RTX 4060.

Có thể biểu diễn tiêu chí lựa chọn như sau:

```text
maximize: dangerous-event recall
subject to:
  false alarms per minute <= predefined threshold
  p95 end-to-end latency <= frame-time budget
  peak VRAM <= 8 GB
```

Threshold cảnh báo và giới hạn false alarm phải được chọn trên integration validation rồi khóa trước khi chạy integration test.

### 5. Các stack bắt buộc phải báo cáo

- `Fast`: ưu tiên tốc độ.
- `Accurate`: ghép các standalone accuracy winners.
- `Balanced`: lựa chọn trên accuracy-latency Pareto frontier.
- `Proposed`: tổ hợp được chọn bằng downstream integration validation.
- `Oracle`: dùng ground truth tại một hoặc nhiều stage để đo upper bound và bottleneck.

`Accurate` và `Proposed` có thể khác nhau. Đây chính là bằng chứng rằng local optimum không nhất thiết tạo thành system optimum.

### 6. Component-swap ablation

Giữ hai component cố định và chỉ thay component còn lại:

```text
LaneATT + YOLOv10s + Depth Anything V2
CLRNet  + YOLOv10s + Depth Anything V2
```

Lặp lại cho lane, detector và depth. Báo thay đổi của downstream metrics, không chỉ metric của component. Khi đủ số sample, dùng paired bootstrap theo clip/scenario để báo 95% confidence interval.

### 7. Oracle substitution

| Thí nghiệm | Mục đích |
|---|---|
| GT lane + các component predicted còn lại | Đo headroom và ảnh hưởng của lane |
| GT boxes/tracks + các component predicted còn lại | Đo headroom của detection/tracking |
| GT metric depth + các component predicted còn lại | Đo headroom của depth |
| Toàn bộ ground truth | Upper bound của TTC/risk logic |

Nếu thay một component bằng ground truth tạo cải thiện downstream lớn nhất, component đó là bottleneck ưu tiên để cải tiến.

### 8. Đo runtime thật cho finalist

Cached predictions chỉ dùng để so sánh correctness. Khoảng 3-5 finalist phải được replay end-to-end trên RTX 4060 laptop để đo:

- End-to-end FPS.
- Preprocess, inference, postprocess và total p95 latency.
- Peak VRAM.
- GPU contention và data-transfer overhead.
- Độ ổn định trên video dài.

Không được cộng latency độc lập của từng track rồi coi đó là latency pipeline thực tế.

### 9. Khóa test set

```text
Module train/validation
        -> standalone shortlist
Integration validation
        -> compare combinations, tune TTC/risk thresholds
        -> select and freeze Fast/Accurate/Balanced/Proposed
Integration test
        -> final evaluation only
```

Không thử tất cả tổ hợp trên integration test rồi chọn winner vì như vậy test set đã trở thành validation set và kết quả bị selection bias. Split video phải theo sequence/clip, không random frame gây temporal leakage.

## Vai trò của CARLA và dashcam

- CARLA cung cấp controlled scenarios, GT depth, object pose/velocity, collision event và khả năng replay cùng seed. Đây là nguồn chính để đánh giá định lượng end-to-end TTC/risk.
- Dashcam thật dùng để kiểm tra domain generalization, qualitative failure cases và real-time demo.
- Không báo TTC accuracy định lượng trên dashcam nếu không có ground truth hoặc quy trình annotation/calibration đáng tin cậy.

## Câu trả lời ngắn trước hội đồng

> Nhóm em không giả định local optimum của từng module sẽ tạo thành global optimum. Các metric như lane F1, detection mAP và depth AbsRel chỉ dùng để shortlist model. Sau đó nhóm ghép các ứng viên, đánh giá trên cùng integration validation bằng dangerous-event recall, missed-danger rate, false alarms, TTC error, warning lead time và latency. Nhóm còn làm component-swap ablation và thay từng module bằng ground truth để đo error propagation và bottleneck. Khi đã chọn và khóa pipeline, nhóm mới chạy một lần trên integration test chưa dùng để tuning. Vì vậy, nhóm chỉ kết luận đây là pipeline tốt nhất trong các cấu hình đã đánh giá dưới cùng protocol và hardware.

## Paper và nguồn phương pháp

1. Hu et al., **Planning-Oriented Autonomous Driving (UniAD)**, CVPR 2023. Paper nêu rủi ro `accumulative errors` và `deficient task coordination` khi tối ưu các task riêng, đồng thời định hướng toàn pipeline theo downstream goal.  
   https://openaccess.thecvf.com/content/CVPR2023/html/Hu_Planning-Oriented_Autonomous_Driving_CVPR_2023_paper.html
2. Dosovitskiy et al., **CARLA: An Open Urban Driving Simulator**, CoRL 2017. Paper dùng controlled scenarios có độ khó tăng dần để đánh giá và so sánh các autonomous-driving approaches.  
   https://proceedings.mlr.press/v78/dosovitskiy17a.html
3. Luiten et al., **HOTA: A Higher Order Metric for Evaluating Multi-Object Tracking**, IJCV 2021. Dùng khi cần đánh giá đồng thời detection và temporal association của tracking.  
   https://arxiv.org/abs/2009.07736

--- RAW CONTENT END ---

---

=== START FILE: docs/output-contract-v1.md ===
- **Đường dẫn**: `docs/output-contract-v1.md`
- **Dung lượng**: 1772 ký tự (1875 bytes)
- **SHA-256**: `1b588c69fa4e76aab8c4eab95037c745a70023d413a145eacec4b64bdc02ddcc`

--- RAW CONTENT BEGIN ---
# Output contract v1

`adas_baselines.contracts` là boundary duy nhất giữa lane, detection/tracking, depth và risk. JSON dùng `null` cho giá trị không tồn tại; không dùng `-1`, `inf` hoặc `NaN`.

## Run manifest

Mỗi run bắt buộc ghi:

- Identity: `run_id`, `contract_version`, adapter, source, model name/variant và paper reference.
- Reproducibility: official git revision, seed, config SHA-256, dataset/split và split-manifest SHA-256.
- Input: image width/height và JSON-native preprocessing description.
- Runtime: hardware, environment, dependency snapshot, timezone-aware start/finish timestamps.
- Integrity: relative artifact paths và SHA-256 của từng artifact.

`ExperimentContext` chứa các experiment fields. `RunManifest.from_dict()` chấp nhận payload nested chuẩn và flat legacy input, nhưng luôn serialize thành nested `experiment`.

## Per-frame JSONL

- Lane points dùng normalized image coordinates `[0, 1]`; `LanePolyline` giữ role `left/right/other` và confidence. Hai field `left/right` được giữ để tương thích baseline cũ.
- Detection boxes dùng pixel-space `xmin, ymin, xmax, ymax`; `class_id` và `track_id` có thể `null`.
- Depth JSON chỉ giữ relative artifact path, shape, hash, `metric/relative`, units, valid ratio và optional uncertainty. Array lớn lưu bên ngoài dưới `.npz`/PNG.
- Risk giữ distance, relative speed, TTC, ego-path membership, score/level và reason codes. Object không closing có `ttc_seconds=null`.
- Timing tách preprocess, inference, postprocess, total; optional FPS và peak VRAM. Summary báo mean và p95 end-to-end latency.

## Compatibility rule

Reader phải reject unknown fields và unsupported `contract_version`. Thay đổi breaking tạo version mới; không silently reinterpret units, coordinate system hoặc null semantics.

--- RAW CONTENT END ---

---

=== START FILE: envs/README.md ===
- **Đường dẫn**: `envs/README.md`
- **Dung lượng**: 645 ký tự (710 bytes)
- **SHA-256**: `39bf85fa5799aa5510f573f442a65e69048ec4773275b6bab09783d9df74e0ed`

--- RAW CONTENT BEGIN ---
# Môi trường cho full pipeline

Mỗi bundle chứa đủ lane, detection, depth/TTC và CARLA configs/notebooks. Chỉ tạo environment cần cho công việc đang chạy; không cố gộp các official repositories cũ vào một environment duy nhất.

```bash
conda env create -f envs/lane.yml
conda env create -f envs/detection.yml
conda env create -f envs/depth.yml
```

Sau khi activate environment tương ứng:

```bash
python -m pip install -e .
```

CARLA chạy phía Windows bằng `envs/carla-windows.yml`. Các environment files không tự tải dataset, official repository hoặc checkpoint. Luôn đặt `ADAS_DATA_ROOT` và kiểm tra checkpoint local trước khi bật full run.

--- RAW CONTENT END ---

---

=== START FILE: envs/carla-windows.yml ===
- **Đường dẫn**: `envs/carla-windows.yml`
- **Dung lượng**: 139 ký tự (139 bytes)
- **SHA-256**: `63bd29cb132946eeee455605ff860f3e2b717d5ce8699796752910d65fad0356`

--- RAW CONTENT BEGIN ---
name: adas-carla
channels:
  - conda-forge
dependencies:
  - python=3.10
  - pip
  - numpy
  - pillow
  - jupyter
  - nbconvert
  - pytest

--- RAW CONTENT END ---

---

=== START FILE: envs/depth.yml ===
- **Đường dẫn**: `envs/depth.yml`
- **Dung lượng**: 228 ký tự (228 bytes)
- **SHA-256**: `9702d860f07423a1cd60d702d2dbec81a34475da1c5412215da4984f97ece6b9`

--- RAW CONTENT BEGIN ---
name: adas-depth
channels:
  - pytorch
  - nvidia
  - conda-forge
dependencies:
  - python=3.10
  - pip
  - numpy
  - pillow
  - pytorch
  - torchvision
  - pytorch-cuda=12.1
  - jupyter
  - nbconvert
  - tensorboard
  - pytest

--- RAW CONTENT END ---

---

=== START FILE: envs/detection.yml ===
- **Đường dẫn**: `envs/detection.yml`
- **Dung lượng**: 261 ký tự (261 bytes)
- **SHA-256**: `56e8b150c61b26a2f2e027c6c6728028f8986f632d26eadea192bef985975672`

--- RAW CONTENT BEGIN ---
name: adas-detection
channels:
  - pytorch
  - nvidia
  - conda-forge
dependencies:
  - python=3.10
  - numpy
  - pillow
  - pytorch
  - torchvision
  - pytorch-cuda=12.1
  - jupyter
  - nbconvert
  - tensorboard
  - pytest
  - pip
  - pip:
      - ultralytics

--- RAW CONTENT END ---

---

=== START FILE: envs/lane.yml ===
- **Đường dẫn**: `envs/lane.yml`
- **Dung lượng**: 303 ký tự (303 bytes)
- **SHA-256**: `c0c8f67592d32e581a983df9569c32b535b8f695ba60f07e5ca2e96e5f2f30ea`

--- RAW CONTENT BEGIN ---
name: adas-lane-baselines
channels:
  - pytorch
  - nvidia
  - conda-forge
dependencies:
  - python>=3.10,<3.13
  - numpy>=1.24
  - pillow
  - pytorch
  - torchvision
  - pytorch-cuda=12.1
  - pytest
  - jupyterlab
  - nbconvert
  - ipykernel
  - tensorboard
  - pip
  - pip:
      - opencv-python>=4.8

--- RAW CONTENT END ---

---

=== START FILE: external/README.md ===
- **Đường dẫn**: `external/README.md`
- **Dung lượng**: 254 ký tự (277 bytes)
- **SHA-256**: `0c0263ff1d7bd93e47a944b4c92df3551dc06bd9a8b13232ae0dbbece0ef89a4`

--- RAW CONTENT BEGIN ---
# Official repositories

Clone repository chính thức vào đây, ghi exact commit/tag, license, checkpoint SHA-256 và command đã kiểm chứng. Không dùng fork hoặc notebook bên thứ ba làm research evidence. Không commit upstream source/checkpoint vào bundle.

--- RAW CONTENT END ---

---

=== START FILE: notebooks/00_contract_demo.ipynb ===
- **Đường dẫn**: `notebooks/00_contract_demo.ipynb`
- **Dung lượng**: 9554 ký tự (9876 bytes)
- **SHA-256**: `88ba60cedae1b614ba7e364cfd0efb142175b0a1609d619286977378b872ae92`

--- RAW CONTENT BEGIN ---
{
 "cells": [
  {
   "cell_type": "markdown",
   "id": "37005e0f",
   "metadata": {},
   "source": [
    "# Output Contract v1\n",
    "\n",
    "Mỗi bundle hiện chứa đủ **full pipeline**. Notebook này giải thích boundary dùng chung để ba người thay component chuyên sâu mà vẫn so sánh và ghép được.\n",
    "\n",
    "**Quy ước:** detection dùng `xyxy` pixel; lane points chuẩn hóa `[0, 1]`; dữ liệu thiếu dùng `null`; depth map lưu artifact riêng.\n"
   ]
  },
  {
   "cell_type": "markdown",
   "id": "931405a5",
   "metadata": {},
   "source": [
    "> **QUY ƯỚC NHÓM — KHÔNG TỰ SỬA CONTRACT**\n",
    ">\n",
    "> `src/adas_baselines/contracts.py` và `pipeline.py` là boundary chung của ba track. Nếu output hiện tại chưa phù hợp, hãy báo cả nhóm thay vì sửa riêng trong folder cá nhân. Thay đổi contract chỉ hợp lệ khi được duyệt và cập nhật đồng thời cho cả ba track.\n"
   ]
  },
  {
   "cell_type": "markdown",
   "id": "e625a5b7",
   "metadata": {},
   "source": [
    "## 1. Chuẩn bị môi trường\n",
    "\n",
    "Cell này chỉ thêm `src/` vào import path cho smoke test. Khi làm việc chính thức, hãy cài package bằng `python -m pip install -e .`.\n"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": 1,
   "id": "6dedd7ff",
   "metadata": {
    "execution": {
     "iopub.execute_input": "2026-09-15T03:03:37.321672Z",
     "iopub.status.busy": "2026-09-15T03:03:37.321672Z",
     "iopub.status.idle": "2026-09-15T03:03:37.356798Z",
     "shell.execute_reply": "2026-09-15T03:03:37.356798Z"
    }
   },
   "outputs": [
    {
     "name": "stdout",
     "output_type": "stream",
     "text": [
      "====================================================================\n",
      "ADAS CONTRACT SMOKE\n",
      "Project root : E:\\Đồ án\\FA26AI71_Real-time Vision-Based Lane Detection, Object Detection, and Collision Warning System for Driver Assistance\n",
      "Data root    : E:\\Đồ án\\data\n",
      "Smoke mode   : True\n",
      "====================================================================\n"
     ]
    }
   ],
   "source": [
    "from pathlib import Path\n",
    "import os\n",
    "import sys\n",
    "\n",
    "ROOT = Path.cwd().parent if Path.cwd().name == \"notebooks\" else Path.cwd()\n",
    "sys.path.insert(0, str(ROOT / \"src\"))\n",
    "SMOKE_MODE = True\n",
    "DATA_ROOT = os.environ.get(\"ADAS_DATA_ROOT\", \"<chưa đặt; smoke mode vẫn chạy>\")\n",
    "print(\"=\" * 68)\n",
    "print(\"ADAS CONTRACT SMOKE\")\n",
    "print(f\"Project root : {ROOT}\")\n",
    "print(f\"Data root    : {DATA_ROOT}\")\n",
    "print(f\"Smoke mode   : {SMOKE_MODE}\")\n",
    "print(\"=\" * 68)\n"
   ]
  },
  {
   "cell_type": "markdown",
   "id": "3fa643bf",
   "metadata": {},
   "source": [
    "## 2. Tạo một frame hợp lệ\n",
    "\n",
    "Ví dụ cố tình nhỏ để có thể đọc toàn bộ payload. Trong experiment thật, mỗi frame có thể chứa nhiều detections nhưng schema không thay đổi.\n"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": 2,
   "id": "9f8fb272",
   "metadata": {
    "execution": {
     "iopub.execute_input": "2026-09-15T03:03:37.357802Z",
     "iopub.status.busy": "2026-09-15T03:03:37.357802Z",
     "iopub.status.idle": "2026-09-15T03:03:37.376498Z",
     "shell.execute_reply": "2026-09-15T03:03:37.376498Z"
    }
   },
   "outputs": [
    {
     "data": {
      "text/plain": [
       "{'frame_id': 'smoke-0001',\n",
       " 'timestamp_seconds': 0.0,\n",
       " 'lanes': {'left': ({'x': 0.35, 'y': 1.0}, {'x': 0.46, 'y': 0.55}),\n",
       "  'right': ({'x': 0.65, 'y': 1.0}, {'x': 0.54, 'y': 0.55}),\n",
       "  'confidence': 0.9,\n",
       "  'polylines': ({'role': 'left',\n",
       "    'points': ({'x': 0.35, 'y': 1.0}, {'x': 0.46, 'y': 0.55}),\n",
       "    'confidence': 0.9},\n",
       "   {'role': 'right',\n",
       "    'points': ({'x': 0.65, 'y': 1.0}, {'x': 0.54, 'y': 0.55}),\n",
       "    'confidence': 0.9})},\n",
       " 'detections': ({'label': 'car',\n",
       "   'confidence': 0.92,\n",
       "   'bbox': {'xmin': 220.0, 'ymin': 160.0, 'xmax': 410.0, 'ymax': 350.0},\n",
       "   'track_id': '7',\n",
       "   'class_id': None},),\n",
       " 'depth': None,\n",
       " 'risk': {'level': 'caution',\n",
       "  'score': 0.62,\n",
       "  'ttc_seconds': 2.4,\n",
       "  'distance_m': None,\n",
       "  'relative_speed_mps': None,\n",
       "  'in_ego_path': None,\n",
       "  'reason_codes': ()},\n",
       " 'timing': {'preprocess_ms': 2.0,\n",
       "  'inference_ms': 18.0,\n",
       "  'postprocess_ms': 3.0,\n",
       "  'total_ms': 23.0,\n",
       "  'fps': None,\n",
       "  'peak_vram_mb': None}}"
      ]
     },
     "execution_count": 2,
     "metadata": {},
     "output_type": "execute_result"
    }
   ],
   "source": [
    "from adas_baselines.contracts import BBox, Detection, FrameRecord, LaneEstimate, LanePoint, RiskAssessment, Timing\n",
    "\n",
    "record = FrameRecord(\n",
    "    frame_id=\"smoke-0001\",\n",
    "    timestamp_seconds=0.0,\n",
    "    lanes=LaneEstimate(\n",
    "        left=(LanePoint(0.35, 1.0), LanePoint(0.46, 0.55)),\n",
    "        right=(LanePoint(0.65, 1.0), LanePoint(0.54, 0.55)),\n",
    "        confidence=0.90,\n",
    "    ),\n",
    "    detections=(Detection(\"car\", 0.92, BBox(220, 160, 410, 350), track_id=\"7\"),),\n",
    "    risk=RiskAssessment(level=\"caution\", score=0.62, ttc_seconds=2.4),\n",
    "    timing=Timing(preprocess_ms=2.0, inference_ms=18.0, postprocess_ms=3.0),\n",
    ")\n",
    "record.to_dict()\n"
   ]
  },
  {
   "cell_type": "markdown",
   "id": "bcf445ab",
   "metadata": {},
   "source": [
    "## 3. Round-trip validation\n",
    "\n",
    "`from_dict()` kiểm tra versioned contract ở boundary. Nếu một track xuất sai kiểu dữ liệu hoặc tọa độ, integration phải fail sớm thay vì âm thầm tạo metric sai.\n"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": 3,
   "id": "e62362d1",
   "metadata": {
    "execution": {
     "iopub.execute_input": "2026-09-15T03:03:37.377595Z",
     "iopub.status.busy": "2026-09-15T03:03:37.377595Z",
     "iopub.status.idle": "2026-09-15T03:03:37.380836Z",
     "shell.execute_reply": "2026-09-15T03:03:37.380836Z"
    }
   },
   "outputs": [
    {
     "name": "stdout",
     "output_type": "stream",
     "text": [
      "Contract round-trip: OK\n",
      "{'detections': 1, 'frame_id': 'smoke-0001', 'risk': 'caution'}\n"
     ]
    }
   ],
   "source": [
    "import json\n",
    "from pprint import pprint\n",
    "\n",
    "payload = record.to_dict()\n",
    "encoded = json.dumps(payload, allow_nan=False)\n",
    "restored = FrameRecord.from_dict(json.loads(encoded))\n",
    "assert restored == record\n",
    "print(\"Contract round-trip: OK\")\n",
    "pprint({\"frame_id\": payload[\"frame_id\"], \"detections\": len(payload[\"detections\"]), \"risk\": payload[\"risk\"][\"level\"]})\n"
   ]
  },
  {
   "cell_type": "markdown",
   "id": "1f7cbaa5",
   "metadata": {},
   "source": [
    "## 4. Export artifacts\n",
    "\n",
    "Experiment thật phải lưu JSONL prediction, summary JSON và CSV. Không ghi depth array trực tiếp vào JSON; hãy lưu `.npz`/PNG và đặt path/hash trong `DepthArtifact`.\n"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": 4,
   "id": "8670aa91",
   "metadata": {
    "execution": {
     "iopub.execute_input": "2026-09-15T03:03:37.381840Z",
     "iopub.status.busy": "2026-09-15T03:03:37.381840Z",
     "iopub.status.idle": "2026-09-15T03:03:37.393434Z",
     "shell.execute_reply": "2026-09-15T03:03:37.392917Z"
    }
   },
   "outputs": [
    {
     "name": "stdout",
     "output_type": "stream",
     "text": [
      "E:\\Đồ án\\FA26AI71_Real-time Vision-Based Lane Detection, Object Detection, and Collision Warning System for Driver Assistance\\artifacts\\smoke\\frames.jsonl\n"
     ]
    }
   ],
   "source": [
    "from adas_baselines.artifacts import ArtifactWriter\n",
    "\n",
    "paths = ArtifactWriter(ROOT / \"artifacts\" / \"smoke\").write([record])\n",
    "print(paths.frames_jsonl)\n"
   ]
  },
  {
   "cell_type": "markdown",
   "id": "a3238f03",
   "metadata": {},
   "source": [
    "## 5. Failure modes cần nhớ\n",
    "\n",
    "- Không dùng `-1`, `9999` hoặc `Infinity` thay cho dữ liệu thiếu.\n",
    "- Không đổi coordinate convention giữa các track.\n",
    "- Không đưa CARLA ground truth vào `predicted` input.\n",
    "- Không so latency nếu các model dùng resolution hoặc timing scope khác nhau.\n"
   ]
  },
  {
   "cell_type": "markdown",
   "id": "578f4fcf",
   "metadata": {},
   "source": [
    "## Checklist trước khi tách nhánh\n",
    "\n",
    "1. Chốt `ExperimentContext`: model/variant, paper, official revision, seed, config hash, dataset manifest hash, preprocessing, hardware và dependency snapshot.\n",
    "2. Chạy adapter trên fixture nhỏ, ghi `frames.jsonl`, `summary.json`, `frames.csv`, rồi tạo `RunManifest` có SHA-256.\n",
    "3. Chạy `adas-baselines validate <manifest.json>`; thay đổi breaking phải tạo contract version mới.\n",
    "4. Không đưa depth array/checkpoint/dataset vào JSON hoặc Git; JSON chỉ giữ path và metadata.\n"
   ]
  }
 ],
 "metadata": {
  "kernelspec": {
   "display_name": "Python 3",
   "language": "python",
   "name": "python3"
  },
  "language_info": {
   "codemirror_mode": {
    "name": "ipython",
    "version": 3
   },
   "file_extension": ".py",
   "mimetype": "text/x-python",
   "name": "python",
   "nbconvert_exporter": "python",
   "pygments_lexer": "ipython3",
   "version": "3.12.10"
  }
 },
 "nbformat": 4,
 "nbformat_minor": 5
}

--- RAW CONTENT END ---

---

=== START FILE: notebooks/01_lane_baselines.ipynb ===
- **Đường dẫn**: `notebooks/01_lane_baselines.ipynb`
- **Dung lượng**: 8476 ký tự (8776 bytes)
- **SHA-256**: `2261306a5969ba6d128d5dfffb5be5c72ea9d7a01b396deb4c45c237a0548a76`

--- RAW CONTENT BEGIN ---
{
 "cells": [
  {
   "cell_type": "markdown",
   "id": "0cc8b3ef",
   "metadata": {},
   "source": [
    "# Full pipeline - chuyên sâu Lane Detection\n",
    "\n",
    "Bundle chứa đủ lane, detection, tracking, depth và TTC. Notebook này chỉ nghiên cứu sâu Canny-Hough, UFLD, LaneATT, RESA và CLRNet; các component khác dùng frozen reference stack. `SMOKE_MODE=True` không tải dataset/checkpoint.\n"
   ]
  },
  {
   "cell_type": "markdown",
   "id": "1fe637c4",
   "metadata": {},
   "source": [
    "> **FILE/QUY ƯỚC ĐƯỢC KHÓA**\n",
    ">\n",
    "> Không tự sửa `contracts.py`, `pipeline.py`, official CULane split names hoặc metric interpretation trong `lane/culane.py`. Có thể thêm notebook cell và tạo config experiment mới; không ghi đè config/result dùng làm baseline chung.\n"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": 1,
   "id": "50f8836f",
   "metadata": {
    "execution": {
     "iopub.execute_input": "2026-09-15T03:03:40.846811Z",
     "iopub.status.busy": "2026-09-15T03:03:40.846811Z",
     "iopub.status.idle": "2026-09-15T03:03:40.865933Z",
     "shell.execute_reply": "2026-09-15T03:03:40.865933Z"
    }
   },
   "outputs": [
    {
     "name": "stdout",
     "output_type": "stream",
     "text": [
      "{'project_root': 'E:\\\\Đồ án\\\\FA26AI71_Real-time Vision-Based Lane Detection, Object Detection, and Collision Warning System for Driver Assistance', 'data_root': 'E:\\\\Đồ án\\\\data', 'smoke_mode': True}\n"
     ]
    }
   ],
   "source": [
    "from pathlib import Path\n",
    "import os\n",
    "from adas_baselines.lane import (\n",
    "    CULANE_OFFICIAL_TEST_SPLITS, CannyRoiHoughAdapter, CULaneManifest, load_external_lane_config\n",
    ")\n",
    "\n",
    "def find_project_root(start: Path) -> Path:\n",
    "    for candidate in (start, *start.parents):\n",
    "        if (candidate / 'pyproject.toml').is_file() and (candidate / 'configs/lane').is_dir():\n",
    "            return candidate\n",
    "    raise RuntimeError('Không tìm thấy project root; hãy chạy notebook bên trong repository.')\n",
    "\n",
    "SMOKE_MODE = True\n",
    "PROJECT_ROOT = find_project_root(Path.cwd().resolve())\n",
    "print({'project_root': str(PROJECT_ROOT), 'data_root': os.environ.get('ADAS_DATA_ROOT', '<chưa đặt>'), 'smoke_mode': SMOKE_MODE})\n"
   ]
  },
  {
   "cell_type": "markdown",
   "id": "be7d1c6f",
   "metadata": {},
   "source": [
    "## Classical baseline\n",
    "\n",
    "`CannyRoiHoughAdapter` chỉ import OpenCV khi gọi `load()`. Smoke mode chỉ tạo adapter; không mở camera hoặc file."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": 2,
   "id": "f0f62553",
   "metadata": {
    "execution": {
     "iopub.execute_input": "2026-09-15T03:03:40.866941Z",
     "iopub.status.busy": "2026-09-15T03:03:40.866941Z",
     "iopub.status.idle": "2026-09-15T03:03:40.869770Z",
     "shell.execute_reply": "2026-09-15T03:03:40.869770Z"
    }
   },
   "outputs": [
    {
     "name": "stdout",
     "output_type": "stream",
     "text": [
      "canny-roi-hough\n"
     ]
    }
   ],
   "source": [
    "canny = CannyRoiHoughAdapter(roi_top=0.6)\n",
    "print(canny.name)\n",
    "# Ngoài smoke mode: with canny as model: record = model.predict(frame, frame_id='0', timestamp_seconds=0.0)"
   ]
  },
  {
   "cell_type": "markdown",
   "id": "337bf3a2",
   "metadata": {},
   "source": [
    "## External repository baselines\n",
    "\n",
    "UFLD, LaneATT, RESA và CLRNet giữ nguyên upstream code bên ngoài project. Config đi kèm **cố ý chưa ready**: `revision`, `repository_path`, `checkpoint_path`, và `command` phải được điền sau khi review. `validate_local()` chỉ kiểm tra local filesystem; adapter không clone/download và không chạy command từ xa."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": 3,
   "id": "8cf0bf50",
   "metadata": {
    "execution": {
     "iopub.execute_input": "2026-09-15T03:03:40.870773Z",
     "iopub.status.busy": "2026-09-15T03:03:40.870773Z",
     "iopub.status.idle": "2026-09-15T03:03:40.878094Z",
     "shell.execute_reply": "2026-09-15T03:03:40.878094Z"
    }
   },
   "outputs": [
    {
     "name": "stdout",
     "output_type": "stream",
     "text": [
      "ufld placeholder https://github.com/cfzd/Ultra-Fast-Lane-Detection\n"
     ]
    }
   ],
   "source": [
    "config = load_external_lane_config(PROJECT_ROOT / 'configs/lane/ufld.yaml')\n",
    "print(config.name, config.revision_status, config.official_repo_url)"
   ]
  },
  {
   "cell_type": "markdown",
   "id": "d5b60933",
   "metadata": {},
   "source": [
    "## CULane manifest và official metrics\n",
    "\n",
    "`CULaneManifest.from_official_list(...)` đọc trực tiếp official list file. Chín scenario split được khai báo trong `CULANE_OFFICIAL_TEST_SPLITS`. Precision, Recall và F-measure phải đến từ official evaluator output; `CULaneEvaluationReport` chỉ gom các giá trị đã parse và không tự tính macro/aggregate metric."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": 4,
   "id": "7fcb7209",
   "metadata": {
    "execution": {
     "iopub.execute_input": "2026-09-15T03:03:40.879098Z",
     "iopub.status.busy": "2026-09-15T03:03:40.879098Z",
     "iopub.status.idle": "2026-09-15T03:03:40.881997Z",
     "shell.execute_reply": "2026-09-15T03:03:40.881997Z"
    }
   },
   "outputs": [
    {
     "name": "stdout",
     "output_type": "stream",
     "text": [
      "Smoke mode: bỏ qua dataset I/O\n",
      "Official scenarios: normal, crowd, highlight, shadow, no_line, arrow, curve, crossroad, night\n"
     ]
    }
   ],
   "source": [
    "list_file = PROJECT_ROOT / 'Data/CULane/list/test.txt'\n",
    "if not SMOKE_MODE and list_file.exists():\n",
    "    manifest = CULaneManifest.from_official_list(list_file, dataset_root=list_file.parents[2])\n",
    "    print(f'{len(manifest)} samples')\n",
    "else:\n",
    "    print('Smoke mode: bỏ qua dataset I/O')\n",
    "print('Official scenarios:', ', '.join(CULANE_OFFICIAL_TEST_SPLITS))"
   ]
  },
  {
   "cell_type": "markdown",
   "id": "412c3772",
   "metadata": {},
   "source": [
    "## Metrics và failure modes\n",
    "\n",
    "- **Precision/Recall/F-measure** phụ thuộc official CULane evaluator, IoU threshold và lane width; luôn lưu raw evaluator output để audit.\n",
    "- **Canny-Hough** dễ hỏng khi thiếu sáng, bóng đổ, vạch cong, vạch mờ, giao lộ hoặc camera rung; heuristic confidence không thay thế benchmark metric.\n",
    "- **External models** có thể lỗi do revision/checkpoint/config mismatch, CUDA/toolchain khác upstream, hoặc output path sai contract.\n",
    "- Không so sánh latency nếu preprocessing, resolution, device và warm-up chưa được giữ giống nhau."
   ]
  },
  {
   "cell_type": "markdown",
   "id": "b993c4f0",
   "metadata": {},
   "source": [
    "## Paper references và vị trí trong pipeline\n",
    "\n",
    "- UFLD: https://doi.org/10.1007/978-3-030-58586-0_17\n",
    "- LaneATT: https://doi.org/10.1109/CVPR46437.2021.00036\n",
    "- RESA: https://doi.org/10.1609/AAAI.V35I4.16469\n",
    "- CLRNet: https://doi.org/10.1109/CVPR52688.2022.00097\n",
    "\n",
    "Lane output cung cấp `LanePolyline(role, points, confidence)` cho ego-path/risk. `left/right` vẫn tồn tại để code cũ đọc được.\n",
    "\n",
    "## Full experiment, TensorBoard và artifacts\n",
    "\n",
    "1. Giải nén CULane ngoài Git và giữ nguyên official list files.\n",
    "2. Clone official repository thủ công, review license, pin commit/checkpoint, rồi thay config `blocked` bằng command đã kiểm chứng.\n",
    "3. Screening một seed cho cả năm baseline; chỉ top hai deep model chạy ba seed.\n",
    "4. Lưu raw official evaluator output, per-scenario F1, FPS, p95 end-to-end latency, peak VRAM và TensorBoard logs dưới `artifacts/`.\n",
    "5. Export mọi frame qua shared contract; không lấy heuristic Canny confidence thay cho CULane F1.\n",
    "\n",
    "Smoke command: `python -m pytest tests/lane -q`. Full command chưa được kích hoạt cho đến khi official revision/CLI được pin, nhằm tránh chạy nhầm upstream code.\n"
   ]
  }
 ],
 "metadata": {
  "kernelspec": {
   "display_name": "Python 3",
   "language": "python",
   "name": "python3"
  },
  "language_info": {
   "codemirror_mode": {
    "name": "ipython",
    "version": 3
   },
   "file_extension": ".py",
   "mimetype": "text/x-python",
   "name": "python",
   "nbconvert_exporter": "python",
   "pygments_lexer": "ipython3",
   "version": "3.12.10"
  }
 },
 "nbformat": 4,
 "nbformat_minor": 5
}

--- RAW CONTENT END ---

---

=== START FILE: notebooks/02_detection_baselines.ipynb ===
- **Đường dẫn**: `notebooks/02_detection_baselines.ipynb`
- **Dung lượng**: 7219 ký tự (7468 bytes)
- **SHA-256**: `c98c70f49afa122c7694cb219994cd8491e9b1270a43acbbfaa2b927589c3c53`

--- RAW CONTENT BEGIN ---
{
 "cells": [
  {
   "cell_type": "markdown",
   "id": "6f5b6f5d",
   "metadata": {},
   "source": [
    "# Full pipeline - chuyên sâu Detection và ByteTrack\n",
    "\n",
    "Triết chạy đủ pipeline nhưng nghiên cứu sâu **YOLOv10n/s/m + ByteTrack**. Notebook mặc định smoke mode, không tải dữ liệu/trọng số; lane, depth và TTC dùng frozen reference stack trong full-pipeline experiments.\n"
   ]
  },
  {
   "cell_type": "markdown",
   "id": "059900e3",
   "metadata": {},
   "source": [
    "> **FILE/QUY ƯỚC ĐƯỢC KHÓA**\n",
    ">\n",
    "> Không tự sửa `contracts.py`, `pipeline.py`, BDD100K class order/converter hoặc fairness rules trong `detection/config.py`. Có thể thêm notebook cell và tạo config experiment mới; không thay input size/split/budget riêng cho một detector rồi đưa vào bảng so sánh chung.\n"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": 1,
   "id": "685892a7",
   "metadata": {
    "execution": {
     "iopub.execute_input": "2026-09-15T03:08:59.113655Z",
     "iopub.status.busy": "2026-09-15T03:08:59.113655Z",
     "iopub.status.idle": "2026-09-15T03:08:59.129461Z",
     "shell.execute_reply": "2026-09-15T03:08:59.129461Z"
    }
   },
   "outputs": [
    {
     "data": {
      "text/plain": [
       "('pedestrian',\n",
       " 'rider',\n",
       " 'car',\n",
       " 'truck',\n",
       " 'bus',\n",
       " 'train',\n",
       " 'motorcycle',\n",
       " 'bicycle',\n",
       " 'traffic light',\n",
       " 'traffic sign')"
      ]
     },
     "execution_count": 1,
     "metadata": {},
     "output_type": "execute_result"
    }
   ],
   "source": [
    "from pathlib import Path\n",
    "import sys\n",
    "\n",
    "ROOT = Path.cwd().parent if Path.cwd().name == 'notebooks' else Path.cwd()\n",
    "sys.path.insert(0, str(ROOT / 'src'))\n",
    "from adas_baselines.detection import BDD100K_CLASSES, load_detection_config\n",
    "\n",
    "SMOKE_ONLY = True\n",
    "BDD100K_CLASSES\n"
   ]
  },
  {
   "cell_type": "markdown",
   "id": "3b24d0c1",
   "metadata": {},
   "source": [
    "## Kiểm tra cấu hình\n",
    "\n",
    "Hai pha giữ `imgsz=640` và effective batch bằng nhau giữa các mô hình.\n"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": 2,
   "id": "e74d4db3",
   "metadata": {
    "execution": {
     "iopub.execute_input": "2026-09-15T03:08:59.130472Z",
     "iopub.status.busy": "2026-09-15T03:08:59.130472Z",
     "iopub.status.idle": "2026-09-15T03:08:59.134465Z",
     "shell.execute_reply": "2026-09-15T03:08:59.134465Z"
    }
   },
   "outputs": [
    {
     "data": {
      "text/plain": [
       "[('YOLOv10n', 'yolov10n.pt'),\n",
       " ('YOLOv10s', 'yolov10s.pt'),\n",
       " ('YOLOv10m', 'yolov10m.pt')]"
      ]
     },
     "execution_count": 2,
     "metadata": {},
     "output_type": "execute_result"
    }
   ],
   "source": [
    "screening = load_detection_config(ROOT / 'configs/detection/screening.yaml')\n",
    "confirmation = load_detection_config(ROOT / 'configs/detection/confirmation.yaml')\n",
    "[(c['plan_name'], c['checkpoint']) for c in screening['candidates']]\n"
   ]
  },
  {
   "cell_type": "markdown",
   "id": "4543280d",
   "metadata": {},
   "source": [
    "## Chuyển nhãn BDD100K\n",
    "\n",
    "Converter chỉ ghi nhãn YOLO, manifest và report; ảnh nguồn không bị sao chép. Bỏ qua cell này trong smoke test.\n"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": 3,
   "id": "13bba4cc",
   "metadata": {
    "execution": {
     "iopub.execute_input": "2026-09-15T03:08:59.135645Z",
     "iopub.status.busy": "2026-09-15T03:08:59.135645Z",
     "iopub.status.idle": "2026-09-15T03:08:59.137844Z",
     "shell.execute_reply": "2026-09-15T03:08:59.137844Z"
    }
   },
   "outputs": [
    {
     "name": "stdout",
     "output_type": "stream",
     "text": [
      "Smoke mode: bỏ qua BDD conversion; dùng manifests đã kiểm định trong ADAS_DATA_ROOT.\n"
     ]
    }
   ],
   "source": [
    "from adas_baselines.detection import convert_bdd100k_json\n",
    "\n",
    "if not SMOKE_ONLY:\n",
    "    result = convert_bdd100k_json(\n",
    "        ROOT / 'path/to/bdd100k_labels.json',\n",
    "        ROOT / 'path/to/bdd100k/images',\n",
    "        ROOT / 'artifacts/detection/labels',\n",
    "    )\n",
    "    print(result.report_path)\n",
    "else:\n",
    "    print('Smoke mode: bỏ qua BDD conversion; dùng manifests đã kiểm định trong ADAS_DATA_ROOT.')\n"
   ]
  },
  {
   "cell_type": "markdown",
   "id": "6257c02d",
   "metadata": {},
   "source": [
    "## Suy luận cục bộ và tracking tách biệt\n",
    "\n",
    "Trước hết xếp hạng detector bằng hai config screening/confirmation. Chỉ gắn ByteTrack sau khi đã chọn detector để tracking không làm sai lệch so sánh detector. Adapter từ chối checkpoint không tồn tại nên Ultralytics không thể tự tải trọng số; đầu ra tracking là `Detection` chuẩn hóa với `class_id` và `track_id`.\n"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": 4,
   "id": "dca85f99",
   "metadata": {
    "execution": {
     "iopub.execute_input": "2026-09-15T03:08:59.138848Z",
     "iopub.status.busy": "2026-09-15T03:08:59.138848Z",
     "iopub.status.idle": "2026-09-15T03:08:59.141899Z",
     "shell.execute_reply": "2026-09-15T03:08:59.141899Z"
    }
   },
   "outputs": [
    {
     "name": "stdout",
     "output_type": "stream",
     "text": [
      "{'reference_detector': 'yolov10s.pt', 'checkpoint_ready': False, 'smoke_only': True}\n"
     ]
    }
   ],
   "source": [
    "from adas_baselines.detection import UltralyticsByteTrackAdapter\n",
    "\n",
    "weights = ROOT / 'weights/yolov10s.pt'\n",
    "print({'reference_detector': weights.name, 'checkpoint_ready': weights.is_file(), 'smoke_only': SMOKE_ONLY})\n",
    "if not SMOKE_ONLY:\n",
    "    assert weights.is_file(), 'Chuẩn bị checkpoint cục bộ trước.'\n",
    "    with UltralyticsByteTrackAdapter(weights) as tracker:\n",
    "        print('ByteTrack đã sẵn sàng:', tracker.name)\n"
   ]
  },
  {
   "cell_type": "markdown",
   "id": "70411c0a",
   "metadata": {},
   "source": [
    "## Evidence, experiment và artifacts\n",
    "\n",
    "- YOLOv10 paper: https://arxiv.org/abs/2405.14458\n",
    "- ByteTrack paper: https://doi.org/10.1007/978-3-031-20047-2_1\n",
    "\n",
    "So sánh YOLOv10n/s/m trong cùng paper family giúp kiểm tra trade-off model scale mà không đổi kiến trúc nghiên cứu. Dùng cùng BDD100K 10 classes, `640x640`, effective batch, augmentation và split. Screening tối đa 50 epochs/patience 10; confirmation tối đa 100 epochs/patience 15/seeds 17,29,43.\n",
    "\n",
    "Báo detector mAP trước tracking; ByteTrack metrics tách riêng. Mọi run phải xuất TensorBoard, JSONL/summary/CSV, p95 end-to-end latency, peak VRAM và failure cases. Runtime cuối đo trên RTX 4060 laptop.\n"
   ]
  }
 ],
 "metadata": {
  "kernelspec": {
   "display_name": "Python 3",
   "language": "python",
   "name": "python3"
  },
  "language_info": {
   "codemirror_mode": {
    "name": "ipython",
    "version": 3
   },
   "file_extension": ".py",
   "mimetype": "text/x-python",
   "name": "python",
   "nbconvert_exporter": "python",
   "pygments_lexer": "ipython3",
   "version": "3.12.10"
  }
 },
 "nbformat": 4,
 "nbformat_minor": 5
}

--- RAW CONTENT END ---

---

=== START FILE: notebooks/03_depth_ttc_baselines.ipynb ===
- **Đường dẫn**: `notebooks/03_depth_ttc_baselines.ipynb`
- **Dung lượng**: 11732 ký tự (12101 bytes)
- **SHA-256**: `7da323d49927de5d845a0cb152ed00ea84347e44f167ed976d06883304d1c7af`

--- RAW CONTENT BEGIN ---
{
 "cells": [
  {
   "cell_type": "markdown",
   "id": "562eba3b",
   "metadata": {},
   "source": [
    "# Full pipeline - chuyên sâu Metric Depth, TTC và CARLA\n",
    "\n",
    "Khang chạy đủ pipeline nhưng nghiên cứu sâu 3 metric-depth models x 4 TTC methods. Lane, detection và tracking dùng frozen reference stack. CARLA oracle và predicted artifacts luôn tách biệt.\n"
   ]
  },
  {
   "cell_type": "markdown",
   "id": "6ee59fec",
   "metadata": {},
   "source": [
    "> **FILE/QUY ƯỚC ĐƯỢC KHÓA**\n",
    ">\n",
    "> Không tự sửa `contracts.py`, `pipeline.py`, depth metric formulas/masks, TTC null/sign convention hoặc CARLA oracle/predicted separation. Có thể thêm notebook cell và tạo config experiment mới; thay đổi protocol phải được cả nhóm duyệt.\n"
   ]
  },
  {
   "cell_type": "markdown",
   "id": "22c27302",
   "metadata": {},
   "source": [
    "## 1. Paper baselines\n",
    "\n",
    "- [Depth Anything V2](https://arxiv.org/abs/2406.09414)\n",
    "- [Metric3D](https://doi.org/10.1109/ICCV51070.2023.00830)\n",
    "- [UniDepth](https://doi.org/10.1109/CVPR52733.2024.00963)\n",
    "- [Camera-only motion TTC](https://doi.org/10.1109/TITS.2018.2819827)\n",
    "\n",
    "Notebook không tự download repository hay checkpoint. Mỗi config phải được pin revision sau khi review upstream code/license.\n"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": 1,
   "id": "f00760fb",
   "metadata": {
    "execution": {
     "iopub.execute_input": "2026-09-15T03:03:47.925103Z",
     "iopub.status.busy": "2026-09-15T03:03:47.924103Z",
     "iopub.status.idle": "2026-09-15T03:03:47.929328Z",
     "shell.execute_reply": "2026-09-15T03:03:47.929328Z"
    }
   },
   "outputs": [
    {
     "name": "stdout",
     "output_type": "stream",
     "text": [
      "{'root': 'E:\\\\Đồ án\\\\FA26AI71_Real-time Vision-Based Lane Detection, Object Detection, and Collision Warning System for Driver Assistance', 'smoke_mode': True}\n"
     ]
    }
   ],
   "source": [
    "from pathlib import Path\n",
    "import sys\n",
    "\n",
    "ROOT = Path.cwd().parent if Path.cwd().name == \"notebooks\" else Path.cwd()\n",
    "sys.path.insert(0, str(ROOT / \"src\"))\n",
    "SMOKE_MODE = True\n",
    "print({\"root\": str(ROOT), \"smoke_mode\": SMOKE_MODE})\n"
   ]
  },
  {
   "cell_type": "markdown",
   "id": "84c710a6",
   "metadata": {},
   "source": [
    "## 2. Đọc model config\n",
    "\n",
    "Các `.yaml` dùng JSON syntax để shared loader không bắt buộc cài PyYAML. Placeholder revision/checkpoint cố ý làm full run fail an toàn cho đến khi nhóm pin đúng upstream commit.\n"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": 2,
   "id": "6553e7e8",
   "metadata": {
    "execution": {
     "iopub.execute_input": "2026-09-15T03:03:47.930339Z",
     "iopub.status.busy": "2026-09-15T03:03:47.930339Z",
     "iopub.status.idle": "2026-09-15T03:03:47.965338Z",
     "shell.execute_reply": "2026-09-15T03:03:47.965338Z"
    }
   },
   "outputs": [
    {
     "data": {
      "text/plain": [
       "[('depth_anything_v2_metric', 'metric', False),\n",
       " ('metric3d', 'metric', False),\n",
       " ('unidepth', 'metric', False)]"
      ]
     },
     "execution_count": 2,
     "metadata": {},
     "output_type": "execute_result"
    }
   ],
   "source": [
    "from adas_baselines.depth.external import load_depth_spec\n",
    "\n",
    "specs = [\n",
    "    load_depth_spec(ROOT / \"configs/depth/depth_anything_v2_metric.yaml\"),\n",
    "    load_depth_spec(ROOT / \"configs/depth/metric3d.yaml\"),\n",
    "    load_depth_spec(ROOT / \"configs/depth/unidepth.yaml\"),\n",
    "]\n",
    "[(item.name, item.scale_type, item.auto_download) for item in specs]\n"
   ]
  },
  {
   "cell_type": "markdown",
   "id": "8118d1a1",
   "metadata": {},
   "source": [
    "## 3. Smoke depth metrics\n",
    "\n",
    "KITTI-style metrics chỉ tính trên pixel có ground truth và prediction hữu hạn, dương. `AbsRel` dễ diễn giải theo tỷ lệ; `RMSE` nhạy với lỗi lớn; δ metrics đo tỷ lệ prediction nằm trong ngưỡng nhân.\n"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": 3,
   "id": "4934ec81",
   "metadata": {
    "execution": {
     "iopub.execute_input": "2026-09-15T03:03:47.966543Z",
     "iopub.status.busy": "2026-09-15T03:03:47.966543Z",
     "iopub.status.idle": "2026-09-15T03:03:47.969674Z",
     "shell.execute_reply": "2026-09-15T03:03:47.969674Z"
    }
   },
   "outputs": [
    {
     "data": {
      "text/plain": [
       "{'valid_pixels': 4,\n",
       " 'valid_ratio': 1.0,\n",
       " 'mae': 0.625,\n",
       " 'abs_rel': 0.027083333333333334,\n",
       " 'sq_rel': 0.020833333333333336,\n",
       " 'rmse': 0.75,\n",
       " 'rmse_log': 0.03296652063465462,\n",
       " 'delta1': 1.0,\n",
       " 'delta2': 1.0,\n",
       " 'delta3': 1.0}"
      ]
     },
     "execution_count": 3,
     "metadata": {},
     "output_type": "execute_result"
    }
   ],
   "source": [
    "from adas_baselines.depth.metrics import compute_depth_metrics\n",
    "\n",
    "prediction = [[9.5, 20.0], [31.0, 39.0]]\n",
    "ground_truth = [[10.0, 20.0], [30.0, 40.0]]\n",
    "compute_depth_metrics(prediction, ground_truth)\n"
   ]
  },
  {
   "cell_type": "markdown",
   "id": "5760561d",
   "metadata": {},
   "source": [
    "## 4. Object distance\n",
    "\n",
    "Không dùng toàn bộ ảnh để tính distance của một object. Baseline lấy median của các depth pixel hợp lệ trong bounding box; các experiment sau có thể ablate vùng đáy/center mask để giảm background contamination.\n"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": 4,
   "id": "c458fb8f",
   "metadata": {
    "execution": {
     "iopub.execute_input": "2026-09-15T03:03:47.970678Z",
     "iopub.status.busy": "2026-09-15T03:03:47.970678Z",
     "iopub.status.idle": "2026-09-15T03:03:47.973524Z",
     "shell.execute_reply": "2026-09-15T03:03:47.973524Z"
    }
   },
   "outputs": [
    {
     "data": {
      "text/plain": [
       "19.5"
      ]
     },
     "execution_count": 4,
     "metadata": {},
     "output_type": "execute_result"
    }
   ],
   "source": [
    "from adas_baselines.depth.metrics import object_distance_median\n",
    "\n",
    "depth_map = [[20.0, 20.0, 50.0], [18.0, 19.0, 50.0]]\n",
    "object_distance_median(depth_map, (0, 0, 2, 2))\n"
   ]
  },
  {
   "cell_type": "markdown",
   "id": "28f2c113",
   "metadata": {},
   "source": [
    "## 5. Bốn TTC methods từ distance history\n",
    "\n",
    "Với distance `d(t)`, closing speed là `-dd/dt`; khi object không tiến lại gần, TTC phải là `null`. So sánh `finite_difference`, `linear_regression`, `theil_sen` và `kalman_constant_velocity` trên cùng distance history. Oracle chỉ là upper bound, không phải candidate method.\n"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": 5,
   "id": "ffd92b11",
   "metadata": {
    "execution": {
     "iopub.execute_input": "2026-09-15T03:03:47.974529Z",
     "iopub.status.busy": "2026-09-15T03:03:47.974529Z",
     "iopub.status.idle": "2026-09-15T03:03:47.978536Z",
     "shell.execute_reply": "2026-09-15T03:03:47.978536Z"
    }
   },
   "outputs": [
    {
     "name": "stdout",
     "output_type": "stream",
     "text": [
      "TTC smoke comparison\n",
      "finite_difference          speed=   5.0 m/s  TTC=   3.0 s  risk=caution\n",
      "linear_regression          speed=   5.0 m/s  TTC=   3.0 s  risk=caution\n",
      "theil_sen                  speed=   5.0 m/s  TTC=   3.0 s  risk=caution\n",
      "kalman_constant_velocity   speed=   5.0 m/s  TTC=   3.0 s  risk=caution\n"
     ]
    }
   ],
   "source": [
    "from adas_baselines.depth.ttc import TTC_METHODS, DistanceObservation, classify_warning, estimate_ttc\n",
    "\n",
    "history = [\n",
    "    DistanceObservation(0.0, 20.0),\n",
    "    DistanceObservation(0.5, 17.5),\n",
    "    DistanceObservation(1.0, 15.0),\n",
    "]\n",
    "rows = []\n",
    "for method in TTC_METHODS:\n",
    "    estimate = estimate_ttc(history, method=method)\n",
    "    rows.append({\n",
    "        'method': method,\n",
    "        'closing_speed_mps': round(estimate.relative_speed_mps, 3),\n",
    "        'ttc_seconds': None if estimate.ttc_seconds is None else round(estimate.ttc_seconds, 3),\n",
    "        'warning': classify_warning(distance_m=estimate.distance_m, ttc_seconds=estimate.ttc_seconds, in_ego_path=True),\n",
    "    })\n",
    "print('TTC smoke comparison')\n",
    "for row in rows:\n",
    "    print(f\"{row['method']:<26} speed={row['closing_speed_mps']:>6} m/s  TTC={str(row['ttc_seconds']):>6} s  risk={row['warning']}\")\n"
   ]
  },
  {
   "cell_type": "markdown",
   "id": "3b50ce01",
   "metadata": {},
   "source": [
    "## 6. KITTI và full evaluation\n",
    "\n",
    "Sau khi giải nén `data_depth_selection`, dùng `discover_kitti_selection()` để tạo deterministic manifest. Full inference phải chạy qua adapter của official repository, ghi prediction artifact rồi mới gọi evaluator.\n",
    "\n",
    "```bash\n",
    "python -m pytest tests/depth -q\n",
    "# Sau khi pin repo/checkpoint: chạy command được ghi trong experiment config của track\n",
    "```\n"
   ]
  },
  {
   "cell_type": "markdown",
   "id": "667d7e13",
   "metadata": {},
   "source": [
    "## 7. CARLA oracle và predicted mode\n",
    "\n",
    "- `oracle`: dùng pose, velocity, depth và collision event của simulator để đo trần trên của warning logic.\n",
    "- `predicted`: model chỉ nhận RGB; ground truth nằm ở oracle artifact riêng để tránh leakage.\n",
    "\n",
    "Luôn báo hai kết quả tách biệt.\n"
   ]
  },
  {
   "cell_type": "markdown",
   "id": "82494daa",
   "metadata": {},
   "source": [
    "## 8. Failure modes\n",
    "\n",
    "- Relative-depth checkpoint bị diễn giải thành mét.\n",
    "- Camera intrinsics/FOV không khớp training domain.\n",
    "- Background pixel trong bounding box làm distance quá xa.\n",
    "- Track ID switch làm relative velocity nhảy.\n",
    "- Đo detector latency thay vì end-to-end latency.\n",
    "- Tune threshold trực tiếp trên CARLA test scenarios hoặc KITTI final validation.\n"
   ]
  },
  {
   "cell_type": "markdown",
   "id": "83f96761",
   "metadata": {},
   "source": [
    "## Full experiment, TensorBoard và artifacts\n",
    "\n",
    "1. Dùng KITTI selected validation package trước; kiểm tra mọi RGB đều có ground-truth depth tương ứng.\n",
    "2. Review license, pin official revision/checkpoint và điền command cục bộ cho từng model; config placeholder phải fail-closed.\n",
    "3. Báo AbsRel, SqRel, RMSE, RMSE-log, delta metrics, object-distance MAE, TTC MAE/RMSE, warning precision/recall, bootstrap CI, FPS, p95 latency và peak VRAM.\n",
    "4. CARLA chạy hai protocol tách biệt: `oracle` dùng simulator truth; `predicted` chỉ đưa RGB vào perception pipeline. Calibration, scenario metadata, actor pose/velocity và collision event nằm trong oracle artifact.\n",
    "5. Ghi TensorBoard cùng JSONL/summary/CSV; không tune threshold trên final KITTI/CARLA test scenarios.\n",
    "\n",
    "Chạy đủ ma trận 3 depth models x 4 TTC methods; KITTI Depth hiện evaluation-only vì thiếu training pairs.\n",
    "\n",
    "Smoke command: `python -m pytest tests/depth -q`. Full inference chỉ bật sau khi official revision và command đã được kiểm chứng.\n"
   ]
  }
 ],
 "metadata": {
  "kernelspec": {
   "display_name": "Python 3",
   "language": "python",
   "name": "python3"
  },
  "language_info": {
   "codemirror_mode": {
    "name": "ipython",
    "version": 3
   },
   "file_extension": ".py",
   "mimetype": "text/x-python",
   "name": "python",
   "nbconvert_exporter": "python",
   "pygments_lexer": "ipython3",
   "version": "3.12.10"
  }
 },
 "nbformat": 4,
 "nbformat_minor": 5
}

--- RAW CONTENT END ---

---

=== START FILE: pyproject.toml ===
- **Đường dẫn**: `pyproject.toml`
- **Dung lượng**: 452 ký tự (452 bytes)
- **SHA-256**: `c06094444830382d25f925d75cbb1b649a2aa80e5db405d1ed43446025217ef8`

--- RAW CONTENT BEGIN ---
[build-system]
requires = ["setuptools>=68"]
build-backend = "setuptools.build_meta"

[project]
name = "adas-baselines"
version = "0.1.0"
description = "Shared contracts and artifact utilities for reproducible ADAS baselines"
requires-python = ">=3.10"
dependencies = []

[project.scripts]
adas-baselines = "adas_baselines.cli:main"

[tool.setuptools.packages.find]
where = ["src"]

[tool.pytest.ini_options]
pythonpath = ["src"]
testpaths = ["tests"]

--- RAW CONTENT END ---

---

=== START FILE: scripts/verify.ps1 ===
- **Đường dẫn**: `scripts/verify.ps1`
- **Dung lượng**: 920 ký tự (920 bytes)
- **SHA-256**: `1ef13ff4fc7e61d1381fea724f572fa79369d5ab4300f66c7fed4f66d46c9383`

--- RAW CONTENT BEGIN ---
[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Push-Location $root
try {
    $env:PYTHONPATH = Join-Path $root 'src'
    $env:PYTHONIOENCODING = 'utf-8'

    python -m pytest -q
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

    python -m compileall -q src
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

    python -c "import json,pathlib; [json.loads(p.read_text(encoding='utf-8')) for root in ('configs','notebooks') for p in pathlib.Path(root).rglob('*') if p.suffix in ('.yaml','.ipynb')]"
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

    python -c "from pathlib import Path; from adas_baselines.notebook_smoke import run_notebook; results=[run_notebook(p) for p in sorted(Path('notebooks').glob('*.ipynb'))]; print(f'Notebook smoke: {len(results)} passed')"
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}
finally {
    Pop-Location
}


--- RAW CONTENT END ---

---

=== START FILE: scripts/verify.sh ===
- **Đường dẫn**: `scripts/verify.sh`
- **Dung lượng**: 648 ký tự (648 bytes)
- **SHA-256**: `d640709499f444c99f7e17fc93c28b97a0da57e8082bbb2b6bffcbf21abf4759`

--- RAW CONTENT BEGIN ---
#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
export PYTHONPATH="$ROOT/src${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONIOENCODING=utf-8

python -m pytest -q
python -m compileall -q src
python -c "import json,pathlib; [json.loads(p.read_text(encoding='utf-8')) for root in ('configs','notebooks') for p in pathlib.Path(root).rglob('*') if p.suffix in ('.yaml','.ipynb')]"
python -c "from pathlib import Path; from adas_baselines.notebook_smoke import run_notebook; results=[run_notebook(p) for p in sorted(Path('notebooks').glob('*.ipynb'))]; print(f'Notebook smoke: {len(results)} passed')"

--- RAW CONTENT END ---

---

=== START FILE: src/adas_baselines/__init__.py ===
- **Đường dẫn**: `src/adas_baselines/__init__.py`
- **Dung lượng**: 763 ký tự (763 bytes)
- **SHA-256**: `3944628ae24deed481607f3fa496a57bdaf5e5a4ed2e644674cf61c55e4a0b2a`

--- RAW CONTENT BEGIN ---
"""Shared contracts and utilities for ADAS baseline implementations."""

from .adapters import BaseAdapter
from .pipeline import IntegratedPipeline, merge_frame_records
from .contracts import (
    CONTRACT_VERSION,
    BBox,
    DepthArtifact,
    Detection,
    ExperimentContext,
    FrameRecord,
    LaneEstimate,
    LanePoint,
    LanePolyline,
    RiskAssessment,
    RunManifest,
    Timing,
    ValidationError,
)

__all__ = [
    "CONTRACT_VERSION",
    "BBox",
    "BaseAdapter",
    "DepthArtifact",
    "Detection",
    "ExperimentContext",
    "FrameRecord",
    "IntegratedPipeline",
    "LaneEstimate",
    "LanePoint",
    "LanePolyline",
    "RiskAssessment",
    "RunManifest",
    "Timing",
    "ValidationError",
    "merge_frame_records",
]

--- RAW CONTENT END ---

---

=== START FILE: src/adas_baselines/adapters.py ===
- **Đường dẫn**: `src/adas_baselines/adapters.py`
- **Dung lượng**: 2856 ký tự (2856 bytes)
- **SHA-256**: `a74184cd724cbe3844b85de1adab648b3b0ab326495637bf1ea17d877c7f04e6`

--- RAW CONTENT BEGIN ---
"""Lifecycle contract implemented by lane, detection, depth, and fusion adapters."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Sequence
from typing import Any

from .contracts import FrameRecord


class BaseAdapter(ABC):
    name: str

    def __init__(self) -> None:
        self._state = "new"

    @property
    def is_loaded(self) -> bool:
        return self._state == "loaded"

    def load(self) -> BaseAdapter:
        if self._state == "closed":
            raise RuntimeError("adapter is closed")
        if self._state == "new":
            self._state = "loading"
            try:
                self._load()
            except BaseException as error:
                cleanup_error: BaseException | None = None
                try:
                    self._close()
                except BaseException as caught:
                    cleanup_error = caught
                self._state = "closed"
                if cleanup_error is not None:
                    raise error from cleanup_error
                raise
            else:
                self._state = "loaded"
        return self

    def predict(self, frame: Any, *, frame_id: str, timestamp_seconds: float) -> FrameRecord:
        self._require_loaded()
        result = self._predict(frame, frame_id=frame_id, timestamp_seconds=timestamp_seconds)
        if not isinstance(result, FrameRecord):
            raise TypeError("adapter predict() must return a FrameRecord")
        return result

    def evaluate(self, records: Sequence[FrameRecord]) -> dict[str, Any]:
        self._require_loaded()
        if any(not isinstance(record, FrameRecord) for record in records):
            raise TypeError("evaluate() records must be FrameRecord values")
        result = self._evaluate(records)
        if not isinstance(result, dict):
            raise TypeError("adapter evaluate() must return a dictionary")
        return result

    def close(self) -> None:
        if self._state == "loaded":
            try:
                self._close()
            finally:
                self._state = "closed"
        elif self._state == "new":
            self._state = "closed"

    def _require_loaded(self) -> None:
        if self._state != "loaded":
            raise RuntimeError("adapter must be loaded and not closed")

    def __enter__(self) -> BaseAdapter:
        return self.load()

    def __exit__(self, exc_type: Any, exc: BaseException | None, traceback: Any) -> None:
        self.close()

    @abstractmethod
    def _load(self) -> None: ...

    @abstractmethod
    def _predict(self, frame: Any, *, frame_id: str, timestamp_seconds: float) -> FrameRecord: ...

    def _evaluate(self, records: Sequence[FrameRecord]) -> dict[str, Any]:
        return {}

    def _close(self) -> None:
        return None

--- RAW CONTENT END ---

---

=== START FILE: src/adas_baselines/artifacts.py ===
- **Đường dẫn**: `src/adas_baselines/artifacts.py`
- **Dung lượng**: 3308 ký tự (3308 bytes)
- **SHA-256**: `0c5748b2458fb6d08f9a451ac2e86f98d36aa530ad08b936543830a098b43c54`

--- RAW CONTENT BEGIN ---
"""Writers for the common JSONL, summary JSON, and flat CSV artifacts."""

from __future__ import annotations

import csv
from dataclasses import dataclass
import json
from pathlib import Path
from collections.abc import Iterable

from .contracts import FrameRecord
from .metrics import summarize_records


@dataclass(frozen=True, slots=True)
class ArtifactPaths:
    frames_jsonl: Path
    summary_json: Path
    frames_csv: Path


class ArtifactWriter:
    def __init__(self, output_dir: str | Path) -> None:
        self.output_dir = Path(output_dir)

    def write(self, records: Iterable[FrameRecord]) -> ArtifactPaths:
        items = list(records)
        if any(not isinstance(record, FrameRecord) for record in items):
            raise TypeError("records must contain FrameRecord values")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        paths = ArtifactPaths(
            self.output_dir / "frames.jsonl",
            self.output_dir / "summary.json",
            self.output_dir / "frames.csv",
        )
        with paths.frames_jsonl.open("w", encoding="utf-8", newline="\n") as stream:
            for record in items:
                stream.write(json.dumps(record.to_dict(), sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n")
        paths.summary_json.write_text(
            json.dumps(summarize_records(items), indent=2, sort_keys=True, allow_nan=False) + "\n",
            encoding="utf-8",
        )
        self._write_csv(paths.frames_csv, items)
        return paths

    @staticmethod
    def _write_csv(path: Path, records: list[FrameRecord]) -> None:
        fieldnames = [
            "frame_id", "timestamp_seconds", "detection_count", "lane_confidence",
            "risk_level", "risk_score", "ttc_seconds", "depth_path", "preprocess_ms",
            "inference_ms", "postprocess_ms", "total_ms", "fps", "peak_vram_mb",
        ]
        with path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=fieldnames, lineterminator="\n")
            writer.writeheader()
            for record in records:
                writer.writerow({
                    "frame_id": record.frame_id,
                    "timestamp_seconds": record.timestamp_seconds,
                    "detection_count": len(record.detections),
                    "lane_confidence": "" if record.lanes is None or record.lanes.confidence is None else record.lanes.confidence,
                    "risk_level": "" if record.risk is None else record.risk.level,
                    "risk_score": "" if record.risk is None else record.risk.score,
                    "ttc_seconds": "" if record.risk is None or record.risk.ttc_seconds is None else record.risk.ttc_seconds,
                    "depth_path": "" if record.depth is None else record.depth.path,
                    "preprocess_ms": record.timing.preprocess_ms,
                    "inference_ms": record.timing.inference_ms,
                    "postprocess_ms": record.timing.postprocess_ms,
                    "total_ms": record.timing.total_ms,
                    "fps": "" if record.timing.fps is None else record.timing.fps,
                    "peak_vram_mb": "" if record.timing.peak_vram_mb is None else record.timing.peak_vram_mb,
                })

--- RAW CONTENT END ---

---

=== START FILE: src/adas_baselines/cli.py ===
- **Đường dẫn**: `src/adas_baselines/cli.py`
- **Dung lượng**: 1735 ký tự (1735 bytes)
- **SHA-256**: `0ad9dc31b8bca1fcaeeba149b45d259b09c1283e9099db66be4dd4f06fc4608d`

--- RAW CONTENT BEGIN ---
"""Command-line validation for ADAS manifests and frame JSONL artifacts."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from .contracts import FrameRecord, RunManifest, ValidationError
from .manifests import validate_manifest_files


def validate_path(path: str | Path) -> list[str]:
    target = Path(path)
    if not target.is_file():
        return [f"file not found: {target}"]
    try:
        if target.suffix.lower() == ".jsonl":
            with target.open(encoding="utf-8") as stream:
                for line_number, line in enumerate(stream, 1):
                    if not line.strip():
                        continue
                    FrameRecord.from_dict(json.loads(line))
            return []
        with target.open(encoding="utf-8") as stream:
            RunManifest.from_dict(json.load(stream))
        return validate_manifest_files(target)
    except (OSError, json.JSONDecodeError, ValidationError, TypeError) as error:
        return [str(error)]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="adas-baselines")
    subparsers = parser.add_subparsers(dest="command", required=True)
    validate = subparsers.add_parser("validate", help="validate a manifest JSON or frame JSONL artifact")
    validate.add_argument("path", type=Path)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    errors = validate_path(args.path)
    if errors:
        for error in errors:
            print(f"INVALID: {error}", file=sys.stderr)
        return 1
    print(f"VALID: {args.path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

--- RAW CONTENT END ---

---

=== START FILE: src/adas_baselines/contracts.py ===
- **Đường dẫn**: `src/adas_baselines/contracts.py`
- **Dung lượng**: 22999 ký tự (22999 bytes)
- **SHA-256**: `30670355fdc2a5cdbf016069fe62802d04cbb895aa6b9a0759426d2a40d9d762`

--- RAW CONTENT BEGIN ---
"""Versioned data contracts shared by all tracks.

DO NOT EDIT in an individual track. A contract change requires whole-team review,
a version decision, and the same update in all three assignment bundles.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime
import math
from pathlib import PurePosixPath
from typing import Any, Mapping

CONTRACT_VERSION = "1.0"


class ValidationError(ValueError):
    """Raised when serialized or in-memory contract data is invalid."""


def _number(value: Any, name: str, *, minimum: float | None = None, maximum: float | None = None) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValidationError(f"{name} must be a number")
    result = float(value)
    if not math.isfinite(result):
        raise ValidationError(f"{name} must be finite")
    if minimum is not None and result < minimum:
        raise ValidationError(f"{name} must be >= {minimum}")
    if maximum is not None and result > maximum:
        raise ValidationError(f"{name} must be <= {maximum}")
    return result


def _positive_int(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValidationError(f"{name} must be a positive integer")
    return value


def _non_negative_int(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValidationError(f"{name} must be a non-negative integer")
    return value


def _text(value: Any, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"{name} must be a non-empty string")
    return value


def _dict(data: Any, allowed: set[str], required: set[str], kind: str) -> dict[str, Any]:
    if not isinstance(data, Mapping):
        raise ValidationError(f"{kind} must be an object")
    non_string_keys = [key for key in data if not isinstance(key, str)]
    if non_string_keys:
        raise ValidationError(f"{kind} keys must be strings")
    unknown = set(data) - allowed
    missing = required - set(data)
    if unknown or missing:
        details = []
        if unknown:
            details.append(f"unknown fields: {', '.join(sorted(unknown))}")
        if missing:
            details.append(f"missing fields: {', '.join(sorted(missing))}")
        raise ValidationError(f"invalid {kind}: {'; '.join(details)}")
    return dict(data)


def _list(value: Any, name: str) -> list[Any]:
    if not isinstance(value, list):
        raise ValidationError(f"{name} must be an array")
    return value


def _json_native(value: Any, path: str = "metadata") -> Any:
    if value is None or type(value) in (str, bool, int):
        return value
    if type(value) is float:
        if not math.isfinite(value):
            raise ValidationError(f"{path} numbers must be finite")
        return value
    if type(value) is list:
        return [_json_native(item, f"{path}[{index}]") for index, item in enumerate(value)]
    if type(value) is dict:
        if any(not isinstance(key, str) for key in value):
            raise ValidationError(f"{path} object keys must be strings")
        return {key: _json_native(item, f"{path}.{key}") for key, item in value.items()}
    raise ValidationError(f"{path} must contain only JSON-native values")


def _sha256(value: Any, name: str = "sha256") -> str:
    text = _text(value, name).lower()
    if len(text) != 64 or any(character not in "0123456789abcdef" for character in text):
        raise ValidationError(f"{name} must be a 64-character hexadecimal SHA-256")
    return text


def _relative_path(value: Any, name: str) -> str:
    path = _text(value, name).replace("\\", "/")
    parsed = PurePosixPath(path)
    has_windows_drive = bool(parsed.parts and parsed.parts[0].endswith(":"))
    if parsed.is_absolute() or has_windows_drive or ".." in parsed.parts:
        raise ValidationError(f"{name} must be a safe relative path")
    return path


def _timestamp(value: Any, name: str) -> datetime:
    text = _text(value, name)
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError as error:
        raise ValidationError(f"{name} must be an ISO 8601 timestamp") from error
    if parsed.tzinfo is None:
        raise ValidationError(f"{name} must include a timezone")
    return parsed


class Contract:
    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class LanePoint(Contract):
    x: float
    y: float

    def __post_init__(self) -> None:
        object.__setattr__(self, "x", _number(self.x, "x", minimum=0, maximum=1))
        object.__setattr__(self, "y", _number(self.y, "y", minimum=0, maximum=1))

    @classmethod
    def from_dict(cls, data: Any) -> LanePoint:
        values = _dict(data, {"x", "y"}, {"x", "y"}, "lane point")
        return cls(**values)


@dataclass(frozen=True, slots=True)
class BBox(Contract):
    xmin: float
    ymin: float
    xmax: float
    ymax: float

    def __post_init__(self) -> None:
        for name in ("xmin", "ymin", "xmax", "ymax"):
            object.__setattr__(self, name, _number(getattr(self, name), name, minimum=0))
        if self.xmax <= self.xmin or self.ymax <= self.ymin:
            raise ValidationError("bbox must satisfy xmin < xmax and ymin < ymax")

    @classmethod
    def from_dict(cls, data: Any) -> BBox:
        fields = {"xmin", "ymin", "xmax", "ymax"}
        return cls(**_dict(data, fields, fields, "bbox"))


@dataclass(frozen=True, slots=True)
class LanePolyline(Contract):
    role: str
    points: tuple[LanePoint, ...]
    confidence: float

    def __post_init__(self) -> None:
        if self.role not in {"left", "right", "other"}:
            raise ValidationError("lane role must be 'left', 'right', or 'other'")
        if not isinstance(self.points, (tuple, list)) or len(self.points) < 2:
            raise ValidationError("lane polyline must contain at least two points")
        if any(not isinstance(point, LanePoint) for point in self.points):
            raise ValidationError("lane polyline points must contain LanePoint values")
        object.__setattr__(self, "points", tuple(self.points))
        object.__setattr__(self, "confidence", _number(self.confidence, "confidence", minimum=0, maximum=1))

    @classmethod
    def from_dict(cls, data: Any) -> LanePolyline:
        values = _dict(data, {"role", "points", "confidence"}, {"role", "points", "confidence"}, "lane polyline")
        values["points"] = tuple(LanePoint.from_dict(point) for point in _list(values["points"], "points"))
        return cls(**values)


@dataclass(frozen=True, slots=True)
class LaneEstimate(Contract):
    left: tuple[LanePoint, ...] = ()
    right: tuple[LanePoint, ...] = ()
    confidence: float | None = None
    polylines: tuple[LanePolyline, ...] = ()

    def __post_init__(self) -> None:
        for name in ("left", "right"):
            points = getattr(self, name)
            if not isinstance(points, (tuple, list)) or any(not isinstance(point, LanePoint) for point in points):
                raise ValidationError(f"{name} must contain lane points")
            object.__setattr__(self, name, tuple(points))
        if self.confidence is not None:
            object.__setattr__(self, "confidence", _number(self.confidence, "confidence", minimum=0, maximum=1))
        if not isinstance(self.polylines, (tuple, list)) or any(
            not isinstance(polyline, LanePolyline) for polyline in self.polylines
        ):
            raise ValidationError("polylines must contain LanePolyline values")
        polylines = tuple(self.polylines)
        if not polylines:
            legacy_confidence = 1.0 if self.confidence is None else self.confidence
            polylines = tuple(
                LanePolyline(role, points, legacy_confidence)
                for role, points in (("left", self.left), ("right", self.right))
                if len(points) >= 2
            )
        else:
            if not self.left:
                left = next((polyline.points for polyline in polylines if polyline.role == "left"), ())
                object.__setattr__(self, "left", left)
            if not self.right:
                right = next((polyline.points for polyline in polylines if polyline.role == "right"), ())
                object.__setattr__(self, "right", right)
            if self.confidence is None:
                object.__setattr__(self, "confidence", sum(item.confidence for item in polylines) / len(polylines))
        object.__setattr__(self, "polylines", polylines)

    @classmethod
    def from_dict(cls, data: Any) -> LaneEstimate:
        values = _dict(data, {"left", "right", "confidence", "polylines"}, set(), "lane estimate")
        return cls(
            left=tuple(LanePoint.from_dict(point) for point in _list(values.get("left", []), "left")),
            right=tuple(LanePoint.from_dict(point) for point in _list(values.get("right", []), "right")),
            confidence=values.get("confidence"),
            polylines=tuple(
                LanePolyline.from_dict(polyline)
                for polyline in _list(values.get("polylines", []), "polylines")
            ),
        )


@dataclass(frozen=True, slots=True)
class Detection(Contract):
    label: str
    confidence: float
    bbox: BBox
    track_id: str | None = None
    class_id: int | None = None

    def __post_init__(self) -> None:
        _text(self.label, "label")
        object.__setattr__(self, "confidence", _number(self.confidence, "confidence", minimum=0, maximum=1))
        if not isinstance(self.bbox, BBox):
            raise ValidationError("bbox must be a BBox")
        if self.track_id is not None:
            _text(self.track_id, "track_id")
        if self.class_id is not None:
            object.__setattr__(self, "class_id", _non_negative_int(self.class_id, "class_id"))

    @classmethod
    def from_dict(cls, data: Any) -> Detection:
        values = _dict(data, {"label", "confidence", "bbox", "track_id", "class_id"}, {"label", "confidence", "bbox"}, "detection")
        values["bbox"] = BBox.from_dict(values["bbox"])
        return cls(**values)


@dataclass(frozen=True, slots=True)
class DepthArtifact(Contract):
    path: str
    format: str
    width: int
    height: int
    sha256: str
    dtype: str | None = None
    units: str | None = None
    scale_type: str | None = None
    valid_ratio: float | None = None
    uncertainty: float | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "path", _relative_path(self.path, "path"))
        _text(self.format, "format")
        _positive_int(self.width, "width")
        _positive_int(self.height, "height")
        object.__setattr__(self, "sha256", _sha256(self.sha256))
        if self.dtype is not None:
            _text(self.dtype, "dtype")
        if self.units is not None:
            _text(self.units, "units")
        if self.scale_type is not None and self.scale_type not in {"metric", "relative"}:
            raise ValidationError("scale_type must be 'metric' or 'relative'")
        if self.valid_ratio is not None:
            object.__setattr__(self, "valid_ratio", _number(self.valid_ratio, "valid_ratio", minimum=0, maximum=1))
        if self.uncertainty is not None:
            object.__setattr__(self, "uncertainty", _number(self.uncertainty, "uncertainty", minimum=0))

    @classmethod
    def from_dict(cls, data: Any) -> DepthArtifact:
        allowed = {
            "path", "format", "width", "height", "sha256", "dtype", "units",
            "scale_type", "valid_ratio", "uncertainty",
        }
        required = {"path", "format", "width", "height", "sha256"}
        return cls(**_dict(data, allowed, required, "depth artifact"))


@dataclass(frozen=True, slots=True)
class RiskAssessment(Contract):
    level: str
    score: float
    ttc_seconds: float | None = None
    distance_m: float | None = None
    relative_speed_mps: float | None = None
    in_ego_path: bool | None = None
    reason_codes: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        _text(self.level, "level")
        object.__setattr__(self, "score", _number(self.score, "score", minimum=0, maximum=1))
        if self.ttc_seconds is not None:
            object.__setattr__(self, "ttc_seconds", _number(self.ttc_seconds, "ttc_seconds", minimum=0))
        if self.distance_m is not None:
            distance = _number(self.distance_m, "distance_m", minimum=0)
            if distance == 0:
                raise ValidationError("distance_m must be > 0")
            object.__setattr__(self, "distance_m", distance)
        if self.relative_speed_mps is not None:
            object.__setattr__(self, "relative_speed_mps", _number(self.relative_speed_mps, "relative_speed_mps"))
        if self.in_ego_path is not None and type(self.in_ego_path) is not bool:
            raise ValidationError("in_ego_path must be a boolean or null")
        if not isinstance(self.reason_codes, (tuple, list)):
            raise ValidationError("reason_codes must be an array")
        reasons = tuple(_text(reason, "reason code") for reason in self.reason_codes)
        object.__setattr__(self, "reason_codes", reasons)

    @classmethod
    def from_dict(cls, data: Any) -> RiskAssessment:
        allowed = {
            "level", "score", "ttc_seconds", "distance_m", "relative_speed_mps",
            "in_ego_path", "reason_codes",
        }
        values = _dict(data, allowed, {"level", "score"}, "risk assessment")
        if "reason_codes" in values:
            values["reason_codes"] = tuple(_list(values["reason_codes"], "reason_codes"))
        return cls(**values)


@dataclass(frozen=True, slots=True)
class Timing(Contract):
    preprocess_ms: float = 0.0
    inference_ms: float = 0.0
    postprocess_ms: float = 0.0
    total_ms: float | None = None
    fps: float | None = None
    peak_vram_mb: float | None = None

    def __post_init__(self) -> None:
        for name in ("preprocess_ms", "inference_ms", "postprocess_ms"):
            object.__setattr__(self, name, _number(getattr(self, name), name, minimum=0))
        total = self.preprocess_ms + self.inference_ms + self.postprocess_ms if self.total_ms is None else self.total_ms
        object.__setattr__(self, "total_ms", _number(total, "total_ms", minimum=0))
        if self.fps is not None:
            fps = _number(self.fps, "fps", minimum=0)
            if fps == 0:
                raise ValidationError("fps must be > 0")
            object.__setattr__(self, "fps", fps)
        if self.peak_vram_mb is not None:
            object.__setattr__(self, "peak_vram_mb", _number(self.peak_vram_mb, "peak_vram_mb", minimum=0))

    @classmethod
    def from_dict(cls, data: Any) -> Timing:
        allowed = {"preprocess_ms", "inference_ms", "postprocess_ms", "total_ms", "fps", "peak_vram_mb"}
        return cls(**_dict(data, allowed, set(), "timing"))


@dataclass(frozen=True, slots=True)
class FrameRecord(Contract):
    frame_id: str
    timestamp_seconds: float
    lanes: LaneEstimate | None = None
    detections: tuple[Detection, ...] = ()
    depth: DepthArtifact | None = None
    risk: RiskAssessment | None = None
    timing: Timing = field(default_factory=Timing)

    def __post_init__(self) -> None:
        _text(self.frame_id, "frame_id")
        object.__setattr__(self, "timestamp_seconds", _number(self.timestamp_seconds, "timestamp_seconds", minimum=0))
        if self.lanes is not None and not isinstance(self.lanes, LaneEstimate):
            raise ValidationError("lanes must be a LaneEstimate or null")
        if not isinstance(self.detections, (tuple, list)) or any(not isinstance(item, Detection) for item in self.detections):
            raise ValidationError("detections must contain Detection values")
        object.__setattr__(self, "detections", tuple(self.detections))
        if self.depth is not None and not isinstance(self.depth, DepthArtifact):
            raise ValidationError("depth must be a DepthArtifact or null")
        if self.risk is not None and not isinstance(self.risk, RiskAssessment):
            raise ValidationError("risk must be a RiskAssessment or null")
        if not isinstance(self.timing, Timing):
            raise ValidationError("timing must be a Timing")

    @classmethod
    def from_dict(cls, data: Any) -> FrameRecord:
        allowed = {"frame_id", "timestamp_seconds", "lanes", "detections", "depth", "risk", "timing"}
        values = _dict(data, allowed, {"frame_id", "timestamp_seconds"}, "frame record")
        values["lanes"] = None if values.get("lanes") is None else LaneEstimate.from_dict(values["lanes"])
        detections = _list(values.get("detections", []), "detections")
        values["detections"] = tuple(Detection.from_dict(item) for item in detections)
        values["depth"] = None if values.get("depth") is None else DepthArtifact.from_dict(values["depth"])
        values["risk"] = None if values.get("risk") is None else RiskAssessment.from_dict(values["risk"])
        values["timing"] = Timing.from_dict(values.get("timing", {}))
        return cls(**values)


@dataclass(frozen=True, slots=True)
class ExperimentContext(Contract):
    """Reproducibility metadata required for every benchmark run."""

    model_name: str
    model_variant: str
    paper_reference: str
    git_revision: str
    seed: int
    config_sha256: str
    dataset: str
    split: str
    split_manifest_sha256: str
    image_width: int
    image_height: int
    preprocessing: dict[str, Any]
    hardware: str
    environment: str
    dependency_snapshot: str
    started_at: str
    finished_at: str

    def __post_init__(self) -> None:
        for name in (
            "model_name", "model_variant", "paper_reference", "git_revision", "dataset",
            "split", "hardware", "environment", "dependency_snapshot",
        ):
            _text(getattr(self, name), name)
        object.__setattr__(self, "seed", _non_negative_int(self.seed, "seed"))
        object.__setattr__(self, "config_sha256", _sha256(self.config_sha256, "config_sha256"))
        object.__setattr__(
            self,
            "split_manifest_sha256",
            _sha256(self.split_manifest_sha256, "split_manifest_sha256"),
        )
        _positive_int(self.image_width, "image_width")
        _positive_int(self.image_height, "image_height")
        if not isinstance(self.preprocessing, dict):
            raise ValidationError("preprocessing must be an object")
        object.__setattr__(self, "preprocessing", _json_native(self.preprocessing, "preprocessing"))
        started = _timestamp(self.started_at, "started_at")
        finished = _timestamp(self.finished_at, "finished_at")
        if finished < started:
            raise ValidationError("finished_at must not be earlier than started_at")

    @classmethod
    def from_dict(cls, data: Any) -> ExperimentContext:
        fields = {
            "model_name", "model_variant", "paper_reference", "git_revision", "seed",
            "config_sha256", "dataset", "split", "split_manifest_sha256", "image_width",
            "image_height", "preprocessing", "hardware", "environment",
            "dependency_snapshot", "started_at", "finished_at",
        }
        return cls(**_dict(data, fields, fields, "experiment context"))


@dataclass(frozen=True, slots=True)
class RunManifest(Contract):
    run_id: str
    created_at: str
    adapter: str
    source: str
    artifacts: dict[str, str]
    file_hashes: dict[str, str]
    experiment: ExperimentContext
    contract_version: str = CONTRACT_VERSION
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        for name in ("run_id", "created_at", "adapter", "source"):
            _text(getattr(self, name), name)
        _timestamp(self.created_at, "created_at")
        if not isinstance(self.experiment, ExperimentContext):
            raise ValidationError("experiment must be an ExperimentContext")
        if self.contract_version != CONTRACT_VERSION:
            raise ValidationError(f"unsupported contract_version: {self.contract_version!r}")
        if not isinstance(self.artifacts, dict) or not all(isinstance(key, str) and isinstance(value, str) for key, value in self.artifacts.items()):
            raise ValidationError("artifacts must map strings to relative paths")
        if not isinstance(self.file_hashes, dict):
            raise ValidationError("file_hashes must be an object")
        artifacts = {_text(name, "artifact name"): _relative_path(path, f"artifacts[{name!r}]") for name, path in self.artifacts.items()}
        hashes = {
            _relative_path(path, "file hash path"): _sha256(value, f"file_hashes[{path!r}]")
            for path, value in self.file_hashes.items()
        }
        unhashed = sorted(set(artifacts.values()) - set(hashes))
        if unhashed:
            raise ValidationError(f"artifacts missing file hashes: {', '.join(unhashed)}")
        object.__setattr__(self, "artifacts", artifacts)
        object.__setattr__(self, "file_hashes", hashes)
        if not isinstance(self.metadata, dict):
            raise ValidationError("metadata must be an object")
        object.__setattr__(self, "metadata", _json_native(self.metadata))

    @classmethod
    def from_dict(cls, data: Any) -> RunManifest:
        experiment_fields = {
            "model_name", "model_variant", "paper_reference", "git_revision", "seed",
            "config_sha256", "dataset", "split", "split_manifest_sha256", "image_width",
            "image_height", "preprocessing", "hardware", "environment",
            "dependency_snapshot", "started_at", "finished_at",
        }
        common = {
            "run_id", "created_at", "adapter", "source", "artifacts", "file_hashes",
            "contract_version", "metadata",
        }
        values = _dict(
            data,
            common | {"experiment"} | experiment_fields,
            {"run_id", "created_at", "adapter", "source", "artifacts", "file_hashes", "contract_version"},
            "run manifest",
        )
        flat_fields = experiment_fields & set(values)
        if "experiment" in values and flat_fields:
            raise ValidationError("experiment must be provided either nested or as explicit fields, not both")
        if "experiment" in values:
            values["experiment"] = ExperimentContext.from_dict(values["experiment"])
        else:
            missing = experiment_fields - flat_fields
            if missing:
                raise ValidationError(f"invalid run manifest: missing experiment fields: {', '.join(sorted(missing))}")
            values["experiment"] = ExperimentContext.from_dict(
                {name: values.pop(name) for name in experiment_fields}
            )
        return cls(**values)

--- RAW CONTENT END ---

---

=== START FILE: src/adas_baselines/depth/__init__.py ===
- **Đường dẫn**: `src/adas_baselines/depth/__init__.py`
- **Dung lượng**: 370 ký tự (370 bytes)
- **SHA-256**: `9f1c4a68d4425d171c5ed97c79a4012b6e726d738fb41e23c6ee5773b4d409e1`

--- RAW CONTENT BEGIN ---
"""Depth estimation, TTC, KITTI, and CARLA baseline utilities."""

from .metrics import compute_depth_metrics, object_distance_median
from .ttc import TTC_METHODS, DistanceObservation, TtcEstimate, estimate_ttc

__all__ = [
    "DistanceObservation",
    "TTC_METHODS",
    "TtcEstimate",
    "compute_depth_metrics",
    "estimate_ttc",
    "object_distance_median",
]

--- RAW CONTENT END ---

---

=== START FILE: src/adas_baselines/depth/carla.py ===
- **Đường dẫn**: `src/adas_baselines/depth/carla.py`
- **Dung lượng**: 3333 ký tự (3333 bytes)
- **SHA-256**: `acaf99e08dcf6626b1d5669060140ecc5f02703d6899a12d34562de43fc71710`

--- RAW CONTENT BEGIN ---
"""CARLA recorder-neutral metadata structures for oracle evaluation.

LOCKED PROTOCOL: oracle and predicted data must remain separated. Do not expose
simulator ground truth to predicted-mode model inputs.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import math
from typing import Any, Mapping

from adas_baselines.contracts import FrameRecord, Timing, _json_native, _relative_path, _text


@dataclass(frozen=True, slots=True)
class CarlaFrame:
    frame_id: str
    timestamp_seconds: float
    rgb_path: str
    depth_path: str
    collision: bool
    ego_speed_mps: float
    objects: tuple[Mapping[str, Any], ...] = ()
    camera_calibration: Mapping[str, Any] = field(default_factory=dict)
    scenario_metadata: Mapping[str, Any] = field(default_factory=dict)
    ego_transform: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        _text(self.frame_id, "frame_id")
        if isinstance(self.timestamp_seconds, bool) or not isinstance(self.timestamp_seconds, (int, float)) or not math.isfinite(self.timestamp_seconds) or self.timestamp_seconds < 0:
            raise ValueError("timestamp_seconds must be finite and non-negative")
        object.__setattr__(self, "rgb_path", _relative_path(self.rgb_path, "rgb_path"))
        object.__setattr__(self, "depth_path", _relative_path(self.depth_path, "depth_path"))
        if type(self.collision) is not bool:
            raise ValueError("collision must be a boolean")
        if isinstance(self.ego_speed_mps, bool) or not isinstance(self.ego_speed_mps, (int, float)) or not math.isfinite(self.ego_speed_mps) or self.ego_speed_mps < 0:
            raise ValueError("ego_speed_mps must be finite and non-negative")
        if not isinstance(self.objects, (tuple, list)) or any(not isinstance(item, Mapping) for item in self.objects):
            raise ValueError("objects must contain mappings")
        object.__setattr__(self, "objects", tuple(_json_native(dict(item), "objects") for item in self.objects))
        for name in ("camera_calibration", "scenario_metadata", "ego_transform"):
            value = getattr(self, name)
            if not isinstance(value, Mapping):
                raise ValueError(f"{name} must be an object")
            object.__setattr__(self, name, _json_native(dict(value), name))


def build_carla_frame_record(frame: CarlaFrame) -> FrameRecord:
    """Build the model-input record; oracle ground truth stays in separate metadata."""
    return FrameRecord(
        frame_id=frame.frame_id,
        timestamp_seconds=frame.timestamp_seconds,
        depth=None,
        timing=Timing(),
    )


def build_carla_oracle_metadata(frame: CarlaFrame) -> dict[str, Any]:
    """Serialize simulator truth separately so predicted mode cannot consume it accidentally."""
    return {
        "frame_id": frame.frame_id,
        "timestamp_seconds": frame.timestamp_seconds,
        "rgb_path": frame.rgb_path,
        "depth_path": frame.depth_path,
        "collision": frame.collision,
        "ego_speed_mps": frame.ego_speed_mps,
        "objects": [dict(item) for item in frame.objects],
        "camera_calibration": dict(frame.camera_calibration),
        "scenario_metadata": dict(frame.scenario_metadata),
        "ego_transform": dict(frame.ego_transform),
    }

--- RAW CONTENT END ---

---

=== START FILE: src/adas_baselines/depth/external.py ===
- **Đường dẫn**: `src/adas_baselines/depth/external.py`
- **Dung lượng**: 4494 ký tự (4494 bytes)
- **SHA-256**: `9bab30aa579f190c4ca4ae98bf28713ad37c13d7d01dc8a610be540eec87bda7`

--- RAW CONTENT BEGIN ---
"""Local-only configuration for official monocular metric-depth repositories."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any

from adas_baselines.adapters import BaseAdapter


@dataclass(frozen=True, slots=True)
class ExternalDepthSpec:
    name: str
    repository_url: str
    paper_url: str
    revision: str
    checkpoint: str
    scale_type: str = "metric"
    units: str = "m"
    auto_download: bool = False
    command: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        for field_name in ("name", "repository_url", "paper_url", "revision", "checkpoint"):
            if not str(getattr(self, field_name)).strip():
                raise ValueError(f"{field_name} must be non-empty")
        if self.scale_type not in {"metric", "relative"}:
            raise ValueError("scale_type must be metric or relative")
        if self.auto_download:
            raise ValueError("external baselines must never download implicitly")
        if not isinstance(self.command, (tuple, list)) or any(
            not isinstance(part, str) or not part for part in self.command
        ):
            raise ValueError("command must contain non-empty strings")
        object.__setattr__(self, "command", tuple(self.command))

    def validate_local(self, repository_path: Path) -> None:
        if not repository_path.is_dir():
            raise FileNotFoundError(f"official repository is not available locally: {repository_path}")
        checkpoint_path = repository_path / self.checkpoint
        if not checkpoint_path.is_file():
            raise FileNotFoundError(f"checkpoint is not available locally: {checkpoint_path}")
        if self.revision.startswith("PIN_") or self.revision.startswith("TODO_"):
            raise ValueError("revision must be replaced with a reviewed commit or tag")


def load_depth_spec(path: str | Path) -> ExternalDepthSpec:
    """Load a JSON-compatible YAML file without adding a YAML runtime dependency."""
    source = Path(path)
    try:
        payload = json.loads(source.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ValueError(f"cannot load depth config {source}: {error}") from error
    if not isinstance(payload, dict):
        raise ValueError("depth config must be a JSON object")
    allowed = {
        "name",
        "repository_url",
        "paper_url",
        "revision",
        "checkpoint",
        "scale_type",
        "units",
        "auto_download",
        "command",
    }
    unknown = set(payload) - allowed
    required = {"name", "repository_url", "paper_url", "revision", "checkpoint"}
    missing = required - set(payload)
    if unknown or missing:
        raise ValueError(f"invalid depth config keys; unknown={sorted(unknown)}, missing={sorted(missing)}")
    if "command" in payload:
        payload["command"] = tuple(payload["command"])
    return ExternalDepthSpec(**payload)


class ExternalDepthAdapter(BaseAdapter):
    """Explicit command wrapper around a reviewed local upstream checkout."""

    def __init__(self, spec: ExternalDepthSpec, repository_path: str | Path) -> None:
        super().__init__()
        self.spec = spec
        self.repository_path = Path(repository_path)
        self.name = spec.name

    def build_command(self, *, input_path: str | Path, output_path: str | Path) -> list[str]:
        self.spec.validate_local(self.repository_path)
        if not self.spec.command:
            raise ValueError("configure an explicit upstream inference command")
        values = {
            "repo": str(self.repository_path.resolve()),
            "checkpoint": str((self.repository_path / self.spec.checkpoint).resolve()),
            "input": str(Path(input_path).resolve()),
            "output": str(Path(output_path).resolve()),
        }
        try:
            return [part.format_map(values) for part in self.spec.command]
        except KeyError as error:
            raise ValueError(f"unsupported command placeholder: {error.args[0]}") from error

    def _load(self) -> None:
        self.spec.validate_local(self.repository_path)
        if not self.spec.command:
            raise ValueError("configure an explicit upstream inference command")

    def _predict(self, frame: Any, *, frame_id: str, timestamp_seconds: float):
        raise RuntimeError("external depth adapters are batch command wrappers; call build_command()")

--- RAW CONTENT END ---

---

=== START FILE: src/adas_baselines/depth/kitti.py ===
- **Đường dẫn**: `src/adas_baselines/depth/kitti.py`
- **Dung lượng**: 2337 ký tự (2337 bytes)
- **SHA-256**: `b27ee20670c793567f3197b2983bc0414d921d1a42664f29286b5774fd7a1341`

--- RAW CONTENT BEGIN ---
"""Discovery helpers for KITTI depth selection packages."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re


@dataclass(frozen=True, slots=True)
class KittiDepthSample:
    sample_id: str
    image_path: str
    ground_truth_path: str


def _selection_sample_id(path: Path) -> str:
    actual = re.fullmatch(
        r"(.+_sync)_(?:image|groundtruth_depth)_(\d+)_image_(0[23])",
        path.stem,
    )
    if actual is not None:
        prefix, frame_id, camera_id = actual.groups()
        return f"{prefix}_{frame_id}_{camera_id}"
    return re.sub(r"_(?:image|groundtruth_depth)_(0[23])$", r"_\1", path.stem)


def _index_unique(paths: list[Path], kind: str) -> dict[str, Path]:
    indexed: dict[str, Path] = {}
    for path in paths:
        sample_id = _selection_sample_id(path)
        if sample_id in indexed:
            raise ValueError(f"duplicate KITTI {kind} sample id: {sample_id}")
        indexed[sample_id] = path
    return indexed


def discover_kitti_selection(root: str | Path) -> tuple[KittiDepthSample, ...]:
    """Pair RGB and ground-truth PNG files without assuming an absolute data root."""
    base = Path(root)
    if not base.is_dir():
        raise FileNotFoundError(f"KITTI selection root does not exist: {base}")
    images = _index_unique(
        [path for path in base.rglob("*.png") if "image" in {part.lower() for part in path.parts}],
        "image",
    )
    depths = _index_unique(
        [path for path in base.rglob("*.png") if any("groundtruth" in part.lower() for part in path.parts)],
        "ground-truth",
    )
    missing_depth = sorted(set(images) - set(depths))
    missing_image = sorted(set(depths) - set(images))
    if missing_depth or missing_image:
        raise ValueError(
            f"unmatched KITTI samples: missing_depth={missing_depth}, missing_image={missing_image}"
        )
    common = sorted(set(images) & set(depths))
    if not common:
        raise ValueError("no paired KITTI RGB and ground-truth depth PNG files found")
    return tuple(
        KittiDepthSample(
            sample_id=sample_id,
            image_path=images[sample_id].relative_to(base).as_posix(),
            ground_truth_path=depths[sample_id].relative_to(base).as_posix(),
        )
        for sample_id in common
    )

--- RAW CONTENT END ---

---

=== START FILE: src/adas_baselines/depth/metrics.py ===
- **Đường dẫn**: `src/adas_baselines/depth/metrics.py`
- **Dung lượng**: 4735 ký tự (4735 bytes)
- **SHA-256**: `1620b9730fbbb2c8717f9a0027881a049376645faa330ff8b089724ea7dc8000`

--- RAW CONTENT BEGIN ---
"""Dependency-free depth metrics used by smoke tests and evaluators.

LOCKED FOR FAIR COMPARISON: do not change masks, units, formulas, or validity
rules for a single model. Add experimental metrics separately.
"""

from __future__ import annotations

import math
from statistics import median
from typing import Iterable, Sequence


def _flatten(values: Sequence[Sequence[float]]) -> list[float]:
    if not isinstance(values, Sequence) or isinstance(values, (str, bytes)):
        raise TypeError("depth map must be a two-dimensional sequence")
    rows = list(values)
    if not rows:
        raise ValueError("depth map must not be empty")
    width = len(rows[0])
    if width == 0 or any(len(row) != width for row in rows):
        raise ValueError("depth map rows must have equal non-zero width")
    return [float(value) for row in rows for value in row]


def compute_depth_metrics(
    prediction: Sequence[Sequence[float]],
    ground_truth: Sequence[Sequence[float]],
) -> dict[str, float | int]:
    """Compute common KITTI-style metrics over finite positive pixel pairs."""
    predicted = _flatten(prediction)
    expected = _flatten(ground_truth)
    prediction_shape = (len(prediction), len(prediction[0]))
    ground_truth_shape = (len(ground_truth), len(ground_truth[0]))
    if prediction_shape != ground_truth_shape:
        raise ValueError("prediction and ground truth must have identical shapes")

    pairs = [
        (pred, truth)
        for pred, truth in zip(predicted, expected, strict=True)
        if math.isfinite(pred) and math.isfinite(truth) and pred > 0 and truth > 0
    ]
    if not pairs:
        raise ValueError("no valid positive depth pairs")

    count = len(pairs)
    valid_ground_truth = sum(math.isfinite(truth) and truth > 0 for truth in expected)
    absolute = [abs(pred - truth) for pred, truth in pairs]
    squared = [(pred - truth) ** 2 for pred, truth in pairs]
    log_squared = [(math.log(pred) - math.log(truth)) ** 2 for pred, truth in pairs]
    ratios = [max(pred / truth, truth / pred) for pred, truth in pairs]
    return {
        "valid_pixels": count,
        "valid_ratio": count / valid_ground_truth,
        "mae": sum(absolute) / count,
        "abs_rel": sum(error / truth for error, (_, truth) in zip(absolute, pairs, strict=True)) / count,
        "sq_rel": sum(error / truth for error, (_, truth) in zip(squared, pairs, strict=True)) / count,
        "rmse": math.sqrt(sum(squared) / count),
        "rmse_log": math.sqrt(sum(log_squared) / count),
        "delta1": sum(ratio < 1.25 for ratio in ratios) / count,
        "delta2": sum(ratio < 1.25**2 for ratio in ratios) / count,
        "delta3": sum(ratio < 1.25**3 for ratio in ratios) / count,
    }


def object_distance_median(
    depth_map: Sequence[Sequence[float]],
    bbox_xyxy: tuple[float, float, float, float],
) -> float:
    """Return the median valid metric depth inside a clipped pixel-space box."""
    rows = list(depth_map)
    if not rows or not rows[0]:
        raise ValueError("depth map must not be empty")
    height, width = len(rows), len(rows[0])
    if any(len(row) != width for row in rows):
        raise ValueError("depth map rows must have equal width")
    xmin, ymin, xmax, ymax = bbox_xyxy
    left = max(0, min(width, math.floor(xmin)))
    top = max(0, min(height, math.floor(ymin)))
    right = max(0, min(width, math.ceil(xmax)))
    bottom = max(0, min(height, math.ceil(ymax)))
    if right <= left or bottom <= top:
        raise ValueError("bbox does not overlap the depth map")
    values: Iterable[float] = (
        float(rows[y][x]) for y in range(top, bottom) for x in range(left, right)
    )
    valid = [value for value in values if math.isfinite(value) and value > 0]
    if not valid:
        raise ValueError("bbox contains no valid metric depth")
    return float(median(valid))


def compute_object_distance_mae(
    predictions_m: Sequence[float], ground_truth_m: Sequence[float]
) -> dict[str, float | int]:
    """Compute metric object-distance MAE over aligned observations."""
    if len(predictions_m) != len(ground_truth_m):
        raise ValueError("predictions and ground truth must have identical lengths")
    if not predictions_m:
        raise ValueError("at least one object-distance pair is required")
    pairs = [(float(predicted), float(expected)) for predicted, expected in zip(predictions_m, ground_truth_m, strict=True)]
    if any(not math.isfinite(value) or value <= 0 for pair in pairs for value in pair):
        raise ValueError("object distances must be finite and positive")
    return {
        "count": len(pairs),
        "mae_m": sum(abs(predicted - expected) for predicted, expected in pairs) / len(pairs),
    }

--- RAW CONTENT END ---

---

=== START FILE: src/adas_baselines/depth/ttc.py ===
- **Đường dẫn**: `src/adas_baselines/depth/ttc.py`
- **Dung lượng**: 6921 ký tự (6921 bytes)
- **SHA-256**: `fe974e41c5816de566f88a6ac34e2d511594da6dffda6e78dd42716af61990d3`

--- RAW CONTENT BEGIN ---
"""Time-to-collision estimation from timestamped object-distance history.

LOCKED INTEGRATION CONVENTION: do not change TTC null semantics, closing-speed
sign, or warning levels locally because downstream comparisons depend on them.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from statistics import median
from typing import Sequence


TTC_METHODS = (
    "finite_difference",
    "linear_regression",
    "theil_sen",
    "kalman_constant_velocity",
)


@dataclass(frozen=True, slots=True)
class DistanceObservation:
    timestamp_seconds: float
    distance_m: float

    def __post_init__(self) -> None:
        if not math.isfinite(self.timestamp_seconds) or self.timestamp_seconds < 0:
            raise ValueError("timestamp_seconds must be finite and non-negative")
        if not math.isfinite(self.distance_m) or self.distance_m <= 0:
            raise ValueError("distance_m must be finite and positive")


@dataclass(frozen=True, slots=True)
class TtcEstimate:
    distance_m: float
    relative_speed_mps: float
    ttc_seconds: float | None
    reason: str


def estimate_ttc(
    observations: Sequence[DistanceObservation],
    *,
    method: str = "linear_regression",
    closing_epsilon_mps: float = 0.05,
) -> TtcEstimate:
    """Estimate TTC with one of the four locked research baselines."""
    if len(observations) < 2:
        raise ValueError("at least two distance observations are required")
    if closing_epsilon_mps < 0:
        raise ValueError("closing_epsilon_mps must be non-negative")
    if any(
        current.timestamp_seconds <= previous.timestamp_seconds
        for previous, current in zip(observations, observations[1:])
    ):
        raise ValueError("observation timestamps must be strictly increasing")

    if method not in TTC_METHODS:
        raise ValueError(f"unsupported TTC method: {method}")

    times = [item.timestamp_seconds for item in observations]
    distances = [item.distance_m for item in observations]

    if method == "finite_difference":
        duration = times[-1] - times[-2]
        slope = (distances[-1] - distances[-2]) / duration
    elif method == "linear_regression":
        slope = _least_squares_slope(times, distances)
    elif method == "theil_sen":
        slope = median(
            (distances[right] - distances[left]) / (times[right] - times[left])
            for left in range(len(times) - 1)
            for right in range(left + 1, len(times))
        )
    else:
        slope = _kalman_velocity(times, distances)

    closing_speed = -slope
    current_distance = distances[-1]
    if closing_speed <= closing_epsilon_mps:
        return TtcEstimate(current_distance, closing_speed, None, "not_closing")
    return TtcEstimate(current_distance, closing_speed, current_distance / closing_speed, "closing")


def _least_squares_slope(times: Sequence[float], distances: Sequence[float]) -> float:
    mean_time = sum(times) / len(times)
    mean_distance = sum(distances) / len(distances)
    denominator = sum((time - mean_time) ** 2 for time in times)
    if denominator == 0:
        raise ValueError("observation timestamps must span a positive duration")
    return sum(
        (time - mean_time) * (distance - mean_distance)
        for time, distance in zip(times, distances, strict=True)
    ) / denominator


def _kalman_velocity(times: Sequence[float], distances: Sequence[float]) -> float:
    """Return the velocity state of a small 1-D constant-velocity Kalman filter."""
    position = distances[0]
    velocity = (distances[1] - distances[0]) / (times[1] - times[0])
    covariance = [[10.0, 0.0], [0.0, 10.0]]
    process_noise = 0.05
    measurement_noise = 1.0
    for index in range(1, len(times)):
        dt = times[index] - times[index - 1]
        position += velocity * dt
        p00 = covariance[0][0] + dt * (covariance[1][0] + covariance[0][1]) + dt * dt * covariance[1][1] + process_noise
        p01 = covariance[0][1] + dt * covariance[1][1]
        p10 = covariance[1][0] + dt * covariance[1][1]
        p11 = covariance[1][1] + process_noise
        innovation = distances[index] - position
        innovation_covariance = p00 + measurement_noise
        gain_position = p00 / innovation_covariance
        gain_velocity = p10 / innovation_covariance
        position += gain_position * innovation
        velocity += gain_velocity * innovation
        covariance = [
            [(1.0 - gain_position) * p00, (1.0 - gain_position) * p01],
            [p10 - gain_velocity * p00, p11 - gain_velocity * p01],
        ]
    return velocity


def classify_warning(
    *,
    distance_m: float,
    ttc_seconds: float | None,
    in_ego_path: bool,
    warning_ttc_seconds: float = 1.5,
    caution_ttc_seconds: float = 3.0,
    emergency_distance_m: float = 3.0,
) -> str:
    """Classify a deterministic baseline warning for controlled comparisons."""
    if distance_m <= 0 or not math.isfinite(distance_m):
        raise ValueError("distance_m must be finite and positive")
    if warning_ttc_seconds <= 0 or caution_ttc_seconds <= warning_ttc_seconds:
        raise ValueError("TTC thresholds must satisfy 0 < warning < caution")
    if emergency_distance_m <= 0:
        raise ValueError("emergency_distance_m must be positive")
    if not in_ego_path:
        return "safe"
    if distance_m <= emergency_distance_m:
        return "warning"
    if ttc_seconds is None:
        return "safe"
    if not math.isfinite(ttc_seconds) or ttc_seconds < 0:
        raise ValueError("ttc_seconds must be finite and non-negative or null")
    if ttc_seconds <= warning_ttc_seconds:
        return "warning"
    if ttc_seconds <= caution_ttc_seconds:
        return "caution"
    return "safe"


def compute_ttc_mae(
    predictions_seconds: Sequence[float | None],
    ground_truth_seconds: Sequence[float | None],
) -> dict[str, float | int]:
    """Compute TTC MAE where both predicted and oracle TTC are finite."""
    if len(predictions_seconds) != len(ground_truth_seconds):
        raise ValueError("predictions and ground truth must have identical lengths")
    pairs: list[tuple[float, float]] = []
    for predicted, expected in zip(predictions_seconds, ground_truth_seconds, strict=True):
        if predicted is None or expected is None:
            continue
        predicted_value, expected_value = float(predicted), float(expected)
        if not math.isfinite(predicted_value) or not math.isfinite(expected_value):
            continue
        if predicted_value < 0 or expected_value < 0:
            raise ValueError("TTC values must be non-negative")
        pairs.append((predicted_value, expected_value))
    if not pairs:
        raise ValueError("no finite TTC pairs are available")
    return {
        "count": len(pairs),
        "mae_seconds": sum(abs(predicted - expected) for predicted, expected in pairs) / len(pairs),
    }

--- RAW CONTENT END ---

---

=== START FILE: src/adas_baselines/detection/__init__.py ===
- **Đường dẫn**: `src/adas_baselines/detection/__init__.py`
- **Dung lượng**: 752 ký tự (752 bytes)
- **SHA-256**: `df47cf5a14ab1c9d239f7bcf52e30fa5fc05e622fd3b16ba5a004aa971f27d61`

--- RAW CONTENT BEGIN ---
"""Dependency-light object detection and tracking baseline scaffolding."""

from .bdd100k import BDD100K_CLASSES, ConversionResult, convert_bdd100k_json
from .config import DetectionConfigError, load_detection_config, validate_detection_config
from .external import (
    ExternalDependencyError,
    LocalWeightsError,
    ULTRALYTICS_CHECKPOINTS,
    UltralyticsByteTrackAdapter,
    UltralyticsDetectorAdapter,
)

__all__ = [
    "BDD100K_CLASSES",
    "ConversionResult",
    "DetectionConfigError",
    "ExternalDependencyError",
    "LocalWeightsError",
    "ULTRALYTICS_CHECKPOINTS",
    "UltralyticsByteTrackAdapter",
    "UltralyticsDetectorAdapter",
    "convert_bdd100k_json",
    "load_detection_config",
    "validate_detection_config",
]

--- RAW CONTENT END ---

---

=== START FILE: src/adas_baselines/detection/bdd100k.py ===
- **Đường dẫn**: `src/adas_baselines/detection/bdd100k.py`
- **Dung lượng**: 9338 ký tự (9338 bytes)
- **SHA-256**: `c9805ebd2b861876cfa6e2576b3a59576b280a4d10e4bc094d0359a0ba11cbc0`

--- RAW CONTENT BEGIN ---
"""Deterministic BDD100K detection JSON to YOLO label conversion.

LOCKED FOR FAIR COMPARISON: do not change class order, split-safety checks, or
coordinate conversion locally. Propose such changes to the whole team first.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
import math
from pathlib import Path, PurePosixPath
from typing import Any, Iterable, Mapping


BDD100K_CLASSES = (
    "pedestrian",
    "rider",
    "car",
    "truck",
    "bus",
    "train",
    "motorcycle",
    "bicycle",
    "traffic light",
    "traffic sign",
)
BDD100K_CLASS_TO_ID = {name: index for index, name in enumerate(BDD100K_CLASSES)}

# Canonical aliases from BDD100K raw labels to project standardized classes
BDD100K_CATEGORY_ALIASES = {
    "person": "pedestrian",
    "motor": "motorcycle",
    "bike": "bicycle",
}


@dataclass(frozen=True, slots=True)
class ConversionResult:
    labels_dir: Path
    manifest_path: Path
    report_path: Path


def validate_disjoint_manifests(manifests: Mapping[str, str | Path]) -> None:
    """Reject image membership overlap between generated dataset splits."""
    if not isinstance(manifests, Mapping) or len(manifests) < 2:
        raise ValueError("at least two named split manifests are required")
    owners: dict[str, tuple[str, str]] = {}
    for split, manifest_path in sorted(manifests.items()):
        if not isinstance(split, str) or not split.strip():
            raise ValueError("split names must be non-empty strings")
        payload = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
        images = payload.get("images") if isinstance(payload, Mapping) else None
        if not isinstance(images, list):
            raise ValueError(f"manifest for split {split!r} must contain an images array")
        for entry in images:
            if not isinstance(entry, Mapping):
                raise ValueError(f"manifest for split {split!r} contains an invalid image entry")
            relative = _safe_relative_name(entry.get("image")).as_posix()
            key = relative.casefold()
            if key in owners and owners[key][0] != split:
                previous_split, previous_name = owners[key]
                raise ValueError(
                    f"data leakage: image {previous_name} occurs in both {previous_split} and {split}"
                )
            owners[key] = (split, relative)


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _safe_relative_name(value: Any) -> PurePosixPath:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("BDD100K record name must be a non-empty string")
    name = PurePosixPath(value.replace("\\", "/"))
    if name.is_absolute() or ".." in name.parts:
        raise ValueError(f"BDD100K image name must be relative: {value!r}")
    return name


def _finite_number(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    number = float(value)
    return number if math.isfinite(number) else None


def _convert_box(
    box: Any,
    *,
    width: int,
    height: int,
) -> tuple[tuple[float, float, float, float] | None, bool]:
    if not isinstance(box, Mapping):
        return None, False
    values = [_finite_number(box.get(key)) for key in ("x1", "y1", "x2", "y2")]
    if any(value is None for value in values):
        return None, False
    x1, y1, x2, y2 = (float(value) for value in values)
    clipped = (
        min(max(x1, 0.0), float(width)),
        min(max(y1, 0.0), float(height)),
        min(max(x2, 0.0), float(width)),
        min(max(y2, 0.0), float(height)),
    )
    was_clipped = clipped != (x1, y1, x2, y2)
    x1, y1, x2, y2 = clipped
    if x2 <= x1 or y2 <= y1:
        return None, was_clipped
    return (
        ((x1 + x2) / 2.0) / width,
        ((y1 + y2) / 2.0) / height,
        (x2 - x1) / width,
        (y2 - y1) / height,
    ), was_clipped


def _load_records(path: Path) -> list[Mapping[str, Any]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, list) or any(not isinstance(record, Mapping) for record in payload):
        raise ValueError("BDD100K annotations must be a JSON array of objects")
    return payload


def convert_bdd100k_json(
    annotations_path: str | Path,
    image_root: str | Path,
    output_root: str | Path,
    *,
    image_size: tuple[int, int] = (1280, 720),
) -> ConversionResult:
    """Write YOLO labels plus deterministic metadata without copying source images."""
    annotations_path = Path(annotations_path)
    image_root = Path(image_root)
    output_root = Path(output_root)
    width, height = image_size
    if isinstance(width, bool) or isinstance(height, bool) or width <= 0 or height <= 0:
        raise ValueError("image_size must contain positive width and height")

    if output_root.exists() and any(output_root.iterdir()):
        raise FileExistsError(f"use a fresh output directory to avoid stale label leakage: {output_root}")

    records_by_name: dict[str, Mapping[str, Any]] = {}
    labels_by_path: dict[str, str] = {}
    for record in _load_records(annotations_path):
        name = _safe_relative_name(record.get("name")).as_posix()
        if name in records_by_name:
            raise ValueError(f"duplicate BDD100K image record: {name}")
        label_name = PurePosixPath(name).with_suffix(".txt").as_posix()
        if label_name in labels_by_path:
            raise ValueError(
                f"images {labels_by_path[label_name]!r} and {name!r} map to the same YOLO label: {label_name}"
            )
        records_by_name[name] = record
        labels_by_path[label_name] = name

    labels_dir = output_root / "labels"
    labels_dir.mkdir(parents=True, exist_ok=True)
    missing_images: list[str] = []
    images: list[dict[str, Any]] = []
    clipped_boxes = rejected_boxes = ignored_labels = 0

    for name in sorted(records_by_name):
        record = records_by_name[name]
        relative_image = Path(*PurePosixPath(name).parts)
        if not (image_root / relative_image).is_file():
            missing_images.append(name)
            continue
        labels = record.get("labels", [])
        if not isinstance(labels, list):
            raise ValueError(f"labels must be an array for image {name}")
        converted: list[tuple[int, float, float, float, float]] = []
        for label in labels:
            if not isinstance(label, Mapping):
                rejected_boxes += 1
                continue
            category = label.get("category")
            category = BDD100K_CATEGORY_ALIASES.get(category, category)
            if category not in BDD100K_CLASS_TO_ID:
                ignored_labels += 1
                continue
            normalized, was_clipped = _convert_box(label.get("box2d"), width=width, height=height)
            if normalized is None:
                rejected_boxes += 1
                continue
            clipped_boxes += int(was_clipped)
            converted.append((BDD100K_CLASS_TO_ID[category], *normalized))
        converted.sort()
        label_relative = relative_image.with_suffix(".txt")
        label_path = labels_dir / label_relative
        label_path.parent.mkdir(parents=True, exist_ok=True)
        content = "".join(
            f"{class_id} {cx:.6f} {cy:.6f} {box_width:.6f} {box_height:.6f}\n"
            for class_id, cx, cy, box_width, box_height in converted
        )
        label_path.write_text(content, encoding="utf-8", newline="\n")
        images.append(
            {
                "box_count": len(converted),
                "image": name,
                "label": (PurePosixPath("labels") / PurePosixPath(label_relative.as_posix())).as_posix(),
            }
        )

    manifest_path = output_root / "manifest.json"
    report_path = output_root / "report.json"
    _write_json(
        manifest_path,
        {
            "classes": list(BDD100K_CLASSES),
            "image_size": {"height": height, "width": width},
            "images": images,
            "schema_version": 1,
        },
    )
    _write_json(
        report_path,
        {
            "clipped_boxes": clipped_boxes,
            "converted_images": len(images),
            "ignored_labels": ignored_labels,
            "missing_images": missing_images,
            "rejected_boxes": rejected_boxes,
        },
    )
    return ConversionResult(labels_dir, manifest_path, report_path)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("annotations", type=Path)
    parser.add_argument("image_root", type=Path)
    parser.add_argument("output_root", type=Path)
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--height", type=int, default=720)
    return parser


def main(argv: Iterable[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    result = convert_bdd100k_json(
        args.annotations,
        args.image_root,
        args.output_root,
        image_size=(args.width, args.height),
    )
    print(result.report_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

--- RAW CONTENT END ---

---

=== START FILE: src/adas_baselines/detection/config.py ===
- **Đường dẫn**: `src/adas_baselines/detection/config.py`
- **Dung lượng**: 5020 ký tự (5020 bytes)
- **SHA-256**: `6f49732b8c50ee8251ee12809fd44923778e2f4a921339030a74439cd34ff5dc`

--- RAW CONTENT BEGIN ---
"""Dependency-free validation for detection experiment configs.

LOCKED FOR FAIR COMPARISON: approved models, dataset split, input size, seeds,
and shared budgets must not be changed for only one detector.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping


APPROVED_SMALL_CHECKPOINTS = {
    "YOLOv10n": "yolov10n.pt",
    "YOLOv10s": "yolov10s.pt",
    "YOLOv10m": "yolov10m.pt",
}


class DetectionConfigError(ValueError):
    """Raised when a detection experiment config is unsafe or inconsistent."""


def _positive_int(value: Any, field: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise DetectionConfigError(f"{field} must be a positive integer")
    return value


def validate_detection_config(config: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(config, Mapping):
        raise DetectionConfigError("config must be an object")
    phase = config.get("phase")
    if phase not in {"screening", "confirmation"}:
        raise DetectionConfigError("phase must be screening or confirmation")
    expected_dataset = {
        "name": "BDD100K",
        "train_manifest": "manifests/bdd100k_train.json",
        "validation_manifest": "manifests/bdd100k_val.json",
    }
    if config.get("dataset") != expected_dataset:
        raise DetectionConfigError("dataset split contract must use the fixed BDD100K train/validation manifests")
    training = config.get("training")
    candidates = config.get("candidates")
    if not isinstance(training, Mapping) or not isinstance(candidates, list) or not candidates:
        raise DetectionConfigError("training and non-empty candidates are required")

    expected = {"screening": (50, 10, 1), "confirmation": (100, 15, 3)}[phase]
    epochs = _positive_int(training.get("max_epochs"), "training.max_epochs")
    patience = _positive_int(training.get("patience"), "training.patience")
    imgsz = _positive_int(training.get("imgsz"), "training.imgsz")
    if training.get("augmentation_profile") != "shared_bdd100k_v1":
        raise DetectionConfigError("training.augmentation_profile must be shared_bdd100k_v1")
    seeds = training.get("seeds")
    if (epochs, patience, imgsz) != (expected[0], expected[1], 640):
        raise DetectionConfigError(f"{phase} must use epochs={expected[0]}, patience={expected[1]}, imgsz=640")
    if not isinstance(seeds, list) or len(seeds) != expected[2] or any(isinstance(seed, bool) or not isinstance(seed, int) for seed in seeds):
        raise DetectionConfigError(f"{phase} must define exactly {expected[2]} integer seed(s)")
    if len(set(seeds)) != len(seeds):
        raise DetectionConfigError("training seeds must be unique")

    effective_batches: set[int] = set()
    configured_models: set[str] = set()
    for index, candidate in enumerate(candidates):
        if not isinstance(candidate, Mapping):
            raise DetectionConfigError(f"candidates[{index}] must be an object")
        plan_name = candidate.get("plan_name")
        if plan_name not in APPROVED_SMALL_CHECKPOINTS:
            raise DetectionConfigError("candidates must contain exactly the approved small-model set")
        if plan_name in configured_models:
            raise DetectionConfigError(f"duplicate candidate: {plan_name}")
        configured_models.add(plan_name)
        checkpoint = candidate.get("checkpoint")
        if not isinstance(checkpoint, str) or not checkpoint.endswith(".pt") or "://" in checkpoint:
            raise DetectionConfigError(f"candidates[{index}].checkpoint must be a local .pt filename")
        expected_checkpoint = APPROVED_SMALL_CHECKPOINTS[plan_name]
        if checkpoint != expected_checkpoint:
            raise DetectionConfigError(f"{plan_name} must map to {expected_checkpoint}")
        if candidate.get("auto_download") is not False:
            raise DetectionConfigError(f"candidates[{index}].auto_download must be false")
        batch = _positive_int(candidate.get("batch"), f"candidates[{index}].batch")
        accumulate = _positive_int(candidate.get("accumulate"), f"candidates[{index}].accumulate")
        effective = _positive_int(candidate.get("effective_batch"), f"candidates[{index}].effective_batch")
        if batch * accumulate != effective:
            raise DetectionConfigError(f"candidates[{index}].effective_batch must equal batch * accumulate")
        effective_batches.add(effective)
    if len(effective_batches) != 1:
        raise DetectionConfigError("all candidates must use the same effective batch")
    if configured_models != set(APPROVED_SMALL_CHECKPOINTS):
        raise DetectionConfigError("candidates must contain exactly the approved small-model set")
    return dict(config)


def load_detection_config(path: str | Path) -> dict[str, Any]:
    """Load JSON-compatible YAML, keeping validation free of PyYAML."""
    config = json.loads(Path(path).read_text(encoding="utf-8"))
    return validate_detection_config(config)

--- RAW CONTENT END ---

---

=== START FILE: src/adas_baselines/detection/external.py ===
- **Đường dẫn**: `src/adas_baselines/detection/external.py`
- **Dung lượng**: 5790 ký tự (5790 bytes)
- **SHA-256**: `f946b982dffb9d0153f4aa98ee4aa978790cfb9a84cd0ee8deaea53b2a0af110`

--- RAW CONTENT BEGIN ---
"""Lazy, local-only adapters for optional Ultralytics detection and ByteTrack."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from importlib import import_module
import math
from pathlib import Path
from typing import Any

from adas_baselines.adapters import BaseAdapter
from adas_baselines.contracts import BBox, Detection, FrameRecord
from adas_baselines.detection.config import APPROVED_SMALL_CHECKPOINTS


ULTRALYTICS_CHECKPOINTS = APPROVED_SMALL_CHECKPOINTS


class ExternalDependencyError(RuntimeError):
    """Raised when an explicitly requested optional backend is unavailable."""


class LocalWeightsError(ValueError):
    """Raised instead of allowing a backend to download missing weights."""


def _tolist(value: Any) -> list[Any]:
    if value is None:
        return []
    if hasattr(value, "cpu"):
        value = value.cpu()
    if hasattr(value, "tolist"):
        return value.tolist()
    return list(value)


def _track_id(value: Any) -> str | None:
    if value is None:
        return None
    number = float(value)
    if number.is_integer():
        return str(int(number))
    return str(value)


def _normalize_results(results: Any, *, include_track_ids: bool) -> tuple[Detection, ...]:
    normalized: list[Detection] = []
    for result in results or ():
        boxes = getattr(result, "boxes", None)
        if boxes is None:
            continue
        coordinates = _tolist(getattr(boxes, "xyxy", None))
        confidences = _tolist(getattr(boxes, "conf", None))
        class_ids = _tolist(getattr(boxes, "cls", None))
        ids = _tolist(getattr(boxes, "id", None)) if include_track_ids else []
        names = getattr(result, "names", {})
        for index, (xyxy, confidence, class_id) in enumerate(zip(coordinates, confidences, class_ids, strict=True)):
            numeric_class_id = int(class_id)
            label = names.get(numeric_class_id, str(numeric_class_id)) if isinstance(names, dict) else names[numeric_class_id]
            track_id = _track_id(ids[index]) if index < len(ids) else None
            normalized.append(
                Detection(
                    str(label),
                    float(confidence),
                    BBox(*(float(coordinate) for coordinate in xyxy)),
                    track_id=track_id,
                    class_id=numeric_class_id,
                )
            )
    return tuple(normalized)


class UltralyticsDetectorAdapter(BaseAdapter):
    """Ultralytics inference adapter that never resolves a remote checkpoint."""

    name = "ultralytics-detection"

    def __init__(
        self,
        weights_path: str | Path,
        *,
        imgsz: int = 640,
        confidence: float = 0.25,
        device: str | None = None,
        model_factory: Callable[[str], Any] | None = None,
    ) -> None:
        super().__init__()
        if isinstance(imgsz, bool) or not isinstance(imgsz, int) or imgsz <= 0:
            raise ValueError("imgsz must be a positive integer")
        if (
            isinstance(confidence, bool)
            or not isinstance(confidence, (int, float))
            or not math.isfinite(float(confidence))
            or not 0 <= float(confidence) <= 1
        ):
            raise ValueError("confidence must be between 0 and 1")
        self.weights_path = Path(weights_path)
        self.imgsz = imgsz
        self.confidence = float(confidence)
        self.device = device
        self._model_factory = model_factory
        self._model: Any = None

    def _load(self) -> None:
        if not self.weights_path.is_file():
            raise LocalWeightsError(
                f"local weights not found: {self.weights_path}; download weights explicitly before loading"
            )
        factory = self._model_factory
        if factory is None:
            try:
                factory = import_module("ultralytics").YOLO
            except (ImportError, AttributeError) as error:
                raise ExternalDependencyError(
                    "ultralytics is optional; install envs/detection.yml to enable this adapter"
                ) from error
        self._model = factory(str(self.weights_path.resolve()))

    def _inference_kwargs(self, frame: Any) -> dict[str, Any]:
        kwargs = {"source": frame, "imgsz": self.imgsz, "conf": self.confidence, "verbose": False}
        if self.device is not None:
            kwargs["device"] = self.device
        return kwargs

    def _predict(self, frame: Any, *, frame_id: str, timestamp_seconds: float) -> FrameRecord:
        results = self._model.predict(**self._inference_kwargs(frame))
        return FrameRecord(frame_id, timestamp_seconds, detections=_normalize_results(results, include_track_ids=False))

    def _evaluate(self, records: Sequence[FrameRecord]) -> dict[str, Any]:
        return {
            "frames": len(records),
            "detections": sum(len(record.detections) for record in records),
        }

    def _close(self) -> None:
        self._model = None


class UltralyticsByteTrackAdapter(UltralyticsDetectorAdapter):
    """Optional Ultralytics ByteTrack adapter with canonical Detection output."""

    name = "ultralytics-bytetrack"

    def _predict(self, frame: Any, *, frame_id: str, timestamp_seconds: float) -> FrameRecord:
        kwargs = self._inference_kwargs(frame)
        kwargs.update({"tracker": "bytetrack.yaml", "persist": True})
        results = self._model.track(**kwargs)
        return FrameRecord(frame_id, timestamp_seconds, detections=_normalize_results(results, include_track_ids=True))

    def track(self, frame: Any, *, frame_id: str, timestamp_seconds: float) -> tuple[Detection, ...]:
        return self.predict(frame, frame_id=frame_id, timestamp_seconds=timestamp_seconds).detections

--- RAW CONTENT END ---

---

=== START FILE: src/adas_baselines/lane/__init__.py ===
- **Đường dẫn**: `src/adas_baselines/lane/__init__.py`
- **Dung lượng**: 1083 ký tự (1083 bytes)
- **SHA-256**: `19a12b16e2499119a022a423bc3b276d56c401484a7824ae1c8dbe59d7e367f1`

--- RAW CONTENT BEGIN ---
"""Lane-detection baselines and CULane integration helpers."""

from .canny_hough import CannyRoiHoughAdapter, segments_to_lane_estimate
from .culane import (
    CULANE_OFFICIAL_TEST_SPLITS,
    CULaneEvaluationReport,
    CULaneEvaluatorResult,
    CULaneManifest,
    CULaneOfficialEvaluator,
    CULaneParseError,
    CULaneSample,
    parse_culane_evaluator_output,
)
from .external import (
    CLRNetAdapter,
    LaneATTAdapter,
    RESAAdapter,
    UFLDAdapter,
    ExternalLaneAdapter,
    ExternalLaneConfig,
    ExternalLaneConfigError,
    load_external_lane_config,
)

__all__ = [
    "CLRNetAdapter",
    "CULANE_OFFICIAL_TEST_SPLITS",
    "CULaneEvaluationReport",
    "CULaneEvaluatorResult",
    "CULaneManifest",
    "CULaneOfficialEvaluator",
    "CULaneParseError",
    "CULaneSample",
    "CannyRoiHoughAdapter",
    "ExternalLaneAdapter",
    "ExternalLaneConfig",
    "ExternalLaneConfigError",
    "LaneATTAdapter",
    "RESAAdapter",
    "UFLDAdapter",
    "load_external_lane_config",
    "parse_culane_evaluator_output",
    "segments_to_lane_estimate",
]

--- RAW CONTENT END ---

---

=== START FILE: src/adas_baselines/lane/canny_hough.py ===
- **Đường dẫn**: `src/adas_baselines/lane/canny_hough.py`
- **Dung lượng**: 7108 ký tự (7108 bytes)
- **SHA-256**: `0336f81aca7d70a48d820c87a2bbe1290c05000002cb8e5ef15ce31bee8c752d`

--- RAW CONTENT BEGIN ---
"""Dependency-light Canny + ROI + probabilistic Hough lane baseline."""

from __future__ import annotations

from collections.abc import Iterable, Sequence
import importlib
import math
from time import perf_counter
from typing import Any

from adas_baselines.adapters import BaseAdapter
from adas_baselines.contracts import FrameRecord, LaneEstimate, LanePoint, Timing


def _is_sequence_like(value: Any) -> bool:
    return not isinstance(value, (str, bytes)) and hasattr(value, "__len__") and hasattr(value, "__getitem__")


def _flatten_segment(segment: Any) -> tuple[float, float, float, float]:
    while _is_sequence_like(segment) and len(segment) == 1:
        segment = segment[0]
    if (
        _is_sequence_like(segment)
        and len(segment) == 2
        and all(_is_sequence_like(point) and len(point) == 2 for point in segment)
    ):
        segment = (*segment[0], *segment[1])
    if not _is_sequence_like(segment) or len(segment) != 4:
        raise ValueError("each Hough segment must contain x1, y1, x2, y2")
    return tuple(float(value) for value in segment)  # type: ignore[return-value]


def _fit_side(
    lines: list[tuple[float, float, float, float]], *, y_bottom: float, y_top: float, width: int, height: int
) -> tuple[LanePoint, ...]:
    if not lines:
        return ()
    weighted_slopes: list[tuple[float, float, float]] = []
    for x1, y1, x2, y2 in lines:
        dx = x2 - x1
        if abs(dx) < 1e-9:
            continue
        slope = (y2 - y1) / dx
        intercept = y1 - slope * x1
        weight = math.hypot(dx, y2 - y1)
        weighted_slopes.append((slope, intercept, weight))
    if not weighted_slopes:
        return ()
    total_weight = sum(item[2] for item in weighted_slopes)
    slope = sum(item[0] * item[2] for item in weighted_slopes) / total_weight
    intercept = sum(item[1] * item[2] for item in weighted_slopes) / total_weight
    if abs(slope) < 1e-9:
        return ()

    def point_at(y: float) -> LanePoint:
        x = min(max((y - intercept) / slope, 0.0), width - 1.0)
        return LanePoint(x / (width - 1), y / (height - 1))

    return (point_at(y_bottom), point_at(y_top))


def segments_to_lane_estimate(
    segments: Iterable[Any] | None, *, width: int, height: int, roi_top: float = 0.6, minimum_abs_slope: float = 0.3
) -> LaneEstimate:
    """Aggregate raw Hough segments into normalized left/right lane endpoints."""
    if width < 2 or height < 2:
        raise ValueError("width and height must both be at least 2")
    if not 0.0 < roi_top < 1.0:
        raise ValueError("roi_top must be between 0 and 1")
    center = (width - 1) / 2
    left: list[tuple[float, float, float, float]] = []
    right: list[tuple[float, float, float, float]] = []
    for raw_segment in (() if segments is None else segments):
        line = _flatten_segment(raw_segment)
        x1, y1, x2, y2 = line
        dx = x2 - x1
        if abs(dx) < 1e-9:
            continue
        slope = (y2 - y1) / dx
        midpoint = (x1 + x2) / 2
        if abs(slope) < minimum_abs_slope:
            continue
        if slope < 0 and midpoint < center:
            left.append(line)
        elif slope > 0 and midpoint > center:
            right.append(line)
    y_bottom = float(height - 1)
    y_top = round((height - 1) * roi_top)
    left_points = _fit_side(left, y_bottom=y_bottom, y_top=y_top, width=width, height=height)
    right_points = _fit_side(right, y_bottom=y_bottom, y_top=y_top, width=width, height=height)
    detected_sides = int(bool(left_points)) + int(bool(right_points))
    return LaneEstimate(left=left_points, right=right_points, confidence=detected_sides / 2)


class CannyRoiHoughAdapter(BaseAdapter):
    """Runnable classical lane detector; OpenCV is loaded only when requested."""

    name = "canny-roi-hough"

    def __init__(
        self,
        *,
        canny_low: int = 50,
        canny_high: int = 150,
        roi_top: float = 0.6,
        hough_threshold: int = 25,
        min_line_length: int = 20,
        max_line_gap: int = 30,
    ) -> None:
        super().__init__()
        if canny_low < 0 or canny_high <= canny_low:
            raise ValueError("Canny thresholds must satisfy 0 <= low < high")
        if not 0.0 < roi_top < 1.0:
            raise ValueError("roi_top must be between 0 and 1")
        self.canny_low = canny_low
        self.canny_high = canny_high
        self.roi_top = roi_top
        self.hough_threshold = hough_threshold
        self.min_line_length = min_line_length
        self.max_line_gap = max_line_gap
        self._cv2: Any = None
        self._np: Any = None

    def _load(self) -> None:
        try:
            self._cv2 = importlib.import_module("cv2")
            self._np = importlib.import_module("numpy")
        except ModuleNotFoundError as exc:
            raise RuntimeError(
                "CannyRoiHoughAdapter requires optional dependencies; install "
                "'opencv-python' and 'numpy' (or use envs/lane.yml)."
            ) from exc

    def _predict(self, frame: Any, *, frame_id: str, timestamp_seconds: float) -> FrameRecord:
        if not hasattr(frame, "shape") or len(frame.shape) not in (2, 3):
            raise TypeError("frame must be a grayscale or BGR image array")
        height, width = int(frame.shape[0]), int(frame.shape[1])
        start = perf_counter()
        gray = frame if len(frame.shape) == 2 else self._cv2.cvtColor(frame, self._cv2.COLOR_BGR2GRAY)
        blurred = self._cv2.GaussianBlur(gray, (5, 5), 0)
        edges = self._cv2.Canny(blurred, self.canny_low, self.canny_high)
        mask = self._np.zeros_like(edges)
        top_y = int(round((height - 1) * self.roi_top))
        vertices = self._np.array(
            [[(0, height - 1), (int(width * 0.42), top_y), (int(width * 0.58), top_y), (width - 1, height - 1)]],
            dtype=self._np.int32,
        )
        self._cv2.fillPoly(mask, vertices, 255)
        roi_edges = self._cv2.bitwise_and(edges, mask)
        preprocess_ms = (perf_counter() - start) * 1000

        inference_start = perf_counter()
        segments = self._cv2.HoughLinesP(
            roi_edges,
            1,
            self._np.pi / 180,
            threshold=self.hough_threshold,
            minLineLength=self.min_line_length,
            maxLineGap=self.max_line_gap,
        )
        inference_ms = (perf_counter() - inference_start) * 1000

        postprocess_start = perf_counter()
        lanes = segments_to_lane_estimate(segments, width=width, height=height, roi_top=self.roi_top)
        postprocess_ms = (perf_counter() - postprocess_start) * 1000
        return FrameRecord(
            frame_id=frame_id,
            timestamp_seconds=timestamp_seconds,
            lanes=lanes,
            timing=Timing(preprocess_ms, inference_ms, postprocess_ms),
        )

    def _evaluate(self, records: Sequence[FrameRecord]) -> dict[str, Any]:
        raise RuntimeError("Use CULaneOfficialEvaluator for benchmark metrics; no proxy metric is calculated.")

    def _close(self) -> None:
        self._cv2 = None
        self._np = None

--- RAW CONTENT END ---

---

=== START FILE: src/adas_baselines/lane/culane.py ===
- **Đường dẫn**: `src/adas_baselines/lane/culane.py`
- **Dung lượng**: 8066 ký tự (8066 bytes)
- **SHA-256**: `85a3db60e926097b0d36e3085ed26d6fe48810a820cb083ecfe3465ba5adcd05`

--- RAW CONTENT BEGIN ---
"""Parsers and a subprocess wrapper for the official CULane evaluator.

LOCKED FOR FAIR COMPARISON: do not redefine official splits, scenario names, or
metric interpretation inside one experiment.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
import subprocess
from typing import Iterator, Sequence


CULANE_OFFICIAL_TEST_SPLITS = {
    "normal": Path("list/test_split/test0_normal.txt"),
    "crowd": Path("list/test_split/test1_crowd.txt"),
    "highlight": Path("list/test_split/test2_hlight.txt"),
    "shadow": Path("list/test_split/test3_shadow.txt"),
    "no_line": Path("list/test_split/test4_noline.txt"),
    "arrow": Path("list/test_split/test5_arrow.txt"),
    "curve": Path("list/test_split/test6_curve.txt"),
    "crossroad": Path("list/test_split/test7_cross.txt"),
    "night": Path("list/test_split/test8_night.txt"),
}


class CULaneParseError(ValueError):
    """Raised when an official CULane text artifact has an invalid shape."""


@dataclass(frozen=True, slots=True)
class CULaneSample:
    image_path: Path
    segmentation_path: Path | None = None
    lane_presence: tuple[int, ...] = ()


def _dataset_path(value: str, dataset_root: Path | None) -> Path:
    relative = Path(value.lstrip("/\\"))
    return relative if dataset_root is None else dataset_root / relative


@dataclass(frozen=True, slots=True)
class CULaneManifest(Sequence[CULaneSample]):
    samples: tuple[CULaneSample, ...]
    source: Path
    dataset_root: Path | None = None

    @classmethod
    def from_official_list(cls, path: str | Path, *, dataset_root: str | Path | None = None) -> "CULaneManifest":
        source = Path(path)
        root = None if dataset_root is None else Path(dataset_root)
        samples: list[CULaneSample] = []
        for line_number, raw_line in enumerate(source.read_text(encoding="utf-8").splitlines(), start=1):
            stripped = raw_line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            fields = stripped.split()
            if len(fields) == 1:
                samples.append(CULaneSample(_dataset_path(fields[0], root)))
                continue
            if len(fields) != 6:
                raise CULaneParseError(
                    f"{source}:{line_number}: expected image, label, and exactly four lane flags"
                )
            try:
                flags = tuple(int(value) for value in fields[2:])
            except ValueError as exc:
                raise CULaneParseError(f"{source}:{line_number}: lane flags must be integers") from exc
            if not flags or any(flag not in (0, 1) for flag in flags):
                raise CULaneParseError(f"{source}:{line_number}: lane flags must be 0 or 1")
            samples.append(
                CULaneSample(
                    image_path=_dataset_path(fields[0], root),
                    segmentation_path=_dataset_path(fields[1], root),
                    lane_presence=flags,
                )
            )
        return cls(tuple(samples), source=source, dataset_root=root)

    def __len__(self) -> int:
        return len(self.samples)

    def __getitem__(self, index):
        return self.samples[index]

    def __iter__(self) -> Iterator[CULaneSample]:
        return iter(self.samples)


@dataclass(frozen=True, slots=True)
class CULaneEvaluatorResult:
    precision: float | None
    recall: float | None
    f_measure: float | None
    true_positives: int | None
    false_positives: int | None
    false_negatives: int | None
    raw_output: str

    def to_dict(self) -> dict[str, float | int | str | None]:
        return {
            "precision": self.precision,
            "recall": self.recall,
            "f_measure": self.f_measure,
            "true_positives": self.true_positives,
            "false_positives": self.false_positives,
            "false_negatives": self.false_negatives,
            "raw_output": self.raw_output,
        }


def _float_metric(text: str, labels: str) -> float | None:
    match = re.search(rf"(?:{labels})\s*[:=]\s*([0-9]+(?:\.[0-9]+)?)\s*(%)?", text, re.IGNORECASE)
    if not match:
        return None
    value = float(match.group(1))
    return value / 100 if match.group(2) else value


def _count_metric(text: str, label: str) -> int | None:
    match = re.search(rf"\b{label}\s*[:=]\s*(\d+)\b", text, re.IGNORECASE)
    return None if not match else int(match.group(1))


def parse_culane_evaluator_output(text: str) -> CULaneEvaluatorResult:
    """Extract values printed by the official evaluator without deriving substitutes."""
    result = CULaneEvaluatorResult(
        precision=_float_metric(text, "precision"),
        recall=_float_metric(text, "recall"),
        f_measure=_float_metric(text, r"F(?:-?measure|1(?:[-_ ]?score)?)"),
        true_positives=_count_metric(text, "tp"),
        false_positives=_count_metric(text, "fp"),
        false_negatives=_count_metric(text, "fn"),
        raw_output=text,
    )
    for name, value in (
        ("precision", result.precision),
        ("recall", result.recall),
        ("f_measure", result.f_measure),
    ):
        if value is not None and not 0.0 <= value <= 1.0:
            raise CULaneParseError(f"{name} must be between 0 and 1")
    if all(
        value is None
        for value in (
            result.precision,
            result.recall,
            result.f_measure,
            result.true_positives,
            result.false_positives,
            result.false_negatives,
        )
    ):
        raise CULaneParseError("text does not contain recognized official CULane evaluator fields")
    return result


@dataclass(frozen=True, slots=True)
class CULaneEvaluationReport:
    """Per-scenario official outputs plus an optional official aggregate."""

    scenarios: dict[str, CULaneEvaluatorResult]
    aggregate: CULaneEvaluatorResult | None = None

    @classmethod
    def from_outputs(cls, outputs: dict[str, str]) -> "CULaneEvaluationReport":
        if not outputs:
            raise CULaneParseError("at least one official CULane evaluator output is required")
        unknown = set(outputs) - set(CULANE_OFFICIAL_TEST_SPLITS) - {"aggregate"}
        if unknown:
            raise CULaneParseError(f"unknown CULane scenario names: {', '.join(sorted(unknown))}")
        aggregate_text = outputs.get("aggregate")
        scenarios = {
            name: parse_culane_evaluator_output(text)
            for name, text in outputs.items()
            if name != "aggregate"
        }
        return cls(
            scenarios=scenarios,
            aggregate=None if aggregate_text is None else parse_culane_evaluator_output(aggregate_text),
        )

    def to_dict(self) -> dict[str, object]:
        return {
            "scenarios": {name: result.to_dict() for name, result in self.scenarios.items()},
            "aggregate": None if self.aggregate is None else self.aggregate.to_dict(),
        }


@dataclass(frozen=True, slots=True)
class CULaneOfficialEvaluator:
    executable: Path
    command: tuple[str, ...]
    working_directory: Path | None = None

    def build_command(self, **paths: str | Path) -> list[str]:
        values = {name: str(Path(value).resolve()) for name, value in paths.items()}
        values["executable"] = str(self.executable.resolve())
        try:
            return [part.format_map(values) for part in self.command]
        except KeyError as exc:
            raise ValueError(f"missing evaluator command value: {exc.args[0]}") from exc

    def run(self, **paths: str | Path) -> CULaneEvaluatorResult:
        if not self.executable.is_file():
            raise FileNotFoundError(f"CULane evaluator executable not found: {self.executable}")
        completed = subprocess.run(
            self.build_command(**paths),
            cwd=self.working_directory,
            check=True,
            capture_output=True,
            text=True,
        )
        return parse_culane_evaluator_output(completed.stdout + completed.stderr)

--- RAW CONTENT END ---

---

=== START FILE: src/adas_baselines/lane/external.py ===
- **Đường dẫn**: `src/adas_baselines/lane/external.py`
- **Dung lượng**: 7647 ký tự (7647 bytes)
- **SHA-256**: `2e107370194044bfc7face5f4e906e9707fbb01e0da4a43306144c9d59a5b469`

--- RAW CONTENT BEGIN ---
"""Configuration-only adapters for official external lane repositories."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from string import Formatter
from typing import Any, Mapping

from adas_baselines.adapters import BaseAdapter


class ExternalLaneConfigError(ValueError):
    """Raised when external repository metadata is incomplete or invalid."""


@dataclass(frozen=True, slots=True)
class SetupIssue:
    field: str
    message: str


@dataclass(frozen=True, slots=True)
class ExternalLaneConfig:
    name: str
    paper_url: str
    official_repo_url: str
    revision: str
    revision_status: str
    repository_path: Path | None
    checkpoint_path: Path | None
    command: tuple[str, ...]
    expected_output: Mapping[str, Any]
    readiness_status: str = "configured"


_FIELDS = {
    "name",
    "kind",
    "paper_url",
    "official_repo_url",
    "revision",
    "repository_path",
    "checkpoint_path",
    "command",
    "expected_output",
    "readiness",
    "notes",
}


def load_external_lane_config(path: str | Path) -> ExternalLaneConfig:
    """Load JSON-compatible YAML so the baseline has no mandatory YAML dependency."""
    source = Path(path)
    try:
        data = json.loads(source.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ExternalLaneConfigError(f"cannot load {source}: {exc}") from exc
    if not isinstance(data, dict):
        raise ExternalLaneConfigError("external lane config must be an object")
    unknown = set(data) - _FIELDS
    required = _FIELDS - {"kind", "notes", "readiness"}
    missing = required - set(data)
    if unknown or missing:
        raise ExternalLaneConfigError(f"invalid config keys; unknown={sorted(unknown)}, missing={sorted(missing)}")
    revision = data["revision"]
    if not isinstance(revision, dict) or set(revision) != {"value", "status"}:
        raise ExternalLaneConfigError("revision must contain exactly value and status")
    if revision["status"] not in {"pinned", "placeholder"}:
        raise ExternalLaneConfigError("revision.status must be pinned or placeholder")
    expected = data["expected_output"]
    if not isinstance(expected, dict) or expected.get("format") != "culane_lines":
        raise ExternalLaneConfigError("expected_output.format must be culane_lines")
    readiness = data.get("readiness", {"status": "configured"})
    if not isinstance(readiness, dict) or readiness.get("status") not in {"blocked", "configured"}:
        raise ExternalLaneConfigError("readiness.status must be blocked or configured")

    def optional_path(value: Any) -> Path | None:
        if value in (None, ""):
            return None
        candidate = Path(value)
        return candidate if candidate.is_absolute() else (source.parent / candidate).resolve()

    command = data["command"]
    if not isinstance(command, list) or any(not isinstance(part, str) or not part for part in command):
        raise ExternalLaneConfigError("command must be a list of non-empty strings")
    for key in ("name", "paper_url", "official_repo_url"):
        if not isinstance(data[key], str) or not data[key].strip():
            raise ExternalLaneConfigError(f"{key} must be a non-empty string")
    return ExternalLaneConfig(
        name=data["name"],
        paper_url=data["paper_url"],
        official_repo_url=data["official_repo_url"],
        revision=revision["value"],
        revision_status=revision["status"],
        repository_path=optional_path(data["repository_path"]),
        checkpoint_path=optional_path(data["checkpoint_path"]),
        command=tuple(command),
        expected_output=dict(expected),
        readiness_status=readiness["status"],
    )


class ExternalLaneAdapter(BaseAdapter):
    """Validates an upstream checkout but never downloads or copies upstream code."""

    name = "external-lane"

    def __init__(self, config: ExternalLaneConfig) -> None:
        super().__init__()
        self.config = config
        self.name = config.name

    def validate_local(self) -> tuple[SetupIssue, ...]:
        """Report readiness using local metadata only; never fetch or execute anything."""
        issues: list[SetupIssue] = []
        if self.config.revision_status != "pinned" or self.config.revision.startswith("TODO_"):
            issues.append(SetupIssue("revision", "pin a reviewed upstream commit or tag before use"))
        if self.config.repository_path is None or not self.config.repository_path.is_dir():
            issues.append(SetupIssue("repository_path", "set repository_path to an existing upstream checkout"))
        if self.config.checkpoint_path is None or not self.config.checkpoint_path.is_file():
            issues.append(SetupIssue("checkpoint_path", "set checkpoint_path to an existing model checkpoint"))
        if not self.config.command:
            issues.append(SetupIssue("command", "configure an explicit upstream inference command"))
        elif any(part.casefold().startswith(("http://", "https://")) for part in self.config.command):
            issues.append(SetupIssue("command", "remote command tokens are not allowed; use local executables and files"))
        else:
            placeholders = {
                field_name
                for part in self.config.command
                for _, field_name, _, _ in Formatter().parse(part)
                if field_name is not None
            }
            required = {"checkpoint", "input", "output"}
            missing = required - placeholders
            unsupported = placeholders - required - {"repo"}
            if missing or unsupported:
                detail = []
                if missing:
                    detail.append(f"missing {', '.join('{' + name + '}' for name in sorted(missing))}")
                if unsupported:
                    detail.append(f"unsupported {', '.join('{' + name + '}' for name in sorted(unsupported))}")
                issues.append(SetupIssue("command", "; ".join(detail)))
        return tuple(issues)

    def validate_setup(self) -> tuple[SetupIssue, ...]:
        """Backward-compatible alias for validate_local()."""
        return self.validate_local()

    def build_command(self, *, input_path: str | Path, output_path: str | Path) -> list[str]:
        self._require_loaded()
        issues = self.validate_local()
        if issues:
            details = "; ".join(f"{issue.field}: {issue.message}" for issue in issues)
            raise ExternalLaneConfigError(details)
        values = {
            "repo": str(self.config.repository_path.resolve()),
            "checkpoint": str(self.config.checkpoint_path.resolve()),
            "input": str(Path(input_path).resolve()),
            "output": str(Path(output_path).resolve()),
        }
        try:
            return [part.format_map(values) for part in self.config.command]
        except KeyError as exc:
            raise ExternalLaneConfigError(f"unsupported command placeholder: {exc.args[0]}") from exc

    def _load(self) -> None:
        issues = self.validate_local()
        if issues:
            raise ExternalLaneConfigError("; ".join(f"{item.field}: {item.message}" for item in issues))

    def _predict(self, frame, *, frame_id: str, timestamp_seconds: float):
        raise RuntimeError("External lane adapters are batch command wrappers; call build_command() explicitly.")


class UFLDAdapter(ExternalLaneAdapter):
    pass


class LaneATTAdapter(ExternalLaneAdapter):
    pass


class RESAAdapter(ExternalLaneAdapter):
    pass


class CLRNetAdapter(ExternalLaneAdapter):
    pass

--- RAW CONTENT END ---

---

=== START FILE: src/adas_baselines/manifests.py ===
- **Đường dẫn**: `src/adas_baselines/manifests.py`
- **Dung lượng**: 3390 ký tự (3390 bytes)
- **SHA-256**: `f8dab87dbced9ae5ba284f8365bfb494dd9d92e04dcdc3734d58b5726e23adaf`

--- RAW CONTENT BEGIN ---
"""Deterministic hashing and run-manifest helpers."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from .contracts import ExperimentContext, RunManifest, ValidationError, _relative_path


def sha256_file(path: str | Path, *, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_run_manifest(
    root: str | Path,
    *,
    run_id: str,
    created_at: str,
    adapter: str,
    source: str,
    artifacts: dict[str, str],
    experiment: ExperimentContext,
    metadata: dict[str, Any] | None = None,
) -> RunManifest:
    base = Path(root).resolve()
    if not isinstance(artifacts, dict) or any(not isinstance(name, str) for name in artifacts):
        raise ValidationError("artifacts must be an object with string keys")
    normalized_artifacts = {
        name: _relative_path(relative_path, f"artifacts[{name!r}]")
        for name, relative_path in artifacts.items()
    }
    hashes: dict[str, str] = {}
    for relative_path in sorted(set(normalized_artifacts.values())):
        path = (base / Path(*Path(relative_path).parts)).resolve()
        if not path.is_relative_to(base):
            raise ValidationError(f"artifact resolves outside root: {relative_path}")
        if not path.is_file():
            raise FileNotFoundError(path)
        hashes[relative_path] = sha256_file(path)
    return RunManifest(
        run_id,
        created_at,
        adapter,
        source,
        dict(sorted(normalized_artifacts.items())),
        hashes,
        experiment,
        metadata={} if metadata is None else metadata,
    )


def build_manifest(
    root: str | Path,
    *,
    run_id: str,
    created_at: str,
    adapter: str,
    source: str,
    artifacts: dict[str, str],
    experiment: ExperimentContext,
    metadata: dict[str, Any] | None = None,
) -> RunManifest:
    """Backward-compatible name for :func:`build_run_manifest`."""
    return build_run_manifest(
        root,
        run_id=run_id,
        created_at=created_at,
        adapter=adapter,
        source=source,
        artifacts=artifacts,
        experiment=experiment,
        metadata=metadata,
    )


def write_manifest(path: str | Path, manifest: RunManifest) -> Path:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        json.dumps(manifest.to_dict(), indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    return destination


def load_manifest(path: str | Path) -> RunManifest:
    with Path(path).open(encoding="utf-8") as stream:
        return RunManifest.from_dict(json.load(stream))


def validate_manifest_files(path: str | Path) -> list[str]:
    manifest_path = Path(path)
    manifest = load_manifest(manifest_path)
    errors: list[str] = []
    for relative_path, expected_hash in sorted(manifest.file_hashes.items()):
        artifact = manifest_path.parent / relative_path
        if not artifact.is_file():
            errors.append(f"missing file: {relative_path}")
        elif sha256_file(artifact) != expected_hash:
            errors.append(f"hash mismatch: {relative_path}")
    return errors

--- RAW CONTENT END ---

---

=== START FILE: src/adas_baselines/metrics.py ===
- **Đường dẫn**: `src/adas_baselines/metrics.py`
- **Dung lượng**: 2073 ký tự (2073 bytes)
- **SHA-256**: `eebd613b333eb2f836e5b75f31d7e169c95ba12680a5e48e1ad51c7aa3a9ff0d`

--- RAW CONTENT BEGIN ---
"""Small deterministic metric helpers for frame artifact summaries."""

from __future__ import annotations

from collections.abc import Iterable
from statistics import fmean
from typing import Any

from .contracts import FrameRecord


def _percentile(values: list[float], percentile: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    position = (len(ordered) - 1) * percentile
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    fraction = position - lower
    return ordered[lower] + (ordered[upper] - ordered[lower]) * fraction


def summarize_records(records: Iterable[FrameRecord]) -> dict[str, Any]:
    items = list(records)
    if any(not isinstance(record, FrameRecord) for record in items):
        raise TypeError("records must contain FrameRecord values")
    ttc = [record.risk.ttc_seconds for record in items if record.risk is not None and record.risk.ttc_seconds is not None]
    total_ms = [record.timing.total_ms for record in items]
    fps = [record.timing.fps for record in items if record.timing.fps is not None]
    peak_vram = [record.timing.peak_vram_mb for record in items if record.timing.peak_vram_mb is not None]
    levels: dict[str, int] = {}
    for record in items:
        if record.risk is not None:
            levels[record.risk.level] = levels.get(record.risk.level, 0) + 1
    return {
        "frame_count": len(items),
        "detection_count": sum(len(record.detections) for record in items),
        "risk_levels": dict(sorted(levels.items())),
        "ttc": {
            "count": len(ttc),
            "min_seconds": min(ttc) if ttc else None,
            "mean_seconds": fmean(ttc) if ttc else None,
        },
        "timing": {
            "mean_total_ms": fmean(total_ms) if total_ms else None,
            "p95_total_ms": _percentile(total_ms, 0.95),
            "max_total_ms": max(total_ms) if total_ms else None,
            "mean_fps": fmean(fps) if fps else None,
            "peak_vram_mb": max(peak_vram) if peak_vram else None,
        },
    }

--- RAW CONTENT END ---

---

=== START FILE: src/adas_baselines/notebook_smoke.py ===
- **Đường dẫn**: `src/adas_baselines/notebook_smoke.py`
- **Dung lượng**: 1590 ký tự (1590 bytes)
- **SHA-256**: `17d254d34631e755c25cb03a1dd87cf41078fd84f5fb5733e9d0a85d34d5f177`

--- RAW CONTENT BEGIN ---
"""Dependency-free smoke execution for tutorial notebooks."""

from __future__ import annotations

from dataclasses import dataclass
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class NotebookSmokeResult:
    """Summary returned after all notebook code cells execute successfully."""

    path: Path
    code_cells: int


def run_notebook(path: str | Path) -> NotebookSmokeResult:
    """Execute code cells in order without requiring Jupyter or nbconvert."""

    notebook_path = Path(path)
    with notebook_path.open(encoding="utf-8") as stream:
        notebook: dict[str, Any] = json.load(stream)

    namespace: dict[str, Any] = {
        "__name__": "__notebook_smoke__",
        "__file__": str(notebook_path),
    }
    code_cells = 0
    captured_output = StringIO()
    with redirect_stdout(captured_output), redirect_stderr(captured_output):
        for cell_index, cell in enumerate(notebook.get("cells", []), 1):
            if cell.get("cell_type") != "code":
                continue
            source = cell.get("source", "")
            if isinstance(source, list):
                source = "".join(source)
            if not isinstance(source, str):
                raise TypeError(f"notebook cell {cell_index} source must be a string or list of strings")
            exec(compile(source, f"{notebook_path}#cell-{cell_index}", "exec"), namespace)
            code_cells += 1

    return NotebookSmokeResult(path=notebook_path, code_cells=code_cells)

--- RAW CONTENT END ---

---

=== START FILE: src/adas_baselines/pipeline.py ===
- **Đường dẫn**: `src/adas_baselines/pipeline.py`
- **Dung lượng**: 3832 ký tự (3832 bytes)
- **SHA-256**: `4875bc32649079f1eb7c12464a0e0070aab9d64a57be1f8fb20408278a307195`

--- RAW CONTENT BEGIN ---
"""Contract-based integration pipeline for deterministic video replay.

DO NOT EDIT in an individual track. Track-specific code must adapt its output to
this integration boundary instead of changing the boundary locally.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from .adapters import BaseAdapter
from .contracts import FrameRecord, Timing


class IntegratedPipeline:
    """Run independent track adapters and merge their canonical frame outputs."""

    def __init__(self, adapters: Sequence[BaseAdapter]) -> None:
        if not adapters or any(not isinstance(adapter, BaseAdapter) for adapter in adapters):
            raise TypeError("adapters must be a non-empty sequence of BaseAdapter values")
        self.adapters = tuple(adapters)
        self._loaded = False

    def load(self) -> IntegratedPipeline:
        if self._loaded:
            return self
        loaded: list[BaseAdapter] = []
        try:
            for adapter in self.adapters:
                adapter.load()
                loaded.append(adapter)
        except BaseException:
            for adapter in reversed(loaded):
                adapter.close()
            raise
        self._loaded = True
        return self

    def process(self, frame: Any, *, frame_id: str, timestamp_seconds: float) -> FrameRecord:
        if not self._loaded:
            raise RuntimeError("pipeline must be loaded before processing frames")
        records = [
            adapter.predict(frame, frame_id=frame_id, timestamp_seconds=timestamp_seconds)
            for adapter in self.adapters
        ]
        return merge_frame_records(records)

    def close(self) -> None:
        for adapter in reversed(self.adapters):
            adapter.close()
        self._loaded = False

    def __enter__(self) -> IntegratedPipeline:
        return self.load()

    def __exit__(self, exc_type: Any, exc: BaseException | None, traceback: Any) -> None:
        self.close()


def merge_frame_records(records: Sequence[FrameRecord]) -> FrameRecord:
    """Merge non-overlapping track outputs for one frame and sum sequential latency."""
    if not records or any(not isinstance(record, FrameRecord) for record in records):
        raise TypeError("records must be a non-empty sequence of FrameRecord values")
    frame_id = records[0].frame_id
    timestamp = records[0].timestamp_seconds
    if any(record.frame_id != frame_id or record.timestamp_seconds != timestamp for record in records[1:]):
        raise ValueError("all track records must identify the same frame and timestamp")

    def unique(field: str):
        values = [getattr(record, field) for record in records if getattr(record, field) is not None]
        if len(values) > 1:
            raise ValueError(f"multiple adapters produced conflicting {field} output")
        return values[0] if values else None

    preprocess_ms = sum(record.timing.preprocess_ms for record in records)
    inference_ms = sum(record.timing.inference_ms for record in records)
    postprocess_ms = sum(record.timing.postprocess_ms for record in records)
    total_ms = preprocess_ms + inference_ms + postprocess_ms
    peak_values = [record.timing.peak_vram_mb for record in records if record.timing.peak_vram_mb is not None]
    timing = Timing(
        preprocess_ms,
        inference_ms,
        postprocess_ms,
        total_ms,
        fps=None if total_ms == 0 else 1000.0 / total_ms,
        peak_vram_mb=max(peak_values) if peak_values else None,
    )
    return FrameRecord(
        frame_id=frame_id,
        timestamp_seconds=timestamp,
        lanes=unique("lanes"),
        detections=tuple(detection for record in records for detection in record.detections),
        depth=unique("depth"),
        risk=unique("risk"),
        timing=timing,
    )

--- RAW CONTENT END ---

---

=== START FILE: tests/depth/test_external_kitti_carla.py ===
- **Đường dẫn**: `tests/depth/test_external_kitti_carla.py`
- **Dung lượng**: 7861 ký tự (7861 bytes)
- **SHA-256**: `c846d11f4d34e165e78bf1fc482c0e116cca98fcf124fe3ee7a5b62477d48607`

--- RAW CONTENT BEGIN ---
import json
from pathlib import Path
import tempfile
import unittest

from adas_baselines.depth.carla import CarlaFrame, build_carla_frame_record, build_carla_oracle_metadata
from adas_baselines.depth.external import ExternalDepthAdapter, ExternalDepthSpec, load_depth_spec
from adas_baselines.depth.kitti import discover_kitti_selection


class ExternalDepthTests(unittest.TestCase):
    def test_external_spec_requires_existing_repo_without_downloading(self) -> None:
        spec = ExternalDepthSpec(
            name="metric3d",
            repository_url="https://github.com/YvanYin/Metric3D",
            paper_url="https://doi.org/10.1109/ICCV51070.2023.00830",
            revision="PIN_BEFORE_TRAINING",
            checkpoint="checkpoints/model.pth",
        )

        with self.assertRaisesRegex(FileNotFoundError, "not available locally"):
            spec.validate_local(Path("missing-repository"))

    def test_json_compatible_config_loads_without_yaml_dependency(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "depth.yaml"
            path.write_text(
                json.dumps(
                    {
                        "name": "unidepth",
                        "repository_url": "https://github.com/lpiccinelli-eth/UniDepth",
                        "paper_url": "https://doi.org/10.1109/CVPR52733.2024.00963",
                        "revision": "PIN_BEFORE_TRAINING",
                        "checkpoint": "checkpoints/model.pth",
                        "scale_type": "metric",
                        "units": "m",
                        "auto_download": False,
                        "command": ["python", "infer.py", "--input", "{input}", "--output", "{output}"],
                    }
                ),
                encoding="utf-8",
            )

            spec = load_depth_spec(path)

        self.assertEqual(spec.name, "unidepth")
        self.assertEqual(spec.units, "m")

    def test_external_adapter_builds_explicit_local_command(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repository = Path(directory)
            checkpoint = repository / "checkpoints" / "model.pth"
            checkpoint.parent.mkdir()
            checkpoint.write_bytes(b"weights")
            spec = ExternalDepthSpec(
                name="depth-model",
                repository_url="https://example.test/repo",
                paper_url="https://example.test/paper",
                revision="abc123",
                checkpoint="checkpoints/model.pth",
                command=("python", "infer.py", "--checkpoint", "{checkpoint}", "--input", "{input}", "--output", "{output}"),
            )

            adapter = ExternalDepthAdapter(spec, repository)
            command = adapter.build_command(input_path="input.png", output_path="prediction.npz")

        self.assertEqual(command[0:2], ["python", "infer.py"])
        self.assertIn(str(checkpoint.resolve()), command)
        self.assertTrue(command[-1].endswith("prediction.npz"))


class KittiDiscoveryTests(unittest.TestCase):
    def test_pairs_selected_rgb_and_ground_truth_by_relative_stem(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            image = root / "val_selection_cropped" / "image" / "2011_01.png"
            depth = root / "val_selection_cropped" / "groundtruth_depth" / "2011_01.png"
            image.parent.mkdir(parents=True)
            depth.parent.mkdir(parents=True)
            image.write_bytes(b"rgb")
            depth.write_bytes(b"depth")

            samples = discover_kitti_selection(root)

        self.assertEqual(len(samples), 1)
        self.assertEqual(samples[0].sample_id, "2011_01")
        self.assertTrue(samples[0].image_path.endswith("2011_01.png"))

    def test_pairs_legacy_selection_filename_suffixes(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            prefix = "scene_0000000005"
            image = root / "val_selection_cropped" / "image" / f"{prefix}_image_02.png"
            depth = root / "val_selection_cropped" / "groundtruth_depth" / f"{prefix}_groundtruth_depth_02.png"
            image.parent.mkdir(parents=True)
            depth.parent.mkdir(parents=True)
            image.write_bytes(b"rgb")
            depth.write_bytes(b"depth")

            samples = discover_kitti_selection(root)

        self.assertEqual(len(samples), 1)
        self.assertEqual(samples[0].sample_id, f"{prefix}_02")

    def test_pairs_actual_kitti_depth_selection_names(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            image_name = "2011_09_26_drive_0002_sync_image_0000000005_image_02.png"
            depth_name = "2011_09_26_drive_0002_sync_groundtruth_depth_0000000005_image_02.png"
            image = root / "val_selection_cropped" / "image" / image_name
            depth = root / "val_selection_cropped" / "groundtruth_depth" / depth_name
            image.parent.mkdir(parents=True)
            depth.parent.mkdir(parents=True)
            image.write_bytes(b"rgb")
            depth.write_bytes(b"depth")

            samples = discover_kitti_selection(root)

        self.assertEqual(len(samples), 1)
        self.assertEqual(samples[0].sample_id, "2011_09_26_drive_0002_sync_0000000005_02")

    def test_rejects_unmatched_selection_samples(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            image = root / "val_selection_cropped" / "image" / "orphan.png"
            depth = root / "val_selection_cropped" / "groundtruth_depth" / "paired.png"
            image.parent.mkdir(parents=True)
            depth.parent.mkdir(parents=True)
            image.write_bytes(b"rgb")
            depth.write_bytes(b"depth")

            with self.assertRaisesRegex(ValueError, "unmatched KITTI samples"):
                discover_kitti_selection(root)


class CarlaContractTests(unittest.TestCase):
    def test_carla_record_keeps_ground_truth_in_metadata_not_model_input(self) -> None:
        frame = CarlaFrame(
            frame_id="42",
            timestamp_seconds=1.5,
            rgb_path="rgb/000042.png",
            depth_path="depth/000042.npz",
            collision=False,
            ego_speed_mps=10.0,
            objects=({"actor_id": 7, "distance_m": 18.0, "speed_mps": 4.0},),
            camera_calibration={"width": 1280, "height": 720, "fov_degrees": 90.0},
            scenario_metadata={"scenario_id": "closing-vehicle", "seed": 42, "town": "Town04"},
            ego_transform={"x_m": 1.0, "y_m": 2.0, "yaw_degrees": 0.0},
        )

        record = build_carla_frame_record(frame)
        payload = record.to_dict()
        json.dumps(payload, allow_nan=False)

        self.assertEqual(payload["frame_id"], "42")
        self.assertIsNone(payload["depth"])
        self.assertEqual(frame.objects[0]["distance_m"], 18.0)
        oracle = build_carla_oracle_metadata(frame)
        self.assertEqual(oracle["camera_calibration"]["width"], 1280)
        self.assertEqual(oracle["scenario_metadata"]["seed"], 42)
        self.assertEqual(oracle["ego_transform"]["x_m"], 1.0)

    def test_carla_frame_rejects_boolean_numeric_fields(self) -> None:
        common = dict(
            frame_id="1", rgb_path="rgb/1.png", depth_path="depth/1.npz",
            collision=False, objects=(),
        )
        with self.assertRaisesRegex(ValueError, "timestamp_seconds"):
            CarlaFrame(timestamp_seconds=True, ego_speed_mps=1.0, **common)
        with self.assertRaisesRegex(ValueError, "ego_speed_mps"):
            CarlaFrame(timestamp_seconds=0.0, ego_speed_mps=True, **common)


if __name__ == "__main__":
    unittest.main()

--- RAW CONTENT END ---

---

=== START FILE: tests/depth/test_metrics.py ===
- **Đường dẫn**: `tests/depth/test_metrics.py`
- **Dung lượng**: 1856 ký tự (1856 bytes)
- **SHA-256**: `a93776a72b30e3a8b2692264ef94a5f72ea71b704c9ed690b9db5ca9aa0b12e6`

--- RAW CONTENT BEGIN ---
import math
import unittest

from adas_baselines.depth.metrics import (
    compute_depth_metrics,
    compute_object_distance_mae,
    object_distance_median,
)


class DepthMetricsTests(unittest.TestCase):
    def test_perfect_prediction_has_zero_error(self) -> None:
        metrics = compute_depth_metrics(
            prediction=[[1.0, 2.0], [4.0, 8.0]],
            ground_truth=[[1.0, 2.0], [4.0, 8.0]],
        )

        self.assertEqual(metrics["valid_pixels"], 4)
        self.assertAlmostEqual(metrics["abs_rel"], 0.0)
        self.assertAlmostEqual(metrics["rmse"], 0.0)
        self.assertAlmostEqual(metrics["delta1"], 1.0)

    def test_invalid_depth_values_are_ignored(self) -> None:
        metrics = compute_depth_metrics(
            prediction=[[1.0, float("nan")], [3.0, 4.0]],
            ground_truth=[[1.0, 2.0], [0.0, 4.0]],
        )

        self.assertEqual(metrics["valid_pixels"], 2)
        self.assertAlmostEqual(metrics["valid_ratio"], 2 / 3)
        self.assertAlmostEqual(metrics["rmse"], 0.0)

    def test_depth_metrics_reject_equal_length_different_shapes(self) -> None:
        with self.assertRaisesRegex(ValueError, "identical shapes"):
            compute_depth_metrics([[1.0, 2.0, 3.0, 4.0]], [[1.0, 2.0], [3.0, 4.0]])

    def test_object_distance_uses_valid_median_inside_clipped_bbox(self) -> None:
        distance = object_distance_median(
            depth_map=[[1.0, 2.0, 100.0], [3.0, 4.0, math.nan]],
            bbox_xyxy=(-2.0, 0.0, 2.0, 2.0),
        )

        self.assertAlmostEqual(distance, 2.5)

    def test_object_distance_mae_reports_matched_metric_errors(self) -> None:
        result = compute_object_distance_mae([10.0, 14.0], [12.0, 11.0])

        self.assertEqual(result["count"], 2)
        self.assertAlmostEqual(result["mae_m"], 2.5)


if __name__ == "__main__":
    unittest.main()

--- RAW CONTENT END ---

---

=== START FILE: tests/depth/test_ttc.py ===
- **Đường dẫn**: `tests/depth/test_ttc.py`
- **Dung lượng**: 3568 ký tự (3568 bytes)
- **SHA-256**: `afbab31d5158ec4c0bcbe31853153136a17319aa4d41203a7403299894bf7971`

--- RAW CONTENT BEGIN ---
import unittest

from adas_baselines.depth.ttc import (
    TTC_METHODS,
    DistanceObservation,
    classify_warning,
    compute_ttc_mae,
    estimate_ttc,
)


class TtcTests(unittest.TestCase):
    def test_closing_object_returns_finite_ttc(self) -> None:
        estimate = estimate_ttc(
            [DistanceObservation(0.0, 20.0), DistanceObservation(1.0, 15.0)]
        )

        self.assertAlmostEqual(estimate.relative_speed_mps, 5.0)
        self.assertAlmostEqual(estimate.ttc_seconds, 3.0)
        self.assertEqual(estimate.reason, "closing")

    def test_receding_object_has_null_ttc(self) -> None:
        estimate = estimate_ttc(
            [DistanceObservation(0.0, 10.0), DistanceObservation(1.0, 12.0)]
        )

        self.assertIsNone(estimate.ttc_seconds)
        self.assertEqual(estimate.reason, "not_closing")

    def test_all_research_methods_return_finite_ttc_for_clean_closing_history(self) -> None:
        observations = [
            DistanceObservation(0.0, 20.0),
            DistanceObservation(1.0, 18.0),
            DistanceObservation(2.0, 16.0),
            DistanceObservation(3.0, 14.0),
        ]

        self.assertEqual(
            TTC_METHODS,
            ("finite_difference", "linear_regression", "theil_sen", "kalman_constant_velocity"),
        )
        for method in TTC_METHODS:
            with self.subTest(method=method):
                estimate = estimate_ttc(observations, method=method)
                self.assertGreater(estimate.relative_speed_mps, 0)
                self.assertIsNotNone(estimate.ttc_seconds)

    def test_theil_sen_is_robust_to_one_distance_outlier(self) -> None:
        observations = [
            DistanceObservation(0.0, 20.0),
            DistanceObservation(1.0, 18.0),
            DistanceObservation(2.0, 40.0),
            DistanceObservation(3.0, 14.0),
            DistanceObservation(4.0, 12.0),
        ]

        estimate = estimate_ttc(observations, method="theil_sen")

        self.assertAlmostEqual(estimate.relative_speed_mps, 2.0)
        self.assertAlmostEqual(estimate.ttc_seconds, 6.0)

    def test_unknown_ttc_method_fails_closed(self) -> None:
        with self.assertRaisesRegex(ValueError, "unsupported TTC method"):
            estimate_ttc(
                [DistanceObservation(0.0, 20.0), DistanceObservation(1.0, 19.0)],
                method="oracle",
            )

    def test_requires_two_ordered_observations(self) -> None:
        with self.assertRaisesRegex(ValueError, "at least two"):
            estimate_ttc([DistanceObservation(0.0, 10.0)])
        with self.assertRaisesRegex(ValueError, "strictly increasing"):
            estimate_ttc(
                [DistanceObservation(1.0, 10.0), DistanceObservation(1.0, 9.0)]
            )

    def test_warning_logic_respects_path_and_ttc_thresholds(self) -> None:
        self.assertEqual(classify_warning(distance_m=4.0, ttc_seconds=0.8, in_ego_path=False), "safe")
        self.assertEqual(classify_warning(distance_m=20.0, ttc_seconds=1.4, in_ego_path=True), "warning")
        self.assertEqual(classify_warning(distance_m=20.0, ttc_seconds=2.5, in_ego_path=True), "caution")
        self.assertEqual(classify_warning(distance_m=20.0, ttc_seconds=None, in_ego_path=True), "safe")

    def test_ttc_mae_ignores_pairs_without_finite_collision_time(self) -> None:
        result = compute_ttc_mae([2.0, None, 4.0], [1.0, 3.0, 5.0])

        self.assertEqual(result["count"], 2)
        self.assertAlmostEqual(result["mae_seconds"], 1.0)


if __name__ == "__main__":
    unittest.main()

--- RAW CONTENT END ---

---

=== START FILE: tests/detection/test_bdd100k_converter.py ===
- **Đường dẫn**: `tests/detection/test_bdd100k_converter.py`
- **Dung lượng**: 6874 ký tự (6874 bytes)
- **SHA-256**: `ef428bfdc994d23fbb2a5b0269e5e59b57b4f3ea61ff6e4a1423777ab96672dc`

--- RAW CONTENT BEGIN ---
import json
from pathlib import Path

import pytest

from adas_baselines.detection.bdd100k import BDD100K_CLASSES, convert_bdd100k_json, validate_disjoint_manifests


def _write_annotations(path: Path, records: list[dict]) -> None:
    path.write_text(json.dumps(records), encoding="utf-8")


def test_official_class_mapping_is_stable() -> None:
    assert BDD100K_CLASSES == (
        "pedestrian",
        "rider",
        "car",
        "truck",
        "bus",
        "train",
        "motorcycle",
        "bicycle",
        "traffic light",
        "traffic sign",
    )


def test_conversion_is_deterministic_and_does_not_copy_images(tmp_path: Path) -> None:
    image_root = tmp_path / "images"
    image_root.mkdir()
    for name in ("b.jpg", "a.jpg"):
        (image_root / name).write_bytes(b"not-an-image")
    records = [
        {"name": "b.jpg", "labels": [{"category": "car", "box2d": {"x1": 0, "y1": 0, "x2": 64, "y2": 36}}]},
        {"name": "a.jpg", "labels": [{"category": "pedestrian", "box2d": {"x1": 64, "y1": 36, "x2": 128, "y2": 72}}]},
    ]
    annotations_a = tmp_path / "a.json"
    annotations_b = tmp_path / "b.json"
    _write_annotations(annotations_a, records)
    _write_annotations(annotations_b, list(reversed(records)))

    first = convert_bdd100k_json(annotations_a, image_root, tmp_path / "out-a", image_size=(128, 72))
    second = convert_bdd100k_json(annotations_b, image_root, tmp_path / "out-b", image_size=(128, 72))

    assert first.manifest_path.read_bytes() == second.manifest_path.read_bytes()
    assert (first.labels_dir / "a.txt").read_text(encoding="utf-8") == "0 0.750000 0.750000 0.500000 0.500000\n"
    assert (first.labels_dir / "b.txt").read_text(encoding="utf-8") == "2 0.250000 0.250000 0.500000 0.500000\n"
    assert not (tmp_path / "out-a" / "images").exists()


def test_boxes_are_clipped_and_invalid_boxes_are_reported(tmp_path: Path) -> None:
    image_root = tmp_path / "images"
    image_root.mkdir()
    (image_root / "frame.jpg").write_bytes(b"x")
    annotations = tmp_path / "labels.json"
    _write_annotations(
        annotations,
        [{
            "name": "frame.jpg",
            "labels": [
                {"category": "truck", "box2d": {"x1": -10, "y1": 10, "x2": 60, "y2": 120}},
                {"category": "car", "box2d": {"x1": 150, "y1": 0, "x2": 160, "y2": 10}},
                {"category": "car", "box2d": {"x1": 20, "y1": 20, "x2": 20, "y2": 30}},
                {"category": "drivable area", "box2d": {"x1": 0, "y1": 0, "x2": 10, "y2": 10}},
            ],
        }],
    )

    result = convert_bdd100k_json(annotations, image_root, tmp_path / "out", image_size=(100, 100))
    report = json.loads(result.report_path.read_text(encoding="utf-8"))

    assert (result.labels_dir / "frame.txt").read_text(encoding="utf-8") == "3 0.300000 0.550000 0.600000 0.900000\n"
    assert report["clipped_boxes"] == 1
    assert report["rejected_boxes"] == 2
    assert report["ignored_labels"] == 1


def test_missing_images_are_reported_and_have_no_label_file(tmp_path: Path) -> None:
    image_root = tmp_path / "images"
    image_root.mkdir()
    annotations = tmp_path / "labels.json"
    _write_annotations(
        annotations,
        [{"name": "missing.jpg", "labels": [{"category": "car", "box2d": {"x1": 0, "y1": 0, "x2": 10, "y2": 10}}]}],
    )

    result = convert_bdd100k_json(annotations, image_root, tmp_path / "out", image_size=(100, 100))
    report = json.loads(result.report_path.read_text(encoding="utf-8"))
    manifest = json.loads(result.manifest_path.read_text(encoding="utf-8"))

    assert report["missing_images"] == ["missing.jpg"]
    assert manifest["images"] == []
    assert list(result.labels_dir.glob("*.txt")) == []


def test_existing_generated_output_is_rejected_to_prevent_stale_label_leakage(tmp_path: Path) -> None:
    image_root = tmp_path / "images"
    image_root.mkdir()
    (image_root / "old.jpg").write_bytes(b"x")
    annotations = tmp_path / "labels.json"
    _write_annotations(annotations, [{"name": "old.jpg", "labels": []}])
    output_root = tmp_path / "out"
    convert_bdd100k_json(annotations, image_root, output_root, image_size=(100, 100))

    _write_annotations(annotations, [])
    with pytest.raises(FileExistsError, match="fresh output directory"):
        convert_bdd100k_json(annotations, image_root, output_root, image_size=(100, 100))


def test_images_that_map_to_the_same_yolo_label_are_rejected_before_writing(tmp_path: Path) -> None:
    image_root = tmp_path / "images"
    image_root.mkdir()
    for name in ("frame.jpg", "frame.png"):
        (image_root / name).write_bytes(b"x")
    annotations = tmp_path / "labels.json"
    _write_annotations(annotations, [{"name": "frame.jpg", "labels": []}, {"name": "frame.png", "labels": []}])
    output_root = tmp_path / "out"

    with pytest.raises(ValueError, match="same YOLO label"):
        convert_bdd100k_json(annotations, image_root, output_root, image_size=(100, 100))
    assert not output_root.exists()


def test_split_manifests_reject_image_overlap(tmp_path: Path) -> None:
    train = tmp_path / "train.json"
    val = tmp_path / "val.json"
    train.write_text(json.dumps({"images": [{"image": "shared.jpg"}]}), encoding="utf-8")
    val.write_text(json.dumps({"images": [{"image": "shared.jpg"}]}), encoding="utf-8")

    with pytest.raises(ValueError, match="data leakage.*shared.jpg"):
        validate_disjoint_manifests({"train": train, "val": val})


def test_bdd100k_raw_category_aliases_map_correctly(tmp_path: Path) -> None:
    """Ensure raw BDD100K annotation keys ('person', 'motor', 'bike') map to official class IDs."""
    image_root = tmp_path / "images"
    image_root.mkdir()
    (image_root / "raw_labels.jpg").write_bytes(b"dummy")
    annotations = tmp_path / "labels.json"
    _write_annotations(
        annotations,
        [{
            "name": "raw_labels.jpg",
            "labels": [
                {"category": "person", "box2d": {"x1": 10, "y1": 10, "x2": 50, "y2": 90}},
                {"category": "motor", "box2d": {"x1": 20, "y1": 20, "x2": 60, "y2": 80}},
                {"category": "bike", "box2d": {"x1": 30, "y1": 30, "x2": 70, "y2": 70}},
            ],
        }],
    )

    result = convert_bdd100k_json(annotations, image_root, tmp_path / "out", image_size=(100, 100))
    report = json.loads(result.report_path.read_text(encoding="utf-8"))
    label_lines = (result.labels_dir / "raw_labels.txt").read_text(encoding="utf-8").strip().splitlines()

    assert report["ignored_labels"] == 0
    assert len(label_lines) == 3
    # Check class IDs: person -> pedestrian (0), motor -> motorcycle (6), bike -> bicycle (7)
    class_ids = [int(line.split()[0]) for line in label_lines]
    assert 0 in class_ids  # pedestrian
    assert 6 in class_ids  # motorcycle
    assert 7 in class_ids  # bicycle

--- RAW CONTENT END ---

---

=== START FILE: tests/detection/test_config.py ===
- **Đường dẫn**: `tests/detection/test_config.py`
- **Dung lượng**: 4916 ký tự (4916 bytes)
- **SHA-256**: `e4a659be3ebb7975bec59a35ec1258eb828a66cf86c33e469a0d89e5cdf7b001`

--- RAW CONTENT BEGIN ---
import json
from pathlib import Path

import pytest

from adas_baselines.detection.config import DetectionConfigError, load_detection_config, validate_detection_config


ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize(
    ("name", "epochs", "patience", "seed_count"),
    [("screening.yaml", 50, 10, 1), ("confirmation.yaml", 100, 15, 3)],
)
def test_repository_configs_have_required_budget(name: str, epochs: int, patience: int, seed_count: int) -> None:
    config = load_detection_config(ROOT / "configs" / "detection" / name)
    assert config["training"]["max_epochs"] == epochs
    assert config["training"]["patience"] == patience
    assert config["training"]["imgsz"] == 640
    assert config["training"]["augmentation_profile"] == "shared_bdd100k_v1"
    assert config["dataset"] == {
        "name": "BDD100K",
        "train_manifest": "manifests/bdd100k_train.json",
        "validation_manifest": "manifests/bdd100k_val.json",
    }
    assert len(config["training"]["seeds"]) == seed_count
    assert {candidate["effective_batch"] for candidate in config["candidates"]} == {16}
    assert {candidate["checkpoint"] for candidate in config["candidates"]} == {
        "yolov10n.pt",
        "yolov10s.pt",
        "yolov10m.pt",
    }


def _valid_screening_config() -> dict:
    return {
        "phase": "screening",
        "dataset": {"name": "BDD100K", "train_manifest": "manifests/bdd100k_train.json", "validation_manifest": "manifests/bdd100k_val.json"},
        "training": {"max_epochs": 50, "patience": 10, "imgsz": 640, "seeds": [17], "augmentation_profile": "shared_bdd100k_v1"},
        "candidates": [
            {"plan_name": "YOLOv10n", "checkpoint": "yolov10n.pt", "auto_download": False, "batch": 16, "accumulate": 1, "effective_batch": 16},
            {"plan_name": "YOLOv10s", "checkpoint": "yolov10s.pt", "auto_download": False, "batch": 16, "accumulate": 1, "effective_batch": 16},
            {"plan_name": "YOLOv10m", "checkpoint": "yolov10m.pt", "auto_download": False, "batch": 16, "accumulate": 1, "effective_batch": 16},
        ],
    }


def test_validation_rejects_download_urls() -> None:
    config = _valid_screening_config()
    config["candidates"][0]["checkpoint"] = "https://example.test/yolov10n.pt"
    with pytest.raises(DetectionConfigError, match="local .pt filename"):
        validate_detection_config(config)


def test_validation_rejects_unequal_effective_batches() -> None:
    config = _valid_screening_config()
    config["candidates"][1].update({"batch": 8, "effective_batch": 8})
    with pytest.raises(DetectionConfigError, match="same effective batch"):
        validate_detection_config(config)


def test_validation_requires_auto_download_to_be_disabled() -> None:
    config = _valid_screening_config()
    config["candidates"][0]["auto_download"] = True
    with pytest.raises(DetectionConfigError, match="auto_download must be false"):
        validate_detection_config(config)


def test_validation_rejects_wrong_screening_budget() -> None:
    config = _valid_screening_config()
    config["training"]["max_epochs"] = 51
    with pytest.raises(DetectionConfigError, match="epochs=50"):
        validate_detection_config(config)


def test_validation_rejects_uncontrolled_augmentation_profile() -> None:
    config = _valid_screening_config()
    config["training"]["augmentation_profile"] = "model-specific-defaults"
    with pytest.raises(DetectionConfigError, match="augmentation_profile"):
        validate_detection_config(config)


def test_validation_rejects_changed_dataset_split_contract() -> None:
    config = _valid_screening_config()
    config["dataset"]["validation_manifest"] = "manifests/private_test.json"
    with pytest.raises(DetectionConfigError, match="dataset split contract"):
        validate_detection_config(config)


def test_validation_rejects_invalid_accumulation_math() -> None:
    config = _valid_screening_config()
    config["candidates"][0].update({"batch": 8, "accumulate": 2, "effective_batch": 8})
    with pytest.raises(DetectionConfigError, match=r"batch \* accumulate"):
        validate_detection_config(config)


def test_validation_rejects_missing_or_mismatched_small_model_candidates() -> None:
    missing = _valid_screening_config()
    missing["candidates"].pop()
    with pytest.raises(DetectionConfigError, match="exactly the approved small-model set"):
        validate_detection_config(missing)

    mismatched = _valid_screening_config()
    mismatched["candidates"][2]["checkpoint"] = "yolov10l.pt"
    with pytest.raises(DetectionConfigError, match="YOLOv10m must map to yolov10m.pt"):
        validate_detection_config(mismatched)


def test_config_files_are_json_compatible_yaml_for_dependency_free_loading() -> None:
    path = ROOT / "configs" / "detection" / "screening.yaml"
    assert json.loads(path.read_text(encoding="utf-8"))["phase"] == "screening"

--- RAW CONTENT END ---

---

=== START FILE: tests/detection/test_detection_notebook.py ===
- **Đường dẫn**: `tests/detection/test_detection_notebook.py`
- **Dung lượng**: 1000 ký tự (1000 bytes)
- **SHA-256**: `d90c1a2c5b25cbbfb3c4ee3ce9bb3e7a3802c345d67a94077f08a39b8077b7a9`

--- RAW CONTENT BEGIN ---
import os
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]


def test_detection_notebook_smoke_runs_from_notebooks_directory_without_install() -> None:
    script = """
import json
from pathlib import Path
namespace = {}
notebook = json.loads(Path('02_detection_baselines.ipynb').read_text(encoding='utf-8'))
for cell in notebook['cells']:
    if cell['cell_type'] == 'code':
        exec(compile(''.join(cell['source']), '02_detection_baselines.ipynb', 'exec'), namespace)
assert namespace['SMOKE_ONLY'] is True
"""
    environment = os.environ.copy()
    environment.pop("PYTHONPATH", None)
    environment["PYTHONIOENCODING"] = "utf-8"
    completed = subprocess.run(
        [sys.executable, "-c", script],
        cwd=ROOT / "notebooks",
        env=environment,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    assert completed.returncode == 0, completed.stderr

--- RAW CONTENT END ---

---

=== START FILE: tests/detection/test_environment.py ===
- **Đường dẫn**: `tests/detection/test_environment.py`
- **Dung lượng**: 492 ký tự (492 bytes)
- **SHA-256**: `38a2edcfa6f57e6ad571a5b93d97c0ae5783ed60f7f6c32321f0530043b54543`

--- RAW CONTENT BEGIN ---
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def test_detection_environment_covers_training_tracking_and_notebook_smoke() -> None:
    environment = (ROOT / "envs" / "detection.yml").read_text(encoding="utf-8")
    for dependency in (
        "numpy",
        "pillow",
        "pytorch",
        "torchvision",
        "pytorch-cuda",
        "ultralytics",
        "jupyter",
        "nbconvert",
        "pytest",
    ):
        assert dependency in environment

--- RAW CONTENT END ---

---

=== START FILE: tests/detection/test_external_adapters.py ===
- **Đường dẫn**: `tests/detection/test_external_adapters.py`
- **Dung lượng**: 3069 ký tự (3069 bytes)
- **SHA-256**: `f00e2be1a59d6bb6f220f1577f10b45339b3b87716e9a3feca869b5c7eff70d7`

--- RAW CONTENT BEGIN ---
from pathlib import Path

import pytest

from adas_baselines.detection.external import (
    ExternalDependencyError,
    LocalWeightsError,
    ULTRALYTICS_CHECKPOINTS,
    UltralyticsByteTrackAdapter,
    UltralyticsDetectorAdapter,
)


class _Vector:
    def __init__(self, values):
        self.values = values

    def tolist(self):
        return self.values


class _Boxes:
    xyxy = _Vector([[1, 2, 11, 22]])
    conf = _Vector([0.75])
    cls = _Vector([2])
    id = _Vector([7])


class _Result:
    boxes = _Boxes()
    names = {2: "car"}


class _FakeModel:
    def predict(self, **kwargs):
        assert kwargs["verbose"] is False
        return [_Result()]

    def track(self, **kwargs):
        assert kwargs["tracker"] == "bytetrack.yaml"
        assert kwargs["persist"] is True
        return [_Result()]


def test_supported_ultralytics_checkpoints_include_plan_name_mapping() -> None:
    assert ULTRALYTICS_CHECKPOINTS == {
        "YOLOv10n": "yolov10n.pt",
        "YOLOv10s": "yolov10s.pt",
        "YOLOv10m": "yolov10m.pt",
    }


def test_detector_requires_existing_local_weights(tmp_path: Path) -> None:
    with pytest.raises(LocalWeightsError):
        UltralyticsDetectorAdapter(tmp_path / "missing.pt", model_factory=lambda _: _FakeModel()).load()


@pytest.mark.parametrize("kwargs", [{"imgsz": 0}, {"confidence": -0.1}, {"confidence": 1.1}])
def test_detector_validates_inference_settings(tmp_path: Path, kwargs: dict) -> None:
    with pytest.raises(ValueError):
        UltralyticsDetectorAdapter(tmp_path / "weights.pt", **kwargs)


def test_detector_normalizes_ultralytics_results_without_importing_ultralytics(tmp_path: Path) -> None:
    weights = tmp_path / "yolov10n.pt"
    weights.write_bytes(b"local")
    adapter = UltralyticsDetectorAdapter(weights, model_factory=lambda _: _FakeModel())
    adapter.load()
    record = adapter.predict(object(), frame_id="f1", timestamp_seconds=0.25)
    adapter.close()
    assert len(record.detections) == 1
    assert record.detections[0].label == "car"
    assert record.detections[0].confidence == 0.75
    assert record.detections[0].class_id == 2
    assert record.detections[0].track_id is None


def test_bytetrack_normalizes_track_id(tmp_path: Path) -> None:
    weights = tmp_path / "yolo11s.pt"
    weights.write_bytes(b"local")
    adapter = UltralyticsByteTrackAdapter(weights, model_factory=lambda _: _FakeModel())
    adapter.load()
    tracks = adapter.track(object(), frame_id="f1", timestamp_seconds=0.25)
    adapter.close()
    assert [(track.track_id, track.label, track.confidence, track.class_id) for track in tracks] == [("7", "car", 0.75, 2)]


def test_missing_optional_dependency_has_actionable_error(tmp_path: Path, monkeypatch) -> None:
    weights = tmp_path / "yolov10s.pt"
    weights.write_bytes(b"local")
    monkeypatch.setattr("adas_baselines.detection.external.import_module", lambda _: (_ for _ in ()).throw(ImportError()))
    with pytest.raises(ExternalDependencyError, match="ultralytics"):
        UltralyticsDetectorAdapter(weights).load()

--- RAW CONTENT END ---

---

=== START FILE: tests/lane/__init__.py ===
- **Đường dẫn**: `tests/lane/__init__.py`
- **Dung lượng**: 27 ký tự (27 bytes)
- **SHA-256**: `eaa2c8cfea340d1f2194817f29cd01af2d2743a6e8843493d4561abcd6dc1159`

--- RAW CONTENT BEGIN ---
"""Lane baseline tests."""

--- RAW CONTENT END ---

---

=== START FILE: tests/lane/test_canny_hough.py ===
- **Đường dẫn**: `tests/lane/test_canny_hough.py`
- **Dung lượng**: 2578 ký tự (2578 bytes)
- **SHA-256**: `6efb59bd6f177cfb9e85a1fc96e16cee42a19b9711afd85344f2f24c61c062b8`

--- RAW CONTENT BEGIN ---
import importlib
import unittest
from unittest.mock import patch

from adas_baselines.lane.canny_hough import CannyRoiHoughAdapter, segments_to_lane_estimate


class CannyHoughTests(unittest.TestCase):
    def test_segment_container_is_not_coerced_to_boolean(self):
        class ArrayLike(list):
            def __bool__(self):
                raise ValueError("ambiguous truth value")

        estimate = segments_to_lane_estimate(
            ArrayLike([[[20, 99, 45, 55]]]), width=100, height=100, roi_top=0.55
        )
        self.assertEqual(len(estimate.left), 2)

    def test_opencv_style_array_rows_are_supported(self):
        class ArrayRow:
            def __init__(self, values):
                self.values = values

            def __len__(self):
                return len(self.values)

            def __getitem__(self, index):
                return self.values[index]

        estimate = segments_to_lane_estimate(
            [ArrayRow([ArrayRow([20, 99, 45, 55])])], width=100, height=100, roi_top=0.55
        )
        self.assertEqual(len(estimate.left), 2)

    def test_segments_are_converted_to_normalized_left_and_right_lanes(self):
        estimate = segments_to_lane_estimate(
            [((20, 99), (45, 55)), ((80, 99), (55, 55))],
            width=100,
            height=100,
            roi_top=0.55,
        )

        self.assertEqual(len(estimate.left), 2)
        self.assertEqual(len(estimate.right), 2)
        for point in (*estimate.left, *estimate.right):
            self.assertGreaterEqual(point.x, 0.0)
            self.assertLessEqual(point.x, 1.0)
            self.assertGreaterEqual(point.y, 0.0)
            self.assertLessEqual(point.y, 1.0)

    def test_horizontal_and_wrong_side_segments_are_ignored(self):
        estimate = segments_to_lane_estimate(
            [((10, 90), (80, 90)), ((70, 99), (95, 55))],
            width=100,
            height=100,
            roi_top=0.55,
        )
        self.assertEqual(estimate.left, ())
        self.assertEqual(estimate.right, ())

    def test_missing_opencv_has_actionable_error(self):
        real_import = importlib.import_module

        def fail_cv2(name):
            if name == "cv2":
                raise ModuleNotFoundError("No module named 'cv2'")
            return real_import(name)

        with patch("adas_baselines.lane.canny_hough.importlib.import_module", side_effect=fail_cv2):
            with self.assertRaisesRegex(RuntimeError, "opencv-python"):
                CannyRoiHoughAdapter().load()


if __name__ == "__main__":
    unittest.main()

--- RAW CONTENT END ---

---

=== START FILE: tests/lane/test_culane.py ===
- **Đường dẫn**: `tests/lane/test_culane.py`
- **Dung lượng**: 4273 ký tự (4273 bytes)
- **SHA-256**: `b31c5a882ae74a9940db6fa36299c55a90e804e681416735bbc8919d94eab0ed`

--- RAW CONTENT BEGIN ---
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from adas_baselines.lane.culane import (
    CULANE_OFFICIAL_TEST_SPLITS,
    CULaneEvaluationReport,
    CULaneManifest,
    CULaneParseError,
    parse_culane_evaluator_output,
)


class CULaneTests(unittest.TestCase):
    def test_official_test_split_paths_are_exposed_without_reading_dataset(self):
        self.assertEqual(
            set(CULANE_OFFICIAL_TEST_SPLITS),
            {"normal", "crowd", "highlight", "shadow", "no_line", "arrow", "curve", "crossroad", "night"},
        )
        self.assertEqual(CULANE_OFFICIAL_TEST_SPLITS["normal"].as_posix(), "list/test_split/test0_normal.txt")

    def test_manifest_parses_train_and_test_list_rows(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            list_file = root / "list.txt"
            list_file.write_text(
                "/clips/a.jpg /laneseg/a.png 1 0 1 0\n/clips/b.jpg\n",
                encoding="utf-8",
            )

            samples = CULaneManifest.from_official_list(list_file, dataset_root=root)

        self.assertEqual(len(samples), 2)
        self.assertEqual(samples[0].image_path, root / "clips/a.jpg")
        self.assertEqual(samples[0].segmentation_path, root / "laneseg/a.png")
        self.assertEqual(samples[0].lane_presence, (1, 0, 1, 0))
        self.assertIsNone(samples[1].segmentation_path)

    def test_manifest_rejects_invalid_presence_flags(self):
        with TemporaryDirectory() as tmp:
            list_file = Path(tmp) / "bad.txt"
            list_file.write_text("/a.jpg /a.png 1 2 0 1\n", encoding="utf-8")
            with self.assertRaises(CULaneParseError):
                CULaneManifest.from_official_list(list_file)

    def test_manifest_rejects_non_official_ground_truth_row_shape(self):
        with TemporaryDirectory() as tmp:
            list_file = Path(tmp) / "bad-shape.txt"
            list_file.write_text("/a.jpg /a.png 1 0 1\n", encoding="utf-8")
            with self.assertRaisesRegex(CULaneParseError, "four lane flags"):
                CULaneManifest.from_official_list(list_file)

    def test_official_evaluator_output_is_parsed_without_recomputation(self):
        output = """
        iou threshold: 0.5, lane width: 30
        tp: 123 fp: 7 fn: 10
        precision: 0.946154
        recall: 0.924812
        Fmeasure: 0.935361
        """

        metrics = parse_culane_evaluator_output(output)

        self.assertEqual((metrics.true_positives, metrics.false_positives, metrics.false_negatives), (123, 7, 10))
        self.assertAlmostEqual(metrics.precision, 0.946154)
        self.assertAlmostEqual(metrics.recall, 0.924812)
        self.assertAlmostEqual(metrics.f_measure, 0.935361)
        self.assertEqual(metrics.raw_output, output)

    def test_evaluator_parser_rejects_unrecognized_text(self):
        with self.assertRaises(CULaneParseError):
            parse_culane_evaluator_output("evaluation finished")

    def test_evaluator_parser_rejects_metric_outside_unit_interval(self):
        with self.assertRaises(CULaneParseError):
            parse_culane_evaluator_output("precision: 90")

    def test_per_scenario_report_preserves_official_values_and_aggregate(self):
        report = CULaneEvaluationReport.from_outputs(
            {
                "normal": "precision: 0.90\nrecall: 0.80\nFmeasure: 0.85\n",
                "night": "precision: 0.60\nrecall: 0.50\nFmeasure: 0.55\n",
                "aggregate": "tp: 10 fp: 2 fn: 3\nFmeasure: 0.77\n",
            }
        )

        payload = report.to_dict()
        self.assertEqual(payload["scenarios"]["normal"]["f_measure"], 0.85)
        self.assertEqual(payload["scenarios"]["night"]["f_measure"], 0.55)
        self.assertEqual(payload["aggregate"]["f_measure"], 0.77)
        self.assertNotIn("macro_average", payload)

    def test_per_scenario_report_rejects_unknown_scenario(self):
        with self.assertRaises(CULaneParseError):
            CULaneEvaluationReport.from_outputs({"made_up": "Fmeasure: 0.5"})

    def test_per_scenario_report_rejects_empty_input(self):
        with self.assertRaises(CULaneParseError):
            CULaneEvaluationReport.from_outputs({})


if __name__ == "__main__":
    unittest.main()

--- RAW CONTENT END ---

---

=== START FILE: tests/lane/test_external.py ===
- **Đường dẫn**: `tests/lane/test_external.py`
- **Dung lượng**: 6626 ký tự (6626 bytes)
- **SHA-256**: `be17f952cb72bc85fc1d2c60fb5abc8f77a6024e3ca3c840944b98bc1bf43fff`

--- RAW CONTENT BEGIN ---
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from adas_baselines.lane.external import (
    ExternalLaneAdapter,
    ExternalLaneConfig,
    ExternalLaneConfigError,
    load_external_lane_config,
)


ROOT = Path(__file__).resolve().parents[2]


class ExternalLaneAdapterTests(unittest.TestCase):
    def test_all_external_configs_have_required_provenance_and_contract(self):
        for name in ("ufld", "laneatt", "resa", "clrnet"):
            path = ROOT / "configs" / "lane" / f"{name}.yaml"
            payload = json.loads(path.read_text(encoding="utf-8"))
            config = load_external_lane_config(path)
            self.assertEqual(config.name, name)
            self.assertTrue(payload["paper_url"].startswith("https://"))
            self.assertTrue(payload["official_repo_url"].startswith("https://github.com/"))
            self.assertIn(payload["revision"]["status"], {"pinned", "placeholder"})
            self.assertEqual(payload["expected_output"]["format"], "culane_lines")
            self.assertEqual(payload["readiness"]["status"], "blocked")
            self.assertEqual(config.readiness_status, "blocked")

    def test_validation_reports_missing_repo_checkpoint_and_command(self):
        config = ExternalLaneConfig(
            name="ufld",
            paper_url="https://example.test/paper",
            official_repo_url="https://github.com/example/repo",
            revision="TODO_PIN_COMMIT",
            revision_status="placeholder",
            repository_path=Path("missing-repo"),
            checkpoint_path=Path("missing.ckpt"),
            command=(),
            expected_output={"format": "culane_lines", "path": "predictions"},
        )
        issues = ExternalLaneAdapter(config).validate_setup()
        self.assertEqual(
            {issue.field for issue in issues},
            {"revision", "repository_path", "checkpoint_path", "command"},
        )

    def test_valid_setup_expands_command_without_running_it(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo = root / "repo"
            repo.mkdir()
            checkpoint = root / "model.pth"
            checkpoint.write_bytes(b"weights")
            config = ExternalLaneConfig(
                name="ufld",
                paper_url="https://example.test/paper",
                official_repo_url="https://github.com/example/repo",
                revision="abc123",
                revision_status="pinned",
                repository_path=repo,
                checkpoint_path=checkpoint,
                command=("python", "test.py", "--checkpoint", "{checkpoint}", "--input", "{input}", "--output", "{output}"),
                expected_output={"format": "culane_lines", "path": "predictions"},
            )
            adapter = ExternalLaneAdapter(config)

            with adapter:
                command = adapter.build_command(input_path=root / "images", output_path=root / "out")

            self.assertEqual(command[0:2], ["python", "test.py"])
            self.assertIn(str(checkpoint.resolve()), command)
            self.assertEqual(adapter.validate_setup(), ())

    def test_build_command_requires_loaded_lifecycle(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo = root / "repo"
            repo.mkdir()
            checkpoint = root / "model.pth"
            checkpoint.touch()
            adapter = ExternalLaneAdapter(
                ExternalLaneConfig(
                    name="ufld",
                    paper_url="https://example.test/paper",
                    official_repo_url="https://github.com/example/repo",
                    revision="abc123",
                    revision_status="pinned",
                    repository_path=repo,
                    checkpoint_path=checkpoint,
                    command=("python", "test.py", "{checkpoint}", "{input}", "{output}"),
                    expected_output={"format": "culane_lines", "path": "predictions"},
                )
            )
            with self.assertRaisesRegex(RuntimeError, "loaded"):
                adapter.build_command(input_path=root / "in", output_path=root / "out")

    def test_local_validation_rejects_remote_command_tokens(self):
        config = ExternalLaneConfig(
            name="ufld",
            paper_url="https://example.test/paper",
            official_repo_url="https://github.com/example/repo",
            revision="abc123",
            revision_status="pinned",
            repository_path=Path.cwd(),
            checkpoint_path=Path(__file__),
            command=("https://example.test/runner", "{checkpoint}", "{input}", "{output}"),
            expected_output={"format": "culane_lines", "path": "predictions"},
        )
        issues = ExternalLaneAdapter(config).validate_local()
        self.assertIn("command", {issue.field for issue in issues})

    def test_local_validation_requires_batch_path_placeholders(self):
        config = ExternalLaneConfig(
            name="ufld",
            paper_url="https://example.test/paper",
            official_repo_url="https://github.com/example/repo",
            revision="abc123",
            revision_status="pinned",
            repository_path=Path.cwd(),
            checkpoint_path=Path(__file__),
            command=("python", "test.py"),
            expected_output={"format": "culane_lines", "path": "predictions"},
        )
        issues = ExternalLaneAdapter(config).validate_local()
        command_issue = next(issue for issue in issues if issue.field == "command")
        self.assertIn("{checkpoint}", command_issue.message)
        self.assertIn("{input}", command_issue.message)
        self.assertIn("{output}", command_issue.message)

    def test_shipped_configs_are_explicitly_not_ready(self):
        for name in ("ufld", "laneatt", "resa", "clrnet"):
            config = load_external_lane_config(ROOT / "configs" / "lane" / f"{name}.yaml")
            issues = ExternalLaneAdapter(config).validate_local()
            self.assertEqual(
                {issue.field for issue in issues},
                {"revision", "repository_path", "checkpoint_path", "command"},
            )

    def test_load_rejects_unknown_config_keys(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.yaml"
            path.write_text('{"name":"x","unexpected":true}', encoding="utf-8")
            with self.assertRaises(ExternalLaneConfigError):
                load_external_lane_config(path)


if __name__ == "__main__":
    unittest.main()

--- RAW CONTENT END ---

---

=== START FILE: tests/lane/test_notebook_env.py ===
- **Đường dẫn**: `tests/lane/test_notebook_env.py`
- **Dung lượng**: 1283 ký tự (1283 bytes)
- **SHA-256**: `69c0451cdbd550e4d6bf46e6ef754187a128f3e5399947bc8e45f1ba1fa7b27c`

--- RAW CONTENT BEGIN ---
import json
import os
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


class NotebookAndEnvironmentTests(unittest.TestCase):
    def test_smoke_notebook_code_runs_when_started_from_notebooks_directory(self):
        notebook = json.loads((ROOT / "notebooks" / "01_lane_baselines.ipynb").read_text(encoding="utf-8"))
        namespace = {"__name__": "__notebook_smoke__"}
        previous = Path.cwd()
        try:
            os.chdir(ROOT / "notebooks")
            with redirect_stdout(StringIO()):
                for cell in notebook["cells"]:
                    if cell["cell_type"] == "code":
                        exec(compile("".join(cell["source"]), "01_lane_baselines.ipynb", "exec"), namespace)
        finally:
            os.chdir(previous)
        self.assertTrue(namespace["SMOKE_MODE"])
        self.assertEqual(namespace["PROJECT_ROOT"], ROOT)

    def test_lane_environment_contains_test_and_notebook_runtime(self):
        environment = (ROOT / "envs" / "lane.yml").read_text(encoding="utf-8")
        for dependency in ("pytest", "jupyterlab", "ipykernel"):
            self.assertIn(dependency, environment)


if __name__ == "__main__":
    unittest.main()

--- RAW CONTENT END ---

---

=== START FILE: tests/test_adapters.py ===
- **Đường dẫn**: `tests/test_adapters.py`
- **Dung lượng**: 2707 ký tự (2707 bytes)
- **SHA-256**: `1a2fad5672b4b17f23a72aa3065267d54c0bee8abe979ad0fd5965aed96bde09`

--- RAW CONTENT BEGIN ---
import unittest

from adas_baselines.adapters import BaseAdapter
from adas_baselines.contracts import FrameRecord, Timing


class DummyAdapter(BaseAdapter):
    name = "dummy"

    def _load(self):
        self.events.append("load")

    def _predict(self, frame, *, frame_id, timestamp_seconds):
        self.events.append("predict")
        return FrameRecord(frame_id, timestamp_seconds, timing=Timing(1, 2, 3))

    def _evaluate(self, records):
        self.events.append("evaluate")
        return {"frames": len(records)}

    def _close(self):
        self.events.append("close")

    def __init__(self):
        super().__init__()
        self.events = []


class AdapterTests(unittest.TestCase):
    def test_lifecycle_and_context_manager(self):
        adapter = DummyAdapter()
        with adapter as active:
            self.assertIs(active, adapter)
            record = active.predict(object(), frame_id="1", timestamp_seconds=0)
            self.assertEqual(active.evaluate([record]), {"frames": 1})
        self.assertEqual(adapter.events, ["load", "predict", "evaluate", "close"])

    def test_predict_before_load_and_after_close_is_rejected(self):
        adapter = DummyAdapter()
        with self.assertRaises(RuntimeError):
            adapter.predict(None, frame_id="1", timestamp_seconds=0)
        adapter.load()
        adapter.close()
        with self.assertRaises(RuntimeError):
            adapter.predict(None, frame_id="1", timestamp_seconds=0)

    def test_failed_load_cleans_up_and_permanently_closes_adapter(self):
        class FailingAdapter(DummyAdapter):
            def _load(self):
                self.events.append("load")
                raise ValueError("load failed")

        adapter = FailingAdapter()
        with self.assertRaisesRegex(ValueError, "load failed"):
            adapter.load()
        self.assertEqual(adapter.events, ["load", "close"])
        with self.assertRaises(RuntimeError):
            adapter.load()

    def test_cleanup_failure_is_chained_without_replacing_load_failure(self):
        class CleanupFailingAdapter(DummyAdapter):
            def _load(self):
                raise ValueError("load failed")

            def _close(self):
                raise RuntimeError("cleanup failed")

        adapter = CleanupFailingAdapter()
        with self.assertRaisesRegex(ValueError, "load failed") as raised:
            adapter.load()
        self.assertIsInstance(raised.exception.__cause__, RuntimeError)
        self.assertEqual(str(raised.exception.__cause__), "cleanup failed")
        with self.assertRaisesRegex(RuntimeError, "adapter is closed"):
            adapter.load()


if __name__ == "__main__":
    unittest.main()

--- RAW CONTENT END ---

---

=== START FILE: tests/test_artifacts.py ===
- **Đường dẫn**: `tests/test_artifacts.py`
- **Dung lượng**: 1689 ký tự (1689 bytes)
- **SHA-256**: `67bb7981d596e482a773362b3ba2520a2f4f8ad3448b8addcbed60a27cc00633`

--- RAW CONTENT BEGIN ---
import csv
import json
import tempfile
import unittest
from pathlib import Path

from adas_baselines.artifacts import ArtifactWriter
from adas_baselines.contracts import FrameRecord, RiskAssessment, Timing


class ArtifactTests(unittest.TestCase):
    def test_writer_emits_jsonl_summary_and_flat_csv(self):
        records = [
            FrameRecord("1", 0.0, risk=RiskAssessment("safe", 0.1, None), timing=Timing(1, 2, 3, fps=30, peak_vram_mb=500)),
            FrameRecord("2", 0.1, risk=RiskAssessment("warning", 0.8, 1.5), timing=Timing(2, 3, 4, fps=20, peak_vram_mb=700)),
        ]
        with tempfile.TemporaryDirectory() as directory:
            paths = ArtifactWriter(directory).write(records)
            lines = paths.frames_jsonl.read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(lines), 2)
            self.assertIsNone(json.loads(lines[0])["risk"]["ttc_seconds"])
            summary = json.loads(paths.summary_json.read_text(encoding="utf-8"))
            self.assertEqual(summary["frame_count"], 2)
            self.assertEqual(summary["ttc"]["count"], 1)
            self.assertAlmostEqual(summary["timing"]["p95_total_ms"], 8.85)
            self.assertAlmostEqual(summary["timing"]["mean_fps"], 25.0)
            self.assertAlmostEqual(summary["timing"]["peak_vram_mb"], 700.0)
            with paths.frames_csv.open(newline="", encoding="utf-8") as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(rows[0]["ttc_seconds"], "")
            self.assertEqual(rows[1]["detection_count"], "0")
            self.assertEqual(rows[1]["peak_vram_mb"], "700.0")


if __name__ == "__main__":
    unittest.main()

--- RAW CONTENT END ---

---

=== START FILE: tests/test_contracts.py ===
- **Đường dẫn**: `tests/test_contracts.py`
- **Dung lượng**: 9914 ký tự (9914 bytes)
- **SHA-256**: `4d4b4e9e76cd27274e40f121dcece9246893f2d9fa87f0b0d04a87e4201b7e8a`

--- RAW CONTENT BEGIN ---
import json
import unittest

from adas_baselines.contracts import (
    BBox,
    DepthArtifact,
    Detection,
    ExperimentContext,
    FrameRecord,
    LaneEstimate,
    LanePoint,
    LanePolyline,
    RiskAssessment,
    RunManifest,
    Timing,
    ValidationError,
)


def experiment_context():
    return ExperimentContext(
        model_name="baseline",
        model_variant="tiny",
        paper_reference="Baseline implementation",
        git_revision="abc1234",
        seed=42,
        config_sha256="c" * 64,
        dataset="BDD100K",
        split="validation",
        split_manifest_sha256="d" * 64,
        image_width=1280,
        image_height=720,
        preprocessing={"resize": [1280, 720], "normalize": True},
        hardware="test-cpu",
        environment="python-3.10",
        dependency_snapshot="requirements.lock sha256:abc",
        started_at="2026-09-14T00:00:00Z",
        finished_at="2026-09-14T00:01:00Z",
    )


class ContractTests(unittest.TestCase):
    def test_frame_record_round_trip_preserves_json_nulls(self):
        record = FrameRecord(
            frame_id="000001",
            timestamp_seconds=0.04,
            lanes=LaneEstimate(
                left=(LanePoint(0.1, 0.9), LanePoint(0.2, 0.5)),
                right=(LanePoint(0.9, 0.9), LanePoint(0.8, 0.5)),
                confidence=0.8,
            ),
            detections=(Detection("car", 0.9, BBox(10, 20, 30, 40)),),
            depth=DepthArtifact("depth/000001.npy", "npy", 640, 384, "a" * 64),
            risk=RiskAssessment("warning", 0.75, None),
            timing=Timing(4.0, 8.0, 2.0),
        )

        payload = record.to_dict()
        self.assertIsNone(payload["risk"]["ttc_seconds"])
        self.assertEqual(FrameRecord.from_dict(json.loads(json.dumps(payload))), record)

    def test_lane_points_must_be_normalized(self):
        with self.assertRaises(ValidationError):
            LanePoint(1.01, 0.5)

    def test_lane_polylines_preserve_role_and_confidence(self):
        estimate = LaneEstimate(
            polylines=(
                LanePolyline("left", (LanePoint(0.2, 1.0), LanePoint(0.3, 0.5)), 0.7),
            )
        )

        self.assertEqual(LaneEstimate.from_dict(json.loads(json.dumps(estimate.to_dict()))), estimate)
        self.assertEqual(estimate.left, estimate.polylines[0].points)
        self.assertAlmostEqual(estimate.confidence, 0.7)
        with self.assertRaises(ValidationError):
            LanePolyline("unknown", (LanePoint(0.2, 1.0),), 0.7)

    def test_bbox_requires_valid_xyxy_coordinates(self):
        with self.assertRaises(ValidationError):
            BBox(10, 10, 10, 20)
        with self.assertRaises(ValidationError):
            BBox(-1, 0, 10, 20)

    def test_confidence_and_ttc_are_strictly_validated(self):
        with self.assertRaises(ValidationError):
            Detection("car", True, BBox(0, 0, 1, 1))
        with self.assertRaises(ValidationError):
            RiskAssessment("warning", 0.5, -0.1)

    def test_optional_detection_depth_risk_and_timing_fields_round_trip(self):
        record = FrameRecord(
            "1",
            0,
            detections=(Detection("car", 0.9, BBox(0, 0, 10, 10), class_id=2),),
            depth=DepthArtifact(
                "depth/1.npy", "npy", 10, 10, "a" * 64,
                scale_type="metric", valid_ratio=0.95, uncertainty=0.2,
            ),
            risk=RiskAssessment(
                "warning", 0.8, None, distance_m=12.5, relative_speed_mps=-2.0,
                in_ego_path=True, reason_codes=("closing", "in_path"),
            ),
            timing=Timing(1, 2, 3, fps=30, peak_vram_mb=512),
        )
        restored = FrameRecord.from_dict(json.loads(json.dumps(record.to_dict())))
        self.assertEqual(restored, record)
        self.assertIsNone(restored.risk.ttc_seconds)

    def test_new_optional_fields_are_strictly_validated(self):
        bbox = BBox(0, 0, 1, 1)
        invalid_factories = [
            lambda: Detection("car", 0.5, bbox, class_id=True),
            lambda: Detection("car", 0.5, bbox, class_id=-1),
            lambda: DepthArtifact("d.npy", "npy", 1, 1, "a" * 64, scale_type="absolute"),
            lambda: DepthArtifact("d.npy", "npy", 1, 1, "a" * 64, valid_ratio=1.1),
            lambda: DepthArtifact("d.npy", "npy", 1, 1, "a" * 64, uncertainty=-1),
            lambda: RiskAssessment("safe", 0, distance_m=0),
            lambda: RiskAssessment("safe", 0, relative_speed_mps=float("inf")),
            lambda: RiskAssessment("safe", 0, in_ego_path=1),
            lambda: RiskAssessment("safe", 0, reason_codes=("",)),
            lambda: Timing(fps=-1),
            lambda: Timing(peak_vram_mb=-1),
        ]
        for factory in invalid_factories:
            with self.subTest(factory=factory):
                with self.assertRaises(ValidationError):
                    factory()

    def test_legacy_optional_contract_constructors_remain_valid(self):
        detection = Detection("car", 0.5, BBox(0, 0, 1, 1), "track-1")
        depth = DepthArtifact("d.npy", "npy", 1, 1, "a" * 64)
        risk = RiskAssessment("safe", 0.1, None)
        timing = Timing(1, 2, 3)
        self.assertIsNone(detection.class_id)
        self.assertIsNone(depth.scale_type)
        self.assertEqual(risk.reason_codes, ())
        self.assertIsNone(timing.fps)

    def test_from_dict_rejects_unknown_or_missing_fields(self):
        with self.assertRaises(ValidationError):
            FrameRecord.from_dict({"frame_id": "1", "timestamp_seconds": 0, "extra": 1})

    def test_manifest_enforces_contract_version(self):
        manifest = RunManifest(
            run_id="run-1",
            created_at="2026-09-14T00:00:00Z",
            adapter="dummy",
            source="video.mp4",
            artifacts={"frames": "frames.jsonl"},
            file_hashes={"frames.jsonl": "b" * 64},
            experiment=experiment_context(),
        )
        self.assertEqual(manifest.contract_version, "1.0")
        with self.assertRaises(ValidationError):
            RunManifest.from_dict({**manifest.to_dict(), "contract_version": "2.0"})
        payload = manifest.to_dict()
        del payload["contract_version"]
        with self.assertRaises(ValidationError):
            RunManifest.from_dict(payload)

    def test_manifest_rejects_unsafe_paths_and_non_json_metadata(self):
        common = dict(
            run_id="run-1",
            created_at="2026-09-14T00:00:00Z",
            adapter="dummy",
            source="video.mp4",
            file_hashes={"frames.jsonl": "b" * 64},
            experiment=experiment_context(),
        )
        with self.assertRaises(ValidationError):
            RunManifest(artifacts={"frames": "../frames.jsonl"}, **common)
        with self.assertRaises(ValidationError):
            RunManifest(artifacts={"frames": "C:/temp/frames.jsonl"}, **common)
        with self.assertRaises(ValidationError):
            RunManifest(artifacts={"frames": "frames.jsonl"}, metadata={"bad": {1, 2}}, **common)
        for metadata in (
            {1: "non-string key"},
            {"tuple": (1, 2)},
            {"nested": [{"value": float("nan")}]},
        ):
            with self.subTest(metadata=metadata):
                with self.assertRaises(ValidationError):
                    RunManifest(artifacts={"frames": "frames.jsonl"}, metadata=metadata, **common)
        with self.assertRaises(ValidationError):
            RunManifest(
                artifacts={"frames": "frames.jsonl"},
                **{**common, "created_at": "not-a-timestamp"},
            )
        with self.assertRaises(ValidationError):
            RunManifest(
                artifacts={"frames": "frames.jsonl", "summary": "summary.json"},
                **common,
            )

    def test_nested_nulls_and_non_string_mapping_keys_raise_validation_error(self):
        base = {"frame_id": "1", "timestamp_seconds": 0}
        invalid_payloads = [
            {**base, "lanes": {"left": None}},
            {**base, "detections": None},
            {**base, "lanes": {1: []}},
        ]
        for payload in invalid_payloads:
            with self.subTest(payload=payload):
                with self.assertRaises(ValidationError):
                    FrameRecord.from_dict(payload)

    def test_experiment_context_is_required_and_strict(self):
        manifest = RunManifest(
            run_id="run-1", created_at="2026-09-14T00:00:00Z", adapter="dummy",
            source="video.mp4", artifacts={"frames": "frames.jsonl"},
            file_hashes={"frames.jsonl": "b" * 64}, experiment=experiment_context(),
        )
        self.assertEqual(RunManifest.from_dict(json.loads(json.dumps(manifest.to_dict()))), manifest)
        missing = manifest.to_dict()
        del missing["experiment"]
        with self.assertRaises(ValidationError):
            RunManifest.from_dict(missing)
        with self.assertRaises(ValidationError):
            ExperimentContext.from_dict({**experiment_context().to_dict(), "seed": True})
        with self.assertRaises(ValidationError):
            ExperimentContext.from_dict({**experiment_context().to_dict(), "finished_at": "2020-01-01T00:00:00Z"})

    def test_manifest_accepts_explicit_experiment_fields_and_normalizes_nested(self):
        context_payload = experiment_context().to_dict()
        payload = {
            "contract_version": "1.0",
            "run_id": "run-1", "created_at": "2026-09-14T00:00:00Z", "adapter": "dummy",
            "source": "video.mp4", "artifacts": {"frames": "frames.jsonl"},
            "file_hashes": {"frames.jsonl": "b" * 64},
            **context_payload,
        }
        manifest = RunManifest.from_dict(payload)
        self.assertEqual(manifest.experiment, experiment_context())
        self.assertIn("experiment", manifest.to_dict())


if __name__ == "__main__":
    unittest.main()

--- RAW CONTENT END ---

---

=== START FILE: tests/test_manifests_cli.py ===
- **Đường dẫn**: `tests/test_manifests_cli.py`
- **Dung lượng**: 5192 ký tự (5192 bytes)
- **SHA-256**: `7c55d48646c89d6855ac7e10c3be89dc0c6fa08203dca9cc086f58f519e26668`

--- RAW CONTENT BEGIN ---
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from adas_baselines.contracts import ExperimentContext, RunManifest
from adas_baselines.manifests import build_manifest, build_run_manifest, sha256_file, validate_manifest_files, write_manifest


class ManifestTests(unittest.TestCase):
    @staticmethod
    def experiment():
        return ExperimentContext(
            "baseline", "tiny", "paper", "abc123", 42, "c" * 64, "dataset", "val",
            "d" * 64, 640, 384, {}, "cpu", "python-3.10", "requirements.lock",
            "2026-09-14T00:00:00Z", "2026-09-14T00:01:00Z",
        )

    def test_hash_and_manifest_are_deterministic_and_validate_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "frames.jsonl").write_text('{"frame_id":"1"}\n', encoding="utf-8")
            first = sha256_file(root / "frames.jsonl")
            second = sha256_file(root / "frames.jsonl")
            self.assertEqual(first, second)
            manifest = build_manifest(
                root,
                run_id="r1",
                created_at="2026-09-14T00:00:00Z",
                adapter="dummy",
                source="input.mp4",
                artifacts={"frames": "frames.jsonl"},
                experiment=self.experiment(),
            )
            self.assertEqual(manifest.file_hashes, {"frames.jsonl": first})
            path = write_manifest(root / "manifest.json", manifest)
            self.assertEqual(validate_manifest_files(path), [])
            (root / "frames.jsonl").write_text("changed\n", encoding="utf-8")
            self.assertEqual(validate_manifest_files(path), ["hash mismatch: frames.jsonl"])

    def test_cli_validates_frame_jsonl_and_reports_invalid_data(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "frames.jsonl"
            path.write_text(json.dumps({"frame_id": "1", "timestamp_seconds": 0.0}) + "\n", encoding="utf-8")
            ok = subprocess.run(
                [sys.executable, "-m", "adas_baselines.cli", "validate", str(path)],
                capture_output=True,
                text=True,
                check=False,
                env={**os.environ, "PYTHONPATH": str(Path(__file__).parents[1] / "src")},
            )
            self.assertEqual(ok.returncode, 0, ok.stderr)
            path.write_text('{"frame_id":"1","timestamp_seconds":-1}\n', encoding="utf-8")
            bad = subprocess.run(
                [sys.executable, "-m", "adas_baselines.cli", "validate", str(path)],
                capture_output=True,
                text=True,
                check=False,
                env={**os.environ, "PYTHONPATH": str(Path(__file__).parents[1] / "src")},
            )
            self.assertNotEqual(bad.returncode, 0)

    def test_build_run_manifest_rejects_unsafe_paths_before_opening(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            root = base / "root"
            root.mkdir()
            outside = base / "outside.json"
            outside.write_text("secret", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "safe relative path"):
                build_run_manifest(
                    root,
                    run_id="r1",
                    created_at="2026-09-14T00:00:00Z",
                    adapter="dummy",
                    source="input.mp4",
                    artifacts={"outside": "../outside.json"},
                    experiment=self.experiment(),
                )

    def test_build_run_manifest_normalizes_backslashes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            nested = root / "nested"
            nested.mkdir()
            (nested / "frames.jsonl").write_text("{}\n", encoding="utf-8")
            manifest = build_run_manifest(
                root,
                run_id="r1",
                created_at="2026-09-14T00:00:00Z",
                adapter="dummy",
                source="input.mp4",
                artifacts={"frames": "nested\\frames.jsonl"},
                experiment=self.experiment(),
            )
            self.assertEqual(manifest.artifacts["frames"], "nested/frames.jsonl")
            self.assertIn("nested/frames.jsonl", manifest.file_hashes)

    def test_build_run_manifest_does_not_coerce_invalid_empty_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "frames.jsonl").write_text("{}\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "metadata must be an object"):
                build_run_manifest(
                    root,
                    run_id="r1",
                    created_at="2026-09-14T00:00:00Z",
                    adapter="dummy",
                    source="input.mp4",
                    artifacts={"frames": "frames.jsonl"},
                    metadata=(),
                    experiment=self.experiment(),
                )


if __name__ == "__main__":
    unittest.main()

--- RAW CONTENT END ---

---

=== START FILE: tests/test_notebook_smoke.py ===
- **Đường dẫn**: `tests/test_notebook_smoke.py`
- **Dung lượng**: 1442 ký tự (1444 bytes)
- **SHA-256**: `0011c9d557ffc740d5aa2f349a02c348c8e8fb4683af8adc68ba59cc1e27e3a6`

--- RAW CONTENT BEGIN ---
from pathlib import Path
from contextlib import redirect_stdout
import tempfile

from adas_baselines.notebook_smoke import run_notebook


class AsciiWriter:
    def write(self, value: str) -> int:
        value.encode("ascii")
        return len(value)

    def flush(self) -> None:
        return None


def test_run_notebook_executes_code_cells_in_order() -> None:
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "smoke.ipynb"
        path.write_text(
            '{"cells":['
            '{"cell_type":"code","source":["value = 40\\n"]},'
            '{"cell_type":"markdown","source":["ignored"]},'
            '{"cell_type":"code","source":["assert value + 2 == 42\\n"]}'
            '],"nbformat":4,"nbformat_minor":5,"metadata":{}}',
            encoding="utf-8",
        )

        result = run_notebook(path)

    assert result.code_cells == 2
    assert result.path == path


def test_run_notebook_captures_unicode_output_independent_of_console_encoding() -> None:
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "unicode.ipynb"
        path.write_text(
            '{"cells":[{"cell_type":"code","source":["print(\\"bỏ qua\\")"]}],'
            '"nbformat":4,"nbformat_minor":5,"metadata":{}}',
            encoding="utf-8",
        )
        with redirect_stdout(AsciiWriter()):
            result = run_notebook(path)

    assert result.code_cells == 1

--- RAW CONTENT END ---

---

=== START FILE: tests/test_pipeline.py ===
- **Đường dẫn**: `tests/test_pipeline.py`
- **Dung lượng**: 2224 ký tự (2224 bytes)
- **SHA-256**: `2a5c55d7be772ed511076e659d116d827dc2ce292b833bdb0b1e82f3bcfa099d`

--- RAW CONTENT BEGIN ---
from adas_baselines.adapters import BaseAdapter
from adas_baselines.contracts import (
    BBox,
    DepthArtifact,
    Detection,
    FrameRecord,
    LaneEstimate,
    LanePoint,
    RiskAssessment,
    Timing,
)
from adas_baselines.pipeline import IntegratedPipeline


class FixtureAdapter(BaseAdapter):
    def __init__(self, name: str, factory):
        super().__init__()
        self.name = name
        self.factory = factory

    def _load(self) -> None:
        return None

    def _predict(self, frame, *, frame_id: str, timestamp_seconds: float) -> FrameRecord:
        return self.factory(frame_id, timestamp_seconds)


def test_pipeline_merges_all_track_outputs_for_video_replay() -> None:
    lane = FixtureAdapter(
        "lane",
        lambda frame_id, timestamp: FrameRecord(
            frame_id,
            timestamp,
            lanes=LaneEstimate(left=(LanePoint(0.2, 1), LanePoint(0.4, 0.5)), confidence=0.8),
            timing=Timing(1, 2, 1, peak_vram_mb=200),
        ),
    )
    detection = FixtureAdapter(
        "detection-tracking",
        lambda frame_id, timestamp: FrameRecord(
            frame_id,
            timestamp,
            detections=(Detection("car", 0.9, BBox(0, 0, 10, 10), "7", 2),),
            timing=Timing(1, 3, 1, peak_vram_mb=500),
        ),
    )
    depth_risk = FixtureAdapter(
        "depth-ttc",
        lambda frame_id, timestamp: FrameRecord(
            frame_id,
            timestamp,
            depth=DepthArtifact("depth/1.npz", "npz", 10, 10, "a" * 64, units="m", scale_type="metric"),
            risk=RiskAssessment("caution", 0.6, 2.5, distance_m=12, in_ego_path=True, reason_codes=("closing",)),
            timing=Timing(1, 4, 1, peak_vram_mb=300),
        ),
    )

    with IntegratedPipeline((lane, detection, depth_risk)) as pipeline:
        record = pipeline.process(object(), frame_id="1", timestamp_seconds=0.0)

    assert record.lanes is not None
    assert record.detections[0].track_id == "7"
    assert record.depth is not None and record.depth.scale_type == "metric"
    assert record.risk is not None and record.risk.ttc_seconds == 2.5
    assert record.timing.total_ms == 15.0
    assert record.timing.peak_vram_mb == 500.0

--- RAW CONTENT END ---

---

