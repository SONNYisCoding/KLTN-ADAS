# Walkthrough: Rà soát & Cập nhật Đồng bộ Tài liệu Tham chiếu (Nhánh Triết)

Đã hoàn thành rà soát và cập nhật đồng bộ tất cả 3 tài liệu tham chiếu trong thư mục `reference/` theo đúng đường dẫn đĩa Linux thực tế trên tài khoản Kaggle `sonnyiscoding` (`/kaggle/input/datasets/sonnyiscoding/...`), tích hợp chuỗi Fallback Chain 3 cấp an toàn chống crash và cập nhật đúng cấu trúc nhãn `.txt` YOLO có sẵn.

## Changes Made

### Reference Documentation

#### [MODIFY] [`CONG_VIEC_TRIET_DETECTION_TRACKING.md`](file:///j:/Capstone/KLTN-ADAS/reference/CONG_VIEC_TRIET_DETECTION_TRACKING.md)
- **Bước 2 (`TR-02`)**: Đổi mô tả sang kiểm định 69,863 nhãn Train và 10,000 nhãn Val định dạng YOLO `.txt` có sẵn trong gói `01_TRIET_KAGGLE` (`canonical/BDD100K/labels/100k/train` và `val`).
- **Cell 1**: Cập nhật đường dẫn `DATASET_INPUT_PRIMARY = "/kaggle/input/datasets/sonnyiscoding/kltn-adas-merged-data"` và `BUNDLE_FILE_PRIMARY = "/kaggle/input/datasets/sonnyiscoding/kltn-adas-source-bundle/FULL_SOURCE_BUNDLE.md"` kèm chuỗi Fallback Chain 3 cấp an toàn.
- **Cell 3**: Cập nhật đoạn code tạo Symlink 0.01s nối trực tiếp thư mục `images/100k` và `labels/100k` (`.txt`) vào `/kaggle/working/bdd100k_yolo`.

#### [MODIFY] [`HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_TRIET.md`](file:///j:/Capstone/KLTN-ADAS/reference/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_TRIET.md)
- **Cell 1**: Cập nhật đồng bộ khai báo `DATASET_INPUT_PRIMARY` và `BUNDLE_FILE_PRIMARY` theo đường dẫn thực tế của tài khoản `sonnyiscoding` cùng chuỗi Fallback Chain 3 cấp.

#### [MODIFY] [`PHAN_TICH_GOI_DU_LIEU_KAGGLE_ZIP_TRIET.md`](file:///j:/Capstone/KLTN-ADAS/reference/PHAN_TICH_GOI_DU_LIEU_KAGGLE_ZIP_TRIET.md)
- **Mục 3**: Cập nhật đường dẫn tham chiếu thực tế `/kaggle/input/datasets/sonnyiscoding/kltn-adas-merged-data` cho Bước 3.

---

### Implementation History

#### [NEW] [`implementation_plan_align_kaggle_dataset_paths.md`](file:///j:/Capstone/KLTN-ADAS/implementation_plans/implementation_plan_align_kaggle_dataset_paths.md)
Lưu trữ implementation plan riêng cho nhiệm vụ này.

#### [NEW] [`walkthrough_align_kaggle_dataset_paths.md`](file:///j:/Capstone/KLTN-ADAS/implementation_plans/walkthrough_align_kaggle_dataset_paths.md)
Lưu trữ walkthrough riêng cho nhiệm vụ này.

## Verification Results

- Đã xác nhận 3 file tài liệu [`CONG_VIEC_TRIET_DETECTION_TRACKING.md`](file:///j:/Capstone/KLTN-ADAS/reference/CONG_VIEC_TRIET_DETECTION_TRACKING.md), [`HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_TRIET.md`](file:///j:/Capstone/KLTN-ADAS/reference/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_TRIET.md) và [`PHAN_TICH_GOI_DU_LIEU_KAGGLE_ZIP_TRIET.md`](file:///j:/Capstone/KLTN-ADAS/reference/PHAN_TICH_GOI_DU_LIEU_KAGGLE_ZIP_TRIET.md) được cập nhật đồng bộ 100%, bảo đảm tính chính xác thực tế và đường dẫn file markdown clickable (`file:///...`).
