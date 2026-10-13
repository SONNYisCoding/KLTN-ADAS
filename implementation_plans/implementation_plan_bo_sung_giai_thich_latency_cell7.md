# Implementation Plan: Bổ Sung Diễn Giải Phương Pháp Luận Bóc Tách & Định Lượng Độ Trễ Nối Tầng Cell 7

## 1. Mục tiêu
Bổ sung phần diễn giải phương pháp luận chuyên sâu ngay trước mã nguồn Cell 7 trong [reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md](file:///e:/KLTN-ADAS/reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md) để:
1. Làm rõ cơ chế cộng dồn độ trễ theo chuỗi nối tầng tuần tự (Sequential Pipeline Latency Model).
2. Phân định rạch ròi 100% giữa thành phần đo đạc thực tế của Phân hệ 1 (`Det`, `ByT`) và các thành phần tham chiếu chuẩn (`Lan*`, `Dep*`, `TTC*`).
3. Giải thích ý nghĩa của cờ `*` trên HUD banner: bảo đảm tính độc lập trong kiểm thử và sẵn sàng chuyển tiếp sang Master Pipeline mà không cần thay đổi giao diện.
4. Đối chuẩn toàn diện với tiêu chuẩn an toàn thời gian thực quốc tế (ISO 15623 cho FCW và ISO 17361 cho LDW).

## 2. Chi tiết Nội dung Cần Bổ Sung
- **Mục 7.1. Cơ chế Định lượng Độ trễ Nối tầng Tuần tự (Sequential Latency Decomposition)**:
  - Công thức tổng: $T_{\text{pipeline}} = t_{\text{Det}} + t_{\text{ByT}} + t_{\text{Lan}} + t_{\text{Dep}} + t_{\text{TTC}}$.
  - Bảng chi tiết 5 thành phần (Phân hệ, Bản chất kỹ thuật, Cơ chế đo đạc, Thời gian tiêu tốn, Tỷ trọng).
- **Mục 7.2. Ý Nghĩa Của Ký Tự Tham Chiếu `*` & Tính Trung Thực Học Thuật**:
  - Giải trình rõ lý do sử dụng Mock Reference trong pha kiểm thử độc lập của Phân hệ 1.
  - Khẳng định tính tương thích ngược và khả năng thay thế liền mạch (Plug-and-play) khi ghép Master Pipeline.
- **Mục 7.3. Đánh Giá Khả Năng Đáp Ứng Chuẩn An Toàn Thời Gian Thực**:
  - So sánh $T_{\text{pipeline}} \approx 22.6\text{ ms}$ ($44.2\text{ FPS}$) với ngưỡng trần $33.3\text{ ms}$ ($30\text{ FPS}$).

## 3. Tiêu chí Nghiệm thu (DoD)
- Văn phong học thuật, trung lập, không xưng tên riêng cá nhân (tuân thủ Rule 5 của AGENTS.md).
- Công thức KaTeX chuẩn, không bọc đơn vị vật lý vào khối math KaTeX (tuân thủ Rule 5.3).
- Đường dẫn tương đối khả chuyển (tuân thủ Rule 5.4).
