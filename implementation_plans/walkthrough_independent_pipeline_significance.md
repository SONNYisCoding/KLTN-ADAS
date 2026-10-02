# Walkthrough: Hoàn Thành Lập Tài Liệu Phân Tích Ý Nghĩa Khoa Học Của Pipeline Độc Lập vs Master Pipeline

## 1. Kết quả thực hiện
Đã khởi tạo thành công tài liệu chuyên khảo tại:
👉 [`reference/Y_NGHIA_KHOA_HOC_VA_KIEN_TRUC_PIPELINE_DOC_LAP_VS_MASTER_PIPELINE.md`](file:///e:/KLTN-ADAS/reference/Y_NGHIA_KHOA_HOC_VA_KIEN_TRUC_PIPELINE_DOC_LAP_VS_MASTER_PIPELINE.md)

## 2. Các điểm cốt lõi được hệ thống hóa trong tài liệu
1. **Kiến trúc Frozen Reference Stack**:
   - Trích dẫn chính xác từ cả 3 file `README.md` của Triết, Quân, Khang: Mỗi người chỉ tập trung vào module chuyên sâu của mình, còn lại sử dụng bộ cọc tiêu tham chiếu cố định (`UFLD-R18`, `YOLOv10s + ByteTrack`, `Depth Anything V2 Metric Small`, `Robust Temporal TTC`).
2. **3 Trụ cột Khoa học của Pipeline Độc lập**:
   - *Cô lập biến số*: Khẳng định cải tiến an toàn là do chính module của mình, không bị nhiễu bởi sự thay đổi của người khác.
   - *Triệt tiêu điểm nghẽn*: 3 thành viên làm việc song song 100% từ ngày đầu tiên, không ai phải ngồi chờ ai.
   - *Đo đạc lan truyền sai số*: Xây dựng Failure Taxonomy độc lập để phân tích ảnh hưởng downstream.
3. **Ý nghĩa học thuật phục vụ 3 Câu hỏi Nghiên cứu (RQ1, RQ2, RQ3)**:
   - Triết: Trade-off accuracy-latency của YOLOv10 và tính ổn định tracking.
   - Quân: Khả năng định vị Ego-path của B-Spline và cảnh báo LDW ISO 17361.
   - Khang: Tính khả thi của camera đơn so với Radar/LiDAR trong cảnh báo FCW ISO 15623.
4. **Mối quan hệ 2 Giai đoạn**:
   - Giai đoạn 1 (Pipeline độc lập): Phục vụ viết Luận văn và **chấm điểm cá nhân**.
   - Giai đoạn 2 (Master Pipeline): Phục vụ Demo Desktop và **chấm điểm sản phẩm toàn nhóm**.
