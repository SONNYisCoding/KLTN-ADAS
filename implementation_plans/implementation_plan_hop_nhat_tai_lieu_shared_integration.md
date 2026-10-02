# Implementation Plan - Hợp Nhất Toàn Diện Tài Liệu Gói Dữ Liệu 00_SHARED_INTEGRATION

## 1. Mục tiêu
- Hợp nhất toàn bộ nội dung của hai tài liệu:
  1. `reference/VAI_TRO_VA_KIEN_TRUC_GOI_DU_LIEU_00_SHARED_INTEGRATION.md` (Ý nghĩa khoa học, Oracle Baseline, 45 tổ hợp ngoại tuyến).
  2. `reference/CAU_TRUC_VA_MA_NGUON_GOI_00_SHARED_INTEGRATION.md` (Cây thư mục, mã nguồn toàn văn Python, YAML, 11 script MATLAB, tài liệu DevKit, danh mục dữ liệu lớn).
- Tạo thành một tài liệu duy nhất có cấu trúc logic 3 phần hoàn chỉnh:
  - **Phần I**: Ý nghĩa khoa học & Kiến trúc thực nghiệm (Lý thuyết, đối chứng từng thành viên, Oracle, 45 tổ hợp).
  - **Phần II**: Cấu trúc vật lý & Toàn văn mã nguồn / Cấu hình (.py, .m, .yaml, .json, .seqmap, .txt).
  - **Phần III**: Nhận diện dữ liệu bảng biểu lớn & Runbook thao tác trực tiếp.
- Xóa tệp cũ `reference/VAI_TRO_VA_KIEN_TRUC_GOI_DU_LIEU_00_SHARED_INTEGRATION.md`.
- Cập nhật các liên kết tham chiếu trong `implementation_plans/` để bảo đảm tính toàn vẹn 100%.

## 2. Các bước thực hiện
1. **Biên soạn tệp hợp nhất**: Cập nhật `reference/CAU_TRUC_VA_MA_NGUON_GOI_00_SHARED_INTEGRATION.md` tích hợp đầy đủ cả 2 nội dung.
2. **Xóa tệp cũ**: Xóa `reference/VAI_TRO_VA_KIEN_TRUC_GOI_DU_LIEU_00_SHARED_INTEGRATION.md`.
3. **Cập nhật liên kết tham chiếu** trong `implementation_plans/`.
4. **Tạo Walkthrough**: Báo cáo kết quả chi tiết trong `walkthrough_hop_nhat_tai_lieu_shared_integration.md`.
