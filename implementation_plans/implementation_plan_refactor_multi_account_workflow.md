# Implementation Plan: Refactor Multi-Account Workflow & Notebook Pipeline

Chuẩn hóa và đồng bộ tài liệu hướng dẫn và notebook pipeline cho nhánh Detection & Tracking (`Triết`), phản ánh chính xác chiến lược Multi-Account 2 Giai đoạn (Phase 1 Screening song song trên 3 account -> Phase 2 Execution tuần tự trên Account 1).

## Proposed Changes

### Reference Documentation

#### [MODIFY] [`TIEN_DO_VA_DOI_CHIEU_SOURCE_CODE.md`](file:///j:/Capstone/KLTN-ADAS/reference/TIEN_DO_VA_DOI_CHIEU_SOURCE_CODE.md)
- Cập nhật Mục 3.3.2 phản ánh bảng phân bổ 2 giai đoạn: Phase 1 Parallel Screening (`TR-04`, `TR-05`, `TR-06` trên Accounts 1-3) và Phase 2 Sequential Execution (`TR-07` đến `TR-12` trên Account 1).
- Cập nhật Mục 4 Action Items timeline khớp với phân bổ mốc thời gian thực hiện.

#### [MODIFY] [`CONG_VIEC_TRIET_DETECTION_TRACKING.md`](file:///j:/Capstone/KLTN-ADAS/reference/CONG_VIEC_TRIET_DETECTION_TRACKING.md)
- Cập nhật Bước 4 (`TR-04`, `TR-05`, `TR-06`) hướng dẫn cách bật đồng thời 3 phiên Screening trên 3 tài khoản Kaggle.
- Cập nhật Cell 5, 6, 7 thành pipeline linh hoạt (dùng `MODEL_VARIANT` và `RUN_NAME` động), tránh việc ghi đè log hoặc kết quả khi thực thi.

### Source Repack

#### [EXECUTE] [`pack_bundle.py`](file:///j:/Capstone/KLTN-ADAS/reference/pack_bundle.py)
- Chạy script đóng gói lại `FULL_SOURCE_BUNDLE.md` đảm bảo chứa 72 file mã nguồn gốc.

## Verification Plan

### Manual Verification
- Kiểm tra tính nhất quán giữa Mục 3.3.2 (`TIEN_DO_VA_DOI_CHIEU_SOURCE_CODE.md`), Bước 4 (`CONG_VIEC_TRIET_DETECTION_TRACKING.md`) và mã nguồn Cell 5, 6, 7.
- Xác nhận script `pack_bundle.py` nạp đúng 72 files.
