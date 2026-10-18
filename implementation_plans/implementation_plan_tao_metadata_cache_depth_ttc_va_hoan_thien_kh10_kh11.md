# KẾ HOẠCH THỰC HIỆN: XÂY DỰNG GÓI METADATA CACHE CHO PHÂN HỆ DEPTH & TTC VÀ HOÀN THIỆN THỰC NGHIỆM KH-10, KH-11

## 1. MỤC TIÊU & PHẠM VI
1. **Xây dựng Gói Metadata Cache Đầy Đủ**: Lập chỉ mục chuẩn xác 100% cấu trúc tệp tin của gói dữ liệu `kltn-adas-merged-data-depth` (13.5 GiB, 31.002 files từ `03_KHANG_DEPTH_TTC.zip`):
   - `canonical/KITTI/Depth`: 1.000 cặp ảnh `val_selection_cropped` (RGB và Ground Truth LiDAR) cho bài đo Standalone Metric Depth (`KH-07`, `KH-08`).
   - `canonical/KITTI/Object`: 7.481 khung hình kèm nhãn 3D LiDAR Bounding Box phục vụ bài toán Oracle Distance Upper-bound (`KH-10`).
   - `canonical/CCD`: Danh sách video tai nạn và nhãn thời điểm va chạm phục vụ Stress-test nguy cơ khẩn cấp (`KH-11`).
2. **Đóng gói Niêm phong**:
   - Thư mục chuẩn: `kltn-adas-depth-metadata-cache`
   - Kèm file `README.md` hướng dẫn cấu trúc, cách sử dụng và vai trò của từng file cache.
   - Kèm file kiểm kê `package_inventory.csv` và bảng mã băm `SHA256SUMS.txt`.
   - Nén thành tệp `kltn-adas-depth-metadata-cache.zip` sẵn sàng upload lên Kaggle làm Dataset độc lập.
3. **Cập nhật Master Notebook Phân Hệ 3 (`THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_KHANG.md`)**:
   - Khóa cứng nhận diện đường dẫn `kltn-adas-depth-metadata-cache` tại Cell 1 (loại bỏ hoàn toàn quét đệ quy `glob.glob("/kaggle/input/**")`).
   - Cập nhật Cell 3: Đọc trực tiếp từ Metadata Cache trong 0.01s.
   - Cập nhật Cell 5/Cell 6: Bổ sung mã nguồn thực thi hoàn chỉnh `KH-10` (Oracle Distance Upper-bound vs Predicted Mode trên tập KITTI Object) và `KH-11` (Stress-test rủi ro trên CCD).
   - Cập nhật Cell 8: Bổ sung 2 deliverables này vào gói nén bàn giao và `run_manifest.json`.

---

## 2. CÁC BƯỚC THỰC HIỆN
- [x] Task 1: Tạo script quét và sinh trọn bộ Metadata Cache cho `canonical/KITTI/Depth`, `canonical/KITTI/Object`, và `canonical/CCD` từ tệp zip gốc `03_KHANG_DEPTH_TTC.zip`.
- [x] Task 2: Soạn thảo file `README.md`, `package_inventory.csv`, `SHA256SUMS.txt` và đóng gói thành `kltn-adas-depth-metadata-cache.zip`.
- [x] Task 3: Cập nhật Cell 1 và Cell 3 trong `reference_khang/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_KHANG.md` để nạp dữ liệu tức thì từ Metadata Cache.
- [x] Task 4: Cập nhật Cell 5 và Cell 6 trong notebook để kích hoạt đầy đủ thực nghiệm `KH-10` và `KH-11`.
- [x] Task 5: Cập nhật Cell 8 để đóng gói đầy đủ deliverables và tạo tài liệu nghiệm thu `walkthrough_tao_metadata_cache_depth_ttc_va_hoan_thien_kh10_kh11.md`.
