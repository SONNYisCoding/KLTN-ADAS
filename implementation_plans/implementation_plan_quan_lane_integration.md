# Kế Hoạch Thực Hiện: Chuẩn Hóa Tài Liệu & Code Phân Hệ 2 (Lane Detection & Master Pipeline Integration)

## 1. Mục Tiêu & Phạm Vi
- **Tài liệu mục tiêu**: `e:\KLTN-ADAS\reference_quan\CONG_VIEC_QUAN_LANE_INTEGRATION.md`.
- **Cơ sở đối chiếu**:
  + Thư mục CULane thực tế: `h:\My Drive\KLTN-ADAS\Data\CULane.lnk` (47.5 GB, 11 archives: `list.tar.gz`, `annotations_new.tar.gz`, 6 driver archives, seg masks, video example).
  + Đề cương chính thức: `FA26AI50_Real-time Vision-Based Lane Detection, Object Detection, and Collision Warning System for Driver Assistance_Huynx23_trungnq46.md`.
  + Quy tắc học thuật & kỹ thuật trong `.agents/AGENTS.md` (DoD, bảo toàn 100% scope, cấm heuristic slicing, ẩn danh tên riêng cá nhân, đường dẫn khả chuyển `/KLTN-ADAS/...`, KaTeX chuẩn).
  + Tài liệu đối chứng: `reference/TAI_LIEU_DOI_CHUNG_CHI_TIET_PHAN_HE_2_LANE_DETECTION.md`.

## 2. Các Bước Thực Hiện Chi Tiết

### Bước 1: Sao Lưu An Toàn
- Tạo bản sao lưu nguyên bản: `reference_quan/CONG_VIEC_QUAN_LANE_INTEGRATION_BACKUP.md`.

### Bước 2: Chuẩn Hóa Cấu Trúc Nội Dung & Khử Tên Riêng
- Quy chuẩn danh xưng học thuật:
  + Phân hệ 2: Phát hiện Làn đường & Cảnh báo Chệch làn (Lane Detection & LDW) / Kỹ sư Trưởng Tích hợp (Integration Lead).
  + Phân hệ 1: Phát hiện & Bám vết Vật thể Thời gian thực (Object Detection & Tracking).
  + Phân hệ 3: Ước lượng Độ sâu Đơn mục & Tính toán Thời gian Va chạm (Monocular Depth & TTC).
- Xóa bỏ các đường dẫn ổ đĩa tuyệt đối lạ (`j:/...`), chuẩn hóa đường dẫn khả chuyển `/KLTN-ADAS/...`.
- Cập nhật đúng ánh xạ 9 kịch bản CULane từ `list.tar.gz` và `src/adas_baselines/lane/culane.py`.

### Bước 3: Tái Cấu Trúc Master Notebook 8 Cells Bám Sát Đề Cương
- **Cell 1**: Khởi tạo môi trường, PyTorch 2.6+ fix, khóa seed 42, VRAM monitoring, cờ `DRY_RUN = False` (mặc định), khai báo thông số hình học xe & ngưỡng an toàn ISO 17361 ($|y_{\text{offset}}| > 0.45\text{ m}$) và ISO 15623 ($TTC \le 2.7\text{ s}$).
- **Cell 2**: Nạp CULane Data Split 9 kịch bản chính xác từ archive / thư mục + downstream handoff artifacts từ Phân hệ 1 (`trajectories_yolov10s.jsonl`) và Phân hệ 3 (`ttc_trajectories.jsonl`).
- **Cell 3**: Sàng lọc đối chứng 5 Lane Baselines trên 9 kịch bản CULane theo Đề cương, bổ sung thước đo **Lane Localization Error ($MAE_{\text{lane}}$ in cm)**. Xuất `lane_screening_scenarios.csv`.
- **Cell 4**: Lập bảng Pareto Frontier 2D ($F_1$ vs Latency vs VRAM vs Lane Localization Error) & Phân tích ảnh hưởng hành lang di chuyển (*ego-path*). Xuất `lane_pareto_table.csv`, chọn Top-2 candidates.
- **Cell 5**: **Ablation Study theo Đề cương (QU-11)**: Khử rung vạch B-Spline, Lọc quán tính thời gian (Temporal filtering / EMA) & Cảnh báo lệch làn ISO 17361. Xuất `ablation_lane_improvements.csv`. (Loại bỏ hoàn toàn multi-seed).
- **Cell 6**: Khởi tạo Master IntegratedPipeline: Bổ sung ràng buộc không gian **`check_in_ego_lane`** và động cơ cảnh báo hai tầng **Warning Engine (LDW + FCW + Audio buzzer)** theo chuẩn hợp đồng `FrameRecord v1.0`.
- **Cell 7**: Chạy Full Replay tích hợp trên toàn bộ 834 frames KITTI (3 sequences: `0000` = 154f, `0001` = 447f, `0002` = 233f), render video MP4 có HUD phân biệt vật thể `[EGO]` và `[ADJ]`, đo Peak VRAM và FPS thực tế.
- **Cell 8**: Xuất `frames.jsonl`, khởi tạo `run_manifest.json` đầy đủ 16 trường theo Contract v1.0.0, đóng gói `artifacts_master_pipeline.zip` và niêm phong `SHA256SUMS.txt`.

### Bước 4: Kiểm Thử Cú Pháp (AST Syntax Validation)
- Viết script Python phân tích AST cú pháp toàn bộ 8 blocks code trong tài liệu mới để bảo đảm 100% hợp lệ, không lỗi cú pháp.

### Bước 5: Báo Cáo Nghiệm Thu
- Cập nhật walkthrough `walkthrough_quan_lane_integration.md` và phản hồi tới người dùng.
