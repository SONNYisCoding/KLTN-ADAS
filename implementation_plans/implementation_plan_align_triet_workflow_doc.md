# Implementation Plan - Aligning CONG_VIEC_TRIET_DETECTION_TRACKING.md with Kaggle Data Workflow and Code Base

Rà soát toàn bộ tài liệu [CONG_VIEC_TRIET_DETECTION_TRACKING.md](file:///j:/Capstone/KLTN-ADAS/reference/CONG_VIEC_TRIET_DETECTION_TRACKING.md) để cập nhật chính xác quy trình nạp dữ liệu từ Google Drive (gộp `01_TRIET_KAGGLE` và `00_SHARED_INTEGRATION` vào `ADAS_DATA_ROOT`), sửa đường dẫn file link, và đồng bộ cú pháp CLI positional arguments của `bdd100k.py` trong tất cả các bước.

## User Review Required

> [!IMPORTANT]
> - Giữ nguyên định hướng tập trung 100% vào Hướng Baseline gốc (YOLOv10n/s/m + ByteTrack).
> - Chuẩn hóa Cell 1 trong BƯỚC 11 với đoạn code tải ZIP tự động từ Google Drive.
> - Cập nhật cú pháp Positional Arguments cho `bdd100k.py` trong BƯỚC 2.

## Proposed Changes

### Reference Documentation

#### [MODIFY] [CONG_VIEC_TRIET_DETECTION_TRACKING.md](file:///j:/Capstone/KLTN-ADAS/reference/CONG_VIEC_TRIET_DETECTION_TRACKING.md)

1. **Cập nhật BƯỚC 2 (TR-02)**:
   - Sửa câu lệnh gọi `python -m adas_baselines.detection.bdd100k` thành positional arguments (bỏ các cờ `--annotations`, `--images`, `--output`).
   - Cập nhật đường dẫn tham chiếu file link về workspace `j:\Capstone\KLTN-ADAS\Phân chia\Triết\`.

2. **Cập nhật BƯỚC 11 (Notebook Master 7-Cells)**:
   - Cell 1: Thêm đoạn mã tải tự động 2 file ZIP (`01_TRIET_KAGGLE.zip` và `00_SHARED_INTEGRATION.zip`) từ Google Drive thông qua `gdown`, giải nén vào `ADAS_DATA_ROOT=/kaggle/working/data`, dọn dẹp file zip tạm và giải nén source code bundle.
   - Cell 3: Chuẩn hóa câu lệnh convert BDD100K positional args và tạo Symlink ảnh.

## Verification Plan

### Automated Tests
- Kiểm tra toàn bộ cú pháp Python trong 7 Cells.
- Đảm bảo các đường dẫn link markdown trỏ đúng file trong repository.

### Manual Verification
- Đảm bảo người dùng có thể copy mã nguồn từ BƯỚC 11 trực tiếp lên Kaggle Notebook và chạy **Save & Run All** thành công.
