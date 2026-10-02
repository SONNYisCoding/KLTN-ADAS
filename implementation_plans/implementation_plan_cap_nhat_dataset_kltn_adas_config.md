# Implementation Plan - Cập nhật thông tin Dataset kltn-adas-config vào Tài liệu Quản lý Dữ liệu Kaggle

## 1. Mục tiêu
Cập nhật đầy đủ và chuẩn xác thông tin về Kaggle Private Dataset mới **`kltn-adas-config`** vào hai tài liệu:
1. `reference/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_TRIET.md` (hướng dẫn cho nhánh Triết).
2. `reference/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_CHAY_NHOM.md` (hướng dẫn cho toàn nhóm).

Dataset `kltn-adas-config` đóng vai trò là tầng Cấu hình & Siêu dữ liệu (Config & Metadata Layer) siêu nhẹ (~50 MB), độc lập hoàn toàn với Data Payload (`kltn-adas-merged-data` 10.59 GB), chứa 2 thư mục:
- **`00_itegration`**: Chứa toàn bộ nội dung trong `h:\My Drive\KLTN-ADAS\Data\00_SHARED_INTEGRATION` (ngoại trừ thư mục `canonical`).
- **`01_detection_tracking`**: Chứa toàn bộ nội dung trong `h:\My Drive\KLTN-ADAS\Data\01_TRIET_KAGGLE\01_TRIET_KAGGLE` (ngoại trừ thư mục `canonical`).

## 2. Các nội dung cần cập nhật

### 2.1. Trong `reference/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_TRIET.md`
- Cập nhật sơ đồ kiến trúc 3 tầng trên Kaggle:
  - Tầng 1 (Data Payload): `kltn-adas-merged-data`
  - Tầng 2 (Source Code): `kltn-adas-source-bundle`
  - Tầng 3 (Config & Metadata): `kltn-adas-config`
- Chi tiết cấu trúc cây thư mục của `kltn-adas-config`:
  - `00_itegration/` (configs timebase, catalog, verification scripts, checksums)
  - `01_detection_tracking/` (`bdd100k.yaml`, catalog, verification scripts, checksums)
- Bổ sung cấu hình đường dẫn chuẩn trong mã Python Cell 1:
  - Khai báo và fallback cho `ADAS_CONFIG_ROOT` trỏ tới `/kaggle/input/kltn-adas-config` hoặc `/kaggle/input/datasets/sonnyiscoding/kltn-adas-config`.
  - Hướng dẫn lấy file cấu hình chuẩn `bdd100k.yaml` từ `01_detection_tracking/bdd100k.yaml`.
  - Hướng dẫn tham chiếu cấu hình `timebase.template.yaml` và devkit verification từ `00_itegration/`.

### 2.2. Trong `reference/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_CHAY_NHOM.md`
- Cập nhật bảng quy chuẩn các Dataset của nhóm trên Kaggle, bổ sung dataset tiện ích dùng chung `kltn-adas-config`.
- Trình bày chi tiết vai trò của 2 thư mục `00_itegration` và `01_detection_tracking`.
- Bổ sung vào Cell 1 (hoặc helper function) biến môi trường `ADAS_CONFIG_ROOT` để các thành viên (Triết, Khang, Quân) có thể dùng chung khi chạy các script kiểm định, nạp cấu hình thời gian chuẩn (timebase) và pipeline devkit.

## 3. Các bước thực hiện
1. Soạn thảo và lưu file kế hoạch `implementation_plan_cap_nhat_dataset_kltn_adas_config.md`.
2. Chỉnh sửa cập nhật `reference/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_TRIET.md`.
3. Chỉnh sửa cập nhật `reference/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_CHAY_NHOM.md`.
4. Tạo walkthrough ghi nhận chi tiết thay đổi `walkthrough_cap_nhat_dataset_kltn_adas_config.md`.
5. Báo cáo hoàn tất tới người dùng với đầy đủ đường dẫn markdown có thể click trực tiếp.
