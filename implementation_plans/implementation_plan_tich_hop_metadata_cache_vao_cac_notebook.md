# Kế Hoạch Triển Khai: Tích Hợp Metadata Cache Đầy Đủ Vào Các Notebook Thực Nghiệm (Triết, Khang, Quân)

---

## 1. Mục Tiêu & Bối Cảnh
- **Bối cảnh**:
  - Đã quét toàn bộ 18 sequences (6.551 frames) của bộ dữ liệu `kltn-adas-integration-data` (`00_SHARED_INTEGRATION`) và nhúng trực tiếp Metadata Cache v2.0.0 (`kitti_tracking_full_cache.json`, `kitti_tracking_summary_cache.json`, `integration_splits_cache.json`, `dataset_manifest_v2.json`).
  - Đã trích xuất và đóng gói 9 kịch bản CULane Benchmark (`kltn-adas-culane-split`) kèm tệp cache `culane_split_cache.json`.
  - Người dùng lưu ý: *"Những lần tới, chúng ta sẽ xử lý test trên toàn bộ tập KITTI chứ không chỉ 3 video '0000', '0001', '0002'. Do đó tuyệt đối không bỏ sót!"*
- **Mục tiêu**:
  - Rà soát và cập nhật mã nguồn trong cả 3 Master Notebook của **Quân**, **Khang** và **Triết** để tự động nhận diện và nạp Metadata Cache có sẵn trong dataset.
  - Áp dụng mẫu thiết kế **"Cache-First with Graceful Fallback"**:
    + Nếu tìm thấy `kitti_tracking_full_cache.json` / `culane_split_cache.json` $\implies$ Nạp tức thì trong 10ms, lấy trọn vẹn danh sách khung hình, ma trận camera $P_2$ và số lượng ground truth.
    + Nếu không tìm thấy $\implies$ Tự động fallback về quét đĩa truyền thống hoặc tạo mock data khi `DRY_RUN = True`.
    + Cho phép cấu hình linh hoạt: Chạy 3 sequences baseline (`0000`, `0001`, `0002`) hoặc chạy toàn bộ 18 sequences (`0000` đến `0020` đủ 6.551 frames) khi người dùng yêu cầu mở rộng quy mô.

---

## 2. Kế Hoạch Cụ Thể Từng Notebook

### 2.1. Notebook Phân Hệ 2 — Quân (`reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md`)
1. **Cell 2**:
   - Thêm logic quét `culane_split_cache.json` ưu tiên hàng đầu để nạp 9 kịch bản CULane.
   - Thêm logic quét `kitti_tracking_full_cache.json` để lấy danh sách toàn bộ 18 sequences KITTI Tracking và ma trận $P_2$.
2. **Cell 7**:
   - Cập nhật vòng lặp Replay đọc danh sách frames và ma trận $P_2$ từ cache, hỗ trợ biến `SELECTED_SEQUENCES = ["0000", "0001", "0002"]` (hoặc `"all"` cho toàn bộ 18 sequences).

### 2.2. Notebook Phân Hệ 3 — Khang (`reference_khang/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_KHANG.md`)
1. **Cell 3**:
   - Tích hợp nạp `kitti_tracking_full_cache.json` để lấy danh sách frames và ma trận $P_2$ tức thì.
2. **Cell 7**:
   - Replay Decoupled 2-pha nạp ảnh và $P_2$ trực tiếp từ cache, mở rộng khả năng chạy toàn bộ 18 sequences KITTI.

### 2.3. Notebook Phân Hệ 1 — Triết (`reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md`)
1. **Cell 1 / Cell 3**:
   - Nạp `kitti_tracking_full_cache.json` để lấy danh sách chuỗi frames và ground truth labels cho đánh giá ByteTrack CLEAR MOT.
2. **Cell 7**:
   - Full Pipeline Replay chạy dựa trên danh sách frames từ cache.

---

## 3. Các Bước Thực Hiện
1. Cập nhật `reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md` (Cell 2 và Cell 7).
2. Cập nhật `reference_khang/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_KHANG.md` (Cell 3 và Cell 7).
3. Cập nhật `reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md` (Cell 3 và Cell 7).
4. Viết tệp walkthrough `walkthrough_tich_hop_metadata_cache_vao_cac_notebook.md` báo cáo nghiệm thu theo Rule 1.
