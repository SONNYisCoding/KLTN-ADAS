# KẾ HOẠCH THỰC HIỆN: CẬP NHẬT KIẾN TRÚC PHÂN TÁCH MULTI-DATASET TRÊN KAGGLE

---

## 🎯 Mục Tiêu
Cập nhật toàn diện hệ thống quy tắc Agent (`AGENTS.md`), các tài liệu quản lý dữ liệu (`HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_TRIET.md`), và tài liệu triển khai Notebook (`NOTEBOOK_FINETUNE_15_EPOCHS_CHUA_CHAY_YOLOV10S.md`) để đồng bộ hoàn toàn với kiến trúc 3 Dataset mới được người dùng chuẩn hóa trên Kaggle:
1. **`kltn-adas-merged-data`** (4.69 GB, 160k files): Chuyên biệt BDD100K 10 lớp hoàn chỉnh (`images/100k` và `labels/100k`).
2. **`kltn-adas-integration-data`** (5.33 GB): Chuyên biệt Integration splits và KITTI Tracking.
3. **`kltn-adas-config`**: Cấu hình YAML dùng chung cho toàn bộ pipeline.

---

## 📋 Nhiệm Vụ Cụ Thể
- [x] **Bước 1**: Cập nhật `AGENTS.md` (Mục 4.6 Giai đoạn 2 và Mục 4.7 Kiến trúc Multi-Dataset Kaggle chính thức).
- [x] **Bước 2**: Cập nhật tài liệu hướng dẫn nhánh Triết `reference/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_TRIET.md` phản ánh đúng cấu trúc 2 dataset dữ liệu và dataset config chung.
- [x] **Bước 3**: Cập nhật mã nguồn `reference/NOTEBOOK_FINETUNE_15_EPOCHS_CHUA_CHAY_YOLOV10S.md`:
  - Loại bỏ hoàn toàn các đoạn code symlink / monkey-patch tạm thời.
  - Tự động nạp trực tiếp `BDD100K` 10 lớp từ `kltn-adas-merged-data`.
  - Nạp chuỗi KITTI Tracking từ `kltn-adas-integration-data`.
  - Thiết lập chuẩn xác chế độ Fine-tuning 15 epochs chất lượng cao.
- [x] **Bước 4**: Tạo tài liệu nghiệm thu `walkthrough_update_dataset_split_architecture.md`.
