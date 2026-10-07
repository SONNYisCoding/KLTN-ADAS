# WALKTHROUGH: BÁO CÁO KẾT QUẢ ĐỒNG BỘ HÓA TẬP TRUNG DỮ LIỆU STAGING VÀ CẬP NHẬT QUY TẮC AGENT

## 1. Kết Quả Cập Nhật Quy Tắc Agent ([`.agents/AGENTS.md`](file:///e:/KLTN-ADAS/.agents/AGENTS.md))
Đã bổ sung mục **4.5. Quy Định Tập Trung Hóa Không Gian Làm Việc (Centralized Workspace Layout Rule)**:
- **Tập trung một mối duy nhất**: Toàn bộ dữ liệu staging đệm (ảnh symlinks, nhãn `.txt` sau khi convert từ JSON), file cấu hình YAML (`bdd100k.yaml`), tệp nhật ký và kết quả thực nghiệm (`runs/detect/...`) BẮT BỘC phải được tổ chức tập trung bên trong thư mục làm việc chính (`WORKSPACE`, ví dụ: `/kaggle/working/KLTN_Detection` cho Triết, `KLTN_Lane` cho Quân, `KLTN_Depth` cho Khang).
- **Cấm Lưu Phân Tán**: Tuyệt đối CẤM lưu dữ liệu staging hay file YAML vương vãi trực tiếp ngoài gốc `/kaggle/working/` (ví dụ: cấm dùng `/kaggle/working/bdd100k_yolo` hoặc `/kaggle/working/bdd100k.yaml`).
- **Cấu trúc Thư mục Chuẩn mực cho Nhánh Triết**:
  + Thư mục gốc dự án: `WORKSPACE = "/kaggle/working/KLTN_Detection"`
  + Thư mục dữ liệu staging: `YOLO_DATA_DIR = Path(WORKSPACE) / "data" / "bdd100k_yolo"`
  + Thư mục file cấu hình: `YAML_PATH = Path(WORKSPACE) / "bdd100k.yaml"`
  + Thư mục kết quả & checkpoint: `RUN_DIR = Path(WORKSPACE) / "runs" / "detect" / <run_name>`
- **Bảo Vệ Tính Toàn Vẹn Khi Đóng Gói**: Khi nén artifacts bàn giao (`zip`), chỉ nén đúng thư mục kết quả (`runs/detect/<run_name>`) hoặc các deliverables đã quy định, loại trừ thư mục `data/` để không làm phình dung lượng gói nén quá giới hạn Kaggle (20GB).

---

## 2. Kết Quả Đồng Bộ Trên 3 Tài Liệu

### 2.1. [`CONG_VIEC_TRIET_DETECTION_TRACKING.md`](file:///e:/KLTN-ADAS/reference/CONG_VIEC_TRIET_DETECTION_TRACKING.md)
- `TR-02`: Đã chuyển `OUTPUT_YOLO = Path(WORKSPACE) / "data" / "bdd100k_yolo"`.
- `Cell 3 (Screening)`: Đã chuyển `YOLO_DATA_DIR = Path(WORKSPACE) / "data" / "bdd100k_yolo"`.
- `Cell 4 (Screening)`: File YAML được lưu tại `yaml_path = Path(WORKSPACE) / "bdd100k.yaml"`.
- `Cell 5 (Screening)`: Huấn luyện với `data=str(Path(WORKSPACE) / "bdd100k.yaml")`.
- `Benchmark Cell 2 & Cell 3`: `YOLO_DATA_DIR` đưa vào `WORKSPACE/data/bdd100k_yolo`, YAML lưu tại `WORKSPACE/bdd100k_val.yaml`.
- `Confirmation Cell 2, 3, 4`: `YOLO_DATA_DIR` đưa vào `WORKSPACE/data/bdd100k_yolo`, YAML lưu tại `WORKSPACE/bdd100k.yaml`.

### 2.2. [`NOTEBOOK_FINETUNE_15_EPOCHS_CHUA_CHAY_YOLOV10S.md`](file:///e:/KLTN-ADAS/reference/NOTEBOOK_FINETUNE_15_EPOCHS_CHUA_CHAY_YOLOV10S.md)
- `Cell 2`: Đã chuyển `YOLO_DATA_DIR = Path(WORKSPACE) / "data" / "bdd100k_yolo"`. File YAML cấu hình sinh ra tại `Path(WORKSPACE) / "bdd100k_finetune.yaml"`.

### 2.3. [`THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md`](file:///e:/KLTN-ADAS/reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md)
- `Cell 2`: Đã chuẩn hóa `YOLO_DATA_DIR = os.path.join(WORKSPACE, "data", "bdd100k_yolo")` và đầu ra convert `os.path.join(YOLO_DATA_DIR, "val")`.
- `Cell 6`: Đã chuẩn hóa `YOLO_DATA_DIR = os.path.join(WORKSPACE, "data", "bdd100k_yolo")`.

---

## 3. Đồng Bộ Mã Nguồn
- Đã chạy đóng gói lại:
  + `FULL_SOURCE_BUNDLE.md` (73 files)
  + `FULL_SOURCE_BUNDLE_GROUP.md` (77 files)
