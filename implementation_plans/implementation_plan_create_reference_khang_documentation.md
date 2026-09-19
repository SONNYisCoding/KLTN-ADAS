# Implementation Plan: Xây dựng Bộ Tài liệu Tham chiếu Chuyên sâu cho Khang (reference_khang)

Tạo thư mục mới `j:\Capstone\KLTN-ADAS\reference_khang\` (cùng cấp với `reference\`) và biên soạn bộ tài liệu kỹ thuật tham chiếu toàn diện cho công việc của Khang (Track 3: Monocular Depth Estimation & TTC Estimation).

## Proposed Changes

### Phase 1: Khởi tạo Thư mục & Phân tích Gói Dữ liệu

#### [NEW] [`PHAN_TICH_GOI_DU_LIEU_KAGGLE_ZIP_KHANG.md`](file:///j:/Capstone/KLTN-ADAS/reference_khang/PHAN_TICH_GOI_DU_LIEU_KAGGLE_ZIP_KHANG.md)
- Phân tích chi tiết gói dữ liệu `03_KHANG_DEPTH_TTC`, cấu trúc đĩa phẳng `canonical/KITTI/Depth`, `canonical/KITTI/Tracking`, `canonical/Integration`, `canonical/NYUv2_TTC`, số lượng tệp, dung lượng, và cách nạp lên Kaggle Private Dataset.

### Phase 2: Hướng dẫn Công việc & Khung Thực thi Kaggle

#### [NEW] [`CONG_VIEC_KHANG_DEPTH_TTC.md`](file:///j:/Capstone/KLTN-ADAS/reference_khang/CONG_VIEC_KHANG_DEPTH_TTC.md)
- Hướng dẫn toàn diện từng bước từ `KH-01` đến `KH-12`.
- Định nghĩa ma trận thực nghiệm 12 tổ hợp ($3 \text{ Depth Models} \times 4 \text{ TTC Methods}$).
- Cấu trúc Master Notebook 7 Cells tự động trên Kaggle (tích hợp khắc phục lỗi PyTorch 2.6+ `weights_only` monkey patch và C-ABI NumPy 2.x).
- Điểm bàn giao (Handoff Artifacts) cho Quân (Leader) ngày 03/10.

#### [NEW] [`HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_KHANG.md`](file:///j:/Capstone/KLTN-ADAS/reference_khang/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_KHANG.md)
- Hướng dẫn nạp và quản lý dữ liệu Kaggle cho nhánh Depth & TTC.

### Phase 3: So sánh Chuyên sâu & Tổng kết Walkthrough

#### [NEW] [`SO_SANH_CAC_MO_HINH_DEPTH_VA_TTC.md`](file:///j:/Capstone/KLTN-ADAS/reference_khang/SO_SANH_CAC_MO_HINH_DEPTH_VA_TTC.md)
- Phân tích lý thuyết và thực nghiệm 3 Depth models (`Depth Anything V2`, `Metric3D`, `UniDepth`) và 4 thuật toán TTC.

## Verification Plan

### Automated Verification
- Kiểm tra tính tồn tại và cấu trúc chuẩn Markdown của tất cả 4 tệp tài liệu trong `reference_khang/`.
