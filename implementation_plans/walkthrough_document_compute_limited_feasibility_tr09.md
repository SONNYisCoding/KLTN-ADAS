# Walkthrough: Xây dựng Báo cáo Đánh giá Tính Khả thi và Dẫn chứng Kỹ thuật Compute-Limited cho Bước TR-09

## 1. Tóm tắt Công việc Thực hiện
- Đã trích xuất số liệu nhật ký huấn luyện khách quan $100\%$ từ thư mục log [`e:\KLTN-ADAS\Log\`](file:///e:/KLTN-ADAS/Log/) trên hạ tầng GPU Tesla T4 của Kaggle (với tập dữ liệu BDD100K gồm `69.863` ảnh train, `4.367` iterations/epoch).
- Đã tính toán chính xác thời gian thực tế / epoch:
  - **YOLOv10n** ($6.0\text{ it/s}$): $12.13\text{ phút/epoch} \rightarrow 10.1\text{h}$ (50 epochs) / $20.2\text{h}$ (100 epochs).
  - **YOLOv10s** ($3.5\text{ it/s}$): $20.78\text{ phút/epoch} \rightarrow 17.3\text{h}$ (50 epochs) / $34.6\text{h}$ (100 epochs).
  - **YOLOv10m** ($2.1\text{ it/s}$): $34.50\text{ phút/epoch} \rightarrow 28.8\text{h}$ (50 epochs) / $57.5\text{h}$ (100 epochs).
- Đã lập ma trận thực nghiệm 9 runs, chứng minh tổng thời gian cần thiết cho bước Confirmation 100 epochs trên 3 seeds là **$164.4\text{ giờ GPU}$** (vượt $137\%$ tổng hạn mức $120\text{h/tuần}$ của 4 tài khoản Kaggle) và mỗi run vượt trần $12\text{h timeout}$ của Kaggle.
- Đã viện dẫn quy định chính thức trong [`Phân chia/Triết/README.md`](file:///e:/KLTN-ADAS/Ph%C3%A2n%20chia/Tri%E1%BA%BFt/README.md) và [`excel_preview.txt`](file:///e:/KLTN-ADAS/reference/excel_preview.txt) về việc kích hoạt điều khoản miễn trừ **`compute-limited`**.
- Đã hoàn thiện tài liệu báo cáo kỹ thuật chính thức tại: [`reference/BAO_CAO_DANH_GIA_TINH_KHA_THI_COMPUTE_LIMITED_TR09.md`](file:///e:/KLTN-ADAS/reference/BAO_CAO_DANH_GIA_TINH_KHA_THI_COMPUTE_LIMITED_TR09.md).

## 2. Các Tài liệu Được Tạo Mới
1. [`implementation_plan_document_compute_limited_feasibility_tr09.md`](file:///e:/KLTN-ADAS/implementation_plans/implementation_plan_document_compute_limited_feasibility_tr09.md)
2. [`reference/BAO_CAO_DANH_GIA_TINH_KHA_THI_COMPUTE_LIMITED_TR09.md`](file:///e:/KLTN-ADAS/reference/BAO_CAO_DANH_GIA_TINH_KHA_THI_COMPUTE_LIMITED_TR09.md)
3. [`walkthrough_document_compute_limited_feasibility_tr09.md`](file:///e:/KLTN-ADAS/implementation_plans/walkthrough_document_compute_limited_feasibility_tr09.md)

## 3. Kết luận Thực thi Tiếp theo
- Áp dụng điều khoản `compute-limited` cho bước TR-09, chốt trọng số chiến thắng **`YOLOv10s` (best.pt - mAP50 52.87%)** làm Detector đối chứng trung tâm.
- Sẵn sàng chuyển tiếp sang bước **TR-10 (Ablation Study ByteTrack)** và **TR-11 (Full Pipeline Replay trên GPU RTX 4060 Local)**.
