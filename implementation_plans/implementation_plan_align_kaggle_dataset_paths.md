# Implementation Plan: Rà soát & Cập nhật Đồng bộ Tài liệu Tham chiếu (Nhánh Triết)

Rà soát toàn bộ các file tài liệu trong thư mục `reference/` và cập nhật chính xác 100% theo các phát hiện kỹ thuật thực tế:
1. Đường dẫn thực tế đĩa Kaggle cho tài khoản `sonnyiscoding`: `/kaggle/input/datasets/sonnyiscoding/...` kèm chuỗi Fallback Chain 3 cấp an toàn chống crash.
2. Cập nhật Bước 2 & Cell 3 của Notebook Master: Sử dụng trực tiếp nhãn `.txt` YOLO đã được tiền xử lý sẵn trong `canonical/BDD100K/labels/100k/train` và `val` (không đi tìm file `.json` không tồn tại).

## User Review Required

> [!IMPORTANT]
> Các file tài liệu sẽ được cập nhật đồng bộ bao gồm:
> 1. [`j:\Capstone\KLTN-ADAS\reference\CONG_VIEC_TRIET_DETECTION_TRACKING.md`](file:///j:/Capstone/KLTN-ADAS/reference/CONG_VIEC_TRIET_DETECTION_TRACKING.md)
> 2. [`j:\Capstone\KLTN-ADAS\reference\HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_TRIET.md`](file:///j:/Capstone/KLTN-ADAS/reference/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_TRIET.md)
> 3. [`j:\Capstone\KLTN-ADAS\reference\PHAN_TICH_GOI_DU_LIEU_KAGGLE_ZIP_TRIET.md`](file:///j:/Capstone/KLTN-ADAS/reference/PHAN_TICH_GOI_DU_LIEU_KAGGLE_ZIP_TRIET.md)

## Proposed Changes

### Reference Documentation

#### [MODIFY] [`CONG_VIEC_TRIET_DETECTION_TRACKING.md`](file:///j:/Capstone/KLTN-ADAS/reference/CONG_VIEC_TRIET_DETECTION_TRACKING.md)
- Cập nhật Bước 2 (Mục `TR-02`): Đổi mô tả thao tác phù hợp với thực tế nhãn `.txt` YOLO đã có sẵn trong `labels/100k/train` và `val`.
- Cập nhật Cell 1: Thêm đường dẫn `DATASET_INPUT = "/kaggle/input/datasets/sonnyiscoding/kltn-adas-merged-data"`, `BUNDLE_FILE = "/kaggle/input/datasets/sonnyiscoding/kltn-adas-source-bundle/FULL_SOURCE_BUNDLE.md"`, và chuỗi Fallback Chain 3 cấp an toàn.
- Cập nhật Cell 3: Chuyển sang tạo Symlink kết nối `images/100k` và `labels/100k` (.txt) trực tiếp vào `/kaggle/working/bdd100k_yolo`.

#### [MODIFY] [`HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_TRIET.md`](file:///j:/Capstone/KLTN-ADAS/reference/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_TRIET.md)
- Cập nhật toàn bộ các ví dụ đường dẫn sang `/kaggle/input/datasets/sonnyiscoding/...` kèm Fallback Chain.
- Giữ nguyên mã nguồn bung 69 files từ `FULL_SOURCE_BUNDLE.md` trong Cell 1.

#### [MODIFY] [`PHAN_TICH_GOI_DU_LIEU_KAGGLE_ZIP_TRIET.md`](file:///j:/Capstone/KLTN-ADAS/reference/PHAN_TICH_GOI_DU_LIEU_KAGGLE_ZIP_TRIET.md)
- Cập nhật các đường dẫn tham chiếu Kaggle trong báo cáo phân tích theo đường dẫn thực tế `/kaggle/input/datasets/sonnyiscoding/...`.

---

### Implementation History

#### [NEW] [`implementation_plan_align_kaggle_dataset_paths.md`](file:///j:/Capstone/KLTN-ADAS/implementation_plans/implementation_plan_align_kaggle_dataset_paths.md)
Lưu trữ implementation plan riêng cho nhiệm vụ này.

## Verification Plan

### Automated / Manual Verification
- Kiểm tra tính đồng nhất, chính xác về mặt đường dẫn và cú pháp code giữa cả 3 tài liệu.
- Đảm bảo các liên kết file markdown (`file:///...`) hoạt động chính xác trong Antigravity IDE.
- Cập nhật file `walkthrough_align_kaggle_dataset_paths.md` tương ứng sau khi hoàn thành.
