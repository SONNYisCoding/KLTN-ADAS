# Implementation Plan - Cập Nhật Toàn Diện Cấu Trúc, Mã Nguồn & Vai Trò Pipeline Độc Lập Gói 01_TRIET_KAGGLE

## 1. Mục tiêu
- Cập nhật tài liệu `reference/PHAN_TICH_GOI_DU_LIEU_KAGGLE_ZIP_TRIET.md` theo Phương án A đã thống nhất với người dùng:
  - Tích hợp toàn văn mã nguồn, cấu hình (`bdd100k.yaml`, `dataset_catalog.json`, `package_summary.json`, `mount_points.json`, `README_START_HERE.md`, `KAGGLE_UPLOAD.md`, `prepare_member_view.py`, `verify_data.py`).
  - Phân tích chi tiết và khẳng định vai trò của gói `01_TRIET_KAGGLE` đối với việc chạy **Pipeline Độc Lập** của Triết (Pha 1: Huấn luyện detector độc lập trên BDD100K; Pha 2: Gộp với `00_SHARED_INTEGRATION` để chạy bám vết ByteTrack và đối chiếu nhãn ground-truth 3D `label_02`).
  - Tuân thủ quy định nghiêm ngặt về Baseline gốc (loại bỏ thuật ngữ phỏng đoán về multitask SOTA không thuộc phạm vi).
  - Đảm bảo toàn bộ liên kết tệp đều có thể nhấp chuột được (`file:///...`).

## 2. Các bước thực hiện
1. **Biên soạn nội dung cập nhật** cho `reference/PHAN_TICH_GOI_DU_LIEU_KAGGLE_ZIP_TRIET.md`.
2. **Kiểm tra tính toàn vẹn và chính xác** của các đoạn mã nguồn và cấu hình được đưa vào.
3. **Lập Walkthrough chi tiết** tại `implementation_plans/walkthrough_cap_nhat_goi_du_lieu_triet_kaggle.md`.
