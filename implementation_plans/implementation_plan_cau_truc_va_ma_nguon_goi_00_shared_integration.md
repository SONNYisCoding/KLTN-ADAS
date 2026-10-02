# Implementation Plan - Tra Cứu và Lưu Trữ Toàn Bộ Cấu Trúc, Mã Nguồn Gói 00_SHARED_INTEGRATION

## 1. Mục tiêu
- Trích xuất và hệ thống hóa toàn bộ cấu trúc thư mục, tập lệnh thực thi (`prepare_member_view.py`, `verify_data.py`), các tệp cấu hình JSON (`package_summary.json`, `dataset_catalog.json`, `mount_points.json`, `canonical/Integration/summary.json`), tệp mẫu `manifest.jsonl`, ma trận camera `calib/0000.txt`, và nhãn 3D `label_02/0000.txt` từ gói `h:\My Drive\KLTN-ADAS\Data\00_SHARED_INTEGRATION` (dung lượng 5.32 GiB, 6,607 files).
- Loại trừ dữ liệu ảnh binary thô (`.png`), tạo một tài liệu tham chiếu Markdown duy nhất tại `e:\KLTN-ADAS\reference\CAU_TRUC_VA_MA_NGUON_GOI_00_SHARED_INTEGRATION.md` để người dùng và agent có thể tra cứu, sao chép code/config tức thì mà không cần quét lại Google Drive.

## 2. Các bước thực hiện
1. **Kiểm tra và trích xuất cấu trúc thư mục thực tế** của `h:\My Drive\KLTN-ADAS\Data\00_SHARED_INTEGRATION`.
2. **Đọc và tích hợp toàn văn mã nguồn Python**:
   - `prepare_member_view.py`: Script quản lý mounting view (Junction/Symlink/Copy) cho Triết, Quân, Khang.
   - `verify_data.py`: Script kiểm tra tính toàn vẹn và ánh xạ dữ liệu (Dev 15 seqs, Val 3 seqs, image_02, calib, label_02).
3. **Đọc và tích hợp toàn văn các tệp cấu hình JSON**:
   - `package_summary.json`
   - `dataset_catalog.json`
   - `mount_points.json`
   - `canonical/Integration/summary.json`
4. **Trích xuất định dạng mẫu**:
   - `manifest.jsonl`
   - `calib/0000.txt` (Trích xuất các ma trận chiếu camera P2, R_rect, Tr_velo_to_cam)
   - `label_02/0000.txt` (Cấu trúc nhãn 3D Tracking KITTI)
5. **Biên soạn tài liệu tham chiếu toàn diện** tại `reference/CAU_TRUC_VA_MA_NGUON_GOI_00_SHARED_INTEGRATION.md`.
6. **Kiểm tra tính hoàn chỉnh và tạo Walkthrough**.
