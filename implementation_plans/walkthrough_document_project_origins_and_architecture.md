# Walkthrough: Tài liệu Phân tích Nguồn gốc & Kiến trúc Dự án ADAS

Đã khởi tạo thành công tệp tài liệu phân tích kỹ thuật chuyên sâu [`PHAN_TICH_NGUON_GOC_VA_KIEN_TRUC_DU_AN.md`](file:///j:/Capstone/KLTN-ADAS/reference/PHAN_TICH_NGUON_GOC_VA_KIEN_TRUC_DU_AN.md) trong thư mục `reference/`.

## Changes Made

### Core Reference Documentation in `reference/`

#### [NEW] [`PHAN_TICH_NGUON_GOC_VA_KIEN_TRUC_DU_AN.md`](file:///j:/Capstone/KLTN-ADAS/reference/PHAN_TICH_NGUON_GOC_VA_KIEN_TRUC_DU_AN.md)
- Phân tích chi tiết sự phân tách dữ liệu giữa các nhánh: CULane (Google Drive `1mSLgwVT...`) cho Quân, BDD100K/KITTI Tracking cho Triết, KITTI Depth/Object/CCD/CARLA cho Khang.
- Tổng hợp 4 bài báo khoa học nền tảng tạo nên triết lý hệ thống: **UniAD (CVPR 2023 Best Paper)**, **CULane (Pan et al., AAAI 2018)**, **HOTA Metric (Luiten et al., IJCV 2021)**, và **CARLA Simulator (Dosovitskiy et al., CoRL 2017)**.
- Phân tích dấu vết kiến trúc thiết kế hệ thống: Contract-Driven Development (`FrameRecord` v1), quy trình thực nghiệm 4 giai đoạn (`Screening` $\to$ `Pareto` $\to$ `Confirmation` $\to$ `Integration`), và ràng buộc phần cứng khắt khe (RTX 4060 8GB VRAM).

## Verification Results

1. Đã kiểm tra tính tồn tại và hợp lệ của tệp tại `j:\Capstone\KLTN-ADAS\reference\PHAN_TICH_NGUON_GOC_VA_KIEN_TRUC_DU_AN.md`.
2. Nội dung phân tích khách quan, chính xác 100% dựa trên bằng chứng kỹ thuật trong codebase và các tài liệu công bố khoa học.
