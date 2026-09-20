# Implementation Plan: Cập nhật Hướng dẫn Nạp Dữ liệu Kaggle Chạy Nhóm với Cơ chế Symlink Đệ quy

Cập nhật tài liệu [`reference/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_CHAY_NHOM.md`](file:///j:/Capstone/KLTN-ADAS/reference/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_CHAY_NHOM.md) để tích hợp **Thuật toán Symlink Đệ quy (Recursive Symlink Engine)** giải quyết triệt để vấn đề xung đột thư mục con `KITTI` (chứa `Tracking/`, `Depth/`, `Object/`) và `Integration`.

## User Review Required

> [!IMPORTANT]
> - Giải thích chi tiết 2 trường hợp trùng lặp: Thư mục `Integration` (nội dung giống hệt 100%) và thư mục `KITTI` (thư mục cha cùng tên nhưng nội dung nhánh con khác nhau).
> - Cung cấp hàm Helper Python nâng cấp `setup_unified_adas_data_root()` tự động đi sâu đệ quy giải quyết xung đột mà không tốn 1 byte đĩa copy.
> - Cập nhật sơ đồ đĩa tạm `/tmp/adas_data/canonical/` minh họa rõ ràng các nhánh `KITTI/Tracking`, `KITTI/Depth`, `KITTI/Object`.

## Proposed Changes

### Core Reference (`reference/`)

#### [MODIFY] [`HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_CHAY_NHOM.md`](file:///j:/Capstone/KLTN-ADAS/reference/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_CHAY_NHOM.md)
- Bổ sung Phần 2: Phân tích Thực chứng Xung đột Dữ liệu giữa các Dataset.
- Bổ sung Phần 3: Thuật toán Helper Python `setup_unified_adas_data_root()` dạng Recursive Symlink Merge.
- Cập nhật Phần 4: Sơ đồ hợp nhất đĩa tạm `/tmp/adas_data/canonical/`.

## Verification Plan

### Manual Verification
- Kiểm tra tính toàn vẹn cú pháp markdown của tệp `HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_CHAY_NHOM.md`.
