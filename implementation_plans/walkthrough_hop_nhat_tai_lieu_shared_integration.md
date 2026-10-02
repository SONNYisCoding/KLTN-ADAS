# Walkthrough - Hợp Nhất Toàn Diện Tài Liệu Gói Dữ Liệu 00_SHARED_INTEGRATION

## 1. Tóm tắt kết quả thực hiện
Đã hoàn thành xuất sắc việc tích hợp toàn diện 2 tài liệu thành một cẩm nang kỹ thuật duy nhất:
- **Tài liệu hợp nhất duy nhất**: [CAU_TRUC_VA_MA_NGUON_GOI_00_SHARED_INTEGRATION.md](file:///e:/KLTN-ADAS/reference/CAU_TRUC_VA_MA_NGUON_GOI_00_SHARED_INTEGRATION.md)
- **Tệp cũ đã xóa**: `reference/VAI_TRO_VA_KIEN_TRUC_GOI_DU_LIEU_00_SHARED_INTEGRATION.md`
- **Các liên kết nội bộ**: Đã được rà soát và cập nhật đồng bộ 100%.

## 2. Cấu trúc logic 3 phần của tài liệu hợp nhất
1. **Phần I: Ý nghĩa khoa học & Kiến trúc thực nghiệm**:
   - Đặt vấn đề và giải mã bản chất 18 sequences (6.551 frames liên tục).
   - Giá trị thực nghiệm cho Triết (Tracking HOTA/MOTA trên nhãn 3D), Khang (đạo hàm khoảng cách tính TTC đối chứng LiDAR), Quân (B-Spline ổn định làn đường và khử False LDW ISO 17361).
   - Cơ chế đối chứng cận trên *Oracle Baseline* (chẩn đoán lỗi phân rã).
   - Cơ chế quét 45 tổ hợp ngoại tuyến (Offline Combination Matrix) trên CPU trong < 2 phút qua `FrameRecord v1.0`.
2. **Phần II: Cấu trúc vật lý & Toàn văn mã nguồn / Cấu hình**:
   - Cây thư mục ASCII chi tiết.
   - Toàn văn cấu hình YAML `configs/timebase.template.yaml` (biến số $\Delta t$ `dt_s`), Checkpoints note, và JSON metadata.
   - Toàn văn mã nguồn Python: `prepare_member_view.py`, `verify_data.py`.
   - Toàn văn 11 tệp MATLAB DevKit: hình học hộp 3D, phép xoay Yaw, ma trận chiếu camera $P_2 \times R_{rect} \times Tr$.
   - Toàn văn tài liệu quy chuẩn `readme.txt` và danh mục chuỗi `evaluate_tracking.seqmap`.
3. **Phần III: Nhận diện dữ liệu bảng biểu lớn & Runbook thao tác**:
   - Thông tin nhận diện, vai trò và schema của `manifest.jsonl`, `package_inventory.csv`, `SHA256SUMS.txt`, và 18 file nhãn `label_02/*.txt`.
   - Cú pháp lệnh một dòng (PowerShell / Python) để truy vấn trực tiếp trên đĩa thật mà không gây phình file Markdown.
   - Runbook 3 bước thực thi chuẩn trên máy trạm.
