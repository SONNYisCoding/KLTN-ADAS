# Walkthrough - Cập nhật Thông tin Dataset kltn-adas-config vào Tài liệu Quản lý Dữ liệu Kaggle

## 1. Mục tiêu và Bối cảnh
Nhằm tách biệt rõ ràng giữa **Data Payload nặng** (`kltn-adas-merged-data`, 10.59 GB) và **Tầng Cấu hình & Siêu dữ liệu nhẹ** (~50 MB), nhóm đã thống nhất bổ sung Kaggle Private Dataset **`kltn-adas-config`**.

Dataset `kltn-adas-config` chứa 2 thư mục con theo cấu trúc phân tách chuẩn xác:
- **`00_itegration`**: Chứa toàn bộ nội dung trong [`h:\My Drive\KLTN-ADAS\Data\00_SHARED_INTEGRATION`](file:///h:/My%20Drive/KLTN-ADAS/Data/00_SHARED_INTEGRATION) ngoại trừ thư mục `canonical/`.
- **`01_detection_tracking`**: Chứa toàn bộ nội dung trong [`h:\My Drive\KLTN-ADAS\Data\01_TRIET_KAGGLE\01_TRIET_KAGGLE`](file:///h:/My%20Drive/KLTN-ADAS/Data/01_TRIET_KAGGLE/01_TRIET_KAGGLE) ngoại trừ thư mục `canonical/`.

Tài liệu hướng dẫn đã được cập nhật để cung cấp căn cứ chuẩn xác về đường dẫn (`/kaggle/input/kltn-adas-config/...`) phục vụ quá trình viết code, cấu hình và chạy thực nghiệm trên Kaggle.

---

## 2. Chi tiết các nội dung đã cập nhật

### 2.1. Cập nhật tài liệu nhánh Triết: [`HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_TRIET.md`](file:///e:/KLTN-ADAS/reference/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_TRIET.md)
1. **Kiến trúc 3 tầng trên Kaggle (Mục 1)**:
   - Tầng 1: Data Payload (`kltn-adas-merged-data` - 10.59 GB).
   - Tầng 2: Source Code Bundle (`kltn-adas-source-bundle` - ~300 KB).
   - Tầng 3: Config & Metadata Layer (`kltn-adas-config` - ~50 MB).
2. **Cấu trúc cây thư mục chi tiết của `kltn-adas-config` (Mục 2)**:
   - `00_itegration/`: `configs/timebase.template.yaml`, `frozen_checkpoints/README.md`, `prepare_member_view.py`, `verify_data.py`, `package_summary.json`, `dataset_catalog.json`, `mount_points.json`, `package_inventory.csv`, `SHA256SUMS.txt`, `SEALED_TEST_NOTICE.md`.
   - `01_detection_tracking/`: `bdd100k.yaml`, `dataset_catalog.json`, `package_summary.json`, `mount_points.json`, `prepare_member_view.py`, `verify_data.py`, `package_inventory.csv`, `SHA256SUMS.txt`, `README_START_HERE.md`, `KAGGLE_UPLOAD.md`.
3. **Quy trình nạp và tạo dataset (Mục 3.2)**: Hướng dẫn đóng gói và upload riêng thư mục `kltn-adas-config`.
4. **Cập nhật Cell 1 Clean Architecture (Mục 4)**:
   - Thêm biến môi trường `ADAS_CONFIG_ROOT` trỏ tới `/kaggle/input/kltn-adas-config` (với fallback chain).
   - Kiểm tra trực tiếp file cấu hình vàng `bdd100k.yaml` tại `/kaggle/input/kltn-adas-config/01_detection_tracking/bdd100k.yaml`.

---

### 2.2. Cập nhật tài liệu toàn nhóm: [`HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_CHAY_NHOM.md`](file:///e:/KLTN-ADAS/reference/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_CHAY_NHOM.md)
1. **Bảng quy chuẩn Datasets nhóm (Mục 1)**:
   - Bổ sung `kltn-adas-config` vào bảng phân loại với vai trò **Config & Metadata Dùng chung (Toàn nhóm)**.
   - Thuyết minh chi tiết nội dung của `00_itegration` và `01_detection_tracking`.
2. **Mã Python Helper trong Cell 1 (Mục 4)**:
   - Bổ sung bước 4 tự động định tuyến `ADAS_CONFIG_ROOT` tới `kltn-adas-config`.
3. **Cấu trúc đĩa thống nhất (Mục 6)**:
   - Trình bày trực quan cây đĩa của cả hai tầng: `$ADAS_DATA_ROOT/` (chứa dữ liệu `canonical/`) và `$ADAS_CONFIG_ROOT/` (chứa `00_itegration/` và `01_detection_tracking/`).
4. **Smoke Check kiểm định tự động (Mục 7)**:
   - Bổ sung assertions kiểm tra file `00_itegration/configs/timebase.template.yaml` và `01_detection_tracking/bdd100k.yaml`.

---

## 3. Bảng tra cứu đường dẫn chuẩn khi viết Code

| Mục đích sử dụng | Đường dẫn chuẩn trên Kaggle Kernel |
|---|---|
| Gốc thư mục Cấu hình & Siêu dữ liệu | `os.environ["ADAS_CONFIG_ROOT"]` (`/kaggle/input/kltn-adas-config`) |
| File cấu hình huấn luyện YOLOv10 (Triết) | `/kaggle/input/kltn-adas-config/01_detection_tracking/bdd100k.yaml` |
| Script kiểm định dữ liệu nhánh Triết | `/kaggle/input/kltn-adas-config/01_detection_tracking/verify_data.py` |
| Template cấu hình đồng bộ thời gian Timebase (Nhóm) | `/kaggle/input/kltn-adas-config/00_itegration/configs/timebase.template.yaml` |
| Script kiểm định dữ liệu gói dùng chung (Nhóm) | `/kaggle/input/kltn-adas-config/00_itegration/verify_data.py` |
| Thông báo Sealed Test & Hướng dẫn sử dụng | `/kaggle/input/kltn-adas-config/00_itegration/SEALED_TEST_NOTICE.md` |
