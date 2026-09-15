# Dataset paths - Khang

Data root chuẩn: `E:\Đồ án\data`. Folder bundle không chứa image/video payload.

- Windows PowerShell: `$env:ADAS_DATA_ROOT = 'E:\Đồ án\data'`.
- WSL2: `export ADAS_DATA_ROOT='/mnt/e/Đồ án/data'`.
- Dataset được giao: `canonical/KITTI/Depth`, `canonical/KITTI/Object`, `canonical/KITTI/Tracking`, `canonical/CCD`, `canonical/Integration`.
- Manifest copy dành cho thành viên: `E:\Đồ án\data\members\Khang\manifests`.

Đọc `E:\Đồ án\data\README.md` và README dataset trước khi chạy KITTI Depth/Object/Tracking và CCD. Không resplit, sửa annotation, đổi class order hoặc dùng test để tune.

KITTI Depth hiện chỉ `evaluation-only`: 0 train, 1.000 labeled val, 500 unlabeled test. Không báo fine-tuning.
