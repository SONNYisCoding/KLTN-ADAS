# Implementation Plan: Cập nhật Hướng dẫn Quản lý & Nạp Dữ liệu Kaggle cho Quân

Cập nhật tài liệu [`reference_quan/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_QUAN.md`](file:///j:/Capstone/KLTN-ADAS/reference_quan/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_QUAN.md) để tích hợp **Sơ đồ cây thư mục chi tiết 4 cấp (Multi-level Directory Tree)** và quy trình giải nén tối ưu đĩa.

## User Review Required

> [!IMPORTANT]
> - Tích hợp cấu trúc cây thư mục 4 cấp cho gói `02_QUAN_CULANE` khi mount trên Kaggle.
> - Bổ sung chi tiết các đường dẫn `driver_23_30frame`, `laneseg_label_w16`, `list/test_split/` và định dạng tệp Level 4 (`.jpg`, `.lines.txt`, `.png`).

## Proposed Changes

### Reference Documentation (`reference_quan/`)

#### [MODIFY] [`HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_QUAN.md`](file:///j:/Capstone/KLTN-ADAS/reference_quan/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_QUAN.md)
- Thêm Phần 3: Sơ đồ cây thư mục chi tiết 4 cấp của gói `02_QUAN_CULANE`.
- Giải thích định dạng tệp cấp 4 (`.jpg`, `.lines.txt`, `.png`, `testX_*.txt`).

## Verification Plan

### Manual Verification
- Kiểm tra tính toàn vẹn markdown của tệp `HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_QUAN.md`.
