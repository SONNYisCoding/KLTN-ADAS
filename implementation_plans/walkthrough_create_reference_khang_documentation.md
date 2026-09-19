# Walkthrough: Xây dựng Bộ Tài liệu Tham chiếu Chuyên sâu cho Khang (reference_khang)

Đã khởi tạo thành công thư mục `j:\Capstone\KLTN-ADAS\reference_khang\` (cùng cấp với `reference\`) và biên soạn đầy đủ 4 tệp tài liệu kỹ thuật tham chiếu toàn diện cho công việc của Khang (Track 3: Depth Estimation & TTC).

## Changes Made

### Technical Documentation in `reference_khang/`

#### [NEW] [`PHAN_TICH_GOI_DU_LIEU_KAGGLE_ZIP_KHANG.md`](file:///j:/Capstone/KLTN-ADAS/reference_khang/PHAN_TICH_GOI_DU_LIEU_KAGGLE_ZIP_KHANG.md)
- Phân tích chi tiết gói dữ liệu `03_KHANG_DEPTH_TTC`, cấu trúc đĩa phẳng `canonical/KITTI/Depth`, `canonical/KITTI/Object`, `canonical/Integration`, `canonical/CCD`, cách đóng gói nén zip và trỏ `ADAS_DATA_ROOT`.

#### [NEW] [`CONG_VIEC_KHANG_DEPTH_TTC.md`](file:///j:/Capstone/KLTN-ADAS/reference_khang/CONG_VIEC_KHANG_DEPTH_TTC.md)
- Hướng dẫn toàn diện 13 nhiệm vụ từ `KH-01` đến `KH-13` bám sát `excel_preview.txt`.
- Định nghĩa ma trận thực nghiệm 12 tổ hợp ($3 \text{ Depth Models} \times 4 \text{ TTC Methods}$).
- Cấu trúc Master Notebook 7 Cells tự động trên Kaggle (tích hợp khắc phục lỗi PyTorch 2.6+ `weights_only` monkey patch).
- Quy định phân tách CARLA Oracle vs Predicted mode và gói bàn giao (Handoff Artifacts) cho Quân ngày 03/10.

#### [NEW] [`HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_KHANG.md`](file:///j:/Capstone/KLTN-ADAS/reference_khang/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_KHANG.md)
- Hướng dẫn nạp và quản lý Kaggle Private Dataset cho nhánh Depth & TTC.

#### [NEW] [`SO_SANH_CAC_MO_HINH_DEPTH_VA_TTC.md`](file:///j:/Capstone/KLTN-ADAS/reference_khang/SO_SANH_CAC_MO_HINH_DEPTH_VA_TTC.md)
- Phân tích so sánh 3 mô hình Metric Depth (`Depth Anything V2`, `Metric3D`, `UniDepth`), 4 thuật toán TTC (`finite_difference`, `linear_regression`, `theil_sen`, `kalman_constant_velocity`), và logic phân loại mức độ cảnh báo `classify_warning`.

### Source Repack

#### [EXECUTE] [`pack_bundle_khang.py`](file:///j:/Capstone/KLTN-ADAS/reference_khang/pack_bundle_khang.py)
- Chạy `pack_bundle_khang.py` tạo gói `FULL_SOURCE_BUNDLE_KHANG.md` chứa 72 tệp mã nguồn thuộc nhánh Khang (`Phân chia/Khang`).

## Verification Results

1. Đã kiểm tra sự tồn tại và tính hợp lệ của 4 tệp tài liệu trong `j:\Capstone\KLTN-ADAS\reference_khang\`.
2. Nội dung các tài liệu bám sát 100% các quy định thực tế của dự án, không phỏng đoán hay hư cấu.
