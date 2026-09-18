# Implementation Plan: Khắc phục Lỗi PyTorch 2.6+ UnpicklingError (weights_only)

Khắc phục triệt để lỗi `UnpicklingError: Weights only load failed... Unsupported global: GLOBAL ultralytics.nn.tasks.DetectionModel` xuất hiện khi nạp checkpoint Ultralytics trên PyTorch phiên bản 2.6+.

## Proposed Changes

### Technical Documentation

#### [MODIFY] [`CONG_VIEC_TRIET_DETECTION_TRACKING.md`](file:///j:/Capstone/KLTN-ADAS/reference/CONG_VIEC_TRIET_DETECTION_TRACKING.md)
- Bổ sung đoạn code đăng ký safe globals `torch.serialization.add_safe_globals` vào **Cell 5** trước khi gọi `YOLO(MODEL_VARIANT)`.

### Source Repack

#### [EXECUTE] [`pack_bundle.py`](file:///j:/Capstone/KLTN-ADAS/reference/pack_bundle.py)
- Chạy `pack_bundle.py` cập nhật bundle 72 file mã nguồn.

## Verification Plan

### Automated Verification
- Đã chạy kiểm thử bằng Python 2.8 local: `torch.serialization.add_safe_globals([ultralytics.nn.tasks.DetectionModel])` chạy thành công không ném ngoại lệ.
