# Walkthrough: Cập Nhật & Tối Ưu Khung Master Notebook Nhánh Khang (Depth & TTC) Trên Kaggle

> **Mục tiêu**: Ghi nhận toàn bộ các thay đổi kỹ thuật đã thực hiện trên [`reference_khang/CONG_VIEC_KHANG_DEPTH_TTC.md`](file:///e:/KLTN-ADAS/reference_khang/CONG_VIEC_KHANG_DEPTH_TTC.md) và [`reference_khang/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_KHANG.md`](file:///e:/KLTN-ADAS/reference_khang/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_KHANG.md).

---

## 1. Tóm Tắt Các Điểm Đã Tối Ưu Hóa

1. **Khắc phục lỗi subshell directory (Cell 1)**:
   - Đã thay `os.chdir(WORKSPACE)` bằng `%cd {WORKSPACE}` để đảm bảo khi chạy `!pip install -e . -q`, lệnh shell thực thi đúng trong thư mục `/kaggle/working/KLTN_Depth` chứa `pyproject.toml`.
2. **Auto-Discovery Source Bundle linh hoạt (Cell 1)**:
   - Dùng `glob.glob('/kaggle/input/**/FULL_SOURCE_BUNDLE_KHANG.md', recursive=True)` kết hợp đường dẫn fallback cục bộ để không bao giờ bị phụ thuộc vào tên slug Dataset do người dùng tự đặt trên Kaggle.
3. **Fallback ADAS_DATA_ROOT 2 cấp (Cell 1 & 4)**:
   - Tự động nhận diện cả trường hợp nén giữ nguyên gốc `canonical/` lẫn trường hợp nén đĩa phẳng trực tiếp các thư mục con `KITTI`, `CCD`.
4. **Auto-Discovery KITTI Depth Selection (Cell 4)**:
   - Bổ sung khối gọi `discover_kitti_selection(kitti_depth_dir)` từ module chuẩn `adas_baselines.depth.kitti` để tự động đếm và ghép cặp 1.000 labeled val PNG thực tế khi người dùng đã mount dataset KITTI Depth.
   - Giữ nguyên fallback smoke test nếu chạy ở môi trường chưa nạp dataset ảnh.
5. **Xuất Artifacts Ma Trận Thực Nghiệm Chuẩn (Cell 5 & 7)**:
   - Bổ sung việc lưu kết quả đo đạc 12 tổ hợp (`3 Depth Models x 4 TTC Methods`) ra file `matrix_results.json` và bảng `depth_metrics_summary.json` trong thư mục `depth_artifacts/` trước khi đóng gói `depth_ttc_artifacts.zip` kèm mã băm SHA-256.

---

## 2. Kết Quả Kiểm Thử Codebase Nhánh Khang

Đã thực hiện chạy toàn bộ test suite cục bộ của nhánh Khang trước khi đóng gói:
- `tests/test_contracts.py`: **14/14 tests PASSED**.
- `tests/depth/test_metrics.py`, `test_ttc.py`, `test_external_kitti_carla.py`: **22/22 tests PASSED**.
- **Tổng cộng: 36/36 unit tests đạt 100%**, đảm bảo mã nguồn và quy chuẩn hợp đồng hoàn toàn vững chắc để thực thi trên Kaggle.
