# Kế Hoạch Thực Hiện: Tái Cấu Trúc Dữ Liệu CULane & Cập Nhật Notebook Phân Hệ 2

## 1. Bối Cảnh & Mục Tiêu Kỹ Thuật
- **Vấn đề cốt lõi**: Dataset CULane gốc (46 GB) chứa hơn 507.000 tệp tin làm quá tải tầng mount FUSE của Kaggle, gây lỗi `status code 70` (EX_SOFTWARE) và sập WebSocket draft session.
- **Giải pháp chuẩn mực (Phương án A)**: Đóng gói riêng tập ảnh Validation của CULane (~9.675 ảnh val + 100% nhãn `.lines.txt` + danh mục 9 kịch bản) thành một dataset Kaggle sạch mang tên **`kltn-adas-culane-eval`** (~1.8 – 2.2 GB).
- **Mục tiêu điều chỉnh Notebook Phân hệ 2 (`reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md`)**:
  1. Cập nhật cấu hình Dataset sang `kltn-adas-culane-eval` (kèm cơ chế fallback tự động tương thích ngược trong khi chờ dataset hoàn tất).
  2. Chuẩn hóa Cell 1 & Cell 2 để đọc ảnh trực tiếp từ `kltn-adas-culane-eval`, loại bỏ hoàn toàn mã nguồn dò tìm lồng 2 cấp phức tạp của dataset 46GB.
  3. Giữ vững 100% các tiêu chuẩn: Deep Learning thực chất (Rule 4.9), Standalone PyTorch (Rule 4.10), Decoupled Benchmarking (Rule 4.11), RunManifest v1.0.0 (Rule 4.4), Ẩn danh học thuật (Rule 5.1).

---

## 2. Các Bước Thực Hiện Chi Tiết

- [x] **Task 1: Cập nhật tệp thiết kế Notebook Phân hệ 2 (`reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md`)**:
  - [x] 1.1. Cập nhật Mục 3: Cấu trúc danh sách 5 Datasets Kaggle chính thức với `kltn-adas-culane-eval` (~2 GB) thay cho bộ đôi CULane 46GB.
  - [x] 1.2. Cập nhật Cell 1: Thêm đường dẫn `CULANE_EVAL_DIR` nhận diện linh hoạt `kltn-adas-culane-eval`.
  - [x] 1.3. Cập nhật Cell 2: Tối ưu hóa bộ nạp dữ liệu CULane để nạp trực tiếp từ `CULANE_EVAL_DIR` với độ phức tạp $O(1)$, loại bỏ nguy cơ nghẽn I/O.
- [x] **Task 2: Cập nhật tài liệu đối chứng Phân hệ 2 (`reference/TAI_LIEU_DOI_CHUNG_CHI_TIET_PHAN_HE_2_LANE_DETECTION.md`) & Đồng bộ HTML**:
  - [x] 2.1. Cập nhật Mục 3.1 & Bảng 3.1 về kiến trúc dataset `kltn-adas-culane-eval`.
  - [x] 2.2. Đồng bộ tệp HTML đối chứng tương ứng.
- [x] **Task 3: Lập báo cáo nghiệm thu (`implementation_plans/walkthrough_dong_goi_culane_eval_va_cap_nhat_notebook_quan.md`)**.
