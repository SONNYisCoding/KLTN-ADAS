# Kế Hoạch Thực Hiện: Đồng Bộ Đường Dẫn & Phương Thức Nạp Theo Cấu Trúc Dataset Mới (kltn-adas-integration-data & kltn-adas-culane-split)

## Bối Cảnh & Mục Tiêu
1. Người dùng đã chính thức tạo mới 2 dataset chuẩn trên Kaggle:
   - `/kaggle/input/datasets/sonnyiscoding/kltn-adas-integration-data` (5.33 GB, chứa `canonical/Integration/kitti_tracking_full_cache.json`, `canonical/KITTI/Tracking/training/{calib, image_02, label_02}`, `canonical/KITTI/Tracking/devkit`, `README.md`, `SHA256SUMS.txt`, `package_inventory.csv`).
   - `/kaggle/input/datasets/sonnyiscoding/kltn-adas-culane-split` (10.01 MB, chứa `culane_split_cache.json`, `dataset_manifest.json`, `test.txt`, 9 file split kịch bản `test0_normal.txt` đến `test8_night.txt`, `train.txt`, `val.txt`, `README.md`, `SHA256SUMS.txt`).
2. Đồng thời **đã xóa bỏ hoàn toàn** dataset `kltn-adas-config`.
3. Cần rà soát và cập nhật đồng bộ toàn bộ tài liệu thiết kế Master Notebook của cả 3 phân hệ:
   - Phân hệ 1: `reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md`
   - Phân hệ 2: `reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md`
   - Phân hệ 3: `reference_khang/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_KHANG.md`
   - Master Integrated Pipeline: `reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md`

## Các Điểm Kỹ Thuật Trọng Yếu Cần Điều Chỉnh
- **Bỏ dataset `kltn-adas-config`**: Xóa khỏi bảng danh sách dataset đính kèm và loại bỏ các biến môi trường `ADAS_CONFIG_ROOT` không dùng trong mã nguồn.
- **Độ phân giải đường dẫn Dataset gốc (Base Resolution Bug Fix)**: Vì `kitti_tracking_full_cache.json` nằm tại `canonical/Integration/kitti_tracking_full_cache.json`, nếu lấy `parent` đơn thuần sẽ bị trỏ nhầm vào `canonical/Integration`, dẫn tới đường dẫn ảnh bị nhân đôi `canonical/Integration/canonical/KITTI/...`. Cần chuẩn hóa logic:
  ```python
  kitti_base = Path(str(found_kitti_cache).split("/canonical")[0]) if "canonical" in str(found_kitti_cache) else found_kitti_cache.parent
  ```
- **Hỗ trợ đầy đủ đường dẫn Kaggle Datasets dạng slug mới**: `/kaggle/input/datasets/sonnyiscoding/...` song song với `/kaggle/input/...`.
- **Đồng bộ danh sách CULane**: Ưu tiên `/kaggle/input/datasets/sonnyiscoding/kltn-adas-culane-split/culane_split_cache.json`.
- **Tuân thủ quy chuẩn văn phong**: Tuyệt đối không dùng tên riêng cá nhân, không dùng công thức LaTeX không render được trong hội thoại.

## Kế Hoạch Chi Tiết Các Bước
- [x] Task 1: Cập nhật `reference_khang/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_KHANG.md` (giảm xuống 5 datasets, cập nhật đường dẫn `kltn-adas-integration-data`, sửa logic `kitti_base`, ẩn tên riêng).
- [x] Task 2: Cập nhật `reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md` (giảm xuống 5 datasets, thay `kltn-adas-config` bằng `kltn-adas-culane-split`, cập nhật đường dẫn và logic `kitti_base`).
- [x] Task 3: Cập nhật `reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md` (giảm xuống 3 datasets, cập nhật đường dẫn `kltn-adas-integration-data`, gỡ `kltn-adas-config`, sửa logic `kitti_base`).
- [x] Task 4: Cập nhật `reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` (gỡ `kltn-adas-config`, cập nhật đường dẫn).
- [x] Task 5: Tạo báo cáo nghiệm thu `walkthrough_dong_bo_datasets_moi_kitti_culane.md`.
