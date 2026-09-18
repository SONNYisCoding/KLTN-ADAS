# Implementation Plan: Chuẩn hóa Quy trình Nạp Dữ liệu Kaggle (Lựa chọn 2 - Flat Canonical Zip)

Cập nhật toàn bộ các tài liệu tham chiếu hướng dẫn quản lý và nạp dữ liệu Kaggle cho nhánh của Triết theo quy trình Lựa chọn 2 (Gom 3 thư mục vào `canonical/` $\rightarrow$ Nén `canonical.zip` $\rightarrow$ Upload lên Kaggle Datasets `kltn-adas-merged-data`), loại bỏ các phương án gdown/symlink tạm thời.

## User Review Required

> [!IMPORTANT]
> Các file tài liệu sẽ được cập nhật đồng bộ bao gồm:
> 1. [`j:\Capstone\KLTN-ADAS\reference\HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_TRIET.md`](file:///j:/Capstone/KLTN-ADAS/reference/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_TRIET.md)
> 2. [`j:\Capstone\KLTN-ADAS\reference\PHAN_TICH_GOI_DU_LIEU_KAGGLE_ZIP_TRIET.md`](file:///j:/Capstone/KLTN-ADAS/reference/PHAN_TICH_GOI_DU_LIEU_KAGGLE_ZIP_TRIET.md)

## Proposed Changes

### Reference Documentation

#### [MODIFY] [`HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_TRIET.md`](file:///j:/Capstone/KLTN-ADAS/reference/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_TRIET.md)
- Cập nhật quy trình nạp dữ liệu chuẩn thành quy trình 1-Dataset (Flat `canonical.zip` Direct Upload).
- Loại bỏ hoàn toàn script `gdown` phức tạp ở Notebook A.
- Đơn giản hóa Cell 1 của Master Training Notebook: Chỉ cần trỏ `ADAS_DATA_ROOT = "/kaggle/input/kltn-adas-merged-data"`.

#### [MODIFY] [`PHAN_TICH_GOI_DU_LIEU_KAGGLE_ZIP_TRIET.md`](file:///j:/Capstone/KLTN-ADAS/reference/PHAN_TICH_GOI_DU_LIEU_KAGGLE_ZIP_TRIET.md)
- Phân tích chi tiết tại sao Lựa chọn 2 là chuẩn Kiến trúc Sạch (Clean Architecture).
- Giải thích khả năng mở rộng tuyệt vời khi upload thêm các gói của Khang (`03_KHANG_DEPTH_TTC`) và Quân (`02_QUAN_CULANE`) vào cùng gốc `canonical/` cho bài toán MultiTask SOTA / End-to-End Pipeline sau này.

---

### Implementation History

#### [NEW] [`implementation_plan_update_kaggle_canonical_upload_workflow.md`](file:///j:/Capstone/KLTN-ADAS/implementation_plans/implementation_plan_update_kaggle_canonical_upload_workflow.md)
Lưu trữ implementation plan riêng cho nhiệm vụ này.

## Verification Plan

### Automated / Manual Verification
- Đảm bảo các file tài liệu phản ánh chính xác 100% quy trình Lựa chọn 2.
- Kiểm tra lại các file link markdown (`file:///...`) hoạt động chính xác trong Antigravity IDE.
- Cập nhật file `walkthrough_update_kaggle_canonical_upload_workflow.md` tương ứng sau khi hoàn thành.
