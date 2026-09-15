# Dataset paths - Triết

Data root chuẩn: `E:\Đồ án\data`. Folder bundle không chứa image/video payload.

- Windows PowerShell: `$env:ADAS_DATA_ROOT = 'E:\Đồ án\data'`.
- WSL2: `export ADAS_DATA_ROOT='/mnt/e/Đồ án/data'`.
- Kaggle: `export ADAS_DATA_ROOT='/kaggle/input/<private-dataset-name>'`.
- Dataset được giao: `canonical/BDD100K`, `canonical/KITTI/Tracking`, `canonical/Integration`.
- Manifest copy dành cho thành viên: `E:\Đồ án\data\members\Triết\manifests`.

Đọc `E:\Đồ án\data\README.md` và README dataset trước khi chạy BDD100K và KITTI Tracking. Không resplit, sửa annotation, đổi class order hoặc dùng test để tune.
