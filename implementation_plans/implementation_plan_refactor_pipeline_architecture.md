# KẾ HOẠCH TRIỂN KHAI: TÁI CẤU TRÚC LƯU ĐỒ VÀ BẢN TRÌNH DIỄN ADAS PIPELINE ARCHITECTURE

## 1. Mục tiêu
Thực hiện lần lượt 3 yêu cầu của người dùng:
1. Tạo tệp tài liệu kỹ thuật mới `reference/PHAN_TICH_ADAS_PIPELINE_ARCHITECTURE.md` lưu trữ toàn bộ các phân tích về kiến trúc luồng dữ liệu, sơ đồ phân tách vật lý và đối chiếu mã nguồn thực tế trong `Phân chia/`.
2. Tạo bản sao lưu dự phòng (backup) cho tệp `reference/adas_pipeline_architecture.html` thành `reference/adas_pipeline_architecture_backup.html`.
3. Tái thiết kế và nâng cấp mã nguồn `reference/adas_pipeline_architecture.html` theo đúng đề xuất chuẩn mực:
   - Các khối theo chiều dọc tách rời nhau vật lý, có khoảng hở rõ ràng (UFLDv2, YOLOv10s, Depth Anything V2).
   - Tầng Spatial-Temporal Association tách bạch (In-Path Vehicle Filter và ByteTrack & Box-to-Depth ROI).
   - Tách rời 2 động cơ rủi ro theo chuẩn công nghiệp: FCW Engine (ISO 15623) và LDW Engine (ISO 17361).
   - Đường bus SVG động vẽ đúng các nhánh tín hiệu (đặc biệt nhánh UFLDv2 rẽ vào In-Path và chạy thẳng xuống LDW).
   - Tích hợp Inspector chi tiết trích dẫn trực tiếp mã nguồn trong `Phân chia/`.

## 2. Các bước thực hiện
- [ ] Bước 1: Soạn thảo và lưu trữ tài liệu `reference/PHAN_TICH_ADAS_PIPELINE_ARCHITECTURE.md`.
- [ ] Bước 2: Tạo backup `reference/adas_pipeline_architecture_backup.html` từ tệp hiện tại.
- [ ] Bước 3: Cập nhật mã nguồn `reference/adas_pipeline_architecture.html` (CSS Grid/Flex, cấu trúc HTML các nodes, hàm JS vẽ SVG bus lines, dữ liệu inspector modal).
- [ ] Bước 4: Kiểm tra hiển thị và tính toàn vẹn của mã nguồn.
- [ ] Bước 5: Tạo `walkthrough_refactor_pipeline_architecture.md` và báo cáo kết quả.
