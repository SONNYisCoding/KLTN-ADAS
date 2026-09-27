# Walkthrough: Refactor ADAS Pipeline Architecture to 5-Column Clean Layout

## 1. Mục tiêu và Kết quả Thực hiện
Đã hoàn thành xuất sắc đợt tinh chỉnh giao diện kiến trúc hệ thống [adas_pipeline_architecture.html](file:///e:/KLTN-ADAS/reference/adas_pipeline_architecture.html) và cập nhật tài liệu kỹ thuật [PHAN_TICH_ADAS_PIPELINE_ARCHITECTURE.md](file:///e:/KLTN-ADAS/reference/PHAN_TICH_ADAS_PIPELINE_ARCHITECTURE.md) theo 5 điểm yêu cầu:

1. **Header & Footer**:
   - Bỏ dòng phụ rườm rà ở Header, đổi nút thành `Click blocks to details`.
   - Xoá bỏ hoàn toàn thanh telemetry footer ở đáy màn hình, giải phóng 100% chiều cao màn hình cho các khối pipeline và đường tín hiệu.
2. **Tối ưu Bề rộng Khối & Nới rộng Hành lang Dây Tín hiệu (Spacious Dataflow Corridors)**:
   - Thu hẹp bề rộng mỗi card từ gần 300px xuống **`215px – 235px`**, vừa vặn hoàn hảo với nội dung, triệt tiêu diện tích thừa bên trong thẻ.
   - **Tăng khoảng cách ngang giữa các cột gấp đôi (từ `28px` lên `54px`)**: Mang lại khoảng không gian rộng rãi để các đường dây Bezier uốn lượn mềm mại, thanh thoát, các hạt xung chuyển động rõ ràng như vi mạch điện tử cao cấp.
3. **Chế độ Tự co giãn thông minh (Smart Compact Mode - Phương án 2)**:
   - Xoá bỏ toàn bộ các thuộc tính cứng `style="height: ...px;"` trên các thẻ.
   - Khi bấm **Toggle Specs**: Các khối thẻ tự động co lại thành dạng capsule nhỏ gọn (`height: auto`), triệt tiêu 100% khoảng đen rỗng ruột (Empty black void).
   - Khoảng cách giữa các khối trong từng cột (`gap`) tự động giãn rộng ra (`52px` đến `75px`) để các khối trải đều đẹp mắt theo chiều dọc toàn màn hình, không bị dồn cục vào giữa.
   - Các đường dây tín hiệu tự động tính toán lại điểm neo và vẽ lại mượt mà theo kích thước mới.
4. **Chuyển đổi thành Bố cục 5 Cột chuẩn hoá & Cân đối**:
   - **Cột 1 (Ingestion & Preprocessing)**: Hợp nhất `Camera Ingest` (trên) và `Preproc & Disp` (dưới) với mũi tên thẳng đứng đi xuống.
   - **Cột 2 (3 Perception Backbones)**: 3 card tách rời vật lý: `Lane Slicing (UFLDv2 R18)`, `Object Detect (YOLOv10s)`, `Metric Depth (DA-V2 Metric-S)`.
   - **Cột 3 (Spatial-Temporal Association - Được nâng cao cân đối, không bị lõm đầu)**:
     - Đổi tên thẻ thành **`In-Path Vehicle Filter`** (Subtitle: `Target Vehicle vs Ego-Corridor`), làm rõ 100% bản chất là **lọc xe mục tiêu phía trước phục vụ FCW**, không nhầm lẫn với việc xe chủ lệch làn.
     - Phân bổ 2 thẻ (`In-Path Vehicle Filter` và `ByteTrack + ROI`) đều đặn ở trung tâm Cột 3, góc trên Cột 3 không còn bị trống lõm.
   - **Cột 4 (Dual Risk Engines - Sắp xếp đúng logic)**:
     - **Hàng trên**: `LDW Engine (ISO 17361)` - Cảnh báo xe chủ lệch làn (Ego-Vehicle Lane Departure), độc lập 100% với xe cộ phía trước, hoạt động ngay cả khi đường vắng.
     - **Hàng dưới**: `FCW Engine (ISO 15623)` - Cảnh báo va chạm phía trước, đón điểm hội tụ từ CẢ 2 khối: cờ `in_ego_path` (từ `In-Path Vehicle Filter`) và `Metric Distance Z & TTC` (từ `ByteTrack + ROI`).
   - **Cột 5 (Cockpit HUD)**: Nhận đồng thời cảnh báo từ LDW và FCW.
5. **Đường truyền tín hiệu LDW trên cao (High-corridor Overhead Highway)**:
   - Tín hiệu từ `Lane Slicing` sang `LDW Engine` sải cánh dài 350px lượn nhẹ nhàng trên cao với khoảng cách đệm (clearance) an toàn phía trên đỉnh Cột 3, hoàn toàn không chạm/cắt xuyên bất kỳ khối nào.
   - Đường từ `Lane Slicing` xuống `In-Path Vehicle Filter` uốn cong thoai thoải tự nhiên, không còn bị chúc đầu dốc đứng.
4. **Interactive Inspector Modal**:
   - Nhấp vào bất kỳ khối nào hoặc bấm nút `Click blocks to details` đều mở drawer tra cứu trực tiếp vị trí tệp mã nguồn và hàm xử lý tương ứng trong thư mục `Phân chia/`.

---

## 2. Ảnh chụp nghiệm thu thực tế trên trình duyệt

### 2.1. Giao diện tổng quan 5 cột không footer
![5-Column Pipeline Layout](file:///C:/Users/Admin/.gemini/antigravity-ide/brain/4de8f378-ba7a-4659-bdcf-767c90ed2868/initial_widescreen_layout_1790480544190.png)

### 2.2. Giao diện Inspector Drawer tra cứu mã nguồn `Phân chia/`
![Inspector Drawer Open](file:///C:/Users/Admin/.gemini/antigravity-ide/brain/4de8f378-ba7a-4659-bdcf-767c90ed2868/inspector_modal_open_1790480556352.png)
