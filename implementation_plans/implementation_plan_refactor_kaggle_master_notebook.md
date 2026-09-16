# Implementation Plan - Kaggle Master Notebook Refactoring for Baseline Detection & Tracking

Chuyển thể và cập nhật tài liệu [CONG_VIEC_TRIET_DETECTION_TRACKING.md](file:///j:/Capstone/KLTN-ADAS/reference/CONG_VIEC_TRIET_DETECTION_TRACKING.md) (đặc biệt là BƯỚC 11: Notebook Master 7-Cells trên Kaggle) để tuân thủ 100% mã nguồn Baseline hiện có trong [Phân chia/Triết](file:///j:/Capstone/KLTN-ADAS/Ph%C3%A2n%20chia/Tri%E1%BA%BFt), khắc phục triệt để các lỗi dependency warning ở Cell 1 và lỗi missing directory ở Cell 2.

## User Review Required

> [!IMPORTANT]
> - Tất cả các Cell trong Notebook Master trên Kaggle sẽ vận hành hoàn toàn dựa trên bộ mã nguồn gốc `adas_baselines` khôi phục từ `FULL_SOURCE_BUNDLE.md`.
> - Không thêm bất kỳ thư viện hay kiến trúc nâng cao Multitask SOTA nào vào giai đoạn này.

## Proposed Changes

### Reference Documentation

#### [MODIFY] [CONG_VIEC_TRIET_DETECTION_TRACKING.md](file:///j:/Capstone/KLTN-ADAS/reference/CONG_VIEC_TRIET_DETECTION_TRACKING.md)

1. **Cập nhật BƯỚC 11: Cell 1 (Khởi tạo Môi trường & Bung Source Code)**:
   - Thêm đoạn script Python tự động bung 100% file mã nguồn từ `FULL_SOURCE_BUNDLE.md` (hoặc `restore_bundle.py`) vào `/kaggle/working/KLTN_Detection`.
   - Cài đặt gói `adas_baselines` ở dạng editable (`pip install -e .`).
   - Cài đặt `ultralytics==8.2.50`, `lapx`, `cython_bbox` với cờ `--no-warn-conflicts` để tránh log rác từ Kaggle dependencies.

2. **Cập nhật BƯỚC 11: Cell 2 (Kiểm tra GPU & Pytest Xác thực)**:
   - Thêm lệnh chuyển thư mục làm việc `%cd /kaggle/working/KLTN_Detection` để đảm bảo lệnh `pytest` chạy đúng môi trường subshell.
   - Gọi `python -m pytest tests/detection tests/test_contracts.py -q`.

3. **Cập nhật BƯỚC 11: Cell 3 -> Cell 7**:
   - Khóa chính xác lệnh gọi module `python -m adas_baselines.detection.bdd100k`.
   - Tạo `bdd100k.yaml` chuẩn 10 classes.
   - Huấn luyện `YOLOv10` bằng `ultralytics` API với đúng các siêu tham số trong `screening.yaml`.
   - Đánh giá mAP và tích hợp ByteTrack thông qua `UltralyticsDetectionAdapter`.
   - Đóng gói ZIP kèm mã băm SHA-256.

## Verification Plan

### Automated Tests
- Kiểm tra tính đúng đắn của cú pháp Python trong 7 Cells của tài liệu.
- Đảm bảo mã khôi phục `restore_bundle.py` bung đúng cấu trúc thư mục `tests/detection` và `src/adas_baselines`.

### Manual Verification
- Cung cấp mã nguồn 7 Cells hoàn chỉnh cho người dùng copy/paste và bấm **Run All** trên Kaggle Notebook.
