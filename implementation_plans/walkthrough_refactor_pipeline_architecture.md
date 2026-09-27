# WALKTHROUGH: TÁI CẤU TRÚC LƯU ĐỒ VÀ BẢN TRÌNH DIỄN ADAS PIPELINE ARCHITECTURE

## 1. Mục tiêu Đã Hoàn Thành
Đã thực hiện đầy đủ 3 yêu cầu cốt lõi của người dùng:
1. **Tạo tài liệu kỹ thuật chuyên đề mới**:
   👉 [PHAN_TICH_ADAS_PIPELINE_ARCHITECTURE.md](file:///e:/KLTN-ADAS/reference/PHAN_TICH_ADAS_PIPELINE_ARCHITECTURE.md)
   - Lưu trữ toàn bộ các phân tích về sự sai lệch giữa sơ đồ slide cũ và sơ đồ kỹ thuật chuẩn.
   - Trình bày sơ đồ phân tách vật lý độc lập (có khoảng trống hở giữa các khối theo chiều dọc).
   - Rà soát đối chiếu thực tế $100\%$ mã nguồn trong thư mục `Phân chia/` (chỉ rõ file nào, class nào, hàm nào, và code liên kết tín hiệu).
   - Phân tích rạch ròi 2 tiêu chuẩn công nghiệp: FCW (ISO 15623) và LDW (ISO 17361).
2. **Tạo bản sao lưu an toàn (Backup)**:
   👉 [adas_pipeline_architecture_backup.html](file:///e:/KLTN-ADAS/reference/adas_pipeline_architecture_backup.html) (dung lượng 43,227 bytes, sao lưu 1:1 nguyên bản).
3. **Tái thiết kế và nâng cấp hoàn tất trang web trình chiếu tương tác**:
   👉 [adas_pipeline_architecture.html](file:///e:/KLTN-ADAS/reference/adas_pipeline_architecture.html)
   - Bố cục 6 cột ngang dàn trải cân đối, vừa khít màn hình 16:9 ($1920\text{px}$), triệt tiêu hoàn toàn thanh cuộn ngang (Zero horizontal scroll).
   - Các khối theo chiều dọc tách rời nhau hoàn toàn với khoảng cách đệm vật lý `gap: 14px`:
     * Cột 3 (Perception Backbones): 3 card tách rời độc lập (`UFLDv2`, `YOLOv10s`, `Depth Anything V2`).
     * Cột 4 (Spatial-Temporal Association): 2 card tách rời (`In-Path Vehicle Filter` và `ByteTrack & Box-to-Depth ROI`).
     * Cột 5 (Decoupled Risk Assessment): 2 card tách rời theo chuẩn quốc tế (`FCW Engine ISO 15623` và `LDW Engine ISO 17361`).
   - Hệ thống dây tín hiệu động SVG (`drawConnectors`):
     * Đường tín hiệu UFLDv2 rẽ 2 nhánh: 1 nhánh vào In-Path Filter và **1 nhánh uốn cong chạy thẳng sang LDW Engine**.
     * Đường tín hiệu YOLOv10s và Depth Anything V2 cùng hội tụ vào Box-to-Depth ROI.
     * Cả FCW và LDW cùng gửi tín hiệu hiển thị lên Cockpit HUD.
   - Cập nhật toàn diện Drawer Inspector bên phải: Khi click vào bất kỳ card nào, modal sẽ hiển thị chính xác tên file mã nguồn thực tế trong `Phân chia/`, tên class, hàm, và đoạn mã nguồn tương ứng.

## 2. Kết Quả Kiểm Thử Toàn Vẹn
* Tệp tài liệu phân tích đã được lưu trữ và lập chỉ mục tại `reference/`.
* Tệp HTML đã được build lại sạch sẽ, không có lỗi cú pháp Javascript, giữ trọn vẹn phong cách Sci-Fi Dark Neon cao cấp.
