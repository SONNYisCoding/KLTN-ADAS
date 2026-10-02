# Implementation Plan - Hiệu Chỉnh Toàn Diện Các Tài Liệu Tham Chiếu Theo Gói Dữ Liệu 00_SHARED_INTEGRATION

## 1. Mục tiêu
- Hiệu chỉnh và loại bỏ hoàn toàn các nhận định cũ mang tính "giả lập / khung rỗng / thiếu video thời gian thực" trong các tài liệu tham chiếu đã lập trước khi khảo sát thực tế gói `00_SHARED_INTEGRATION` (5.32 GiB, 18 sequences, 6.551 frames liên tục, nhãn 3D và calib camera).
- Đảm bảo tính nhất quán 100% giữa lý thuyết nghiên cứu, kiến trúc phần mềm và hạ tầng dữ liệu thực nghiệm chuẩn KITTI Tracking.
- Cập nhật chi tiết 4 tài liệu trọng tâm:
  1. `reference/PHAN_TICH_CHAY_PIPELINE_INTEGRATION_KAGGLE.md`: Chuyển đổi toàn bộ giải pháp từ "viết Mock Adapter giả lập hình thang và sin sóng" sang "nạp dữ liệu thực tế từ 18 video sequences của 00_SHARED_INTEGRATION qua prepare_member_view.py và FrameRecord v1.0".
  2. `reference/BAO_CAO_PHAN_TICH_TOAN_DIEN_TIEN_DO_DATASET_VA_LO_TRINH_INTEGRATION_3_MODULE.md` (và bản gốc tại thư mục root `e:\KLTN-ADAS`): Bổ sung vai trò của 18 chuỗi video liên tục trong `00_SHARED_INTEGRATION` vào bài toán của Khang (TTC & đạo hàm vận tốc đối chứng LiDAR) và Quân (B-Spline ổn định làn đường).
  3. `reference/Y_NGHIA_KHOA_HOC_VA_KIEN_TRUC_PIPELINE_DOC_LAP_VS_MASTER_PIPELINE.md`: Bổ sung cầu nối thực nghiệm vật lý `00_SHARED_INTEGRATION` làm nền tảng biến 3 trụ cột khoa học thành kết quả thực nghiệm có ground-truth đối chứng.
  4. `reference/TIEN_DO_VA_DOI_CHIEU_SOURCE_CODE.md`: Cập nhật task SH-06 từ trạng thái "chỉ có smoke test fixture giả lập" thành "đã sẵn sàng dữ liệu chuẩn 6.551 frames trong 00_SHARED_INTEGRATION để chạy real pipeline benchmark".

## 2. Các bước thực hiện chi tiết
1. **Hiệu chỉnh Tệp 1**: `reference/PHAN_TICH_CHAY_PIPELINE_INTEGRATION_KAGGLE.md`.
2. **Hiệu chỉnh Tệp 2**: `reference/BAO_CAO_PHAN_TICH_TOAN_DIEN_TIEN_DO_DATASET_VA_LO_TRINH_INTEGRATION_3_MODULE.md` & `e:/KLTN-ADAS/BAO_CAO_PHAN_TICH_TOAN_DIEN_TIEN_DO_DATASET_VA_LO_TRINH_INTEGRATION_3_MODULE.md`.
3. **Hiệu chỉnh Tệp 3**: `reference/Y_NGHIA_KHOA_HOC_VA_KIEN_TRUC_PIPELINE_DOC_LAP_VS_MASTER_PIPELINE.md`.
4. **Hiệu chỉnh Tệp 4**: `reference/TIEN_DO_VA_DOI_CHIEU_SOURCE_CODE.md`.
5. **Kiểm tra tính nhất quán toàn diện**: Quét grep để bảo đảm không còn tàn dư nhận định giả lập sai lệch.
6. **Lập Walkthrough chi tiết**: Báo cáo kết quả tại `walkthrough_hieu_chinh_tai_lieu_theo_shared_integration.md`.
