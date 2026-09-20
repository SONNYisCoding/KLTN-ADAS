# Implementation Plan - Create Group Source Bundle & Update Group Kaggle Guide

Duy trì nguyên tắc làm việc:
1. Lưu file `implementation_plan_create_group_source_bundle.md` riêng trong `j:\Capstone\KLTN-ADAS\implementation_plans\`.
2. Sau khi hoàn thành lưu `walkthrough_create_group_source_bundle.md` riêng tương ứng.
3. Không phỏng đoán hay tự bịa thông tin; kiểm tra thực tế 100%.

## Proposed Changes

### 1. Script Đóng gói Group Source Bundle (`reference/pack_bundle_group.py`)
#### [NEW] [`reference/pack_bundle_group.py`](file:///j:/Capstone/KLTN-ADAS/reference/pack_bundle_group.py)
- Nhân bản từ `reference/pack_bundle.py`.
- Thiết lập đóng gói 76 tệp:
  - Tất cả các tệp mã nguồn Python/YAML/Shell/Tests/Notebooks từ `Phân chia/Triết` (72 tệp).
  - Tích hợp thêm 4 tệp CULane manifest (`culane_summary.json`, `culane_test.jsonl`, `culane_train.jsonl`, `culane_val.jsonl`) từ `Phân chia/Quân/manifests/`.
  - Thay thế `DATASET_PATHS.md` bằng `DATASET_PATHS_GROUP.md` hợp nhất cả 3 track.
- Đóng gói theo chuẩn an toàn `=== START FILE: path ===` có SHA-256 integrity metadata.

### 2. Tài liệu Đường dẫn Dữ liệu Nhóm (`reference/DATASET_PATHS_GROUP.md`)
#### [NEW] [`reference/DATASET_PATHS_GROUP.md`](file:///j:/Capstone/KLTN-ADAS/reference/DATASET_PATHS_GROUP.md)
- Tổng hợp đường dẫn dữ liệu của cả 3 track (Triết: BDD100K/Tracking, Khang: KITTI Depth/Object/CCD, Quân: CULane/Integration).
- Hướng dẫn thiết lập `ADAS_DATA_ROOT` cho cả môi trường Kaggle Kernel và Máy cục bộ (Local Windows/Linux).

### 3. Bộ Mã nguồn Đầy đủ Nhóm (`reference/FULL_SOURCE_BUNDLE_GROUP.md`)
#### [NEW] [`reference/FULL_SOURCE_BUNDLE_GROUP.md`](file:///j:/Capstone/KLTN-ADAS/reference/FULL_SOURCE_BUNDLE_GROUP.md)
- Tệp bundle được tạo tự động bởi `pack_bundle_group.py`. Chứa nguyên văn 76 tệp mã nguồn và manifest.
- Đi kèm `restore_bundle_group.py` giúp bung toàn bộ 76 tệp ra Kaggle Kernel Free / GPU T4 / P100 chỉ bằng 1 câu lệnh.

### 4. Cập nhật Hướng dẫn Nạp Dữ liệu Kaggle Nhóm (`reference/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_CHAY_NHOM.md`)
#### [MODIFY] [`reference/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_CHAY_NHOM.md`](file:///j:/Capstone/KLTN-ADAS/reference/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_CHAY_NHOM.md)
- Bổ sung Mục phân tích thực chứng sự khác nhau giữa 3 Bundle (Triết, Khang, Quân).
- Hướng dẫn sử dụng `FULL_SOURCE_BUNDLE_GROUP.md` làm Master Bundle kết hợp Cell 1 Symlink Đệ quy để thực thi Pipeline cả nhóm.

## Verification Plan

### Automated Verification
- Run `python j:\Capstone\KLTN-ADAS\reference\pack_bundle_group.py` to generate `FULL_SOURCE_BUNDLE_GROUP.md`.
- Verify total file count packed is 76 files.
- Verify SHA-256 checksums and restore functionality using a scratch test script.

### Manual Verification
- Verify markdown rendering and links in `HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_CHAY_NHOM.md`.
