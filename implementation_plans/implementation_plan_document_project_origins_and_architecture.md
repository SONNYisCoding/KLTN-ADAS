# Implementation Plan: Tài liệu Phân tích Nguồn gốc & Kiến trúc Dự án ADAS

Biên soạn tệp tài liệu phân tích kỹ thuật chuyên sâu về **Nguồn gốc bài báo nền tảng, Phân bổ dữ liệu các nhánh và Phương pháp luận thiết kế kiến trúc Đồ án ADAS** lưu tại thư mục [`reference/`](file:///j:/Capstone/KLTN-ADAS/reference).

## User Review Required

> [!IMPORTANT]
> - Tài liệu phân tích trung thực, khách quan dựa trên bằng chứng kỹ thuật trong codebase và các bài báo khoa học hàng đầu.
> - Làm rõ sự phân tách giữa bộ dữ liệu CULane (Google Drive `1mSLgwVTiaUMAb4AVOWWlCD5JcWdrwpvu`) và các bộ dữ liệu khác (BDD100K, KITTI Tracking, KITTI Depth/Object, CCD, CARLA).
> - Phân tích ảnh hưởng triết lý từ UniAD (CVPR 2023 Best Paper) và dấu vết phương pháp luận của Agent System Architect.

## Proposed Changes

### Core Reference (`reference/`)

#### [NEW] [`PHAN_TICH_NGUON_GOC_VA_KIEN_TRUC_DU_AN.md`](file:///j:/Capstone/KLTN-ADAS/reference/PHAN_TICH_NGUON_GOC_VA_KIEN_TRUC_DU_AN.md)
- Phân tích chi tiết nguồn gốc lý thuyết, phân bổ dữ liệu 3 nhánh, triết lý thiết kế Pareto Frontier & Shared Output Contract v1.

## Verification Plan

### Manual Verification
- Kiểm tra nội dung tệp `PHAN_TICH_NGUON_GOC_VA_KIEN_TRUC_DU_AN.md` trong `reference/`.
