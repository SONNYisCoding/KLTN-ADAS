# Walkthrough: Chuẩn hóa Quy trình Nạp Dữ liệu Kaggle (Lựa chọn 2 - Flat Canonical Zip)

Đã hoàn thành việc cập nhật đồng bộ các tài liệu hướng dẫn tham chiếu của nhánh Triết theo quy trình Lựa chọn 2 (Flat `canonical.zip` Direct Upload), đảm bảo Kiến trúc Sạch (Clean Architecture), loại bỏ các thủ thuật rườm rà và sẵn sàng mở rộng cho giai đoạn MultiTask SOTA / End-to-End Pipeline.

## Changes Made

### Reference Documentation

#### [MODIFY] [`HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_TRIET.md`](file:///j:/Capstone/KLTN-ADAS/reference/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_TRIET.md)
- Cập nhật quy trình nạp dữ liệu chuẩn thành quy trình Lựa chọn 2 (Chuẩn hóa local 1 folder `canonical/` chứa `BDD100K`, `KITTI`, `Integration` $\rightarrow$ Nén `canonical.zip` $\rightarrow$ Upload trực tiếp lên Kaggle Datasets `kltn-adas-merged-data`).
- Loại bỏ hoàn toàn script gdown Google Drive / Notebook A rườm rà.
- Đơn giản hóa Cell 1 của Master Training Notebook: Trỏ thẳng `ADAS_DATA_ROOT = "/kaggle/input/kltn-adas-merged-data"`.

#### [MODIFY] [`PHAN_TICH_GOI_DU_LIEU_KAGGLE_ZIP_TRIET.md`](file:///j:/Capstone/KLTN-ADAS/reference/PHAN_TICH_GOI_DU_LIEU_KAGGLE_ZIP_TRIET.md)
- Phân tích chi tiết tại sao Lựa chọn 2 đạt chuẩn Kiến trúc Sạch (Clean Architecture).
- Giải thích khả năng mở rộng tuyệt vời khi upload thêm các gói dữ liệu của Khang (`03_KHANG_DEPTH_TTC`) và Quân (`02_QUAN_CULANE`) vào cùng gốc `/kaggle/input/kltn-adas-merged-data/canonical/` thông qua tính năng New Version của Kaggle.

---

### Implementation History

#### [NEW] [`implementation_plan_update_kaggle_canonical_upload_workflow.md`](file:///j:/Capstone/KLTN-ADAS/implementation_plans/implementation_plan_update_kaggle_canonical_upload_workflow.md)
Lưu trữ implementation plan riêng cho nhiệm vụ này.

#### [NEW] [`walkthrough_update_kaggle_canonical_upload_workflow.md`](file:///j:/Capstone/KLTN-ADAS/implementation_plans/walkthrough_update_kaggle_canonical_upload_workflow.md)
Lưu trữ walkthrough riêng cho nhiệm vụ này.

## Verification Results

- Đã xác nhận cả 2 file tài liệu [`HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_TRIET.md`](file:///j:/Capstone/KLTN-ADAS/reference/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_TRIET.md) và [`PHAN_TICH_GOI_DU_LIEU_KAGGLE_ZIP_TRIET.md`](file:///j:/Capstone/KLTN-ADAS/reference/PHAN_TICH_GOI_DU_LIEU_KAGGLE_ZIP_TRIET.md) được cập nhật đồng bộ, chính xác 100% theo đúng định hướng Lựa chọn 2 và duy trì các đường dẫn file markdown clickable (`file:///...`).
