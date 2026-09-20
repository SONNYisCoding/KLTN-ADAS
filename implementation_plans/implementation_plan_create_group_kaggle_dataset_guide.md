# Implementation Plan: Hướng dẫn Quản lý & Nạp Dữ liệu Kaggle Chạy Nhóm

Biên soạn tệp tài liệu hướng dẫn kỹ thuật dùng chung cho cả nhóm [`reference/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_CHAY_NHOM.md`](file:///j:/Capstone/KLTN-ADAS/reference/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_CHAY_NHOM.md) về quy chuẩn đặt tên 3 Kaggle Private Datasets và cơ chế tự động gom dữ liệu Symlink an toàn.

## User Review Required

> [!IMPORTANT]
> - Quy chuẩn 3 tên Kaggle Private Datasets: `kltn-adas-merged-data`, `kltn-adas-merged-data-depth`, `kltn-adas-merged-data-culane`.
> - Tích hợp hàm Helper Python `setup_unified_adas_data_root()` theo cơ chế Strict Whitelist Isolation (chỉ gom đúng 3 dataset tên chuẩn, cách ly tuyệt đối với các dataset khác).
> - Chuẩn hóa Cell 1 cho tất cả Master Notebooks của Triết, Khang và Quân.

## Proposed Changes

### Core Reference (`reference/`)

#### [NEW] [`HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_CHAY_NHOM.md`](file:///j:/Capstone/KLTN-ADAS/reference/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_CHAY_NHOM.md)
- Hướng dẫn toàn diện quy chuẩn tên gọi dataset, nguyên lý Symlink không tốn đĩa, script Cell 1 tự động gộp `ADAS_DATA_ROOT` và quy trình kiểm định.

## Verification Plan

### Manual Verification
- Kiểm tra tính tồn tại và đường dẫn tệp `HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_CHAY_NHOM.md` trong `reference/`.
