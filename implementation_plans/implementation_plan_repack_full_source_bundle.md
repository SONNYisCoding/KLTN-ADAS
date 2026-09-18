# Implementation Plan: Đóng gói lại FULL_SOURCE_BUNDLE.md chuẩn 100% Mã nguồn & Notebooks

Rà soát tỉ mỉ 100% các tệp mã nguồn trong dự án và tái tạo lại file `FULL_SOURCE_BUNDLE.md` để đảm bảo đóng gói đầy đủ 72 tệp (bao gồm tất cả mã nguồn Python, configs, scripts, docs, test suites và toàn bộ các `.ipynb` notebooks trong `notebooks/`), giúp phục dựng nguyên vẹn repository trên Kaggle mà không cần bất kỳ đoạn code chữa cháy nào.

## User Review Required

> [!IMPORTANT]
> Các file đã được thực thi và cập nhật:
> 1. [`j:\Capstone\KLTN-ADAS\reference\pack_bundle.py`](file:///j:/Capstone/KLTN-ADAS/reference/pack_bundle.py)
> 2. [`j:\Capstone\KLTN-ADAS\reference\FULL_SOURCE_BUNDLE.md`](file:///j:/Capstone/KLTN-ADAS/reference/FULL_SOURCE_BUNDLE.md) (72 files nạp đầy đủ)
> 3. [`j:\Capstone\KLTN-ADAS\reference\CONG_VIEC_TRIET_DETECTION_TRACKING.md`](file:///j:/Capstone/KLTN-ADAS/reference/CONG_VIEC_TRIET_DETECTION_TRACKING.md) (Giữ nguyên bản mã nguồn sạch 100%)

## Proposed Changes

### Reference & Source Tools

#### [MODIFY] [`pack_bundle.py`](file:///j:/Capstone/KLTN-ADAS/reference/pack_bundle.py)
- Trỏ đường dẫn nạp về `j:\Capstone\KLTN-ADAS\Phân chia\Triết`.
- Thêm đuôi `.ipynb` vào danh sách extension nạp đóng gói.

#### [REBUILD] [`FULL_SOURCE_BUNDLE.md`](file:///j:/Capstone/KLTN-ADAS/reference/FULL_SOURCE_BUNDLE.md)
- Tái tạo lại toàn bộ 72 files mã nguồn dự án nguyên văn (bao gồm `notebooks/00_contract_demo.ipynb`, `notebooks/01_lane_baselines.ipynb`, `notebooks/02_detection_baselines.ipynb`, `notebooks/03_depth_ttc_baselines.ipynb`).

---

### Implementation History

#### [NEW] [`implementation_plan_repack_full_source_bundle.md`](file:///j:/Capstone/KLTN-ADAS/implementation_plans/implementation_plan_repack_full_source_bundle.md)
Lưu trữ implementation plan riêng cho nhiệm vụ này.

#### [NEW] [`walkthrough_repack_full_source_bundle.md`](file:///j:/Capstone/KLTN-ADAS/implementation_plans/walkthrough_repack_full_source_bundle.md)
Lưu trữ walkthrough riêng cho nhiệm vụ này.

## Verification Plan

### Automated / Manual Verification
- Thực thi `python j:\Capstone\KLTN-ADAS\reference\pack_bundle.py` $\rightarrow$ Xác nhận thành công `DONE. Total packed: 72 files.`
- Kiểm tra tính có mặt của `notebooks/02_detection_baselines.ipynb` trong `FULL_SOURCE_BUNDLE.md`.
