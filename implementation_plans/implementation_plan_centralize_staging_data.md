# IMPLEMENTATION PLAN: ĐỒNG BỘ HÓA TẬP TRUNG DỮ LIỆU STAGING VÀO THƯ MỤC LÀM VIỆC (WORKSPACE)

## 1. Mục tiêu
Chuẩn hóa và đồng bộ hóa tuyệt đối cấu trúc thư mục dữ liệu staging cho toàn bộ các tài liệu hướng dẫn nhánh Triết và cập nhật quy tắc Agent vĩnh viễn:
- Đưa biến `YOLO_DATA_DIR` về tập trung trong thư mục con `data/bdd100k_yolo` bên trong `WORKSPACE` (`/kaggle/working/KLTN_Detection/data/bdd100k_yolo`).
- Đưa các file cấu hình YAML (`bdd100k.yaml`, `bdd100k_val.yaml`, `bdd100k_finetune.yaml`) vào tập trung trong `WORKSPACE`.
- Bổ sung quy tắc bắt buộc vào `AGENTS.md` (Quy định 4.5: Tập trung hóa không gian làm việc - Centralized Workspace Layout Rule).

## 2. Phạm vi Files Thực hiện
1. [`.agents/AGENTS.md`](file:///e:/KLTN-ADAS/.agents/AGENTS.md): Thêm mục 4.5.
2. [`reference/CONG_VIEC_TRIET_DETECTION_TRACKING.md`](file:///e:/KLTN-ADAS/reference/CONG_VIEC_TRIET_DETECTION_TRACKING.md): Cập nhật TR-02, Cell 3, 4, 5 (Screening), Benchmark Cell 2, 3 và Confirmation Cell 2, 3, 4.
3. [`reference/NOTEBOOK_FINETUNE_15_EPOCHS_CHUA_CHAY_YOLOV10S.md`](file:///e:/KLTN-ADAS/reference/NOTEBOOK_FINETUNE_15_EPOCHS_CHUA_CHAY_YOLOV10S.md): Cập nhật Cell 2.
4. [`reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md`](file:///e:/KLTN-ADAS/reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md): Cập nhật Cell 2 và Cell 6.
