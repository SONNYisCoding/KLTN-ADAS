# Dataset Paths - ADAS Full Pipeline (Toàn Nhóm)

Hệ thống quản lý dữ liệu chuẩn hóa dành cho cả 3 phân nhóm (Triết, Khang, Quân).

## 1. Cấu trúc Thư mục Dữ liệu Chuẩn (`$ADAS_DATA_ROOT`)

- **Máy cục bộ (Local Mode)**:
  - Windows PowerShell: `$env:ADAS_DATA_ROOT = 'E:\Đồ án\data'`
  - Linux / WSL2: `export ADAS_DATA_ROOT='/mnt/e/Đồ án/data'`

- **Môi trường Kaggle Kernel (Kaggle Mode)**:
  - Sử dụng Thuật toán Symlink Đệ quy tại **Cell 1** để gom 3 Kaggle Private Datasets về thư mục `/tmp/adas_data/` (`$ADAS_DATA_ROOT = '/tmp/adas_data'`).

---

## 2. Danh mục Datasets Theo Phân Nhóm

### 🚗 Track 1: Object Detection & Tracking (Triết)
- **BDD100K**: `$ADAS_DATA_ROOT/canonical/BDD100K/` (Chứa `images/100k`, `labels/det_20`)
- **KITTI Tracking**: `$ADAS_DATA_ROOT/canonical/KITTI/Tracking/` (Chứa `training/image_02`, `label_02`)

### 🛣️ Track 2: Lane Detection & Curvature (Quân)
- **CULane**: `$ADAS_DATA_ROOT/canonical/CULane/` (Chứa `driver_100_30frame`, `driver_161_90frame`, `driver_23_30frame`, `laneseg_label_w16`)
- **Manifests**: `$ADAS_DATA_ROOT/manifests/` (Chứa `culane_summary.json`, `culane_train.jsonl`, `culane_val.jsonl`, `culane_test.jsonl`)

### 📏 Track 3: Monocular Depth & TTC Estimation (Khang)
- **KITTI Depth**: `$ADAS_DATA_ROOT/canonical/KITTI/Depth/` (Chứa `val_selection_crop`, `test_depth_completion_anonymous`)
- **KITTI Object**: `$ADAS_DATA_ROOT/canonical/KITTI/Object/` (Chứa `training/calib`, `image_2`, `label_2`)
- **CCD (Car Crash Dataset)**: `$ADAS_DATA_ROOT/canonical/CCD/` (Chứa video clips va chạm giao thông)

### 🔄 Shared Integration Dataset (Chạy Pipeline Hợp Nhất)
- **Integration Payload**: `$ADAS_DATA_ROOT/canonical/Integration/` (Chứa 6.607 tệp, 4.96 GiB video & sensor frames)

---

## 3. Nguyên tắc Sử dụng Dữ liệu
1. Tuyệt đối **không** sửa trực tiếp annotation, đổi tên file hay resplit các tập train/val/test gốc.
2. Không dùng tập `test` để điều chỉnh siêu tham số (hyperparameter tuning).
3. Đọc kỹ [`HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_CHAY_NHOM.md`](HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_CHAY_NHOM.md) trước khi thực thi Notebook trên Kaggle GPU.
