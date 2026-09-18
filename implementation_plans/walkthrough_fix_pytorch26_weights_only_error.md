# Walkthrough: Giải quyết Triệt để Lỗi PyTorch 2.6+ UnpicklingError (weights_only)

Đã cập nhật phương án Monkey Patch cho `torch.load` xử lý triệt để 100% tất cả các lớp PyTorch/Ultralytics khi nạp mô hình trên PyTorch 2.6+.

## Changes Made

### Technical Documentation

#### [MODIFY] [`CONG_VIEC_TRIET_DETECTION_TRACKING.md`](file:///j:/Capstone/KLTN-ADAS/reference/CONG_VIEC_TRIET_DETECTION_TRACKING.md)
- Cập nhật Cell 5 bằng giải pháp Monkey Patch `torch.load` tự động thêm `weights_only=False` cho mọi lệnh unpickling checkpoint của Ultralytics:
  ```python
  import torch
  _orig_torch_load = torch.load
  def _patched_torch_load(*args, **kwargs):
      if "weights_only" not in kwargs:
          kwargs["weights_only"] = False
      return _orig_torch_load(*args, **kwargs)
  torch.load = _patched_torch_load
  ```

### Codebase Bundle

#### [REPACKED] [`FULL_SOURCE_BUNDLE.md`](file:///j:/Capstone/KLTN-ADAS/reference/FULL_SOURCE_BUNDLE.md)
- Chạy `pack_bundle.py` cập nhật bundle 72 tệp mã nguồn.

## Verification Results

1. Đã kiểm thử phương án Monkey Patch thành công trên môi trường PyTorch local, nạp mượt mà các đối tượng `Sequential`, `DetectionModel` và các PyTorch modules mà không phát sinh lỗi.
