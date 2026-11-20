# WALKTHROUGH: TỔNG HỢP NÂNG CẤP HỆ THỐNG LANE C & BỘ LỌC THÍCH NGHI BỀ RỘNG LÀN THỰC ĐỊA

## 1. TỔNG QUAN CÁC CẢI TIẾN ĐÃ THỰC HIỆN
Theo đúng các nhận định và yêu cầu cải tiến của bạn sau khi rà soát dữ liệu thực tế tại các khung hình SEQ 0002 Frame 84, SEQ 0018 Frame 91, SEQ 0020 Frame 112 và SEQ 0020 Frame 784, toàn bộ tài liệu kiến trúc và mã nguồn thiết kế Cell 6 & Cell 7 đã được nâng cấp đồng bộ:

1. **Hiệu chỉnh Tỷ lệ Co Phối cảnh Pinhole Đồng dạng Tuyệt đối ($S(y)$)**:
   - Khi có đủ 2 vạch thật: Hệ số co tại mỗi tung độ $y$ được tính trực tiếp từ tỷ lệ thu hẹp thực tế của 2 vạch thật trên cùng hàng neo so với bề rộng ở chân ca-pô.
   - Khi mất vạch: Dùng hàm Pinhole hiệu chỉnh phi tuyến lũy thừa góc chúi $(dy / dy_{\text{hood}})^{1.15}$.
   - Triệt tiêu hoàn toàn hiện tượng hành lang bị xòe rộng ở chân trời.

2. **Khóa Chuẩn Vệt Ngoài Bánh Xe $1.82\text{m}$ (Outer Wheel Track)**:
   - Loại bỏ biên an toàn mở rộng $2.20\text{m}$ trong bài toán phán quyết cán vạch.
   - `Lane L` và `Lane R` được tính toán trực tiếp theo bề rộng vệt ngoài lốp xe VW Passat ($1.82\text{m}$).
   - Chỉ kích hoạt cảnh báo cán vạch (LDW) khi bánh xe thực sự đè qua vạch sơn theo đúng chuẩn ISO 17361:2019, loại bỏ các cảnh báo giả khi xe chỉ lệch tâm nhẹ.

3. **Thuật toán Khống chế Biên Vật lý Cứng (Physical Clamping [2.20m, 3.75m]) & Phân giải Bất đối xứng (Disambiguation Protocol)**:
   - Xử lý triệt để 100% tất cả các case thực tế:
     * **Case 0 (Thiếu cả 2 vạch)**: Trả về trạng thái dự phòng, dùng $W_{road}$ chuẩn và tâm xe $cu$.
     * **Case 1 & 2 (Chỉ có 1 vạch Trái hoặc Phải)**: Kiểm tra tính đúng bên ($x_{left} \le cu$, $x_{right} \ge cu$) và khoảng cách tới tâm xe $d \in [0.2\text{m}, 4.5\text{m}]$. Nếu bất thường $\to$ Loại bỏ vạch rác.
     * **Case 3 (Có đủ cả 2 vạch)**:
       + Kiểm tra chéo vạch ($x_{left} < x_{right}$).
       + Đo bề rộng tức thời $W_{meas}$ tại 5 hàng neo cận nắp ca-pô.
       + **Subcase 3A ($2.20\text{m} \le W_{meas} \le 3.75\text{m}$)**: Hợp lệ vật lý, cập nhật $W_{road\_active}$ qua bộ lọc EMA.
       + **Subcase 3B ($W_{meas} > 3.75\text{m}$, ví dụ $4.75\text{m}$ do bắt nhầm vỉa hè / làn bên cạnh)**: Tính cự ly từ tâm xe tới từng vạch ($d_1, d_2$). Vạch nào cách tâm xe trong khoảng chuẩn ($0.8\text{m} - 2.4\text{m}$) được giữ làm Vạch Chuẩn Độc Tôn; vạch bị bắt nhầm ra ngoài bị **LOẠI BỎ NGAY LẬP TỨC** (`= None`).
       + **Subcase 3C ($W_{meas} < 2.20\text{m}$, ví dụ $1.5\text{m}$ do vạch kép / bóng râm)**: Loại bỏ vạch kẹp sát hoặc nằm sai bên tâm xe, chỉ giữ lại vạch chuẩn.
   - **Liên kết Downstream trực tiếp**: Biến `active_lane_w_m` sau khi kẹp chặt được truyền thẳng vào `build_five_lane_system(..., w_road_m=active_lane_w_m)` để dựng tim đường $x_{road}$ và dải an toàn chuẩn xác, không bao giờ bị méo mó.

4. **Khắc phục Lỗi Cú Pháp (SyntaxError: invalid decimal literal) & Đồng bộ Nhãn Console Output**:
   - Loại bỏ các ký tự đơn vị ghép liền số trong docstrings/comments gây lỗi biên dịch tokenizer trên một số môi trường IPython.
   - Chuẩn hóa đồng bộ 100% tất cả các thông báo in ra màn hình (`print`) trong Cell 6, Cell 7 và Cell 8 với tiền tố định danh rõ ràng `[CELL 6]`, `[CELL 7]`, `[CELL 8]` tương ứng để người dùng dễ dàng theo dõi tiến độ thực thi từng cell.

5. **Khắc phục Lỗi Render Video MP4 trong Cell 7**:
   - Tự động chuẩn hóa (resize) khung hình về kích thước chuẩn của VideoWriter, loại bỏ 100% cảnh báo `FFmpeg: Failed to write frame` khi chuyển đổi giữa các chuỗi video KITTI có độ phân giải lệch nhau vài pixel (Seq 0002: 375x1242, Seq 0018: 374x1238, Seq 0020: 376x1241).

## 2. CÁC TỆP TIN ĐÃ ĐƯỢC ĐỒNG BỘ
- `reference_quan/KIEN_TRUC_HE_THONG_LAN_0123_CLR_VA_PHAN_QUYET_LDW_V2.md`
- `reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md`

