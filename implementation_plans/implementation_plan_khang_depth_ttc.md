# Kế Hoạch Thực Hiện: Chuẩn Hóa Phân Hệ 3 (Monocular Depth & TTC Estimation) Theo Đề Cương

## 1. Mục Tiêu & Cơ Sở Đối Chiếu
- **Tài liệu mục tiêu**: `e:\KLTN-ADAS\reference_khang\CONG_VIEC_KHANG_DEPTH_TTC.md`.
- **Cơ sở đối chiếu**:
  + Đề cương đăng ký chính thức: [FA26AI50](/KLTN-ADAS/FA26AI50_Real-time%20Vision-Based%20Lane%20Detection,%20Object%20Detection,%20and%20Collision%20Warning%20System%20for%20Driver%20Assistance_Huynx23_trungnq46.md).
  + Quy tắc hệ thống: [.agents/AGENTS.md](/KLTN-ADAS/.agents/AGENTS.md) (Quy chuẩn 834 frames KITTI Tracking, hợp đồng v1.0.0, zero heuristic slicing, văn phong học thuật trung tính).
  + Tài liệu đối chứng: `reference/TAI_LIEU_DOI_CHUNG_CHI_TIET_PHAN_HE_3_MONOCULAR_DEPTH_TTC.md`.

## 2. Các Bước Thực Hiện Chi Tiết

### Bước 1: Sao Lưu An Toàn
- Đã tạo: `reference_khang/CONG_VIEC_KHANG_DEPTH_TTC_BACKUP.md`.

### Bước 2: Chuẩn Hóa Khung Phương Pháp Luận Bám Sát Đề Cương FA26AI50
- Bổ sung mảng đối chuẩn **Stereo Vision (Stereo Geometry & Semi-Global Matching — SGM)** vào Bảng SOTA và phần lý thuyết làm mốc đối chứng cận trên vật lý của thị giác hai mắt so với Monocular Depth.
- Chuẩn hóa nhiệm vụ `KH-11`: Định nghĩa rõ là bài toán Stress-test độ nhạy và kháng Outlier của thuật toán TTC (Sensitivity Analysis & Outlier Robustness) trên chuỗi thời gian video thực tế, loại bỏ sự phụ thuộc ảo vào simulator CARLA hoặc nhãn CCD ngoài scope.

### Bước 3: Đồng Bộ Hóa Mã Nguồn 8 Cells
- **Cell 1**: Đồng bộ chuỗi KITTI Tracking mục tiêu về `SELECTED_SEQUENCES = ["0000", "0001", "0002"]` (tổng cộng 834 frames) để khớp 100% với Phân hệ 1 (Triết) và Phân hệ 2 (Quân).
- **Cell 2**: Khởi tạo cấu hình và nạp trọng số Depth Anything V2 Metric Small; bổ sung thông số trần đối chứng Stereo Vision (SGM) và 2 mô hình đối chứng Metric3D, UniDepth.
- **Cell 3**: Quét 1.000 cặp ảnh KITTI Depth Selection và chuẩn bị chuỗi video KITTI Tracking mục tiêu.
- **Cell 4**: Sàng lọc Standalone Depth trên KITTI Depth Selection, bổ sung rõ cột thước đo **MAE (mét)** theo đúng cam kết trong Đề cương bên cạnh $AbsRel$, $SqRel$, $RMSE$, $\delta_1$, FPS và VRAM.
- **Cell 5**: Trích xuất chuỗi cự ly $Z(t)$ thực tế từ video tracking, thực thi ma trận 12 tổ hợp ($3\text{ Depth} \times 4\text{ TTC}$), đo đạc sai số vận tốc và độ trễ.
- **Cell 6**: Phân loại rủi ro va chạm theo tiêu chuẩn ISO 15623; đo đạc Warning Lead Time đồng thời tổng hợp các chỉ số cảnh báo cam kết trong Đề cương: **Warning Accuracy (%)**, **False Warning Rate (%)**, và **Missed Warning Rate (%)**.
- **Cell 7**: Full Pipeline Replay trên chuỗi video KITTI Tracking (834 frames khi `DRY_RUN = False`), hỗ trợ cờ ràng buộc không gian `in_ego_lane` từ Phân hệ 2, render video MP4 trực quan có visual banner học thuật.
- **Cell 8**: Xuất log bất biến `pipeline_replay_frames.jsonl`, tự động sinh `run_manifest.json` chuẩn Contract v1.0.0 (16 trường siêu dữ liệu), nén `artifacts_depth_ttc_pipeline.zip` và tạo bảng băm niêm phong `SHA256SUMS.txt`.

### Bước 4: Kiểm Thử Cú Pháp (AST Syntax Validation)
- Viết script Python phân tích cú pháp AST toàn bộ 8 Cells trong tài liệu mới để bảo đảm 100% hợp lệ.

### Bước 5: Viết Walkthrough Nghiệm Thu
- Cập nhật `walkthrough_khang_depth_ttc.md` để lưu lại lịch sử chi tiết.
