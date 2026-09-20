# Implementation Plan: Báo cáo Đánh giá Tính Khả thi và Dẫn chứng Compute-Limited cho Bước TR-09

## 1. Mục tiêu
Xây dựng một tài liệu báo cáo kỹ thuật khoa học, chặt chẽ và thuyết phục, sử dụng 100% bằng chứng và số liệu đo đạc thực tế từ các file log và tài liệu trong `reference/` và `Log/` để:
1. Liệt kê toàn bộ các ma trận huấn luyện theo yêu cầu lý thuyết (Screening 50 epochs và Confirmation 100 epochs trên 3 seeds).
2. Quy đổi chính xác thời gian thực tế dựa trên tốc độ xử lý (it/s, batch/s) đo được trên GPU Tesla T4 của tập dữ liệu BDD100K (69.863 ảnh train, 4.367 iterations/epoch).
3. Chứng minh toán học và kỹ thuật rằng việc thực hiện toàn bộ 100 epochs trên 3 seeds từ đầu là **BẤT KHẢ THI (Infeasible)** trong điều kiện giới hạn 12h timeout của mỗi phiên Kaggle và tổng quota GPU 120h/tuần của 4 tài khoản.
4. Kích hoạt chính thức điều khoản miễn trừ khoa học **`compute-limited`** đã được quy định sẵn trong bản thiết kế gốc của đề tài KLTN-ADAS.

## 2. Các Số liệu Thực tế Sử dụng
- Dữ liệu huấn luyện: BDD100K 10 classes (`69.863` ảnh train, `4.367` batches với `batch_size=16`, `imgsz=640`).
- Tốc độ đo từ log GPU Tesla T4:
  - `YOLOv10n`: ~6.0 it/s $\rightarrow$ 12.2 phút/epoch $\rightarrow$ 10.2 giờ (50 epochs) / 20.4 giờ (100 epochs).
  - `YOLOv10s`: ~3.5 it/s $\rightarrow$ 20.8 phút/epoch $\rightarrow$ 17.3 giờ (50 epochs) / 34.6 giờ (100 epochs).
  - `YOLOv10m`: ~2.1 it/s $\rightarrow$ 34.5 phút/epoch $\rightarrow$ 28.8 giờ (50 epochs) / 57.5 giờ (100 epochs).
- Giới hạn Kaggle: 12 giờ/session timeout, 30 giờ/tuần/account (tổng 120 giờ/tuần cho 4 accounts).

## 3. Các Tệp Tin Tạo / Chỉnh sửa
- [NEW] `reference/BAO_CAO_DANH_GIA_TINH_KHA_THI_COMPUTE_LIMITED_TR09.md`
- [MODIFY] `reference/CONG_VIEC_TRIET_DETECTION_TRACKING.md`
- [NEW] `implementation_plans/walkthrough_document_compute_limited_feasibility_tr09.md`
