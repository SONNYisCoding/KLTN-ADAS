# Kế hoạch Thực hiện: Tích hợp DepthAnythingV2Adapter (BaseAdapter) và Xuất Artifacts FrameRecord v1.0 Chuẩn Hóa

## 1. Mục tiêu
Cập nhật tài liệu `reference_khang/THUC_NGHIEM_BENCHMARK_DEPTH_TTC_KAGGLE.md` để hoàn thiện 100% khả năng tích hợp Full Pipeline với Quân và Triết theo đúng chuẩn `adas_review_1_presentation_en.html` (Slide 3, 8, 12):
1. Bổ sung lớp `DepthAnythingV2Adapter` kế thừa `BaseAdapter` tuân thủ đầy đủ 4 phương thức vòng đời (`_load`, `_predict`, `_evaluate`, `_close`), trả về `FrameRecord` bất biến và quản lý VRAM an toàn.
2. Cập nhật Cell 7 của Master Notebook để xuất thêm tệp `frames.jsonl` chuẩn hợp đồng dữ liệu `FrameRecord v1.0` (chứa `DepthArtifact`, `RiskAssessment`, `Timing`), sẵn sàng cho công cụ `test_contracts.py` nghiệm thu.

## 2. Các tệp tin tác động
- `reference_khang/THUC_NGHIEM_BENCHMARK_DEPTH_TTC_KAGGLE.md`: Cập nhật mã nguồn Cell 7 và bổ sung Phần 3.1 về Adapter tích hợp.

## 3. Nội dung cập nhật chi tiết
- **Mục 3.1**: Định nghĩa hoàn chỉnh `DepthAnythingV2Adapter(BaseAdapter)`:
  - Tự động nạp model lên `cuda` trong `_load()`.
  - Thực thi suy luận trong `_predict()` với `torch.no_grad()`, đo đạc nano-giây thời gian tiền xử lý, suy luận, hậu xử lý và sinh `DepthArtifact` + `RiskAssessment`.
  - Giải phóng bộ nhớ VRAM trong `_close()` bằng `torch.cuda.empty_cache()`.
- **Cell 7**: Thêm đoạn mã xuất `frames.jsonl` bằng dataclass `FrameRecord.to_dict()` và nén vào zip bàn giao kèm checksum SHA-256.

## 4. Xác minh
Kiểm tra cú pháp code Python, đối chiếu schema `FrameRecord`, `DepthArtifact`, `RiskAssessment`, `Timing` với `src/adas_baselines/contracts.py`.
