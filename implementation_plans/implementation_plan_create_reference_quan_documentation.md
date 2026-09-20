# Implementation Plan: Thư mục Tài liệu Tham chiếu Kỹ thuật Chuyên sâu cho Quân (reference_quan)

Xây dựng bộ tài liệu tham chiếu kỹ thuật và đóng gói toàn bộ mã nguồn cho phần việc của **Quân (Track 2: Lane Detection & Master Pipeline Integration Architecture)** trong thư mục `reference_quan/` (cùng cấp với `reference/` và `reference_khang/`).

## User Review Required

> [!IMPORTANT]
> - Mọi tài liệu phải bám sát 100% thực tế mã nguồn trong `Phân chia/Quân` và tệp kế hoạch dự án `reference/excel_preview.txt`.
> - Tuân thủ chính xác **14 nhiệm vụ cá nhân của Quân (`QU-01` đến `QU-14`)**.
> - Đóng gói đầy đủ **76 tệp mã nguồn Python & Config** vào `FULL_SOURCE_BUNDLE_QUAN.md` bằng `pack_bundle_quan.py`.
> - Các notebook cell trong tài liệu hướng dẫn phải chứa 100% mã Python executable thực sự, không dùng print placeholder dummy.

## Proposed Changes

### Reference Documentation (`reference_quan/`)

#### [NEW] [`pack_bundle_quan.py`](file:///j:/Capstone/KLTN-ADAS/reference_quan/pack_bundle_quan.py)
- Script Python quét toàn bộ 76 tệp mã nguồn/cấu hình/tests/notebooks/docs trong `Phân chia/Quân` và đóng gói thành `FULL_SOURCE_BUNDLE_QUAN.md`.

#### [NEW] [`FULL_SOURCE_BUNDLE_QUAN.md`](file:///j:/Capstone/KLTN-ADAS/reference_quan/FULL_SOURCE_BUNDLE_QUAN.md)
- Tệp gói nén 76 tệp mã nguồn phục vụ việc tháo dỡ tự động trên Kaggle Notebook.

#### [NEW] [`PHAN_TICH_GOI_DU_LIEU_KAGGLE_ZIP_QUAN.md`](file:///j:/Capstone/KLTN-ADAS/reference_quan/PHAN_TICH_GOI_DU_LIEU_KAGGLE_ZIP_QUAN.md)
- Phân tích chi tiết gói dữ liệu `02_QUAN_CULANE` (41.42 GiB, 402,960 files, 7 archive files, 9 scenario test counts: normal 9,621, crowd 8,113, night 7,029, no_line 4,067, crossroad 3,122, shadow 930, arrow 890, highlight 486, curve 422) và gói `00_SHARED_INTEGRATION` (4.96 GiB).

#### [NEW] [`CONG_VIEC_QUAN_LANE_INTEGRATION.md`](file:///j:/Capstone/KLTN-ADAS/reference_quan/CONG_VIEC_QUAN_LANE_INTEGRATION.md)
- Hướng dẫn thực thi chi tiết 14 bước `QU-01` đến `QU-14`.
- Tích hợp 7 Notebook Cells hoàn chỉnh mã Python executable chạy trên Kaggle/local.

#### [NEW] [`HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_QUAN.md`](file:///j:/Capstone/KLTN-ADAS/reference_quan/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_QUAN.md)
- Hướng dẫn nạp private dataset 41.42 GiB CULane trên môi trường Kaggle Free.

#### [NEW] [`SO_SANH_CAC_MO_HINH_LANE_VA_INTEGRATION.md`](file:///j:/Capstone/KLTN-ADAS/reference_quan/SO_SANH_CAC_MO_HINH_LANE_VA_INTEGRATION.md)
- Bảng so sánh 5 mô hình Lane (`Canny-Roi-Hough`, `UFLD-R18`, `LaneATT`, `RESA`, `CLRNet`), Output Contract v1 schema, Pareto Frontier & downstream integration decision protocol.

## Verification Plan

### Automated Tests
- Chạy `python reference_quan/pack_bundle_quan.py` để kiểm tra đóng gói đủ 76 tệp và không sinh lỗi.
- Kiểm tra tính tồn tại và đường dẫn liên kết của 6 tệp trong `reference_quan/`.

### Manual Verification
- Đối chứng thủ công số liệu 14 nhiệm vụ `QU-01`..`QU-14` với `excel_preview.txt`.
