# IMPLEMENTATION PLAN: KHẮC PHỤC TRIỆT ĐỂ LỖI ĐƯỜNG DẪN VÀ THIẾU NHÃN CHO CẢ 3 TÀI LIỆU NHÁNH TRIẾT

## 1. Mục tiêu & Vấn đề Cần Khắc phục từ Gốc Rễ
Khắc phục 2 lỗi nghiêm trọng vừa phát sinh trên môi trường Kaggle Notebook của Triết:
1. **Lỗi `ModuleNotFoundError: No module named 'adas_baselines'`**: Xảy ra khi một số cell chạy độc lập mà chưa được nạp `sys.path.insert(0, f"{WORKSPACE}/src")` trước khi import hàm chuyển đổi nhãn.
2. **Lỗi `FileNotFoundError: best.pt`**: Xảy ra sau khi `model.train()` kết thúc, Ultralytics tự động lưu checkpoint vào `runs/detect/...` thay vì thư mục phẳng được gán cứng trước đó.
3. **Lỗi thất thoát nhãn đối tượng yếu thế (Pedestrian, Motorcycle, Bicycle = 0)**: Do script cũ liên kết trực tiếp vào thư mục nhãn `.txt` cũ trên Kaggle thay vì gọi hàm `convert_bdd100k_json` (chứa `BDD100K_CATEGORY_ALIASES`) để biên dịch từ file raw JSON annotations.

## 2. Phạm vi Rà soát & Cập nhật
Rà soát đồng bộ 100% trên 3 tài liệu cẩm nang:
- [`reference/NOTEBOOK_FINETUNE_15_EPOCHS_CHUA_CHAY_YOLOV10S.md`](file:///e:/KLTN-ADAS/reference/NOTEBOOK_FINETUNE_15_EPOCHS_CHUA_CHAY_YOLOV10S.md)
- [`reference/CONG_VIEC_TRIET_DETECTION_TRACKING.md`](file:///e:/KLTN-ADAS/reference/CONG_VIEC_TRIET_DETECTION_TRACKING.md)
- [`reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md`](file:///e:/KLTN-ADAS/reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md)

## 3. Các Giải pháp Kỹ thuật Đã Áp dụng
1. **Bảo đảm tính Tự cấp (Self-contained) cho từng Cell**:
   - Mọi cell có import `adas_baselines` đều tự động kiểm tra và chèn `sys.path.insert(0, f"{WORKSPACE}/src")` và `sys.path.insert(0, WORKSPACE)`.
2. **Lấy Đường dẫn Động từ Huấn luyện (Dynamic Save Dir Detection)**:
   - Dùng `run_dir = Path(results.save_dir)` và `BEST_WEIGHTS = run_dir / "weights" / "best.pt"` ngay sau khi train xong.
   - Thêm cơ chế tìm kiếm ứng viên tự động qua `glob("**/weights/best.pt")` để loại bỏ 100% lỗi `FileNotFoundError`.
3. **Chuyển đổi Nhãn Chuẩn 10 Lớp từ Gốc Rễ**:
   - Sử dụng `convert_bdd100k_json` chuyển đổi từ raw JSON `bdd100k_labels_images_train.json` và `bdd100k_labels_images_val.json` sang `/kaggle/working/bdd100k_yolo/`.
   - Có cơ chế quét tìm fallback tự động bằng `glob` nếu file JSON nằm ở thư mục con khác trong dataset Kaggle.
4. **Đồng bộ Mã nguồn Đóng gói**:
   - Tái chạy `pack_bundle.py` (73 files) và `pack_bundle_group.py` (77 files) để bảo đảm dataset mã nguồn đồng bộ nhất quán.
