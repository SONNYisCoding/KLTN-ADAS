# Kế Hoạch Thực Hiện: Chuẩn Hóa và Kế Thừa Toàn Diện Code Đã Xác Thực Cho Nhánh Triết (Detection & Tracking)

## 1. Mục Tiêu & Bối Cảnh
- **Mục tiêu**: Chuẩn hóa toàn bộ các mã nguồn (code cells) và notebook Run-All trong 3 tài liệu trọng tâm:
  1. [CONG_VIEC_TRIET_DETECTION_TRACKING.md](file:///e:/KLTN-ADAS/reference/CONG_VIEC_TRIET_DETECTION_TRACKING.md)
  2. [NOTEBOOK_FINETUNE_15_EPOCHS_CHUA_CHAY_YOLOV10S.md](file:///e:/KLTN-ADAS/reference/NOTEBOOK_FINETUNE_15_EPOCHS_CHUA_CHAY_YOLOV10S.md)
  3. [THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md](file:///e:/KLTN-ADAS/reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md)
- **Nguyên tắc cốt lõi**:
  1. Kế thừa 100% mẫu hình đã chạy thành công thực tế từ notebook chuẩn [kltn-detection-v2-yolov10n-p15-s29-e100.ipynb](file:///e:/KLTN_ADAS_ARTIFACT/kltn-detection-v2-yolov10n-p15-s29-e100.ipynb).
  2. Tuyệt đối không dùng `glob("**/*")` hoặc `Path.glob("**/*")` trên thư mục gốc Kaggle input (tránh làm đơ 10-15 phút do ổ mạng FUSE duyệt 160.000 file).
  3. Symlink trực tiếp thư mục cha (`train/images`, `train/labels`, `val/images`, `val/labels`) thay vì duyệt từng file qua vòng lặp (0.01s - 0.03s thay vì 47 phút).
  4. Tuân thủ Quy tắc Agent 4.5: Đặt dữ liệu staging tại `WORKSPACE/data/bdd100k_yolo` và file YAML tại `WORKSPACE/bdd100k.yaml`.
  5. Đảm bảo dữ liệu staging `data/` không bị lưu lẫn vào `runs/detect/` để bảo vệ gói nén deliverables khi nghiệm thu.

## 2. Các Hạng Mục Cần Thực Hiện

### Hạng mục 1: Chuẩn hóa `CONG_VIEC_TRIET_DETECTION_TRACKING.md`
- **Mục 5: Benchmark TR-07 & TR-08**:
  - `Cell 2`: Thay thế việc duyệt từng file `val_img_src.glob("*.jpg")` và gọi `convert_bdd100k_json` bằng symlink trực tiếp thư mục `val` 0.01s. Tạo `bdd100k_val.yaml` trong `WORKSPACE`. Tối ưu danh sách ứng viên kiểm tra weights (không quét đệ quy).
  - `Cell 3`: Thay thế cơ chế dò tìm KITTI Tracking bằng danh sách ứng viên tường minh trong `kltn-adas-integration-data`, duyệt trực tiếp các sequence `0000`, `0001`, `0002` (không dùng `**` recursive glob).
- **Mục 5.3: Confirmation TR-09**:
  - `Cell 2`: Thay thế việc quét `*.jpg` và gọi `convert_bdd100k_json` bằng symlink thư mục cha 0.032s vào `WORKSPACE/data/bdd100k_yolo`, sinh `WORKSPACE/bdd100k.yaml`.
  - `Cell 3`: Đảm bảo tích hợp bản vá PyTorch `weights_only=False` cho tính tương thích với PyTorch 2.6+.

### Hạng mục 2: Tối ưu hóa `NOTEBOOK_FINETUNE_15_EPOCHS_CHUA_CHAY_YOLOV10S.md`
- `Cell 1`: Loại bỏ triệt để đoạn quét đệ quy `Path("/kaggle/input").glob("**/yolov10s*/weights/best.pt")` đã gây treo máy 10 phút. Thay bằng danh sách đường dẫn ứng viên trực tiếp xác thực bằng `exists()`. Kế thừa logic bung mã nguồn và weights từ notebook chuẩn.
- `Cell 2`: Sử dụng symlink thư mục cha 0.03s vào `WORKSPACE/data/bdd100k_yolo` và cấu hình `WORKSPACE/bdd100k_finetune.yaml` chuẩn 10 classes.
- `Cell 3`: Fine-tuning 15 epochs (`lr0=0.001`, `batch=32`, `warmup_epochs=1.0`, `close_mosaic=2`, optimizer `AdamW`).
- `Cell 4`: Đánh giá mAP50 trên 10 lớp với BDD100K Val.
- `Cell 5`: Replay ByteTrack trên 3 chuỗi KITTI từ `kltn-adas-integration-data` với đường dẫn tường minh (không quét recursive).
- `Cell 6`: Đóng gói deliverable `artifacts_triet_finetuned_15ep_deliverable.zip` kèm `SHA256SUMS.txt`.
- `Quick Test (Cell Test 1 - 6)`: Triệt tiêu 100% các câu lệnh `glob("**/...")`.

### Hạng mục 3: Chuẩn hóa `THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md`
- `Cell 1`: Tối ưu hóa `resolve_kitti_sequences` với danh sách ứng viên tường minh trong `kltn-adas-integration-data` (0.001s, không quét đệ quy). Bổ sung biến môi trường `ADAS_INTEGRATION_ROOT`.
- `Cell 2`: Xóa bỏ vòng lặp duyệt từng file `val_img_src` và lệnh `convert_bdd100k_json`. Thay bằng symlink nguyên thư mục cha `val/images` và `val/labels` trong 0.01 giây. Thay thế việc quét `glob.glob("**/yolov10s_screening")` bằng danh sách ứng viên `ARTIFACTS_DATASET_CANDIDATES` trực tiếp.

## 3. Tiêu Chí Nghiệm Thu (Acceptance Criteria)
- Tất cả các cell mã nguồn đều chạy mượt mà tức thì (<1 giây ở khâu khởi tạo/symlink).
- Không còn bất kỳ câu lệnh `glob("**/*")` hay `recursive=True` trên ổ đĩa mạng Kaggle Input.
- Đồng bộ 100% cấu trúc thư mục staging `WORKSPACE/data/bdd100k_yolo` và cấu hình YAML theo Quy tắc Agent 4.5.
