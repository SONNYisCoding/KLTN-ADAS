# Walkthrough: Hướng dẫn Quản lý & Nạp Dữ liệu Kaggle Chạy Nhóm

Đã khởi tạo thành công tệp tài liệu hướng dẫn kỹ thuật dùng chung cho cả nhóm [`HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_CHAY_NHOM.md`](file:///j:/Capstone/KLTN-ADAS/reference/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_CHAY_NHOM.md) trong thư mục `reference/`.

## Changes Made

### Core Reference Documentation in `reference/`

#### [NEW] [`HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_CHAY_NHOM.md`](file:///j:/Capstone/KLTN-ADAS/reference/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_CHAY_NHOM.md)
- Chuẩn hóa quy chuẩn 3 tên Kaggle Private Datasets:
  1. `kltn-adas-merged-data` (Triết)
  2. `kltn-adas-merged-data-depth` (Khang)
  3. `kltn-adas-merged-data-culane` (Quân)
- Cung cấp hàm Helper Python `setup_unified_adas_data_root()` theo cơ chế Strict Whitelist Isolation (chỉ gom đúng 3 dataset tên chuẩn, cách ly tuyệt đối với các dataset khác).
- Chuẩn hóa cấu trúc đĩa `$ADAS_DATA_ROOT/canonical/` và mã kiểm định cho Cell 1 của tất cả Master Notebooks.

## Verification Results

1. Đã kiểm tra tính toàn vẹn cú pháp markdown của tệp `j:\Capstone\KLTN-ADAS\reference\HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_CHAY_NHOM.md`.
2. Tài liệu đã phản ánh chính exact phương án symlink whitelist an toàn tuyệt đối.
