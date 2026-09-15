# Dataset paths - Quân

Data root chuẩn: `E:\Đồ án\data`. Folder bundle không chứa image/video payload.

- Windows PowerShell: `$env:ADAS_DATA_ROOT = 'E:\Đồ án\data'`.
- WSL2: `export ADAS_DATA_ROOT='/mnt/e/Đồ án/data'`.
- Dataset được giao: `canonical/CULane`, `canonical/Integration`.
- Manifest copy dành cho thành viên: `E:\Đồ án\data\members\Quân\manifests`.

Đọc `E:\Đồ án\data\README.md` và README dataset trước khi chạy CULane. Không resplit, sửa annotation, đổi class order hoặc dùng test để tune.
