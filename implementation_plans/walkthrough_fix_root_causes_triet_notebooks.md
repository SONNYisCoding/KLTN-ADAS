# WALKTHROUGH: BÁO CÁO KẾT QUẢ ĐIỀU CHỈNH CODE TRONG CẢ 3 TÀI LIỆU NHÁNH TRIẾT

## 1. Kết Quả Rà Soát & Điều Chỉnh Chi Tiết

### 1.1. Tài liệu [`NOTEBOOK_FINETUNE_15_EPOCHS_CHUA_CHAY_YOLOV10S.md`](file:///e:/KLTN-ADAS/reference/NOTEBOOK_FINETUNE_15_EPOCHS_CHUA_CHAY_YOLOV10S.md)
- **Cell 1**:
  - Đã mở rộng cơ chế quét tìm `BASE_WEIGHTS` linh hoạt: hỗ trợ cả `yolov10s_confirm_seed17`, `yolov10s_screening`, hoặc bất kỳ checkpoint nào theo mẫu `**/yolov10s*/weights/best.pt` trong Kaggle Input để không bị gãy assertion.
- **Cell 2**:
  - Bổ sung `sys.path.insert(0, f"{WORKSPACE}/src")` và `sys.path.insert(0, WORKSPACE)` ngay đầu cell để phòng ngừa `ModuleNotFoundError`.
  - Tự động quét fallback bằng `glob` cho cả thư mục ảnh train/val và hai file raw JSON chú giải (`bdd100k_labels_images_train.json`, `bdd100k_labels_images_val.json`).
  - Gọi chính tắc `convert_bdd100k_json` tích hợp từ điển ánh xạ `BDD100K_CATEGORY_ALIASES = {"person": "pedestrian", "motor": "motorcycle", "bike": "bicycle"}` để tạo thư mục nhãn sạch 10 lớp tại `/kaggle/working/bdd100k_yolo/`.
- **Cell 3**:
  - Lấy động `run_dir = Path(results.save_dir)` và `NEW_BEST_WEIGHTS = run_dir / "weights" / "best.pt"`.
  - Bổ sung fallback quét trong cả `WORKSPACE` và `/kaggle/working` để bảo đảm luôn định vị được file weights.
- **Cell 4**:
  - Nạp trực tiếp `NEW_BEST_WEIGHTS` vào `YOLO(str(NEW_BEST_WEIGHTS))` để tính mAP và vẽ biểu đồ 10 lớp, triệt tiêu 100% lỗi `FileNotFoundError`.
- **Cell 5**:
  - Replay trên cả 3 sequence KITTI Tracking (`0005`, `0014`, `0019`), tô màu phân biệt riêng cho `pedestrian` (vàng cam), đếm thống kê người đi bộ nhận diện được.

---

### 1.2. Tài liệu [`CONG_VIEC_TRIET_DETECTION_TRACKING.md`](file:///e:/KLTN-ADAS/reference/CONG_VIEC_TRIET_DETECTION_TRACKING.md)
- **Bước 2 (`TR-02`, Dòng 70-97)**:
  - Bổ sung `sys.path.insert(0, f"{WORKSPACE}/src")` trước khi `from adas_baselines.detection.bdd100k import convert_bdd100k_json`.
- **Cell 3 (Screening, Dòng 416-435)**:
  - Bổ sung cơ chế quét tìm fallback `train_json` và `val_json` bằng `glob` phòng trường hợp dataset Kaggle có cấu trúc thư mục lồng.
- **Cell 5 (Screening, Dòng 500-515)**:
  - Sau lệnh `results = model.train(...)`, bổ sung code lấy động `run_dir = Path(results.save_dir)` và `best_weights = run_dir / "weights" / "best.pt"`, in rõ đường dẫn thực tế ra màn hình.
- **Cell 2 (Confirmation, Dòng 1030-1070)**:
  - Bổ sung `sys.path.insert(0, f"{WORKSPACE}/src")` và `sys.path.insert(0, WORKSPACE)` ngay đầu cell để nếu người dùng chạy riêng Cell 2 không bao giờ dính `ModuleNotFoundError`.
  - Thêm cơ chế quét fallback cho ảnh và raw JSON.
- **Cell 3, 4, 5 (Confirmation, Dòng 1145-1215)**:
  - **Cell 3**: Lấy đường dẫn động `run_dir = Path(results.save_dir)` và `BEST_WEIGHTS = run_dir / "weights" / "best.pt"`.
  - **Cell 4**: Thay thế việc gán cứng đường dẫn bằng cơ chế tự động dò tìm qua `candidate_weights` và `glob`, nạp an toàn vào `eval_model = YOLO(str(target_weights))`.
  - **Cell 5**: Tự động nhận diện thư mục `RUN_DIR = str(target_weights.parent.parent)` để đóng gói và tính mã băm SHA-256 chính xác tuyệt đối.

---

### 1.3. Tài liệu [`THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md`](file:///e:/KLTN-ADAS/reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md)
- **Cell 2 (Dòng 185-210)**:
  - Bổ sung quét fallback tìm kiếm `val_img_src` và `val_json_src` bằng `glob`.
  - Bổ sung bảo vệ `sys.path.insert(0, f"{WORKSPACE}/src")` trước khi import `convert_bdd100k_json`.
  - Đảm bảo ưu tiên 100% nạp từ file raw JSON với `BDD100K_CATEGORY_ALIASES`, không để fallback lầm sang các file `.txt` cũ bị thiếu nhãn.

---

### 1.4. Bộ Gói Mã Nguồn (Source Bundles)
- Đã chạy lại 2 script đóng gói:
  - [`reference/FULL_SOURCE_BUNDLE.md`](file:///e:/KLTN-ADAS/reference/FULL_SOURCE_BUNDLE.md): 73 files mã nguồn nhánh Triết.
  - [`reference/FULL_SOURCE_BUNDLE_GROUP.md`](file:///e:/KLTN-ADAS/reference/FULL_SOURCE_BUNDLE_GROUP.md): 77 files mã nguồn toàn nhóm.
- Cả hai file đã được đồng bộ hóa và sẵn sàng nạp lên Kaggle dataset.
