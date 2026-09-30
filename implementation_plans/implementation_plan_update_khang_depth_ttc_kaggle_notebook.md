# Implementation Plan: Cập Nhật Khung Master Notebook Nhánh Khang (Depth & TTC) Trên Kaggle

> **Mục tiêu**: Nâng cấp mục 4 trong `reference_khang/CONG_VIEC_KHANG_DEPTH_TTC.md` và đồng bộ `HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_KHANG.md` để đảm bảo 100% không gặp lỗi runtime khi thực thi trên Kaggle.

---

## 1. Các Vấn đề Kỹ thuật Cần Khắc phục

1. **Khắc phục lỗi subshell directory (Cell 1)**:
   - Thay thế `os.chdir(WORKSPACE)` bằng `%cd {WORKSPACE}` để lệnh shell `!pip install -e . -q` thực thi đúng tại thư mục chứa `pyproject.toml`.
2. **Tìm kiếm Source Bundle linh hoạt (Cell 1)**:
   - Dùng `glob.glob` tìm kiếm đệ quy file `FULL_SOURCE_BUNDLE_KHANG.md` trong `/kaggle/input/` nhằm tránh lỗi hardcode slug dataset.
3. **Chuẩn hóa đường dẫn `ADAS_DATA_ROOT` (Cell 1 & 4)**:
   - Hỗ trợ linh hoạt cả 2 trường hợp nén (chứa thư mục `canonical/` hoặc đĩa phẳng).
4. **Tích hợp Auto-Discovery cho KITTI Depth Selection (Cell 4)**:
   - Tận dụng hàm `discover_kitti_selection` từ `adas_baselines.depth.kitti` khi có dataset thật, duy trì fallback smoke test khi chưa nạp dataset.
5. **Đóng gói Artifacts và Ma trận Bàn giao (Cell 5 & 7)**:
   - Lưu kết quả ma trận 12 tổ hợp ra file `matrix_results.json` và bảng `depth_metrics_summary.json` trong thư mục `depth_artifacts/` trước khi nén zip bàn giao.

---

## 2. Kế hoạch Thực hiện

- [x] Tạo file kế hoạch `implementation_plan_update_khang_depth_ttc_kaggle_notebook.md`.
- [ ] Cập nhật file `reference_khang/CONG_VIEC_KHANG_DEPTH_TTC.md` với mã nguồn 7 Cells hoàn chỉnh, đã tối ưu.
- [ ] Cập nhật đồng bộ Cell 1 trong `reference_khang/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_KHANG.md`.
- [ ] Tạo file nghiệm thu `walkthrough_update_khang_depth_ttc_kaggle_notebook.md`.
